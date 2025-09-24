#!/usr/bin/env python3
"""
Streamlit Web Application for Web Scraper
=========================================

A beautiful web interface for extracting main points from webpages.
Users can input URLs and get AI-powered content summaries.
"""

import streamlit as st
import time
from web_scraper import WebScraper
import re
from urllib.parse import urlparse

# Page configuration
st.set_page_config(
    page_title="Web Content Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .stAlert > div {
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .highlight-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 1rem 0;
    }
    .stat-container {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
    }
    .point-item {
        background-color: #ffffff;
        padding: 1.2rem;
        border-radius: 0.8rem;
        margin: 0.8rem 0;
        border-left: 4px solid #28a745;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        color: #2c3e50;
        font-size: 1rem;
        line-height: 1.6;
    }
    .point-item strong {
        color: #28a745;
        font-weight: 700;
        margin-right: 0.5rem;
    }
    .point-item:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        transition: all 0.3s ease;
    }
</style>
""", unsafe_allow_html=True)

def is_valid_url(url):
    """Check if the URL is valid."""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False

def format_url(url):
    """Format URL to ensure it has proper protocol."""
    if not url.startswith(('http://', 'https://')):
        return 'https://' + url
    return url

def get_color_scheme(theme):
    """Get color scheme based on theme selection."""
    schemes = {
        "Green (Default)": {"border": "#28a745", "number": "#28a745", "bg": "#ffffff"},
        "Blue": {"border": "#007bff", "number": "#007bff", "bg": "#f8fbff"},
        "Purple": {"border": "#6f42c1", "number": "#6f42c1", "bg": "#faf9ff"},
        "Orange": {"border": "#fd7e14", "number": "#fd7e14", "bg": "#fff9f5"},
        "Red": {"border": "#dc3545", "number": "#dc3545", "bg": "#fff5f5"}
    }
    return schemes.get(theme, schemes["Green (Default)"])

def display_main_points(points, color_theme="Green (Default)", user_query=""):
    """Display main points in a formatted way with customizable colors."""
    colors = get_color_scheme(color_theme)
    
    # Create subtitle based on whether user provided a query
    if user_query.strip():
        subtitle = f"Insights focused on: <em>'{user_query[:100]}{'...' if len(user_query) > 100 else ''}'</em>"
        icon = "🔍"
    else:
        subtitle = "Main insights extracted from the webpage content"
        icon = "🎯"
    
    st.markdown(f"""
    <div style="text-align: center; margin: 2rem 0 1.5rem 0;">
        <h3 style="color: {colors['border']}; font-size: 1.8rem; font-weight: 600; margin-bottom: 0.5rem;">
            {icon} Key Highlights
        </h3>
        <p style="color: #666; font-size: 0.9rem; margin: 0;">
            {subtitle}
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    for i, point in enumerate(points, 1):
        st.markdown(f"""
        <div style="
            background-color: {colors['bg']};
            padding: 1.2rem;
            border-radius: 0.8rem;
            margin: 0.8rem 0;
            border-left: 4px solid {colors['border']};
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            color: #2c3e50;
            font-size: 1rem;
            line-height: 1.6;
            transition: all 0.3s ease;
        ">
            <strong style="color: {colors['number']}; font-weight: 700; margin-right: 0.5rem;">{i}.</strong> {point}
        </div>
        """, unsafe_allow_html=True)

def display_statistics(stats):
    """Display content statistics in columns."""
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="stat-container">
            <h3 style="color: #1f77b4; margin: 0;">📄 {stats['word_count']:,}</h3>
            <p style="margin: 0; color: #666;">Words</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="stat-container">
            <h3 style="color: #ff7f0e; margin: 0;">📝 {stats['sentence_count']:,}</h3>
            <p style="margin: 0; color: #666;">Sentences</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="stat-container">
            <h3 style="color: #2ca02c; margin: 0;">⏱️ {stats['estimated_reading_time']}</h3>
            <p style="margin: 0; color: #666;">Reading Time</p>
        </div>
        """, unsafe_allow_html=True)

def main():
    """Main Streamlit application."""
    
    # Header
    st.markdown('<h1 class="main-header">🔍 Web Content Analyzer</h1>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; color: #666; margin-bottom: 2rem;">
        Extract targeted insights from any webpage based on your specific interests using AI-powered analysis
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("## ⚙️ Settings")
        
        # Number of points to extract
        num_points = st.slider(
            "Number of main points to extract",
            min_value=3,
            max_value=15,
            value=5,
            help="Choose how many key points you want to extract from the webpage"
        )
        
        # Color theme selector
        color_theme = st.selectbox(
            "Choose highlight color theme",
            ["Green (Default)", "Blue", "Purple", "Orange", "Red"],
            help="Select a color theme for the key highlights"
        )
        
        st.markdown("---")
        
        # Examples section
        st.markdown("## 💡 Try These Examples")
        example_urls = [
            "https://en.wikipedia.org/wiki/Artificial_intelligence",
            "https://en.wikipedia.org/wiki/Climate_change",
            "https://en.wikipedia.org/wiki/Space_exploration",
            "https://techcrunch.com",
            "https://www.bbc.com/news"
        ]
        
        for url in example_urls:
            if st.button(f"📄 {url.split('/')[-1].replace('_', ' ').title()}", key=url):
                st.session_state.example_url = url
        
        st.markdown("---")
        st.markdown("## ℹ️ How It Works")
        st.markdown("""
        1. **Fetch**: Downloads webpage content
        2. **Clean**: Removes ads, navigation, etc.
        3. **Target**: Focuses on your specific query
        4. **Analyze**: Uses NLP to score relevance
        5. **Extract**: Selects the most relevant points
        6. **Present**: Shows targeted results
        """)
        
        st.markdown("---")
        st.markdown("## 💡 Example Queries")
        st.markdown("""
        - "What are the benefits and risks?"
        - "How does this technology work?"
        - "What are the main features?"
        - "What are the costs involved?"
        - "Who is the target audience?"
        """)
    
    # Main input area
    url_input = st.text_input(
        "🌐 Enter Website URL",
        placeholder="https://example.com or just example.com",
        value=st.session_state.get('example_url', ''),
        help="Enter any website URL to analyze its content"
    )
    
    # User query/prompt input
    user_query = st.text_area(
        "💭 What are you interested in learning? (Optional)",
        placeholder="e.g., 'What are the main benefits and risks?', 'How does this technology work?', 'What are the key features?'",
        height=100,
        help="Describe what specific aspects you want to learn about from this webpage. Leave empty for general analysis."
    )
    
    # Clear example URL after use
    if 'example_url' in st.session_state:
        del st.session_state.example_url
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        analyze_button = st.button(
            "🚀 Analyze Content",
            type="primary",
            use_container_width=True
        )
    
    # Process the URL when button is clicked
    if analyze_button and url_input:
        # Validate and format URL
        formatted_url = format_url(url_input.strip())
        
        if not is_valid_url(formatted_url):
            st.error("❌ Please enter a valid URL (e.g., https://example.com)")
            return
        
        # Show processing message
        with st.spinner(f"🔄 Analyzing content from {formatted_url}..."):
            try:
                # Initialize scraper
                scraper = WebScraper()
                
                # Progress bar simulation
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                status_text.text("Fetching webpage...")
                progress_bar.progress(25)
                time.sleep(0.5)
                
                status_text.text("Extracting content...")
                progress_bar.progress(50)
                
                # Get summary
                summary = scraper.get_page_summary(formatted_url, num_points, user_query.strip())
                
                if user_query.strip():
                    status_text.text("Analyzing content for your specific query...")
                else:
                    status_text.text("Analyzing main points...")
                progress_bar.progress(75)
                time.sleep(0.5)
                
                status_text.text("Finalizing results...")
                progress_bar.progress(100)
                time.sleep(0.3)
                
                # Clear progress indicators
                progress_bar.empty()
                status_text.empty()
                
                if summary['success']:
                    # Display results
                    st.success("✅ Analysis completed successfully!")
                    
                    # Title section
                    st.markdown(f"""
                    <div class="highlight-box">
                        <h2 style="margin: 0; color: #1f77b4;">📄 {summary['title']}</h2>
                        <p style="margin: 0.5rem 0 0 0; color: #666;">
                            <strong>Source:</strong> <a href="{formatted_url}" target="_blank">{formatted_url}</a>
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Statistics
                    st.markdown("---")
                    display_statistics(summary['statistics'])
                    
                    # Main points
                    st.markdown("---")
                    if summary['main_points']:
                        display_main_points(summary['main_points'], color_theme, user_query)
                        
                        # Download option
                        st.markdown("---")
                        
                        # Create downloadable content
                        download_content = f"""
# {summary['title']}
Source: {formatted_url}

## Statistics
- Words: {summary['statistics']['word_count']:,}
- Sentences: {summary['statistics']['sentence_count']:,}
- Reading Time: {summary['statistics']['estimated_reading_time']}

## Key Points

"""
                        for i, point in enumerate(summary['main_points'], 1):
                            download_content += f"{i}. {point}\n\n"
                        
                        st.download_button(
                            label="📥 Download Analysis",
                            data=download_content,
                            file_name=f"analysis_{formatted_url.split('//')[-1].replace('/', '_')}.txt",
                            mime="text/plain"
                        )
                    else:
                        st.warning("⚠️ No main points could be extracted from this webpage.")
                        
                else:
                    st.error(f"❌ Error analyzing webpage: {summary['error']}")
                    st.info("""
                    **Possible reasons:**
                    - The website blocks automated requests
                    - The page requires JavaScript to load content
                    - Network connectivity issues
                    - Invalid or unreachable URL
                    """)
                    
            except Exception as e:
                st.error(f"❌ An unexpected error occurred: {str(e)}")
    
    elif analyze_button and not url_input:
        st.warning("⚠️ Please enter a URL to analyze.")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; font-size: 0.8rem;">
        Built with ❤️ using Streamlit • 
        <a href="https://github.com" target="_blank">View Source</a>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main() 