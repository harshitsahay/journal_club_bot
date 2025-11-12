# Setup Guide - Environment Variables

## Why Environment Variables?

✅ Secure - credentials not in code
✅ GitHub-safe - can share code publicly
✅ Easy config - change settings without editing code
✅ Multiple environments - dev/prod configs

## Quick Setup

### 1. Install python-dotenv

```bash
pip install python-dotenv
```

Add to requirements.txt:
```
python-dotenv==1.0.0
```

### 2. Create .env file

```bash
cp .env.example .env
```

Then edit `.env`:

```bash
# Required
SLACK_TOKEN=xoxb-your-actual-token-here
CHANNEL_ID=C123456789ABC

# Optional (has defaults)
SHEET_NAME=journal_club
SERVICE_ACCOUNT_FILE=service_account.json
MODE=full
USE_AUTO_CATEGORIZATION=true
CONFIDENCE_THRESHOLD=0.60
```

### 3. Load environment variables

Add to your Python scripts:

```python
from dotenv import load_dotenv
load_dotenv()  # Load .env file

# Now use config
from config import SLACK_TOKEN, CHANNEL_ID
```

Or set in terminal:

```bash
# Linux/Mac
export SLACK_TOKEN="xoxb-..."
export CHANNEL_ID="C..."

# Windows
set SLACK_TOKEN=xoxb-...
set CHANNEL_ID=C...
```

### 4. Run scripts

```bash
python journal_club_v3_free.py
# or
python webapp/app.py
```

## Configuration Options

### Required Variables

```bash
SLACK_TOKEN=xoxb-...         # Your Slack bot token
CHANNEL_ID=C123456789        # Slack channel ID
```

### Google Sheets

```bash
SHEET_NAME=journal_club                    # Sheet name (default: journal_club)
SERVICE_ACCOUNT_FILE=service_account.json  # Path to credentials
```

### Scraper Settings

```bash
MODE=full                      # "full" or "update"
SAMPLE_PERCENT=0.1            # Test with 10% (optional)
```

### Categorization

```bash
USE_AUTO_CATEGORIZATION=true   # Enable/disable (default: true)
CONFIDENCE_THRESHOLD=0.60      # Threshold for review (default: 0.60)
```

### Web App

```bash
WEBAPP_PORT=5000              # Port (default: 5000)
WEBAPP_HOST=127.0.0.1        # Host (default: localhost)
WEBAPP_DEBUG=true            # Debug mode (default: true)
```

## For GitHub

### What to commit:

```
✅ .env.example         # Template
✅ .gitignore          # Excludes .env
✅ config.py           # Config loader
✅ All Python scripts
✅ README files
```

### What NOT to commit:

```
❌ .env                # Your actual values
❌ service_account.json # Google credentials
❌ Any tokens/keys
```

### Check before pushing:

```bash
# Make sure .env is not tracked
git status

# If you see .env, remove it:
git rm --cached .env
```

## Testing Configuration

```bash
# Validate your setup
python config.py

# Should show:
✅ Configuration valid!
   Slack token: **********abc123
   Channel ID: C123456789
   Sheet name: journal_club
   Service account: service_account.json
```

## Using Different Environments

### Development

```bash
# .env.development
SLACK_TOKEN=xoxb-dev-token
CHANNEL_ID=C_DEV_CHANNEL
SHEET_NAME=journal_club_dev
WEBAPP_DEBUG=true
```

### Production

```bash
# .env.production
SLACK_TOKEN=xoxb-prod-token
CHANNEL_ID=C_PROD_CHANNEL
SHEET_NAME=journal_club
WEBAPP_DEBUG=false
```

Load specific env:

```python
from dotenv import load_dotenv
load_dotenv('.env.production')
```

## Common Issues

### "Missing required configuration"

Make sure you've set all required variables:
```bash
echo $SLACK_TOKEN
echo $CHANNEL_ID
```

If empty, set them or check your .env file.

### "service_account.json not found"

```bash
# Check path
ls service_account.json

# Or specify full path
SERVICE_ACCOUNT_FILE=/full/path/to/service_account.json
```

### Variables not loading

```bash
# Make sure python-dotenv is installed
pip install python-dotenv

# Check .env is in same directory as script
ls -la .env
```

## Docker (Optional)

If using Docker:

```dockerfile
# Dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "journal_club_v3_free.py"]
```

```bash
# Run with env file
docker run --env-file .env journal-club-scraper
```

## Heroku (Optional)

```bash
# Set config vars
heroku config:set SLACK_TOKEN=xoxb-...
heroku config:set CHANNEL_ID=C...
heroku config:set SHEET_NAME=journal_club
```

## Summary

**Before (hardcoded):**
```python
SLACK_TOKEN = "xoxb-hardcoded-token"  # ❌ Not safe for GitHub
```

**After (environment variables):**
```python
from config import SLACK_TOKEN  # ✅ Safe for GitHub
```

Your `.env` file stays local and never goes to GitHub!
