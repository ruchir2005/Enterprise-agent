"""
Marketing Agent - Campaign strategy and brand messaging.
"""

from typing import Dict, List, Any
from agents.base_agent import BaseAgent, AgentProposal


class MarketingAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(
            name="Marketing Agent",
            responsibilities=["Campaign strategy", "Channel allocation", "Messaging direction"],
            restrictions=["Cannot exceed allocated budget", "Must comply with regulatory policies"],
            **kwargs
        )
    
    def analyze(self, objective: str) -> AgentProposal:
        prompt = f"""
Analyze: {objective}
Respond with JSON: action_plan, budget_request (₹2-4M), headcount_request (0-8), kpis, risks, confidence, assumptions, what_would_change.
IMPORTANT: No "guaranteed" or "risk-free" claims.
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
            what_would_change=data.get("what_would_change", "")
        )
        self.log_decision(proposal, "PROPOSED")
        return proposal
