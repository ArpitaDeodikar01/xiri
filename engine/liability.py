import numpy as np

class LiabilityEngine:
    def __init__(self):
        pass
    
    def simulate_hospitalization(self, policy_data, scenario):
        treatment_cost = scenario.get('treatment_cost', 300000)
        room_rent = scenario.get('room_rent', 8000)
        days = scenario.get('days', 5)
        disease = scenario.get('disease', 'diabetes')
        
        total_bill = treatment_cost + (room_rent * days)
        reasons = []
        
        # Apply room rent limit
        room_rent_limit = policy_data.get('room_rent_limit', 0)
        if room_rent_limit > 0 and room_rent > room_rent_limit:
            reduction = (room_rent - room_rent_limit) * days
            total_bill -= reduction
            reasons.append(f"Room rent cap applied: saved ₹{reduction:,}")
        
        # Apply co-pay
        copay_percent = policy_data.get('copay_percent', 0)
        insurance_payment = total_bill * (1 - copay_percent / 100)
        user_payment = total_bill * (copay_percent / 100)
        
        if copay_percent > 0:
            reasons.append(f"Co-pay {copay_percent}% applied")
        
        # Apply sub-limits
        sublimits = policy_data.get('sublimits', {})
        for category, limit in sublimits.items():
            if insurance_payment > limit:
                user_payment += insurance_payment - limit
                insurance_payment = limit
                reasons.append(f"Sub-limit for {category}: ₹{limit:,}")
        
        # Check exclusions
        exclusions = policy_data.get('exclusions', [])
        if disease.lower() in [exc.lower() for exc in exclusions]:
            user_payment = total_bill
            insurance_payment = 0
            reasons.append(f"Disease '{disease}' is excluded")
        
        # Check waiting period
        waiting_months = policy_data.get('waiting_period_months', 0)
        if scenario.get('within_waiting_period', False) and waiting_months > 0:
            user_payment = total_bill
            insurance_payment = 0
            reasons.append(f"Waiting period of {waiting_months} months active")
        
        # Apply sum insured cap
        sum_insured = policy_data.get('sum_insured', 0)
        if insurance_payment > sum_insured:
            user_payment += insurance_payment - sum_insured
            insurance_payment = sum_insured
            reasons.append(f"Sum insured cap: ₹{sum_insured:,}")
        
        return {
            'total_bill': total_bill,
            'insurance_payment': insurance_payment,
            'user_payment': user_payment,
            'reasons': reasons
        }
