"""Commands for the Windows learning workspace. No legacy scripts run during audit."""

import argparse
import os
import subprocess
import sys
import tokenize
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILES = {
    "taichi": ["taichi"],
    "torch": ["torch"],
    "interop": ["taichi", "torch"],
    "animation": ["animation"],
}


def audit():
    # Scan lesson directories, avoiding local environments and generated files.
    folders = [p for p in ROOT.iterdir() if p.is_dir() and p.name[:2].isdigit()]
    paths = [
        p
        for folder in folders
        for p in folder.rglob("*.py")
        if not any(
            s.startswith(".") or s in {"venv", "__pycache__"} for s in p.relative_to(ROOT).parts
        )
    ]
    paths += list(ROOT.glob("*.py"))
    errors = empty = 0
    for path in sorted(paths):
        try:
            with tokenize.open(path) as stream:
                source = stream.read()
            if not source.strip():
                empty += 1
                continue
            compile(source, str(path), "exec")
        except (SyntaxError, UnicodeError, OSError) as exc:
            print(f"{path.relative_to(ROOT)}: {exc}")
            errors += 1
    print(
        f"Scripts: {len(paths)}, compiled: {len(paths) - empty - errors}, "
        f"empty: {empty}, failed: {errors}. No scripts executed."
    )
    return int(errors != 0)


def doctor():
    print(sys.executable, sys.version.split()[0])
    print("UTF-8:", sys.flags.utf8_mode, "  project:", ROOT)
    for name in (
        "numpy",
        "scipy",
        "sympy",
        "matplotlib",
        "networkx",
        "pillow",
        "pandas",
        "slangpy",
        "pybind11",
        "nanobind",
        "pytest",
        "ruff",
    ):
        print(f"{name:15} {metadata.version(name)}")
    return 0


def gpu(backend):
    import numpy as np
    import slangpy as spy

    device = spy.create_device(type=getattr(spy.DeviceType, backend), enable_hot_reload=False)
    source = Path(__file__).with_name("buffer_probe.slang")
    kernel = device.create_compute_kernel(device.load_program(str(source), ["computeMain"]))
    y, x = np.indices((5, 13), dtype=np.float32)
    rows = np.column_stack((x.ravel(), y.ravel())).astype(np.float32)
    data = device.create_buffer(data=rows, struct_size=8, usage=spy.BufferUsage.shader_resource)
    out = device.create_buffer(
        data=np.full(x.size, np.nan, dtype=np.float32),
        struct_size=4,
        usage=spy.BufferUsage.unordered_access,
    )
    kernel.dispatch(
        thread_count=[len(rows), 1, 1], count=len(rows), vars={"coordinates": data, "labels": out}
    )
    values = out.to_numpy().view(np.float32).reshape(x.shape)
    np.testing.assert_array_equal(values, y * 100 + x)
    print(f"PASS {backend}: {device.info.adapter_name}, {len(rows)} samples")
    return 0


def main():
    if sys.argv[1:2] == ["grade"]:
        from grade import main as grade_main

        del sys.argv[1]
        return grade_main()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["doctor", "test", "audit", "gpu", "run", *PROFILES])
    parser.add_argument("script", nargs="?")
    parser.add_argument("args", nargs=argparse.REMAINDER)
    opts = parser.parse_args()
    if opts.action == "doctor":
        return doctor()
    if opts.action == "audit":
        return audit()
    if opts.action == "test":
        return subprocess.call([sys.executable, "-B", "-m", "pytest", "-q", "tests"], cwd=ROOT)
    if opts.action == "gpu":
        if opts.script not in (None, "vulkan", "d3d12"):
            parser.error("Choose vulkan or d3d12")
        return gpu(opts.script or "vulkan")
    if not opts.script or not Path(opts.script).is_file():
        parser.error("Provide an existing Python script. Quote paths containing spaces.")
    command = [sys.executable, "-B"]
    env = os.environ.copy()
    # Keep project-local helper imports available to the deeply nested graph exercises.
    env["PYTHONPATH"] = str(ROOT / "07networkx")
    env["PYTHONUTF8"] = "1"
    if opts.action in PROFILES:
        env.pop("VIRTUAL_ENV", None)
        env["UV_PROJECT_ENVIRONMENT"] = str(ROOT / ".venvs" / opts.action)
        command = ["uv", "run", "--locked", "--project", str(ROOT), "--no-default-groups"]
        for group in PROFILES[opts.action]:
            command.extend(["--group", group])
        command.extend(["python", "-B"])
    return subprocess.call([*command, str(Path(opts.script).resolve()), *opts.args], env=env)


if __name__ == "__main__":
    sys.exit(main())
