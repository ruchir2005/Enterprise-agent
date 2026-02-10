"""
Audit Logger Module - Complete decision traceability for governance.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Any, Optional
from enum import Enum
import json


class AuditEventType(Enum):
    DECISION_MADE = "decision_made"
    DECISION_APPROVED = "decision_approved"
    DECISION_REJECTED = "decision_rejected"
    CONSTRAINT_VIOLATION = "constraint_violation"
    CONFLICT_DETECTED = "conflict_detected"
    CONFLICT_RESOLVED = "conflict_resolved"
    BUDGET_ALLOCATED = "budget_allocated"
    HEADCOUNT_ALLOCATED = "headcount_allocated"
    CEO_DIRECTIVE = "ceo_directive"
    APPROVAL_REQUESTED = "approval_requested"
    APPROVAL_GRANTED = "approval_granted"


@dataclass
class AuditEvent:
    id: str
    timestamp: datetime
    event_type: AuditEventType
    agent_name: str
    action: str
    reasoning: str
    constraints_considered: List[str]
    outcome: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "timestamp": self.timestamp.isoformat(),
            "event_type": self.event_type.value,
            "agent_name": self.agent_name,
            "action": self.action,
            "reasoning": self.reasoning,
            "constraints_considered": self.constraints_considered,
            "outcome": self.outcome,
            "metadata": self.metadata
        }


class AuditLogger:
    """Centralized audit logging for enterprise governance."""
    
    def __init__(self):
        self.events: List[AuditEvent] = []
        self._counter = 0
    
    def log_event(self, event_type: AuditEventType, agent_name: str, action: str,
                  reasoning: str, constraints: List[str], outcome: str,
                  metadata: Optional[Dict] = None) -> AuditEvent:
        self._counter += 1
        event = AuditEvent(
            id=f"AUD-{self._counter:06d}",
            timestamp=datetime.now(),
            event_type=event_type,
            agent_name=agent_name,
            action=action,
            reasoning=reasoning,
            constraints_considered=constraints,
            outcome=outcome,
            metadata=metadata or {}
        )
        self.events.append(event)
        return event
    
    def log_ceo_directive(self, directive: str, goals: List[str]) -> AuditEvent:
        return self.log_event(AuditEventType.CEO_DIRECTIVE, "CEO Orchestrator",
            "Interpret directive", directive, ["strategic alignment"], 
            f"Interpreted into {len(goals)} goals", {"goals": goals})
    
    def log_decision(self, agent: str, desc: str, reasoning: str, 
                     constraints: List[str], status: str, budget: float = 0,
                     headcount: int = 0) -> AuditEvent:
        return self.log_event(AuditEventType.DECISION_MADE, agent, desc, reasoning,
            constraints, status, {"budget_impact": budget, "headcount_impact": headcount})
    
    def log_violation(self, agent: str, constraint_type: str, desc: str,
                      current: Any, limit: Any) -> AuditEvent:
        return self.log_event(AuditEventType.CONSTRAINT_VIOLATION, agent,
            f"Violation: {constraint_type}", desc, [constraint_type], "REJECTED",
            {"current": current, "limit": limit})
    
    def log_conflict(self, agents: List[str], conflict_type: str, desc: str,
                     resolution: str = None, resolved: bool = False) -> AuditEvent:
        etype = AuditEventType.CONFLICT_RESOLVED if resolved else AuditEventType.CONFLICT_DETECTED
        return self.log_event(etype, "CEO Orchestrator", f"Conflict: {conflict_type}",
            desc, ["inter-agent alignment"], resolution or "Pending",
            {"agents": agents})
    
    def get_full_log(self) -> List[Dict]:
        return [e.to_dict() for e in self.events]
    
    def format_for_report(self) -> str:
        lines = ["## Audit & Traceability Log\n"]
        for e in self.events:
            lines.append(f"### {e.id} | {e.timestamp.strftime('%H:%M:%S')}")
            lines.append(f"**Agent:** {e.agent_name} | **Action:** {e.action}")
            lines.append(f"**Reasoning:** {e.reasoning}")
            lines.append(f"**Outcome:** {e.outcome}\n")
        return "\n".join(lines)


_audit_logger: Optional[AuditLogger] = None

def get_audit_logger() -> AuditLogger:
    global _audit_logger
    if _audit_logger is None:
        _audit_logger = AuditLogger()
    return _audit_logger

def reset_audit_logger() -> AuditLogger:
    global _audit_logger
    _audit_logger = AuditLogger()
    return _audit_logger
