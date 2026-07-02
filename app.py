import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

# ── Page config ──────────────────────────────────────
st.set_page_config(page_title="Job Market Analyzer", layout="wide")

# ── DB Connection ─────────────────────────────────────
@st.cache_resource
def get_connection():
    return sqlite3.connect('job_market.db', check_same_thread=False)

conn = get_connection()

# ── Sidebar Filters ───────────────────────────────────
st.sidebar.title("Filters")

work_types = pd.read_sql("SELECT DISTINCT work_type FROM jobs", conn)['work_type'].tolist()
selected_work_type = st.sidebar.multiselect("Work Type", work_types, default=work_types)

levels = pd.read_sql("SELECT DISTINCT level FROM jobs", conn)['level'].tolist()
selected_level = st.sidebar.multiselect("Experience Level", levels, default=levels)

# ── Main Title ────────────────────────────────────────
st.title("📊 Job Market Analyzer")
st.markdown("Explore salary trends, job demand, and engagement across domains and locations.")

# ── Chart 1: Avg Salary by Job Domain ─────────────────
st.subheader("💰 Average Salary by Job Domain")

q1 = pd.read_sql(f"""
    SELECT job_domain, ROUND(AVG(compensation), 0) AS avg_salary, COUNT(*) AS num_postings
    FROM jobs
    WHERE compensation > 0
    AND work_type IN ({','.join(['?']*len(selected_work_type))})
    AND level IN ({','.join(['?']*len(selected_level))})
    GROUP BY job_domain
    ORDER BY avg_salary DESC
""", conn, params=selected_work_type + selected_level)

fig1 = px.bar(q1, x='avg_salary', y='job_domain', orientation='h',
              color='avg_salary', color_continuous_scale='Blues',
              hover_data=['num_postings'],
              labels={'avg_salary': 'Avg Salary ($)', 'job_domain': 'Domain'})
fig1.update_layout(yaxis={'categoryorder': 'total ascending'}, height=600)
st.plotly_chart(fig1, use_container_width=True)

# ── Chart 2: Avg Salary by State ──────────────────────
st.subheader("🗺️ Average Salary by State")

q2 = pd.read_sql("""
    SELECT state, ROUND(AVG(compensation), 0) AS avg_salary, COUNT(*) AS num_postings
    FROM jobs
    WHERE compensation > 0 AND state != 'Not Specified'
    GROUP BY state
    ORDER BY avg_salary DESC
    LIMIT 15
""", conn)

fig2 = px.bar(q2, x='state', y='avg_salary', color='avg_salary',
              color_continuous_scale='Teal',
              hover_data=['num_postings'],
              labels={'avg_salary': 'Avg Salary ($)', 'state': 'State'})
st.plotly_chart(fig2, use_container_width=True)

# ── Chart 3: Job Postings by Work Type ────────────────
st.subheader("📋 Job Postings by Work Type & Level")

q3 = pd.read_sql("""
    SELECT work_type, level, COUNT(*) AS num_postings
    FROM jobs
    GROUP BY work_type, level
    ORDER BY num_postings DESC
""", conn)

fig3 = px.sunburst(q3, path=['work_type', 'level'], values='num_postings',
                   color='num_postings', color_continuous_scale='RdBu')
st.plotly_chart(fig3, use_container_width=True)

# ── Chart 4: Engagement by Domain ─────────────────────
st.subheader("👀 Avg Views vs Applies by Domain")

q4 = pd.read_sql("""
    SELECT j.job_domain,
           ROUND(AVG(e.views), 1) AS avg_views,
           ROUND(AVG(e.applies), 1) AS avg_applies
    FROM jobs j
    JOIN engagement e ON j.job_id = e.job_id
    GROUP BY j.job_domain
    ORDER BY avg_views DESC
""", conn)

fig4 = px.bar(q4, x=['avg_views', 'avg_applies'], y='job_domain',
              orientation='h', barmode='group',
              labels={'value': 'Count', 'job_domain': 'Domain', 'variable': 'Metric'},
              color_discrete_map={'avg_views': '#3498db', 'avg_applies': '#e74c3c'},
              height=600)
fig4.update_layout(yaxis={'categoryorder': 'total ascending'})
st.plotly_chart(fig4, use_container_width=True)

# ── Phase 6: Skill Extraction ─────────────────────────
st.subheader("🛠️ Most In-Demand Skills (from Job Descriptions)")

skills = ['Python', 'SQL', 'Excel', 'Power BI', 'Tableau', 'R',
          'Machine Learning', 'AWS', 'Azure', 'Java', 'JavaScript',
          'Communication', 'Leadership', 'Project Management', 'Git']

desc_df = pd.read_sql("SELECT description FROM descriptions WHERE description IS NOT NULL", conn)

skill_counts = {}
for skill in skills:
    count = desc_df['description'].str.contains(skill, case=False, na=False).sum()
    skill_counts[skill] = count

skill_df = pd.DataFrame(list(skill_counts.items()), columns=['Skill', 'Mentions'])
skill_df = skill_df.sort_values('Mentions', ascending=False)

fig5 = px.bar(skill_df, x='Mentions', y='Skill', orientation='h',
              color='Mentions', color_continuous_scale='Oranges',
              labels={'Mentions': 'Job Postings Mentioning Skill', 'Skill': ''})
fig5.update_layout(yaxis={'categoryorder': 'total ascending'}, height=500)
st.plotly_chart(fig5, use_container_width=True)

# ── Skill Gap: Your skills vs market ──────────────────
st.subheader("📌 Your Skill Gap vs Market Demand")

your_skills = ['Python', 'SQL', 'Git', 'Machine Learning', 'JavaScript']

skill_df['You Have It'] = skill_df['Skill'].isin(your_skills)

fig6 = px.bar(skill_df, x='Mentions', y='Skill', orientation='h',
              color='You Have It',
              color_discrete_map={True: '#2ecc71', False: '#e74c3c'},
              labels={'Mentions': 'Job Postings Mentioning Skill', 'Skill': ''})
fig6.update_layout(yaxis={'categoryorder': 'total ascending'}, height=500)
st.plotly_chart(fig6, use_container_width=True)
st.caption("🟢 Green = skills you already have | 🔴 Red = skills to upskill in")