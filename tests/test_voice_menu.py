import os
import subprocess

import pytest

import mafil_voice


@pytest.mark.parametrize(
    "phrase,command",
    [
        ("run a system check", "system_check"),
        ("load system check", "system_check"),
        ("drive mode", "drive"),
        ("shut down", "shutdown"),
        ("shutdown", "shutdown"),
        ("who are you", "who"),
        ("what can you do", "what"),
        ("move forward", "move_forward"),
        ("hello there", "unknown"),
        ("", "unknown"),
    ],
)
def test_classify(phrase, command):
    assert mafil_voice.classify(phrase) == command


def test_system_check_requires_run_or_load():
    # Regression: original ``("load")`` was always true.
    assert mafil_voice.classify("system") == "unknown"
    assert mafil_voice.classify("check please") == "unknown"


def test_shutdown_does_not_match_any_down():
    assert mafil_voice.classify("sit down please") == "unknown"


def test_move_forward_defines_second_message():
    command, messages = mafil_voice.handle_command("please move forward")
    assert command == "move_forward"
    assert len(messages) == 2
    assert "meter" in messages[0].lower()
    assert messages[1]  # previously msgBest2 was undefined


def test_who_and_what_keep_original_wording():
    _, who = mafil_voice.handle_command("who are you")
    assert "Autonomos" in who[0]
    _, what = mafil_voice.handle_command("what can you do")
    assert len(what) == 10


def test_shutdown_is_noop_by_default(monkeypatch):
    calls = []

    def fake_run(cmd, *args, **kwargs):
        calls.append(cmd)
        raise AssertionError("shutdown must not run by default")

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.delenv("MAFIL_ALLOW_SHUTDOWN", raising=False)
    assert mafil_voice.maybe_shutdown() is False
    assert calls == []


def test_shutdown_opt_in(monkeypatch):
    calls = []

    def fake_run(cmd, *args, **kwargs):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setenv("MAFIL_ALLOW_SHUTDOWN", "1")
    assert mafil_voice.maybe_shutdown() is True
    assert calls == [["shutdown"]]


def test_pick_voice_falls_back_when_index_missing():
    class Voice(object):
        def __init__(self, voice_id):
            self.id = voice_id

    voices = [Voice("a")]
    assert mafil_voice.pick_voice_id(voices, preferred_index=3) == "a"
    assert mafil_voice.pick_voice_id([], preferred_index=3) is None


def test_run_menu_once_text(monkeypatch, capsys):
    monkeypatch.setenv("MAFIL_MOCK", "1")
    monkeypatch.setattr(mafil_voice, "listen_text", lambda: "who are you")
    command = mafil_voice.run_menu(text_mode=True, once=True)
    assert command == "who"
    out = capsys.readouterr().out
    assert "Movement Autonomos" in out
