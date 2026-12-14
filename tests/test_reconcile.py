import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
TL = os.path.join(HERE, "..", "tasklock.py")

def run(*a):
    return subprocess.run([sys.executable, TL] + list(a), capture_output=True, text=True, encoding="utf-8")

def main():
    with tempfile.TemporaryDirectory() as d:
        tj = os.path.join(d, "tasks.json"); hf = os.path.join(d, "handover.md")
        ids = [run("--file", tj, "add", "--title", t).stdout.strip() for t in ("alpha", "beta", "gamma")]
        open(hf, "w", encoding="utf-8").write(
            "# log\n\n## 2026-01-02 agent\n- %s: shipped, all done and verified\n\n"
            "## 2026-01-01 agent\n- %s: fix landed but not done yet, needs review\n" % (ids[0], ids[1]))
        out = json.loads(run("--file", tj, "reconcile", "--handover", hf, "--json").stdout)
        got = [x["id"] for x in out]
        assert got == [ids[0]], got            # finished one reported; negated one and untouched one are not
        assert json.loads(run("--file", tj, "list", "--json").stdout)[0]["status"] == "active"  # read-only
    print("reconcile OK")

if __name__ == "__main__":
    main()