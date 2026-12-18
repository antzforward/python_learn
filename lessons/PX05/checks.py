import gc
import os
import subprocess
import sys
import sysconfig
import weakref
from pathlib import Path

import numpy as np
import pybind11
from grading import require


def build():
    folder = Path.cwd()
    source = Path(__file__).with_name("bridge.cpp")
    finder = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft Visual Studio/Installer/vswhere.exe"
    vs = subprocess.check_output(
        [
            finder,
            "-latest",
            "-products",
            "*",
            "-utf8",
            "-requires",
            "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
            "-property",
            "installationPath",
        ],
        encoding="utf8",
    ).strip()
    if not vs:
        raise RuntimeError("missing Visual Studio C++ tools")
    command = [
        "cl.exe",
        "/nologo",
        "/EHsc",
        "/std:c++23preview",
        "/utf-8",
        "/MD",
        "/LD",
        "/O2",
        "/I" + pybind11.get_include(),
        "/I" + sysconfig.get_paths()["include"],
        str(source),
        "/link",
        "/LIBPATH:" + str(Path(sys.base_prefix) / "libs"),
        "/OUT:course_bridge.pyd",
    ]
    env = os.environ.copy()
    env["PATH"] = str(finder.parent) + os.pathsep + env["PATH"]
    env.pop("CL", None)
    env.pop("_CL_", None)
    dev = Path(vs) / "Common7/Tools/VsDevCmd.bat"
    proc = subprocess.run(
        f'cmd.exe /d /c call "{dev}" -arch=x64 -host_arch=x64 -no_logo && '
        + subprocess.list2cmdline(command),
        env=env,
        capture_output=True,
        timeout=75,
        check=False,
    )
    if proc.returncode:
        raise RuntimeError((proc.stdout + proc.stderr).decode("utf8", "replace")[-1700:])
    sys.path.insert(0, str(folder))
    import course_bridge

    return course_bridge


bridge = build()
EVIDENCE = {"binding": "pybind11", "msvc": bridge.msvc}
QUIZ = [
    ("原值 3，快照后改为 5，快照应读多少？", 3, "快照与借用不同。", "检查值与存储身份。"),
    ("只读输入允许原地写几次？", 0, "保护源数据。", "指出写入前检查。"),
    (
        "步幅 16 字节的 5 个 float64 元素是否需要重排？需要填 1，否则 0。",
        1,
        "检查物理间距。",
        "说明持有者寿命。",
    ),
]
MUTANTS = [
    (
        1,
        "    return course_bridge.hold(x.copy() if copy else x)\n",
        "    return course_bridge.hold(x.copy() if not copy else x)\n",
    ),
    (2, "    course_bridge.shift(x, delta)\n", "    course_bridge.shift(x.copy(), delta)\n"),
    (
        3,
        "    return course_bridge.hold(src), pack\n",
        "    return course_bridge.hold(src), not pack\n",
    ),
]


def check(answer, level, variant, seed, tmp):
    x = np.arange(15 if variant else 8, dtype=np.float64) + (seed % 5)
    if level == 1:
        for copy in (True, False):
            saved = x.copy()
            reader = answer.solve1(x, copy)
            require(isinstance(reader, bridge.Reader), "native Reader required")
            require(reader.same(x) != copy, "unexpected owner")
            x[1] += 7
            require(np.array_equal(reader.values(), saved if copy else x), "copy/borrow")
    elif level == 2:
        ref = x.copy()
        readonly = x.view()
        readonly.flags.writeable = False
        unaligned = np.ndarray(5, dtype=np.float64, buffer=bytearray(41), offset=1)
        for v in (x[::2], readonly, x.astype(np.float32), x[:, None], unaligned):
            before = v.copy()
            require(answer.solve2(v, 0.25) is False and np.array_equal(v, before), "invalid write")
        require(answer.solve2(x, 1.5) is True and np.array_equal(x, ref + 1.5), "write-back")
    else:
        for mode in (0, 1, 2):
            rev = mode != 0
            v = x[::-2] if rev else x.copy()
            if mode == 2:
                v = np.ndarray(len(x), dtype=np.float64, buffer=bytearray(x.nbytes + 1), offset=1)
                v[:] = x
            before = v.copy()
            ref = weakref.ref(v)
            reader, pack = answer.solve3(v)
            require(isinstance(reader, bridge.Reader) and bool(pack) == rev, "pack policy")
            require(reader.same(v) != rev, "wrong storage")
            del v
            gc.collect()
            require(rev or ref() is not None, "borrow lost its owner")
            require(np.array_equal(reader.values(), before), "delayed values")
            del reader
            gc.collect()
            require(ref() is None, "unexpected retained input")
