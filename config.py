"""
Configuration module using environment variables
"""
import os
from pathlib import Path

# Slack Configuration
SLACK_TOKEN = os.environ.get("SLACK_TOKEN", "")
CHANNEL_ID = os.environ.get("CHANNEL_ID", "")

# Google Sheets Configuration
SHEET_NAME = os.environ.get("SHEET_NAME", "journal_club")
SERVICE_ACCOUNT_FILE = os.environ.get("SERVICE_ACCOUNT_FILE", "service_account.json")

# Anthropic API (optional, for paid categorization)
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

# Scraper Configuration
SAMPLE_PERCENT = float(os.environ.get("SAMPLE_PERCENT", "0")) if os.environ.get("SAMPLE_PERCENT") else None
MODE = os.environ.get("MODE", "full")  # "full" or "update"

# Categorization Configuration  
USE_AUTO_CATEGORIZATION = os.environ.get("USE_AUTO_CATEGORIZATION", "true").lower() == "true"
CONFIDENCE_THRESHOLD = float(os.environ.get("CONFIDENCE_THRESHOLD", "0.60"))

# Web App Configuration
WEBAPP_PORT = int(os.environ.get("WEBAPP_PORT", "5000"))
WEBAPP_HOST = os.environ.get("WEBAPP_HOST", "127.0.0.1")
WEBAPP_DEBUG = os.environ.get("WEBAPP_DEBUG", "true").lower() == "true"

def validate_config():
    """Validate required configuration"""
    missing = []
    
    if not SLACK_TOKEN:
        missing.append("SLACK_TOKEN")
    if not CHANNEL_ID:
        missing.append("CHANNEL_ID")
    if not Path(SERVICE_ACCOUNT_FILE).exists():
        missing.append(f"SERVICE_ACCOUNT_FILE ({SERVICE_ACCOUNT_FILE} not found)")
    
    if missing:
        raise ValueError(f"Missing required configuration: {', '.join(missing)}")
    
    return True

if __name__ == "__main__":
    # Test configuration
    try:
        validate_config()
        print("✅ Configuration valid!")
        print(f"   Slack token: {'*' * 10}{SLACK_TOKEN[-4:] if SLACK_TOKEN else 'MISSING'}")
        print(f"   Channel ID: {CHANNEL_ID or 'MISSING'}")
        print(f"   Sheet name: {SHEET_NAME}")
        print(f"   Service account: {SERVICE_ACCOUNT_FILE}")
    except ValueError as e:
        print(f"❌ Configuration error: {e}")
