"""
Sales Agent - Revenue growth, pipeline management, and pricing proposals.
"""

from typing import Dict, List, Any
from agents.base_agent import BaseAgent, AgentProposal


class SalesAgent(BaseAgent):
    """Sales Agent focused on revenue growth and pipeline management."""
    
    def __init__(self, **kwargs):
        super().__init__(
            name="Sales Agent",
            responsibilities=[
                "Revenue growth planning",
                "Pipeline targets and management",
                "Lead prioritization",
                "Pricing suggestions (proposal only)"
            ],
            restrictions=[
                "Cannot approve budgets",
                "Cannot finalize pricing decisions"
            ],
            **kwargs
        )
    
    def analyze(self, objective: str) -> AgentProposal:
        prompt = f"""
Analyze the following strategic objective and create a sales execution plan:

OBJECTIVE: {objective}

Respond with a JSON object containing:
- action_plan: List of 3-5 specific sales actions
- budget_request: Required budget in INR (₹2-3M range)
- headcount_request: Additional sales staff needed (0-10)
- kpis: List of 3-5 measurable KPIs
- risks: List of risks
- confidence: 0.0-1.0
- assumptions: List of assumptions
- what_would_change: What would change this recommendation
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
