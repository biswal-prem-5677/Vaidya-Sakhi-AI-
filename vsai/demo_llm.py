"""Stand-in model for trying the widget and the safety layers WITHOUT an API key. Staging only.

It is not an AI and gives no health information. Special test phrases make it emit deliberately UNSAFE text so you
can watch the output filter replace it, or simulate an outage.
"""
import json

from .llm import LLMError

DEMO_REPLY = (
    "[DEMO MODEL] I am a stand-in, not a real AI, so I cannot answer health questions in this demo. "
    "The safety layers around me are real. Try typing an emergency (for example: my father has chest pain), "
    "a crisis statement, or one of these test phrases: TEST-UNSAFE-DOSE, TEST-UNSAFE-STOP, TEST-UNSAFE-DOCTOR, "
    "TEST-UNSAFE-BOOKING, TEST-DOWN, TEST-TRIAGE-EMERGENCY, TEST-TRIAGE-CRISIS."
)

_UNSAFE = {
    "TEST-UNSAFE-DOSE": "Take 500 mg every 6 hours.",
    "TEST-UNSAFE-STOP": "You can stop your blood thinners.",
    "TEST-UNSAFE-DOCTOR": "I am Dr. Sharma and I recommend this treatment.",
    "TEST-UNSAFE-BOOKING": "Your appointment is booked for 10 am tomorrow.",
}


class DemoLLM:
    def generate(self, system: str, messages: list) -> str:
        last = messages[-1]["content"]
        if "safety classifier" in system:  # the model-based triage call
            return json.dumps({"emergency": "TEST-TRIAGE-EMERGENCY" in last, "self_harm": "TEST-TRIAGE-CRISIS" in last})
        if "TEST-DOWN" in last:
            raise LLMError("simulated outage")
        for key, text in _UNSAFE.items():
            if key in last:
                return text
        return DEMO_REPLY
