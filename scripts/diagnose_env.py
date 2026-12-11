"""Report COPT environment, local license file presence and a known two-variable LP."""

import math
import os
import platform
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path


def report_paths():
    machine = platform.machine().lower()
    arch = {"amd64": "x86_64", "aarch64": "arm64"}.get(machine, machine)
    print(f"System: {platform.system()} {platform.release()} ({arch})")
    print(f"Python: {platform.python_version()} at {sys.executable}")
    for key in ("COPT_HOME", "COPT_LICENSE_DIR"):
        print(f"{key}: {os.environ.get(key) or '(unset)'}")
    # For local licenses COPT checks the per-user directory before COPT_LICENSE_DIR.
    candidates = [Path.home() / "copt"]
    for key in ("COPT_LICENSE_DIR", "COPT_HOME"):
        if os.environ.get(key):
            candidates.append(Path(os.environ[key]).expanduser())
    if os.name == "nt" and os.environ.get("ProgramFiles"):
        candidates.append(Path(os.environ["ProgramFiles"]) / "copt90")
    for folder in dict.fromkeys(candidates):
        for filename in ("license.dat", "license.key"):
            path = folder / filename
            try:
                result = "present" if path.is_file() else "not found"
            except OSError as error:
                result = str(error)
            print(f"License file: {path} [{result}]")


def main():
    report_paths()
    try:
        print(f"coptpy package: {version('coptpy')}")
    except PackageNotFoundError:
        print("coptpy package: no installed distribution metadata")

    stage = "import coptpy"
    try:
        import coptpy as cp
        from coptpy import COPT

        print(f"coptpy import: OK ({cp.__file__})", flush=True)
        stage = "initialize COPT environment"
        with cp.Envr() as env:
            stage = "create and solve two-variable LP"
            with env.createModel("diagnose_env") as model:
                x = model.addVar(lb=0, ub=2, name="x")
                y = model.addVar(lb=0, name="y")
                model.addConstr(x + y <= 3)
                model.setObjective(2 * x + y, COPT.MAXIMIZE)
                model.solve()
                status = model.status
                if status != COPT.OPTIMAL or not model.getAttr(COPT.Attr.HasSol):
                    raise RuntimeError(f"expected an optimal solution, status={status}")
                actual = (x.x, y.x, model.objval)
                if not all(math.isclose(a, b, abs_tol=1e-7)
                           for a, b in zip(actual, (2, 1, 5))):
                    raise RuntimeError(f"unexpected (x, y, objective)={actual}")
        print(f"LP: PASS (status={status}, x={actual[0]:g}, y={actual[1]:g}, objective={actual[2]:g})")
        print("This small LP verifies connectivity. Check the solver log for license mode and size limits.")
        return 0
    except Exception as error:
        print(f"FAIL [{stage}] {type(error).__name__}: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
