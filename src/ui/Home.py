"""
GovCortexAI - Home/Ask Page
"""
import streamlit as st
import requests
from datetime import datetime
import json

# Page config
st.set_page_config(
    page_title="GovCortexAI - Ask",
    page_icon="🤖",
    layout="wide"
)

# API endpoint
API_BASE_URL = "http://localhost:8000"

# Title and description
st.title("🤖 GovCortexAI")
st.markdown("""
### Governed BI Agent with Human-in-the-Loop Approval

Ask business questions in natural language. Every calculation is versioned, 
hashable, and requires explicit data team approval before becoming canonical.
""")

# Main question input
st.markdown("---")
st.subheader("Ask a Business Question")

question = st.text_area(
    "Enter your question:",
    placeholder="Example: What was our net revenue by region last month?",
    height=100
)

col1, col2, col3 = st.columns([1, 1, 4])

with col1:
    ask_button = st.button("🔍 Ask", type="primary", use_container_width=True)

with col2:
    if st.button("Clear", use_container_width=True):
        st.rerun()

# Process question
if ask_button and question:
    with st.spinner("Processing your question..."):
        try:
            # Call API
            response = requests.post(
                f"{API_BASE_URL}/api/questions",
                json={"question": question},
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Show success message
                st.success("✓ Question processed successfully!")
                
                # Display results
                st.markdown("---")
                st.subheader("Results")
                
                # Show pending approvals warning
                if result['requires_approval']:
                    st.warning(f"""
                    ⚠️ **Approval Required**: {len(result['pending_cells'])} new calculation cell(s) 
                    need approval before they can be used.
                    
                    Go to the **Approve** page to review pending cells.
                    """)
                
                # Display cells used
                st.markdown("#### 📊 Calculations Used")
                if result['cells_used']:
                    for cell in result['cells_used']:
                        with st.expander(f"✓ {cell['name']} (Status: {cell['status']})"):
                            st.markdown(f"**Description:** {cell['description']}")
                            st.code(cell['code'], language='sql')
                            st.caption(f"Cell ID: {cell['cell_id']}")
                            if cell.get('tags'):
                                st.markdown(f"**Tags:** {', '.join(cell['tags'])}")
                else:
                    st.info("No existing cells matched - new cells were generated")
                
                # Display pending cells
                if result['pending_cells']:
                    st.markdown("#### ⏳ Pending Approval")
                    for cell_id in result['pending_cells']:
                        st.markdown(f"- Cell ID: `{cell_id}` (awaiting review)")
                
                # Display results data
                st.markdown("#### 📈 Query Results")
                if result['results']:
                    # Try to display as dataframe
                    try:
                        if isinstance(result['results'], list) and len(result['results']) > 0:
                            st.dataframe(result['results'], use_container_width=True)
                        else:
                            st.json(result['results'])
                    except:
                        st.json(result['results'])
                else:
                    st.info("No results available (cells may be pending approval)")
                
                # Metadata
                with st.expander("📋 Report Metadata"):
                    st.markdown(f"**Report ID:** `{result['report_id']}`")
                    st.markdown(f"**Created:** {result['created_at']}")
                    st.markdown(f"**Cells Used:** {len(result['cells_used'])}")
                    st.markdown(f"**Pending Approvals:** {len(result['pending_cells'])}")
                
            else:
                st.error(f"Error: {response.status_code} - {response.text}")
                
        except requests.exceptions.ConnectionError:
            st.error("""
            ❌ **Cannot connect to API server**
            
            Make sure the FastAPI backend is running:
            ```
            python src/api/main.py
            ```
            """)
        except Exception as e:
            st.error(f"Error processing question: {str(e)}")

# Sidebar with stats
with st.sidebar:
    st.header("📊 System Stats")
    
    try:
        stats_response = requests.get(f"{API_BASE_URL}/api/stats", timeout=5)
        if stats_response.status_code == 200:
            stats = stats_response.json()
            
            st.metric("Total Cells", stats['cells']['total'])
            st.metric("Approved Cells", stats['cells']['approved'])
            st.metric("Pending Approval", stats['cells']['pending'])
            st.metric("Rejected Cells", stats['cells']['rejected'])
            
    except:
        st.warning("Unable to load stats")
    
    st.markdown("---")
    st.markdown("### Navigation")
    st.page_link("pages/1_Approve.py", label="📝 Approve Cells", icon="📝")
    st.page_link("pages/2_Reports.py", label="📊 View Reports", icon="📊")
    
    st.markdown("---")
    st.markdown("### About")
    st.caption("""
    GovCortexAI ensures every metric calculation is approved by the data team,
    creating a single source of truth for business analytics.
    """)

# Example questions
st.markdown("---")
st.subheader("💡 Example Questions")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    - What was our net revenue by region last month?
    - Show me customer count by region
    - What is our gross revenue month by month?
    """)

with col2:
    st.markdown("""
    - Calculate total revenue for Q4 2024
    - Show me top 10 customers by order value
    - What's our average order value by month?
    """)
