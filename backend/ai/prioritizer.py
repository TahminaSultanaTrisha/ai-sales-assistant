import os
import json
from typing import List, Dict, Tuple

class AIPrioritizer:
    def __init__(self):
        print("✅ AI Prioritizer ready (using mock scoring)")
    
    def rank_signals(self, signals: List[Dict]) -> List[Dict]:
        ranked = []
        for signal in signals:
            score, reason = self._get_score(signal)
            signal['priority_score'] = score
            signal['priority_reason'] = reason
            ranked.append(signal)
        ranked.sort(key=lambda x: x['priority_score'], reverse=True)
        return ranked
    
    def _get_score(self, signal: Dict) -> Tuple[int, str]:
        title = signal.get('title', '').lower()
        
        if 'vp of sales' in title or 'vice president' in title:
            return 90, "Hiring senior sales leadership - high purchase intent"
        elif 'sales ops' in title or 'revops' in title:
            return 85, "Sales operations role - likely evaluating tools"
        elif 'sales' in title or 'crm' in title:
            return 70, "Sales team expansion - potential need for tools"
        else:
            return 50, "Sales-related activity - moderate potential"