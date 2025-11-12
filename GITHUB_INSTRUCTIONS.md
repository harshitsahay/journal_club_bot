# Pushing to GitHub - Instructions

## ✅ Safe to Push

These files are ready for GitHub:

```
✅ journal_club_v3_free.py
✅ config.py
✅ .env.example
✅ .gitignore
✅ webapp_app.py
✅ webapp_index.html
✅ requirements.txt
✅ README.md
✅ ENV_SETUP.md
✅ All documentation files
```

## ❌ NEVER Push

```
❌ .env (your actual credentials)
❌ service_account.json (Google credentials)
❌ Any file with real tokens/keys
```

Already excluded in `.gitignore` ✅

## Setup Steps

### 1. Initialize Git Repo

```bash
cd your-project-folder
git init
```

### 2. Copy Files

Download from Claude:
- config.py
- .env.example
- .gitignore
- journal_club_v3_free.py
- webapp_app.py (rename to app.py in webapp/ folder)
- webapp_index.html (put in webapp/templates/)
- All markdown files

### 3. Create .env Locally

```bash
cp .env.example .env
# Edit .env with your actual values
# This file stays on your computer only!
```

### 4. Verify .gitignore

```bash
# Check .env is not tracked
git status

# Should NOT see:
# - .env
# - service_account.json
# - *.json (except requirements.json)
```

### 5. Initial Commit

```bash
git add .
git commit -m "Initial commit - journal club scraper"
```

### 6. Create GitHub Repo

On GitHub.com:
1. Click "New repository"
2. Name it (e.g., "journal-club-scraper")
3. Don't initialize with README (you have one)
4. Click "Create repository"

### 7. Push to GitHub

```bash
# Add remote
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git

# Push
git push -u origin main
```

## Folder Structure

```
journal-club-scraper/
├── .env                          ❌ LOCAL ONLY
├── .env.example                  ✅ Push this
├── .gitignore                    ✅ Push this
├── config.py                     ✅ Push this
├── journal_club_v3_free.py       ✅ Push this
├── categorize_papers.py          ✅ Push this
├── requirements.txt              ✅ Push this
├── service_account.json          ❌ LOCAL ONLY
├── README.md                     ✅ Push this
├── ENV_SETUP.md                  ✅ Push this
├── V3_FREE_DOCS.md              ✅ Push this
└── webapp/
    ├── app.py                    ✅ Push this
    ├── requirements.txt          ✅ Push this
    └── templates/
        └── index.html            ✅ Push this
```

## Update requirements.txt

Make sure to include:

```txt
slack-sdk
gspread
google-auth
requests
beautifulsoup4
tqdm
Flask
python-dotenv
```

## Using python-dotenv

Install it:
```bash
pip install python-dotenv
```

In your scripts, add at the top:

```python
from dotenv import load_dotenv
load_dotenv()  # Loads .env file

# Now import config
from config import SLACK_TOKEN, CHANNEL_ID
```

## For Others to Use Your Repo

They'll need to:

1. Clone your repo
```bash
git clone https://github.com/YOUR_USERNAME/journal-club-scraper.git
cd journal-club-scraper
```

2. Install dependencies
```bash
pip install -r requirements.txt
```

3. Create their own .env
```bash
cp .env.example .env
# Edit with their credentials
```

4. Add their service_account.json
```bash
# They copy their own file
cp /path/to/their/service_account.json .
```

5. Run
```bash
python journal_club_v3_free.py
```

## Security Checklist

Before pushing, verify:

- [ ] `.env` is in `.gitignore`
- [ ] `service_account.json` is in `.gitignore`
- [ ] `git status` doesn't show `.env`
- [ ] `git status` doesn't show `service_account.json`
- [ ] No hardcoded tokens in code
- [ ] `.env.example` has placeholder values only

## Accidental Commit?

If you accidentally committed secrets:

```bash
# Remove from git history (dangerous!)
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch .env" \
  --prune-empty --tag-name-filter cat -- --all

# Force push
git push origin --force --all
```

**Better:** Delete the tokens/keys and regenerate new ones!

## Public vs Private Repo

**Private repo (recommended):**
- Your lab members can access
- Secrets still shouldn't be committed (good practice)
- Free on GitHub

**Public repo:**
- Anyone can see and use
- MUST NOT contain any secrets
- Good for sharing with community

## GitHub Actions (Optional)

You could add automated testing:

```yaml
# .github/workflows/test.yml
name: Test
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: 3.9
      - run: pip install -r requirements.txt
      - run: python config.py
```

## Summary

✅ **Safe to push:** All code files, documentation, .env.example, .gitignore
❌ **Never push:** .env, service_account.json, any real credentials

Your code is now portable and shareable! 🎉
