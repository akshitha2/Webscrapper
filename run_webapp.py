#!/usr/bin/env python3
"""
Easy launcher for the Web Content Analyzer Streamlit app
=======================================================

This script checks dependencies and launches the Streamlit web application.
"""

import sys
import subprocess
import importlib
import os

def check_dependencies():
    """Check if all required packages are installed."""
    required_packages = [
        'streamlit',
        'requests', 
        'bs4',  # beautifulsoup4
        'nltk',
        'textstat'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            importlib.import_module(package)
        except ImportError:
            missing_packages.append(package)
    
    return missing_packages

def install_dependencies():
    """Install missing dependencies."""
    print("📦 Installing required dependencies...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies.")
        return False

def launch_streamlit():
    """Launch the Streamlit app."""
    print("🚀 Launching Web Content Analyzer...")
    try:
        # Try using python -m streamlit first (works even if streamlit binary isn't in PATH)
        subprocess.run([sys.executable, '-m', 'streamlit', 'run', 'streamlit_app.py'])
    except FileNotFoundError:
        try:
            # Fallback to direct streamlit command
            subprocess.run(['streamlit', 'run', 'streamlit_app.py'])
        except FileNotFoundError:
            print("❌ Streamlit not found. Please install dependencies first.")
            return False
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        return True

def main():
    """Main function."""
    print("🔍 Web Content Analyzer - Launcher")
    print("=" * 40)
    
    # Check if streamlit_app.py exists
    if not os.path.exists('streamlit_app.py'):
        print("❌ streamlit_app.py not found in current directory.")
        print("Please make sure you're running this from the correct folder.")
        return
    
    # Check dependencies
    missing = check_dependencies()
    
    if missing:
        print(f"⚠️  Missing packages: {', '.join(missing)}")
        
        response = input("Install missing packages? (y/n): ").lower().strip()
        if response in ['y', 'yes']:
            if not install_dependencies():
                return
        else:
            print("📋 Please install dependencies manually:")
            print("   pip install -r requirements.txt")
            return
    
    # Launch the app
    print("✅ All dependencies are ready!")
    launch_streamlit()

if __name__ == "__main__":
    main() 