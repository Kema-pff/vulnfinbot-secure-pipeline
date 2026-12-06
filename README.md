# Mini-VulnFinBot Secure Pipeline

Flask REST API (mock AI budgeting assistant) with a GitHub Actions security pipeline.

## Technologies
Python 3.12, Flask, gunicorn, pytest, Bandit, Semgrep, pip-audit, Docker, Trivy, OWASP ZAP, GitHub Actions.

## Architecture
`app/` Flask app (`routes.py`: endpoints, validation, injection filter, output sanitization, tool allowlist) ·
`tests/` unit and AI-security tests · `security/semgrep/rules.yml` custom rules · `scripts/` summary and test-branch helpers · `.github/workflows/security-pipeline.yml` CI.

## Run
```
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python run.py            # http://localhost:5000/health
```
Docker: `docker build -t vulnfinbot:latest . && docker run -p 5000:5000 vulnfinbot:latest`

## Tests
`pytest -v` (writes `reports/ai-security-report.md`).

## API
- `GET /health` -> `{"status":"healthy"}`
- `POST /api/chat` `{"message":"..."}` -> `{"response":"..."}`; 400/413/415 on bad input, no stack traces.

## Pipeline
On push/PR to `main`: tests -> Bandit -> Semgrep -> pip-audit -> Docker build -> Trivy -> ZAP baseline -> AI tests -> summary -> upload artifact `vulnfinbot-security-reports`. Scanner steps use `continue-on-error`, so reports are always collected.

## Reports
GitHub -> Actions -> select run -> Artifacts -> `vulnfinbot-security-reports`. Findings table is in the run Summary.

## Controlled vulnerable branch
`scripts/make_vuln_branch.sh` creates `test/vulnerable-demo` with insecure code (eval, hardcoded password, md5, shell=True). Never merge it into main.

## Limitations
The assistant is a mock: tests cover application-level controls only, not real LLM resistance to prompt injection.
