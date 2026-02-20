import streamlit as st
import requests
import plotly.graph_objects as go
import pandas as pd
from io import BytesIO

# Configure page
st.set_page_config(
    page_title="XIRI ASK",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enterprise CSS
st.markdown("""
<style>

/* ========== GLOBAL ========== */
.stApp {
    background-color: #F4F7FA;
    color: #111827;
}

/* Ensure base text is dark */
html, body, p, span, div, label {
    color: #111827;
}

/* ========== HEADER ========== */
.main-header {
    background-color: #0B1F3A;
    color: #FFFFFF;
    padding: 1.5rem 2rem;
    margin: -2rem -2rem 2rem -2rem;
}

.main-header * {
    color: #FFFFFF !important;
}

/* ========== SIDEBAR ========== */
section[data-testid="stSidebar"] {
    background-color: #0B1F3A;
}

section[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

/* Sidebar buttons */
section[data-testid="stSidebar"] .stButton > button {
    background-color: transparent !important;
    color: #FFFFFF !important;
    border: none !important;
    text-align: left !important;
}

section[data-testid="stSidebar"] .stButton > button:hover {
    background-color: rgba(255,255,255,0.08) !important;
}

/* ========== CARDS ========== */
.metric-card {
    background: #FFFFFF;
    padding: 1.5rem;
    border-radius: 12px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.06);
    border: 1px solid #E5E7EB;
    text-align: center;
}

.metric-label {
    font-size: 0.75rem;
    text-transform: uppercase;
    color: #6B7280;
    font-weight: 600;
    margin-bottom: 0.5rem;
}

.metric-value {
    font-size: 2rem;
    font-weight: 700;
    margin: 0;
}

.metric-value.green { color: #16A34A; }
.metric-value.red { color: #DC2626; }
.metric-value.navy { color: #0B1F3A; }

/* ========== SECTIONS ========== */
.section-container {
    background: #FFFFFF;
    border-radius: 12px;
    padding: 2rem;
    margin-bottom: 2rem;
    border: 1px solid #E5E7EB;
}

/* ========== TABLES ========== */
table {
    color: #111827 !important;
}

thead tr {
    background-color: #F9FAFB;
}

tbody tr:nth-child(even) {
    background-color: #F9FAFB;
}

/* ========== BADGES ========== */
.badge {
    display: inline-block;
    padding: 0.4rem 0.8rem;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 600;
    color: #FFFFFF;
}

.badge-success { background-color: #16A34A; }
.badge-warning { background-color: #F59E0B; }
.badge-danger { background-color: #DC2626; }

/* ========== BUTTONS ========== */
.stButton > button {
    background-color: #00B3A4 !important;
    color: #FFFFFF !important;
    border-radius: 8px !important;
    border: none !important;
    padding: 0.6rem 1.2rem !important;
    font-weight: 600 !important;
}

.stButton > button:hover {
    background-color: #009E90 !important;
}

/* ========== FILE UPLOADER ========== */
section[data-testid="stFileUploader"] {
    border: 2px dashed #CBD5E1;
    padding: 1.5rem;
    border-radius: 8px;
    background-color: #FFFFFF;
}

/* ========== ALERT BOXES ========== */
.risk-factor {
    background-color: #FEF2F2;
    border-left: 4px solid #DC2626;
    padding: 1rem;
    border-radius: 6px;
    color: #7F1D1D;
}

.coverage-item {
    background-color: #F0FDF4;
    border-left: 4px solid #16A34A;
    padding: 1rem;
    border-radius: 6px;
    color: #065F46;
}

</style>
""", unsafe_allow_html=True)

# API endpoint
API_BASE = "http://localhost:8000"

# Initialize session state
if 'policy_id' not in st.session_state:
    st.session_state.policy_id = None
if 'policy_data' not in st.session_state:
    st.session_state.policy_data = None
if 'analysis_done' not in st.session_state:
    st.session_state.analysis_done = False
if 'current_page' not in st.session_state:
    st.session_state.current_page = "upload"

# Enterprise Header
st.markdown("""
<div class="main-header">
    <div>
        <div class="header-title">XIRI ASK</div>
        <div class="header-subtitle">Explainable Insurance Risk Intelligence</div>
    </div>
</div>
""", unsafe_allow_html=True)

# Sidebar Navigation
with st.sidebar:
    st.markdown('<div style="height: 2rem;"></div>', unsafe_allow_html=True)
    
    if st.button("Upload Policy", key="nav_upload", 
                help="Upload and process insurance policy documents",
                use_container_width=True):
        st.session_state.current_page = "upload"
    
    if st.button("Financial Exposure", key="nav_exposure",
                help="Analyze financial liability and out-of-pocket costs",
                use_container_width=True):
        st.session_state.current_page = "exposure"
    
    if st.button("Coverage Intelligence", key="nav_intelligence",
                help="View detailed policy coverage and exclusions",
                use_container_width=True):
        st.session_state.current_page = "intelligence"
    
    if st.button("Risk Score", key="nav_risk",
                help="Assess overall insurance risk profile",
                use_container_width=True):
        st.session_state.current_page = "risk"

# Insurance Type Selection
col1, col2, col3, col4 = st.columns(4)
with col1:
    insurance_type = st.selectbox(
        "Insurance Type",
        ["Health Insurance", "Life Insurance", "Car Insurance", "Home Insurance"],
        index=0
    )

# Page Content
if st.session_state.current_page == "upload":
    with st.container():
        st.markdown('<div class="section-container">', unsafe_allow_html=True)
        st.markdown("### Upload Insurance Policy")
        uploaded_file = st.file_uploader("Choose a PDF file", type=['pdf'])
        
        if uploaded_file is not None:
            if st.button("Process Policy"):
                with st.spinner("Processing policy..."):
                    files = {"file": uploaded_file.getvalue()}
                    response = requests.post(f"{API_BASE}/upload", files=files)
                    
                    if response.status_code == 200:
                        result = response.json()
                        if result["status"] == "success":
                            st.session_state.policy_id = result["policy_id"]
                            st.session_state.policy_data = result["policy_data"]
                            st.success("Policy processed successfully!")
                            st.json(result["policy_data"])
        st.markdown('</div>', unsafe_allow_html=True)

elif st.session_state.current_page == "exposure":
    with st.container():
        st.markdown('<div class="section-container">', unsafe_allow_html=True)
        st.markdown("### Financial Exposure Analysis")
        
        if not st.session_state.policy_id:
            st.warning("Please upload a policy first")
        else:
            if st.button("Run Analysis"):
                with st.spinner("Analyzing financial exposure..."):
                    response = requests.get(f"{API_BASE}/analyze", params={"policy_id": st.session_state.policy_id})
                    
                    if response.status_code == 200:
                        result = response.json()
                        if result["status"] == "success":
                            liability = result['liability']
                            
                            # Financial Metrics
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.markdown(f"""
                                <div class="metric-card">
                                    <div class="metric-label">Expected Bill</div>
                                    <div class="metric-value navy">₹{liability['total_bill']:,}</div>
                                </div>
                                """, unsafe_allow_html=True)
                            
                            with col2:
                                st.markdown(f"""
                                <div class="metric-card">
                                    <div class="metric-label">Insurance Pays</div>
                                    <div class="metric-value green">₹{liability['insurance_payment']:,}</div>
                                </div>
                                """, unsafe_allow_html=True)
                            
                            with col3:
                                st.markdown(f"""
                                <div class="metric-card">
                                    <div class="metric-label">You Pay</div>
                                    <div class="metric-value red">₹{liability['user_payment']:,}</div>
                                </div>
                                """, unsafe_allow_html=True)
                            
                            # Breakdown
                            st.markdown("#### Payment Breakdown")
                            for reason in liability['reasons']:
                                st.markdown(f'<div class="risk-factor">{reason}</div>', unsafe_allow_html=True)
                            
                            # Chart
                            fig = go.Figure(data=[
                                go.Bar(name='Insurance', x=['Payment'], y=[liability['insurance_payment']], marker_color='#16A34A'),
                                go.Bar(name='You Pay', x=['Payment'], y=[liability['user_payment']], marker_color='#DC2626')
                            ])
                            fig.update_layout(barmode='stack', title="Payment Distribution")
                            st.plotly_chart(fig, use_container_width=True)
                            
                            st.session_state.analysis_done = True
                            st.session_state.last_result = result
        st.markdown('</div>', unsafe_allow_html=True)

elif st.session_state.current_page == "intelligence":
    with st.container():
        st.markdown('<div class="section-container">', unsafe_allow_html=True)
        st.markdown("### Coverage Intelligence")
        
        if not st.session_state.policy_data:
            st.warning("Please upload a policy first")
        else:
            policy = st.session_state.policy_data
            
            # Policy Table
            st.markdown("#### Policy Details")
            coverage_data = {
                "Field": ["Sum Insured", "Waiting Period", "Co-pay %", "Room Rent Limit", "Coverage Years", "Premium Cost"],
                "Value": [
                    f"₹{policy['sum_insured']:,}",
                    f"{policy['waiting_period_months']} months",
                    f"{policy['copay_percent']}%",
                    f"₹{policy['room_rent_limit']:,}/day" if policy['room_rent_limit'] > 0 else "No limit",
                    f"{policy['coverage_years']} years",
                    f"₹{policy['premium_cost']:,}" if policy['premium_cost'] > 0 else "Not specified"
                ]
            }
            
            df = pd.DataFrame(coverage_data)
            st.table(df)
            
            # Exclusions
            if policy['exclusions']:
                st.markdown("#### Exclusions")
                for exclusion in policy['exclusions']:
                    st.markdown(f'<div class="risk-factor">⚠️ {exclusion}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="coverage-item">No specific exclusions found</div>', unsafe_allow_html=True)
            
            # Sub-limits
            if policy['sublimits']:
                st.markdown("#### Coverage Limits")
                for category, limit in policy['sublimits'].items():
                    st.markdown(f'<div class="coverage-item">{category}: ₹{limit:,}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

elif st.session_state.current_page == "risk":
    with st.container():
        st.markdown('<div class="section-container">', unsafe_allow_html=True)
        st.markdown("### Risk Assessment")
        
        if not st.session_state.analysis_done:
            st.warning("Please run financial exposure analysis first")
        else:
            result = st.session_state.last_result
            risk = result['risk']
            
            # Risk Gauge
            fig = go.Figure(go.Indicator(
                mode = "gauge+number+delta",
                value = risk['risk_score'],
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Risk Score"},
                gauge = {
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "#00B3A4"},
                    'steps': [
                        {'range': [0, 40], 'color': "#16A34A"},
                        {'range': [40, 70], 'color': "#F59E0B"},
                        {'range': [70, 100], 'color': "#DC2626"}
                    ],
                    'threshold': {
                        'line': {'color': "#0B1F3A", 'width': 4},
                        'thickness': 0.75,
                        'value': 80
                    }
                }
            ))
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
            
            # Risk Category
            if risk['risk_score'] < 40:
                risk_category = "Low Risk"
                risk_class = "badge-success"
            elif risk['risk_score'] < 70:
                risk_category = "Medium Risk"
                risk_class = "badge-warning"
            else:
                risk_category = "High Risk"
                risk_class = "badge-danger"
            
            st.markdown(f'<div class="badge {risk_class}" style="font-size: 1rem; padding: 0.5rem 1rem;">{risk_category}</div>', unsafe_allow_html=True)
            
            # Risk Factors
            st.markdown("#### Key Risk Factors")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Low Risk", f"{risk['low_risk']}%")
            with col2:
                st.metric("Medium Risk", f"{risk['medium_risk']}%")
            with col3:
                st.metric("High Risk", f"{risk['high_risk']}%")
            
            # Risk Chart
            fig_pie = go.Figure(data=[go.Pie(
                labels=['Low Risk', 'Medium Risk', 'High Risk'],
                values=[risk['low_risk'], risk['medium_risk'], risk['high_risk']],
                marker_colors=['#16A34A', '#F59E0B', '#DC2626']
            )])
            fig_pie.update_layout(title="Risk Probability Distribution")
            st.plotly_chart(fig_pie, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)