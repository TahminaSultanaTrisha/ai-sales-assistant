from typing import Dict

class DraftGenerator:
    def __init__(self):
        print("✅ Draft Generator ready")
    
    def generate_email(self, signal: Dict) -> Dict:
        company = signal.get('company_name', 'your company')
        reason = signal.get('priority_reason', 'recent activity')
        
        return {
            "subject": f"Quick question about {company}",
            "body": f"""Hi team,

I noticed {reason.lower()}.

We help sales teams find better leads using AI. Would you be open to a 15-minute demo?

Best,
[Your Name]""",
            "signal_id": signal.get('id', 'unknown')
        }