#!/usr/bin/env python3
"""
Web Scraper and Main Points Extractor
====================================

This script scrapes content from a webpage and extracts the main points
using text processing and summarization techniques.

Features:
- Scrapes webpage content using requests and BeautifulSoup
- Extracts and cleans text content
- Identifies main points using frequency analysis and sentence scoring
- Handles errors gracefully
- Provides formatted output

Requirements:
- requests
- beautifulsoup4
- nltk
- textstat
"""

import requests
from bs4 import BeautifulSoup
import re
import sys
from collections import Counter
from urllib.parse import urljoin, urlparse
import nltk
import textstat
from typing import List, Dict, Tuple

class WebScraper:
    def __init__(self):
        """Initialize the web scraper with default settings."""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        # Download required NLTK data
        self._download_nltk_data()
    
    def _download_nltk_data(self):
        """Download required NLTK data with fallback for different versions."""
        required_data = [
            ('tokenizers/punkt_tab', 'punkt_tab'),
            ('tokenizers/punkt', 'punkt'),
            ('corpora/stopwords', 'stopwords')
        ]
        
        for resource_path, download_name in required_data:
            try:
                nltk.data.find(resource_path)
            except LookupError:
                try:
                    print(f"Downloading NLTK {download_name}...")
                    nltk.download(download_name, quiet=True)
                except Exception as e:
                    print(f"Warning: Could not download {download_name}: {e}")
                    continue
    
    def fetch_webpage(self, url: str) -> Tuple[str, str]:
        """
        Fetch webpage content.
        
        Args:
            url (str): The URL to scrape
            
        Returns:
            Tuple[str, str]: (title, content) of the webpage
        """
        try:
            print(f"Fetching content from: {url}")
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract title
            title = soup.find('title')
            title = title.text.strip() if title else "No title found"
            
            # Remove script, style, and citation elements
            for script in soup(["script", "style", "nav", "footer", "header", "aside", 
                               ".navbox", ".reflist", ".citation", ".reference", 
                               ".infobox", ".sidebar", ".metadata"]):
                script.decompose()
            
            # Remove Wikipedia-specific citation elements
            for cite in soup.find_all(['sup', 'span'], class_=lambda x: x and ('reference' in x or 'citation' in x)):
                cite.decompose()
            
            # Remove reference sections and bibliographies
            reference_patterns = [
                'reference', 'bibliography', 'external', 'further', 'see_also', 
                'citations', 'sources', 'links', 'resources', 'notes'
            ]
            for section in soup.find_all(['div', 'section', 'aside'], {'id': lambda x: x and any(ref in x.lower() for ref in reference_patterns)}):
                section.decompose()
            
            # Remove reference lists and link sections
            reference_classes = [
                'reflist', 'references', 'bibliography', 'citations', 'sources',
                'external-links', 'see-also', 'further-reading', 'resources',
                'links', 'notes', 'footnotes'
            ]
            for reflist in soup.find_all(class_=lambda x: x and any(ref in x.lower() for ref in reference_classes)):
                reflist.decompose()
            
            # Remove specific reference section headings and their content
            reference_headings = [
                'reference', 'external link', 'see also', 'further reading', 
                'sources', 'notes', 'bibliography', 'citations', 'links',
                'resources', 'footnotes', 'works cited'
            ]
            for heading in soup.find_all(['h2', 'h3', 'h4'], string=lambda text: text and any(ref in text.lower() for ref in reference_headings)):
                # Remove the heading and all following content until next heading
                current = heading
                while current:
                    next_sibling = current.find_next_sibling()
                    current.decompose()
                    current = next_sibling
                    if current and current.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                        break
            
            # Remove lists that are likely to contain links or references
            for ul in soup.find_all('ul'):
                list_text = ul.get_text()
                if any(pattern in list_text.lower() for pattern in ['http', 'www.', '.com', '.org', 'retrieved', 'archived']):
                    ul.decompose()
            
            # Remove tables that might contain reference data
            for table in soup.find_all('table', class_=lambda x: x and any(ref in x.lower() for ref in ['references', 'citations', 'infobox'])):
                table.decompose()
            
            # Extract main content
            content_selectors = [
                '#mw-content-text',  # Wikipedia main content
                '.mw-parser-output',  # Wikipedia article content
                'main', 'article', '.content', '#content', 
                '.post-content', '.entry-content', '.article-content'
            ]
            
            main_content = None
            for selector in content_selectors:
                main_content = soup.select_one(selector)
                if main_content:
                    break
            
            if not main_content:
                main_content = soup.find('body')
            
            if main_content:
                text = main_content.get_text(separator='\n', strip=True)
            else:
                text = soup.get_text(separator='\n', strip=True)
            
            # Clean up the text
            text = self._clean_text(text)
            
            return title, text
            
        except requests.RequestException as e:
            raise Exception(f"Error fetching webpage: {e}")
        except Exception as e:
            raise Exception(f"Error parsing webpage: {e}")
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text content."""
        # Remove citations and references
        text = re.sub(r'Retrieved \d{1,2} \w+ \d{4}\.?', '', text)
        text = re.sub(r'\[\d+\]', '', text)  # Remove [1], [2], etc.
        text = re.sub(r'\^ ?[a-z]?', '', text)  # Remove ^ citations
        text = re.sub(r'\[citation needed\]', '', text)
        text = re.sub(r'\[edit\]', '', text)
        
        # Remove academic citations and references
        text = re.sub(r'ISBN \d+-\d+-\d+-\d+', '', text)
        text = re.sub(r'doi:\S+', '', text)
        text = re.sub(r'PMID \d+', '', text)
        text = re.sub(r'OCLC \d+', '', text)
        text = re.sub(r'arXiv:\S+', '', text)
        
        # Remove URLs and links
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        text = re.sub(r'www\.\S+', '', text)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        # Remove Wikipedia-specific patterns
        text = re.sub(r'Jump to navigation', '', text)
        text = re.sub(r'Jump to search', '', text)
        text = re.sub(r'Coordinates:', '', text)
        text = re.sub(r'From Wikipedia, the free encyclopedia', '', text)
        
        # Remove date patterns that are likely references
        text = re.sub(r'\d{1,2} \w+ \d{4}\.?(?:\s*Retrieved)?', '', text)
        text = re.sub(r'\(\d{4}-\d{2}-\d{2}\)', '', text)
        
        # Remove common reference indicators
        text = re.sub(r'pp?\.\s*\d+', '', text)  # page numbers
        text = re.sub(r'vol\.\s*\d+', '', text)  # volume numbers
        text = re.sub(r'no\.\s*\d+', '', text)   # issue numbers
        
        # Remove archived links
        text = re.sub(r'Archived from the original on.*?\.', '', text)
        text = re.sub(r'Archived \d{1,2} \w+ \d{4}', '', text)
        
        # Remove extra whitespace and normalize line breaks
        text = re.sub(r'\n\s*\n', '\n\n', text)
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def extract_main_points(self, text: str, num_points: int = 5, user_query: str = "") -> List[str]:
        """
        Extract main points from text using sentence scoring.
        
        Args:
            text (str): The text to analyze
            num_points (int): Number of main points to extract
            user_query (str): User's specific question/interest for targeted analysis
            
        Returns:
            List[str]: List of main points (sentences)
        """
        if not text.strip():
            return ["No content found to analyze."]
        
        # Split into sentences with fallback
        try:
            sentences = nltk.sent_tokenize(text)
        except LookupError:
            # Fallback to simple sentence splitting if NLTK data is not available
            sentences = re.split(r'[.!?]+', text)
            sentences = [s.strip() for s in sentences if s.strip()]
        
        if len(sentences) <= num_points:
            return sentences
        
        # Calculate sentence scores
        sentence_scores = self._score_sentences(sentences, text, user_query)
        
        # Get top sentences
        top_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)
        main_points = [sentence for sentence, score in top_sentences[:num_points]]
        
        # Sort by original order
        ordered_points = []
        for sentence in sentences:
            if sentence in main_points:
                ordered_points.append(sentence)
        
        return ordered_points
    
    def _score_sentences(self, sentences: List[str], full_text: str, user_query: str = "") -> Dict[str, float]:
        """Score sentences based on various factors and user query relevance."""
        from nltk.corpus import stopwords
        
        try:
            stop_words = set(stopwords.words('english'))
        except LookupError:
            stop_words = set()
        
        # Get word frequencies
        words = re.findall(r'\w+', full_text.lower())
        word_freq = Counter(word for word in words if word not in stop_words and len(word) > 2)
        
        # Extract query keywords for relevance scoring
        query_keywords = set()
        if user_query.strip():
            query_words = re.findall(r'\w+', user_query.lower())
            query_keywords = set(word for word in query_words if word not in stop_words and len(word) > 2)
        
        sentence_scores = {}
        
        for sentence in sentences:
            if len(sentence.split()) < 5:  # Skip very short sentences
                continue
            
            # Skip citation-like sentences and references
            citation_patterns = [
                'Retrieved', 'ISBN', 'doi:', 'PMID', 'OCLC', 'arXiv', '^', 'Archived from',
                'Wikimedia', 'Wikipedia', 'CC BY-SA', 'Creative Commons',
                'pp.', 'ed.', 'et al.', 'vol.', 'Press', 'University', 'Journal',
                'Main article:', 'For other uses', 'disambiguation', 'Redirect',
                'See also:', 'Further reading', 'External links', 'References',
                'citation needed', 'Jump to', 'Coordinates:', 'Source:', 'Note:',
                'www.', 'http', '.com', '.org', '.edu', '.gov'
            ]
            if any(pattern in sentence for pattern in citation_patterns):
                continue
            
            # Skip sentences with too many numbers (likely data tables or references)
            numbers_count = len(re.findall(r'\d+', sentence))
            if numbers_count > 3 and len(sentence.split()) < 15:
                continue
            
            # Skip sentences that are mostly in quotes (likely titles)
            if sentence.count('"') >= 2 and len(sentence.replace('"', '').strip()) < 20:
                continue
            
            # Skip navigation-like sentences
            navigation_starts = [
                'For ', 'See ', 'Main ', 'This article', 'Click ', 'Visit ',
                'Go to ', 'More ', 'About ', 'Contact ', 'Home ', 'Back to'
            ]
            if sentence.startswith(tuple(navigation_starts)):
                continue
            
            # Skip sentences that are mostly parenthetical (likely references)
            parentheses_content = re.findall(r'\([^)]*\)', sentence)
            if parentheses_content and sum(len(p) for p in parentheses_content) > len(sentence) * 0.4:
                continue
            
            # Skip sentences with excessive punctuation (likely lists or references)
            punct_ratio = sum(1 for c in sentence if c in '.,;:()[]{}') / len(sentence) if sentence else 0
            if punct_ratio > 0.15:
                continue
            
            # Focus on substantial sentences
            if len(sentence.split()) < 10:
                continue
                
            score = 0
            words_in_sentence = re.findall(r'\w+', sentence.lower())
            
            # Word frequency score
            for word in words_in_sentence:
                if word in word_freq:
                    score += word_freq[word]
            
            # Length penalty for very long sentences
            length_penalty = 1.0
            if len(words_in_sentence) > 30:
                length_penalty = 0.8
            
            # Position bonus (earlier sentences get slight boost)
            position_bonus = 1.0
            sentence_index = sentences.index(sentence)
            if sentence_index < len(sentences) * 0.3:  # First 30% of text
                position_bonus = 1.1
            
            # Readability score
            readability_score = textstat.flesch_reading_ease(sentence)
            readability_bonus = 1.0 if readability_score > 30 else 0.9
            
            # Query relevance bonus
            query_relevance_bonus = 1.0
            if query_keywords:
                sentence_words_set = set(words_in_sentence)
                matching_keywords = query_keywords.intersection(sentence_words_set)
                if matching_keywords:
                    # Strong boost for sentences containing query keywords
                    query_relevance_bonus = 1.5 + (len(matching_keywords) * 0.3)
            
            final_score = (score / len(words_in_sentence)) * length_penalty * position_bonus * readability_bonus * query_relevance_bonus
            sentence_scores[sentence] = final_score
        
        return sentence_scores
    
    def get_page_summary(self, url: str, num_points: int = 5, user_query: str = "") -> Dict:
        """
        Get a complete summary of a webpage.
        
        Args:
            url (str): The URL to scrape and summarize
            num_points (int): Number of main points to extract
            user_query (str): User's specific question/interest for targeted analysis
            
        Returns:
            Dict: Summary containing title, main points, and metadata
        """
        try:
            title, content = self.fetch_webpage(url)
            main_points = self.extract_main_points(content, num_points, user_query)
            
            # Calculate some basic statistics
            word_count = len(content.split())
            try:
                sentence_count = len(nltk.sent_tokenize(content))
            except LookupError:
                # Fallback sentence counting
                sentence_count = len(re.split(r'[.!?]+', content))
            reading_time = max(1, word_count // 200)  # Assuming 200 words per minute
            
            return {
                'success': True,
                'url': url,
                'title': title,
                'main_points': main_points,
                'statistics': {
                    'word_count': word_count,
                    'sentence_count': sentence_count,
                    'estimated_reading_time': f"{reading_time} minute{'s' if reading_time != 1 else ''}"
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'url': url,
                'error': str(e)
            }

def print_summary(summary: Dict):
    """Print a formatted summary of the webpage analysis."""
    print("\n" + "="*80)
    
    if not summary['success']:
        print(f"❌ Error analyzing webpage: {summary['error']}")
        return
    
    print(f"📄 WEBPAGE ANALYSIS")
    print("="*80)
    print(f"🔗 URL: {summary['url']}")
    print(f"📝 Title: {summary['title']}")
    print(f"📊 Statistics: {summary['statistics']['word_count']} words, "
          f"{summary['statistics']['sentence_count']} sentences, "
          f"~{summary['statistics']['estimated_reading_time']} reading time")
    
    print(f"\n🎯 MAIN POINTS ({len(summary['main_points'])} key insights):")
    print("-"*80)
    
    for i, point in enumerate(summary['main_points'], 1):
        print(f"{i}. {point}")
        print()
    
    print("="*80)

def main():
    """Main function to run the web scraper."""
    scraper = WebScraper()
    
    if len(sys.argv) > 1:
        url = sys.argv[1]
        num_points = int(sys.argv[2]) if len(sys.argv) > 2 else 5
        user_query = ""
    else:
        # Interactive mode
        url = input("Enter the URL to scrape: ").strip()
        if not url:
            print("❌ No URL provided. Exiting.")
            return
        
        try:
            num_points = int(input("Number of main points to extract (default 5): ") or "5")
        except ValueError:
            num_points = 5
            
        user_query = input("What are you interested in learning? (optional): ").strip()
    
    # Validate URL
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    print(f"\n🚀 Starting analysis of: {url}")
    print(f"📋 Extracting {num_points} main points...")
    
    # Get and display summary
    summary = scraper.get_page_summary(url, num_points, user_query)
    print_summary(summary)

if __name__ == "__main__":
    main() 