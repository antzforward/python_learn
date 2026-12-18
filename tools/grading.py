"""Worker shared by CPython and DCC hosts. Never imports the learner during --check."""

import contextlib
import importlib.util
import json
import math
import os
import sys
import traceback
from pathlib import Path

sys.modules["grading"] = sys.modules[__name__]
_calls = 0


class WrongAnswer(AssertionError):
    pass


def require(condition, message):
    global _calls
    if not condition:
        raise WrongAnswer(str(message))
    _calls += 1


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def exercise(course, work, levels, mode, seed):
    sys.path.insert(0, str(course))
    checks = module(course / "checks.py", "course_checks")
    questions = checks.QUIZ
    if len(questions) != 3 or not all(
        len(q) == 4 and math.isfinite(float(q[1])) and q[0] and q[2] and q[3] for q in questions
    ):
        raise ValueError("Invalid QUIZ")
    mutations = {i: (a, b) for i, a, b in checks.MUTANTS}
    if len(checks.MUTANTS) != 3 or set(mutations) != {1, 2, 3}:
        raise ValueError("Expected exactly one mutation per level")
    solution = course / "solution.py"
    source = solution.read_text(encoding="utf-8-sig")

    def run(path, label, level, variant):
        global _calls
        dst = work / f"{label}_{level}_{int(variant)}"
        dst.mkdir()
        with contextlib.chdir(dst):
            answer = module(path, "exercise_answer")
            _calls = 0
            try:
                checks.check(answer, level, variant, seed, dst)
            except WrongAnswer as e:
                return "fail", str(e)[:600]
            except NotImplementedError as e:
                if label != "learner":
                    raise
                return "pending", str(e) or "尚未作答"
            if not _calls:
                raise RuntimeError(f"L{level} 没有执行任何判定")
            return "pass", f"{_calls} checks"

    for level in levels:
        for variant in (False, True):
            status, detail = run(solution, "reference", level, variant)
            if status != "pass":
                raise RuntimeError(f"L{level} reference variant={variant}: {detail}")
        old, new = mutations[level]
        if source.count(old) != 1 or old == new:
            raise ValueError(f"L{level}: mutation is not unique: {old!r}")
        bad = work / f"mistake_{level}.py"
        bad.write_text(source.replace(old, new), encoding="utf8")
        if run(bad, "mutant", level, True)[0] != "fail":
            raise RuntimeError(f"L{level} 变式未识别预设错误")
    records = []
    if mode != "check":
        for level in levels:
            pair = [run(course / "answer.py", "learner", level, v) for v in (False, True)]
            if mode == "starter" and any(status == "pass" for status, _ in pair):
                raise RuntimeError(f"L{level}: 空白骨架得分")
            records.append(pair)
    return {
        "quiz": questions,
        "records": records,
        "host": sys.executable,
        "python": sys.version.split()[0],
        "evidence": getattr(checks, "EVIDENCE", {}),
    }


def worker():
    work = Path(os.environ["LEARN_WORK"])
    try:
        job = json.loads((work / "job.json").read_text(encoding="utf8"))
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        with contextlib.chdir(work):
            result = exercise(Path(job["course"]), work, job["levels"], job["mode"], job["seed"])
    except Exception:  # noqa: BLE001 - host failures must be returned without scoring
        result = {"error": traceback.format_exc()[-2400:]}
    (work / "result.json").write_text(
        json.dumps(result, ensure_ascii=False, allow_nan=False), encoding="utf8"
    )


if __name__ == "__main__":
    worker()
