from slack_sdk import WebClient
import gspread
import re
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import time
from tqdm import tqdm
from config import (
    SLACK_TOKEN, CHANNEL_ID, SHEET_NAME, SERVICE_ACCOUNT_FILE,
    SAMPLE_PERCENT, MODE, USE_AUTO_CATEGORIZATION, CONFIDENCE_THRESHOLD,
    validate_config
)

# Validate configuration on import
try:
    validate_config()
except ValueError as e:
    print(f"❌ Configuration error: {e}")
    print("💡 Set environment variables or create a .env file")
    print("   See .env.example for template")
    exit(1)

# Initialize
slack = WebClient(token=SLACK_TOKEN)
gc = gspread.service_account(SERVICE_ACCOUNT_FILE)
user_cache = {}

def get_user_name(msg, slack_client):
    """Get the display name of the user who posted, with caching"""
    user_id = msg.get("user")
    
    if not user_id:
        return msg.get("username", "Unknown")
    
    if user_id in user_cache:
        return user_cache[user_id]
    
    try:
        user_info = slack_client.users_info(user=user_id)
        if user_info["ok"]:
            user = user_info["user"]
            profile = user.get("profile", {})
            
            name = (
                profile.get("display_name_normalized") or
                profile.get("display_name") or 
                profile.get("real_name_normalized") or
                profile.get("real_name") or 
                user.get("real_name") or
                user.get("name") or
                user_id
            )
            
            user_cache[user_id] = name
            return name
    except Exception as e:
        print(f"Warning: Could not fetch user info for {user_id}: {e}")
    
    user_cache[user_id] = user_id
    return user_id

def clean_url(url):
    """Clean URL by removing Slack formatting AND trailing punctuation"""
    url = url.strip()
    
    if '|' in url:
        url = url.split('|')[0]
    
    url = url.strip('<>')
    url = url.rstrip('>')
    
    # Remove trailing periods for biorxiv/arxiv/doi URLs
    if any(domain in url for domain in ['biorxiv.org', 'medrxiv.org', 'arxiv.org', 'doi.org']):
        url = url.rstrip('.')
    
    return url.strip()

def extract_doi(text):
    """Extract DOI from text or URL"""
    m = re.search(r'10\.\d{4,9}/[-._;()/:A-Za-z0-9]+', text, flags=re.I)
    if m:
        doi = m.group(0)
        doi = re.sub(r'[>\]}\)\.]+$', '', doi)
        return doi
    return None

def get_from_crossref(doi):
    """Get metadata from Crossref"""
    try:
        url = f"https://api.crossref.org/works/{doi}"
        r = requests.get(url, headers={"User-Agent": "JournalClubBot/1.0"}, timeout=10)
        if r.status_code == 200:
            data = r.json()["message"]
            title = data.get("title", [None])[0]
            journal = data.get("container-title", [None])[0]
            
            # For preprints without journal, use the server name
            if not journal:
                if "biorxiv" in url.lower():
                    journal = "bioRxiv"
                elif "medrxiv" in url.lower():
                    journal = "medRxiv"
            
            # Try to get abstract (Crossref doesn't always have it)
            abstract = data.get("abstract", "")
            
            return title, journal, abstract
    except:
        pass
    return None, None, None

def get_metadata_biorxiv(url):
    """Special handling for bioRxiv/medRxiv papers"""
    try:
        # Extract DOI
        doi = extract_doi(url)
        if not doi:
            return None, None, None
        
        # Try bioRxiv API first - most reliable for preprints
        try:
            # bioRxiv API endpoint
            api_url = f"https://api.biorxiv.org/details/biorxiv/{doi}"
            r = requests.get(api_url, timeout=10)
            
            if r.status_code == 200:
                data = r.json()
                if data.get("collection") and len(data["collection"]) > 0:
                    paper = data["collection"][0]
                    title = paper.get("title", "")
                    abstract = paper.get("abstract", "")
                    journal = "bioRxiv" if "biorxiv" in url else "medRxiv"
                    
                    if title:
                        return title, journal, abstract
        except:
            pass
        
        # Try Crossref as backup
        title, journal, abstract = get_from_crossref(doi)
        if title:
            return title, journal or "bioRxiv", abstract
        
        # Final fallback to web scraping
        time.sleep(0.5)
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        r = requests.get(url, headers=headers, timeout=10)
        
        if r.status_code != 200:
            return None, None, None
        
        soup = BeautifulSoup(r.text, "html.parser")
        
        title = None
        for selector in ["citation_title", "DC.Title", "og:title"]:
            tag = soup.find("meta", {"name": selector}) or soup.find("meta", {"property": selector})
            if tag and tag.get("content"):
                title = tag["content"]
                break
        
        abstract = None
        tag = soup.find("meta", {"name": "citation_abstract"})
        if not tag:
            tag = soup.find("meta", {"property": "og:description"})
        if tag:
            abstract = tag.get("content", "")
        
        journal = "bioRxiv" if "biorxiv" in url else "medRxiv"
        
        return title, journal, abstract
        
    except:
        pass
    
    return None, None, None

def get_metadata(url):
    """Get paper title, journal, and abstract"""
    # Special handling for bioRxiv/medRxiv
    if "biorxiv.org" in url or "medrxiv.org" in url:
        return get_metadata_biorxiv(url)
    
    # Try DOI first
    doi = extract_doi(url)
    if doi:
        title, journal, abstract = get_from_crossref(doi)
        if title:
            return title, journal, abstract
    
    # Fallback to scraping
    try:
        time.sleep(0.5)
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        r = requests.get(url, headers=headers, timeout=10)
        
        if "just a moment" in r.text.lower():
            return None, None, None
        
        soup = BeautifulSoup(r.text, "html.parser")
        
        title = None
        for selector in ["citation_title", "og:title", "dc.title"]:
            tag = soup.find("meta", {"name": selector}) or soup.find("meta", {"property": selector})
            if tag and tag.get("content"):
                title = tag["content"]
                break
        
        if not title:
            tag = soup.find("title")
            if tag:
                title = tag.get_text(strip=True)
        
        journal = None
        tag = soup.find("meta", {"name": "citation_journal_title"})
        if tag:
            journal = tag.get("content")
        
        abstract = None
        tag = soup.find("meta", {"name": "citation_abstract"})
        if not tag:
            tag = soup.find("meta", {"property": "og:description"})
        if tag:
            abstract = tag.get("content", "")
        
        return title, journal, abstract
    except:
        pass
    
    return None, None, None

def categorize_paper_free(title, journal="", abstract=""):
    """
    Free categorization using Hugging Face's inference API
    Falls back to "Other" if API fails
    """
    if not USE_AUTO_CATEGORIZATION:
        return "Other", 0.0
    
    categories = [
        "RNA biology and gene regulation",
        "Immunology and vaccines", 
        "Artificial intelligence for biology",
        "Cancer biology research",
        "Clinical oncology and medical records",
        "DNA damage and repair",
        "Machine learning and algorithms",
        "Other biological research"
    ]
    
    category_map = {
        "RNA biology and gene regulation": "Regulatory Biology",
        "Immunology and vaccines": "Immunology",
        "Artificial intelligence for biology": "AI/ML for Biology",
        "Cancer biology research": "Cancer Biology",
        "Clinical oncology and medical records": "Clinical Oncology",
        "DNA damage and repair": "DNA Repair",
        "Machine learning and algorithms": "Machine Learning",
        "Other biological research": "Other"
    }
    
    # Use title + abstract if available
    if abstract and len(abstract) > 50:
        text = f"{title}. {abstract[:500]}"
    else:
        text = title
    
    try:
        API_URL = "https://api-inference.huggingface.co/models/facebook/bart-large-mnli"
        
        payload = {
            "inputs": text,
            "parameters": {
                "candidate_labels": categories,
                "multi_label": False
            }
        }
        
        response = requests.post(API_URL, json=payload, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            top_label = result["labels"][0]
            confidence = result["scores"][0]
            
            return category_map[top_label], confidence
        
        elif response.status_code == 503:
            # Model loading
            time.sleep(5)
            return categorize_paper_free(title, journal, abstract)
        
    except:
        pass
    
    return "Other", 0.0

def is_valid(title):
    """Check if title is valid"""
    if not title or len(title) < 10:
        return False
    
    invalid = ["error", "just a moment", "not found", "denied", "403", "404"]
    return not any(bad in title.lower() for bad in invalid)

def is_bot_message(msg):
    """Check if message is from a bot or webhook"""
    if msg.get("bot_id"):
        return True
    
    subtype = msg.get("subtype", "")
    if subtype in ["bot_message", "webhook_message", "message_changed"]:
        return True
    
    username = msg.get("username", "").lower()
    if any(keyword in username for keyword in ["bot", "webhook", "incoming", "integration"]):
        return True
    
    return False

def format_date(timestamp):
    """Convert Slack timestamp to readable date"""
    dt = datetime.fromtimestamp(float(timestamp))
    return dt.strftime("%Y-%m-%d")

def update_existing_votes(sheet, url, new_votes):
    """Update vote count for an existing entry"""
    try:
        cell = sheet.find(url)
        if cell:
            sheet.update_cell(cell.row, 6, new_votes)
            return True
    except:
        pass
    return False

def get_or_create_category_sheet(spreadsheet, category):
    """Get or create a sheet for a specific category"""
    sheet_name = category.replace("/", "-")
    
    try:
        sheet = spreadsheet.worksheet(sheet_name)
    except:
        sheet = spreadsheet.add_worksheet(title=sheet_name, rows=1000, cols=8)
        sheet.append_row(["link", "title", "journal", "date", "posted_by", "votes", "comments", "confidence"])
    
    return sheet

def main():
    print("🚀 Journal Club Scraper v3 (Free Categorization)")
    print(f"Mode: {MODE.upper()}")
    if USE_AUTO_CATEGORIZATION:
        print(f"Auto-categorization: ON (confidence threshold: {CONFIDENCE_THRESHOLD:.0%})")
    else:
        print("Auto-categorization: OFF")
    
    spreadsheet = gc.open(SHEET_NAME)
    
    # Setup main sheet
    try:
        main_sheet = spreadsheet.sheet1
        headers = ["link", "title", "journal", "date", "posted_by", "votes", "comments", "category", "confidence"]
        if main_sheet.row_values(1) != headers:
            main_sheet.insert_row(headers, 1)
    except:
        main_sheet = spreadsheet.add_worksheet(title="All Papers", rows=1000, cols=9)
        main_sheet.append_row(headers)
    
    # Setup skipped sheet
    try:
        skipped_sheet = spreadsheet.worksheet("skipped")
    except:
        skipped_sheet = spreadsheet.add_worksheet(title="skipped", rows=1000, cols=5)
        skipped_sheet.append_row(["link", "reason", "posted_by", "date", "text"])
    
    # Determine time range
    if MODE == "update":
        one_month_ago = datetime.now() - timedelta(days=30)
        oldest_timestamp = one_month_ago.timestamp()
        print(f"📅 Update mode: Fetching messages since {one_month_ago.strftime('%Y-%m-%d')}")
    else:
        oldest_timestamp = None
        print("📚 Full mode: Fetching all messages")
    
    # Fetch messages
    print("\nFetching Slack messages...")
    messages = []
    cursor = None
    
    while True:
        response = slack.conversations_history(
            channel=CHANNEL_ID, 
            limit=200,
            cursor=cursor,
            oldest=oldest_timestamp
        )
        messages.extend(response.data["messages"])
        
        cursor = response.data.get("response_metadata", {}).get("next_cursor")
        if not cursor:
            break
        
        print(f"  Fetched {len(messages)} messages so far...")
    
    if SAMPLE_PERCENT:
        sample_size = int(len(messages) * SAMPLE_PERCENT)
        messages = messages[:sample_size]
        print(f"🔬 Sampling {SAMPLE_PERCENT*100:.0f}% ({sample_size} messages)")
    else:
        print(f"Found {len(messages)} messages")
    
    # Load existing data
    existing = main_sheet.get_all_records()
    existing_urls = {row.get("link", ""): row for row in existing}
    
    new_entries = []
    updated_votes = []
    skipped = []
    bot_messages = 0
    low_confidence_papers = []
    
    # Process messages
    print()
    for msg in tqdm(messages, desc="Processing messages", unit="msg"):
        text = msg.get("text", "")
        timestamp = msg.get("ts", "")
        
        if is_bot_message(msg):
            bot_messages += 1
            continue
        
        url_match = re.search(r'https?://[^\s<>|]+', text)
        if not url_match:
            continue
        
        url = clean_url(url_match.group(0))
        
        if "slack.com" in url and "/services/" in url:
            continue
        
        votes = sum(r.get("count", 0) for r in msg.get("reactions", []))
        
        # Update mode: just update votes
        if MODE == "update" and url in existing_urls:
            old_votes = existing_urls[url].get("votes", 0)
            if votes != old_votes:
                if update_existing_votes(main_sheet, url, votes):
                    updated_votes.append(url)
            continue
        
        if url in existing_urls:
            continue
        
        # Get metadata (now includes abstract!)
        title, journal, abstract = get_metadata(url)
        
        posted_by = get_user_name(msg, slack)
        date = format_date(timestamp)
        
        if not is_valid(title):
            skipped.append({
                "url": url, 
                "reason": "invalid title" if title else "no title found",
                "posted_by": posted_by,
                "date": date,
                "text": text[:200]
            })
            continue
        
        # Categorize with confidence score
        category, confidence = categorize_paper_free(title, journal or "", abstract or "")
        
        # Flag low confidence for manual review
        if confidence < CONFIDENCE_THRESHOLD:
            low_confidence_papers.append({
                "title": title[:60],
                "category": category,
                "confidence": confidence
            })
        
        new_entries.append({
            "url": url,
            "title": title,
            "journal": journal or "",
            "date": date,
            "posted_by": posted_by,
            "votes": votes,
            "comments": text,
            "category": category,
            "confidence": confidence
        })
    
    print(f"\n✅ New entries: {len(new_entries)}")
    if MODE == "update":
        print(f"🔄 Updated votes: {len(updated_votes)}")
    print(f"🤖 Bot messages skipped: {bot_messages}")
    print(f"⏭️  Skipped: {len(skipped)}")
    if low_confidence_papers:
        print(f"⚠️  Low confidence (review needed): {len(low_confidence_papers)}")
    
    # Add new entries
    if new_entries:
        print(f"\n📝 Adding {len(new_entries)} new entries...")
        
        # Group by category
        by_category = {}
        for entry in new_entries:
            cat = entry["category"]
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(entry)
        
        # Add to main sheet
        main_rows = [[e["url"], e["title"], e["journal"], e["date"], e["posted_by"], 
                      e["votes"], e["comments"], e["category"], f"{e['confidence']:.2f}"] 
                     for e in new_entries]
        main_sheet.append_rows(main_rows, value_input_option="RAW")
        
        # Add to category sheets
        for category, entries in by_category.items():
            cat_sheet = get_or_create_category_sheet(spreadsheet, category)
            cat_rows = [[e["url"], e["title"], e["journal"], e["date"], e["posted_by"], 
                        e["votes"], e["comments"], f"{e['confidence']:.2f}"] 
                       for e in entries]
            cat_sheet.append_rows(cat_rows, value_input_option="RAW")
            print(f"  📂 {category}: {len(entries)} papers")
    
    # Save skipped
    if skipped:
        print(f"\n💾 Saving {len(skipped)} skipped entries...")
        skipped_rows = [[s["url"], s["reason"], s["posted_by"], s["date"], s["text"]] for s in skipped]
        skipped_sheet.append_rows(skipped_rows, value_input_option="RAW")
    
    # Show low confidence papers
    if low_confidence_papers:
        print(f"\n⚠️  Papers needing manual review (confidence < {CONFIDENCE_THRESHOLD:.0%}):")
        for paper in low_confidence_papers[:5]:
            print(f"  {paper['title']}...")
            print(f"    → {paper['category']} ({paper['confidence']:.0%})")
    
    print("\n✨ Done!")

if __name__ == "__main__":
    main()
