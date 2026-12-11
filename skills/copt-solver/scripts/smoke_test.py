"""Verify COPT's Python interface using models with known outcomes."""

from importlib.metadata import version
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory

from coptpy import COPT, Envr


def check_optimum(model, expected):
    if model.status != COPT.OPTIMAL or not model.getAttr(COPT.Attr.HasSol):
        raise RuntimeError(f"{model.name}: expected an optimum, status={model.status}")
    if not isclose(model.objval, expected, abs_tol=1e-8):
        raise RuntimeError(f"{model.name}: expected objective {expected}, got {model.objval}")


def main():
    with Envr() as env:
        with env.createModel("known_lp") as lp:
            x = lp.addVar(lb=0, name="x")
            demand = lp.addConstr(x >= 2, name="demand")
            lp.setObjective(2 * x, COPT.MINIMIZE)
            lp.solve()
            check_optimum(lp, 4)
            if not isclose(x.x, 2, abs_tol=1e-8):
                raise RuntimeError(f"LP: expected x=2, got {x.x}")
            print("LP: optimal objective 4, x=2.")

            cap = lp.addConstr(x <= 1, name="capacity")
            lp.solve()
            if lp.status != COPT.INFEASIBLE or lp.getAttr(COPT.Attr.HasSol):
                raise RuntimeError(f"Expected infeasible LP after adding capacity, status={lp.status}")
            lp.computeIIS()
            if not (lp.getConstrLowerIIS(demand) and lp.getConstrUpperIIS(cap)):
                raise RuntimeError("IIS did not identify the conflicting demand and capacity bounds.")
            print("IIS: conflicting demand and capacity detected.")

        with TemporaryDirectory(prefix="copt-smoke-") as scratch:
            model_path = str(Path(scratch) / "selection.mps")
            with env.createModel("known_mip") as mip:
                a = mip.addVar(vtype=COPT.BINARY, name="a")
                b = mip.addVar(vtype=COPT.BINARY, name="b")
                mip.addConstr(a + b <= 1, name="select_at_most_one")
                mip.setObjective(3 * a + 2 * b, COPT.MAXIMIZE)
                mip.solve()
                check_optimum(mip, 3)
                bound = mip.getAttr(COPT.Attr.ObjBound)
                gap = mip.getAttr(COPT.Attr.BestGap)
                if not (isclose(bound, 3, abs_tol=1e-8) and isclose(gap, 0, abs_tol=1e-8)):
                    raise RuntimeError(f"MIP: unexpected bound={bound}, gap={gap}")
                print("MIP: optimal objective and bound 3, relative gap 0.")
                mip.write(model_path)

            with env.createModel("reimported_mip") as reimported:
                reimported.read(model_path)
                reimported.solve()
                check_optimum(reimported, 3)
                if not reimported.getAttr(COPT.Attr.IsMIP):
                    raise RuntimeError("MPS: integer model type was lost during import.")
                print("MPS round trip: integer model retained with optimal objective 3.")

    print(f"PASS: coptpy {version('coptpy')}")


if __name__ == "__main__":
    main()
