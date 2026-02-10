"""
HR Agent - Workforce planning and hiring.
"""

from agents.base_agent import BaseAgent, AgentProposal


class HRAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(
            name="HR Agent",
            responsibilities=["Hiring plans", "Workforce allocation", "Skill gap analysis"],
            restrictions=["All hiring requires Finance approval", "Cannot approve budgets"],
            **kwargs
        )
    
    def analyze(self, objective: str) -> AgentProposal:
        prompt = f"""
Analyze: {objective}
Respond with JSON: action_plan, budget_request (₹500K-1M), headcount_request (0-15), kpis, risks, confidence, assumptions, what_would_change, skill_gaps.
IMPORTANT: All hiring requires Finance approval. Current headcount: 95, Max: 120.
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
            confidence=float(data.get("confidence", 0.7)),
            assumptions=data.get("assumptions", []),
            what_would_change=data.get("what_would_change", ""),
            additional_data={"skill_gaps": data.get("skill_gaps", [])}
        )
        self.log_decision(proposal, "PROPOSED - Requires Finance Approval")
        return proposal
