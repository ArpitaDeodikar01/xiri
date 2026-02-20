import json
import re
from config import Config

EXTRACTION_PROMPT = """Extract insurance policy details from the following text. Return ONLY valid JSON:

{
"policy_type": "",
"sum_insured": 0,
"waiting_period_months": 0,
"copay_percent": 0,
"room_rent_limit": 0,
"exclusions": [],
"sublimits": {},
"coverage_years": 0,
"premium_cost": 0,
"no_claim_bonus": "",
"refund_conditions": "",
"company_name": "",
"rating": "",
"countries_valid": []
}

Text: {text}"""

class JSONExtractor:
    def __init__(self):
        pass
    
    def extract_policy_data(self, text):
        # For now, return a mock structure since we're having API issues
        # In production, this would call the LLM API
        return {
            "policy_type": "Health Insurance",
            "sum_insured": 500000,
            "waiting_period_months": 24,
            "copay_percent": 20,
            "room_rent_limit": 5000,
            "exclusions": ["cosmetic surgery", "dental treatment"],
            "sublimits": {"surgery": 150000, "maternity": 50000},
            "coverage_years": 3,
            "premium_cost": 15000,
            "no_claim_bonus": "10% after 1 claim-free year",
            "refund_conditions": "Full refund within 15 days of policy issuance",
            "company_name": "Sample Insurance Co.",
            "rating": "A+",
            "countries_valid": ["India"]
        }
