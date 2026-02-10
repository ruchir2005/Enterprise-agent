"""
Enterprise Memory Module
Shared state management for all agents in the enterprise system.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum
import json


class DecisionStatus(Enum):
    """Status of a decision in the enterprise system."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    MODIFIED = "modified"


class RiskLevel(Enum):
    """Risk level classification."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Decision:
    """Represents a decision made by an agent."""
    id: str
    agent_name: str
    decision_type: str
    description: str
    reasoning: str
    constraints_considered: List[str]
    budget_impact: float
    headcount_impact: int
    status: DecisionStatus
    timestamp: datetime = field(default_factory=datetime.now)
    rejection_reason: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "agent_name": self.agent_name,
            "decision_type": self.decision_type,
            "description": self.description,
            "reasoning": self.reasoning,
            "constraints_considered": self.constraints_considered,
            "budget_impact": self.budget_impact,
            "headcount_impact": self.headcount_impact,
            "status": self.status.value,
            "timestamp": self.timestamp.isoformat(),
            "rejection_reason": self.rejection_reason
        }


@dataclass
class Risk:
    """Represents an identified risk."""
    id: str
    source_agent: str
    description: str
    level: RiskLevel
    mitigation: str
    probability: float  # 0-1
    impact: str
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "source_agent": self.source_agent,
            "description": self.description,
            "level": self.level.value,
            "mitigation": self.mitigation,
            "probability": self.probability,
            "impact": self.impact
        }


@dataclass 
class Assumption:
    """Represents an assumption made during planning."""
    id: str
    source_agent: str
    description: str
    confidence: float  # 0-1
    what_would_change: str  # What would change this assumption
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "source_agent": self.source_agent,
            "description": self.description,
            "confidence": self.confidence,
            "what_would_change": self.what_would_change
        }


class EnterpriseMemory:
    """
    Central shared memory for all agents in the enterprise system.
    Maintains company state, constraints, decisions, and policies.
    """
    
    # Enterprise Constraints (IMMUTABLE)
    QUARTERLY_BUDGET_CEILING = 10_000_000  # ₹10,000,000
    MAX_HEADCOUNT = 120
    
    def __init__(self):
        # Company Goals
        self.strategic_goals: List[str] = []
        
        # Current State
        self.current_budget_allocated: float = 0.0
        self.current_headcount: int = 95  # Starting headcount
        self.current_quarter: str = "Q4 FY2025-26"
        
        # Policies (Immutable Compliance Rules)
        self.policies: Dict[str, str] = {
            "marketing_compliance": "No misleading or non-compliant marketing claims allowed",
            "pricing_approval": "No pricing changes without Finance Agent approval",
            "hiring_approval": "All hiring actions require Finance Agent approval",
            "budget_hard_limit": f"Quarterly budget ceiling of ₹{self.QUARTERLY_BUDGET_CEILING:,} is non-negotiable",
            "headcount_hard_limit": f"Maximum headcount of {self.MAX_HEADCOUNT} is non-negotiable"
        }
        
        # Dynamic State
        self.decisions: List[Decision] = []
        self.active_risks: List[Risk] = []
        self.assumptions: List[Assumption] = []
        self.conflicts: List[Dict[str, Any]] = []
        
        # Agent Budget Allocations
        self.agent_budgets: Dict[str, float] = {
            "sales": 0.0,
            "marketing": 0.0,
            "finance": 0.0,
            "operations": 0.0,
            "support": 0.0,
            "hr": 0.0
        }
        
        # Agent Headcount Requests
        self.agent_headcount_requests: Dict[str, int] = {
            "sales": 0,
            "marketing": 0,
            "finance": 0,
            "operations": 0,
            "support": 0,
            "hr": 0
        }
        
        # Decision counter for unique IDs
        self._decision_counter = 0
        self._risk_counter = 0
        self._assumption_counter = 0
    
    def get_available_budget(self) -> float:
        """Calculate remaining available budget."""
        return self.QUARTERLY_BUDGET_CEILING - self.current_budget_allocated
    
    def get_available_headcount(self) -> int:
        """Calculate remaining available headcount."""
        return self.MAX_HEADCOUNT - self.current_headcount
    
    def get_total_requested_budget(self) -> float:
        """Get total budget requested by all agents."""
        return sum(self.agent_budgets.values())
    
    def get_total_requested_headcount(self) -> int:
        """Get total headcount requested by all agents."""
        return sum(self.agent_headcount_requests.values())
    
    def add_strategic_goal(self, goal: str) -> None:
        """Add a strategic goal from CEO directive."""
        if goal not in self.strategic_goals:
            self.strategic_goals.append(goal)
    
    def request_budget(self, agent_name: str, amount: float) -> Dict[str, Any]:
        """
        Agent requests budget allocation.
        Returns validation result (does NOT auto-approve).
        """
        agent_key = agent_name.lower().replace(" agent", "").replace("_agent", "")
        
        # Calculate potential total
        potential_total = self.current_budget_allocated + amount
        
        result = {
            "agent": agent_name,
            "requested_amount": amount,
            "current_allocated": self.current_budget_allocated,
            "potential_total": potential_total,
            "budget_ceiling": self.QUARTERLY_BUDGET_CEILING,
            "within_limits": potential_total <= self.QUARTERLY_BUDGET_CEILING
        }
        
        # Store the request
        self.agent_budgets[agent_key] = amount
        
        return result
    
    def request_headcount(self, agent_name: str, count: int) -> Dict[str, Any]:
        """
        Agent requests headcount allocation.
        Returns validation result (does NOT auto-approve).
        """
        agent_key = agent_name.lower().replace(" agent", "").replace("_agent", "")
        
        # Calculate potential total
        potential_total = self.current_headcount + count
        
        result = {
            "agent": agent_name,
            "requested_count": count,
            "current_headcount": self.current_headcount,
            "potential_total": potential_total,
            "headcount_limit": self.MAX_HEADCOUNT,
            "within_limits": potential_total <= self.MAX_HEADCOUNT
        }
        
        # Store the request
        self.agent_headcount_requests[agent_key] = count
        
        return result
    
    def approve_budget(self, agent_name: str, amount: float) -> bool:
        """Finance agent approves budget allocation."""
        if self.current_budget_allocated + amount <= self.QUARTERLY_BUDGET_CEILING:
            self.current_budget_allocated += amount
            return True
        return False
    
    def approve_headcount(self, agent_name: str, count: int) -> bool:
        """Finance agent approves headcount allocation."""
        if self.current_headcount + count <= self.MAX_HEADCOUNT:
            self.current_headcount += count
            return True
        return False
    
    def add_decision(
        self,
        agent_name: str,
        decision_type: str,
        description: str,
        reasoning: str,
        constraints_considered: List[str],
        budget_impact: float = 0.0,
        headcount_impact: int = 0,
        status: DecisionStatus = DecisionStatus.PENDING
    ) -> Decision:
        """Record a decision made by an agent."""
        self._decision_counter += 1
        decision = Decision(
            id=f"DEC-{self._decision_counter:04d}",
            agent_name=agent_name,
            decision_type=decision_type,
            description=description,
            reasoning=reasoning,
            constraints_considered=constraints_considered,
            budget_impact=budget_impact,
            headcount_impact=headcount_impact,
            status=status
        )
        self.decisions.append(decision)
        return decision
    
    def reject_decision(self, decision_id: str, reason: str) -> bool:
        """Reject a pending decision with a reason."""
        for decision in self.decisions:
            if decision.id == decision_id:
                decision.status = DecisionStatus.REJECTED
                decision.rejection_reason = reason
                return True
        return False
    
    def approve_decision(self, decision_id: str) -> bool:
        """Approve a pending decision."""
        for decision in self.decisions:
            if decision.id == decision_id:
                decision.status = DecisionStatus.APPROVED
                return True
        return False
    
    def add_risk(
        self,
        source_agent: str,
        description: str,
        level: RiskLevel,
        mitigation: str,
        probability: float,
        impact: str
    ) -> Risk:
        """Add a risk to the enterprise memory."""
        self._risk_counter += 1
        risk = Risk(
            id=f"RISK-{self._risk_counter:04d}",
            source_agent=source_agent,
            description=description,
            level=level,
            mitigation=mitigation,
            probability=probability,
            impact=impact
        )
        self.active_risks.append(risk)
        return risk
    
    def add_assumption(
        self,
        source_agent: str,
        description: str,
        confidence: float,
        what_would_change: str
    ) -> Assumption:
        """Add an assumption to the enterprise memory."""
        self._assumption_counter += 1
        assumption = Assumption(
            id=f"ASMP-{self._assumption_counter:04d}",
            source_agent=source_agent,
            description=description,
            confidence=confidence,
            what_would_change=what_would_change
        )
        self.assumptions.append(assumption)
        return assumption
    
    def add_conflict(self, conflict: Dict[str, Any]) -> None:
        """Record a conflict between agents."""
        self.conflicts.append(conflict)
    
    def get_policy(self, policy_key: str) -> Optional[str]:
        """Get a specific policy."""
        return self.policies.get(policy_key)
    
    def get_all_policies(self) -> Dict[str, str]:
        """Get all policies."""
        return self.policies.copy()
    
    def get_enterprise_context(self) -> Dict[str, Any]:
        """Get full enterprise context for agents."""
        return {
            "company": {
                "industry": "Insurance",
                "size": "Mid-size enterprise",
                "quarter": self.current_quarter
            },
            "constraints": {
                "quarterly_budget_ceiling": self.QUARTERLY_BUDGET_CEILING,
                "max_headcount": self.MAX_HEADCOUNT,
                "current_budget_allocated": self.current_budget_allocated,
                "current_headcount": self.current_headcount,
                "available_budget": self.get_available_budget(),
                "available_headcount": self.get_available_headcount()
            },
            "strategic_goals": self.strategic_goals,
            "policies": self.policies,
            "active_risks": [r.to_dict() for r in self.active_risks],
            "assumptions": [a.to_dict() for a in self.assumptions],
            "pending_decisions": [
                d.to_dict() for d in self.decisions 
                if d.status == DecisionStatus.PENDING
            ],
            "approved_decisions": [
                d.to_dict() for d in self.decisions 
                if d.status == DecisionStatus.APPROVED
            ],
            "rejected_decisions": [
                d.to_dict() for d in self.decisions 
                if d.status == DecisionStatus.REJECTED
            ],
            "conflicts": self.conflicts
        }
    
    def get_audit_log(self) -> List[Dict]:
        """Get full audit log of all decisions."""
        return [d.to_dict() for d in self.decisions]
    
    def to_json(self) -> str:
        """Serialize enterprise memory to JSON."""
        return json.dumps(self.get_enterprise_context(), indent=2, default=str)


# Singleton instance
_enterprise_memory: Optional[EnterpriseMemory] = None


def get_enterprise_memory() -> EnterpriseMemory:
    """Get the singleton enterprise memory instance."""
    global _enterprise_memory
    if _enterprise_memory is None:
        _enterprise_memory = EnterpriseMemory()
    return _enterprise_memory


def reset_enterprise_memory() -> EnterpriseMemory:
    """Reset enterprise memory (for testing)."""
    global _enterprise_memory
    _enterprise_memory = EnterpriseMemory()
    return _enterprise_memory
