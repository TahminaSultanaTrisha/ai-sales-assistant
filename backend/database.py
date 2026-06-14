import os
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

class Database:
    def __init__(self):
        self.supabase_url = os.getenv("SUPABASE_URL")
        self.supabase_key = os.getenv("SUPABASE_KEY")
        
        if not self.supabase_url or not self.supabase_key:
            print("⚠️ WARNING: Supabase credentials not found in .env file")
            self.client = None
        else:
            self.client = create_client(self.supabase_url, self.supabase_key)
            print("✅ Database connected")
    
    def add_company(self, name, domain, industry=None):
        if not self.client:
            return None
        data = {"name": name, "domain": domain, "industry": industry}
        result = self.client.table("companies").insert(data).execute()
        return result.data[0] if result.data else None
    
    def get_all_companies(self):
        if not self.client:
            return []
        result = self.client.table("companies").select("*").execute()
        return result.data
    
    def get_company_by_name(self, name):
        if not self.client:
            return None
        result = self.client.table("companies").select("*").eq("name", name).execute()
        return result.data[0] if result.data else None
    
    def add_signal(self, company_id, signal_type, signal_data):
        if not self.client:
            return None
        data = {
            "company_id": company_id,
            "signal_type": signal_type,
            "signal_data": signal_data,
            "processed": False
        }
        result = self.client.table("signals").insert(data).execute()
        return result.data[0] if result.data else None
    
    def get_top_signals(self, limit=10):
        if not self.client:
            return []
        result = self.client.table("signals")\
            .select("*, companies(*)") \
            .order("priority_score", desc=True) \
            .limit(limit) \
            .execute()
        return result.data
    
    def update_signal_priority(self, signal_id, score, reason):
        if not self.client:
            return None
        result = self.client.table("signals")\
            .update({"priority_score": score, "priority_reason": reason, "processed": True})\
            .eq("id", signal_id)\
            .execute()
        return result.data[0] if result.data else None
    
    def add_outreach_draft(self, signal_id, email_subject, email_body):
        if not self.client:
            return None
        data = {
            "signal_id": signal_id,
            "email_subject": email_subject,
            "email_body": email_body,
            "exported_to_crm": False
        }
        result = self.client.table("outreach_drafts").insert(data).execute()
        return result.data[0] if result.data else None

db = Database()