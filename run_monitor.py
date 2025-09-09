#!/usr/bin/env python3
"""
Simple cron script to run kids monitoring
"""

import sys
import os
import subprocess
from datetime import datetime

def main():
    try:
        print(f"[{datetime.now()}] Running kids monitoring...")
        
        # Change to MCP directory and run with uv
        mcp_dir = "/Users/yoni.halperin/whatsapp-mcp/whatsapp-mcp-server"
        
        # Run a Python script that calls the monitor function
        script_content = '''
import sys
sys.path.append("/Users/yoni.halperin/whatsapp-mcp/whatsapp-mcp-server")
from main import monitor_kids_groups
result = monitor_kids_groups()  # No hours_back - will auto-calculate from last run
kids_processed = result.get('kids_processed', 0)
messages_analyzed = result.get('messages_analyzed', 0)
notifications_sent = result.get('notifications_sent', 0)
print(f"Kids processed: {kids_processed}")
print(f"Messages analyzed: {messages_analyzed}")  
print(f"Notifications sent: {notifications_sent}")
'''
        
        # Execute with uv run
        result = subprocess.run([
            "/Users/yoni.halperin/.local/bin/uv", "run", "python", "-c", script_content
        ], cwd=mcp_dir, capture_output=True, text=True)
        
        print(f"[{datetime.now()}] Output:")
        print(result.stdout)
        
        if result.stderr:
            print(f"[{datetime.now()}] Errors:")
            print(result.stderr)
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"[{datetime.now()}] ERROR: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)