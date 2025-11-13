"""
Streamlit Frontend for AI Agent Search Interface
"""
import streamlit as st
import requests
from typing import Dict, Any, Optional
import time

# Page configuration
st.set_page_config(
    page_title="AI Agent Search Interface",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        padding-top: 2rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 0.5rem;
        font-size: 1.1rem;
        font-weight: 600;
        padding: 0.75rem 1.5rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .document-card {
        background-color: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 0.75rem;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .priority-critical { color: #dc2626; font-weight: bold; }
    .priority-high { color: #ea580c; font-weight: bold; }
    .priority-medium { color: #ca8a04; font-weight: bold; }
    .priority-low { color: #16a34a; font-weight: bold; }
    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.875rem;
        font-weight: 500;
    }
    </style>
""", unsafe_allow_html=True)

# API Configuration
API_BASE_URL = "http://localhost:8000"
API_SEARCH_ENDPOINT = f"{API_BASE_URL}/api/search"

def get_priority_color(priority: str) -> str:
    """Get color class for priority level"""
    priority_lower = priority.lower()
    if priority_lower == "critical":
        return "priority-critical"
    elif priority_lower == "high":
        return "priority-high"
    elif priority_lower == "medium":
        return "priority-medium"
    elif priority_lower == "low":
        return "priority-low"
    return ""

def get_status_color(status: str) -> str:
    """Get color for status badge"""
    status_lower = status.lower()
    status_colors = {
        "new": "#3b82f6",
        "pending": "#f59e0b",
        "active": "#10b981",
        "review": "#8b5cf6",
        "urgent": "#ef4444",
        "resolved": "#6b7280"
    }
    return status_colors.get(status_lower, "#6b7280")

def search_documents(query: str, n_results: int = 5) -> Optional[Dict[str, Any]]:
    """
    Search documents using the API
    
    Args:
        query: Search query string
        n_results: Number of results to return
    
    Returns:
        API response dictionary or None if error
    """
    try:
        response = requests.post(
            API_SEARCH_ENDPOINT,
            json={"query": query, "n_results": n_results},
            timeout=120  # 2 minute timeout for AI processing
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        st.error("❌ **Connection Error**: Could not connect to API. Make sure the API server is running at http://localhost:8000")
        return None
    except requests.exceptions.Timeout:
        st.error("❌ **Timeout Error**: The request took too long. Please try again.")
        return None
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 400:
            error_data = e.response.json()
            st.error(f"❌ **Validation Error**: {error_data.get('detail', {}).get('message', 'Invalid request')}")
        elif e.response.status_code == 429:
            error_data = e.response.json()
            st.warning("⚠️ **Rate Limit**: API rate limit exceeded. Please wait a moment and try again.")
            if 'detail' in error_data:
                st.info(f"Details: {error_data['detail'].get('message', 'Rate limit exceeded')}")
        elif e.response.status_code == 503:
            error_data = e.response.json()
            st.error("❌ **Service Unavailable**: The AI service is temporarily unavailable. This may be due to Replicate API issues.")
            if 'detail' in error_data:
                st.info(f"Details: {error_data['detail'].get('message', 'Service unavailable')}")
        else:
            st.error(f"❌ **API Error**: {e.response.status_code} - {e.response.text[:200]}")
        return None
    except Exception as e:
        st.error(f"❌ **Unexpected Error**: {str(e)}")
        return None

def display_document_card(doc: Dict[str, Any], index: int):
    """Display a single document card"""
    with st.container():
        st.markdown('<div class="document-card">', unsafe_allow_html=True)
        
        # Header row with file name and type
        col1, col2, col3 = st.columns([3, 1, 1])
        with col1:
            st.markdown(f"### 📄 {doc.get('file_name', 'Unknown File')}")
        with col2:
            file_type = doc.get('file_type', 'unknown').upper()
            st.markdown(f'<span style="display: inline-block; padding: 0.25rem 0.75rem; background-color: #6b7280; color: white; border-radius: 9999px; font-size: 0.875rem; font-weight: 500;">{file_type}</span>', unsafe_allow_html=True)
        with col3:
            priority = doc.get('classification', {}).get('priority', 'medium')
            priority_color = get_priority_color(priority)
            st.markdown(f'<p class="{priority_color}">Priority: {priority.upper()}</p>', unsafe_allow_html=True)
        
        # Classification badges
        classification = doc.get('classification', {})
        if classification:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                doc_type = classification.get('type', 'unknown')
                st.markdown(f'<span style="display: inline-block; padding: 0.25rem 0.75rem; background-color: #3b82f6; color: white; border-radius: 9999px; font-size: 0.875rem; font-weight: 500;">Type: {doc_type}</span>', unsafe_allow_html=True)
            with col2:
                category = classification.get('category', 'unknown')
                st.markdown(f'<span style="display: inline-block; padding: 0.25rem 0.75rem; background-color: #6b7280; color: white; border-radius: 9999px; font-size: 0.875rem; font-weight: 500;">Category: {category}</span>', unsafe_allow_html=True)
            with col3:
                status = classification.get('status', 'unknown')
                status_color = get_status_color(status)
                st.markdown(
                    f'<span class="status-badge" style="background-color: {status_color}20; color: {status_color};">Status: {status}</span>',
                    unsafe_allow_html=True
                )
            with col4:
                priority = classification.get('priority', 'medium')
                priority_color = get_priority_color(priority)
                st.markdown(f'<p class="{priority_color}">Priority: {priority}</p>', unsafe_allow_html=True)
        
        st.divider()
        
        # Metadata section
        metadata = doc.get('metadata', {})
        if metadata:
            st.markdown("#### 📋 Metadata")
            meta_col1, meta_col2 = st.columns(2)
            with meta_col1:
                if metadata.get('title'):
                    st.write(f"**Title:** {metadata.get('title')}")
                if metadata.get('author') and metadata.get('author') != "Not Available":
                    st.write(f"**Author:** {metadata.get('author')}")
                if metadata.get('date'):
                    st.write(f"**Date:** {metadata.get('date')}")
            with meta_col2:
                if metadata.get('department'):
                    st.write(f"**Department:** {metadata.get('department')}")
                if metadata.get('source'):
                    st.write(f"**Source:** {metadata.get('source')}")
            
            # Tags
            tags = metadata.get('tags', [])
            if tags:
                st.write("**Tags:**")
                tag_cols = st.columns(min(len(tags), 5))
                for i, tag in enumerate(tags[:5]):
                    with tag_cols[i % 5]:
                        st.markdown(f'<span style="display: inline-block; padding: 0.25rem 0.75rem; background-color: #6b7280; color: white; border-radius: 9999px; font-size: 0.875rem; font-weight: 500;">{tag}</span>', unsafe_allow_html=True)
        
        # Analysis section (collapsible)
        analysis = doc.get('analysis', {})
        if analysis:
            with st.expander("📊 Analysis Details"):
                if analysis.get('topics'):
                    st.write("**Topics:**")
                    st.write(", ".join(analysis.get('topics', [])))
                
                if analysis.get('keywords'):
                    st.write("**Keywords:**")
                    keywords = analysis.get('keywords', [])
                    keyword_cols = st.columns(min(len(keywords), 5))
                    for i, keyword in enumerate(keywords[:10]):
                        with keyword_cols[i % 5]:
                            st.markdown(f'<span style="display: inline-block; padding: 0.25rem 0.75rem; background-color: #6b7280; color: white; border-radius: 9999px; font-size: 0.875rem; font-weight: 500;">{keyword}</span>', unsafe_allow_html=True)
                
                if analysis.get('summary'):
                    st.write("**Summary:**")
                    st.info(analysis.get('summary'))
                
                if analysis.get('entities'):
                    entities = analysis.get('entities', [])
                    if entities:
                        st.write("**Entities:**")
                        for entity in entities:
                            if isinstance(entity, dict):
                                st.write(f"- **{entity.get('type', 'Unknown')}**: {entity.get('name', 'Unknown')}")
                            else:
                                st.write(f"- {entity}")
        
        # Content preview
        content_preview = doc.get('content_preview', '')
        if content_preview:
            st.markdown("#### 📝 Content Preview")
            st.text(content_preview[:500] + "..." if len(content_preview) > 500 else content_preview)
        
        # Media info (collapsible)
        media_info = doc.get('media_info', {})
        if media_info:
            with st.expander("📎 Media Information"):
                info_col1, info_col2 = st.columns(2)
                with info_col1:
                    if media_info.get('mime_type'):
                        st.write(f"**MIME Type:** {media_info.get('mime_type')}")
                    if media_info.get('format_details'):
                        st.write(f"**Format:** {media_info.get('format_details')}")
                with info_col2:
                    if media_info.get('file_size') and media_info.get('file_size') != "Not Available":
                        st.write(f"**File Size:** {media_info.get('file_size')}")
                    if media_info.get('encoding_information'):
                        st.write(f"**Encoding:** {media_info.get('encoding_information')}")
        
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

def main():
    """Main application"""
    # Title and header
    st.title("🔍 AI Agent Search Interface")
    st.markdown("---")
    
    # Centered search interface
    with st.container():
        # Search input and button in columns
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Search query input
            query = st.text_input(
                "Enter your search query",
                placeholder="e.g., customer support, financial statements, security",
                label_visibility="visible"
            )
            
            # Number of results selector
            n_results = st.slider(
                "Number of results",
                min_value=1,
                max_value=50,
                value=5,
                step=1,
                help="Select how many documents to retrieve (1-50)"
            )
            
            # Search button
            search_button = st.button("🤖 Ask AI", type="primary", use_container_width=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
    
    # Initialize session state for results
    if 'search_results' not in st.session_state:
        st.session_state.search_results = None
    if 'last_query' not in st.session_state:
        st.session_state.last_query = ""
    if 'search_metadata' not in st.session_state:
        st.session_state.search_metadata = None
    
    # Handle search
    if search_button and query:
        with st.spinner("🔍 Searching documents and analyzing with AI..."):
            start_time = time.time()
            results = search_documents(query, n_results)
            elapsed_time = time.time() - start_time
            
            if results:
                st.session_state.search_results = results.get('documents', [])
                st.session_state.search_metadata = results.get('metadata', {})
                st.session_state.last_query = query
                st.session_state.search_time = elapsed_time
    elif search_button and not query:
        st.warning("⚠️ Please enter a search query")
    
    # Display results
    if st.session_state.search_results is not None:
        metadata = st.session_state.search_metadata or {}
        total_docs = len(st.session_state.search_results)
        
        if total_docs > 0:
            # Results header with metrics
            st.markdown("---")
            st.markdown(f"## 📊 Search Results")
            
            # Metrics row
            metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
            with metric_col1:
                st.metric("Total Documents", total_docs)
            with metric_col2:
                st.metric("Query", st.session_state.last_query)
            with metric_col3:
                if 'timestamp' in metadata:
                    timestamp = metadata['timestamp']
                    # Format timestamp for display
                    try:
                        from datetime import datetime
                        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                        st.metric("Search Time", f"{st.session_state.get('search_time', 0):.2f}s")
                    except:
                        st.metric("Search Time", f"{st.session_state.get('search_time', 0):.2f}s")
            with metric_col4:
                st.metric("Version", metadata.get('version', '1.0'))
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Display each document
            for i, doc in enumerate(st.session_state.search_results, 1):
                display_document_card(doc, i)
        else:
            st.info("ℹ️ No documents found. Try a different search query.")
    
    # Sidebar info (optional)
    with st.sidebar:
        st.markdown("### ℹ️ About")
        st.markdown("""
        This interface allows you to search and analyze documents using AI-powered triage.
        
        **Features:**
        - Semantic search across documents
        - AI-powered classification
        - Metadata extraction
        - Content analysis
        """)
        
        st.markdown("### 🔗 API Status")
        try:
            health_response = requests.get(f"{API_BASE_URL}/health", timeout=5)
            if health_response.status_code == 200:
                st.success("✅ API is running")
            else:
                st.error("❌ API is not responding")
        except:
            st.warning("⚠️ Cannot connect to API")

if __name__ == "__main__":
    main()

