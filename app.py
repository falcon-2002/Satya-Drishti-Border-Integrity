import streamlit as st
import pandas as pd
import plotly.express as px
import glob
import numpy as np
import os
import re

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Satya-Drishti | Border Integrity Monitor",
    page_icon="🇮🇳",
    layout="wide"
)

# --- 2. CSS STYLING ---
st.markdown("""
    <style>
    .main {background-color: #f8f9fa;}
    .stMetric {background-color: #ffffff; padding: 15px; border-radius: 5px; box-shadow: 1px 1px 3px rgba(0,0,0,0.1);}
    h1 {color: #1a237e;}
    </style>
    """, unsafe_allow_html=True)

# --- 3. INTELLIGENT DATA LOADING ENGINE ---
@st.cache_data
def load_and_merge_data():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # --- STRICT CLEANING FUNCTION ---
    def clean_name(name):
        if pd.isna(name) or str(name).lower() in ['nan', 'null', 'none', 'unknown', '']:
            return "Unknown"
        name = str(name).strip()
        clean_text = re.sub(r'[^a-zA-Z\s]', '', name)
        if len(clean_text) < 3: return "Unknown"
        return clean_text.title()

    # --- THE TYPO KILLER LOGIC ---
    def normalize_state(name):
        clean_text = str(name).lower()
        if 'bengal' in clean_text or 'bangal' in clean_text or 'bengli' in clean_text: return 'West Bengal'
        if 'odisha' in clean_text or 'orissa' in clean_text: return 'Odisha'
        if 'dadra' in clean_text: return 'Dadra and Nagar Haveli'
        if 'andaman' in clean_text: return 'Andaman and Nicobar Islands'
        if 'jammu' in clean_text: return 'Jammu and Kashmir'
        if 'delhi' in clean_text or 'nct' in clean_text: return 'Delhi'
        if 'puducherry' in clean_text or 'pondicherry' in clean_text: return 'Puducherry'
        if 'chhat' in clean_text and 'garh' in clean_text: return 'Chhattisgarh'
        if 'uttar' in clean_text and ('anchal' in clean_text or 'khand' in clean_text): return 'Uttarakhand'
        return clean_name(name)

    def load_files_from_folder(folder_name, file_pattern):
        path_sub = os.path.join(script_dir, folder_name, "*.csv")
        path_root = os.path.join(script_dir, file_pattern)
        files = glob.glob(path_sub)
        if not files: files = glob.glob(path_root)
        if not files: return pd.DataFrame()
        
        df_list = []
        for f in files:
            try:
                temp_df = pd.read_csv(f)
                temp_df.columns = temp_df.columns.str.strip().str.lower()
                df_list.append(temp_df)
            except: pass
        return pd.concat(df_list, ignore_index=True) if df_list else pd.DataFrame()

    # Load 3 Streams
    df_enrol = load_files_from_folder('api_data_aadhar_enrolment', 'api_data_aadhar_enrolment_*.csv')
    df_demo = load_files_from_folder('api_data_aadhar_demographic', 'api_data_aadhar_demographic_*.csv')
    df_bio = load_files_from_folder('api_data_aadhar_biometric', 'api_data_aadhar_biometric_*.csv')

    if df_enrol.empty or df_demo.empty:
        st.error("CRITICAL: Data missing.")
        st.stop()

    # --- APPLY CLEANING ---
    for df in [df_enrol, df_demo, df_bio]:
        if not df.empty and 'state' in df.columns:
            df['state'] = df['state'].apply(normalize_state)
            df['district'] = df['district'].apply(clean_name)
            df.drop(df[df['state'] == "Unknown"].index, inplace=True)
            df.drop(df[df['district'] == "Unknown"].index, inplace=True)

    # 1. Process Enrolment
    enrol_grp = df_enrol.groupby(['state', 'district']).agg({
        'age_0_5': 'sum', 'age_5_17': 'sum', 'age_18_greater': 'sum'
    }).reset_index()
    enrol_grp['Total_New'] = enrol_grp['age_0_5'] + enrol_grp['age_5_17'] + enrol_grp['age_18_greater']
    enrol_grp['Adult_Ratio'] = np.where(enrol_grp['Total_New'] > 0, 
                                      enrol_grp['age_18_greater'] / enrol_grp['Total_New'], 0)

    # 2. Process Demographic
    demo_grp = df_demo.groupby(['state', 'district'])['demo_age_17_'].sum().reset_index()
    demo_grp.rename(columns={'demo_age_17_': 'Migration_Volume'}, inplace=True)

    # 3. Process Biometric
    if not df_bio.empty and 'bio_age_17_' in df_bio.columns:
        bio_grp = df_bio.groupby(['state', 'district'])['bio_age_17_'].sum().reset_index()
        bio_grp.rename(columns={'bio_age_17_': 'Biometric_Check_Volume'}, inplace=True)
    else:
        bio_grp = pd.DataFrame({'state': [], 'district': [], 'Biometric_Check_Volume': []})

    # 4. MERGE
    merged = pd.merge(enrol_grp, demo_grp, on=['state', 'district'], how='inner')
    if not bio_grp.empty:
        merged = pd.merge(merged, bio_grp, on=['state', 'district'], how='left')
        merged['Biometric_Check_Volume'] = merged['Biometric_Check_Volume'].fillna(0)
    else:
        merged['Biometric_Check_Volume'] = 0
    
    return merged

# Run Loader
try:
    df = load_and_merge_data()
except Exception as e:
    st.error(f"Data Processing Error: {e}")
    st.stop()

# --- 4. SIDEBAR FILTERS ---
st.sidebar.title("Satya-Drishti Controls")
if 'state' in df.columns:
    unique_states = sorted([x for x in df['state'].unique() if x != "Unknown"])
    state_list = ["All"] + unique_states
    selected_state = st.sidebar.selectbox("Select State", state_list)
    
    if selected_state != "All":
        filtered_df = df[df['state'] == selected_state]
    else:
        filtered_df = df
else:
    st.error("Column 'state' not found.")
    st.stop()

# --- 5. MAIN DASHBOARD ---
st.title("Satya-Drishti: Border Integrity & Anomaly Monitor")
st.markdown("### AI-Driven Detection of 'Ghost' Enrolments and Illegal Migration Vectors")

# Metrics
c1, c2, c3 = st.columns(3)
c1.metric("Total Districts Monitored", len(filtered_df))
risk_count = len(filtered_df[filtered_df['Adult_Ratio'] > 0.4])
c2.metric("High Risk Zones Detected", risk_count, delta="Action Required", delta_color="inverse")

total_mig = filtered_df['Migration_Volume'].sum()
if total_mig > 1000000: mig_str = f"{total_mig/1000000:.2f}M"
elif total_mig > 1000: mig_str = f"{total_mig/1000:.1f}K"
else: mig_str = str(total_mig)
c3.metric("Total Migration Events", mig_str)

# CHART 1: Scatter
st.subheader("1. Anomaly Matrix: Migration vs. Adult Enrolment Spikes")
fig_scatter = px.scatter(
    filtered_df,
    x='Migration_Volume',
    y='Adult_Ratio',
    color='Biometric_Check_Volume',
    size='Total_New',
    hover_data=['district', 'state'],
    color_continuous_scale='RdBu_r',
    labels={'Adult_Ratio': 'Risk Score (New Adult %)', 'Migration_Volume': 'Migration Velocity'}
)
fig_scatter.add_hline(y=0.4, line_dash="dash", line_color="red", annotation_text="Critical Risk Threshold")
st.plotly_chart(fig_scatter, width=1500)

# CHART 2: Priority Watchlist
st.subheader("2. Priority Watchlist: Top High-Risk Districts")
top_risky = filtered_df.sort_values(by='Adult_Ratio', ascending=False)
top_risky = top_risky[top_risky['state'] != "Unknown"]
top_risky = top_risky[top_risky['district'] != "Unknown"]
top_risky = top_risky.head(10)

fig_bar = px.bar(
    top_risky,
    x='Adult_Ratio',
    y='district',
    color='state',
    orientation='h',
    title="Districts requiring Immediate Field Verification"
)
st.plotly_chart(fig_bar, width=1500)

# --- NEW CHART 3: DEMOGRAPHIC COMPOSITION ---
st.subheader("3. Demographic Breakdown: Who is Enrolling?")
st.markdown("This chart analyzes the *Age Composition* of new enrolments. **Red bars (18+)** indicate non-birth enrolments.")

# Prepare Data for Stacked Chart
# If 'All' states selected -> Group by State. If 'One' state -> Group by District.
if selected_state == "All":
    group_col = 'state'
    chart_title = "Age Composition by Top States (Total Volume)"
else:
    group_col = 'district'
    chart_title = f"Age Composition in {selected_state} Districts"

# Aggregate the raw counts
age_data = filtered_df.groupby(group_col)[['age_0_5', 'age_5_17', 'age_18_greater']].sum().reset_index()
# Sort by total volume to show biggest players first
age_data['Total'] = age_data['age_0_5'] + age_data['age_5_17'] + age_data['age_18_greater']
age_data = age_data.sort_values('Total', ascending=False).head(15) # Top 15 to keep it clean

# Melt for Stacked Bar
age_melted = age_data.melt(id_vars=[group_col, 'Total'], 
                          value_vars=['age_0_5', 'age_5_17', 'age_18_greater'],
                          var_name='Age Group', value_name='Enrolment Count')

# Rename for clarity
age_melted['Age Group'] = age_melted['Age Group'].replace({
    'age_0_5': 'Infants (0-5)',
    'age_5_17': 'Children (5-17)',
    'age_18_greater': 'Adults (18+)'
})

# Generate Chart
fig_stack = px.bar(
    age_melted, 
    x=group_col, 
    y='Enrolment Count', 
    color='Age Group',
    title=chart_title,
    color_discrete_map={
        'Infants (0-5)': '#00CC96',   # Green (Safe)
        'Children (5-17)': '#636EFA', # Blue (School)
        'Adults (18+)': '#EF553B'     # Red (Risk)
    }
)
st.plotly_chart(fig_stack, width=1500)

# --- 6. RAW DATA ---
with st.expander("View Raw Anomaly Data"):
    st.dataframe(filtered_df.sort_values(by='Adult_Ratio', ascending=False))