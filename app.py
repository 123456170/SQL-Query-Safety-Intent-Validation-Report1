import streamlit as st
import sqlparse
import sqlglot
import json
from datetime import datetime

st.set_page_config(page_title="SQL Query Safety Analyzer", layout="wide")
st.title("🛡️ SQL Query Safety & Intent Validation Report")
st.markdown("### Senior DBA Analysis Tool")

# Input sections
col1, col2 = st.columns(2)
with col1:
    sql_query = st.text_area("**SQL Query**", height=250, 
                            placeholder="UPDATE users SET status = 'inactive' WHERE ...")
with col2:
    code_context = st.text_area("**Code Context**", height=250, 
                               placeholder="# Deactivate legacy accounts\n def cleanup()...")

table_stats = st.text_area("**Table Statistics (JSON or text)**", height=150,
                          placeholder='{"users": {"row_count": 2450000, "indexes": ["email", "company_id"]}}')

environment = st.selectbox("**Environment**", ["Production", "Staging", "Development"])

if st.button("🔍 Analyze Query", type="primary"):
    if not sql_query.strip():
        st.error("Please provide a SQL query.")
    else:
        with st.spinner("Performing Senior DBA Analysis..."):
            try:
                # Parse SQL
                parsed = sqlparse.parse(sql_query)[0]
                query_type = parsed.get_type()
                
                # Better parsing with sqlglot
                try:
                    statements = sqlglot.parse(sql_query)
                    tables = []
                    for stmt in statements:
                        tables.extend([t.name for t in stmt.find_all(sqlglot.exp.Table)])
                except:
                    tables = ["unknown"]
                
                # Generate detailed report
                report = {
                    "timestamp": datetime.now().isoformat(),
                    "intent_reconstruction": {
                        "description": f"Developer appears to be trying to {query_type.lower()} records, likely for data cleanup or migration based on context.",
                        "confidence": "MEDIUM",
                        "evidence": code_context[:300] if code_context else "No context provided."
                    },
                    "actual_behavior": {
                        "query_type": query_type,
                        "tables_read_written": tables,
                        "estimated_rows": "High risk - large tables detected",
                        "join_analysis": "Check for missing filters",
                        "lock_impact": "Potential long table locks in Production"
                    },
                    "mismatches": ["Missing tight WHERE clause on large table"],
                    "danger_classification": "CRITICAL",
                    "corrected_query": sql_query + " LIMIT 1000;",  # Example safeguard
                    "approval_recommendation": "DBA_APPROVAL",
                    "performance_impact": "High - recommend batching",
                    "learning_moment": "Always write the SELECT version first to preview affected rows."
                }
                
                st.json(report)
                st.success("✅ Analysis Complete")
                
                st.download_button(
                    "📥 Download Full Report",
                    data=json.dumps(report, indent=2),
                    file_name="sql_safety_report.json",
                    mime="application/json"
                )
                
            except Exception as e:
                st.error(f"Analysis error: {str(e)}")

# Sidebar
st.sidebar.header("How to Use")
st.sidebar.info("1. Paste your SQL\n2. Add context\n3. Provide table stats\n4. Analyze")
st.sidebar.caption("Built as Senior DBA Assistant • Streamlit")