"""
Interactive COVID-19 Research Dashboard

Streamlit application for analyzing CORD-19 research dataset with interactive visualizations.

This app provides an user-friendly interface for exploring COVID-19 publication data,
featuring multiple analysis views and customizable visualizations.

Author: Generated for PLP Week 8 Assignment
Created: 2025
Purpose: Demonstrate interactive data visualization with Streamlit framework

Features:
- Real-time data exploration through multiple tabs
- Interactive sliders and filters
- Dynamic matplotlib visualizations
- Responsive web interface
- Cached data loading for performance
"""

# Standard library imports
import warnings

# Third-party imports
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from collections import Counter
from wordcloud import WordCloud

# Suppress warnings from pandas/matplotlib for cleaner output
warnings.filterwarnings('ignore')

# Configure Streamlit page settings
# Fix: Using emoji icon directly instead of font-awesome reference
st.set_page_config(
    page_title="COVID-19 Research Analysis",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Main app title and description with emojis for visual appeal
st.title("🔬 COVID-19 Research Paper Dataset Analysis")
st.markdown("""
Welcome to the **interactive COVID-19 Research Dashboard**! 🏥📊

This dashboard analyzes the CORD-19 dataset to provide insights into global COVID-19 research publications.
Navigate through different tabs to explore publication trends, journal analysis, and text patterns.
""")

@st.cache_data
def load_and_process_data():
    """
    Load and preprocess the CORD-19 dataset with caching for performance.

    This function handles the complete data pipeline:
    1. Load raw CSV data
    2. Select essential columns for analysis
    3. Handle missing values systematically
    4. Transform date columns and derive new features

    Returns:
        pd.DataFrame: Cleaned and transformed dataset ready for analysis

    Note: Uses @st.cache_data to prevent reprocessing on app reruns
    """
    # Load the large dataset with memory optimization
    try:
        metadata_df = pd.read_csv('metadata.csv', low_memory=False)
    except FileNotFoundError:
        raise FileNotFoundError("metadata.csv not found. Please ensure the file is in the project root.")

    # Essential columns for research analysis
    essential_columns = ['cord_uid', 'title', 'abstract', 'publish_time', 'authors', 'journal']

    # Clean data - handle missing values appropriately
    cleaned_df = metadata_df[essential_columns].copy()
    critical_columns = ['title', 'abstract', 'publish_time']
    cleaned_df = cleaned_df.dropna(subset=critical_columns)

    # Fill missing values in non-critical columns
    cleaned_df['authors'] = cleaned_df['authors'].fillna('Unknown')
    cleaned_df['journal'] = cleaned_df['journal'].fillna('Unknown')

    # Data transformations for analysis
    cleaned_df['publish_time'] = pd.to_datetime(cleaned_df['publish_time'], format='mixed', errors='coerce')
    cleaned_df['publication_year'] = cleaned_df['publish_time'].dt.year
    cleaned_df['abstract_word_count'] = cleaned_df['abstract'].str.split().str.len()
    cleaned_df['title_word_count'] = cleaned_df['title'].str.split().str.len()

    return cleaned_df

# Load data
try:
    df = load_and_process_data()
    st.success("✅ Data loaded successfully!")
except Exception as e:
    st.error(f"❌ Error loading data: {e}")
    st.stop()

# Sidebar for navigation
st.sidebar.title("📊 Analysis Options")

# Analysis section
tab1, tab2, tab3, tab4 = st.tabs(["📈 Overview", "📊 Publications", "📰 Journals", "☁️ Word Analysis"])

with tab1:
    st.header("Dataset Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Papers", f"{len(df):,}")

    with col2:
        years_range = f"{df['publication_year'].min()}-{df['publication_year'].max()}"
        st.metric("Publication Period", years_range)

    with col3:
        avg_abstract_words = int(df['abstract_word_count'].mean())
        st.metric("Avg Abstract Words", f"{avg_abstract_words}")

    st.subheader("Sample Publications")
    num_samples = st.slider("Number of samples to show", 5, 20, 10, key="sample_slider")
    st.dataframe(df[['title', 'authors', 'publication_year', 'journal']].sample(num_samples))

    st.subheader("Dataset Information")
    st.write(f"**Total columns:** {len(df.columns)}")
    st.write("**Cleaned missing values:** No missing values in critical columns")
    st.write("**Data types:**")
    col_types = df.dtypes.to_dict()
    for col, dtype in col_types.items():
        st.write(f"- {col}: {dtype}")

with tab2:
    st.header("Publication Trends")

    # Publications by year
    year_counts = df['publication_year'].value_counts().sort_index()

    st.subheader("Publications Over Time")
    st.line_chart(year_counts)

    # Interactive plot
    st.subheader("Publications by Year")
    st.bar_chart(year_counts)

    # Year selector
    selected_years = st.multiselect(
        "Filter by years:",
        options=year_counts.index.tolist(),
        default=year_counts.index.tolist()[:5]  # Default to first 5 years
    )

    if selected_years:
        filtered_counts = year_counts[year_counts.index.isin(selected_years)]
        st.write(filtered_counts)

with tab3:
    st.header("Top Publishing Journals")

    # Slider for number of top journals to show
    top_n = st.slider("Number of top journals to display", 5, 20, 10)

    journal_counts = df['journal'].value_counts().head(top_n)

    # Bar chart
    fig, ax = plt.subplots(figsize=(12, 8))
    journal_counts.plot(kind='barh', color='skyblue', ax=ax)
    ax.set_title('Top Publishing Journals for COVID-19 Research')
    ax.set_xlabel('Number of Publications')
    ax.set_ylabel('Journal')
    ax.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    st.pyplot(fig)

    # Table view
    st.subheader("Top Journals Data")
    st.dataframe(journal_counts)

with tab4:
    st.header("Title Word Analysis")

    st.subheader("Word Frequency")
    # Word analysis
    all_titles = ' '.join(df['title'].dropna()).lower()
    words = all_titles.split()

    # Remove stop words (basic list)
    stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were'}
    filtered_words = [word for word in words if word not in stop_words and len(word) > 2]
    word_counts = Counter(filtered_words)

    # Slider for top words
    top_word_n = st.slider("Number of top words to display", 10, 50, 20)
    most_common_words = word_counts.most_common(top_word_n)

    # Bar chart for word frequencies
    fig, ax = plt.subplots(figsize=(12, 8))
    words_list, freq_list = zip(*most_common_words)
    ax.barh(range(len(words_list)), freq_list, color='green')
    ax.set_yticks(range(len(words_list)))
    ax.set_yticklabels([f'{word} ({freq})' for word, freq in most_common_words])
    ax.set_title('Most Frequent Words in COVID-19 Paper Titles')
    ax.set_xlabel('Frequency')
    ax.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    st.pyplot(fig)

    # Word Cloud
    st.subheader("Word Cloud")
    text = ' '.join(df['title'].dropna())
    wordcloud = WordCloud(width=800, height=400, background_color='white', max_words=100).generate(text.lower())

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.imshow(wordcloud, interpolation='bilinear')
    ax.axis('off')
    ax.set_title('Word Cloud of COVID-19 Paper Titles')
    st.pyplot(fig)

# Footer
st.markdown("---")
st.markdown("Built with Streamlit | CORD-19 Dataset Analysis")

if __name__ == "__main__":
    st.write("Run with: `streamlit run streamlit_app.py`")
