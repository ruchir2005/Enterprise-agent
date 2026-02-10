"""
Customer Support Agent - Churn prevention and CX improvements.
"""

from agents.base_agent import BaseAgent, AgentProposal


class SupportAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(
            name="Customer Support Agent",
            responsibilities=["Ticket analysis", "Churn signal identification", "CX risk assessment"],
            restrictions=["Cannot approve budgets", "Cannot approve headcount"],
            **kwargs
        )
    
    def analyze(self, objective: str) -> AgentProposal:
        prompt = f"""
Analyze: {objective}
Respond with JSON: action_plan, budget_request (₹500K-1M), headcount_request (0-5), kpis, risks, confidence, assumptions, what_would_change, churn_signals.
"""
        response = self.llm.generate(prompt, self.get_system_context())
        data = self.parse_llm_response(response)
        
        proposal = AgentProposal(
            agent_name=self.name,
            action_plan=data.get("action_plan", []),
            budget_request=float(data.get("budget_request", 0)),
            headcount_request=int(data.get("headcount_request", 0)),
            kpis=data.get("kpis", []),
            risks=[{"description": r} if isinstance(r, str) else r for r in data.get("risks", [])],
            confidence=float(data.get("confidence", 0.75)),
            assumptions=data.get("assumptions", []),
            what_would_change=data.get("what_would_change", ""),
            additional_data={"churn_signals": data.get("churn_signals", [])}
        )
        self.log_decision(proposal, "PROPOSED")
        return proposal
