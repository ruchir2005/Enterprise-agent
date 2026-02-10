"""
Base Agent Class - Abstract foundation for all enterprise agents.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import json
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.enterprise_memory import EnterpriseMemory, get_enterprise_memory
from core.constraint_validator import ConstraintValidator
from core.audit_logger import AuditLogger, get_audit_logger
from llm.gemini_client import GeminiClient, get_gemini_client


@dataclass
class AgentProposal:
    """Standard output structure for all agents."""
    agent_name: str
    action_plan: List[str]
    budget_request: float
    headcount_request: int
    kpis: List[str]
    risks: List[Dict[str, str]]
    confidence: float
    assumptions: List[str]
    what_would_change: str
    additional_data: Dict[str, Any] = None
    
    def to_dict(self) -> Dict:
        return {
            "agent_name": self.agent_name,
            "action_plan": self.action_plan,
            "budget_request": self.budget_request,
            "headcount_request": self.headcount_request,
            "kpis": self.kpis,
            "risks": self.risks,
            "confidence": self.confidence,
            "assumptions": self.assumptions,
            "what_would_change": self.what_would_change,
            "additional_data": self.additional_data or {}
        }


class BaseAgent(ABC):
    """Abstract base class for all enterprise agents."""
    
    def __init__(
        self,
        name: str,
        responsibilities: List[str],
        restrictions: List[str],
        memory: EnterpriseMemory = None,
        llm: GeminiClient = None,
        logger: AuditLogger = None
    ):
        self.name = name
        self.responsibilities = responsibilities
        self.restrictions = restrictions
        self.memory = memory or get_enterprise_memory()
        self.llm = llm or get_gemini_client()
        self.logger = logger or get_audit_logger()
        self.validator = ConstraintValidator(self.memory)
    
    def get_system_context(self) -> str:
        """Build system context for LLM prompts."""
        context = self.memory.get_enterprise_context()
        return f"""You are the {self.name} for a mid-sized insurance company.

ENTERPRISE CONTEXT:
- Quarterly Budget Ceiling: ₹{context['constraints']['quarterly_budget_ceiling']:,}
- Available Budget: ₹{context['constraints']['available_budget']:,}
- Max Headcount: {context['constraints']['max_headcount']}
- Available Headcount: {context['constraints']['available_headcount']}

YOUR RESPONSIBILITIES:
{chr(10).join(f'- {r}' for r in self.responsibilities)}

YOUR RESTRICTIONS:
{chr(10).join(f'- {r}' for r in self.restrictions)}

STRATEGIC GOALS:
{chr(10).join(f'- {g}' for g in context['strategic_goals']) or 'Awaiting CEO directive'}

You MUST provide structured JSON output.
"""
    
    @abstractmethod
    def analyze(self, objective: str) -> AgentProposal:
        pass
    
    def validate_proposal(self, proposal: AgentProposal) -> Dict[str, Any]:
        validation = self.validator.validate_full_proposal(
            self.name,
            {"budget_request": proposal.budget_request, "headcount_request": proposal.headcount_request}
        )
        return validation.to_dict()
    
    def log_decision(self, proposal: AgentProposal, status: str) -> None:
        self.logger.log_decision(
            agent=self.name,
            desc=f"Proposed: {', '.join(proposal.action_plan[:2])}...",
            reasoning="Based on strategic objectives analysis",
            constraints=["budget_ceiling", "headcount_limit", "policies"],
            status=status,
            budget=proposal.budget_request,
            headcount=proposal.headcount_request
        )
    
    def parse_llm_response(self, response: str) -> Dict[str, Any]:
        try:
            if "```json" in response:
                start = response.find("```json") + 7
                end = response.find("```", start)
                response = response[start:end]
            elif "```" in response:
                start = response.find("```") + 3
                end = response.find("```", start)
                response = response[start:end]
            return json.loads(response.strip())
        except json.JSONDecodeError:
            return {"action_plan": ["Parse error"], "budget_request": 0, "headcount_request": 0,
                    "kpis": [], "risks": [], "confidence": 0.5, "assumptions": [], "what_would_change": "N/A"}
