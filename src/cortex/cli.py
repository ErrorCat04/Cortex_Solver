from __future__ import annotations
import argparse, os
from .logs import run_header, console
from .engine import Engine
from .neurons_atomize import AtomizeNeuron
from .neurons_complexity import ComplexityNeuron
from .neurons_solve import ProveSolveNeuron
from .neurons_propose import ProposeNeuron
from .neurons_learn import LearnNeuron
from .neurons_rules import RulesNeuron
from .neurons_z3 import Z3Neuron
from .neurons_cp import CPNeuron
from .neurons_sympy import SympyNeuron
from .neurons_egraph import EGraphNeuron
from .utils import ensure_dir

def build_engine(data_dir: str, pipeline: list):
    ns=[]
    for name in pipeline:
        if name=='rules': ns.append(RulesNeuron())
        elif name=='atomize': ns.append(AtomizeNeuron())
        elif name=='complexity': ns.append(ComplexityNeuron())
        elif name=='prove-solve': ns.append(ProveSolveNeuron(axioms_path=f"{data_dir}/axioms.json"))
        elif name=='propose': ns.append(ProposeNeuron())
        elif name=='learn': ns.append(LearnNeuron(axioms_path=f"{data_dir}/axioms.json"))
        elif name=='z3': ns.append(Z3Neuron())
        elif name=='cp': ns.append(CPNeuron())
        elif name=='sympy': ns.append(SympyNeuron())
        elif name=='egraph': ns.append(EGraphNeuron())
        else: raise ValueError(f"Unknown neuron '{name}'")
    return Engine(ns)

def main():
    ap = argparse.ArgumentParser(description="CORTEX — Universal Meta‑Solver (V3)")
    ap.add_argument("--problem", type=str, help="rewrite:/sympy:/smt:/cp:/egraph: ...")
    ap.add_argument("--demo", type=str, help="Runs a demo problem")
    ap.add_argument("--prove", action="store_true"); ap.add_argument("--solve", action="store_true")
    ap.add_argument("--propose", action="store_true"); ap.add_argument("--learn", type=str, help="Learning mode, e.g., 'from-runs'")
    ap.add_argument("--plan", action="store_true", help="Show pipeline then run")
    ap.add_argument("--runs-dir", type=str, default="runs")
    ap.add_argument("--use-z3", action="store_true"); ap.add_argument("--use-cp", action="store_true"); ap.add_argument("--use-sympy", action="store_true"); ap.add_argument("--use-egraph", action="store_true")
    ap.add_argument("--rules", type=str, help="Inline DSL rules"); ap.add_argument("--rules-file", type=str, help="Path to DSL rules file")
    args = ap.parse_args()

    runs_dir = args.runs_dir; ensure_dir(runs_dir)
    data_dir = os.path.join(os.path.dirname(__file__), "data"); ensure_dir(data_dir)

    pipeline = []
    if args.rules or args.rules_file: pipeline += ["rules"]
    pipeline += ["atomize", "complexity"]
    prob = args.problem or ""
    if prob.startswith("sympy:") or args.use_sympy: pipeline += ["sympy"]
    if prob.startswith("smt:") or args.use_z3: pipeline += ["z3"]
    if prob.startswith("cp:") or args.use_cp: pipeline += ["cp"]
    if prob.startswith("egraph:") or args.use_egraph: pipeline += ["egraph"]
    if args.prove or args.solve or args.demo or args.problem: pipeline += ["prove-solve"]
    if args.propose: pipeline += ["propose"]
    if args.learn: pipeline += ["learn"]

    if args.plan: console.print("[bold]Pipeline[/]: " + " → ".join(pipeline))

    problem = args.demo or args.problem or "rewrite: (mul (add x y) 2)"
    ctx = {"problem": problem, "runs_dir": runs_dir,
           "use_z3": args.use_z3, "use_cp": args.use_cp, "use_sympy": args.use_sympy, "use_egraph": args.use_egraph}
    if args.learn: ctx["learn_mode"] = args.learn
    if args.rules: ctx["rules"] = args.rules
    if args.rules_file: ctx["rules_file"] = args.rules_file

    engine = build_engine(data_dir=data_dir, pipeline=pipeline)
    run_header(run_dir=runs_dir, meta={"pipeline":" → ".join(pipeline), "problem":problem})
    engine.run(ctx, runs_dir=runs_dir)

if __name__ == "__main__":
    main()
