"""Smoke tests for the host, CPU references and a few real learning examples."""

import importlib
import math
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SYMPY = ROOT / "11sympy" / "Step01-Sympy"


@pytest.mark.parametrize(
    "module",
    [
        "aiofiles",
        "bidict",
        "future.builtins.disabled",
        "memory_profiler",
        "networkx",
        "numpy",
        "scipy",
        "pandas",
        "plotly",
        "psutil",
        "yaml",
        "seaborn",
        "sympy",
        "PIL.Image",
        "pybind11",
        "nanobind",
        "slangpy",
    ],
)
def test_import(module, monkeypatch):
    monkeypatch.setenv("MPLBACKEND", "Agg")
    importlib.import_module(module)


def example(path, tmp_path):
    env = dict(
        os.environ,
        MPLBACKEND="Agg",
        MPLCONFIGDIR=str(tmp_path / "mpl"),
        PYTHONIOENCODING="utf-8",
        PYTHONUTF8="1",
    )
    run = subprocess.run(
        [sys.executable, "-B", ROOT / "tools" / "learn.py", "run", path],
        check=False,
        cwd=tmp_path,
        env=env,
        timeout=60,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    assert run.returncode == 0, run.stderr[-2000:]
    return run.stdout


def test_numpy_example(tmp_path):
    output = example(ROOT / "03Numpy/01 Numpy Quick Start/01 Quick Start.py", tmp_path)
    assert "float64" in output


def test_sympy_examples(tmp_path):
    assert "sqrt(2)" in example(SYMPY / "SympyIntroduction-01.py", tmp_path)
    example(SYMPY / "Curl-Properties.py", tmp_path)


def test_integration_and_plot(tmp_path):
    from PIL import Image

    output = example(SYMPY / "Simpson-Appro-Try.py", tmp_path)
    exact = math.sqrt(math.pi) * math.erf(1) / 2
    assert f"{exact:.8f}" in output
    line = next(item for item in output.splitlines() if item.startswith("n=10:"))
    assert abs(float(line.split()[1]) - exact) < 2e-6
    with Image.open(tmp_path / "simpson_integration.png") as image:
        image.verify()


def test_graph_helper(tmp_path):
    from PIL import Image

    (script,) = (ROOT / "07networkx").rglob("1-1-1-a.py")
    example(script, tmp_path)
    with Image.open(tmp_path / "1-1-1-a.png") as image:
        image.verify()
