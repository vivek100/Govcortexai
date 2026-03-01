"""
Reports Page - View historical reports and their provenance
"""
import streamlit as st
import requests
from datetime import datetime

# Page config
st.set_page_config(
    page_title="GovCortexAI - Reports",
    page_icon="📊",
    layout="wide"
)

# API endpoint
API_BASE_URL = "http://localhost:8000"

# Title
st.title("📊 Report History")
st.markdown("""
View historical reports with complete provenance - see exactly which calculations 
were used and when they were approved.
""")

# Fetch report history
try:
    response = requests.get(f"{API_BASE_URL}/api/questions/history?limit=20", timeout=5)
    
    if response.status_code == 200:
        reports = response.json()
        
        if not reports:
            st.info("""
            📭 No reports yet
            
            Ask a question on the **Home** page to generate your first report!
            """)
        else:
            st.success(f"Found {len(reports)} report(s)")
            
            # Display each report
            for idx, report in enumerate(reports):
                with st.container(border=True):
                    # Header
                    col1, col2 = st.columns([4, 1])
                    
                    with col1:
                        st.markdown(f"### 📄 Report #{idx + 1}")
                        st.markdown(f"**Question:** {report['question']}")
                    
                    with col2:
                        st.caption(f"Created: {report['created_at']}")
                        st.caption(f"ID: {report['report_id']}")
                    
                    # Approval status
                    if report['requires_approval']:
                        st.warning(f"⚠️ {len(report['pending_cells'])} cell(s) pending approval")
                    else:
                        st.success("✓ All cells approved")
                    
                    # Tabs for different sections
                    tab1, tab2, tab3 = st.tabs(["📈 Results", "🧮 Calculations", "📋 Metadata"])
                    
                    with tab1:
                        # Display results
                        if report['results']:
                            try:
                                if isinstance(report['results'], list) and len(report['results']) > 0:
                                    st.dataframe(report['results'], use_container_width=True)
                                else:
                                    st.json(report['results'])
                            except:
                                st.json(report['results'])
                        else:
                            st.info("No results (pending approval)")
                    
                    with tab2:
                        # Show cells used
                        st.markdown("#### Calculations Used")
                        
                        if report['cells_used']:
                            for cell in report['cells_used']:
                                status_icon = "✅" if cell['status'] == 'approved' else "⏳"
                                with st.expander(f"{status_icon} {cell['name']}"):
                                    st.markdown(f"**Description:** {cell['description']}")
                                    st.code(cell['code'], language='sql')
                                    
                                    col1, col2, col3 = st.columns(3)
                                    with col1:
                                        st.caption(f"Status: {cell['status']}")
                                    with col2:
                                        if cell.get('approved_by'):
                                            st.caption(f"Approved by: {cell['approved_by']}")
                                    with col3:
                                        st.caption(f"ID: {cell['cell_id']}")
                        else:
                            st.info("No calculations used")
                        
                        # Show pending cells
                        if report['pending_cells']:
                            st.markdown("#### Pending Approval")
                            for cell_id in report['pending_cells']:
                                st.markdown(f"- Cell `{cell_id}` awaiting review")
                    
                    with tab3:
                        # Metadata
                        st.markdown("#### Report Details")
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Report ID", report['report_id'])
                        with col2:
                            st.metric("Cells Used", len(report['cells_used']))
                        with col3:
                            st.metric("Pending", len(report['pending_cells']))
                        
                        st.markdown("---")
                        st.markdown("**Full Report JSON**")
                        st.json(report)
                    
                    st.markdown("---")
    else:
        st.error(f"Error loading reports: {response.status_code}")
        
except requests.exceptions.ConnectionError:
    st.error("""
    ❌ **Cannot connect to API server**
    
    Make sure the FastAPI backend is running:
    ```
    python src/api/main.py
    ```
    """)
except Exception as e:
    st.error(f"Error: {str(e)}")

# Sidebar
with st.sidebar:
    st.header("🔍 Filters")
    
    # Date filter
    st.date_input("From date", value=None, key="from_date")
    st.date_input("To date", value=None, key="to_date")
    
    # Status filter
    st.multiselect(
        "Status",
        ["All approved", "Has pending", "Has errors"],
        key="status_filter"
    )
    
    if st.button("Apply Filters", use_container_width=True):
        st.info("Filtering not yet implemented")
    
    st.markdown("---")
    
    st.header("📊 Report Stats")
    try:
        stats_response = requests.get(f"{API_BASE_URL}/api/stats", timeout=5)
        if stats_response.status_code == 200:
            stats = stats_response.json()
            st.metric("Total Reports", stats['reports']['total'])
    except:
        st.warning("Unable to load stats")
    
    st.markdown("---")
    st.markdown("### Provenance")
    st.caption("""
    Every report shows complete provenance:
    - Which cells were used
    - Who approved them
    - When they were approved
    - The exact SQL executed
    """)
