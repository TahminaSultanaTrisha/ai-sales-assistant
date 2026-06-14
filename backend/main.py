from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
import asyncio

from database import db
from ai.prioritizer import AIPrioritizer
from ai.draft_generator import DraftGenerator
from scrapers.job_scraper import JobScraper

app = FastAPI(title="Intent Prospecting Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

prioritizer = AIPrioritizer()
draft_generator = DraftGenerator()
job_scraper = JobScraper()

class CompanyCreate(BaseModel):
    name: str
    domain: str
    industry: Optional[str] = None

@app.get("/")
async def root():
    return {"message": "API is running!", "status": "active"}

@app.post("/companies")
async def add_company(company: CompanyCreate):
    existing = db.get_company_by_name(company.name)
    if existing:
        raise HTTPException(status_code=400, detail="Company already exists")
    
    result = db.add_company(company.name, company.domain, company.industry)
    if not result:
        raise HTTPException(status_code=500, detail="Failed to add company")
    return result

@app.get("/companies")
async def list_companies():
    companies = db.get_all_companies()
    return {"companies": companies}

@app.post("/scrape")
async def start_scraping(background_tasks: BackgroundTasks):
    companies = db.get_all_companies()
    if not companies:
        raise HTTPException(status_code=400, detail="No companies to scrape")
    
    background_tasks.add_task(run_scraping_pipeline, companies)
    return {"message": f"Started scraping {len(companies)} companies"}

@app.get("/signals")
async def get_signals(limit: int = 50, min_score: int = 0):
    signals = db.get_top_signals(limit=limit)
    if min_score > 0:
        signals = [s for s in signals if s.get('priority_score', 0) >= min_score]
    
    formatted = []
    for signal in signals:
        company = signal.get('companies', {})
        signal_data = signal.get('signal_data', {})
        formatted.append({
            "id": signal['id'],
            "company_name": company.get('name', 'Unknown'),
            "signal_type": signal.get('signal_type', 'unknown'),
            "title": signal_data.get('title', 'No title'),
            "priority_score": signal.get('priority_score', 0),
            "priority_reason": signal.get('priority_reason', ''),
            "detected_at": signal.get('detected_at', '')
        })
    return {"signals": formatted}

@app.post("/outreach/{signal_id}")
async def generate_outreach(signal_id: str):
    signals = db.get_top_signals(limit=100)
    signal = next((s for s in signals if s['id'] == signal_id), None)
    if not signal:
        raise HTTPException(status_code=404, detail="Signal not found")
    
    company = signal.get('companies', {})
    signal['company_name'] = company.get('name', 'Unknown')
    
    email = draft_generator.generate_email(signal)
    db.add_outreach_draft(signal_id, email['subject'], email['body'])
    return email

async def run_scraping_pipeline(companies: List[Dict]):
    print("\n" + "="*50)
    print("🚀 STARTING SCRAPING PIPELINE")
    print("="*50)
    
    all_signals = []
    for company in companies:
        jobs = await job_scraper.scrape_company(company['domain'], company['name'])
        for job in jobs:
            job['company_id'] = company['id']
            all_signals.append(job)
        await asyncio.sleep(1)
    
    print(f"Found {len(all_signals)} signals")
    
    saved_signals = []
    for signal in all_signals:
        saved = db.add_signal(
            company_id=signal['company_id'],
            signal_type=signal['signal_type'],
            signal_data={"title": signal.get('title', ''), "source_url": signal.get('source_url', '')}
        )
        if saved:
            saved_signals.append(saved)
    
    if saved_signals:
        for signal in saved_signals:
            signal['signal_type'] = 'job_posting'
            signal['company_name'] = next((c['name'] for c in companies if c['id'] == signal['company_id']), 'Unknown')
        
        ranked = prioritizer.rank_signals(saved_signals)
        for signal in ranked:
            db.update_signal_priority(signal['id'], signal['priority_score'], signal['priority_reason'])
        
        print(f"✅ Pipeline complete - ranked {len(ranked)} signals")
    
    print("="*50 + "\n")

if __name__ == "__main__":
    import uvicorn
    print("\n🚀 Starting server at http://localhost:8000")
    print("📖 API docs at http://localhost:8000/docs\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)