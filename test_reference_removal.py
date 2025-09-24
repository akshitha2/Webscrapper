#!/usr/bin/env python3
"""Test script to demonstrate enhanced reference removal"""

from web_scraper import WebScraper

def test_reference_removal():
    scraper = WebScraper()
    
    print("🧪 Testing Enhanced Reference Removal")
    print("=" * 50)
    
    # Test with Wikipedia (lots of references)
    url = 'https://en.wikipedia.org/wiki/Artificial_intelligence'
    result = scraper.get_page_summary(url, 3)
    
    if result['success']:
        print(f"✅ Successfully processed: {result['title']}")
        print(f"📊 Content stats: {result['statistics']['word_count']} words")
        print("\n🎯 Extracted Points (should be clean of references):")
        
        for i, point in enumerate(result['main_points'], 1):
            print(f"\n{i}. {point}")
            
        print("\n" + "=" * 50)
        print("✅ Test completed! Check that no references/citations appear above.")
    else:
        print(f"❌ Error: {result['error']}")

if __name__ == "__main__":
    test_reference_removal() 