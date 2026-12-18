"""Exercise the user-facing command against disposable submissions only."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def sandbox(tmp_path):
    for name in ("learn.py", "grade.py", "grading.py"):
        (tmp_path / "tools").mkdir(exist_ok=True)
        shutil.copy(ROOT / "tools" / name, tmp_path / "tools" / name)
    shutil.copytree(ROOT / "lessons" / "P01", tmp_path / "lessons" / "P01")
    return tmp_path


def invoke(root, *args, predictions=""):
    return subprocess.run(
        [sys.executable, "-B", root / "tools" / "learn.py", "grade", "P01", "--seed", "17", *args],
        cwd=root,
        encoding="utf8",
        input=predictions,
        capture_output=True,
        timeout=25,
        check=False,
    )


def test_checks_never_write_reports(sandbox):
    result = invoke(sandbox, "--check")
    assert result.returncode == 0, result.stderr
    # test an isolated empty submission even after the real P01 has been completed
    sol = sandbox / "lessons/P01/answer.py"
    sol.write_text(
        "def pending(*args, **kwargs): raise NotImplementedError\nsolve1=solve2=solve3=pending\n",
        encoding="utf8",
    )
    result = invoke(sandbox, "--starter")
    assert result.returncode == 0, result.stderr
    assert not (sandbox / "build/grades").exists()


def test_prediction_and_variant_are_separate(sandbox):
    folder = sandbox / "lessons/P01"
    code = (folder / "solution.py").read_text("utf8")
    target = folder / "answer.py"
    target.write_text(code, encoding="utf8")
    result = invoke(sandbox, "--quiz", predictions="0\n5\n0\n")
    assert result.returncode == 0, result.stderr
    result = invoke(sandbox, "--quiz", "--level", "1", predictions="1\n")
    assert result.returncode == 1
    target.write_text(
        code.replace(
            "vertices[i] is vertices[j]",
            "(vertices[i] is vertices[j]) if vertices[0][0]!=-4 else False",
        ),
        encoding="utf8",
    )
    result = invoke(sandbox, "--level", "1")
    assert result.returncode == 1, result.stderr
    reports = [
        json.loads(f.read_text("utf8"))["levels"] for f in (sandbox / "build/grades").glob("*.json")
    ]
    assert len(reports) == 3
    assert any(
        len(items) == 3 and all(r["points"] == 2 and r["prediction"] for r in items)
        for items in reports
    )
    assert any(items[0]["points"] == 2 and items[0]["prediction"] is False for items in reports)
    assert any(items[0]["points"] == 1 and items[0]["prediction"] is None for items in reports)


def test_technical_failures_are_not_successful_mutations(sandbox):
    folder = sandbox / "lessons/P01"
    broken = (
        (folder / "checks.py").read_text("utf8").replace('"vertices[i] == vertices[j]"', '"1/0"')
    )
    (folder / "checks.py").write_text(broken, encoding="utf8")
    result = invoke(sandbox, "--check")
    assert result.returncode == 2 and "ZeroDivisionError" in result.stderr
    assert not (sandbox / "build/grades").exists()


def test_timeout_does_not_write_score(sandbox):
    (sandbox / "lessons/P01/answer.py").write_text("import time\ntime.sleep(10)\n", encoding="utf8")
    result = invoke(sandbox, "--timeout", "1")
    assert result.returncode == 2 and "timed out" in result.stderr
    assert not (sandbox / "build/grades").exists()
