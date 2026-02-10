# Agentic Enterprise Operating System

A multi-agent enterprise decision system for a mid-sized insurance company that converts high-level executive intent into governed, constraint-compliant execution plans.

## Features

- **7 Autonomous Agents**: CEO Orchestrator, Sales, Marketing, Finance, Operations, Support, HR
- **Deterministic Constraint Enforcement**: Budget (₹10Cr) and Headcount (120) limits enforced programmatically
- **Conflict Detection & Resolution**: Automatic detection and LLM-guided resolution of agent conflicts
- **Full Audit Trail**: Complete decision traceability for governance

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file with your Gemini API key:
```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

3. Run the system:
```bash
python src/main.py
```

## Usage

When prompted, enter a CEO directive. Examples:
- "Increase market share by 15% this quarter while reducing customer churn"
- "Launch a new term insurance product targeting millennials within 3 months"

## Architecture

```
src/
├── agents/          # All 7 autonomous agents
├── core/            # Enterprise memory, constraints, audit
├── llm/             # Gemini API integration
├── data/            # Mock enterprise systems
└── main.py          # Entry point
```

## Governance Rules

- Budget ceiling: ₹10,000,000 quarterly
- Headcount limit: 120 employees
- Pricing changes require Finance approval
- Hiring requires Finance approval
- No misleading marketing claims
