# Web Scraper and Main Points Extractor

A Python script that scrapes content from webpages and automatically extracts the main points using natural language processing techniques.

## Features

🌐 **Web Scraping**: Fetches and parses HTML content from any webpage  
🎯 **Main Points Extraction**: Uses NLP to identify and extract key sentences  
📊 **Content Analysis**: Provides statistics like word count, reading time, etc.  
🧹 **Smart Content Filtering**: Removes navigation, ads, and irrelevant content  
⚡ **Fast Processing**: Efficient text processing and sentence scoring  
🛡️ **Error Handling**: Graceful handling of network issues and parsing errors  
🖥️ **Streamlit Web Interface**: Beautiful, user-friendly web application  
📥 **Export Results**: Download analysis results as text files  

## Installation

1. **Clone or download the files**:
   ```bash
   # You should have these files:
   # - web_scraper.py
   # - requirements.txt
   # - example_usage.py
   # - README.md
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **That's it!** The script will automatically download required NLTK data on first run.

## Quick Start

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Launch the web app** (Recommended):
   ```bash
   streamlit run streamlit_app.py
   ```
   
   This opens a beautiful web interface in your browser!

3. **Or use command line**:
   ```bash
   python web_scraper.py
   ```

## Usage

### 🌐 Streamlit Web App (Recommended)

**Launch the web interface**:
```bash
streamlit run streamlit_app.py
```

This opens a beautiful web interface where you can:
- Input URLs through a user-friendly form
- Adjust the number of key points to extract
- View results with rich formatting and statistics
- Download analysis results
- Try example URLs with one click

### Command Line Usage

**Basic usage**:
```bash
python web_scraper.py
```
Then enter a URL when prompted.

**With URL as argument**:
```bash
python web_scraper.py https://example.com
```

**Specify number of main points**:
```bash
python web_scraper.py https://example.com 7
```

### Interactive Mode

Run the script without arguments for interactive mode:
```bash
python web_scraper.py
```

You'll be prompted to:
- Enter the URL to scrape
- Specify how many main points to extract (default: 5)

### Programmatic Usage

```python
from web_scraper import WebScraper

# Create scraper instance
scraper = WebScraper()

# Get webpage summary
summary = scraper.get_page_summary("https://example.com", num_points=5)

if summary['success']:
    print(f"Title: {summary['title']}")
    print(f"Main points: {len(summary['main_points'])}")
    
    for i, point in enumerate(summary['main_points'], 1):
        print(f"{i}. {point}")
else:
    print(f"Error: {summary['error']}")
```

## Example Output

```
================================================================================
📄 WEBPAGE ANALYSIS
================================================================================
🔗 URL: https://en.wikipedia.org/wiki/Machine_learning
📝 Title: Machine learning - Wikipedia
📊 Statistics: 2847 words, 187 sentences, ~14 minutes reading time

🎯 MAIN POINTS (5 key insights):
--------------------------------------------------------------------------------
1. Machine learning is a method of data analysis that automates analytical 
   model building using algorithms that iteratively learn from data.

2. Machine learning algorithms build a model based on training data in order 
   to make predictions or decisions without being explicitly programmed.

3. The study of mathematical optimization delivers methods, theory and 
   application domains to the field of machine learning.

4. Machine learning approaches are traditionally divided into three broad 
   categories: supervised learning, unsupervised learning, and reinforcement learning.

5. Applications range from email filtering to computer vision, where it is 
   difficult or unfeasible to develop conventional algorithms.

================================================================================
```

## How It Works

### 1. Web Scraping
- Uses `requests` to fetch webpage content
- Parses HTML with `BeautifulSoup`
- Removes navigation, ads, and irrelevant elements
- Extracts main content intelligently

### 2. Text Processing
- Cleans and normalizes text content
- Removes URLs, email addresses, and extra whitespace
- Splits content into sentences using NLTK

### 3. Main Points Extraction
- **Word Frequency Analysis**: Identifies important words by frequency
- **Sentence Scoring**: Scores sentences based on:
  - Important word density
  - Sentence length (optimal range)
  - Position in text (earlier = slight boost)
  - Readability score
- **Smart Selection**: Selects top-scoring sentences while maintaining original order

### 4. Content Analysis
- Calculates reading statistics
- Estimates reading time (200 words/minute)
- Provides formatted, user-friendly output

## Advanced Usage

### Custom Analysis

```python
# Get just the raw content for custom processing
scraper = WebScraper()
title, content = scraper.fetch_webpage("https://example.com")

# Extract different numbers of points
points_3 = scraper.extract_main_points(content, 3)
points_10 = scraper.extract_main_points(content, 10)
```

### Batch Processing

```python
urls = [
    "https://site1.com",
    "https://site2.com", 
    "https://site3.com"
]

scraper = WebScraper()
results = []

for url in urls:
    summary = scraper.get_page_summary(url, num_points=3)
    results.append(summary)
```

## Configuration

The scraper can be customized by modifying the `WebScraper` class:

- **User Agent**: Change the browser identification
- **Content Selectors**: Modify which HTML elements to prioritize
- **Scoring Algorithm**: Adjust sentence scoring factors
- **Text Cleaning**: Customize text preprocessing rules

## Troubleshooting

**Common Issues**:

1. **"No content found"**: The webpage might be JavaScript-heavy or have unusual structure
2. **Connection errors**: Check internet connection and URL validity
3. **NLTK data missing**: The script auto-downloads required data on first run

**Tips**:
- Use full URLs including `https://`
- Some sites block automated requests - this is normal
- For JavaScript-heavy sites, consider using `selenium` instead

## Requirements

- Python 3.7+
- Internet connection
- Dependencies listed in `requirements.txt`

## Examples

Run the example script to see different usage patterns:
```bash
python example_usage.py
```

## License

This project is open source and available for educational and personal use. 