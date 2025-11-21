"""
Multi-agent implementation for repository auditing.
"""

import os
import json
from typing import Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from .state import RepoState, FileInfo, SyntaxIssue, StructureIssue, Summary, Recommendation, FinalReport
from .utils import fetch_repo_files, is_code_file, is_sensitive_file, is_binary_file, compute_health_score, count_issues_by_severity, extract_repo_name


def initialize_llm() -> ChatOpenAI:
    """Initialize the OpenAI LLM."""
    return ChatOpenAI(
        model="gpt-4",  # Using gpt-4 as it's widely available
        temperature=0.2,
        api_key=os.getenv("OPENAI_API_KEY")
    )


def agent_1_repository_access(state: RepoState) -> RepoState:
    """
    Agent 1: Repository Access & File Extractor
    
    Fetches all files from the GitHub repository and stores them in state.
    """
    print("🔍 Agent 1: Fetching repository files...")
    
    try:
        github_token = os.getenv("GITHUB_TOKEN")
        if not github_token:
            state["error"] = "GITHUB_TOKEN not found in environment variables"
            return state
        
        # Extract repository name for state
        state["repository_name"] = extract_repo_name(state["repository_url"])
        
        # Fetch all files from the repository
        files = fetch_repo_files(state["repository_url"], github_token)
        state["files"] = files
        
        print(f"✅ Agent 1: Successfully fetched {len(files)} files")
        
    except Exception as e:
        state["error"] = f"Agent 1 failed: {str(e)}"
        print(f"❌ Agent 1 error: {e}")
    
    return state


def agent_2_syntax_validator(state: RepoState) -> RepoState:
    """
    Agent 2: Syntax & Code Validator
    
    Analyzes code files for syntax errors, security issues, and code quality problems.
    """
    print("🔍 Agent 2: Analyzing code syntax and quality...")
    
    if "files" not in state or "error" in state:
        return state
    
    try:
        llm = initialize_llm()
        syntax_issues = []
        
        # Filter code files
        code_files = [f for f in state["files"] if is_code_file(f["path"])]
        print(f"📝 Analyzing {len(code_files)} code files...")
        
        # Process files in batches to avoid token limits
        batch_size = 5
        for i in range(0, len(code_files), batch_size):
            batch = code_files[i:i + batch_size]
            
            # Prepare file contents for analysis
            files_content = []
            for file_info in batch:
                # Limit content size to avoid token limits
                content = file_info["content"][:5000] if len(file_info["content"]) > 5000 else file_info["content"]
                files_content.append({
                    "path": file_info["path"],
                    "language": file_info["language"],
                    "content": content
                })
            
            system_prompt = """You are a code quality analyzer. Analyze the provided code files and identify:

1. Syntax errors
2. Security vulnerabilities (SQL injection, XSS, hardcoded secrets, etc.)
3. Missing or incorrect imports
4. Poor formatting or code style issues
5. Potential bugs or logic errors

For each issue found, provide a JSON object with:
- file_path: string
- line_number: number (if applicable, otherwise omit)
- issue_type: "syntax_error" | "security_issue" | "import_error" | "formatting" | "logic_error"
- severity: "critical" | "high" | "medium" | "low"
- description: string (clear description of the issue)
- suggestion: string (how to fix it, if applicable)

Return ONLY a JSON array of issue objects. If no issues found, return an empty array []."""

            human_prompt = f"Analyze these code files:\n\n{json.dumps(files_content, indent=2)}"
            
            try:
                messages = [
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=human_prompt)
                ]
                
                response = llm.invoke(messages)
                
                # Parse LLM response
                try:
                    batch_issues = json.loads(response.content)
                    if isinstance(batch_issues, list):
                        syntax_issues.extend(batch_issues)
                except json.JSONDecodeError:
                    print(f"⚠️ Failed to parse LLM response for batch {i//batch_size + 1}")
                    
            except Exception as e:
                print(f"⚠️ Error analyzing batch {i//batch_size + 1}: {e}")
        
        state["syntax_issues"] = syntax_issues
        print(f"✅ Agent 2: Found {len(syntax_issues)} syntax/code issues")
        
    except Exception as e:
        state["error"] = f"Agent 2 failed: {str(e)}"
        print(f"❌ Agent 2 error: {e}")
    
    return state


def agent_3_structure_validator(state: RepoState) -> RepoState:
    """
    Agent 3: Directory & Configuration Validator
    
    Validates repository structure, configuration files, and identifies sensitive/binary files.
    """
    print("🔍 Agent 3: Validating repository structure...")
    
    if "files" not in state or "error" in state:
        return state
    
    try:
        llm = initialize_llm()
        structure_issues = []
        
        files = state["files"]
        file_paths = [f["path"] for f in files]
        
        # Check for standard directories
        has_src = any(path.startswith("src/") for path in file_paths)
        has_tests = any(path.startswith("test") or "test" in path.lower() for path in file_paths)
        has_config = any(path.startswith("config/") for path in file_paths)
        
        if not has_src:
            structure_issues.append({
                "category": "missing_directory",
                "severity": "medium",
                "description": "No src/ directory found. Consider organizing code in a src/ directory.",
                "suggestion": "Create a src/ directory and move source code files there."
            })
        
        if not has_tests:
            structure_issues.append({
                "category": "missing_directory",
                "severity": "high",
                "description": "No test directory found. Testing is crucial for code quality.",
                "suggestion": "Create a tests/ or test/ directory and add unit tests."
            })
        
        # Check for sensitive files
        for file_info in files:
            if is_sensitive_file(file_info["path"]):
                structure_issues.append({
                    "category": "sensitive_file",
                    "severity": "critical",
                    "description": f"Sensitive file detected: {file_info['path']}",
                    "path": file_info["path"],
                    "suggestion": "Move sensitive files to .gitignore and use environment variables."
                })
        
        # Check for binary files
        for file_info in files:
            if is_binary_file(file_info["path"]):
                structure_issues.append({
                    "category": "binary_file",
                    "severity": "medium",
                    "description": f"Binary file in repository: {file_info['path']}",
                    "path": file_info["path"],
                    "suggestion": "Consider using Git LFS for large binary files or exclude from repository."
                })
        
        # Check configuration files
        config_files = []
        for file_info in files:
            filename = os.path.basename(file_info["path"]).lower()
            if filename in ["requirements.txt", "package.json", "pyproject.toml", "pom.xml", "build.gradle", "cargo.toml"]:
                config_files.append(file_info)
        
        if config_files:
            # Analyze configuration files with LLM
            config_content = []
            for config_file in config_files:
                config_content.append({
                    "path": config_file["path"],
                    "content": config_file["content"][:2000]  # Limit content
                })
            
            system_prompt = """You are a configuration file analyzer. Analyze the provided configuration files and identify:

1. Missing required dependencies
2. Outdated or vulnerable package versions
3. Incorrect configuration settings
4. Security issues in configuration
5. Best practice violations

For each issue found, provide a JSON object with:
- category: "config_issue"
- severity: "critical" | "high" | "medium" | "low"
- description: string (clear description of the issue)
- path: string (file path)
- suggestion: string (how to fix it)

Return ONLY a JSON array of issue objects. If no issues found, return an empty array []."""

            human_prompt = f"Analyze these configuration files:\n\n{json.dumps(config_content, indent=2)}"
            
            try:
                messages = [
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=human_prompt)
                ]
                
                response = llm.invoke(messages)
                
                try:
                    config_issues = json.loads(response.content)
                    if isinstance(config_issues, list):
                        structure_issues.extend(config_issues)
                except json.JSONDecodeError:
                    print("⚠️ Failed to parse configuration analysis response")
                    
            except Exception as e:
                print(f"⚠️ Error analyzing configuration files: {e}")
        
        state["structure_issues"] = structure_issues
        print(f"✅ Agent 3: Found {len(structure_issues)} structure issues")
        
    except Exception as e:
        state["error"] = f"Agent 3 failed: {str(e)}"
        print(f"❌ Agent 3 error: {e}")
    
    return state


def agent_4_summarizer(state: RepoState) -> RepoState:
    """
    Agent 4: Summarizer & Health Scorer
    
    Combines all issues and computes health score with LLM-generated summary.
    """
    print("🔍 Agent 4: Computing health score and generating summary...")
    
    if "error" in state:
        return state
    
    try:
        llm = initialize_llm()
        
        syntax_issues = state.get("syntax_issues", [])
        structure_issues = state.get("structure_issues", [])
        files = state.get("files", [])
        
        # Compute health score
        health_score = compute_health_score(syntax_issues, structure_issues)
        
        # Count issues by severity
        all_issues = syntax_issues + structure_issues
        severity_counts = count_issues_by_severity(all_issues)
        
        # Count code files
        code_files = [f for f in files if is_code_file(f["path"])]
        
        # Generate summary with LLM
        summary_data = {
            "total_files": len(files),
            "code_files": len(code_files),
            "health_score": health_score,
            "syntax_issues_count": len(syntax_issues),
            "structure_issues_count": len(structure_issues),
            "severity_breakdown": severity_counts
        }
        
        system_prompt = """You are a repository health analyst. Based on the provided analysis data, generate a concise summary of the repository's health status.

The summary should:
1. Highlight the overall health score and what it means
2. Summarize the main categories of issues found
3. Identify the most critical problems that need immediate attention
4. Provide an overall assessment in 2-3 sentences

Be professional, clear, and actionable. Focus on the most important findings."""

        human_prompt = f"Generate a summary for this repository analysis:\n\n{json.dumps(summary_data, indent=2)}"
        
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=human_prompt)
            ]
            
            response = llm.invoke(messages)
            summary_text = response.content.strip()
            
        except Exception as e:
            print(f"⚠️ Error generating summary: {e}")
            summary_text = f"Repository analysis completed with health score {health_score}/100. Found {len(all_issues)} total issues across {len(files)} files."
        
        # Create summary object
        summary = Summary(
            total_files=len(files),
            code_files=len(code_files),
            health_score=health_score,
            critical_issues=severity_counts["critical"],
            high_issues=severity_counts["high"],
            medium_issues=severity_counts["medium"],
            low_issues=severity_counts["low"],
            summary_text=summary_text
        )
        
        state["summary"] = summary
        print(f"✅ Agent 4: Health score {health_score}/100, {len(all_issues)} total issues")
        
    except Exception as e:
        state["error"] = f"Agent 4 failed: {str(e)}"
        print(f"❌ Agent 4 error: {e}")
    
    return state


def agent_5_solution_reporter(state: RepoState) -> RepoState:
    """
    Agent 5: Solution & Reporting Agent
    
    Generates actionable recommendations and creates the final report.
    """
    print("🔍 Agent 5: Generating recommendations and final report...")
    
    if "error" in state:
        return state
    
    try:
        llm = initialize_llm()
        
        syntax_issues = state.get("syntax_issues", [])
        structure_issues = state.get("structure_issues", [])
        summary = state.get("summary", {})
        
        # Generate recommendations with LLM
        issues_data = {
            "syntax_issues": syntax_issues[:10],  # Limit for token constraints
            "structure_issues": structure_issues[:10],
            "health_score": summary.get("health_score", 0)
        }
        
        system_prompt = """You are a software engineering consultant. Based on the repository analysis, generate actionable recommendations to improve code quality and repository health.

For each recommendation, provide a JSON object with:
- category: string (e.g., "Code Quality", "Security", "Project Structure", "Testing", "Configuration")
- priority: "critical" | "high" | "medium" | "low"
- title: string (short, descriptive title)
- description: string (detailed explanation of the recommendation)
- action_items: array of strings (specific steps to implement the recommendation)

Focus on the most impactful improvements. Prioritize security issues and critical problems first.

Return ONLY a JSON array of recommendation objects."""

        human_prompt = f"Generate recommendations for this repository:\n\n{json.dumps(issues_data, indent=2)}"
        
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=human_prompt)
            ]
            
            response = llm.invoke(messages)
            
            try:
                recommendations = json.loads(response.content)
                if not isinstance(recommendations, list):
                    recommendations = []
            except json.JSONDecodeError:
                print("⚠️ Failed to parse recommendations response")
                recommendations = []
                
        except Exception as e:
            print(f"⚠️ Error generating recommendations: {e}")
            recommendations = []
        
        # Create final report
        final_report = FinalReport(
            repository=state.get("repository_name", state["repository_url"]),
            health_score=summary.get("health_score", 0),
            issues={
                "syntax_issues": syntax_issues,
                "structure_issues": structure_issues
            },
            recommendations=recommendations,
            raw_summary=summary
        )
        
        state["final_report"] = final_report
        print(f"✅ Agent 5: Generated {len(recommendations)} recommendations")
        
    except Exception as e:
        state["error"] = f"Agent 5 failed: {str(e)}"
        print(f"❌ Agent 5 error: {e}")
    
    return state
