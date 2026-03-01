"""
Approve Page - Review and approve/reject pending calculation cells
"""
import streamlit as st
import requests
from datetime import datetime

# Page config
st.set_page_config(
    page_title="GovCortexAI - Approve",
    page_icon="📝",
    layout="wide"
)

# API endpoint
API_BASE_URL = "http://localhost:8000"

# Title
st.title("📝 Approve Calculation Cells")
st.markdown("""
Review pending calculation cells before they become part of the approved library.
Approved cells can be reused for future questions.
""")

# Tabs for different statuses
tab1, tab2, tab3 = st.tabs(["⏳ Pending", "✅ Approved", "❌ Rejected"])

# Pending Cells Tab
with tab1:
    st.subheader("Pending Approval")
    
    try:
        response = requests.get(f"{API_BASE_URL}/api/cells/pending", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            pending_cells = data['cells']
            
            if not pending_cells:
                st.info("✓ No pending cells - all calculations are approved!")
            else:
                st.warning(f"⚠️ {len(pending_cells)} cell(s) awaiting review")
                
                for cell in pending_cells:
                    with st.container(border=True):
                        col1, col2 = st.columns([3, 1])
                        
                        with col1:
                            st.markdown(f"### {cell['name']}")
                            st.markdown(f"**Description:** {cell['description']}")
                            
                            # Display tags
                            if cell.get('tags'):
                                tags_html = " ".join([f'<span style="background-color: #e0e0e0; padding: 2px 8px; border-radius: 3px; margin-right: 5px;">{tag}</span>' for tag in cell['tags']])
                                st.markdown(tags_html, unsafe_allow_html=True)
                            
                            # Show SQL code
                            st.code(cell['code'], language='sql')
                            
                            # Metadata
                            st.caption(f"Cell ID: {cell['cell_id']} | Type: {cell['cell_type']} | Created: {cell['created_at']}")
                            st.caption(f"Code Hash: {cell['code_hash']}")
                        
                        with col2:
                            st.markdown("#### Actions")
                            
                            # Reviewer name input
                            reviewer = st.text_input(
                                "Your name:",
                                key=f"reviewer_{cell['cell_id']}",
                                placeholder="Enter your name"
                            )
                            
                            # Approve button
                            if st.button("✅ Approve", key=f"approve_{cell['cell_id']}", use_container_width=True):
                                if not reviewer:
                                    st.error("Please enter your name")
                                else:
                                    try:
                                        approve_response = requests.post(
                                            f"{API_BASE_URL}/api/cells/{cell['cell_id']}/approve",
                                            json={"reviewer": reviewer},
                                            timeout=5
                                        )
                                        if approve_response.status_code == 200:
                                            st.success("✓ Cell approved!")
                                            st.rerun()
                                        else:
                                            st.error(f"Error: {approve_response.text}")
                                    except Exception as e:
                                        st.error(f"Error: {str(e)}")
                            
                            # Reject button and reason
                            if st.button("❌ Reject", key=f"reject_btn_{cell['cell_id']}", use_container_width=True):
                                st.session_state[f"show_reject_{cell['cell_id']}"] = True
                            
                            # Show rejection reason input
                            if st.session_state.get(f"show_reject_{cell['cell_id']}", False):
                                reason = st.text_area(
                                    "Rejection reason:",
                                    key=f"reason_{cell['cell_id']}",
                                    placeholder="Explain why this cell is being rejected"
                                )
                                
                                if st.button("Confirm Rejection", key=f"confirm_reject_{cell['cell_id']}", use_container_width=True):
                                    if not reviewer:
                                        st.error("Please enter your name")
                                    elif not reason:
                                        st.error("Please provide a reason")
                                    else:
                                        try:
                                            reject_response = requests.post(
                                                f"{API_BASE_URL}/api/cells/{cell['cell_id']}/reject",
                                                json={"reviewer": reviewer, "reason": reason},
                                                timeout=5
                                            )
                                            if reject_response.status_code == 200:
                                                st.success("✓ Cell rejected!")
                                                st.rerun()
                                            else:
                                                st.error(f"Error: {reject_response.text}")
                                        except Exception as e:
                                            st.error(f"Error: {str(e)}")
                        
                        st.markdown("---")
        else:
            st.error(f"Error loading pending cells: {response.status_code}")
            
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

# Approved Cells Tab
with tab2:
    st.subheader("Approved Cells Library")
    
    try:
        response = requests.get(f"{API_BASE_URL}/api/cells/approved", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            approved_cells = data['cells']
            
            if not approved_cells:
                st.info("No approved cells yet")
            else:
                st.success(f"✓ {len(approved_cells)} approved cell(s) in library")
                
                for cell in approved_cells:
                    with st.expander(f"✅ {cell['name']}"):
                        st.markdown(f"**Description:** {cell['description']}")
                        
                        if cell.get('tags'):
                            tags_html = " ".join([f'<span style="background-color: #d4edda; padding: 2px 8px; border-radius: 3px; margin-right: 5px;">{tag}</span>' for tag in cell['tags']])
                            st.markdown(tags_html, unsafe_allow_html=True)
                        
                        st.code(cell['code'], language='sql')
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.caption(f"Approved by: {cell['approved_by']}")
                        with col2:
                            st.caption(f"Approved: {cell['approved_at']}")
                        with col3:
                            st.caption(f"ID: {cell['cell_id']}")
        else:
            st.error(f"Error loading approved cells: {response.status_code}")
            
    except Exception as e:
        st.error(f"Error: {str(e)}")

# Rejected Cells Tab
with tab3:
    st.subheader("Rejected Cells")
    
    try:
        response = requests.get(f"{API_BASE_URL}/api/cells?status=rejected", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            rejected_cells = data['cells']
            
            if not rejected_cells:
                st.info("No rejected cells")
            else:
                st.info(f"{len(rejected_cells)} rejected cell(s)")
                
                for cell in rejected_cells:
                    with st.expander(f"❌ {cell['name']}"):
                        st.markdown(f"**Description:** {cell['description']}")
                        st.code(cell['code'], language='sql')
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.caption(f"Rejected by: {cell.get('approved_by', 'Unknown')}")
                            st.caption(f"Rejected: {cell.get('approved_at', 'Unknown')}")
                        with col2:
                            st.markdown(f"**Reason:** {cell.get('metadata', {}).get('rejection_reason', 'No reason provided')}")
        else:
            st.error(f"Error loading rejected cells: {response.status_code}")
            
    except Exception as e:
        st.error(f"Error: {str(e)}")

# Sidebar
with st.sidebar:
    st.header("📊 Approval Stats")
    
    try:
        stats_response = requests.get(f"{API_BASE_URL}/api/stats", timeout=5)
        if stats_response.status_code == 200:
            stats = stats_response.json()
            
            st.metric("Pending Review", stats['cells']['pending'])
            st.metric("Approved", stats['cells']['approved'])
            st.metric("Rejected", stats['cells']['rejected'])
            
    except:
        st.warning("Unable to load stats")
    
    st.markdown("---")
    st.markdown("### Best Practices")
    st.info("""
    ✓ Verify SQL syntax
    ✓ Check business logic
    ✓ Ensure proper aggregations
    ✓ Validate data sources
    ✓ Review for duplicates
    """)
