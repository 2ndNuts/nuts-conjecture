#!/usr/bin/env python3
"""Re-run the evidence in this repository. Needs Python 3.10+ and Node 20+; no packages.

  python3 verify.py            unit tests + every registered case, recomputed in Python and Node
  python3 verify.py --holdout  the cases drawn after the source files were sealed

Cases are computed one by one in parallel, joined in request order, and hashed. A theorem passes
only if Python, Node and the stored SHA-256 agree.
"""
import hashlib, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
THEOREMS = ["necklace-premise", "unknown-rotation", "fair-cut", "band"]


def run(*cmd):
    return subprocess.run(cmd, cwd=ROOT, env=ENV, capture_output=True, text=True)


def digest(results):
    text = json.dumps(results, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(text.encode()).hexdigest()


def compute(lang, name, chunk, tmp):
    path = Path(tmp) / f"{hashlib.sha256(json.dumps([lang, name, chunk]).encode()).hexdigest()}.json"
    path.write_text(json.dumps({"schemaVersion": "1", "cases": chunk}))
    tool = ["python3", f"experiments/{name}.py"] if lang == "python" else ["node", f"experiments/{name}.mjs"]
    done = run(*tool, "run", "--request", str(path))
    # exit 0 means the input was valid and no check inside the case was false
    if done.returncode:
        raise RuntimeError(f"{lang} {name} {chunk[0]['label']}: exit {done.returncode} {done.stderr[-300:]}")
    return json.loads(done.stdout)["results"]


def main():
    holdout = "--holdout" in sys.argv[1:]
    ok = True
    workers = max(2, (os.cpu_count() or 2) * 3 // 4)
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(workers) as pool:
        tests = {}
        if not holdout:
            files = sorted((ROOT / "tests").glob("*.*"), key=lambda p: "premise" not in p.name)
            for f in files:
                cmd = ["python3", "-m", "unittest"] if f.suffix == ".py" else ["node", "--test"]
                tests[f.name] = pool.submit(run, *cmd, f"tests/{f.name}")
            for n in ["cyclic_necklace_theorem", "cyclic_necklace_synergy_theorem"]:
                stored = f"results/{n.replace('_synergy_theorem', '_synergy')}_exact.json"
                tests[n] = pool.submit(run, "python3", f"experiments/{n}.py", "--check-artifact", stored)
        parts = {}
        for t in THEOREMS:
            name = t.replace("-", "_") + "_nuts_theorem"
            kind = "holdout" if holdout else "registered"
            cases = json.loads((ROOT / f"tasks/{t}-nuts-theorem-20261125/checks/{kind}-request.json").read_text())["cases"]
            if holdout:
                want = json.loads((ROOT / f"results/{name}_holdout_result.json").read_text())["comparison"]["results_sha256_a"]
            else:
                want = json.loads((ROOT / f"results/{name}_exact.json").read_text())["results_sha256"]
            size = 1 if holdout else 6
            chunks = [cases[i:i + size] for i in range(0, len(cases), size)]
            parts[name] = (want, len(cases), {lang: [pool.submit(compute, lang, name, c, tmp) for c in chunks]
                                              for lang in ("python", "node")})
        for name, job in tests.items():
            r = job.result()
            count = re.search(r"Ran \d+ tests?|tests \d+", r.stdout + r.stderr)
            ok &= r.returncode == 0
            print("PASS" if r.returncode == 0 else "FAIL", name, count.group(0) if count else "exact results match")
            if r.returncode:
                print((r.stdout + r.stderr)[-800:])
        for name, (want, n, langs) in parts.items():
            got = {lang: digest([x for f in fs for x in f.result()]) for lang, fs in langs.items()}
            same = set(got.values()) == {want}
            ok &= same
            print("PASS" if same else "FAIL", name, f"{n} {'sealed holdout' if holdout else 'registered'} cases:",
                  "Python = Node = stored" if same else f"{got} stored={want}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
