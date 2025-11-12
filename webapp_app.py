from flask import Flask, render_template, jsonify, request
import gspread
from datetime import datetime
from config import SHEET_NAME, SERVICE_ACCOUNT_FILE, WEBAPP_PORT, WEBAPP_HOST, WEBAPP_DEBUG, validate_config

# Validate configuration
try:
    validate_config()
except ValueError as e:
    print(f"❌ Configuration error: {e}")
    print("💡 Set environment variables or create a .env file")
    exit(1)

app = Flask(__name__)

# Initialize Google Sheets
gc = gspread.service_account(SERVICE_ACCOUNT_FILE)

def get_papers(category=None, search=None, sort_by="date"):
    """Get papers from Google Sheets with filtering"""
    try:
        spreadsheet = gc.open(SHEET_NAME)
        main_sheet = spreadsheet.sheet1
        
        # Get all data
        data = main_sheet.get_all_records()
        
        # Filter by category
        if category and category != "all":
            data = [p for p in data if p.get("category") == category]
        
        # Search in title
        if search:
            search_lower = search.lower()
            data = [p for p in data if search_lower in p.get("title", "").lower()]
        
        # Sort
        if sort_by == "votes":
            data = sorted(data, key=lambda x: x.get("votes", 0), reverse=True)
        elif sort_by == "date":
            data = sorted(data, key=lambda x: x.get("date", ""), reverse=True)
        
        return data
    except Exception as e:
        print(f"Error loading papers: {e}")
        return []

def get_categories():
    """Get list of all categories"""
    try:
        spreadsheet = gc.open(SHEET_NAME)
        main_sheet = spreadsheet.sheet1
        data = main_sheet.get_all_records()
        
        categories = set()
        for paper in data:
            cat = paper.get("category", "Other")
            if cat:
                categories.add(cat)
        
        return sorted(list(categories))
    except:
        return []

@app.route('/')
def index():
    """Main page"""
    category = request.args.get('category', 'all')
    search = request.args.get('search', '')
    sort_by = request.args.get('sort', 'date')
    
    papers = get_papers(category=category if category != 'all' else None, 
                       search=search if search else None,
                       sort_by=sort_by)
    
    categories = get_categories()
    
    return render_template('index.html', 
                         papers=papers,
                         categories=categories,
                         current_category=category,
                         search_query=search,
                         sort_by=sort_by)

@app.route('/api/papers')
def api_papers():
    """API endpoint for papers (for dynamic updates)"""
    category = request.args.get('category')
    search = request.args.get('search')
    sort_by = request.args.get('sort', 'date')
    
    papers = get_papers(category=category, search=search, sort_by=sort_by)
    return jsonify(papers)

@app.route('/refresh')
def refresh():
    """Force refresh from Google Sheets"""
    # Just redirect to home - will reload data
    return index()

if __name__ == '__main__':
    print("Starting Journal Club Web Interface...")
    print(f"Open your browser to: http://{WEBAPP_HOST}:{WEBAPP_PORT}")
    app.run(debug=WEBAPP_DEBUG, host=WEBAPP_HOST, port=WEBAPP_PORT)
