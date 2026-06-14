import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class OpenAIDraftGenerator:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and api_key != "sk-placeholder-for-now":
            self.client = OpenAI(api_key=api_key)
            self.has_ai = True
            print("✅ OpenAI connected! Using AI for email generation")
        else:
            self.client = None
            self.has_ai = False
            print("⚠️ No OpenAI API key found. Using basic templates")
    
    def generate_email(self, signal):
        """Generate a personalized email using GPT"""
        
        if not self.has_ai:
            return self._basic_email(signal)
        
        company_name = signal.get('company_name', 'your company')
        signal_title = signal.get('title', 'recent activity')
        signal_reason = signal.get('priority_reason', 'growth')
        
        prompt = f"""Write a short, personalized sales email to the VP of Sales at {company_name}.

What we know about them:
- {signal_title}
- {signal_reason}

Our product: An AI-powered prospecting tool that helps sales teams find better leads and write personalized outreach.

Requirements:
- Max 100 words
- Reference the specific signal (not generic)
- Be helpful and consultative, not pushy
- Ask for a 15-minute demo
- Use natural, conversational language

Return ONLY valid JSON in this format:
{{"subject": "subject line here", "body": "email body here"}}"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert B2B sales development representative. Write short, personalized emails. Return ONLY valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            
            result_text = response.choices[0].message.content
            result = json.loads(result_text)
            
            return {
                "subject": result.get('subject', f"Question about {company_name}"),
                "body": result.get('body', self._basic_body(company_name, signal_title))
            }
            
        except Exception as e:
            print(f"AI error: {e}")
            return self._basic_email(signal)
    
    def _basic_email(self, signal):
        """Fallback basic email template"""
        company_name = signal.get('company_name', 'your company')
        signal_title = signal.get('title', 'recent activity')
        return {
            "subject": f"Question about {company_name}",
            "body": self._basic_body(company_name, signal_title)
        }
    
    def _basic_body(self, company_name, signal_title):
        return f"""Hi team,

I noticed {signal_title.lower()}.

We help companies like {company_name} find better leads using AI. Would you be open to a 15-minute demo?

Best,
[Your Name]"""

# Test the AI generator
if __name__ == "__main__":
    print("\n🧪 Testing OpenAI Draft Generator\n")
    
    generator = OpenAIDraftGenerator()
    
    test_signal = {
        "company_name": "HubSpot",
        "title": "HubSpot is hiring a VP of Sales",
        "priority_reason": "Hiring senior sales leadership - high purchase intent"
    }
    
    email = generator.generate_email(test_signal)
    
    print(f"Subject: {email['subject']}\n")
    print(f"Body:\n{email['body']}\n")
    print("✅ Test complete!")