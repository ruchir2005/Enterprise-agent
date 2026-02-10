"""
Gemini LLM Client - Integration with Google's Gemini API for agent reasoning.
"""

import os
import time
from pathlib import Path
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

# Load .env from project root (parent of src/)
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(env_path)

# Check for mock mode
MOCK_MODE = os.getenv("MOCK_MODE", "false").lower() == "true"

# Rate limiting configuration (seconds between API calls)
RATE_LIMIT_DELAY = 4  # 4 seconds between calls to stay within free tier


class GeminiClient:
    """Client for Gemini API interactions with rate limiting."""
    
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model = None
        self._last_call_time = 0
        
        if not MOCK_MODE:
            if not self.api_key or self.api_key == "your_gemini_api_key_here":
                print("⚠️  No valid GEMINI_API_KEY found. Running in MOCK mode.")
                self._mock_mode = True
            else:
                try:
                    import google.generativeai as genai
                    genai.configure(api_key=self.api_key)
                    self.model = genai.GenerativeModel('gemini-2.0-flash')
                    self._mock_mode = False
                    print("✓ Gemini API initialized with rate limiting (4s between calls)")
                except Exception as e:
                    print(f"⚠️  Failed to initialize Gemini: {e}. Running in MOCK mode.")
                    self._mock_mode = True
        else:
            self._mock_mode = True
    
    def _apply_rate_limit(self):
        """Apply rate limiting to avoid exceeding free tier quotas."""
        if not self._mock_mode:
            elapsed = time.time() - self._last_call_time
            if elapsed < RATE_LIMIT_DELAY:
                wait_time = RATE_LIMIT_DELAY - elapsed
                print(f"    [Rate limit: waiting {wait_time:.1f}s]")
                time.sleep(wait_time)
            self._last_call_time = time.time()
    
    def generate(self, prompt: str, system_context: str = "") -> str:
        """Generate a response from the LLM with rate limiting."""
        if self._mock_mode:
            return self._mock_generate(prompt, system_context)
        
        self._apply_rate_limit()
        
        try:
            full_prompt = f"{system_context}\n\n{prompt}" if system_context else prompt
            response = self.model.generate_content(full_prompt)
            return response.text
        except Exception as e:
            print(f"⚠️  Gemini API error: {e}. Using mock response.")
            return self._mock_generate(prompt, system_context)
    
    def _mock_generate(self, prompt: str, system_context: str = "") -> str:
        """Generate mock responses for testing without API."""
        prompt_lower = prompt.lower()
        context_lower = system_context.lower()
        
        # Check system context for specific agents first (more reliable)
        if "sales agent" in context_lower:
            return self._mock_sales_plan()
        elif "marketing agent" in context_lower:
            return self._mock_marketing_plan()
        elif "finance agent" in context_lower:
            return self._mock_finance_plan()
        elif "operations agent" in context_lower:
            return self._mock_operations_plan()
        elif "support agent" in context_lower or "customer support" in context_lower:
            return self._mock_support_plan()
        elif "hr agent" in context_lower:
            return self._mock_hr_plan()
        elif "ceo orchestrator" in context_lower:
            if "interpret" in prompt_lower:
                return self._mock_ceo_interpretation()
            elif "executive summary" in prompt_lower:
                return self._mock_executive_summary()
            elif "conflict" in prompt_lower:
                return self._mock_conflict_resolution()
                
        # Fallback to prompt keywords if system context checks fail
        
        if "interpret" in prompt_lower and "ceo" in prompt_lower:
            return self._mock_ceo_interpretation()
        elif "executive summary" in prompt_lower:
            return self._mock_executive_summary()
        elif "hr" in prompt_lower or "human resource" in prompt_lower or "workforce" in prompt_lower:
            return self._mock_hr_plan()
        elif "marketing" in prompt_lower or "campaign" in prompt_lower or "brand" in prompt_lower:
            return self._mock_marketing_plan()
        elif "sales" in prompt_lower or "pipeline" in prompt_lower or "revenue" in prompt_lower:
            return self._mock_sales_plan()
        elif "finance" in prompt_lower or "budget" in prompt_lower or "roi" in prompt_lower:
            return self._mock_finance_plan()
        elif "operations" in prompt_lower or "capacity" in prompt_lower or "sla" in prompt_lower:
            return self._mock_operations_plan()
        elif "support" in prompt_lower or "churn" in prompt_lower or "ticket" in prompt_lower:
            return self._mock_support_plan()
        elif "conflict" in prompt_lower:
            return self._mock_conflict_resolution()
        else:
            return self._mock_generic_response()
    
    def _mock_ceo_interpretation(self) -> str:
        return """
{
    "interpreted_goals": [
        "Increase market share through targeted customer acquisition",
        "Reduce customer churn through improved service quality",
        "Optimize operational efficiency to support growth"
    ],
    "sub_objectives": [
        {"agent": "sales", "objective": "Define lead generation and conversion targets"},
        {"agent": "marketing", "objective": "Design customer acquisition campaigns"},
        {"agent": "finance", "objective": "Validate budget allocation and ROI"},
        {"agent": "operations", "objective": "Ensure capacity for growth"},
        {"agent": "support", "objective": "Identify and address churn risks"},
        {"agent": "hr", "objective": "Plan workforce for growth initiatives"}
    ],
    "confidence": 0.85,
    "assumptions": ["Market conditions remain stable", "Competitor activity unchanged"]
}
"""
    
    def _mock_sales_plan(self) -> str:
        return """
{
    "action_plan": [
        "Implement lead scoring system for pipeline optimization",
        "Launch enterprise sales program targeting large corporates",
        "Introduce cross-sell initiatives for existing customers",
        "Hire 10 new sales executives for territory expansion"
    ],
    "budget_request": 3500000,
    "headcount_request": 10,
    "kpis": ["Lead conversion rate: 25%", "Pipeline value: ₹50Cr", "New logos: 150"],
    "risks": ["Sales cycle may be longer than expected", "Competition for enterprise deals"],
    "confidence": 0.78,
    "assumptions": ["CRM system upgrade approved", "Marketing support available"],
    "what_would_change": "If market conditions deteriorate, targets would need revision"
}
"""
    
    def _mock_marketing_plan(self) -> str:
        return """
{
    "action_plan": [
        "Launch digital-first brand awareness campaign",
        "Implement content marketing for thought leadership",
        "Run targeted performance marketing for lead generation",
        "Build in-house creative team of 6 specialists"
    ],
    "budget_request": 4000000,
    "headcount_request": 6,
    "kpis": ["Brand awareness: +20%", "Marketing qualified leads: 500", "CAC: ₹15,000"],
    "risks": ["Ad costs may increase", "Content production delays"],
    "confidence": 0.72,
    "assumptions": ["Creative agency partnership continues", "Digital channels remain effective"],
    "what_would_change": "If digital ad costs rise 30%+, would shift to organic channels"
}
"""
    
    def _mock_finance_plan(self) -> str:
        return """
{
    "action_plan": [
        "Establish quarterly budget review cadence",
        "Implement ROI tracking for all initiatives",
        "Create scenario models for risk assessment",
        "Enforce strict governance on all allocations"
    ],
    "budget_request": 500000,
    "headcount_request": 1,
    "kpis": ["Budget variance: <5%", "ROI tracking coverage: 100%", "Governance compliance: 100%"],
    "risks": ["Revenue targets may not materialize", "Unexpected cost increases"],
    "confidence": 0.85,
    "assumptions": ["All agents comply with allocated budgets"],
    "what_would_change": "If revenue projections change, reallocate budgets accordingly"
}
"""
    
    def _mock_operations_plan(self) -> str:
        return """
{
    "action_plan": [
        "Optimize claims processing workflow - reduce TAT by 30%",
        "Implement real-time capacity planning dashboard",
        "Enhance SLA monitoring with automated alerts",
        "Deploy workflow automation for policy issuance"
    ],
    "budget_request": 2000000,
    "headcount_request": 5,
    "kpis": ["Claims processing time: -30%", "SLA compliance: 98%", "Process automation: 50%", "Policy issuance TAT: -40%"],
    "risks": ["System integration challenges", "Training time for new processes"],
    "confidence": 0.80,
    "assumptions": ["IT support available", "No major system changes required"],
    "what_would_change": "If claims volume increases beyond forecast, need additional automation investment"
}
"""
    
    def _mock_support_plan(self) -> str:
        return """
{
    "action_plan": [
        "Implement proactive churn detection using ML models",
        "Launch voice-of-customer feedback program",
        "Create dedicated 5-person retention team",
        "Deploy 24/7 chat support for high-value customers"
    ],
    "budget_request": 1200000,
    "headcount_request": 5,
    "kpis": ["NPS: +15 points", "First response time: <1 hour", "Churn rate: -25%", "CSAT: 4.5+"],
    "risks": ["Churn drivers may be beyond service control", "Customer expectations rising"],
    "confidence": 0.75,
    "churn_signals": ["Claim disputes rising 15%", "Policy renewal rates down 8%", "NPS declining in metro regions"],
    "assumptions": ["Product quality remains stable", "Competitive pricing maintained"],
    "what_would_change": "If pricing becomes uncompetitive, support alone cannot prevent churn"
}
"""
    
    def _mock_hr_plan(self) -> str:
        return """
{
    "action_plan": [
        "Fast-track hiring for 15 critical roles across departments",
        "Implement skills assessment for internal promotions",
        "Launch internal mobility initiative",
        "Partner with 3 recruitment agencies for specialized roles"
    ],
    "budget_request": 1000000,
    "headcount_request": 15,
    "kpis": ["Time to hire: 25 days", "Offer acceptance: 85%", "Internal mobility: 20%", "Training completion: 100%"],
    "risks": ["Talent market highly competitive", "Onboarding capacity may be exceeded"],
    "confidence": 0.68,
    "skill_gaps": ["Digital marketing expertise (4 roles)", "Data analytics (3 roles)", "Enterprise sales (5 roles)", "Claims processing (3 roles)"],
    "assumptions": ["Compensation bands competitive", "Remote work options available"],
    "what_would_change": "If talent market tightens further, may need 20% compensation adjustment"
}
"""
    
    def _mock_executive_summary(self) -> str:
        return """
## CEO Executive Summary

### Strategic Options Considered
1. **Aggressive Growth**: Heavy investment in sales and marketing (₹6M+) - Higher risk, higher reward
2. **Balanced Approach**: Moderate investment across all functions (₹7-8M) - Recommended
3. **Conservative**: Focus on retention and operations (₹5M) - Lower risk, slower growth

### Recommended Plan
Proceed with the **Balanced Approach** with the following key initiatives:
- Sales: Enterprise sales program with ₹2M budget
- Marketing: Digital-first campaigns with ₹2.5M budget (reduced from ₹3.5M request)
- Operations: Process optimization for capacity
- Support: Proactive churn detection system

### Budget Impact
- **Total Allocated**: ₹7,500,000 of ₹10,000,000 ceiling
- **Reserve Maintained**: ₹2,500,000 for contingencies
- **ROI Target**: 3x within 12 months

### Headcount Impact
- **New Hires Approved**: 15 of 25 available positions
- **Focus Areas**: Sales (6), Marketing (3), Operations (3), Support (2), HR (1)

### Key Risks
1. Market conditions may shift - Mitigation: Quarterly reviews
2. Talent acquisition challenges - Mitigation: Competitive packages
3. Customer churn drivers beyond control - Mitigation: Multi-pronged retention

### Success KPIs
- Market share: +15% by quarter end
- Churn rate: -25% reduction
- NPS: +15 points improvement
- Pipeline value: ₹50Cr by quarter end
"""
    
    def _mock_conflict_resolution(self) -> str:
        return """
{
    "conflict_analysis": "Marketing and Finance have conflicting budget expectations",
    "resolution": "Reduce Marketing budget from ₹3.5M to ₹2.5M, prioritize digital channels",
    "trade_offs": "Lower brand awareness investment, focus on performance marketing",
    "revised_marketing_budget": 2500000,
    "confidence": 0.80
}
"""
    
    def _mock_generic_response(self) -> str:
        return """
{
    "response": "Analysis complete",
    "confidence": 0.75,
    "assumptions": ["Standard operating conditions apply"]
}
"""


_gemini_client: Optional[GeminiClient] = None

def get_gemini_client() -> GeminiClient:
    global _gemini_client
    if _gemini_client is None:
        _gemini_client = GeminiClient()
    return _gemini_client
