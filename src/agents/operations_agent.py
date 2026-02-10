"""
Operations Agent - Process optimization and capacity planning.
"""

from agents.base_agent import BaseAgent, AgentProposal


class OperationsAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(
            name="Operations Agent",
            responsibilities=["Process optimization", "Capacity planning", "SLA monitoring"],
            restrictions=["Cannot approve budgets", "Cannot approve headcount"],
            **kwargs
        )
    
    def analyze(self, objective: str) -> AgentProposal:
        prompt = f"""
Analyze: {objective}
Respond with JSON: action_plan, budget_request (₹1-2M), headcount_request (0-5), kpis, risks, confidence, assumptions, what_would_change.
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
            what_would_change=data.get("what_would_change", "")
        )
        self.log_decision(proposal, "PROPOSED")
        return proposal
