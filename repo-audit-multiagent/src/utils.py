"""
Utility functions for the repository auditor.
"""

import os
import re
import base64
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
import requests
from .state import FileInfo, SyntaxIssue, StructureIssue


def load_env() -> None:
    """Load environment variables from .env file."""
    load_dotenv()


def get_file_language(file_path: str) -> str:
    """Determine the programming language based on file extension."""
    extension_map = {
        '.py': 'python',
        '.js': 'javascript',
        '.ts': 'typescript',
        '.tsx': 'typescript',
        '.jsx': 'javascript',
        '.java': 'java',
        '.cpp': 'cpp',
        '.c': 'c',
        '.h': 'c',
        '.hpp': 'cpp',
        '.go': 'go',
        '.php': 'php',
        '.rb': 'ruby',
        '.rs': 'rust',
        '.swift': 'swift',
        '.kt': 'kotlin',
        '.scala': 'scala',
        '.cs': 'csharp',
        '.vb': 'vb',
        '.sql': 'sql',
        '.html': 'html',
        '.css': 'css',
        '.scss': 'scss',
        '.sass': 'sass',
        '.less': 'less',
        '.xml': 'xml',
        '.json': 'json',
        '.yaml': 'yaml',
        '.yml': 'yaml',
        '.toml': 'toml',
        '.ini': 'ini',
        '.cfg': 'config',
        '.conf': 'config',
        '.md': 'markdown',
        '.txt': 'text',
        '.sh': 'bash',
        '.bat': 'batch',
        '.ps1': 'powershell',
        '.dockerfile': 'dockerfile',
        '.r': 'r',
        '.R': 'r',
        '.m': 'matlab',
        '.pl': 'perl',
        '.lua': 'lua',
        '.vim': 'vim',
        '.asm': 'assembly'
    }
    
    _, ext = os.path.splitext(file_path.lower())
    return extension_map.get(ext, 'unknown')


def is_code_file(file_path: str) -> bool:
    """Check if a file is a code file that should be analyzed."""
    code_extensions = {
        '.py', '.js', '.ts', '.tsx', '.jsx', '.java', '.cpp', '.c', '.h', '.hpp',
        '.go', '.php', '.rb', '.rs', '.swift', '.kt', '.scala', '.cs', '.vb',
        '.sql', '.html', '.css', '.scss', '.sass', '.less'
    }
    _, ext = os.path.splitext(file_path.lower())
    return ext in code_extensions


def is_sensitive_file(file_path: str) -> bool:
    """Check if a file contains sensitive information."""
    sensitive_patterns = [
        r'\.env$', r'\.pem$', r'\.pfx$', r'\.p12$', r'\.key$', r'\.crt$',
        r'\.log$', r'\.logs$', r'secret', r'password', r'credential',
        r'config\.json$', r'settings\.json$'
    ]
    
    file_name = os.path.basename(file_path.lower())
    return any(re.search(pattern, file_name) for pattern in sensitive_patterns)


def is_binary_file(file_path: str) -> bool:
    """Check if a file is a binary file."""
    binary_extensions = {
        '.exe', '.dll', '.so', '.dylib', '.o', '.obj', '.class', '.jar',
        '.war', '.ear', '.zip', '.tar', '.gz', '.rar', '.7z', '.bin',
        '.img', '.iso', '.dmg', '.deb', '.rpm', '.msi', '.pkg',
        '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.svg', '.ico',
        '.mp3', '.mp4', '.avi', '.mov', '.wmv', '.flv', '.mkv', '.wav',
        '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx'
    }
    _, ext = os.path.splitext(file_path.lower())
    return ext in binary_extensions


def fetch_repo_files(repo_url: str, github_token: str) -> List[FileInfo]:
    """
    Fetch all files from a GitHub repository using the GitHub API.
    
    Args:
        repo_url: GitHub repository URL (e.g., "https://github.com/owner/repo")
        github_token: GitHub personal access token
        
    Returns:
        List of FileInfo objects containing file data
    """
    # Extract owner and repo name from URL
    if repo_url.endswith('.git'):
        repo_url = repo_url[:-4]
    
    parts = repo_url.replace('https://github.com/', '').split('/')
    if len(parts) < 2:
        raise ValueError(f"Invalid GitHub URL: {repo_url}")
    
    owner, repo = parts[0], parts[1]
    
    headers = {
        'Authorization': f'token {github_token}',
        'Accept': 'application/vnd.github.v3+json'
    }
    
    files = []
    
    def fetch_directory_contents(path: str = "") -> None:
        """Recursively fetch directory contents."""
        url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            contents = response.json()
            
            for item in contents:
                if item['type'] == 'file':
                    # Fetch file content
                    file_response = requests.get(item['download_url'])
                    if file_response.status_code == 200:
                        try:
                            # Try to decode as text
                            content = file_response.text
                            language = get_file_language(item['path'])
                            
                            files.append(FileInfo(
                                path=item['path'],
                                content=content,
                                language=language,
                                size=item['size']
                            ))
                        except UnicodeDecodeError:
                            # Skip binary files
                            continue
                            
                elif item['type'] == 'dir':
                    # Recursively fetch subdirectory
                    fetch_directory_contents(item['path'])
                    
        except requests.RequestException as e:
            print(f"Error fetching {path}: {e}")
    
    fetch_directory_contents()
    return files


def compute_health_score(syntax_issues: List[SyntaxIssue], structure_issues: List[StructureIssue]) -> int:
    """
    Compute repository health score (0-100) based on issues.
    
    Args:
        syntax_issues: List of syntax and code quality issues
        structure_issues: List of structure and configuration issues
        
    Returns:
        Health score from 0 (worst) to 100 (perfect)
    """
    base_score = 100
    
    # Severity weights
    severity_weights = {
        'critical': 20,
        'high': 10,
        'medium': 5,
        'low': 2
    }
    
    # Deduct points for syntax issues
    for issue in syntax_issues:
        deduction = severity_weights.get(issue['severity'], 2)
        base_score -= deduction
    
    # Deduct points for structure issues
    for issue in structure_issues:
        deduction = severity_weights.get(issue['severity'], 2)
        base_score -= deduction
    
    # Ensure score doesn't go below 0
    return max(0, base_score)


def count_issues_by_severity(issues: List[Dict[str, Any]]) -> Dict[str, int]:
    """Count issues by severity level."""
    counts = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
    
    for issue in issues:
        severity = issue.get('severity', 'low')
        if severity in counts:
            counts[severity] += 1
    
    return counts


def extract_repo_name(repo_url: str) -> str:
    """Extract repository name from GitHub URL."""
    if repo_url.endswith('.git'):
        repo_url = repo_url[:-4]
    
    parts = repo_url.replace('https://github.com/', '').split('/')
    if len(parts) >= 2:
        return f"{parts[0]}/{parts[1]}"
    
    return repo_url
