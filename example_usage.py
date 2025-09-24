#!/usr/bin/env python3
"""
Example usage of the Web Scraper
===============================

This file demonstrates how to use the WebScraper class programmatically
for different use cases.
"""

from web_scraper import WebScraper

def example_basic_usage():
    """Basic example of scraping a webpage."""
    print("=== BASIC USAGE EXAMPLE ===\n")
    
    scraper = WebScraper()
    
    # Example with a news article or blog post
    url = "https://en.wikipedia.org/wiki/Web_scraping"
    
    summary = scraper.get_page_summary(url, num_points=3)
    
    if summary['success']:
        print(f"Title: {summary['title']}")
        print(f"Word Count: {summary['statistics']['word_count']}")
        print("\nMain Points:")
        for i, point in enumerate(summary['main_points'], 1):
            print(f"{i}. {point}")
    else:
        print(f"Error: {summary['error']}")

def example_multiple_urls():
    """Example of scraping multiple URLs."""
    print("\n=== MULTIPLE URLS EXAMPLE ===\n")
    
    scraper = WebScraper()
    
    urls = [
        "https://en.wikipedia.org/wiki/Python_(programming_language)",
        "https://en.wikipedia.org/wiki/Machine_learning",
        "https://en.wikipedia.org/wiki/Artificial_intelligence"
    ]
    
    for url in urls:
        print(f"\nProcessing: {url}")
        summary = scraper.get_page_summary(url, num_points=2)
        
        if summary['success']:
            print(f"Title: {summary['title']}")
            print("Key Points:")
            for point in summary['main_points']:
                print(f"• {point[:100]}...")
        else:
            print(f"Failed to process: {summary['error']}")

def example_custom_analysis():
    """Example of custom text analysis."""
    print("\n=== CUSTOM ANALYSIS EXAMPLE ===\n")
    
    scraper = WebScraper()
    
    # Get raw content for custom processing
    url = "https://en.wikipedia.org/wiki/Data_science"
    
    try:
        title, content = scraper.fetch_webpage(url)
        
        # Custom analysis
        sentences = content.split('. ')
        word_count = len(content.split())
        
        print(f"Title: {title}")
        print(f"Total sentences: {len(sentences)}")
        print(f"Total words: {word_count}")
        print(f"Average words per sentence: {word_count // len(sentences)}")
        
        # Extract main points with different numbers
        for num in [3, 5, 7]:
            points = scraper.extract_main_points(content, num)
            print(f"\nTop {num} main points:")
            for i, point in enumerate(points, 1):
                print(f"{i}. {point[:80]}...")
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    print("Web Scraper Examples")
    print("===================")
    
    # Run examples
    example_basic_usage()
    example_multiple_urls()
    example_custom_analysis()
    
    print("\n" + "="*50)
    print("All examples completed!") 