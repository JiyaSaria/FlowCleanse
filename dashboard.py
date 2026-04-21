"""
Streamlit Dashboard for Real-Time Data Cleaning Pipeline
Shows cleaned data, PII detection, and processing statistics
"""

import streamlit as st
import json
import os
from pathlib import Path
import pandas as pd
from datetime import datetime
import sys

# Page config
st.set_page_config(
    page_title="Data Cleaning Pipeline",
    page_icon="🧹",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .success-badge {
        background-color: #d4edda;
        color: #155724;
        padding: 0.5rem 1rem;
        border-radius: 0.25rem;
        display: inline-block;
        margin: 0.25rem;
    }
    .warning-badge {
        background-color: #fff3cd;
        color: #856404;
        padding: 0.5rem 1rem;
        border-radius: 0.25rem;
        display: inline-block;
        margin: 0.25rem;
    }
    .danger-badge {
        background-color: #f8d7da;
        color: #721c24;
        padding: 0.5rem 1rem;
        border-radius: 0.25rem;
        display: inline-block;
        margin: 0.25rem;
    }
</style>
""", unsafe_allow_html=True)

def load_results():
    """Load demo results from JSON file"""
    results_file = Path("./demo_output/demo_results.json")
    if results_file.exists():
        with open(results_file, 'r') as f:
            return json.load(f)
    return []

def create_summary_stats(results):
    """Calculate summary statistics"""
    if not results:
        return None
    
    stats = {
        'total_records': len(results),
        'total_pii_detected': 0,
        'pii_types': set(),
        'total_bytes_cleaned': 0,
        'avg_compression': 0
    }
    
    original_sizes = []
    cleaned_sizes = []
    
    for record in results:
        if 'pii_detected' in record:
            stats['total_pii_detected'] += len(record['pii_detected'])
            for pii_type in record['pii_detected'].keys():
                stats['pii_types'].add(pii_type)
        
        if 'original_length' in record and 'cleaned_length' in record:
            original_sizes.append(record['original_length'])
            cleaned_sizes.append(record['cleaned_length'])
    
    if original_sizes and cleaned_sizes:
        stats['total_bytes_cleaned'] = sum(original_sizes) - sum(cleaned_sizes)
        stats['avg_compression'] = round((1 - sum(cleaned_sizes) / sum(original_sizes)) * 100, 2)
    
    stats['pii_types'] = list(stats['pii_types'])
    return stats

# Main app
st.markdown('<div class="main-header">🧹 Data Cleaning Pipeline Dashboard</div>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("Navigation")
    page = st.radio(
        "Select a view:",
        ["📊 Overview", "📋 Records", "🔍 PII Detection", "📈 Statistics", "ℹ️ About"]
    )
    st.divider()
    st.markdown("### Quick Info")
    st.info("This dashboard displays results from the data cleaning pipeline demo.")

# Load data
results = load_results()
stats = create_summary_stats(results) if results else None

# PAGE: Overview
if page == "📊 Overview":
    st.header("Overview")
    
    if not results:
        st.warning("No results found. Run the demo first: `python demo.py`")
    else:
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Records", stats['total_records'])
        
        with col2:
            st.metric("PII Instances Found", stats['total_pii_detected'])
        
        with col3:
            st.metric("Bytes Cleaned", f"{stats['total_bytes_cleaned']:,}")
        
        with col4:
            st.metric("Compression Rate", f"{stats['avg_compression']}%")
        
        st.divider()
        
        # Recent activity
        st.subheader("Latest Processed Records")
        for i, record in enumerate(results[:3], 1):
            with st.expander(f"Record {i}: {record.get('url', 'Unknown')}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**URL:** {record.get('url')}")
                    st.write(f"**Original Size:** {record.get('original_length', 0):,} bytes")
                    st.write(f"**Cleaned Size:** {record.get('cleaned_length', 0):,} bytes")
                
                with col2:
                    pii_detected = record.get('pii_detected', {})
                    if pii_detected:
                        st.write(f"**PII Detected:** {len(pii_detected)} types")
                        for pii_type, instances in pii_detected.items():
                            st.markdown(f'<span class="warning-badge">{pii_type}: {len(instances)}</span>', 
                                      unsafe_allow_html=True)
                    else:
                        st.write("**PII Detected:** None")

# PAGE: Records
elif page == "📋 Records":
    st.header("Detailed Records")
    
    if not results:
        st.warning("No results found.")
    else:
        selected_record = st.selectbox(
            "Select a record:",
            range(len(results)),
            format_func=lambda i: f"Record {i+1}: {results[i].get('url', 'Unknown')[:50]}"
        )
        
        record = results[selected_record]
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("Raw Data")
            st.write(f"**URL:** {record.get('url')}")
            st.write(f"**Original Size:** {record.get('original_length', 0):,} bytes")
            st.write(f"**Cleaned Size:** {record.get('cleaned_length', 0):,} bytes")
            
            compression = 100 * (1 - record.get('cleaned_length', 1) / max(record.get('original_length', 1), 1))
            st.metric("Compression", f"{compression:.1f}%")
        
        with col2:
            st.subheader("Metadata")
            metadata = record.get('metadata', {})
            if metadata:
                if 'title' in metadata:
                    st.write(f"**Title:** {metadata['title']}")
                if 'headers' in metadata:
                    st.write(f"**Headers ({len(metadata['headers'])}):** {', '.join(metadata['headers'])}")
                if 'paragraphs' in metadata:
                    st.write(f"**Paragraphs ({len(metadata['paragraphs'])}):**")
                    for para in metadata['paragraphs'][:3]:
                        st.write(f"- {para[:60]}...")
        
        st.divider()
        
        # PII Detection
        st.subheader("PII Detection Results")
        pii_detected = record.get('pii_detected', {})
        
        if pii_detected:
            for pii_type, instances in pii_detected.items():
                st.markdown(f'<span class="danger-badge">{pii_type}</span>', unsafe_allow_html=True)
                for instance in instances:
                    st.code(instance)
        else:
            st.success("No PII detected ✓")
        
        st.divider()
        
        # Redacted Text
        st.subheader("Redacted Text")
        redacted = record.get('redacted_text', '')
        st.text_area("Cleaned & Redacted Content", redacted, height=150, disabled=True)

# PAGE: PII Detection
elif page == "🔍 PII Detection":
    st.header("PII Detection Summary")
    
    if not results or not stats:
        st.warning("No data available.")
    else:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # PII types breakdown
            pii_counts = {}
            for record in results:
                for pii_type in record.get('pii_detected', {}).keys():
                    pii_counts[pii_type] = pii_counts.get(pii_type, 0) + 1
            
            if pii_counts:
                st.subheader("PII Types Detected")
                df_pii = pd.DataFrame(list(pii_counts.items()), columns=['PII Type', 'Count'])
                st.bar_chart(df_pii.set_index('PII Type'))
                
                st.dataframe(df_pii, use_container_width=True)
            else:
                st.info("No PII detected in any records.")
        
        with col2:
            st.metric("Total PII Types", len(stats['pii_types']))
            st.metric("Total Instances", stats['total_pii_detected'])

# PAGE: Statistics
elif page == "📈 Statistics":
    st.header("Statistics & Analytics")
    
    if not results or not stats:
        st.warning("No data available.")
    else:
        # Size comparison
        st.subheader("Data Size Reduction")
        original_sizes = [r.get('original_length', 0) for r in results]
        cleaned_sizes = [r.get('cleaned_length', 0) for r in results]
        
        df_sizes = pd.DataFrame({
            'Record': [f"Record {i+1}" for i in range(len(results))],
            'Original': original_sizes,
            'Cleaned': cleaned_sizes
        })
        
        st.bar_chart(df_sizes.set_index('Record'))
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Original Size", f"{sum(original_sizes):,} bytes")
        with col2:
            st.metric("Total Cleaned Size", f"{sum(cleaned_sizes):,} bytes")
        with col3:
            st.metric("Total Reduction", f"{sum(original_sizes) - sum(cleaned_sizes):,} bytes")
        
        # Summary table
        st.subheader("Record Summary")
        summary_data = []
        for i, record in enumerate(results, 1):
            pii_types = list(record.get('pii_detected', {}).keys())
            summary_data.append({
                'Record': i,
                'URL': record.get('url', '')[:40] + '...',
                'Original (bytes)': record.get('original_length', 0),
                'Cleaned (bytes)': record.get('cleaned_length', 0),
                'PII Types': ', '.join(pii_types) if pii_types else 'None'
            })
        
        st.dataframe(pd.DataFrame(summary_data), use_container_width=True)

# PAGE: About
elif page == "ℹ️ About":
    st.header("About This Pipeline")
    
    st.markdown("""
    ### Real-Time Data Cleaning Pipeline
    
    This dashboard displays results from the data cleaning pipeline demo that processes medical and healthcare data.
    
    #### Features:
    - **HTML Cleaning:** Removes HTML tags and normalizes content
    - **Metadata Extraction:** Extracts titles, paragraphs, and headers
    - **PII Detection:** Identifies sensitive information (SSN, Email, Phone, Credit Card)
    - **Automatic Redaction:** Masks detected PII automatically
    
    #### Supported PII Types:
    - 🔐 Social Security Numbers (SSN): `XXX-XX-XXXX`
    - 📧 Email Addresses: `user@example.com`
    - 📱 Phone Numbers: `(XXX) XXX-XXXX`
    - 💳 Credit Card Numbers: `XXXX-XXXX-XXXX-XXXX`
    
    #### Technology Stack:
    - **Backend:** Python, Spark, SparkNLP
    - **Streaming:** Apache Kafka
    - **Storage:** Parquet Format
    - **Frontend:** Streamlit
    
    #### How to Run:
    ```bash
    # Run the demo
    python demo.py
    
    # Start the dashboard
    streamlit run dashboard.py
    ```
    
    #### Data Flow:
    ```
    Raw Data → HTML Cleaning → Metadata Extraction → PII Detection → Redaction → Output
    ```
    """)
    
    st.divider()
    
    st.info("📝 Last updated: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

# Footer
st.divider()
st.markdown("""
<center style="color: gray; font-size: 0.8rem;">
Real-Time Data Cleaning Pipeline Dashboard | Apache Spark • SparkNLP • Kafka
</center>
""", unsafe_allow_html=True)
