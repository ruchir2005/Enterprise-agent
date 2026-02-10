"""
Mock Enterprise Systems - Simulated CRM, Finance, HR, and Support data.
"""

from typing import Dict, List, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
import random


@dataclass
class Customer:
    id: str
    name: str
    policy_type: str
    premium: float
    tenure_months: int
    claims_count: int
    nps_score: int
    churn_risk: str  # low, medium, high


@dataclass
class Lead:
    id: str
    company_name: str
    contact_name: str
    policy_interest: str
    estimated_premium: float
    stage: str  # prospect, qualified, proposal, negotiation, closed
    probability: float


@dataclass
class Employee:
    id: str
    name: str
    department: str
    role: str
    tenure_months: int
    performance_rating: float


class MockEnterpriseData:
    """Simulated enterprise systems data for the insurance company."""
    
    def __init__(self):
        self._generate_data()
    
    def _generate_data(self):
        """Generate realistic mock data."""
        # Customer base
        policy_types = ["Term Life", "Health", "Motor", "Home", "Travel"]
        self.customers = [
            Customer(
                id=f"CUST-{i:05d}",
                name=f"Customer {i}",
                policy_type=random.choice(policy_types),
                premium=random.randint(10000, 500000),
                tenure_months=random.randint(1, 120),
                claims_count=random.randint(0, 5),
                nps_score=random.randint(1, 10),
                churn_risk=random.choice(["low", "medium", "high"])
            )
            for i in range(1, 5001)
        ]
        
        # Sales pipeline
        stages = ["prospect", "qualified", "proposal", "negotiation", "closed"]
        self.leads = [
            Lead(
                id=f"LEAD-{i:05d}",
                company_name=f"Company {i}",
                contact_name=f"Contact {i}",
                policy_interest=random.choice(policy_types),
                estimated_premium=random.randint(50000, 2000000),
                stage=random.choice(stages),
                probability=random.uniform(0.1, 0.9)
            )
            for i in range(1, 501)
        ]
        
        # Employee base
        departments = ["Sales", "Marketing", "Finance", "Operations", "Support", "HR", "IT"]
        self.employees = [
            Employee(
                id=f"EMP-{i:05d}",
                name=f"Employee {i}",
                department=random.choice(departments),
                role=f"Role {i % 10}",
                tenure_months=random.randint(1, 180),
                performance_rating=round(random.uniform(2.5, 5.0), 1)
            )
            for i in range(1, 96)  # 95 current employees
        ]
    
    def get_crm_summary(self) -> Dict[str, Any]:
        """Get CRM summary for agents."""
        return {
            "total_customers": len(self.customers),
            "total_premium": sum(c.premium for c in self.customers),
            "avg_tenure_months": sum(c.tenure_months for c in self.customers) / len(self.customers),
            "churn_risk_distribution": {
                "high": len([c for c in self.customers if c.churn_risk == "high"]),
                "medium": len([c for c in self.customers if c.churn_risk == "medium"]),
                "low": len([c for c in self.customers if c.churn_risk == "low"])
            },
            "avg_nps": sum(c.nps_score for c in self.customers) / len(self.customers)
        }
    
    def get_pipeline_summary(self) -> Dict[str, Any]:
        """Get sales pipeline summary."""
        return {
            "total_leads": len(self.leads),
            "pipeline_value": sum(l.estimated_premium for l in self.leads),
            "stage_distribution": {
                stage: len([l for l in self.leads if l.stage == stage])
                for stage in ["prospect", "qualified", "proposal", "negotiation", "closed"]
            },
            "weighted_pipeline": sum(l.estimated_premium * l.probability for l in self.leads)
        }
    
    def get_hr_summary(self) -> Dict[str, Any]:
        """Get HR summary."""
        return {
            "total_employees": len(self.employees),
            "by_department": {
                dept: len([e for e in self.employees if e.department == dept])
                for dept in set(e.department for e in self.employees)
            },
            "avg_tenure": sum(e.tenure_months for e in self.employees) / len(self.employees),
            "avg_performance": sum(e.performance_rating for e in self.employees) / len(self.employees)
        }
    
    def get_support_metrics(self) -> Dict[str, Any]:
        """Get support/CX metrics."""
        high_risk = [c for c in self.customers if c.churn_risk == "high"]
        return {
            "high_risk_customers": len(high_risk),
            "high_risk_premium_at_risk": sum(c.premium for c in high_risk),
            "customers_with_claims": len([c for c in self.customers if c.claims_count > 0]),
            "avg_claims_per_customer": sum(c.claims_count for c in self.customers) / len(self.customers),
            "nps_distribution": {
                "promoters": len([c for c in self.customers if c.nps_score >= 9]),
                "passives": len([c for c in self.customers if 7 <= c.nps_score < 9]),
                "detractors": len([c for c in self.customers if c.nps_score < 7])
            }
        }


# Singleton
_mock_data = None

def get_mock_data() -> MockEnterpriseData:
    global _mock_data
    if _mock_data is None:
        _mock_data = MockEnterpriseData()
    return _mock_data
