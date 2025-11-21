"""
Main CLI entrypoint for the repository auditor.

Usage:
    python -m src.main <repository_url>
    python -m src.main https://github.com/owner/repo
"""

import sys
import os
import argparse
from typing import Optional
from .utils import load_env
from .graph import run_robust_repository_audit
from .report_writer import write_all_reports


def validate_github_url(url: str) -> bool:
    """Validate that the URL is a valid GitHub repository URL."""
    if not url.startswith(('https://github.com/', 'http://github.com/')):
        return False
    
    # Remove .git suffix if present
    if url.endswith('.git'):
        url = url[:-4]
    
    # Check format: https://github.com/owner/repo
    parts = url.replace('https://github.com/', '').replace('http://github.com/', '').split('/')
    return len(parts) >= 2 and all(part.strip() for part in parts[:2])


def check_environment() -> bool:
    """Check if required environment variables are set."""
    load_env()
    
    openai_key = os.getenv("OPENAI_API_KEY")
    github_token = os.getenv("GITHUB_TOKEN")
    
    missing = []
    if not openai_key:
        missing.append("OPENAI_API_KEY")
    if not github_token:
        missing.append("GITHUB_TOKEN")
    
    if missing:
        print("❌ Missing required environment variables:")
        for var in missing:
            print(f"   - {var}")
        print("\nPlease set these variables in your .env file or environment.")
        return False
    
    return True


def main() -> int:
    """Main function for the CLI."""
    parser = argparse.ArgumentParser(
        description="Multi-Agent GitHub Repository Auditor",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m src.main https://github.com/owner/repo
  python -m src.main https://github.com/owner/repo.git
  python -m src.main --output my_audit https://github.com/owner/repo
        """
    )
    
    parser.add_argument(
        "repository_url",
        help="GitHub repository URL to audit"
    )
    
    parser.add_argument(
        "--output", "-o",
        default="repo_audit_report",
        help="Base filename for output reports (default: repo_audit_report)"
    )
    
    parser.add_argument(
        "--format", "-f",
        choices=["text", "json", "markdown", "all"],
        default="all",
        help="Output format (default: all)"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )
    
    args = parser.parse_args()
    
    # Validate GitHub URL
    if not validate_github_url(args.repository_url):
        print("❌ Invalid GitHub repository URL")
        print("   Expected format: https://github.com/owner/repo")
        return 1
    
    # Check environment variables
    if not check_environment():
        return 1
    
    print("🚀 Repository Audit Multi-Agent System")
    print("=" * 50)
    
    try:
        # Run the audit
        final_state = run_robust_repository_audit(args.repository_url)
        
        if "error" in final_state:
            print(f"\n❌ Audit failed: {final_state['error']}")
            return 1
        
        if "final_report" not in final_state:
            print("\n❌ No final report generated")
            return 1
        
        print("\n📄 Generating reports...")
        
        # Generate reports based on format selection
        if args.format == "all":
            results = write_all_reports(final_state, args.output)
            success = any(results.values())
        elif args.format == "text":
            from .report_writer import write_text_report
            success = write_text_report(final_state, f"{args.output}.txt")
        elif args.format == "json":
            from .report_writer import write_json_report
            success = write_json_report(final_state, f"{args.output}.json")
        elif args.format == "markdown":
            from .report_writer import write_markdown_report
            success = write_markdown_report(final_state, f"{args.output}.md")
        else:
            print(f"❌ Unknown format: {args.format}")
            return 1
        
        if success:
            print("\n✅ Audit completed successfully!")
            
            # Print final summary
            if "summary" in final_state:
                summary = final_state["summary"]
                print(f"\n📊 Final Results:")
                print(f"   Health Score: {summary['health_score']}/100")
                print(f"   Total Issues: {summary['critical_issues'] + summary['high_issues'] + summary['medium_issues'] + summary['low_issues']}")
                print(f"   Files Analyzed: {summary['total_files']}")
            
            return 0
        else:
            print("\n❌ Failed to generate reports")
            return 1
            
    except KeyboardInterrupt:
        print("\n\n⚠️ Audit interrupted by user")
        return 130
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


def run_interactive_mode() -> int:
    """Run in interactive mode for easier usage."""
    print("🚀 Repository Audit Multi-Agent System - Interactive Mode")
    print("=" * 60)
    
    # Check environment
    if not check_environment():
        return 1
    
    while True:
        try:
            # Get repository URL
            repo_url = input("\n📝 Enter GitHub repository URL (or 'quit' to exit): ").strip()
            
            if repo_url.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                return 0
            
            if not repo_url:
                print("⚠️ Please enter a repository URL")
                continue
            
            if not validate_github_url(repo_url):
                print("❌ Invalid GitHub repository URL")
                print("   Expected format: https://github.com/owner/repo")
                continue
            
            # Get output filename
            output_name = input("📁 Enter output filename (default: repo_audit_report): ").strip()
            if not output_name:
                output_name = "repo_audit_report"
            
            print(f"\n🔍 Starting audit for: {repo_url}")
            print("-" * 50)
            
            # Run audit
            final_state = run_robust_repository_audit(repo_url)
            
            if "error" in final_state:
                print(f"\n❌ Audit failed: {final_state['error']}")
                continue
            
            if "final_report" not in final_state:
                print("\n❌ No final report generated")
                continue
            
            # Generate reports
            print("\n📄 Generating reports...")
            results = write_all_reports(final_state, output_name)
            
            if any(results.values()):
                print("\n✅ Audit completed successfully!")
                
                # Print summary
                if "summary" in final_state:
                    summary = final_state["summary"]
                    print(f"\n📊 Results Summary:")
                    print(f"   Health Score: {summary['health_score']}/100")
                    print(f"   Total Issues: {summary['critical_issues'] + summary['high_issues'] + summary['medium_issues'] + summary['low_issues']}")
                    print(f"   Files Analyzed: {summary['total_files']}")
            else:
                print("\n❌ Failed to generate reports")
            
        except KeyboardInterrupt:
            print("\n\n⚠️ Interrupted by user")
            return 130
        except Exception as e:
            print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    # Check if running with arguments
    if len(sys.argv) > 1:
        # CLI mode
        exit_code = main()
        sys.exit(exit_code)
    else:
        # Interactive mode
        exit_code = run_interactive_mode()
        sys.exit(exit_code)
