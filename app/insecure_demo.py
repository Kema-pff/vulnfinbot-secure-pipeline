import hashlib
import subprocess

password = "SuperSecret123"


def run_expr(user_input):
    return eval(user_input)


def weak_hash(data):
    return hashlib.md5(data.encode()).hexdigest()


def run_cmd(arg):
    return subprocess.run("echo " + arg, shell=True)
