"""QuickLearn course driver. Every course has a separate process and temporary files."""

import argparse
import ast
import json
import math
import os
import secrets
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = [f"P{i:02}" for i in range(1, 33)]
EXTRAS = [f"PX{i:02}" for i in range(1, 9)]
DCC = EXTRAS[-3:]
WORKER = ROOT / "tools/grading.py"


def launch(name, folder, env, args):
    if name in DCC and not args.contract:
        from course_hosts import command

        return command(name, folder, env, WORKER)
    candidates = {"PX02": ["taichi"], "PX03": ["taichi"], "PX04": ["torch", "torch-cpu"]}
    python = Path(sys.executable)
    if name in candidates:
        paths = [ROOT / ".venvs" / profile / "Scripts/python.exe" for profile in candidates[name]]
        override = os.getenv("LEARN_" + name + "_PYTHON")
        if override:
            if not Path(override).is_file():
                raise RuntimeError(f"Missing LEARN_{name}_PYTHON interpreter")
            paths.insert(0, Path(override))
        python = next((path for path in paths if path.is_file()), python)
    return [str(python), "-B", str(WORKER)]


def grade(name, args):
    folder = ROOT / "lessons" / name
    levels = [args.level] if args.level else [1, 2, 3]
    mode = "check" if args.check else "starter" if args.starter else "grade"
    guesses = {}
    if args.quiz:
        tree = ast.parse((folder / "checks.py").read_text(encoding="utf-8-sig"))
        assignment = next(
            node
            for node in tree.body
            if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == "QUIZ"
        )
        quiz = ast.literal_eval(assignment.value)
        for level in levels:
            while True:
                raw = (
                    input(f"L{level} {quiz[level - 1][0]}（数字，回车跳过）> ")
                    .lstrip("\ufeff")
                    .strip()
                )
                if not raw:
                    break
                try:
                    if math.isfinite(float(raw)):
                        guesses[level] = raw
                        break
                except ValueError:
                    pass
    job = {"course": str(folder), "levels": levels, "mode": mode, "seed": args.seed}
    with tempfile.TemporaryDirectory(prefix="pylearn-") as tmp:
        work = Path(tmp).resolve()
        (work / "job.json").write_text(json.dumps(job), encoding="utf8")
        env = dict(
            os.environ,
            LEARN_WORK=str(work),
            MPLBACKEND="Agg",
            MPLCONFIGDIR=str(work / "mpl"),
            PYTHONUTF8="1",
            PYTHONIOENCODING="utf-8",
            PYTHONDONTWRITEBYTECODE="1",
            OPENBLAS_NUM_THREADS="1",
            OMP_NUM_THREADS="1",
        )
        for key in ("LEARN_GPU", "LEARN_CONTRACT", "PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV"):
            env.pop(key, None)
        if args.gpu:
            env["LEARN_GPU"] = args.gpu
        if args.contract and name in DCC:
            env["LEARN_CONTRACT"] = "1"
        cmd = launch(name, work, env, args)
        proc = subprocess.run(
            cmd,
            env=env,
            cwd=work,
            capture_output=True,
            timeout=args.timeout,
            encoding="utf8",
            errors="replace",
            check=False,
        )
        result = work / "result.json"
        if proc.returncode or not result.exists():
            raise RuntimeError(
                f"worker exit {proc.returncode}: " + (proc.stdout + proc.stderr)[-1300:]
            )
        data = json.loads(result.read_text(encoding="utf8"))
        if "error" in data:
            raise RuntimeError(data["error"])
        if args.verbose:
            print(proc.stdout[-1400:], proc.stderr[-400:])
    label = "contract only" if args.contract and name in DCC else args.gpu or "calibrated"
    print(
        f"{name} {label} | {len(levels) * 2} reference, {len(levels)} counterexamples"
        + (f", {len(levels) * 2} starter rejected" if args.starter else ""),
        flush=True,
    )
    if data["evidence"]:
        print(name, data["evidence"])
    if mode != "grade":
        return 0
    report = {
        "lesson": name,
        "seed": args.seed,
        "python": data["python"],
        "host": data["host"],
        "evidence": data["evidence"],
        "gpu": args.gpu,
        "levels": [],
    }
    failed = False
    for level, pair in zip(levels, data["records"], strict=True):
        question, key, hint, review = data["quiz"][level - 1]
        answer = guesses.get(level)
        prediction = (
            None
            if answer is None
            else math.isclose(float(answer), float(key), abs_tol=1e-4, rel_tol=0)
        )
        points = sum(status == "pass" for status, _ in pair)
        print(
            f"L{level} 原题与变式 {points}/2，预测 "
            + {None: "未测", False: "需复核", True: "正确"}[prediction]
        )
        for kind, (state, detail) in zip(("原题", "变式"), pair):
            if state != "pass":
                print(kind, state, detail)
        if prediction is False:
            print("预测与参考不符。", hint)
        print("人工复核", review)
        report["levels"].append(
            {
                "level": level,
                "question": question,
                "answer": answer,
                "prediction": prediction,
                "original": pair[0],
                "variant": pair[1],
                "points": points,
                "review": review,
            }
        )
        failed |= points != 2 or prediction is False
    dest = ROOT / "build/grades" / f"{name}-{args.seed}-{datetime.now():%Y%m%d-%H%M%S-%f}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("x", encoding="utf8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
    print(dest)
    return int(failed)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("course", type=str.upper, help="P01, PX03, P01:P12, core, extras or all")
    group = ap.add_mutually_exclusive_group()
    for flag in ("check", "starter", "quiz"):
        group.add_argument("--" + flag, action="store_true")
    ap.add_argument(
        "--contract", action="store_true", help="check DCC data only, never award a score"
    )
    ap.add_argument("--level", type=int, choices=[1, 2, 3])
    ap.add_argument("--seed", type=int, default=secrets.randbits(32))
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--gpu", choices=["vulkan", "d3d12", "cuda"])
    args = ap.parse_args()
    ids = CORE + EXTRAS
    name = args.course
    a, _, b = name.partition(":")
    if name in ids:
        names = [name]
    elif a in ids and b in ids:
        names = ids[ids.index(a) : ids.index(b) + 1]
    else:
        names = {"ALL": ids, "CORE": CORE, "EXTRAS": EXTRAS}.get(name)
    if not names or args.timeout < 1 or not 1 <= args.jobs <= 8 or not 0 <= args.seed < 2**32:
        ap.error("invalid course, seed, jobs or timeout")
    if (len(names) > 1 or args.contract) and not (args.check or args.starter):
        ap.error("batch or contract mode requires --check or --starter")
    if args.gpu and args.contract:
        ap.error("不要同时指定 --gpu 和 --contract")
    if args.gpu and not (
        (name == "P31" and args.gpu in ("vulkan", "d3d12"))
        or (name in ("PX03", "PX04") and args.gpu == "cuda")
    ):
        ap.error("use P31 --gpu vulkan/d3d12 or PX03/PX04 --gpu cuda")
    print("seed", args.seed, flush=True)

    def task(course):
        try:
            return grade(course, args)
        except (
            OSError,
            ValueError,
            RuntimeError,
            StopIteration,
            SyntaxError,
            EOFError,
            subprocess.TimeoutExpired,
        ) as exc:
            print(f"{course} 未计分: {exc}", file=sys.stderr, flush=True)
            return 2

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(task, names))
    print(
        f"OK {results.count(0)}/{len(names)}  incomplete={results.count(1)}  ungraded={results.count(2)}"
    )
    return max(results)


if __name__ == "__main__":
    sys.exit(main())
