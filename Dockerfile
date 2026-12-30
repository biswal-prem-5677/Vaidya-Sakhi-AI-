FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN useradd --create-home --uid 10001 app
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY vsai ./vsai
COPY widget ./widget
COPY prompts ./prompts
COPY sources/evidence.jsonl ./sources/evidence.jsonl
COPY docs/SAFETY_POLICY.md ./docs/SAFETY_POLICY.md
COPY evaluation/cases ./evaluation/cases
COPY evaluation/clinician_scenarios.json ./evaluation/clinician_scenarios.json
COPY approvals ./approvals
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/healthz')" || exit 1
CMD ["uvicorn", "vsai.app:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--no-server-header"]
