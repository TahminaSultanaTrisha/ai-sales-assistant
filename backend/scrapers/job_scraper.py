import httpx
from bs4 import BeautifulSoup
from typing import List, Dict

class JobScraper:
    KEYWORDS = ["crm", "sales", "salesforce", "hubspot", "sales ops", "vp of sales"]
    
    async def scrape_company(self, company_domain: str, company_name: str) -> List[Dict]:
        print(f"  🔍 Scraping {company_name}...")
        jobs_found = []
        
        urls_to_try = [
            f"https://{company_domain}/careers",
            f"https://{company_domain}/jobs",
            f"https://careers.{company_domain}",
        ]
        
        for url in urls_to_try:
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    response = await client.get(url)
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.text, 'html.parser')
                        text = soup.get_text().lower()
                        
                        for keyword in self.KEYWORDS:
                            if keyword in text:
                                jobs_found.append({
                                    "company_name": company_name,
                                    "company_domain": company_domain,
                                    "title": f"Found keyword '{keyword}' on careers page",
                                    "keyword_matched": keyword,
                                    "source_url": url,
                                    "signal_type": "job_posting"
                                })
                                break
                        break
            except:
                continue
        
        print(f"    Found {len(jobs_found)} signals")
        return jobs_found