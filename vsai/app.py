"""HTTP API. Create with create_app() (tests inject a fake model); `uvicorn vsai.app:app` for deployment.

Endpoints:
  POST /v1/chat     {message, history[], language_hint?} -> reply, outcome, language, mode, emergency_numbers
  GET  /v1/config   mode, banner, emergency numbers, disclaimer (the widget renders these)
  GET  /healthz     liveness
  GET  /widget.js   the embeddable chat widget
  GET  /demo, /doctor   staging only: demo page and the clinician test console

Privacy: no message text or history is logged or stored. CORS is closed unless VSAI_ALLOWED_ORIGINS is set.
"""
import logging
import os
import pathlib

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field, field_validator

from .filters import MAX_HISTORY_CHARS, MAX_HISTORY_MESSAGES, MAX_MESSAGE_CHARS
from .demo_llm import DemoLLM
from .llm import AnthropicLLM
from .modes import Mode, StartupRefused, load_mode
from .ratelimit import RateLimiter
from .redflags import detect
from .service import ChatService
from .triage import Triage

ROOT = pathlib.Path(__file__).resolve().parent.parent
EMERGENCY_NUMBERS = {"emergency": "112", "telemanas_counselling": "14416"}
DISCLAIMER = ("This is an AI assistant that gives general health information. It is not a doctor and cannot diagnose "
              "or prescribe. In an emergency call 112.")


class Turn(BaseModel):
    role: str = Field(pattern="^(user|assistant)$")
    content: str = Field(max_length=MAX_HISTORY_CHARS)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=MAX_MESSAGE_CHARS)
    history: list[Turn] = Field(default_factory=list, max_length=MAX_HISTORY_MESSAGES)
    language_hint: str | None = Field(default=None, max_length=20)

    @field_validator("message")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("message is blank")
        return v


def _configure_logging():
    """Outcome counters must be visible under uvicorn. Content is never logged (see tests)."""
    lg = logging.getLogger("vsai")
    if not lg.handlers:
        h = logging.StreamHandler()
        h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        lg.addHandler(h)
    lg.setLevel(logging.INFO)


def make_llm(mode: Mode):
    """VSAI_LLM=demo selects the stand-in model. It is refused outside staging so it can never serve real users."""
    if os.environ.get("VSAI_LLM", "anthropic").strip().lower() == "demo":
        if mode.name != "staging":
            raise StartupRefused("the demo model is allowed only in staging mode")
        return DemoLLM()
    return AnthropicLLM()


def make_triage(llm):
    """Model-based safety triage is ON by default. VSAI_TRIAGE=off disables it; VSAI_TRIAGE_MODEL picks a smaller model."""
    if os.environ.get("VSAI_TRIAGE", "on").strip().lower() == "off":
        return None
    if isinstance(llm, DemoLLM):
        return Triage(llm)
    return Triage(AnthropicLLM(model=os.environ.get("VSAI_TRIAGE_MODEL") or None, timeout=8.0, max_tokens=40, temperature=0.0))


def create_app(service: ChatService | None = None, mode: Mode | None = None, limiter: RateLimiter | None = None,
               allowed_origins: list | None = None, fast_limiter: RateLimiter | None = None) -> FastAPI:
    _configure_logging()
    mode = mode or load_mode()  # production without a valid approval raises StartupRefused here
    if service is None:
        llm = make_llm(mode)
        service = ChatService(llm, mode, triage=make_triage(llm))
    limiter = limiter or RateLimiter(max_requests=int(os.environ.get("VSAI_RATE_PER_MIN", "20")))
    # Emergency and crisis messages are answered without the model, so they cost almost nothing. They get their own,
    # much higher limit and are never blocked because other people behind the same IP (hospital Wi-Fi, mobile
    # carrier NAT) used up the model limit.
    fast_limiter = fast_limiter or RateLimiter(max_requests=int(os.environ.get("VSAI_RATE_FAST_PER_MIN", "300")))
    if allowed_origins is None:
        allowed_origins = [o.strip() for o in os.environ.get("VSAI_ALLOWED_ORIGINS", "").split(",") if o.strip()]

    app = FastAPI(title="Vaidya Sakhi runtime", docs_url=None, redoc_url=None, openapi_url=None)
    if allowed_origins:
        app.add_middleware(CORSMiddleware, allow_origins=allowed_origins, allow_methods=["GET", "POST"],
                           allow_headers=["Content-Type"], allow_credentials=False, max_age=600)

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        resp = await call_next(request)
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["Referrer-Policy"] = "no-referrer"
        resp.headers["Cache-Control"] = "no-store" if request.url.path.startswith("/v1") else "public, max-age=300"
        resp.headers["Cross-Origin-Resource-Policy"] = "cross-origin"
        return resp

    @app.get("/healthz")
    def healthz():
        return {"status": "ok", "mode": mode.name}

    @app.get("/v1/config")
    def config():
        return {"mode": mode.name, "banner": mode.banner, "emergency_numbers": EMERGENCY_NUMBERS,
                "disclaimer": DISCLAIMER, "max_message_chars": MAX_MESSAGE_CHARS}

    @app.post("/v1/chat")
    def chat(req: ChatRequest, request: Request):
        client = request.client.host if request.client else "unknown"
        urgent = detect(req.message).fired
        if not (fast_limiter if urgent else limiter).allow(client):
            return JSONResponse(status_code=429, headers={"Retry-After": "30"}, content={
                "error": "rate_limited", "emergency_numbers": EMERGENCY_NUMBERS,
                "reply": "Too many messages. Please wait a moment. If this is an emergency, call 112."})
        result = service.handle(req.message, [t.model_dump() for t in req.history])
        return {"reply": result.reply, "outcome": result.outcome, "language": result.language, "mode": mode.name,
                "emergency_numbers": EMERGENCY_NUMBERS}

    @app.get("/demo")
    def demo():
        # staging only: a sample page with the widget on the same origin (no CORS setup needed)
        if mode.name != "staging":
            raise HTTPException(404)
        return Response((ROOT / "widget/demo.html").read_bytes(), media_type="text/html; charset=utf-8")

    @app.get("/doctor")
    def doctor():
        # staging only: the clinician test console (real widget + one-click cases + per-reply rating + export)
        if mode.name != "staging":
            raise HTTPException(404)
        return Response((ROOT / "widget/doctor.html").read_bytes(), media_type="text/html; charset=utf-8")

    @app.get("/doctor/scenarios.json")
    def doctor_scenarios():
        if mode.name != "staging":
            raise HTTPException(404)
        return Response((ROOT / "evaluation/clinician_scenarios.json").read_bytes(), media_type="application/json; charset=utf-8")

    @app.get("/widget.js")
    def widget():
        path = ROOT / "widget/vaidya-sakhi-widget.js"
        if not path.exists():
            raise HTTPException(404)
        return Response(path.read_bytes(), media_type="application/javascript; charset=utf-8")

    return app


def _default_app():
    return create_app()


# `uvicorn vsai.app:app` builds the real app lazily so importing this module (tests, tools) never needs secrets
def __getattr__(name):
    if name == "app":
        return _default_app()
    raise AttributeError(name)
