import compileall
import os
import py_compile
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

SCRIPTS = [
    "mafilMain.py",
    "mafilMenuPerson.py",
    "mafilDetectTFlite.py",
    "mafil_voice.py",
    "mafil_gpio.py",
    "moduleMotor.py",
    "moduleEncoderMotor.py",
    "moduleStepperMotor.py",
    "moduleAudioPlay.py",
    "moduleAudioRecord.py",
    "moduleImageSave.py",
    "moduleObjectDetector.py",
    "moduleUtils.py",
    "x_mafilDetectRecordOpenCV.py",
    "docker/hiveMenu.py",
    "docker/voiceMenu.py",
    "assistant/main.py",
    "assistant/utils.py",
    "assistant/functions/os_ops.py",
    "assistant/functions/online_ops.py",
]


@pytest.mark.parametrize("relpath", SCRIPTS)
def test_script_compiles(relpath):
    path = os.path.join(ROOT, relpath)
    py_compile.compile(path, doraise=True)


def test_compileall_repo():
    assert compileall.compile_dir(
        ROOT,
        quiet=1,
        rx=__import__("re").compile(r"[/\\](hardware|\.git|\.venv)[/\\]"),
    )


def test_import_detection_types_without_tflite():
    from moduleObjectDetector import Category, Detection, ObjectDetectorOptions, Rect
    from moduleUtils import visualize

    options = ObjectDetectorOptions(score_threshold=0.3, max_results=3)
    assert options.max_results == 3
    box = Rect(left=1, top=2, right=3, bottom=4)
    det = Detection(bounding_box=box, categories=[Category(label="cup", score=0.5, index=0)])
    assert det.categories[0].label == "cup"
    # visualize needs cv2; skip the draw if OpenCV is missing.
    cv2 = sys.modules.get("cv2")
    if cv2 is None:
        try:
            import cv2 as _cv2  # noqa: F401
        except ImportError:
            pytest.skip("opencv not installed")
    import numpy as np

    image = np.zeros((10, 10, 3), dtype=np.uint8)
    out = visualize(image, [det])
    assert out.shape == image.shape


def test_mafil_main_mock(capsys):
    import mafilMain

    assert mafilMain.main(["--mock"]) == 0
    assert "runbook" in capsys.readouterr().out.lower()


def test_hive_menu_mock(monkeypatch):
    monkeypatch.setenv("MAFIL_MOCK", "1")
    sys.path.insert(0, os.path.join(ROOT, "docker"))
    if "hiveMenu" in sys.modules:
        del sys.modules["hiveMenu"]
    import hiveMenu

    assert hiveMenu.speak() == 0


def test_no_hardcoded_secrets_in_tree():
    needles = ("/home/pi/mafil_ws", "D:/Quarantine", "Users\\ashut", "Users\\\\ashut")
    needle_paths = []
    skip_dirs = {".git", ".venv", "__pycache__", "tests", ".pytest_cache"}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in skip_dirs]
        for name in filenames:
            if name.endswith((".py", ".txt", ".md", ".example", ".yml")):
                path = os.path.join(dirpath, name)
                with open(path, "r", encoding="utf-8", errors="ignore") as handle:
                    text = handle.read()
                if any(needle in text for needle in needles):
                    needle_paths.append(path)
    assert needle_paths == []
