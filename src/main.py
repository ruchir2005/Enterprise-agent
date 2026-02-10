"""
Agentic Enterprise Operating System - Main Entry Point
"""

import json
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

from agents.ceo_orchestrator import CEOOrchestrator
from core.enterprise_memory import reset_enterprise_memory
from core.audit_logger import reset_audit_logger


console = Console()


def print_header():
    """Print system header."""
    console.print(Panel.fit(
        "[bold blue]AGENTIC ENTERPRISE OPERATING SYSTEM[/bold blue]\n"
        "[dim]Mid-sized Insurance Company | Multi-Agent Decision System[/dim]",
        border_style="blue"
    ))
    console.print()


def print_executive_summary(summary: str):
    """Print the executive summary."""
    console.print("\n")
    console.print(Panel(
        Markdown(summary),
        title="[bold green]CEO EXECUTIVE SUMMARY[/bold green]",
        border_style="green"
    ))


def print_department_plans(plans: dict):
    """Print department-level plans."""
    console.print("\n[bold yellow]DEPARTMENT EXECUTION PLANS[/bold yellow]\n")
    
    for dept, plan in plans.items():
        console.print(f"[bold cyan]━━━ {dept.upper()} AGENT ━━━[/bold cyan]")
        console.print(f"  [bold]Action Plan:[/bold]")
        for action in plan.get("action_plan", [])[:3]:
            console.print(f"    • {action}")
        console.print(f"  [bold]Budget Request:[/bold] ₹{plan.get('budget_request', 0):,.0f}")
        console.print(f"  [bold]Headcount Request:[/bold] {plan.get('headcount_request', 0)}")
        console.print(f"  [bold]Confidence:[/bold] {plan.get('confidence', 0)*100:.0f}%")
        console.print(f"  [bold]Key KPIs:[/bold] {', '.join(plan.get('kpis', [])[:2])}")
        console.print()


def print_conflicts(conflicts: list, resolution: dict):
    """Print conflict detection and resolution."""
    if conflicts:
        console.print("\n[bold red]CONFLICTS DETECTED & RESOLVED[/bold red]\n")
        for conflict in conflicts:
            console.print(f"  ⚠️  [yellow]{conflict['type']}[/yellow]: {conflict['description']}")
        
        if resolution.get("conflict_summary", {}).get("resolved", 0) > 0:
            console.print(f"\n  ✅ [green]All conflicts resolved through negotiation[/green]")
    else:
        console.print("\n[green]✅ No conflicts detected[/green]")


def print_audit_summary(audit_log: list):
    """Print audit log summary."""
    console.print("\n[bold magenta]AUDIT & TRACEABILITY LOG[/bold magenta]\n")
    
    for event in audit_log[:10]:  # Show first 10 events
        console.print(f"  [{event['id']}] {event['agent_name']}: {event['action'][:50]}...")
        console.print(f"        Outcome: {event['outcome']}")
    
    if len(audit_log) > 10:
        console.print(f"\n  ... and {len(audit_log) - 10} more events")


def save_output(output: dict, filename: str = None):
    """Save output to JSON file."""
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output_{timestamp}.json"
    
    with open(filename, 'w') as f:
        json.dump(output, f, indent=2, default=str)
    
    console.print(f"\n[dim]Full output saved to: {filename}[/dim]")


def run_enterprise_system(directive: str) -> dict:
    """Run the enterprise system with a CEO directive."""
    # Reset state for fresh run
    reset_enterprise_memory()
    reset_audit_logger()
    
    # Initialize CEO Orchestrator
    ceo = CEOOrchestrator()
    
    # Execute the workflow
    output = ceo.execute(directive)
    
    return output


def main():
    """Main entry point."""
    print_header()
    
    # Default test directives
    test_directives = [
        "Increase market share by 15% this quarter while reducing customer churn by 25%",
        "Launch a new term insurance product targeting millennials within 3 months"
    ]
    
    console.print("[bold]Enter CEO directive (or press Enter for demo):[/bold]")
    console.print(f"[dim]Demo: {test_directives[0]}[/dim]\n")
    
    try:
        user_input = input("> ").strip()
    except EOFError:
        user_input = ""
    
    directive = user_input if user_input else test_directives[0]
    
    console.print(f"\n[bold]Processing directive:[/bold] {directive}\n")
    
    # Execute
    output = run_enterprise_system(directive)
    
    # Display results
    print_executive_summary(output.get("executive_summary", "No summary generated"))
    print_department_plans(output.get("department_plans", {}))
    print_conflicts(output.get("conflicts", []), output.get("resolution", {}))
    print_audit_summary(output.get("audit_log", []))
    
    # Save full output
    save_output(output)
    
    console.print("\n[bold green]✅ Enterprise plan generated successfully[/bold green]\n")
    
    return output


if __name__ == "__main__":
    main()
