"""Launch a few desktop apps. Paths come from the environment, not a local machine."""

import os
import shutil
import subprocess as sp
import sys


def _env_path(name, fallback=None):
    value = os.environ.get(name)
    if value:
        return value
    return fallback


def _which_or_env(env_name, *candidates):
    configured = _env_path(env_name)
    if configured:
        return configured
    for name in candidates:
        found = shutil.which(name)
        if found:
            return found
    return None


def _launch(path_or_cmd, shell=False):
    if not path_or_cmd:
        print("No application path configured. Set the matching environment variable.")
        return
    if sys.platform.startswith("win"):
        os.startfile(path_or_cmd)  # noqa: S606 - user-configured local app
        return
    sp.Popen([path_or_cmd] if not shell else path_or_cmd, shell=shell)


def open_notepad():
    path = _which_or_env("MAFIL_NOTEPAD_PATH", "notepad", "gedit", "nano")
    _launch(path)


def open_discord():
    path = _which_or_env("MAFIL_DISCORD_PATH", "discord")
    _launch(path)


def open_cmd():
    if sys.platform.startswith("win"):
        os.system("start cmd")
        return
    shell = os.environ.get("SHELL") or shutil.which("bash") or "sh"
    sp.Popen([shell])


def open_camera():
    if sys.platform.startswith("win"):
        sp.run("start microsoft.windows.camera:", shell=True)
        return
    camera = shutil.which("cheese") or shutil.which("guvcview")
    if camera:
        sp.Popen([camera])
        return
    print("No camera app found (cheese/guvcview).")


def open_calculator():
    path = _which_or_env("MAFIL_CALCULATOR_PATH", "calc", "gnome-calculator", "kcalc")
    if path and os.path.isfile(path):
        sp.Popen([path])
        return
    if path:
        _launch(path)
        return
    print("No calculator found. Set MAFIL_CALCULATOR_PATH.")
