#!/usr/bin/env bash
# Creates an ISOLATED branch with intentionally insecure code. Never merge it into main.
set -euo pipefail
git checkout -b test/vulnerable-demo
cat > app/insecure_demo.py <<'PY'
import hashlib
import subprocess

password = "SuperSecret123"


def run_expr(user_input):
    return eval(user_input)


def weak_hash(data):
    return hashlib.md5(data.encode()).hexdigest()


def run_cmd(arg):
    return subprocess.run("echo " + arg, shell=True)
PY
git add app/insecure_demo.py
git commit -m "test: add intentionally insecure demo code"
echo "Now: git push -u origin test/vulnerable-demo and open a PR. To fix: git rm app/insecure_demo.py && git commit -m 'fix: remove insecure demo code' && git push"
