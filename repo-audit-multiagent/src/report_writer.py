"""
Report writer for generating formatted audit reports.
"""

import os
from datetime import datetime
from typing import Dict, Any, List
from .state import RepoState, FinalReport, SyntaxIssue, StructureIssue, Recommendation


def format_severity_emoji(severity: str) -> str:
    """Get emoji for severity level."""
    emoji_map = {
        'critical': '🚨',
        'high': '⚠️',
        'medium': '📝',
        'low': 'ℹ️'
    }
    return emoji_map.get(severity, '❓')


def format_health_score_status(score: int) -> str:
    """Get status description for health score."""
    if score >= 90:
        return "🟢 Excellent"
    elif score >= 75:
        return "🟡 Good"
    elif score >= 50:
        return "🟠 Fair"
    elif score >= 25:
        return "🔴 Poor"
    else:
        return "💀 Critical"


def write_text_report(state: RepoState, output_file: str = "repo_audit_report.txt") -> bool:
    """
    Write a comprehensive text report of the repository audit.
    
    Args:
        state: Final state from the audit workflow
        output_file: Output file path for the report
        
    Returns:
        True if report was written successfully, False otherwise
    """
    try:
        if "final_report" not in state:
            print("❌ No final report found in state")
            return False
        
        final_report = state["final_report"]
        
        with open(output_file, 'w', encoding='utf-8') as f:
            # Header
            f.write("=" * 80 + "\n")
            f.write("🔍 REPOSITORY AUDIT REPORT\n")
            f.write("=" * 80 + "\n\n")
            
            # Basic Information
            f.write("📋 BASIC INFORMATION\n")
            f.write("-" * 40 + "\n")
            f.write(f"Repository: {final_report['repository']}\n")
            f.write(f"Audit Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Health Score: {final_report['health_score']}/100 {format_health_score_status(final_report['health_score'])}\n")
            f.write("\n")
            
            # Summary
            if "raw_summary" in final_report:
                summary = final_report["raw_summary"]
                f.write("📊 SUMMARY\n")
                f.write("-" * 40 + "\n")
                f.write(f"Total Files: {summary['total_files']}\n")
                f.write(f"Code Files: {summary['code_files']}\n")
                f.write(f"Critical Issues: {summary['critical_issues']}\n")
                f.write(f"High Issues: {summary['high_issues']}\n")
                f.write(f"Medium Issues: {summary['medium_issues']}\n")
                f.write(f"Low Issues: {summary['low_issues']}\n\n")
                
                f.write("📝 EXECUTIVE SUMMARY\n")
                f.write("-" * 40 + "\n")
                f.write(f"{summary['summary_text']}\n\n")
            
            # Issues Section
            issues = final_report.get("issues", {})
            
            # Syntax Issues
            syntax_issues = issues.get("syntax_issues", [])
            if syntax_issues:
                f.write("🐛 SYNTAX & CODE QUALITY ISSUES\n")
                f.write("-" * 40 + "\n")
                
                # Group by severity
                severity_groups = {}
                for issue in syntax_issues:
                    severity = issue.get('severity', 'low')
                    if severity not in severity_groups:
                        severity_groups[severity] = []
                    severity_groups[severity].append(issue)
                
                for severity in ['critical', 'high', 'medium', 'low']:
                    if severity in severity_groups:
                        f.write(f"\n{format_severity_emoji(severity)} {severity.upper()} SEVERITY:\n")
                        for i, issue in enumerate(severity_groups[severity], 1):
                            f.write(f"  {i}. File: {issue.get('file_path', 'Unknown')}\n")
                            if 'line_number' in issue:
                                f.write(f"     Line: {issue['line_number']}\n")
                            f.write(f"     Type: {issue.get('issue_type', 'Unknown')}\n")
                            f.write(f"     Description: {issue.get('description', 'No description')}\n")
                            if 'suggestion' in issue:
                                f.write(f"     Suggestion: {issue['suggestion']}\n")
                            f.write("\n")
            
            # Structure Issues
            structure_issues = issues.get("structure_issues", [])
            if structure_issues:
                f.write("🏗️ STRUCTURE & CONFIGURATION ISSUES\n")
                f.write("-" * 40 + "\n")
                
                # Group by severity
                severity_groups = {}
                for issue in structure_issues:
                    severity = issue.get('severity', 'low')
                    if severity not in severity_groups:
                        severity_groups[severity] = []
                    severity_groups[severity].append(issue)
                
                for severity in ['critical', 'high', 'medium', 'low']:
                    if severity in severity_groups:
                        f.write(f"\n{format_severity_emoji(severity)} {severity.upper()} SEVERITY:\n")
                        for i, issue in enumerate(severity_groups[severity], 1):
                            f.write(f"  {i}. Category: {issue.get('category', 'Unknown')}\n")
                            if 'path' in issue:
                                f.write(f"     Path: {issue['path']}\n")
                            f.write(f"     Description: {issue.get('description', 'No description')}\n")
                            if 'suggestion' in issue:
                                f.write(f"     Suggestion: {issue['suggestion']}\n")
                            f.write("\n")
            
            # Recommendations
            recommendations = final_report.get("recommendations", [])
            if recommendations:
                f.write("💡 RECOMMENDATIONS\n")
                f.write("-" * 40 + "\n")
                
                # Group by priority
                priority_groups = {}
                for rec in recommendations:
                    priority = rec.get('priority', 'low')
                    if priority not in priority_groups:
                        priority_groups[priority] = []
                    priority_groups[priority].append(rec)
                
                for priority in ['critical', 'high', 'medium', 'low']:
                    if priority in priority_groups:
                        f.write(f"\n{format_severity_emoji(priority)} {priority.upper()} PRIORITY:\n")
                        for i, rec in enumerate(priority_groups[priority], 1):
                            f.write(f"  {i}. {rec.get('title', 'Untitled Recommendation')}\n")
                            f.write(f"     Category: {rec.get('category', 'General')}\n")
                            f.write(f"     Description: {rec.get('description', 'No description')}\n")
                            
                            action_items = rec.get('action_items', [])
                            if action_items:
                                f.write("     Action Items:\n")
                                for j, action in enumerate(action_items, 1):
                                    f.write(f"       {j}. {action}\n")
                            f.write("\n")
            
            # Footer
            f.write("=" * 80 + "\n")
            f.write("Report generated by repo-audit-multiagent\n")
            f.write(f"Timestamp: {datetime.now().isoformat()}\n")
            f.write("=" * 80 + "\n")
        
        print(f"✅ Report written to: {output_file}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to write report: {e}")
        return False


def write_json_report(state: RepoState, output_file: str = "repo_audit_report.json") -> bool:
    """
    Write a JSON report of the repository audit.
    
    Args:
        state: Final state from the audit workflow
        output_file: Output file path for the JSON report
        
    Returns:
        True if report was written successfully, False otherwise
    """
    try:
        import json
        
        if "final_report" not in state:
            print("❌ No final report found in state")
            return False
        
        final_report = state["final_report"]
        
        # Add metadata
        report_data = {
            "metadata": {
                "audit_date": datetime.now().isoformat(),
                "tool": "repo-audit-multiagent",
                "version": "1.0.0"
            },
            **final_report
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ JSON report written to: {output_file}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to write JSON report: {e}")
        return False


def write_markdown_report(state: RepoState, output_file: str = "repo_audit_report.md") -> bool:
    """
    Write a Markdown report of the repository audit.
    
    Args:
        state: Final state from the audit workflow
        output_file: Output file path for the Markdown report
        
    Returns:
        True if report was written successfully, False otherwise
    """
    try:
        if "final_report" not in state:
            print("❌ No final report found in state")
            return False
        
        final_report = state["final_report"]
        
        with open(output_file, 'w', encoding='utf-8') as f:
            # Header
            f.write("# 🔍 Repository Audit Report\n\n")
            
            # Basic Information
            f.write("## 📋 Basic Information\n\n")
            f.write(f"- **Repository:** {final_report['repository']}\n")
            f.write(f"- **Audit Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"- **Health Score:** {final_report['health_score']}/100 {format_health_score_status(final_report['health_score'])}\n\n")
            
            # Summary
            if "raw_summary" in final_report:
                summary = final_report["raw_summary"]
                f.write("## 📊 Summary\n\n")
                f.write(f"- **Total Files:** {summary['total_files']}\n")
                f.write(f"- **Code Files:** {summary['code_files']}\n")
                f.write(f"- **Critical Issues:** {summary['critical_issues']}\n")
                f.write(f"- **High Issues:** {summary['high_issues']}\n")
                f.write(f"- **Medium Issues:** {summary['medium_issues']}\n")
                f.write(f"- **Low Issues:** {summary['low_issues']}\n\n")
                
                f.write("### Executive Summary\n\n")
                f.write(f"{summary['summary_text']}\n\n")
            
            # Issues
            issues = final_report.get("issues", {})
            
            # Syntax Issues
            syntax_issues = issues.get("syntax_issues", [])
            if syntax_issues:
                f.write("## 🐛 Syntax & Code Quality Issues\n\n")
                
                for severity in ['critical', 'high', 'medium', 'low']:
                    severity_issues = [i for i in syntax_issues if i.get('severity') == severity]
                    if severity_issues:
                        f.write(f"### {format_severity_emoji(severity)} {severity.title()} Severity\n\n")
                        for i, issue in enumerate(severity_issues, 1):
                            f.write(f"{i}. **File:** `{issue.get('file_path', 'Unknown')}`\n")
                            if 'line_number' in issue:
                                f.write(f"   - **Line:** {issue['line_number']}\n")
                            f.write(f"   - **Type:** {issue.get('issue_type', 'Unknown')}\n")
                            f.write(f"   - **Description:** {issue.get('description', 'No description')}\n")
                            if 'suggestion' in issue:
                                f.write(f"   - **Suggestion:** {issue['suggestion']}\n")
                            f.write("\n")
            
            # Structure Issues
            structure_issues = issues.get("structure_issues", [])
            if structure_issues:
                f.write("## 🏗️ Structure & Configuration Issues\n\n")
                
                for severity in ['critical', 'high', 'medium', 'low']:
                    severity_issues = [i for i in structure_issues if i.get('severity') == severity]
                    if severity_issues:
                        f.write(f"### {format_severity_emoji(severity)} {severity.title()} Severity\n\n")
                        for i, issue in enumerate(severity_issues, 1):
                            f.write(f"{i}. **Category:** {issue.get('category', 'Unknown')}\n")
                            if 'path' in issue:
                                f.write(f"   - **Path:** `{issue['path']}`\n")
                            f.write(f"   - **Description:** {issue.get('description', 'No description')}\n")
                            if 'suggestion' in issue:
                                f.write(f"   - **Suggestion:** {issue['suggestion']}\n")
                            f.write("\n")
            
            # Recommendations
            recommendations = final_report.get("recommendations", [])
            if recommendations:
                f.write("## 💡 Recommendations\n\n")
                
                for priority in ['critical', 'high', 'medium', 'low']:
                    priority_recs = [r for r in recommendations if r.get('priority') == priority]
                    if priority_recs:
                        f.write(f"### {format_severity_emoji(priority)} {priority.title()} Priority\n\n")
                        for i, rec in enumerate(priority_recs, 1):
                            f.write(f"{i}. **{rec.get('title', 'Untitled Recommendation')}**\n")
                            f.write(f"   - **Category:** {rec.get('category', 'General')}\n")
                            f.write(f"   - **Description:** {rec.get('description', 'No description')}\n")
                            
                            action_items = rec.get('action_items', [])
                            if action_items:
                                f.write("   - **Action Items:**\n")
                                for action in action_items:
                                    f.write(f"     - {action}\n")
                            f.write("\n")
            
            # Footer
            f.write("---\n\n")
            f.write("*Report generated by repo-audit-multiagent*  \n")
            f.write(f"*Timestamp: {datetime.now().isoformat()}*\n")
        
        print(f"✅ Markdown report written to: {output_file}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to write Markdown report: {e}")
        return False


def write_all_reports(state: RepoState, base_filename: str = "repo_audit_report") -> Dict[str, bool]:
    """
    Write reports in all supported formats.
    
    Args:
        state: Final state from the audit workflow
        base_filename: Base filename (without extension) for reports
        
    Returns:
        Dictionary mapping format to success status
    """
    results = {}
    
    # Write text report
    results['text'] = write_text_report(state, f"{base_filename}.txt")
    
    # Write JSON report
    results['json'] = write_json_report(state, f"{base_filename}.json")
    
    # Write Markdown report
    results['markdown'] = write_markdown_report(state, f"{base_filename}.md")
    
    successful_formats = [fmt for fmt, success in results.items() if success]
    if successful_formats:
        print(f"✅ Successfully generated reports in formats: {', '.join(successful_formats)}")
    else:
        print("❌ Failed to generate any reports")
    
    return results
