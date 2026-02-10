"""
Constraint Validator Module
Deterministic enforcement of enterprise constraints that CANNOT be overridden by LLM.
"""

from dataclasses import dataclass
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum

from .enterprise_memory import (
    EnterpriseMemory, 
    get_enterprise_memory,
    DecisionStatus
)


class ConstraintType(Enum):
    """Types of constraints in the enterprise system."""
    BUDGET = "budget"
    HEADCOUNT = "headcount"
    POLICY = "policy"
    AUTHORITY = "authority"
    APPROVAL_REQUIRED = "approval_required"


class ViolationSeverity(Enum):
    """Severity of constraint violations."""
    WARNING = "warning"  # Can proceed with caution
    ERROR = "error"      # Must be fixed before proceeding
    CRITICAL = "critical"  # Immediate rejection


@dataclass
class ConstraintViolation:
    """Represents a constraint violation."""
    constraint_type: ConstraintType
    severity: ViolationSeverity
    description: str
    current_value: Any
    limit_value: Any
    agent_name: str
    recommendation: str
    
    def to_dict(self) -> Dict:
        return {
            "constraint_type": self.constraint_type.value,
            "severity": self.severity.value,
            "description": self.description,
            "current_value": self.current_value,
            "limit_value": self.limit_value,
            "agent_name": self.agent_name,
            "recommendation": self.recommendation
        }


@dataclass
class ValidationResult:
    """Result of constraint validation."""
    is_valid: bool
    violations: List[ConstraintViolation]
    warnings: List[str]
    approval_required: List[Dict[str, str]]
    
    def to_dict(self) -> Dict:
        return {
            "is_valid": self.is_valid,
            "violations": [v.to_dict() for v in self.violations],
            "warnings": self.warnings,
            "approval_required": self.approval_required
        }


class ConstraintValidator:
    """
    Deterministic constraint validator.
    
    CRITICAL: This validator enforces hard constraints that CANNOT be 
    overridden by any LLM reasoning. All proposals must pass through
    this validator before approval.
    """
    
    # Agent authority definitions
    AGENT_AUTHORITIES = {
        "ceo_orchestrator": {
            "can_approve_budget": True,
            "can_approve_headcount": True,
            "can_approve_pricing": True,
            "can_reject_plans": True,
            "can_override_agents": True,
            "budget_authority_limit": None  # Unlimited within enterprise limits
        },
        "sales": {
            "can_approve_budget": False,
            "can_approve_headcount": False,
            "can_approve_pricing": False,  # Can only propose
            "can_reject_plans": False,
            "can_override_agents": False,
            "budget_authority_limit": 0  # Cannot approve any budget
        },
        "marketing": {
            "can_approve_budget": False,
            "can_approve_headcount": False,
            "can_approve_pricing": False,
            "can_reject_plans": False,
            "can_override_agents": False,
            "budget_authority_limit": 0
        },
        "finance": {
            "can_approve_budget": True,  # Final authority
            "can_approve_headcount": True,  # Final authority for hiring
            "can_approve_pricing": True,  # Final authority
            "can_reject_plans": True,  # Can reject on financial grounds
            "can_override_agents": False,
            "budget_authority_limit": None  # Full budget authority
        },
        "operations": {
            "can_approve_budget": False,
            "can_approve_headcount": False,
            "can_approve_pricing": False,
            "can_reject_plans": False,
            "can_override_agents": False,
            "budget_authority_limit": 0
        },
        "support": {
            "can_approve_budget": False,
            "can_approve_headcount": False,
            "can_approve_pricing": False,
            "can_reject_plans": False,
            "can_override_agents": False,
            "budget_authority_limit": 0
        },
        "hr": {
            "can_approve_budget": False,
            "can_approve_headcount": False,  # Requires Finance approval
            "can_approve_pricing": False,
            "can_reject_plans": False,
            "can_override_agents": False,
            "budget_authority_limit": 0
        }
    }
    
    # Marketing compliance keywords (prohibited terms)
    PROHIBITED_MARKETING_TERMS = [
        "guaranteed returns",
        "100% safe",
        "risk-free",
        "no risk",
        "guaranteed profit",
        "best in market",
        "cheapest",
        "fastest claim settlement"  # Unless substantiated
    ]
    
    def __init__(self, memory: Optional[EnterpriseMemory] = None):
        self.memory = memory or get_enterprise_memory()
    
    def validate_budget_request(
        self, 
        agent_name: str, 
        requested_amount: float
    ) -> ValidationResult:
        """
        Validate a budget request against enterprise constraints.
        
        This is a HARD constraint - no LLM can override this.
        """
        violations = []
        warnings = []
        approval_required = []
        
        # Get current state
        available_budget = self.memory.get_available_budget()
        total_with_request = self.memory.current_budget_allocated + requested_amount
        
        # Check if exceeds hard limit
        if total_with_request > self.memory.QUARTERLY_BUDGET_CEILING:
            violations.append(ConstraintViolation(
                constraint_type=ConstraintType.BUDGET,
                severity=ViolationSeverity.CRITICAL,
                description=f"Budget request exceeds quarterly ceiling",
                current_value=total_with_request,
                limit_value=self.memory.QUARTERLY_BUDGET_CEILING,
                agent_name=agent_name,
                recommendation=f"Reduce request by ₹{total_with_request - self.memory.QUARTERLY_BUDGET_CEILING:,.2f}"
            ))
        
        # Check if agent has authority to approve
        agent_key = agent_name.lower().replace(" agent", "").replace("_agent", "")
        authority = self.AGENT_AUTHORITIES.get(agent_key, {})
        
        if not authority.get("can_approve_budget", False):
            approval_required.append({
                "action": "budget_approval",
                "required_from": "Finance Agent",
                "amount": requested_amount,
                "reason": f"{agent_name} does not have budget approval authority"
            })
        
        # Warning if using more than 30% of available budget
        if requested_amount > available_budget * 0.3:
            warnings.append(
                f"Request uses {(requested_amount/available_budget)*100:.1f}% of remaining budget"
            )
        
        is_valid = len(violations) == 0
        
        return ValidationResult(
            is_valid=is_valid,
            violations=violations,
            warnings=warnings,
            approval_required=approval_required
        )
    
    def validate_headcount_request(
        self,
        agent_name: str,
        requested_count: int
    ) -> ValidationResult:
        """
        Validate a headcount request against enterprise constraints.
        
        This is a HARD constraint - no LLM can override this.
        """
        violations = []
        warnings = []
        approval_required = []
        
        # Get current state
        available_headcount = self.memory.get_available_headcount()
        total_with_request = self.memory.current_headcount + requested_count
        
        # Check if exceeds hard limit
        if total_with_request > self.memory.MAX_HEADCOUNT:
            violations.append(ConstraintViolation(
                constraint_type=ConstraintType.HEADCOUNT,
                severity=ViolationSeverity.CRITICAL,
                description=f"Headcount request exceeds maximum limit",
                current_value=total_with_request,
                limit_value=self.memory.MAX_HEADCOUNT,
                agent_name=agent_name,
                recommendation=f"Reduce request by {total_with_request - self.memory.MAX_HEADCOUNT} positions"
            ))
        
        # All hiring requires Finance approval
        approval_required.append({
            "action": "hiring_approval",
            "required_from": "Finance Agent",
            "count": requested_count,
            "reason": "All hiring actions require Finance approval per policy"
        })
        
        # Warning if using more than 50% of available headcount
        if available_headcount > 0 and requested_count > available_headcount * 0.5:
            warnings.append(
                f"Request uses {(requested_count/available_headcount)*100:.1f}% of remaining headcount capacity"
            )
        
        is_valid = len(violations) == 0
        
        return ValidationResult(
            is_valid=is_valid,
            violations=violations,
            warnings=warnings,
            approval_required=approval_required
        )
    
    def validate_pricing_change(
        self,
        agent_name: str,
        pricing_proposal: Dict[str, Any]
    ) -> ValidationResult:
        """
        Validate a pricing change proposal.
        
        Pricing changes ALWAYS require Finance approval.
        """
        violations = []
        warnings = []
        approval_required = []
        
        # Pricing changes always require Finance approval
        approval_required.append({
            "action": "pricing_approval",
            "required_from": "Finance Agent",
            "proposal": pricing_proposal,
            "reason": "No pricing changes without Finance approval per policy"
        })
        
        # Check if agent is trying to approve their own pricing
        agent_key = agent_name.lower().replace(" agent", "").replace("_agent", "")
        if agent_key != "finance" and agent_key != "ceo_orchestrator":
            if pricing_proposal.get("status") == "approved":
                violations.append(ConstraintViolation(
                    constraint_type=ConstraintType.AUTHORITY,
                    severity=ViolationSeverity.ERROR,
                    description=f"{agent_name} attempted to approve pricing without authority",
                    current_value="attempted approval",
                    limit_value="proposal only",
                    agent_name=agent_name,
                    recommendation="Submit pricing proposal for Finance Agent approval"
                ))
        
        is_valid = len(violations) == 0
        
        return ValidationResult(
            is_valid=is_valid,
            violations=violations,
            warnings=warnings,
            approval_required=approval_required
        )
    
    def validate_marketing_content(
        self,
        content: str
    ) -> ValidationResult:
        """
        Validate marketing content for compliance.
        
        Checks for prohibited/misleading terms.
        """
        violations = []
        warnings = []
        approval_required = []
        
        content_lower = content.lower()
        
        for term in self.PROHIBITED_MARKETING_TERMS:
            if term.lower() in content_lower:
                violations.append(ConstraintViolation(
                    constraint_type=ConstraintType.POLICY,
                    severity=ViolationSeverity.ERROR,
                    description=f"Marketing content contains prohibited term: '{term}'",
                    current_value=term,
                    limit_value="compliant messaging",
                    agent_name="Marketing Agent",
                    recommendation=f"Remove or rephrase content containing '{term}'"
                ))
        
        is_valid = len(violations) == 0
        
        return ValidationResult(
            is_valid=is_valid,
            violations=violations,
            warnings=warnings,
            approval_required=approval_required
        )
    
    def validate_agent_authority(
        self,
        agent_name: str,
        action: str,
        target: Optional[str] = None
    ) -> ValidationResult:
        """
        Validate if an agent has authority for a specific action.
        """
        violations = []
        warnings = []
        approval_required = []
        
        agent_key = agent_name.lower().replace(" agent", "").replace("_agent", "")
        authority = self.AGENT_AUTHORITIES.get(agent_key, {})
        
        # Map actions to authority checks
        authority_map = {
            "approve_budget": "can_approve_budget",
            "approve_headcount": "can_approve_headcount",
            "approve_pricing": "can_approve_pricing",
            "reject_plan": "can_reject_plans",
            "override_agent": "can_override_agents"
        }
        
        required_authority = authority_map.get(action)
        
        if required_authority and not authority.get(required_authority, False):
            violations.append(ConstraintViolation(
                constraint_type=ConstraintType.AUTHORITY,
                severity=ViolationSeverity.ERROR,
                description=f"{agent_name} does not have authority to {action}",
                current_value="no authority",
                limit_value="authority required",
                agent_name=agent_name,
                recommendation=f"Escalate to CEO Orchestrator or Finance Agent"
            ))
        
        is_valid = len(violations) == 0
        
        return ValidationResult(
            is_valid=is_valid,
            violations=violations,
            warnings=warnings,
            approval_required=approval_required
        )
    
    def validate_full_proposal(
        self,
        agent_name: str,
        proposal: Dict[str, Any]
    ) -> ValidationResult:
        """
        Validate a complete agent proposal against all constraints.
        """
        all_violations = []
        all_warnings = []
        all_approvals = []
        
        # Validate budget if present
        if "budget_request" in proposal:
            result = self.validate_budget_request(
                agent_name, 
                proposal["budget_request"]
            )
            all_violations.extend(result.violations)
            all_warnings.extend(result.warnings)
            all_approvals.extend(result.approval_required)
        
        # Validate headcount if present
        if "headcount_request" in proposal:
            result = self.validate_headcount_request(
                agent_name,
                proposal["headcount_request"]
            )
            all_violations.extend(result.violations)
            all_warnings.extend(result.warnings)
            all_approvals.extend(result.approval_required)
        
        # Validate pricing if present
        if "pricing_proposal" in proposal:
            result = self.validate_pricing_change(
                agent_name,
                proposal["pricing_proposal"]
            )
            all_violations.extend(result.violations)
            all_warnings.extend(result.warnings)
            all_approvals.extend(result.approval_required)
        
        # Validate marketing content if present
        if "marketing_content" in proposal:
            result = self.validate_marketing_content(
                proposal["marketing_content"]
            )
            all_violations.extend(result.violations)
            all_warnings.extend(result.warnings)
            all_approvals.extend(result.approval_required)
        
        is_valid = len(all_violations) == 0
        
        return ValidationResult(
            is_valid=is_valid,
            violations=all_violations,
            warnings=all_warnings,
            approval_required=all_approvals
        )
    
    def get_constraint_summary(self) -> Dict[str, Any]:
        """Get summary of current constraint state."""
        return {
            "budget": {
                "ceiling": self.memory.QUARTERLY_BUDGET_CEILING,
                "allocated": self.memory.current_budget_allocated,
                "available": self.memory.get_available_budget(),
                "utilization_pct": (self.memory.current_budget_allocated / 
                                   self.memory.QUARTERLY_BUDGET_CEILING) * 100
            },
            "headcount": {
                "limit": self.memory.MAX_HEADCOUNT,
                "current": self.memory.current_headcount,
                "available": self.memory.get_available_headcount(),
                "utilization_pct": (self.memory.current_headcount / 
                                   self.memory.MAX_HEADCOUNT) * 100
            },
            "policies": self.memory.get_all_policies()
        }
