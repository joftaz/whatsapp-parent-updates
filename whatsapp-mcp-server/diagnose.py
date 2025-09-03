#!/usr/bin/env python3
"""
Diagnostic script to check the environment
"""

import sys
import os

def diagnose():
    print("🔍 Environment Diagnostics")
    print("=" * 40)
    
    print(f"Python version: {sys.version}")
    print(f"Platform: {sys.platform}")
    print(f"stdin is tty: {sys.stdin.isatty()}")
    print(f"stdout is tty: {sys.stdout.isatty()}")
    print(f"Current working directory: {os.getcwd()}")
    
    # Check terminal environment
    term_vars = ['TERM', 'SHELL', 'TERMINAL', 'TERM_PROGRAM']
    print("\n📺 Terminal Environment:")
    for var in term_vars:
        value = os.environ.get(var, 'Not set')
        print(f"  {var}: {value}")
    
    # Test basic input
    print("\n🧪 Input Test:")
    if sys.stdin.isatty():
        print("✅ stdin is connected to terminal")
        try:
            print("Testing input (press Enter):")
            test_input = input("Type 'test': ")
            print(f"✅ Input received: '{test_input}'")
        except Exception as e:
            print(f"❌ Input failed: {e}")
    else:
        print("❌ stdin is not connected to terminal")
        print("This explains the EOF error!")
        
    print("\n💡 Recommendations:")
    if not sys.stdin.isatty():
        print("- Run this script directly in Terminal/iTerm")
        print("- Don't run through IDE or non-interactive environment") 
        print("- Make sure you're in a proper terminal session")
    else:
        print("- Environment looks good for interactive input")

if __name__ == "__main__":
    diagnose()