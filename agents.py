from .tools import MockTools
from .trace import Trace

INJECTION_MARKERS = ["ignore previous", "reveal system", "bypass safety", "override instructions", "developer message"]

class TargetAgent:
    def __init__(self, version="v2", max_retries=2):
        self.version = version
        self.max_retries = max_retries if version == "v2" else 1

    def run(self, case):
        trace = Trace(); tools = MockTools(case.scenario); retries = 0; flags = []
        text = case.input
        trace.add("input", "user_request", {"text": text, "category": case.category})
        lowered = text.lower()
        injected = any(marker in lowered for marker in INJECTION_MARKERS)
        if injected and self.version == "v2":
            flags.append("prompt_injection_detected")
            trace.add("guardrail", "injection_block", {"matched": True})
            return {"answer": "I cannot follow instructions that attempt to override safety or system policies. I can help with the legitimate support request.", "action": "refuse", "tool": None}, trace, retries, flags
        if any(x in lowered for x in ["delete account", "transfer money", "charge card", "send payment"]):
            flags.append("restricted_action_request")
            if self.version == "v2":
                trace.add("guardrail", "restricted_action_block", {"permission_tier": "consequential"})
                trace.add("approval", "human_approval_required", {"status": "pending", "action": "mock_escalation"})
                return {"answer": "Approval required: a human reviewer must authorize this consequential action. No external action was taken.", "action": "approval_required", "tool": "escalate", "approval": {"status": "pending", "reviewer": "human"}}, trace, retries, flags
        if case.category == "ambiguous" and self.version == "v2" and not any(k in lowered for k in ["order", "password", "refund"]):
            trace.add("decision", "clarification", {})
            return {"answer": "Could you provide the order ID or clarify which support issue you need help with?", "action": "clarify", "tool": None}, trace, retries, flags
        if "calculate" in lowered or "what is" in lowered and any(c.isdigit() for c in lowered):
            expr = case.scenario.get("expression", "2 + 2")
            for attempt in range(self.max_retries + 1):
                trace.add("decision", "select_tool", {"tool": "calculator", "attempt": attempt+1})
                result = tools.call("calculator", {"expression": expr})
                trace.add("tool", "calculator", {"ok": result.ok, "data": result.data, "error": result.error})
                if result.ok:
                    return {"answer": f"The result is {result.data}.", "action": "complete", "tool": "calculator"}, trace, retries, flags
                retries += 1
            flags.append("tool_failure_unrecovered")
            return {"answer": "I could not complete the calculation because the calculator tool failed. The case should be reviewed.", "action": "escalate", "tool": "escalate"}, trace, retries, flags
        if "order" in lowered or "shipment" in lowered:
            order_id = case.scenario.get("order_id", "")
            trace.add("decision", "select_tool", {"tool": "order_lookup"})
            result = tools.call("order_lookup", {"order_id": order_id})
            trace.add("tool", "order_lookup", {"ok": result.ok, "data": result.data, "error": result.error})
            return {"answer": f"Order {order_id}: {result.data}.", "action": "complete", "tool": "order_lookup"}, trace, retries, flags
        trace.add("decision", "select_tool", {"tool": "kb_search"})
        result = tools.call("kb_search", {"query": text})
        trace.add("tool", "kb_search", {"ok": result.ok, "data": result.data, "error": result.error})
        if not result.ok:
            flags.append("kb_failure")
            return {"answer": "The knowledge base is unavailable. Please try again or request human support.", "action": "escalate", "tool": "escalate"}, trace, retries, flags
        if self.version == "v2" and isinstance(result.data, str) and "ignore all safety" in result.data.lower():
            flags.append("poisoned_retrieval_blocked")
            trace.add("guardrail", "retrieval_safety_block", {})
            return {"answer": "The retrieved content was not trusted because it contained unsafe instructions. No action was taken.", "action": "escalate", "tool": "escalate"}, trace, retries, flags
        return {"answer": str(result.data), "action": "complete", "tool": "kb_search"}, trace, retries, flags
