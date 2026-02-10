"""
Conflict Resolver Module - Detects and resolves conflicts between agents.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass

from .enterprise_memory import EnterpriseMemory, get_enterprise_memory
from .audit_logger import AuditLogger, get_audit_logger


@dataclass
class Conflict:
    id: str
    conflict_type: str
    agents_involved: List[str]
    description: str
    resource_contested: str
    agent_requests: Dict[str, Any]
    severity: str  # low, medium, high
    resolution: Optional[str] = None
    resolved: bool = False


class ConflictResolver:
    """Detects and resolves conflicts between agent proposals."""
    
    def __init__(self, memory: EnterpriseMemory = None, logger: AuditLogger = None):
        self.memory = memory or get_enterprise_memory()
        self.logger = logger or get_audit_logger()
        self.conflicts: List[Conflict] = []
        self._counter = 0
    
    def detect_budget_conflicts(self, agent_budgets: Dict[str, float]) -> List[Conflict]:
        """Detect if combined budget requests exceed ceiling."""
        conflicts = []
        total_requested = sum(agent_budgets.values())
        available = self.memory.get_available_budget()
        
        if total_requested > available:
            self._counter += 1
            conflict = Conflict(
                id=f"CONF-{self._counter:04d}",
                conflict_type="budget_overrun",
                agents_involved=list(agent_budgets.keys()),
                description=f"Total budget requests (₹{total_requested:,.0f}) exceed available budget (₹{available:,.0f})",
                resource_contested="quarterly_budget",
                agent_requests=agent_budgets,
                severity="high"
            )
            conflicts.append(conflict)
            self.conflicts.append(conflict)
            
            self.logger.log_conflict(
                agents=conflict.agents_involved,
                conflict_type=conflict.conflict_type,
                desc=conflict.description
            )
        
        return conflicts
    
    def detect_headcount_conflicts(self, agent_requests: Dict[str, int]) -> List[Conflict]:
        """Detect if combined headcount requests exceed limit."""
        conflicts = []
        total_requested = sum(agent_requests.values())
        available = self.memory.get_available_headcount()
        
        if total_requested > available:
            self._counter += 1
            conflict = Conflict(
                id=f"CONF-{self._counter:04d}",
                conflict_type="headcount_overrun",
                agents_involved=list(agent_requests.keys()),
                description=f"Total headcount requests ({total_requested}) exceed available ({available})",
                resource_contested="headcount",
                agent_requests=agent_requests,
                severity="high"
            )
            conflicts.append(conflict)
            self.conflicts.append(conflict)
            
            self.logger.log_conflict(
                agents=conflict.agents_involved,
                conflict_type=conflict.conflict_type,
                desc=conflict.description
            )
        
        return conflicts
    
    def detect_all_conflicts(self, proposals: Dict[str, Dict]) -> List[Conflict]:
        """Detect all conflicts from agent proposals."""
        all_conflicts = []
        
        # Extract budget requests
        budgets = {agent: p.get("budget_request", 0) for agent, p in proposals.items()}
        all_conflicts.extend(self.detect_budget_conflicts(budgets))
        
        # Extract headcount requests
        headcounts = {agent: p.get("headcount_request", 0) for agent, p in proposals.items()}
        all_conflicts.extend(self.detect_headcount_conflicts(headcounts))
        
        return all_conflicts
    
    def resolve_budget_conflict(self, conflict: Conflict, 
                                 priority_order: List[str] = None) -> Dict[str, float]:
        """
        Resolve a budget conflict by proportionally reducing allocations.
        Priority agents get proportionally more of their request.
        """
        if conflict.conflict_type != "budget_overrun":
            return conflict.agent_requests
        
        available = self.memory.get_available_budget()
        requests = conflict.agent_requests
        total_requested = sum(requests.values())
        
        # Default priority: Sales > Operations > Marketing > Support > HR
        priority_order = priority_order or ["sales", "operations", "marketing", "support", "hr"]
        
        # Calculate proportional reduction with priority weighting
        reduction_ratio = available / total_requested
        resolved = {}
        
        for i, agent in enumerate(priority_order):
            if agent in requests:
                # Higher priority = less reduction
                priority_bonus = 1 + (0.1 * (len(priority_order) - i) / len(priority_order))
                resolved[agent] = min(requests[agent], requests[agent] * reduction_ratio * priority_bonus)
        
        # Add any agents not in priority list
        for agent, amount in requests.items():
            if agent not in resolved:
                resolved[agent] = amount * reduction_ratio * 0.8
        
        # Normalize to ensure we don't exceed available
        total_resolved = sum(resolved.values())
        if total_resolved > available:
            scale = available / total_resolved
            resolved = {a: v * scale for a, v in resolved.items()}
        
        # Update conflict
        conflict.resolution = f"Proportionally reduced budgets to fit ₹{available:,.0f} ceiling"
        conflict.resolved = True
        
        self.logger.log_conflict(
            agents=conflict.agents_involved,
            conflict_type=conflict.conflict_type,
            desc=conflict.description,
            resolution=conflict.resolution,
            resolved=True
        )
        
        self.memory.add_conflict({
            "id": conflict.id,
            "type": conflict.conflict_type,
            "resolution": conflict.resolution,
            "original_requests": requests,
            "resolved_allocations": resolved
        })
        
        return resolved
    
    def resolve_headcount_conflict(self, conflict: Conflict,
                                    priority_order: List[str] = None) -> Dict[str, int]:
        """Resolve a headcount conflict by reducing allocations."""
        if conflict.conflict_type != "headcount_overrun":
            return conflict.agent_requests
        
        available = self.memory.get_available_headcount()
        requests = conflict.agent_requests
        total_requested = sum(requests.values())
        
        priority_order = priority_order or ["sales", "operations", "support", "marketing", "hr"]
        
        # Allocate by priority until exhausted
        resolved = {}
        remaining = available
        
        for agent in priority_order:
            if agent in requests and remaining > 0:
                allocation = min(requests[agent], remaining)
                resolved[agent] = allocation
                remaining -= allocation
        
        # Anyone else gets 0
        for agent in requests:
            if agent not in resolved:
                resolved[agent] = 0
        
        conflict.resolution = f"Allocated {available} positions by priority"
        conflict.resolved = True
        
        self.logger.log_conflict(
            agents=conflict.agents_involved,
            conflict_type=conflict.conflict_type,
            desc=conflict.description,
            resolution=conflict.resolution,
            resolved=True
        )
        
        return resolved
    
    def get_conflict_summary(self) -> Dict[str, Any]:
        """Get summary of all conflicts."""
        return {
            "total": len(self.conflicts),
            "resolved": sum(1 for c in self.conflicts if c.resolved),
            "pending": sum(1 for c in self.conflicts if not c.resolved),
            "conflicts": [
                {
                    "id": c.id,
                    "type": c.conflict_type,
                    "agents": c.agents_involved,
                    "resolved": c.resolved,
                    "resolution": c.resolution
                }
                for c in self.conflicts
            ]
        }
