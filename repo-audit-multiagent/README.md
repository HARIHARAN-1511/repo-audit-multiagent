# 🔍 repo-audit-multiagent

A sophisticated 5-Agent GitHub Repository Auditor powered by LangGraph, LangChain, and OpenAI GPT-4. This system provides comprehensive repository analysis including code quality, security vulnerabilities, project structure, and actionable recommendations.

## 🌟 Features

- **Multi-Agent Architecture**: 5 specialized AI agents working in sequence
- **Comprehensive Analysis**: Code syntax, security, structure, and configuration validation
- **Multiple Report Formats**: Text, JSON, and Markdown outputs
- **Health Scoring**: 0-100 repository health score with detailed breakdown
- **Actionable Recommendations**: Prioritized suggestions for improvement
- **GitHub API Integration**: Direct repository access via GitHub REST API
- **Interactive & CLI Modes**: Flexible usage options

## 🏗️ Architecture

The system employs a sequential multi-agent workflow:

```
Agent 1 → Agent 2 → Agent 3 → Agent 4 → Agent 5 → Report
```

### 🤖 Agent Breakdown

1. **🔍 Agent 1 - Repository Access & File Extractor**
   - Fetches all repository files via GitHub API
   - Organizes files with metadata (path, content, language, size)
   - Handles authentication and rate limiting

2. **🐛 Agent 2 - Syntax & Code Validator**
   - Analyzes code files for syntax errors
   - Detects security vulnerabilities (SQL injection, XSS, hardcoded secrets)
   - Identifies missing imports and formatting issues
   - Processes files in batches to handle large repositories

3. **🏗️ Agent 3 - Directory & Configuration Validator**
   - Validates project structure (src/, tests/, config/ directories)
   - Identifies sensitive files (.env, .pem, credentials)
   - Detects binary files that shouldn't be in version control
   - Analyzes configuration files (requirements.txt, package.json, etc.)

4. **📊 Agent 4 - Summarizer & Health Scorer**
   - Computes repository health score (0-100)
   - Counts issues by severity level
   - Generates AI-powered executive summary
   - Provides statistical breakdown

5. **💡 Agent 5 - Solution & Reporting Agent**
   - Creates actionable recommendations
   - Prioritizes fixes by impact and effort
   - Generates comprehensive final report
   - Organizes findings by category and severity

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- OpenAI API key
- GitHub Personal Access Token

### Installation

1. **Clone or create the project:**
   ```bash
   git clone <your-repo-url>
   cd repo-audit-multiagent
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   
   **Note:** The project uses the latest versions of LangChain, LangGraph, and OpenAI libraries for optimal compatibility.

3. **Configure environment variables:**
   ```bash
   # Copy and edit .env file
   cp .env.example .env
   ```
   
   Edit `.env` with your API keys:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   GITHUB_TOKEN=your_github_token_here
   ```

### Usage

#### CLI Mode
```bash
# Basic audit
python -m src.main https://github.com/owner/repo

# Custom output filename
python -m src.main --output my_audit https://github.com/owner/repo

# Specific format
python -m src.main --format json https://github.com/owner/repo

# Verbose output
python -m src.main --verbose https://github.com/owner/repo
```

#### Interactive Mode
```bash
# Run without arguments for interactive mode
python -m src.main
```

#### Programmatic Usage
```python
from src.graph import run_robust_repository_audit
from src.report_writer import write_all_reports

# Run audit
state = run_robust_repository_audit("https://github.com/owner/repo")

# Generate reports
write_all_reports(state, "my_audit_report")
```

## 📊 Output Formats

### Text Report (`repo_audit_report.txt`)
- Human-readable format
- Organized by severity and category
- Executive summary and recommendations
- Perfect for sharing with stakeholders

### JSON Report (`repo_audit_report.json`)
- Machine-readable format
- Complete data structure
- Ideal for integration with other tools
- Includes metadata and timestamps

### Markdown Report (`repo_audit_report.md`)
- GitHub-friendly format
- Rich formatting with emojis
- Easy to include in documentation
- Great for README sections

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | OpenAI API key for GPT-4 access | Yes |
| `GITHUB_TOKEN` | GitHub Personal Access Token | Yes |

### GitHub Token Permissions

Your GitHub token needs the following permissions:
- `repo` (for private repositories)
- `public_repo` (for public repositories)

## 📁 Project Structure

```
repo-audit-multiagent/
│
├── .env                    # Environment variables (not in git)
├── .gitignore             # Git ignore rules
├── requirements.txt       # Python dependencies
├── README.md             # This file
│
└── src/
    ├── __init__.py       # Package initialization
    ├── state.py          # TypedDict state definitions
    ├── utils.py          # Utility functions
    ├── agents.py         # All 5 AI agents
    ├── graph.py          # LangGraph workflow
    ├── report_writer.py  # Report generation
    └── main.py           # CLI entrypoint
```

## 🎯 Health Score Calculation

The health score (0-100) is calculated based on issue severity:

- **Critical Issues**: -20 points each
- **High Issues**: -10 points each  
- **Medium Issues**: -5 points each
- **Low Issues**: -2 points each

### Score Ranges
- 🟢 **90-100**: Excellent
- 🟡 **75-89**: Good
- 🟠 **50-74**: Fair
- 🔴 **25-49**: Poor
- 💀 **0-24**: Critical

## 🔍 Analysis Categories

### Code Quality Issues
- Syntax errors
- Import problems
- Formatting violations
- Logic errors
- Code smells

### Security Vulnerabilities
- SQL injection risks
- XSS vulnerabilities
- Hardcoded secrets
- Insecure configurations
- Exposed credentials

### Structure Problems
- Missing directories (src/, tests/)
- Binary files in repository
- Sensitive files not ignored
- Configuration issues
- Documentation gaps

## 🛠️ Development

### Adding New Agents

1. Create agent function in `agents.py`:
   ```python
   def agent_6_new_validator(state: RepoState) -> RepoState:
       # Your agent logic here
       return state
   ```

2. Update workflow in `graph.py`:
   ```python
   workflow.add_node("agent_6_new_validator", agent_6_new_validator)
   workflow.add_edge("agent_5_solution_reporter", "agent_6_new_validator")
   ```

3. Update state definitions in `state.py` if needed

### Extending Analysis

- Add new file type detection in `utils.py`
- Extend issue categories in `state.py`
- Modify LLM prompts in `agents.py`
- Update report formatting in `report_writer.py`

## 🚨 Troubleshooting

### Common Issues

1. **API Key Errors**
   ```
   ❌ Missing required environment variables: OPENAI_API_KEY
   ```
   **Solution**: Set your OpenAI API key in `.env` file

2. **GitHub Rate Limiting**
   ```
   ❌ Agent 1 failed: API rate limit exceeded
   ```
   **Solution**: Use a GitHub token with higher rate limits

3. **Large Repository Timeouts**
   ```
   ❌ Workflow execution failed: timeout
   ```
   **Solution**: The system processes files in batches; very large repos may need custom handling

4. **Invalid Repository URL**
   ```
   ❌ Invalid GitHub repository URL
   ```
   **Solution**: Use format `https://github.com/owner/repo`

### Debug Mode

Run with verbose flag for detailed logging:
```bash
python -m src.main --verbose https://github.com/owner/repo
```

## 📈 Performance

- **Small repos** (< 50 files): ~30-60 seconds
- **Medium repos** (50-200 files): ~2-5 minutes  
- **Large repos** (200+ files): ~5-15 minutes

Performance depends on:
- Repository size
- Code complexity
- OpenAI API response times
- GitHub API rate limits

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Update documentation
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **LangChain** for the AI framework
- **LangGraph** for multi-agent orchestration
- **OpenAI** for GPT-4 capabilities
- **GitHub** for repository access APIs

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review existing GitHub issues
3. Create a new issue with detailed information

---

**Made with ❤️ by AI Software Engineer**

*Audit your repositories with confidence!* 🚀
