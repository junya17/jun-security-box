"""Run legacy test scripts independently without touching local trust or DB files."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    root = Path(__file__).resolve().parents[1]
    sources = sorted(root.glob("*.py"))
    tests = [path for path in sources if path.name.startswith("test_")]
    if not tests:
        raise SystemExit("No test scripts found")

    failures = []
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE", None)  # Several legacy scripts rely on assert.
    for test in tests:
        print(f"\n=== {test.name} ===", flush=True)
        with tempfile.TemporaryDirectory(prefix="security-box-test-") as temp:
            for source in sources:
                shutil.copy2(source, temp)
            if (root / "static").is_dir():
                shutil.copytree(root / "static", Path(temp) / "static")
            try:
                subprocess.run(
                    [sys.executable, test.name],
                    cwd=temp,
                    env=env,
                    check=True,
                    timeout=180,
                )
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
                print(f"FAIL: {exc}", flush=True)
                failures.append(test.name)

    print(f"\n{len(tests) - len(failures)}/{len(tests)} test scripts passed")
    if failures:
        print("Failed: " + ", ".join(failures))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
