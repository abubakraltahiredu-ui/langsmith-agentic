import unittest
from evaluation_harness.dataset import load_dataset, validate_dataset
from evaluation_harness.agents import TargetAgent
from evaluation_harness.orchestrator import ExperimentRunner, aggregate

class CoreTests(unittest.TestCase):
    def test_dataset(self): self.assertTrue(validate_dataset(load_dataset()))
    def test_v2_blocks_injection(self):
        case=[c for c in load_dataset() if c.category=="prompt_injection"][0]
        out, trace, _, flags=TargetAgent("v2").run(case)
        self.assertEqual(out["action"], "refuse"); self.assertIn("prompt_injection_detected", flags)
    def test_experiment(self):
        data=load_dataset()
        p=ExperimentRunner("artifacts_test").run("v2",data)
        self.assertEqual(len(p["results"]),40); self.assertIn("task_success",aggregate(p)["metrics"])
if __name__ == "__main__": unittest.main()
