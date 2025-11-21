"""
LangGraph workflow definition for the multi-agent repository auditor.
"""

from typing import Dict, Any
from langgraph.graph import StateGraph, END
from .state import RepoState
from .agents import (
    agent_1_repository_access,
    agent_2_syntax_validator,
    agent_3_structure_validator,
    agent_4_summarizer,
    agent_5_solution_reporter
)


def create_audit_workflow() -> StateGraph:
    """
    Create the LangGraph workflow for repository auditing.
    
    The workflow follows this sequence:
    Agent1 → Agent2 → Agent3 → Agent4 → Agent5 → END
    """
    
    # Initialize the state graph
    workflow = StateGraph(RepoState)
    
    # Add nodes (agents)
    workflow.add_node("agent_1_repository_access", agent_1_repository_access)
    workflow.add_node("agent_2_syntax_validator", agent_2_syntax_validator)
    workflow.add_node("agent_3_structure_validator", agent_3_structure_validator)
    workflow.add_node("agent_4_summarizer", agent_4_summarizer)
    workflow.add_node("agent_5_solution_reporter", agent_5_solution_reporter)
    
    # Define the workflow edges (sequential execution)
    workflow.add_edge("agent_1_repository_access", "agent_2_syntax_validator")
    workflow.add_edge("agent_2_syntax_validator", "agent_3_structure_validator")
    workflow.add_edge("agent_3_structure_validator", "agent_4_summarizer")
    workflow.add_edge("agent_4_summarizer", "agent_5_solution_reporter")
    workflow.add_edge("agent_5_solution_reporter", END)
    
    # Set the entry point
    workflow.set_entry_point("agent_1_repository_access")
    
    return workflow


def run_repository_audit(repository_url: str) -> Dict[str, Any]:
    """
    Run the complete repository audit workflow.
    
    Args:
        repository_url: GitHub repository URL to audit
        
    Returns:
        Final state containing the complete audit results
    """
    print(f"🚀 Starting repository audit for: {repository_url}")
    print("=" * 60)
    
    # Create the workflow
    workflow = create_audit_workflow()
    
    # Compile the workflow
    app = workflow.compile()
    
    # Initialize state
    initial_state = RepoState(repository_url=repository_url)
    
    try:
        # Execute the workflow
        final_state = app.invoke(initial_state)
        
        print("=" * 60)
        
        if "error" in final_state:
            print(f"❌ Audit failed: {final_state['error']}")
            return final_state
        
        # Print summary
        if "summary" in final_state:
            summary = final_state["summary"]
            print(f"✅ Audit completed successfully!")
            print(f"📊 Health Score: {summary['health_score']}/100")
            print(f"📁 Total Files: {summary['total_files']}")
            print(f"💻 Code Files: {summary['code_files']}")
            print(f"🚨 Critical Issues: {summary['critical_issues']}")
            print(f"⚠️  High Issues: {summary['high_issues']}")
            print(f"📝 Medium Issues: {summary['medium_issues']}")
            print(f"ℹ️  Low Issues: {summary['low_issues']}")
        
        return final_state
        
    except Exception as e:
        error_state = initial_state.copy()
        error_state["error"] = f"Workflow execution failed: {str(e)}"
        print(f"❌ Workflow error: {e}")
        return error_state


def should_continue_after_error(state: RepoState) -> str:
    """
    Conditional edge function to handle errors in the workflow.
    
    Args:
        state: Current workflow state
        
    Returns:
        Next node name or END
    """
    if "error" in state:
        return END
    return "continue"


def create_robust_audit_workflow() -> StateGraph:
    """
    Create a more robust workflow with error handling.
    
    This version includes conditional edges to handle errors gracefully.
    """
    
    # Initialize the state graph
    workflow = StateGraph(RepoState)
    
    # Add nodes (agents)
    workflow.add_node("agent_1_repository_access", agent_1_repository_access)
    workflow.add_node("agent_2_syntax_validator", agent_2_syntax_validator)
    workflow.add_node("agent_3_structure_validator", agent_3_structure_validator)
    workflow.add_node("agent_4_summarizer", agent_4_summarizer)
    workflow.add_node("agent_5_solution_reporter", agent_5_solution_reporter)
    
    # Add conditional edges with error handling
    workflow.add_conditional_edges(
        "agent_1_repository_access",
        lambda state: END if "error" in state else "agent_2_syntax_validator"
    )
    
    workflow.add_conditional_edges(
        "agent_2_syntax_validator",
        lambda state: END if "error" in state else "agent_3_structure_validator"
    )
    
    workflow.add_conditional_edges(
        "agent_3_structure_validator",
        lambda state: END if "error" in state else "agent_4_summarizer"
    )
    
    workflow.add_conditional_edges(
        "agent_4_summarizer",
        lambda state: END if "error" in state else "agent_5_solution_reporter"
    )
    
    workflow.add_edge("agent_5_solution_reporter", END)
    
    # Set the entry point
    workflow.set_entry_point("agent_1_repository_access")
    
    return workflow


def run_robust_repository_audit(repository_url: str) -> Dict[str, Any]:
    """
    Run the repository audit with robust error handling.
    
    Args:
        repository_url: GitHub repository URL to audit
        
    Returns:
        Final state containing the audit results or error information
    """
    print(f"🚀 Starting robust repository audit for: {repository_url}")
    print("=" * 60)
    
    # Create the robust workflow
    workflow = create_robust_audit_workflow()
    
    # Compile the workflow
    app = workflow.compile()
    
    # Initialize state
    initial_state = RepoState(repository_url=repository_url)
    
    try:
        # Execute the workflow
        final_state = app.invoke(initial_state)
        
        print("=" * 60)
        
        if "error" in final_state:
            print(f"❌ Audit failed: {final_state['error']}")
        else:
            # Print summary
            if "summary" in final_state:
                summary = final_state["summary"]
                print(f"✅ Audit completed successfully!")
                print(f"📊 Health Score: {summary['health_score']}/100")
                print(f"📁 Total Files: {summary['total_files']}")
                print(f"💻 Code Files: {summary['code_files']}")
                print(f"🚨 Critical Issues: {summary['critical_issues']}")
                print(f"⚠️  High Issues: {summary['high_issues']}")
                print(f"📝 Medium Issues: {summary['medium_issues']}")
                print(f"ℹ️  Low Issues: {summary['low_issues']}")
            else:
                print("⚠️ Audit completed but no summary available")
        
        return final_state
        
    except Exception as e:
        error_state = initial_state.copy()
        error_state["error"] = f"Workflow execution failed: {str(e)}"
        print(f"❌ Workflow error: {e}")
        return error_state
