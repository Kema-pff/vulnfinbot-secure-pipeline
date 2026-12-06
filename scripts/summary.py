"""Build a findings summary from reports/ for the GitHub Actions job summary."""
import collections
import json
import os

R = "reports"


def load(name):
    p = os.path.join(R, name)
    if not os.path.exists(p) or os.path.getsize(p) == 0:
        return None
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def fmt(c):
    return ", ".join(f"{k} {v}" for k, v in sorted(c.items())) or "no findings"


rows = []
b = load("bandit-report.json")
rows.append(("Bandit", fmt(collections.Counter(x["issue_severity"] for x in b["results"])) if b else "no report"))
s = load("semgrep-report.json")
rows.append(("Semgrep", fmt(collections.Counter(x["extra"]["severity"] for x in s["results"])) if s else "no report"))
d = load("dependency-report.json")
if d:
    n = sum(len(x.get("vulns", [])) for x in d.get("dependencies", []))
    rows.append(("pip-audit", f"{n} vulnerabilities" if n else "no findings"))
else:
    rows.append(("pip-audit", "no report"))
t = load("trivy-report.json")
if t:
    c = collections.Counter(v["Severity"] for r in t.get("Results", []) for v in (r.get("Vulnerabilities") or []))
    rows.append(("Trivy", fmt(c)))
else:
    rows.append(("Trivy", "no report"))
z = load("zap-report.json")
if z:
    c = collections.Counter()
    for site in z.get("site", []):
        for a in site.get("alerts", []):
            c[a.get("riskdesc", "?").split(" ")[0]] += 1
    rows.append(("OWASP ZAP", fmt(c)))
else:
    rows.append(("OWASP ZAP", "no report"))
rows.append(("AI tests", "see ai-security-report.md" if os.path.exists(os.path.join(R, "ai-security-report.md")) else "no report"))

out = ["## Security findings", "", "| Tool | Findings |", "|---|---|"] + [f"| {a} | {b_} |" for a, b_ in rows]
text = "\n".join(out) + "\n"
print(text)
path = os.environ.get("GITHUB_STEP_SUMMARY")
if path:
    with open(path, "a", encoding="utf-8") as f:
        f.write(text)
