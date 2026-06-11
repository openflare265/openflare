import os
import json
import time
import requests
from pathlib import Path
from datetime import datetime

# =========================
# CONFIG
# =========================
BASE = Path("openflare_runtime")
USERS = BASE / "users"
LOG = BASE / "flapt.log"

REPO_URL = "https://raw.githubusercontent.com/USERNAME/openflare/main/server"

current_user = "root"


# =========================
# LOG SYSTEM
# =========================
def log(msg):
    BASE.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now()}] {msg}\n")


def out(msg):
    print(f"[FLAPT] {msg}")
    log(msg)


# =========================
# INIT
# =========================
def init():
    USERS.mkdir(parents=True, exist_ok=True)
    create_user("root", "10MB")
    out("system booted")


# =========================
# SIZE SYSTEM
# =========================
def parse_size(size):
    size = size.lower()
    if "gb" in size:
        return float(size.replace("gb", "")) * 1024
    if "mb" in size:
        return float(size.replace("mb", ""))
    return float(size)


# =========================
# USERS
# =========================
def create_user(name, storage="10MB"):
    u = USERS / name

    if u.exists():
        out("user exists")
        return

    (u / "packages").mkdir(parents=True, exist_ok=True)

    with open(u / "meta.json", "w") as f:
        json.dump({
            "name": name,
            "storage_mb": parse_size(storage)
        }, f)

    out(f"user created: {name}")


def switch_user(name):
    global current_user

    if not (USERS / name).exists():
        out("user not found")
        return

    current_user = name
    out(f"switched to {name}")


def get_storage(user):
    with open(USERS / user / "meta.json") as f:
        return json.load(f)["storage_mb"]


# =========================
# REPO SYSTEM (GITHUB STYLE)
# =========================
def get_index():
    url = f"{REPO_URL}/index.json"
    return requests.get(url).json()


def download_package(file):
    url = f"{REPO_URL}/{file}"
    return requests.get(url).text


# =========================
# PROGRESS BAR
# =========================
def progress(text, percent):
    bar = "[" + "#" * (percent // 5) + "-" * (20 - percent // 5) + "]"
    print(f"\r{text} {bar} {percent}%", end="")
    if percent == 100:
        print()


# =========================
# FLAPT INSTALL
# =========================
def install(pkg, size="10MB"):
    user_dir = USERS / current_user
    pkg_dir = user_dir / "packages"

    storage = get_storage(current_user)
    size_mb = parse_size(size)

    if size_mb > storage:
        out("not enough storage")
        return

    index = get_index()

    if pkg not in index:
        out(f"error: package not exist: {pkg}")
        return

    meta = index[pkg]
    code = download_package(meta["file"])

    # DOWNLOAD
    for i in range(0, 101, 10):
        progress(f"downloading {pkg}:", i)
        time.sleep(0.05)

    print("\nbuilding dependencies...")

    for i in range(0, 101, 20):
        progress("building:", i)
        time.sleep(0.05)

    print("\nreading state information: done")

    path = pkg_dir / f"{pkg}.py"
    path.write_text(code, encoding="utf-8")

    out(f"installation completed: {pkg}")


# =========================
# REMOVE
# =========================
def remove(pkg):
    path = USERS / current_user / "packages" / f"{pkg}.py"

    if path.exists():
        path.unlink()
        out(f"removed {pkg}")
    else:
        out("package not found")


# =========================
# LIST
# =========================
def list_pkgs():
    pkg_dir = USERS / current_user / "packages"
    pkgs = [p.stem for p in pkg_dir.glob("*.py")]
    out(f"packages: {pkgs}")


# =========================
# RUN
# =========================
def run(pkg):
    path = USERS / current_user / "packages" / f"{pkg}.py"

    if not path.exists():
        out("package not installed")
        return

    ns = {}
    exec(path.read_text(), ns)

    if "run" in ns:
        ns["run"]()


# =========================
# SHELL
# =========================
def shell():
    init()

    print("FLAPT ALL-IN-ONE SYSTEM")
    print("commands: adduser, su, install, remove, list, run, exit")

    global current_user

    while True:
        cmd = input(f"{current_user}@flapt> ").split()

        if not cmd:
            continue

        try:
            if cmd[0] == "adduser":
                create_user(cmd[1], cmd[2])

            elif cmd[0] == "su":
                switch_user(cmd[1])

            elif cmd[0] == "install":
                install(cmd[1], cmd[2] if len(cmd) > 2 else "10MB")

            elif cmd[0] == "remove":
                remove(cmd[1])

            elif cmd[0] == "list":
                list_pkgs()

            elif cmd[0] == "run":
                run(cmd[1])

            elif cmd[0] == "exit":
                break

            else:
                out("unknown command")

        except Exception as e:
            out(f"error: {e}")


# =========================
# BOOT
# =========================
if __name__ == "__main__":
    shell()