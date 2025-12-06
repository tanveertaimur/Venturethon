import streamlit as st
import pandas as pd
import time
import random
import json
import plotly.express as px
from openai import OpenAI
from streamlit_option_menu import option_menu
from datetime import datetime

# ==========================================
# 1. CONFIGURATION & PREMIUM CSS
# ==========================================
st.set_page_config(page_title="CollabPK", page_icon="🟢", layout="wide")

# 🔑 YOUR GROQ API KEY
client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key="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"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; color: #111827; }
    .stApp { background-color: #F9FAFB; }
    
    /* CARDS */
    .st-card { background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 12px; padding: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); transition: 0.3s; }
    .st-card:hover { transform: translateY(-2px); box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1); border-color: #10B981; }
    
    /* BUTTONS */
    .stButton>button { background: linear-gradient(135deg, #10B981 0%, #059669 100%); color: white; border: none; padding: 12px 20px; border-radius: 8px; font-weight: 600; width: 100%; transition: 0.2s; }
    .stButton>button:hover { background: linear-gradient(135deg, #059669 0%, #047857 100%); box-shadow: 0 6px 10px rgba(16, 185, 129, 0.3); }
    
    h1, h2, h3 { color: #111827; font-weight: 800; letter-spacing: -0.5px; }
    
    /* KEEP HEADER VISIBLE FOR SLICER */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* STATUS BADGES */
    .badge-pending { background: #FEF3C7; color: #92400E; padding: 4px 10px; border-radius: 12px; font-size: 12px; font-weight: bold; }
    .badge-approved { background: #D1FAE5; color: #065F46; padding: 4px 10px; border-radius: 12px; font-size: 12px; font-weight: bold; }
    .badge-rejected { background: #FEE2E2; color: #991B1B; padding: 4px 10px; border-radius: 12px; font-size: 12px; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. SESSION STATE
# ==========================================
if 'campaigns' not in st.session_state: st.session_state.campaigns = []
if 'messages' not in st.session_state: st.session_state.messages = [] 
if 'submissions' not in st.session_state: st.session_state.submissions = [] 
if 'transactions' not in st.session_state: st.session_state.transactions = [] 
if 'brand_balance' not in st.session_state: st.session_state.brand_balance = 200000
if 'inf_balance' not in st.session_state: st.session_state.inf_balance = 15000

# ==========================================
# 3. HELPER FUNCTIONS
# ==========================================
@st.cache_data
def load_influencers():
    try: return pd.read_csv("influencers.csv")
    except: return pd.DataFrame()

df_inf = load_influencers()

def get_ai_matches(brief_text, influencers_df):
    try:
        candidates = influencers_df[['ID', 'Handle', 'Niche', 'Engagement', 'Rate']].head(60).to_dict(orient='records')
        prompt = f"""Act as a Marketing Manager. CAMPAIGN: "{brief_text}". CANDIDATES: {json.dumps(candidates)}. TASK: Pick 3 best. OUTPUT: JSON {{ "ids": [1, 2, 3] }}"""
        response = client.chat.completions.create(model="llama3-70b-8192", messages=[{"role": "user", "content": prompt}], temperature=0.3, response_format={"type": "json_object"})
        match_ids = json.loads(response.choices[0].message.content)['ids']
        return influencers_df[influencers_df['ID'].isin(match_ids)]
    except: return influencers_df.sample(min(3, len(influencers_df)))

def simulate_ai_verification(file_type):
    time.sleep(2.0) 
    success = random.choice([True, True, True, False]) 
    if "video" in file_type.lower() or "mp4" in file_type.lower():
        if success: return { "type": "Video", "status": "Verified", "score": random.randint(90, 98), "details": { "Frame Rate": "✅ 60 FPS", "Audio": "✅ Clear", "Bitrate": "✅ High", "Safety": "✅ Safe" }, "summary": "High-Quality Video" }
        else: return { "type": "Video", "status": "Flagged", "score": random.randint(45, 60), "details": { "Frame Rate": "⚠️ Low FPS", "Audio": "❌ Noisy", "Bitrate": "⚠️ Pixelated", "Safety": "⚠️ Review" }, "summary": "Issues Detected" }
    else:
        if success: return { "type": "Photo", "status": "Verified", "score": random.randint(92, 99), "details": { "Resolution": "✅ 4K", "Lighting": "✅ Balanced", "Focus": "✅ Sharp", "Metadata": "✅ Original" }, "summary": "High-Res Photo" }
        else: return { "type": "Photo", "status": "Flagged", "score": random.randint(40, 65), "details": { "Resolution": "⚠️ Low DPI", "Lighting": "⚠️ Dark", "Focus": "❌ Blurry", "Metadata": "⚠️ Edited" }, "summary": "Low Quality" }

# ==========================================
# 4. MAIN APP LAYOUT
# ==========================================
sidebar_role = st.sidebar.selectbox("VIEW AS", ["Brand Manager", "Influencer"])

# ------------------------------------------------------------------
# VIEW: BRAND MANAGER
# ------------------------------------------------------------------
if sidebar_role == "Brand Manager":
    with st.sidebar:
        selected = option_menu("Menu", ["Dashboard", "New Campaign", "Approvals", "Wallet"], 
                             icons=["grid-fill", "plus-square-fill", "patch-check-fill", "wallet-fill"], 
                             menu_icon="cast", styles={"nav-link-selected": {"background-color": "#10B981"}})

    if selected == "Dashboard":
        st.markdown("<h1>Brand Overview</h1>", unsafe_allow_html=True)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Spent", f"Rs. {st.session_state.brand_balance:,}", "-12%")
        c2.metric("Reach", "2.4M", "+8%")
        c3.metric("ROI", "4.2x", "+0.5")
        c4.metric("Active Deals", "3")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        # --- CHART 1: CAMPAIGN PERFORMANCE (SPEND VS REVENUE) ---
        with col1:
            st.markdown("<div class='st-card'><h3>Campaign Performance</h3>", unsafe_allow_html=True)
            perf_data = pd.DataFrame({
                'Campaign': ['Summer Launch', 'Eid Sale', 'Winter Expo', 'Summer Launch', 'Eid Sale', 'Winter Expo'],
                'Type': ['Spend', 'Spend', 'Spend', 'Revenue', 'Revenue', 'Revenue'],
                'Amount': [20000, 35000, 28000, 50000, 95000, 60000]
            })
            # Grouped Bar Chart for Financial Performance
            fig_perf = px.bar(perf_data, x='Campaign', y='Amount', color='Type', barmode='group',
                              color_discrete_map={'Spend': '#E5E7EB', 'Revenue': '#10B981'})
            st.plotly_chart(fig_perf, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        # --- CHART 2: POST ENGAGEMENT (CLEAN TITLE) ---
        with col2:
            st.markdown("<div class='st-card'><h3>Post Engagement Trends</h3>", unsafe_allow_html=True)
            engage_data = pd.DataFrame({
                'Date': ['Day 1', 'Day 2', 'Day 3', 'Day 4', 'Day 5'],
                'Engagement Rate (%)': [2.5, 3.8, 4.2, 5.1, 4.9]
            })
            fig_eng = px.line(engage_data, x='Date', y='Engagement Rate (%)', markers=True, 
                              line_shape='spline', color_discrete_sequence=['#10B981'])
            fig_eng.update_layout(yaxis_range=[0, 6])
            st.plotly_chart(fig_eng, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

    elif selected == "New Campaign":
        st.markdown("<h1>Start Campaign</h1>", unsafe_allow_html=True)
        with st.container():
            st.markdown("<div class='st-card'>", unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            with c1:
                name = st.text_input("Campaign Title", "Summer Lawn Launch")
                budget = st.number_input("Budget (PKR)", value=50000)
                niche = st.selectbox("Target Niche (AI will optimize)", ["Fashion", "Beauty", "Food", "Tech", "Fitness", "Travel", "Gaming", "Education", "Business", "Comedy"])
                age_target = st.selectbox("Target Audience Age", ["Gen-Z (18-24)", "Millennials (25-40)", "Gen-X (40+)", "All Ages"])
            with c2:
                gender = st.selectbox("Influencer Gender", ["Female", "Male", "Any"])
                platform = st.selectbox("Platform", ["Instagram", "TikTok", "YouTube", "LinkedIn"])
                
                content_options = []
                if platform == "Instagram": content_options = ["Instagram Reel", "Instagram Story", "Instagram Post"]
                elif platform == "TikTok": content_options = ["TikTok Video"]
                elif platform == "YouTube": content_options = ["YouTube Video", "YouTube Short"]
                else: content_options = ["Video"]
                
                ctype = st.selectbox("Content Format", content_options)

            desc = st.text_area("Creative Brief", "Highlight the fabric quality and use code SUMMER20.")
            
            if st.button("Generate AI Matches"):
                filtered = df_inf.copy()
                if gender != "Any": filtered = filtered[filtered['Gender'] == gender]
                if platform != "All Platforms": filtered = filtered[filtered['Platform'] == platform]
                filtered = filtered[filtered['Niche'] == niche]
                
                if not filtered.empty:
                    matches = get_ai_matches(f"{name} - {desc}", filtered)
                    if matches.empty: matches = filtered.head(3)

                    st.success(f"AI Found {len(matches)} Matches based on '{name}'")
                    cols = st.columns(len(matches))
                    for idx, (i, row) in enumerate(matches.iterrows()):
                        with cols[idx]:
                            st.markdown(f"""
                            <div style='background:white; border:1px solid #ddd; border-radius:10px; padding:15px; text-align:center;'>
                                <img src='{row['Image']}' style='width:60px; height:60px; border-radius:50%; object-fit:cover; margin-bottom:10px;'>
                                <h4 style='margin:0;'>{row['Handle']}</h4>
                                <p style='color:gray; font-size:12px; margin:5px 0;'>{row['Niche']}</p>
                                <span class='badge-score'>Auth Score: {row['Authenticity']}</span>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            if st.button("Send Offer", key=f"inv_{row['ID']}"):
                                msg = { "id": random.randint(1000,9999), "from": "Brand", "to": row['Handle'],
                                        "campaign": name, "rate": row['Rate'], "type": ctype, "desc": desc, "status": "pending" }
                                st.session_state.messages.append(msg)
                                st.toast(f"Offer sent to {row['Handle']}")
                else: st.warning("No matches found.")
            st.markdown("</div>", unsafe_allow_html=True)

    elif selected == "Approvals":
        st.markdown("<h1>Approvals</h1>", unsafe_allow_html=True)
        pending = [s for s in st.session_state.submissions if s['status'] == 'Pending']
        
        if pending:
            for sub in pending:
                with st.expander(f"📝 Review: {sub['campaign']} by {sub['influencer']}", expanded=True):
                    c1, c2 = st.columns([1, 2])
                    with c1: 
                        if sub['file_type'] and ('video' in sub['file_type'] or 'mp4' in sub['file_type']):
                            if sub.get('file_data'): st.video(sub['file_data'])
                            else: st.info("Preview Unavailable")
                        else:
                            if sub.get('file_data'): st.image(sub['file_data'], caption="Upload", use_container_width=True)
                            else: st.image("https://source.unsplash.com/random/800x800?content", caption="Preview")
                            
                    with c2:
                        report = sub['ai_report']
                        st.markdown(f"""
                        <div style='background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 10px; padding: 20px;'>
                            <h3 style='color: #0F172A; margin-top: 0;'>🤖 AI {report['type']} Analysis</h3>
                            <div style='display:flex; align-items:center; gap:10px; margin-bottom:15px;'>
                                <span style='font-size:24px; font-weight:bold; color:#10B981;'>{report['score']}%</span>
                                <span style='background:#DCFCE7; color:#166534; padding:4px 8px; border-radius:4px; font-weight:bold; font-size:12px;'>{report['summary']}</span>
                            </div>
                            <div style='display:grid; grid-template-columns: 1fr 1fr; gap:10px;'>
                        """, unsafe_allow_html=True)
                        cols = st.columns(2)
                        keys = list(report['details'].keys())
                        values = list(report['details'].values())
                        for i in range(len(keys)):
                            st.markdown(f"<div style='background:white; padding:10px; border-radius:6px; border-left:3px solid #10B981; margin-bottom:5px;'><b>{keys[i]}:</b> {values[i]}</div>", unsafe_allow_html=True)
                        st.markdown("</div></div><br>", unsafe_allow_html=True)
                        
                        b1, b2 = st.columns(2)
                        if b1.button("✅ Approve & Pay", key=f"pay_{sub['id']}"):
                            sub['status'] = 'Approved'
                            st.session_state.brand_balance -= sub['rate']
                            st.session_state.inf_balance += sub['rate']
                            for t in st.session_state.transactions:
                                if t['camp'] == sub['campaign'] and t['status'] == 'Escrow':
                                    t['status'] = 'Paid'
                                    t['date'] = datetime.now().strftime("%Y-%m-%d")
                            st.balloons()
                            st.success("Payment Released!")
                            st.rerun()
                        if b2.button("❌ Reject", key=f"rej_{sub['id']}"):
                            sub['status'] = 'Rejected'
                            st.error("Sent back for re-upload.")
                            st.rerun()
        else: st.info("No content pending approval.")

    elif selected == "Wallet":
        st.markdown("<h1>Finance</h1>", unsafe_allow_html=True)
        st.markdown(f"<div class='st-card'><h2>Available Balance: Rs. {st.session_state.brand_balance:,}</h2></div>", unsafe_allow_html=True)
        st.markdown("<br><h3>Transaction Ledger</h3>", unsafe_allow_html=True)
        if st.session_state.transactions:
            for t in st.session_state.transactions:
                status_color = "#D1FAE5" if t['status'] == 'Paid' else "#FEF3C7"
                status_text = "#065F46" if t['status'] == 'Paid' else "#92400E"
                st.markdown(f"""
                <div class='st-card' style='padding: 15px; margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center;'>
                    <div><span style='color:gray; font-size:12px;'>{t['date']}</span><h4 style='margin:0;'>{t['camp']}</h4></div>
                    <div style='text-align:right;'><span style='background:{status_color}; color:{status_text}; padding: 4px 12px; border-radius: 20px; font-weight: bold; font-size: 12px;'>{t['status']}</span><h4 style='margin:5px 0 0 0;'>Rs. {t['amount']:,}</h4></div>
                </div>
                """, unsafe_allow_html=True)
        else: st.info("No transactions yet.")

# ------------------------------------------------------------------
# VIEW: INFLUENCER
# ------------------------------------------------------------------
else:
    with st.sidebar:
        selected = option_menu("Creator", ["Dashboard", "Jobs", "Wallet"], 
                             icons=["grid", "briefcase", "credit-card"], 
                             menu_icon="person", styles={"nav-link-selected": {"background-color": "#10B981"}})

    if selected == "Dashboard":
        st.markdown("<h1>Creator Dashboard</h1>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        c1.metric("Wallet", f"Rs. {st.session_state.inf_balance:,}")
        c2.metric("Rating", "4.9 ⭐")
        st.markdown("<h3>📩 Recent Invites</h3>", unsafe_allow_html=True)
        offers = [m for m in st.session_state.messages if m['to'] == "@ayesha_styles" and m['status'] == 'pending']
        if offers:
            for o in offers:
                st.markdown(f"<div class='st-card'><b>{o['campaign']}</b><br>Rs. {o['rate']}</div>", unsafe_allow_html=True)
                if st.button("Accept", key=f"acc_{o['id']}"):
                    o['status'] = 'accepted'
                    st.session_state.transactions.append({ "date": datetime.now().strftime("%Y-%m-%d"), "camp": o['campaign'], "amount": o['rate'], "status": "Escrow" })
                    st.toast("Accepted! Money in Escrow.")
                    st.rerun()
        else: st.caption("No new invites.")

    elif selected == "Jobs":
        st.markdown("<h1>Active Jobs</h1>", unsafe_allow_html=True)
        active_jobs = [m for m in st.session_state.messages if m['to'] == "@ayesha_styles" and m['status'] == 'accepted']
        if active_jobs:
            job = st.selectbox("Select Job", [j['campaign'] for j in active_jobs])
            selected_job = next(j for j in active_jobs if j['campaign'] == job)
            existing_sub = next((s for s in st.session_state.submissions if s['campaign'] == job), None)
            st.markdown(f"<div class='st-card'><b>Brief:</b> {selected_job['desc']}</div>", unsafe_allow_html=True)
            if existing_sub:
                if existing_sub['status'] == 'Pending': st.warning("⏳ Content Submitted. Waiting for Brand Approval.")
                elif existing_sub['status'] == 'Approved': st.success("✅ Brand Approved! Payment Received.")
            else:
                uploaded = st.file_uploader("Upload Content (Video/Photo)", type=['png', 'jpg', 'jpeg', 'mp4', 'mov'])
                if uploaded and st.button("🚀 Run AI Analysis"):
                    with st.spinner("🔍 AI is scanning content quality..."):
                        file_type = uploaded.type
                        report = simulate_ai_verification(file_type)
                        if report['status'] == "Verified":
                            st.success(f"✅ AI Verified: {report['type']} meets all standards!")
                            st.json(report['details'])
                            st.session_state.submissions.append({
                                "id": random.randint(100,999), "campaign": job, "influencer": "@ayesha_styles",
                                "type": selected_job['type'], "rate": selected_job['rate'], 
                                "status": "Pending", "ai_report": report, "file_data": uploaded, "file_type": file_type
                            })
                            st.rerun()
                        else:
                            st.error("❌ Issues Found. Re-upload.")
                            st.json(report['details'])
        else: st.info("No active jobs.")

    elif selected == "Wallet":
        st.markdown("<h1>Wallet</h1>", unsafe_allow_html=True)
        locked = sum([t['amount'] for t in st.session_state.transactions if t['status'] == 'Escrow'])
        c1, c2 = st.columns(2)
        with c1: st.markdown(f"<div class='st-card'><h3>Available</h3><h2>Rs. {st.session_state.inf_balance:,}</h2></div>", unsafe_allow_html=True)
        with c2: st.markdown(f"<div class='st-card' style='border-color:#F59E0B;'><h3>🔒 Escrow</h3><h2>Rs. {locked:,}</h2></div>", unsafe_allow_html=True)
        st.markdown("<h3>History</h3>", unsafe_allow_html=True)
        if st.session_state.transactions:
            df_tx = pd.DataFrame(st.session_state.transactions)
            st.dataframe(df_tx, use_container_width=True)