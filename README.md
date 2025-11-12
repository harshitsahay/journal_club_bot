# 🧬 Journal Club Scraper

Automated tool to scrape academic papers from Slack, categorize them, and display in a web interface.

![Python](https://img.shields.io/badge/python-3.7+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## Features

- 📊 **Scrape papers from Slack** - Extracts papers shared in your journal club channel
- 🏷️ **Auto-categorization** - Free AI categorization using Hugging Face
- 🌐 **Web interface** - Reddit-style browsing with filtering and search
- 📈 **Vote tracking** - Shows Slack reaction counts
- 🔄 **Update mode** - Fast incremental updates (only new papers)
- 📑 **Google Sheets** - Organized in sheets by category

## Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/yourusername/journal-club-scraper.git
cd journal-club-scraper
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env with your credentials
```

Required:
- Slack bot token
- Channel ID  
- Google service account JSON

See [ENV_SETUP.md](ENV_SETUP.md) for details.

### 3. Run Scraper

```bash
python journal_club_v3_free.py
```

### 4. Start Web Interface

```bash
cd webapp
python app.py
```

Open: http://localhost:5000

## Documentation

- **[ENV_SETUP.md](ENV_SETUP.md)** - Environment variable setup ⭐ Start here
- [V3_FREE_DOCS.md](V3_FREE_DOCS.md) - Scraper documentation
- [WEBAPP_SETUP.md](WEBAPP_SETUP.md) - Web interface setup
- [MANUAL_CATEGORIZATION_GUIDE.md](MANUAL_CATEGORIZATION_GUIDE.md) - Manual categorization

## Configuration

All configuration via environment variables:

```bash
# Required
SLACK_TOKEN=xoxb-your-token
CHANNEL_ID=C123456789

# Optional (with defaults)
SHEET_NAME=journal_club
MODE=full
USE_AUTO_CATEGORIZATION=true
```

## Security

**Never commit:**
- `.env` file  
- `service_account.json`
- Any tokens or keys

Already in `.gitignore` ✅

## License

MIT License

---

Built for research labs 📚
