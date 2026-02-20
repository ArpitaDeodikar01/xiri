import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from io import BytesIO
import PyPDF2

# Custom CSS for fintech aesthetic
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
    }
    
    .container {
        background: white;
        padding: 25px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        margin-bottom: 20px;
    }
    
    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.06);
        border-left: 4px solid #667eea;
        text-align: center;
    }
    
    .alert-card {
        background: #fff3cd;
        border: 1px solid #ffeaa7;
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
    }
    
    .alert-danger {
        background: #f8d7da;
        border: 1px solid #f5c6cb;
    }
    
    .alert-success {
        background: #d4edda;
        border: 1px solid #c3e6cb;
    }
    
    .risk-low {
        color: #28a745;
        font-weight: bold;
    }
    
    .risk-moderate {
        color: #ffc107;
        font-weight: bold;
    }
    
    .risk-high {
        color: #dc3545;
        font-weight: bold;
    }
    
    .stSelectbox > div > div > select {
        background-color: white;
    }
    
    .stSlider > div > div > div {
        background-color: #667eea;
    }
    
    .insight-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 25px;
        border-radius: 12px;
        margin-top: 20px;
        box-shadow: 0 8px 25px rgba(0,0,0,0.15);
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>Financial Consequence Simulator</h1>
    <p style="font-size: 1.1rem; margin-top: 10px;">Predict your real financial exposure before a medical emergency.</p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# Initialize session state
if 'policy_params' not in st.session_state:
    st.session_state.policy_params = {}
if 'simulation_run' not in st.session_state:
    st.session_state.simulation_run = False
if 'results' not in st.session_state:
    st.session_state.results = {}

# Sidebar
with st.sidebar:
    st.markdown("### 📄 Policy Upload")
    
    uploaded_file = st.file_uploader("Upload Insurance Policy PDF", type=['pdf'])
    
    if uploaded_file is not None:
        st.success("PDF uploaded successfully!")
        
        # Simulate policy parameter extraction (hardcoded fallback)
        st.session_state.policy_params = {
            'sum_insured': 500000,
            'co_pay_percent': 20,
            'room_rent_cap': 5000,
            'waiting_period_years': 2,
            'sublimit_surgery': 150000,
            'disease_exclusion': False
        }
        
        with st.expander("📋 Extracted Policy Parameters"):
            st.write(f"**Sum Insured:** ₹{st.session_state.policy_params['sum_insured']:,}")
            st.write(f"**Co-pay Percentage:** {st.session_state.policy_params['co_pay_percent']}%")
            st.write(f"**Room Rent Cap:** ₹{st.session_state.policy_params['room_rent_cap']:,}/day")
            st.write(f"**Waiting Period:** {st.session_state.policy_params['waiting_period_years']} years")
            st.write(f"**Surgery Sublimit:** ₹{st.session_state.policy_params['sublimit_surgery']:,}")
            st.write(f"**Disease Exclusion:** {'Yes' if st.session_state.policy_params['disease_exclusion'] else 'No'}")
    
    if st.session_state.policy_params:
        if st.button("🚀 Run Simulation", type="primary", use_container_width=True):
            st.session_state.simulation_run = True

# Main Panel - Scenario Configuration
if st.session_state.policy_params:
    st.markdown("### 🏥 Scenario Configuration")
    
    with st.container():
        col1, col2 = st.columns(2)
        
        with col1:
            hospitalization_type = st.selectbox(
                "Hospitalization Type",
                ["Normal Illness", "Accident", "Major Surgery", "Chronic Disease"]
            )
            
            estimated_bill = st.slider(
                "Estimated Hospital Bill",
                min_value=50000,
                max_value=1000000,
                value=200000,
                step=10000,
                format="₹%d"
            )
        
        with col2:
            room_type = st.selectbox(
                "Room Type",
                ["General (3000/day)", "Private (8000/day)", "ICU (15000/day)"]
            )
            
            days_admitted = st.slider(
                "Days Admitted",
                min_value=1,
                max_value=15,
                value=5
            )
        
        within_waiting_period = st.checkbox("Within waiting period?")

# Simulation Engine
def run_simulation(params, scenario):
    """Core simulation logic"""
    total_bill = scenario['estimated_bill']
    
    # Step 1: Apply Room Rent Cap
    room_cost_per_day = {
        "General (3000/day)": 3000,
        "Private (8000/day)": 8000,
        "ICU (15000/day)": 15000
    }[scenario['room_type']]
    
    room_cap_applied = False
    if room_cost_per_day > params['room_rent_cap']:
        reduction_factor = params['room_rent_cap'] / room_cost_per_day
        total_bill = total_bill * reduction_factor
        room_cap_applied = True
    
    # Step 2: Apply Sublimit for Surgery
    sublimit_applied = False
    if scenario['hospitalization_type'] == "Major Surgery":
        eligible_amount = min(total_bill, params['sublimit_surgery'])
        if total_bill > params['sublimit_surgery']:
            sublimit_applied = True
    else:
        eligible_amount = total_bill
    
    # Step 3: Apply Waiting Period
    if scenario['within_waiting_period']:
        payout = 0
        waiting_period_active = True
    else:
        payout = eligible_amount
        waiting_period_active = False
    
    # Step 4: Apply Co-pay
    payout = payout * (1 - params['co_pay_percent'] / 100)
    
    # Step 5: Apply Sum Insured Cap
    sum_insured_cap_applied = False
    if payout > params['sum_insured']:
        payout = params['sum_insured']
        sum_insured_cap_applied = True
    
    # Step 6: Calculate Out-of-Pocket
    out_of_pocket = scenario['estimated_bill'] - payout
    
    return {
        'total_bill': scenario['estimated_bill'],
        'payout': payout,
        'out_of_pocket': out_of_pocket,
        'room_cap_applied': room_cap_applied,
        'sublimit_applied': sublimit_applied,
        'waiting_period_active': waiting_period_active,
        'sum_insured_cap_applied': sum_insured_cap_applied
    }

# Risk Scoring Logic
def calculate_risk_score(results, params):
    """Calculate risk score (0-100)"""
    score = 100
    
    # Subtract points based on risk factors
    if results['waiting_period_active']:
        score -= 30
    
    if results['room_cap_applied']:
        score -= 20
    
    if results['sublimit_applied']:
        score -= 15
    
    if params['co_pay_percent'] > 20:
        score -= 20
    
    coverage_ratio = results['payout'] / results['total_bill']
    if coverage_ratio < 0.5:
        score -= 15
    
    # Clamp between 0-100
    score = max(0, min(100, score))
    
    # Determine risk label
    if score >= 80:
        risk_label = "Low Financial Risk"
        risk_class = "risk-low"
    elif score >= 50:
        risk_label = "Moderate Risk"
        risk_class = "risk-moderate"
    else:
        risk_label = "High Financial Exposure"
        risk_class = "risk-high"
    
    return score, risk_label, risk_class

# Dashboard Output
if st.session_state.simulation_run and st.session_state.policy_params:
    # Get scenario inputs
    scenario = {
        'hospitalization_type': hospitalization_type,
        'estimated_bill': estimated_bill,
        'room_type': room_type,
        'days_admitted': days_admitted,
        'within_waiting_period': within_waiting_period
    }
    
    # Run simulation
    results = run_simulation(st.session_state.policy_params, scenario)
    risk_score, risk_label, risk_class = calculate_risk_score(results, st.session_state.policy_params)
    
    st.markdown("### 📊 Simulation Results")
    
    # Metric Cards
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h4>Total Bill</h4>
            <h2>₹{results['total_bill']:,}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h4>Insurance Payout</h4>
            <h2>₹{results['payout']:,}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card" style="border-left-color: #dc3545;">
            <h4>Your Out-of-Pocket</h4>
            <h2 style="color: #dc3545;">₹{results['out_of_pocket']:,}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Donut Chart
        fig_donut = go.Figure(data=[go.Pie(
            labels=['Covered', 'Uncovered'],
            values=[results['payout'], results['out_of_pocket']],
            hole=0.6,
            marker_colors=['#28a745', '#dc3545']
        )])
        fig_donut.update_layout(
            title="Coverage Breakdown",
            font=dict(size=14),
            showlegend=True,
            height=300
        )
        st.plotly_chart(fig_donut, use_container_width=True)
    
    with col2:
        # Bar Chart
        fig_bar = go.Figure(data=[
            go.Bar(name='Insurer Pays', x=['Payment Distribution'], y=[results['payout']], marker_color='#28a745'),
            go.Bar(name='You Pay', x=['Payment Distribution'], y=[results['out_of_pocket']], marker_color='#dc3545')
        ])
        fig_bar.update_layout(
            title="Payment Distribution",
            barmode='stack',
            height=300,
            showlegend=True
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    
    # Risk Gauge
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        fig_gauge = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = risk_score,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Financial Risk Score"},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "#667eea"},
                'steps': [
                    {'range': [0, 50], 'color': "#dc3545"},
                    {'range': [50, 80], 'color': "#ffc107"},
                    {'range': [80, 100], 'color': "#28a745"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        fig_gauge.update_layout(height=300)
        st.plotly_chart(fig_gauge, use_container_width=True)
    
    # Alert Cards
    st.markdown("### ⚠️ Risk Factors")
    
    alert_factors = []
    if results['waiting_period_active']:
        alert_factors.append("Waiting period active - No coverage")
    if results['room_cap_applied']:
        alert_factors.append("Room rent cap applied - Reduced coverage")
    if results['sublimit_applied']:
        alert_factors.append("Surgery sublimit reached - Limited coverage")
    if results['out_of_pocket'] > results['total_bill'] * 0.5:
        alert_factors.append("High out-of-pocket expense (>50% of bill)")
    
    if alert_factors:
        for factor in alert_factors:
            st.markdown(f"""
            <div class="alert-card alert-danger">
                <strong>⚠️ {factor}</strong>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="alert-card alert-success">
            <strong>✅ No major risk factors detected</strong>
        </div>
        """, unsafe_allow_html=True)
    
    # Risk Score Display
    st.markdown(f"""
    <div style="text-align: center; margin: 20px 0;">
        <h3>Risk Assessment: <span class="{risk_class}">{risk_label}</span></h3>
        <h2 class="{risk_class}">{risk_score}/100</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Bottom Insight Section
    triggered_factors = []
    if results['waiting_period_active']:
        triggered_factors.append("waiting period restrictions")
    if results['room_cap_applied']:
        triggered_factors.append("room rent cap")
    if results['sublimit_applied']:
        triggered_factors.append("surgery sublimit")
    if st.session_state.policy_params['co_pay_percent'] > 0:
        triggered_factors.append(f"co-pay of {st.session_state.policy_params['co_pay_percent']}%")
    
    factors_text = ", ".join(triggered_factors) if triggered_factors else "policy terms"
    
    st.markdown(f"""
    <div class="insight-box">
        <h3>💡 Financial Insight</h3>
        <p style="font-size: 1.1rem; margin-top: 15px;">
        If a ₹{results['total_bill']:,} hospitalization occurs, you may pay 
        <strong>₹{results['out_of_pocket']:,}</strong> from your pocket due to {factors_text}.
        </p>
        <p style="margin-top: 10px;">
        Your coverage ratio is <strong>{(results['payout']/results['total_bill']*100):.1f}%</strong> 
        of the total bill.
        </p>
    </div>
    """, unsafe_allow_html=True)

else:
    if not st.session_state.policy_params:
        st.markdown("""
        <div style="text-align: center; padding: 50px;">
            <h3>📋 Please upload your insurance policy to begin</h3>
            <p>Upload a PDF file in the sidebar to extract policy parameters and run simulations.</p>
        </div>
        """, unsafe_allow_html=True)
