"""
Provider Data Validation Agent
Streamlit application for validating provider data against NPI registry
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os
import io
from datetime import datetime
from validate import validate_providers, get_validation_summary
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch


# Page configuration
st.set_page_config(
    page_title="Provider Data Validation Agent",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .status-verified {
        color: #28a745;
        font-weight: bold;
    }
    .status-review {
        color: #ffc107;
        font-weight: bold;
    }
    .status-invalid {
        color: #dc3545;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-header">🏥 Provider Data Validation Agent</h1>', unsafe_allow_html=True)

# Sidebar
st.sidebar.header("📋 Instructions")
st.sidebar.markdown("""
1. Upload a CSV file with provider data
2. Columns required: Name, Specialty, Address
3. Click 'Validate Providers' to check against NPI registry
4. View results and download validated data
5. Generate PDF report if needed
""")

# Initialize session state
if 'validated_df' not in st.session_state:
    st.session_state.validated_df = None
if 'original_df' not in st.session_state:
    st.session_state.original_df = None

# File upload section
st.header("📤 Upload Provider Data")
uploaded_file = st.file_uploader(
    "Choose a CSV file",
    type=['csv'],
    help="Upload a CSV file with columns: Name, Specialty, Address"
)

if uploaded_file is not None:
    try:
        # Read the CSV file
        df = pd.read_csv(uploaded_file)
        
        # Validate required columns
        required_columns = ['Name', 'Specialty', 'Address']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            st.error(f"❌ Missing required columns: {', '.join(missing_columns)}")
            st.info("Please ensure your CSV has columns: Name, Specialty, Address")
        else:
            st.success(f"✅ File loaded successfully! Found {len(df)} providers.")
            
            # Display preview
            with st.expander("📊 Preview Data"):
                st.dataframe(df.head(10), use_container_width=True)
            
            # Store original dataframe
            st.session_state.original_df = df
            
            # Validation button
            if st.button("🔍 Validate Providers", type="primary", use_container_width=True):
                with st.spinner("Validating providers against NPI registry..."):
                    # Validate providers
                    validated_df = validate_providers(df)
                    st.session_state.validated_df = validated_df
                    st.success("✅ Validation complete!")
                    st.rerun()
    
    except Exception as e:
        st.error(f"❌ Error reading file: {str(e)}")

# Display results if validation is complete
if st.session_state.validated_df is not None:
    validated_df = st.session_state.validated_df
    
    st.header("📊 Validation Results")
    
    # Summary statistics
    summary = get_validation_summary(validated_df)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Providers", summary["total"])
    with col2:
        st.metric("✅ Verified", summary["verified"], delta=f"{summary['verified']/summary['total']*100:.1f}%")
    with col3:
        st.metric("⚠️ Review", summary["review"], delta=f"{summary['review']/summary['total']*100:.1f}%")
    with col4:
        st.metric("❌ Invalid", summary["invalid"], delta=f"{summary['invalid']/summary['total']*100:.1f}%")
    
    st.metric("Average Confidence Score", f"{summary['avg_confidence']}%")
    
    # Status distribution chart
    st.subheader("📈 Status Distribution")
    status_counts = validated_df["Status"].value_counts()
    
    fig, ax = plt.subplots(figsize=(10, 6))
    colors_map = {'Verified': '#28a745', 'Review': '#ffc107', 'Invalid': '#dc3545'}
    bars = ax.bar(status_counts.index, status_counts.values, 
                  color=[colors_map.get(status, '#6c757d') for status in status_counts.index])
    ax.set_xlabel('Status', fontsize=12)
    ax.set_ylabel('Count', fontsize=12)
    ax.set_title('Provider Validation Status Distribution', fontsize=14, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}',
                ha='center', va='bottom', fontsize=11, fontweight='bold')
    
    plt.tight_layout()
    st.pyplot(fig)
    
    # Confidence score distribution
    st.subheader("📊 Confidence Score Distribution")
    fig2, ax2 = plt.subplots(figsize=(10, 6))
    ax2.hist(validated_df["Confidence Score"], bins=20, color='#1f77b4', edgecolor='black', alpha=0.7)
    ax2.set_xlabel('Confidence Score (%)', fontsize=12)
    ax2.set_ylabel('Frequency', fontsize=12)
    ax2.set_title('Confidence Score Distribution', fontsize=14, fontweight='bold')
    ax2.grid(axis='y', alpha=0.3)
    ax2.axvline(summary['avg_confidence'], color='red', linestyle='--', linewidth=2, 
                label=f'Average: {summary["avg_confidence"]}%')
    ax2.legend()
    plt.tight_layout()
    st.pyplot(fig2)
    
    # Results table
    st.subheader("📋 Detailed Results")
    
    # Format status column with emojis
    display_df = validated_df.copy()
    status_emoji_map = {
        'Verified': '✅ Verified',
        'Review': '⚠️ Review',
        'Invalid': '❌ Invalid'
    }
    display_df['Status'] = display_df['Status'].map(status_emoji_map)
    
    # Style the dataframe
    st.dataframe(
        display_df.style.format({
            'Confidence Score': '{:.2f}%',
            'Match Score': '{:.3f}'
        }),
        use_container_width=True,
        height=400
    )
    
    # Download section
    st.header("💾 Download Results")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Download CSV
        csv = validated_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Validated CSV",
            data=csv,
            file_name=f"validated_providers_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    with col2:
        # Generate PDF Report
        if st.button("📄 Generate PDF Report", use_container_width=True):
            try:
                # Create PDF
                buffer = io.BytesIO()
                doc = SimpleDocTemplate(buffer, pagesize=letter)
                elements = []
                
                # Styles
                styles = getSampleStyleSheet()
                title_style = styles['Title']
                heading_style = styles['Heading2']
                normal_style = styles['Normal']
                
                # Title
                title = Paragraph("Provider Data Validation Report", title_style)
                elements.append(title)
                elements.append(Spacer(1, 0.2*inch))
                
                # Report date
                date_text = f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                elements.append(Paragraph(date_text, normal_style))
                elements.append(Spacer(1, 0.3*inch))
                
                # Summary section
                elements.append(Paragraph("Summary", heading_style))
                elements.append(Spacer(1, 0.1*inch))
                
                summary_data = [
                    ['Metric', 'Value'],
                    ['Total Providers', str(summary['total'])],
                    ['Verified', str(summary['verified'])],
                    ['Review', str(summary['review'])],
                    ['Invalid', str(summary['invalid'])],
                    ['Average Confidence Score', f"{summary['avg_confidence']}%"]
                ]
                
                summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
                summary_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTSIZE', (0, 1), (-1, -1), 10),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
                ]))
                elements.append(summary_table)
                elements.append(Spacer(1, 0.3*inch))
                
                # Detailed results section
                elements.append(Paragraph("Detailed Results", heading_style))
                elements.append(Spacer(1, 0.1*inch))
                
                # Prepare data for table
                pdf_df = validated_df.copy()
                pdf_data = [pdf_df.columns.tolist()] + pdf_df.values.tolist()
                
                # Limit rows for PDF (first 50)
                if len(pdf_data) > 51:
                    pdf_data = pdf_data[:51]
                    elements.append(Paragraph(f"Showing first 50 of {len(validated_df)} providers", normal_style))
                    elements.append(Spacer(1, 0.1*inch))
                
                results_table = Table(pdf_data, colWidths=[1.5*inch, 1*inch, 2*inch, 1*inch, 1*inch, 1*inch, 1*inch])
                results_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTSIZE', (0, 1), (-1, -1), 8),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ]))
                elements.append(results_table)
                
                # Build PDF
                doc.build(elements)
                buffer.seek(0)
                
                # Download button
                st.download_button(
                    label="📥 Download PDF Report",
                    data=buffer,
                    file_name=f"validation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
                
                st.success("✅ PDF report generated successfully!")
            
            except Exception as e:
                st.error(f"❌ Error generating PDF: {str(e)}")

# Load sample data option
st.sidebar.header("📁 Sample Data")
if st.sidebar.button("Load Sample Data"):
    try:
        sample_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "provider_data.csv")
        if os.path.exists(sample_path):
            sample_df = pd.read_csv(sample_path)
            st.session_state.original_df = sample_df
            st.success("✅ Sample data loaded! Click 'Validate Providers' to proceed.")
            st.rerun()
        else:
            st.sidebar.warning("⚠️ Sample data file not found. Please upload a CSV file instead.")
    except Exception as e:
        st.sidebar.error(f"Error loading sample data: {str(e)}")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("**Provider Data Validation Agent**")
st.sidebar.markdown("Version 1.0")

