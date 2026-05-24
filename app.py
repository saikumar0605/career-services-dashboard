import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter
import os

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Career Services Market Insights",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- INJECT PREMIUM CSS CUSTOM STYLES ---
# We style only the custom elements (cards, header) to keep text visible on their light/white backgrounds,
# while leaving Streamlit's native sidebar and input widgets to inherit the active theme (light or dark).
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');
        
        /* Apply Outfit font globally */
        html, body, [class*="css"], .stMarkdown {
            font-family: 'Outfit', sans-serif;
        }
        
        /* Premium Gradient Header */
        .header-container {
            background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
            padding: 2.5rem;
            border-radius: 16px;
            margin-bottom: 2rem;
            box-shadow: 0 10px 25px rgba(15, 23, 42, 0.15);
            border-left: 6px solid #3b82f6;
        }
        
        /* Ensure all text inside the header remains white in any theme */
        .header-container * {
            color: white !important;
        }
        
        .header-title {
            font-size: 2.8rem;
            font-weight: 700;
            margin: 0;
            letter-spacing: -0.5px;
        }
        
        .header-subtitle {
            font-size: 1.2rem;
            font-weight: 300;
            opacity: 0.9;
            margin-top: 0.5rem;
        }
        
        /* Premium Custom Cards (Force light background with dark text) */
        .premium-card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 16px;
            padding: 1.5rem;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.03);
            margin-bottom: 1.5rem;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        
        /* Ensure text inside white custom cards stays dark slate */
        .premium-card, .premium-card * {
            color: #0f172a !important; 
        }
        
        .premium-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.06);
        }
        
        .premium-card-title {
            font-size: 1.3rem;
            font-weight: 700;
            color: #1e3a8a !important;
            margin-bottom: 1.25rem;
            border-left: 4px solid #3b82f6;
            padding-left: 0.75rem;
            line-height: 1.2;
        }
        
        /* Metric Card styling (Force light background with dark text) */
        .metric-card-custom {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 16px;
            padding: 1.5rem;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.02);
            text-align: center;
            margin-bottom: 1rem;
            border-top: 4px solid #3b82f6;
        }
        
        /* Ensure text inside metric card remains dark slate */
        .metric-card-custom, .metric-card-custom * {
            color: #0f172a !important;
        }
        
        .metric-label-custom {
            font-size: 0.85rem;
            color: #64748b !important;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            font-weight: 600;
        }
        
        .metric-value-custom {
            font-size: 2.2rem;
            color: #0f172a !important;
            font-weight: 700;
            margin-top: 0.25rem;
        }
        
        /* Job Box Styling */
        .job-box {
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 1rem;
            margin-bottom: 0.75rem;
            transition: border-color 0.2s;
        }
        
        .job-box, .job-box * {
            color: #0f172a !important;
        }
        
        .job-box:hover {
            border-color: #3b82f6;
        }
        
        .job-title-text {
            font-weight: 700;
            color: #1e3a8a !important;
            font-size: 1.05rem;
        }
        
        .job-sub-text {
            font-weight: 500;
            color: #334155 !important;
            font-size: 0.9rem;
            margin-top: 0.25rem;
        }
        
        .job-meta-text {
            color: #64748b !important;
            font-size: 0.82rem;
            margin-top: 0.25rem;
        }
        
        /* Interview round container */
        .round-header {
            background: #f1f5f9;
            font-weight: 700;
            font-size: 0.95rem;
            padding: 0.5rem 1rem;
            border-radius: 8px;
            margin-top: 1rem;
            margin-bottom: 0.5rem;
            border-left: 4px solid #3b82f6;
        }
        
        .round-header, .round-header * {
            color: #1e293b !important;
        }
        
        /* Custom alert */
        .active-alert {
            background-color: #eff6ff;
            border: 1px solid #bfdbfe;
            border-radius: 12px;
            padding: 1rem;
            margin-bottom: 1rem;
            font-size: 0.9rem;
        }
        
        .active-alert, .active-alert * {
            color: #1e40af !important;
        }
    </style>
""", unsafe_allow_html=True)

# --- LOAD DATA ---
@st.cache_data
def load_data(jobs_mtime, interviews_mtime):
    jobs_path = "data/cleaned_jobs.csv"
    interviews_path = "data/cleaned_interviews.csv"
    
    if not os.path.exists(jobs_path) or not os.path.exists(interviews_path):
        st.error("Error: Cleaned data files not found in 'data/' directory. Please run clean_data.py first.")
        st.stop()
        
    df_j = pd.read_csv(jobs_path)
    df_i = pd.read_csv(interviews_path)
    
    # Fill NaN for clean display
    df_j['Mandatory Skills'] = df_j['Mandatory Skills'].fillna('--')
    df_j['PW Segment'] = df_j['PW Segment'].fillna('Not Specified')
    df_j['Location'] = df_j['Location'].fillna('Unspecified')
    df_j['Mode of Interview'] = df_j['Mode of Interview'].fillna('Virtual')
    
    # Clean the category column: Replace NaN with 'Other' and strip '--'
    df_j['Job Category'] = df_j['Job Category'].fillna('Other').replace('--', 'Other')
    
    return df_j, df_i

jobs_csv_path = "data/cleaned_jobs.csv"
interviews_csv_path = "data/cleaned_interviews.csv"
df_jobs, df_interviews = load_data(
    os.path.getmtime(jobs_csv_path) if os.path.exists(jobs_csv_path) else 0,
    os.path.getmtime(interviews_csv_path) if os.path.exists(interviews_csv_path) else 0
)


# --- HEADER SECTION ---
st.markdown("""
    <div class="header-container">
        <h1 class="header-title">📊 Career Services Market Insights</h1>
        <p class="header-subtitle">Analyze real hiring demand, salaries, and interview patterns to advise and prepare candidates.</p>
    </div>
""", unsafe_allow_html=True)

# --- SIDEBAR FILTERS ---
st.sidebar.markdown("### 🔍 Dashboard Filters")

# Filter: Job Type
job_types = sorted(df_jobs['Job Type'].dropna().unique().tolist())
selected_job_types = st.sidebar.multiselect("Select Job Type", job_types, default=job_types)

# Filter: Job Category (remove the placeholder '--' if it slipped past, and filter empty strings)
categories = sorted(df_jobs['Job Category'].dropna().unique().tolist())
categories = [c for c in categories if c.strip() != '--' and c.strip() != '']
selected_categories = st.sidebar.multiselect("Select Job Category", categories, default=categories)

# Filter: Mode of Interview
modes = sorted(df_jobs['Mode of Interview'].dropna().unique().tolist())
selected_modes = st.sidebar.multiselect("Select Mode of Interview", modes, default=modes)

# Filter: Experience Slider
min_exp_limit = float(df_jobs['Min_Exp'].min()) if df_jobs['Min_Exp'].notnull().any() else 0.0
max_exp_limit = float(df_jobs['Max_Exp'].max()) if df_jobs['Max_Exp'].notnull().any() else 10.0

if min_exp_limit == max_exp_limit:
    max_exp_limit = min_exp_limit + 1.0


exp_range = st.sidebar.slider(
    "Select Experience Range (Years)",
    min_value=min_exp_limit,
    max_value=max_exp_limit,
    value=(min_exp_limit, max_exp_limit),
    step=0.5
)

# Apply filters to Jobs DataFrame
df_jobs_filtered = df_jobs[
    (df_jobs['Job Type'].isin(selected_job_types)) &
    (df_jobs['Job Category'].isin(selected_categories)) &
    (df_jobs['Mode of Interview'].isin(selected_modes))
]

# Experience filter (handle NaNs gracefully by displaying them if no range slider match constraint, or filter strictly)
if df_jobs_filtered['Min_Exp'].notnull().any():
    df_jobs_filtered = df_jobs_filtered[
        ((df_jobs_filtered['Min_Exp'] >= exp_range[0]) & (df_jobs_filtered['Min_Exp'] <= exp_range[1])) |
        (df_jobs_filtered['Min_Exp'].isnull())
    ]

# Reset filters button
if st.sidebar.button("🔄 Reset All Filters"):
    st.rerun()

# --- TABS CREATION ---
tab1, tab2, tab3 = st.tabs([
    "📈 Skill Demand Analyzer", 
    "💰 Salary & Exp Insights", 
    "🏢 Interview Prep Guide"
])

# ==========================================
# TAB 1: SKILL DEMAND ANALYZER
# ==========================================
with tab1:
    # KPI metrics row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
            <div class="metric-card-custom" style="border-top-color: #3b82f6;">
                <div class="metric-label-custom">Total JDs Analyzed</div>
                <div class="metric-value-custom">{len(df_jobs_filtered)}</div>
            </div>
        """, unsafe_allow_html=True)
    with col2:
        unique_companies = df_jobs_filtered['Company Name'].nunique()
        st.markdown(f"""
            <div class="metric-card-custom" style="border-top-color: #10b981;">
                <div class="metric-label-custom">Hiring Companies</div>
                <div class="metric-value-custom">{unique_companies}</div>
            </div>
        """, unsafe_allow_html=True)
    with col3:
        # Calculate unique skills
        all_skills = []
        for s_list in df_jobs_filtered['Mandatory Skills'].dropna():
            if s_list != '--' and s_list.strip() != "":
                skills = [s.strip() for s in s_list.split(',') if s.strip()]
                all_skills.extend(skills)
        unique_skills_count = len(set([s.lower() for s in all_skills]))
        st.markdown(f"""
            <div class="metric-card-custom" style="border-top-color: #f59e0b;">
                <div class="metric-label-custom">Unique Skills Demanded</div>
                <div class="metric-value-custom">{unique_skills_count}</div>
            </div>
        """, unsafe_allow_html=True)
    with col4:
        top_cat = df_jobs_filtered['Job Category'].value_counts().index[0] if len(df_jobs_filtered) > 0 else "N/A"
        st.markdown(f"""
            <div class="metric-card-custom" style="border-top-color: #ec4899;">
                <div class="metric-label-custom">Top Hiring Sector</div>
                <div class="metric-value-custom" style="font-size: 1.25rem; margin-top: 0.8rem; line-height: 1.2;">{top_cat}</div>
            </div>
        """, unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Layout: Top Skills Chart on Left, Skill Search & Details on Right
    left_col, right_col = st.columns([3, 2])
    
    with left_col:
        st.markdown("""
            <div class="premium-card">
                <div class="premium-card-title">🔥 Most Demanded Skills in the Market</div>
            </div>
        """, unsafe_allow_html=True)
        
        # Skill Counts Calculation
        skill_counts = Counter(all_skills)
        df_skills = pd.DataFrame(skill_counts.items(), columns=['Skill', 'Frequency']).sort_values(by='Frequency', ascending=False)
        
        if len(df_skills) > 0:
            fig_skills = px.bar(
                df_skills.head(20),
                x='Frequency',
                y='Skill',
                orientation='h',
                color='Frequency',
                color_continuous_scale='Blues',
                labels={'Frequency': 'Number of JDs', 'Skill': 'Skill Name'},
                text='Frequency'
            )
            fig_skills.update_layout(
                yaxis={'categoryorder': 'total ascending'},
                height=500,
                # INCREASE LEFT MARGIN (l=160) to prevent long skill names from being truncated!
                margin=dict(l=160, r=30, t=20, b=40),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(family='Outfit, sans-serif', color='#64748b') # Neutral gray text matches both dark and light
            )
            st.plotly_chart(fig_skills, use_container_width=True)
        else:
            st.info("No skill data available for the selected filters.")

    with right_col:
        st.markdown("""
            <div class="premium-card">
                <div class="premium-card-title">🔍 Skill Market Analysis & Matching Jobs</div>
            </div>
        """, unsafe_allow_html=True)
        
        # Skill dropdown selection
        unique_skills_sorted = sorted(list(set(all_skills)), key=lambda s: s.lower())
        if unique_skills_sorted:
            selected_skill = st.selectbox("Select a Skill to Inspect:", unique_skills_sorted)
            
            # Find jobs requiring selected skill
            jobs_with_skill = df_jobs_filtered[
                df_jobs_filtered['Mandatory Skills'].str.lower().str.contains(selected_skill.lower(), na=False)
            ]
            
            total_skill_jobs = len(jobs_with_skill)
            avg_skill_exp = jobs_with_skill['Min_Exp'].mean()
            avg_skill_lpa = jobs_with_skill['Min_LPA'].mean()
            
            sc1, sc2, sc3 = st.columns(3)
            with sc1:
                st.metric("Total Jobs", total_skill_jobs)
            with sc2:
                st.metric("Avg Min Exp", f"{avg_skill_exp:.1f} Yrs" if pd.notnull(avg_skill_exp) else "Fresher")
            with sc3:
                st.metric("Avg Starting Salary", f"{avg_skill_lpa:.1f} LPA" if pd.notnull(avg_skill_lpa) else "Unspecified")
                
            st.markdown(f"**Active positions requiring `{selected_skill}`:**")
            if total_skill_jobs > 0:
                # Render list of matching jobs
                for _, row in jobs_with_skill.head(5).iterrows():
                    ctc_display = f"{row['Min_LPA']} - {row['Max_LPA']} LPA" if pd.notnull(row['Min_LPA']) else "Stipend Only"
                    st.markdown(f"""
                        <div class="job-box">
                            <div class="job-title-text">{row['Job Title']}</div>
                            <div class="job-sub-text">🏢 {row['Company Name']} | 📍 {row['Location']}</div>
                            <div class="job-meta-text">
                                💼 Exp: {row['Minimum Experience']} - {row['Maximum Experience']} | 💰 {ctc_display}
                            </div>
                            <div style="margin-top: 0.5rem;">
                                <a href="{row['Job Description PDF Link']}" target="_blank" style="font-size: 0.8rem; text-decoration: none; color: #3b82f6; font-weight: 700;">📄 View Official JD PDF ↗</a>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
                if total_skill_jobs > 5:
                    st.caption(f"*Showing top 5 detailed cards out of {total_skill_jobs} jobs.*")
                    with st.expander(f"📋 View All {total_skill_jobs} Matching Jobs"):
                        st.dataframe(
                            jobs_with_skill[['Company Name', 'Job Title', 'Minimum Experience', 'Maximum Experience', 'Minimum CTC', 'Maximum CTC', 'Location']],
                            column_config={
                                "Company Name": "Company",
                                "Job Title": "Job Title",
                                "Minimum Experience": "Min Exp",
                                "Maximum Experience": "Max Exp",
                                "Minimum CTC": "Min CTC",
                                "Maximum CTC": "Max CTC",
                                "Location": "Location"
                            },
                            hide_index=True,
                            use_container_width=True
                        )

            else:
                st.info("No active jobs require this skill under selected filters.")
        else:
            st.info("No skills available to inspect.")


# ==========================================
# TAB 2: SALARY & EXP INSIGHTS
# ==========================================
with tab2:
    # Filter Jobs with CTC data
    df_ctc = df_jobs_filtered[df_jobs_filtered['Min_LPA'].notnull()]
    
    col_kpi1, col_kpi2, col_kpi3 = st.columns(3)
    with col_kpi1:
        max_ctc = df_ctc['Max_LPA'].max() if len(df_ctc) > 0 else 0.0
        st.markdown(f"""
            <div class="metric-card-custom" style="border-top-color: #10b981;">
                <div class="metric-label-custom">Highest Offered Salary</div>
                <div class="metric-value-custom" style="color: #10b981 !important;">{max_ctc:.1f} LPA</div>
            </div>
        """, unsafe_allow_html=True)
    with col_kpi2:
        avg_ctc = df_ctc['Min_LPA'].mean() if len(df_ctc) > 0 else 0.0
        st.markdown(f"""
            <div class="metric-card-custom" style="border-top-color: #3b82f6;">
                <div class="metric-label-custom">Average Starting Salary</div>
                <div class="metric-value-custom" style="color: #3b82f6 !important;">{avg_ctc:.1f} LPA</div>
            </div>
        """, unsafe_allow_html=True)
    with col_kpi3:
        # Internships
        df_interns = df_jobs_filtered[
            (df_jobs_filtered['Job Type'].str.contains("Internship", na=False)) &
            (df_jobs_filtered['Min_Stipend'].notnull())
        ]
        avg_stipend = df_interns['Min_Stipend'].mean() if len(df_interns) > 0 else 0.0
        st.markdown(f"""
            <div class="metric-card-custom" style="border-top-color: #f59e0b;">
                <div class="metric-label-custom">Average Intern Stipend</div>
                <div class="metric-value-custom" style="color: #f59e0b !important;">{avg_stipend:,.0f} /mo</div>
            </div>
        """, unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Plots
    plot_col1, plot_col2 = st.columns(2)
    
    with plot_col1:
        st.markdown("""
            <div class="premium-card">
                <div class="premium-card-title">📈 Salary vs. Experience Correlation</div>
            </div>
        """, unsafe_allow_html=True)
        
        if len(df_ctc) > 0:
            fig_scatter = px.scatter(
                df_ctc,
                x='Min_Exp',
                y='Min_LPA',
                size='No of Position',
                color='Job Category',
                hover_data=['Company Name', 'Job Title', 'Location', 'Job Type'],
                labels={'Min_Exp': 'Minimum Experience (Years)', 'Min_LPA': 'Starting Salary (LPA)'},
                size_max=30
            )
            fig_scatter.update_layout(
                height=450,
                margin=dict(l=60, r=30, t=20, b=50),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(family='Outfit, sans-serif', color='#64748b'),
                grid=dict(columns=1, rows=1)
            )
            st.plotly_chart(fig_scatter, use_container_width=True)
        else:
            st.info("No salary details are available for selected filters.")
            
    with plot_col2:
        st.markdown("""
            <div class="premium-card">
                <div class="premium-card-title">📦 Salary Distribution across Job Sectors</div>
            </div>
        """, unsafe_allow_html=True)
        
        if len(df_ctc) > 0:
            # Let's keep categories with at least 1 entry
            counts = df_ctc['Job Category'].value_counts()
            keep_cats = counts[counts >= 1].index
            df_ctc_box = df_ctc[df_ctc['Job Category'].isin(keep_cats)]
            
            fig_box = px.box(
                df_ctc_box,
                x='Job Category',
                y='Min_LPA',
                color='Job Category',
                labels={'Job Category': 'Job Category', 'Min_LPA': 'Starting Salary (LPA)'}
            )
            fig_box.update_layout(
                height=450,
                showlegend=False,
                xaxis={'tickangle': 45},
                # INCREASE BOTTOM MARGIN (b=150) to prevent angled axis labels from being clipped!
                margin=dict(l=60, r=20, t=20, b=150),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(family='Outfit, sans-serif', color='#64748b')
            )
            st.plotly_chart(fig_box, use_container_width=True)
        else:
            st.info("No salary details available for selected filters.")

    # High Paying Tables
    st.markdown("<br>", unsafe_allow_html=True)
    table_col1, table_col2 = st.columns(2)
    
    with table_col1:
        st.markdown("""
            <div class="premium-card">
                <div class="premium-card-title">🏆 Premium Job Roles (>= 6 LPA)</div>
            </div>
        """, unsafe_allow_html=True)
        premium_jobs = df_ctc[df_ctc['Min_LPA'] >= 6.0].sort_values(by='Min_LPA', ascending=False)
        if len(premium_jobs) > 0:
            st.dataframe(
                premium_jobs[['Company Name', 'Job Title', 'Min_Exp', 'Min_LPA', 'Location', 'Job Type']],
                column_config={
                    "Company Name": "Company",
                    "Job Title": "Job Title",
                    "Min_Exp": "Min Exp (Yrs)",
                    "Min_LPA": "Salary (LPA)",
                    "Location": "Location",
                    "Job Type": "Job Type"
                },
                hide_index=True,
                use_container_width=True
            )
        else:
            st.info("No premium jobs meet this CTC threshold.")
            
    with table_col2:
        st.markdown("""
            <div class="premium-card">
                <div class="premium-card-title">⭐ Top-Paying Internships (>= 15k/mo Stipend)</div>
            </div>
        """, unsafe_allow_html=True)
        premium_internships = df_interns[df_interns['Min_Stipend'] >= 15000].sort_values(by='Min_Stipend', ascending=False)
        if len(premium_internships) > 0:
            st.dataframe(
                premium_internships[['Company Name', 'Job Title', 'Min_Exp', 'Min_Stipend', 'Location']],
                column_config={
                    "Company Name": "Company",
                    "Job Title": "Job Title",
                    "Min_Exp": "Min Exp (Yrs)",
                    "Min_Stipend": "Stipend (Monthly)",
                    "Location": "Location"
                },
                hide_index=True,
                use_container_width=True
            )
        else:
            st.info("No internships meet this stipend threshold.")


# ==========================================
# TAB 3: INTERVIEW PREP GUIDE
# ==========================================
with tab3:
    st.markdown("""
        <div class="premium-card">
            <div class="premium-card-title">📖 Interview Prep & Question Bank</div>
            <p style="color: #64748b; font-size: 0.95rem; margin-top: -0.5rem;">
                Browse historical interview logs, round configurations, and questions asked at major companies.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Filter interview data
    search_q = st.text_input("🔍 Search Company or Role in Interview logs:", "")
    
    df_int_filtered = df_interviews.copy()
    if search_q:
        df_int_filtered = df_int_filtered[
            (df_int_filtered['Organisation'].str.lower().str.contains(search_q.lower(), na=False)) |
            (df_int_filtered['Role'].str.lower().str.contains(search_q.lower(), na=False))
        ]
        
    org_list = sorted(df_int_filtered['Organisation'].dropna().unique().tolist())
    
    if org_list:
        selected_org = st.selectbox("Select Company to View Interview Questions:", org_list)
        
        # Get details of selected company interviews
        org_interviews = df_int_filtered[df_int_filtered['Organisation'] == selected_org]
        
        for idx, row in org_interviews.iterrows():
            # Setup columns for role/domain
            st.markdown(f"""
                <div style="background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%); padding: 1.2rem; border-radius: 12px 12px 0 0; margin-top: 1rem; box-shadow: 0 4px 6px rgba(0,0,0,0.02);">
                    <span style="font-size: 1.25rem; font-weight: 700; color: white !important;">💼 {row['Role']}</span>
                    <span style="float: right; font-weight: 600; background: rgba(255,255,255,0.2); padding: 0.25rem 0.75rem; border-radius: 9999px; font-size: 0.8rem; color: white !important;">
                        Domain: {row['Domain']}
                    </span>
                </div>
            """, unsafe_allow_html=True)
            
            # Sub-container for rounds
            st.markdown("""
                <div style="background: #ffffff; border: 1px solid #e2e8f0; border-radius: 0 0 12px 12px; padding: 1.5rem; margin-bottom: 2rem; box-shadow: 0 4px 12px rgba(0,0,0,0.02);">
            """, unsafe_allow_html=True)
            
            # --- LINK TO ACTIVE JOBS IN SHEET 1 ---
            comp_norm = row['Company_Normalized']
            matching_jds = df_jobs[df_jobs['Company_Normalized'] == comp_norm]
            if len(matching_jds) > 0:
                st.markdown(f"""
                    <div class="active-alert">
                        <strong>🔔 Active Openings Available:</strong> We currently have {len(matching_jds)} active job descriptions listed for this company! Review them below:
                    </div>
                """, unsafe_allow_html=True)
                for _, jd in matching_jds.iterrows():
                    st.markdown(f"""
                        <div style="margin-left: 1rem; margin-bottom: 0.5rem; font-size: 0.9rem;">
                            👉 <strong>{jd['Job Title']}</strong> (Exp: {jd['Minimum Experience']} - {jd['Maximum Experience']} | 📍 {jd['Location']}) - 
                            <a href="{jd['Job Description PDF Link']}" target="_blank" style="text-decoration: none; color: #3b82f6; font-weight: 700;">View official JD PDF ↗</a>
                        </div>
                    """, unsafe_allow_html=True)
                st.markdown("<hr style='margin: 1.5rem 0; border: 0; border-top: 1px solid #e2e8f0;'>", unsafe_allow_html=True)
            
            # Display Rounds
            r1_q = str(row['Round1_Questions']).strip()
            r2_q = str(row['Round2_Questions']).strip()
            r3_q = str(row['Round3_Questions']).strip()
            r4_q = str(row['Round4_Questions']).strip()
            
            if r1_q and r1_q != 'nan':
                st.markdown("""<div class="round-header">Round 1 Questions</div>""", unsafe_allow_html=True)
                for q in r1_q.split('\n'):
                    st.markdown(f"<div style='margin-left: 1rem; font-size: 0.92rem; color: #334155 !important; margin-bottom: 0.4rem;'>• {q}</div>", unsafe_allow_html=True)
                    
            if r2_q and r2_q != 'nan':
                st.markdown("""<div class="round-header" style="border-left-color: #10b981;">Round 2 Questions</div>""", unsafe_allow_html=True)
                for q in r2_q.split('\n'):
                    st.markdown(f"<div style='margin-left: 1rem; font-size: 0.92rem; color: #334155 !important; margin-bottom: 0.4rem;'>• {q}</div>", unsafe_allow_html=True)
                    
            if r3_q and r3_q != 'nan':
                st.markdown("""<div class="round-header" style="border-left-color: #f59e0b;">Round 3 Questions</div>""", unsafe_allow_html=True)
                for q in r3_q.split('\n'):
                    st.markdown(f"<div style='margin-left: 1rem; font-size: 0.92rem; color: #334155 !important; margin-bottom: 0.4rem;'>• {q}</div>", unsafe_allow_html=True)
                    
            if r4_q and r4_q != 'nan':
                st.markdown("""<div class="round-header" style="border-left-color: #ec4899;">Round 4 / HR Questions</div>""", unsafe_allow_html=True)
                for q in r4_q.split('\n'):
                    st.markdown(f"<div style='margin-left: 1rem; font-size: 0.92rem; color: #334155 !important; margin-bottom: 0.4rem;'>• {q}</div>", unsafe_allow_html=True)
                    
            if not (r1_q or r2_q or r3_q or r4_q):
                st.info("No questions listed for this interview session.")
                
            st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.info("No interview records match your search query.")
