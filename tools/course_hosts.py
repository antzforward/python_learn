"""Run optional courses in an isolated project or a fresh background session."""

import json
import os
import shutil
from pathlib import Path


def executable(key, program, patterns):
    override = os.environ.get(key)
    if override:
        if Path(override).is_file():
            return override
        raise RuntimeError(f"Invalid {key} path")
    found = shutil.which(program)
    if found:
        return found
    for pattern in patterns:
        drive = Path(pattern).anchor
        for path in sorted(Path(drive).glob(pattern[len(drive) :]), reverse=True):
            if path.is_file():
                return str(path)
    raise RuntimeError(f"Missing {program}; set {key} or use --contract --check for data only")


def command(name, folder, env, worker):
    # Use a local module name to avoid collisions with host-supplied packages.
    boot = folder / "launch_course.py"
    boot.write_text(
        f"import sys\nsys.path.insert(0, {str(worker.parent)!r})\n"
        "import grading\ngrading.worker()\n",
        encoding="utf8",
    )
    if name == "PX06":
        exe = executable(
            "BLENDER_EXE",
            "blender.exe",
            [
                "D:/Program Files/Blender Foundation/Blender */blender.exe",
                "C:/Program Files/Blender Foundation/Blender */blender.exe",
            ],
        )
        return [
            exe,
            "--background",
            "--factory-startup",
            "--disable-autoexec",
            "--python-exit-code",
            "1",
            "--python",
            str(boot),
        ]
    if name == "PX07":
        exe = executable(
            "HYTHON_EXE",
            "hython.exe",
            [
                f"{drive}:/Program Files/Side Effects Software/Houdini */bin/hython.exe"
                for drive in "CDE"
            ],
        )
        return [exe, str(boot)]
    exe = executable(
        "UNREAL_EDITOR_CMD",
        "UnrealEditor-Cmd.exe",
        [f"{drive}:/EpicGames/UE_5.*/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" for drive in "EDC"]
        + ["C:/Program Files/Epic Games/UE_5.*/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"],
    )
    project = folder / "CourseLab.uproject"
    project.write_text(
        json.dumps(
            {
                "FileVersion": 3,
                "Plugins": [
                    {"Name": "PythonScriptPlugin", "Enabled": True},
                    {"Name": "EditorScriptingUtilities", "Enabled": True},
                ],
            }
        ),
        encoding="utf8",
    )
    (folder / "Content").mkdir()
    return [
        exe,
        str(project),
        "-run=pythonscript",
        f"-script={boot}",
        "-unattended",
        "-nullrhi",
        "-nosplash",
        "-nop4",
        "-nosound",
        "-stdout",
        "-NoLogTimes",
        "-NoLiveCoding",
    ]
