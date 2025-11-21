"""
State definitions for the multi-agent repository auditor.
"""

from typing import TypedDict, List, Dict, Any, Optional
from typing_extensions import NotRequired


class FileInfo(TypedDict):
    """Information about a repository file."""
    path: str
    content: str
    language: str
    size: int


class SyntaxIssue(TypedDict):
    """A syntax or code quality issue."""
    file_path: str
    line_number: NotRequired[int]
    issue_type: str  # "syntax_error", "security_issue", "import_error", "formatting"
    severity: str    # "critical", "high", "medium", "low"
    description: str
    suggestion: NotRequired[str]


class StructureIssue(TypedDict):
    """A repository structure or configuration issue."""
    category: str    # "missing_directory", "sensitive_file", "binary_file", "config_issue"
    severity: str    # "critical", "high", "medium", "low"
    description: str
    path: NotRequired[str]
    suggestion: NotRequired[str]


class Summary(TypedDict):
    """Summary of all issues and health metrics."""
    total_files: int
    code_files: int
    health_score: int  # 0-100
    critical_issues: int
    high_issues: int
    medium_issues: int
    low_issues: int
    summary_text: str


class Recommendation(TypedDict):
    """Actionable recommendation for fixing issues."""
    category: str
    priority: str    # "critical", "high", "medium", "low"
    title: str
    description: str
    action_items: List[str]


class FinalReport(TypedDict):
    """Complete audit report."""
    repository: str
    health_score: int
    issues: Dict[str, List[Dict[str, Any]]]
    recommendations: List[Recommendation]
    raw_summary: Summary


class RepoState(TypedDict):
    """Global state for the multi-agent workflow."""
    repository_url: str
    repository_name: str
    files: NotRequired[List[FileInfo]]
    syntax_issues: NotRequired[List[SyntaxIssue]]
    structure_issues: NotRequired[List[StructureIssue]]
    summary: NotRequired[Summary]
    final_report: NotRequired[FinalReport]
    error: NotRequired[str]
