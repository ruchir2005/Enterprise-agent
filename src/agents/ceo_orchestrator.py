"""
CEO Orchestrator Agent - Central coordination and STRICT governance enforcement.
"""

from typing import Dict, List, Any
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent, AgentProposal
from agents.sales_agent import SalesAgent
from agents.marketing_agent import MarketingAgent
from agents.finance_agent import FinanceAgent
from agents.operations_agent import OperationsAgent
from agents.support_agent import SupportAgent
from agents.hr_agent import HRAgent

from core.enterprise_memory import EnterpriseMemory, get_enterprise_memory
from core.constraint_validator import ConstraintValidator
from core.conflict_resolver import ConflictResolver
from core.audit_logger import AuditLogger, AuditEventType, get_audit_logger
from llm.gemini_client import GeminiClient, get_gemini_client


class CEOOrchestrator(BaseAgent):
    """CEO Orchestrator - Central command with STRICT governance enforcement."""
    
    def __init__(self, **kwargs):
        super().__init__(
            name="CEO Orchestrator",
            responsibilities=[
                "Interpret strategic intent",
                "Decompose into sub-objectives",
                "Route to functional agents",
                "ENFORCE governance strictly",
                "Detect and resolve conflicts",
                "Reject non-compliant proposals"
            ],
            restrictions=[
                "MUST enforce all hard constraints",
                "CANNOT override deterministic validation",
                "MUST reject proposals exceeding limits"
            ],
            **kwargs
        )
        
        self.agents = {
            "sales": SalesAgent(memory=self.memory, llm=self.llm, logger=self.logger),
            "marketing": MarketingAgent(memory=self.memory, llm=self.llm, logger=self.logger),
            "finance": FinanceAgent(memory=self.memory, llm=self.llm, logger=self.logger),
            "operations": OperationsAgent(memory=self.memory, llm=self.llm, logger=self.logger),
            "support": SupportAgent(memory=self.memory, llm=self.llm, logger=self.logger),
            "hr": HRAgent(memory=self.memory, llm=self.llm, logger=self.logger)
        }
        
        self.conflict_resolver = ConflictResolver(self.memory, self.logger)
        self.proposals: Dict[str, AgentProposal] = {}
        self.resolved_budgets: Dict[str, float] = {}
        self.resolved_headcounts: Dict[str, int] = {}
    
    def interpret_directive(self, directive: str) -> Dict[str, Any]:
        prompt = f"""
Interpret CEO directive for mid-sized insurance company:

DIRECTIVE: {directive}

Respond with JSON:
- interpreted_goals: List of 3-5 strategic goals
- sub_objectives: [{{"agent": "sales", "objective": "..."}}, ...]
- confidence: 0.0-1.0
- assumptions: Key assumptions

Agents: sales, marketing, finance, operations, support, hr
"""
        response = self.llm.generate(prompt, self.get_system_context())
        result = self.parse_llm_response(response)
        
        for goal in result.get("interpreted_goals", []):
            self.memory.add_strategic_goal(goal)
        
        self.logger.log_ceo_directive(directive, result.get("interpreted_goals", []))
        return result
    
    def collect_agent_proposals(self, sub_objectives: List[Dict]) -> Dict[str, AgentProposal]:
        proposals = {}
        for obj in sub_objectives:
            agent_name = obj.get("agent", "").lower()
            objective = obj.get("objective", "")
            if agent_name in self.agents:
                print(f"  → {agent_name.title()} Agent analyzing...")
                proposals[agent_name] = self.agents[agent_name].analyze(objective)
        self.proposals = proposals
        return proposals
    
    def detect_conflicts(self) -> List[Dict]:
        """Detect ALL constraint violations - MANDATORY."""
        proposals_dict = {
            name: {"budget_request": p.budget_request, "headcount_request": p.headcount_request}
            for name, p in self.proposals.items()
        }
        conflicts = self.conflict_resolver.detect_all_conflicts(proposals_dict)
        
        conflict_list = []
        for c in conflicts:
            conflict_list.append({
                "id": c.id,
                "type": c.conflict_type,
                "description": c.description,
                "agents": c.agents_involved,
                "original_requests": c.agent_requests,
                "severity": c.severity
            })
        
        return conflict_list
    
    def resolve_conflicts(self) -> Dict[str, Any]:
        """Resolve conflicts with STRICT enforcement - MANDATORY."""
        resolved_budgets = {}
        resolved_headcount = {}
        
        for conflict in self.conflict_resolver.conflicts:
            if not conflict.resolved:
                if conflict.conflict_type == "budget_overrun":
                    resolved_budgets = self.conflict_resolver.resolve_budget_conflict(conflict)
                    self.resolved_budgets = resolved_budgets
                    
                    # Log each budget reduction
                    for agent, original in conflict.agent_requests.items():
                        new_amount = resolved_budgets.get(agent, 0)
                        if new_amount < original:
                            self.logger.log_event(
                                event_type=AuditEventType.CONSTRAINT_VIOLATION,
                                agent_name="CEO Orchestrator",
                                action=f"REDUCED {agent} budget: ₹{original:,.0f} → ₹{new_amount:,.0f}",
                                reasoning="Budget ceiling constraint enforcement",
                                constraints=["quarterly_budget_ceiling"],
                                outcome="REVISED",
                                metadata={"original": original, "revised": new_amount, "reduction": original - new_amount}
                            )
                            
                elif conflict.conflict_type == "headcount_overrun":
                    resolved_headcount = self.conflict_resolver.resolve_headcount_conflict(conflict)
                    self.resolved_headcounts = resolved_headcount
                    
                    # Log each headcount reduction
                    for agent, original in conflict.agent_requests.items():
                        new_count = resolved_headcount.get(agent, 0)
                        if new_count < original:
                            self.logger.log_event(
                                event_type=AuditEventType.CONSTRAINT_VIOLATION,
                                agent_name="CEO Orchestrator",
                                action=f"REJECTED {agent} headcount: {original} → {new_count}",
                                reasoning="Headcount limit constraint - no positions available",
                                constraints=["max_headcount_limit"],
                                outcome="REJECTED" if new_count == 0 else "REVISED",
                                metadata={"original": original, "revised": new_count}
                            )
        
        return {
            "resolved_budgets": resolved_budgets,
            "resolved_headcount": resolved_headcount,
            "conflict_summary": self.conflict_resolver.get_conflict_summary()
        }
    
    def validate_and_approve(self, resolution: Dict) -> Dict[str, Any]:
        """Validate and approve with STRICT constraint enforcement - MANDATORY."""
        approvals = {}
        rejections = {}
        finance = self.agents["finance"]
        
        available_budget = self.memory.get_available_budget()
        available_headcount = self.memory.get_available_headcount()
        
        for name, proposal in self.proposals.items():
            original_budget = proposal.budget_request
            original_headcount = proposal.headcount_request
            
            # Use resolved values if conflicts were detected
            final_budget = self.resolved_budgets.get(name, original_budget)
            final_headcount = self.resolved_headcounts.get(name, original_headcount)
            
            violations = []
            budget_approved = True
            headcount_approved = True
            
            # STRICT headcount enforcement
            if available_headcount <= 0 and final_headcount > 0:
                headcount_approved = False
                final_headcount = 0
                violations.append({
                    "type": "headcount_limit_exceeded",
                    "message": f"Requested {original_headcount} positions but 0 available. ALL HIRING REJECTED.",
                    "constraint": "max_headcount = 120, current = 120"
                })
                self.logger.log_event(
                    event_type=AuditEventType.DECISION_REJECTED,
                    agent_name="Finance Agent",
                    action=f"REJECTED {name} headcount request: {original_headcount} → 0",
                    reasoning="No headcount capacity available. Hard limit enforced.",
                    constraints=["max_headcount_limit"],
                    outcome="REJECTED"
                )
            
            # STRICT budget enforcement
            if final_budget > available_budget:
                budget_approved = False
                violations.append({
                    "type": "budget_limit_exceeded",
                    "message": f"Requested ₹{original_budget:,.0f} exceeds available ₹{available_budget:,.0f}",
                    "constraint": "quarterly_budget_ceiling = ₹10,000,000"
                })
                
            # Determine final status
            if violations:
                if budget_approved and not headcount_approved:
                    # Budget OK, headcount rejected
                    status = "PARTIAL_REJECTION"
                    budget_result = finance.approve_agent_budget(name, final_budget)
                    available_budget -= final_budget
                    
                    rejections[name] = {
                        "original_request": {
                            "budget": original_budget,
                            "headcount": original_headcount
                        },
                        "violations": violations,
                        "revised_values": {
                            "budget": final_budget,
                            "headcount": 0
                        },
                        "status": status,
                        "reason": "Headcount request rejected - no capacity available"
                    }
                    approvals[name] = {
                        "budget": {"approved": True, "amount": final_budget},
                        "headcount": {"approved": False, "count": 0, "reason": "No capacity"},
                        "status": "PARTIAL"
                    }
                else:
                    status = "REJECTED"
                    rejections[name] = {
                        "original_request": {
                            "budget": original_budget,
                            "headcount": original_headcount
                        },
                        "violations": violations,
                        "status": status
                    }
            else:
                # Fully approved
                budget_result = finance.approve_agent_budget(name, final_budget)
                hc_result = finance.approve_agent_headcount(name, final_headcount)
                available_budget -= final_budget
                available_headcount -= final_headcount
                
                was_revised = (final_budget < original_budget) or (final_headcount < original_headcount)
                
                approvals[name] = {
                    "original_request": {
                        "budget": original_budget,
                        "headcount": original_headcount
                    },
                    "approved_values": {
                        "budget": final_budget,
                        "headcount": final_headcount
                    },
                    "budget": budget_result,
                    "headcount": hc_result,
                    "status": "REVISED" if was_revised else "APPROVED",
                    "revision_reason": "Proportionally reduced to fit constraints" if was_revised else None
                }
                
                self.logger.log_event(
                    event_type=AuditEventType.APPROVAL_GRANTED,
                    agent_name="Finance Agent",
                    action=f"{'REVISED' if was_revised else 'APPROVED'} {name}: Budget ₹{final_budget:,.0f}, Headcount {final_headcount}",
                    reasoning="Constraint-compliant allocation",
                    constraints=["budget_ceiling", "headcount_limit"],
                    outcome="REVISED" if was_revised else "APPROVED"
                )
        
        return {"approvals": approvals, "rejections": rejections}
    
    def generate_executive_summary(self, directive: str, resolution: Dict, approvals: Dict) -> str:
        total_budget = sum(p.budget_request for p in self.proposals.values())
        total_headcount = sum(p.headcount_request for p in self.proposals.values())
        
        approved_budget = sum(
            a.get("approved_values", {}).get("budget", 0) 
            for a in approvals.get("approvals", {}).values()
        )
        approved_headcount = sum(
            a.get("approved_values", {}).get("headcount", 0)
            for a in approvals.get("approvals", {}).values()
        )
        
        rejections = approvals.get("rejections", {})
        
        prompt = f"""
Generate CEO executive summary with GOVERNANCE ENFORCEMENT RESULTS:

DIRECTIVE: {directive}

ORIGINAL REQUESTS:
- Total Budget Requested: ₹{total_budget:,.0f}
- Total Headcount Requested: {total_headcount}

CONSTRAINTS ENFORCED:
- Budget Ceiling: ₹10,000,000 (Available: ₹{self.memory.get_available_budget():,.0f})
- Headcount Limit: 120 (Available: {self.memory.get_available_headcount()})

GOVERNANCE ACTIONS:
- Conflicts Detected: {len(self.conflict_resolver.conflicts)}
- Rejections: {len(rejections)}
- Approved Budget: ₹{approved_budget:,.0f}
- Approved Headcount: {approved_headcount}

REJECTIONS: {json.dumps(rejections, indent=2)}

Include: Constraints enforced, Rejections with reasons, Approved allocations, Risks, KPIs.
"""
        return self.llm.generate(prompt, "You are the CEO Orchestrator. Emphasize governance enforcement.")
    
    def execute(self, ceo_directive: str) -> Dict[str, Any]:
        print("\n" + "="*60)
        print("AGENTIC ENTERPRISE OPERATING SYSTEM")
        print("GOVERNANCE ENFORCEMENT MODE")
        print("="*60)
        
        print("\n[1/6] Interpreting CEO directive...")
        interpretation = self.interpret_directive(ceo_directive)
        
        print("\n[2/6] Collecting agent proposals...")
        proposals = self.collect_agent_proposals(interpretation.get("sub_objectives", []))
        
        print("\n[3/6] Detecting conflicts (MANDATORY)...")
        conflicts = self.detect_conflicts()
        if conflicts:
            print(f"  ⚠ {len(conflicts)} CONFLICT(S) DETECTED - ENFORCEMENT REQUIRED")
            for c in conflicts:
                print(f"    → {c['type']}: {c['description']}")
        else:
            print("  ✓ No conflicts detected")
        
        print("\n[4/6] Resolving conflicts with STRICT enforcement...")
        resolution = self.resolve_conflicts()
        
        print("\n[5/6] Validating and approving (DETERMINISTIC)...")
        approval_results = self.validate_and_approve(resolution)
        rejections = approval_results.get("rejections", {})
        if rejections:
            print(f"  ⚠ {len(rejections)} REJECTION(S)")
            for name, rej in rejections.items():
                print(f"    → {name}: {rej.get('reason', rej.get('status'))}")
        
        print("\n[6/6] Generating executive summary...")
        summary = self.generate_executive_summary(ceo_directive, resolution, approval_results)
        
        return {
            "directive": ceo_directive,
            "interpretation": interpretation,
            "department_plans": {n: p.to_dict() for n, p in proposals.items()},
            "conflicts": conflicts,
            "resolution": resolution,
            "approvals": approval_results,
            "executive_summary": summary,
            "audit_log": self.logger.get_full_log(),
            "enterprise_state": self.memory.get_enterprise_context()
        }
    
    def analyze(self, objective: str) -> AgentProposal:
        return AgentProposal(agent_name=self.name, action_plan=["Use execute()"],
            budget_request=0, headcount_request=0, kpis=[], risks=[],
            confidence=1.0, assumptions=[], what_would_change="")
