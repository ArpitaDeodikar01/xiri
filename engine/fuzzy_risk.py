import numpy as np
import skfuzzy as fuzz

class FuzzyRiskEngine:
    def __init__(self):
        pass
    
    def calculate_risk_probabilities(self, policy_data, liability_result):
        # Extract input variables
        sum_insured = policy_data.get('sum_insured', 0)
        copay_percent = policy_data.get('copay_percent', 0)
        room_rent_limit = policy_data.get('room_rent_limit', 0)
        exclusions_count = len(policy_data.get('exclusions', []))
        
        total_bill = liability_result['total_bill']
        user_payment = liability_result['user_payment']
        
        # Calculate ratios
        coverage_ratio = 1 - (user_payment / total_bill) if total_bill > 0 else 0
        copay_burden = copay_percent / 100
        user_burden_ratio = user_payment / total_bill if total_bill > 0 else 0
        
        # Define fuzzy variables with consistent ranges
        x_coverage = np.linspace(0, 1, 100)
        x_copay = np.linspace(0, 1, 100)
        x_burden = np.linspace(0, 1, 100)
        x_risk = np.linspace(0, 1, 100)
        
        # Define membership functions
        coverage_low = fuzz.trimf(x_coverage, [0, 0, 0.3])
        coverage_med = fuzz.trimf(x_coverage, [0.2, 0.5, 0.8])
        coverage_high = fuzz.trimf(x_coverage, [0.7, 1, 1])
        
        copay_low = fuzz.trimf(x_copay, [0, 0, 0.1])
        copay_med = fuzz.trimf(x_copay, [0.05, 0.15, 0.25])
        copay_high = fuzz.trimf(x_copay, [0.2, 1, 1])
        
        burden_low = fuzz.trimf(x_burden, [0, 0, 0.2])
        burden_med = fuzz.trimf(x_burden, [0.1, 0.3, 0.5])
        burden_high = fuzz.trimf(x_burden, [0.4, 1, 1])
        
        risk_low = fuzz.trimf(x_risk, [0, 0, 0.3])
        risk_med = fuzz.trimf(x_risk, [0.2, 0.5, 0.8])
        risk_high = fuzz.trimf(x_risk, [0.7, 1, 1])
        
        # Calculate membership degrees
        coverage_level_low = fuzz.interp_membership(x_coverage, coverage_low, coverage_ratio)
        coverage_level_med = fuzz.interp_membership(x_coverage, coverage_med, coverage_ratio)
        coverage_level_high = fuzz.interp_membership(x_coverage, coverage_high, coverage_ratio)
        
        copay_level_low = fuzz.interp_membership(x_copay, copay_low, copay_burden)
        copay_level_med = fuzz.interp_membership(x_copay, copay_med, copay_burden)
        copay_level_high = fuzz.interp_membership(x_copay, copay_high, copay_burden)
        
        burden_level_low = fuzz.interp_membership(x_burden, burden_low, user_burden_ratio)
        burden_level_med = fuzz.interp_membership(x_burden, burden_med, user_burden_ratio)
        burden_level_high = fuzz.interp_membership(x_burden, burden_high, user_burden_ratio)
        
        # Rule evaluation
        rule1 = np.fmin(coverage_level_high, np.fmin(copay_level_low, burden_level_low))  # High coverage, low copay, low burden -> Low risk
        rule2 = np.fmin(coverage_level_med, np.fmin(copay_level_med, burden_level_med))  # Medium coverage -> Medium risk
        rule3 = np.fmin(coverage_level_low, np.fmax(copay_level_high, burden_level_high))  # Low coverage or high copay/burden -> High risk
        
        # Aggregate rules and create output array
        aggregated_risk = np.fmax(rule1, np.fmax(rule2, rule3))
        
        # Ensure aggregated_risk is an array for defuzzification
        if np.isscalar(aggregated_risk):
            aggregated_risk = np.full_like(x_risk, aggregated_risk)
        
        # Defuzzify
        risk_score = fuzz.defuzz(x_risk, aggregated_risk, 'centroid')
        
        # Convert to probabilities
        low_prob = fuzz.interp_membership(x_risk, risk_low, risk_score)
        med_prob = fuzz.interp_membership(x_risk, risk_med, risk_score)
        high_prob = fuzz.interp_membership(x_risk, risk_high, risk_score)
        
        # Normalize
        total = low_prob + med_prob + high_prob
        if total > 0:
            low_prob /= total
            med_prob /= total
            high_prob /= total
        
        return {
            'low_risk': round(low_prob * 100, 1),
            'medium_risk': round(med_prob * 100, 1),
            'high_risk': round(high_prob * 100, 1),
            'risk_score': round(risk_score * 100, 1)
        }
