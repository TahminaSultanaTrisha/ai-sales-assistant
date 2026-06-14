from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Global storage
companies = []
signals = []
signal_counter = 1

@app.route('/')
def root():
    return jsonify({"message": "API running", "status": "active"})

@app.route('/companies', methods=['GET'])
def get_companies():
    return jsonify({"companies": companies})

@app.route('/companies', methods=['POST'])
def add_company():
    data = request.json
    company = {
        "id": str(len(companies) + 1),
        "name": data.get('name'),
        "domain": data.get('domain', ''),
        "industry": data.get('industry', 'Technology'),
        "created_at": datetime.now().isoformat()
    }
    companies.append(company)
    print(f"✅ Added company: {company['name']} (Total: {len(companies)})")
    return jsonify(company), 201

@app.route('/scrape', methods=['POST'])
def scrape():
    global signal_counter
    
    if not companies:
        return jsonify({"error": "No companies to scrape"}), 400
    
    # Clear old signals before scraping new ones
    signals.clear()
    
    templates = [
        ("is hiring a VP of Sales", "Hiring senior sales leadership - high purchase intent", 92),
        ("just raised $20M Series B", "Recent funding indicates tech stack investment", 88),
        ("posted multiple sales positions", "Sales team expansion needs tools", 75),
        ("is looking for a CRM Administrator", "CRM role suggests new implementation", 85),
        ("announced a new office opening", "Expansion correlates with sales growth", 70)
    ]
    
    import random
    new_signals = []
    
    for company in companies:
        title, reason, base_score = random.choice(templates)
        
        signal = {
            "id": str(signal_counter),
            "company_id": company['id'],
            "company_name": company['name'],
            "signal_type": "job_posting",
            "title": f"{company['name']} {title}",
            "priority_score": base_score + random.randint(-5, 5),
            "priority_reason": reason,
            "detected_at": datetime.now().isoformat()
        }
        signal_counter += 1
        signals.append(signal)
        new_signals.append(signal)
    
    print(f"✅ Scraped {len(new_signals)} signals for {len(companies)} companies")
    
    return jsonify({
        "message": f"Found {len(new_signals)} signals",
        "signals_found": len(new_signals),
        "signals": new_signals
    })

@app.route('/signals', methods=['GET'])
def get_signals():
    print(f"📊 Returning {len(signals)} signals")
    min_score = request.args.get('min_score', 0, type=int)
    
    filtered = [s for s in signals if s.get('priority_score', 0) >= min_score]
    filtered.sort(key=lambda x: x.get('priority_score', 0), reverse=True)
    
    return jsonify({"signals": filtered})

@app.route('/outreach/<signal_id>', methods=['POST'])
def generate_outreach(signal_id):
    print(f"📧 Generating email for signal ID: {signal_id}")
    print(f"   Available signals: {[s['id'] for s in signals]}")
    
    # Find the signal
    signal = None
    for s in signals:
        if s['id'] == signal_id:
            signal = s
            break
    
    if not signal:
        return jsonify({"error": f"Signal {signal_id} not found"}), 404
    
    company_name = signal['company_name']
    signal_title = signal['title']
    signal_reason = signal['priority_reason']
    
    email = {
        "subject": f"Question about {company_name}",
        "body": f"Hi team,\n\nI noticed {signal_title.lower()}. {signal_reason}\n\nWe help companies like {company_name} find better leads using AI.\n\nWould you be open to a 15-minute demo next week?\n\nBest,\n[Your Name]",
        "signal_id": signal_id
    }
    
    print(f"✅ Generated email for {company_name}")
    return jsonify(email)

@app.route('/stats', methods=['GET'])
def stats():
    return jsonify({
        "total_companies": len(companies),
        "total_signals": len(signals),
        "signal_ids": [s['id'] for s in signals]
    })

@app.route('/debug', methods=['GET'])
def debug():
    """Debug endpoint to see what's in memory"""
    return jsonify({
        "companies": [{"id": c['id'], "name": c['name']} for c in companies],
        "signals": [{"id": s['id'], "company_name": s['company_name'], "title": s['title'][:50]} for s in signals],
        "signal_count": len(signals),
        "company_count": len(companies)
    })

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 Intent-Based Prospecting Engine API")
    print("="*60)
    print("\n✅ Server starting at: http://localhost:8000")
    print("📖 Available endpoints:")
    print("   GET  /           - API status")
    print("   GET  /companies  - List companies")
    print("   POST /companies  - Add company")
    print("   POST /scrape     - Find signals")
    print("   GET  /signals    - View signals")
    print("   POST /outreach/<id> - Generate email")
    print("   GET  /stats      - Statistics")
    print("   GET  /debug      - Debug info")
    print("\n✨ Press CTRL+C to stop\n")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=8000, debug=True)
