"""
Finance Agent - Budget allocation and ROI validation.
"""

from typing import Dict, List, Any
from agents.base_agent import BaseAgent, AgentProposal


class FinanceAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(
            name="Finance Agent",
            responsibilities=["Budget allocation", "ROI validation", "Scenario analysis"],
            restrictions=["Must enforce budget ceiling", "Must enforce headcount limit"],
            **kwargs
        )
        self.has_budget_authority = True
        self.has_headcount_authority = True
    
    def analyze(self, objective: str) -> AgentProposal:
        prompt = f"""
Analyze from financial governance perspective: {objective}
Respond with JSON: action_plan, budget_request (₹500K-1M), headcount_request (0-3), kpis, risks, confidence, assumptions, what_would_change, budget_allocation, headcount_approval.
CRITICAL: Total budget ≤ ₹10,000,000. Headcount ≤ 120 (current: 95).
"""
        response = self.llm.generate(prompt, self.get_system_context())
        data = self.parse_llm_response(response)
        
        proposal = AgentProposal(
            agent_name=self.name,
            action_plan=data.get("action_plan", []),
            budget_request=float(data.get("budget_request", 500000)),
            headcount_request=int(data.get("headcount_request", 0)),
            kpis=data.get("kpis", []),
            risks=[{"description": r} if isinstance(r, str) else r for r in data.get("risks", [])],
            confidence=float(data.get("confidence", 0.8)),
            assumptions=data.get("assumptions", []),
            what_would_change=data.get("what_would_change", ""),
            additional_data={"budget_allocation": data.get("budget_allocation", {})}
        )
        self.log_decision(proposal, "PROPOSED")
        return proposal
    
    def approve_agent_budget(self, agent_name: str, amount: float) -> Dict:
        validation = self.validator.validate_budget_request(agent_name, amount)
        if validation.is_valid:
            self.memory.approve_budget(agent_name, amount)
            return {"approved": True, "amount": amount}
        return {"approved": False, "max_available": self.memory.get_available_budget()}
    
    def approve_agent_headcount(self, agent_name: str, count: int) -> Dict:
        validation = self.validator.validate_headcount_request(agent_name, count)
        if validation.is_valid:
            self.memory.approve_headcount(agent_name, count)
            return {"approved": True, "count": count}
        return {"approved": False, "max_available": self.memory.get_available_headcount()}
