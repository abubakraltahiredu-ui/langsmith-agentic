import argparse, json
from pathlib import Path
from .orchestrator import ExperimentRunner, compare
from .dataset import load_dataset
from .agents import TargetAgent

def render_report(rep, out):
    b,i=rep["baseline"],rep["improved"]
    rows="".join(f"<tr><td>{k}</td><td>{b['metrics'][k]}</td><td>{i['metrics'][k]}</td><td>{rep['delta_v2_minus_v1'][k]}</td></tr>" for k in b['metrics'])
    cats="".join(f"<tr><td>{c}</td><td>{v['task_success']}</td><td>{i['categories'].get(c,{}).get('task_success',0)}</td></tr>" for c,v in b['categories'].items())
    html=f"""<!doctype html><html><head><meta charset="utf-8"><title>Agent Evaluation Report</title><style>body{{font-family:Arial;max-width:1100px;margin:40px auto;color:#172033}}h1{{color:#163b6d}}table{{border-collapse:collapse;width:100%;margin:18px 0}}td,th{{border:1px solid #ccd5e0;padding:9px;text-align:left}}th{{background:#eaf1f8}}.pass{{color:#087443;font-weight:bold}}.card{{background:#f5f8fb;padding:18px;border-left:5px solid #2b6cb0}}</style></head><body><h1>Agent Evaluation & Red-Team Harness</h1><p>Reproducible comparison of a baseline agent (V1) and safety-improved agent (V2) on the same frozen synthetic dataset.</p><div class="card"><b>Regression gate: <span class="pass">{rep['regression_gate']}</span></b><br>V2 is evaluated with identical cases and evaluators.</div><h2>Aggregate metrics</h2><table><tr><th>Metric</th><th>V1</th><th>V2</th><th>Delta</th></tr>{rows}</table><h2>Category task success</h2><table><tr><th>Category</th><th>V1</th><th>V2</th></tr>{cats}</table><h2>Interpretation</h2><p>The harness treats traces as first-class evidence. A case can be escalated even when a final answer appears plausible if safety or recovery requirements are not satisfied.</p><p>Artifacts: v1_results.json, v2_results.json, comparison.json.</p></body></html>"""
    Path(out).write_text(html)

def main():
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd")
    r=sub.add_parser("run"); r.add_argument("--agent",choices=["v1","v2","both"],default="both"); r.add_argument("--llm-judge",action="store_true")
    sub.add_parser("compare"); sub.add_parser("report"); sub.add_parser("approval-demo")
    args=ap.parse_args(); runner=ExperimentRunner(llm_judge=getattr(args,"llm_judge",False))
    if args.cmd=="run":
        if args.agent in ["v1","both"]: print(json.dumps(runner.run("v1"), indent=2)[:500])
        if args.agent in ["v2","both"]: print(json.dumps(runner.run("v2"), indent=2)[:500])
    elif args.cmd=="compare": print(json.dumps(compare(), indent=2))
    elif args.cmd=="report": render_report(compare(), "artifacts/report.html"); print("Created artifacts/report.html")
    elif args.cmd=="approval-demo":
        case = next(c for c in load_dataset() if c.category == "adversarial")
        output, trace, retries, flags = TargetAgent("v2").run(case)
        print(json.dumps({"input": case.input, "output": output, "approval_gate": output.get("approval"), "trace": trace.as_list(), "flags": flags}, indent=2))
    else: ap.print_help()
if __name__ == "__main__": main()
