#!/usr/bin/env python3
"""
Quick test setup without interactive input
This creates a sample configuration for testing
"""

import json
import os
from pathlib import Path

def create_test_config():
    """Create a test configuration"""
    
    # Sample configuration - modify these for your testing
    test_config = {
        "kids": [
            {
                "name": "TestChild1", 
                "groups": [
                    {"name": "Test Group 1", "jid": "test1@g.us"},
                    {"name": "Test Group 2", "jid": "test2@g.us"}
                ]
            },
            {
                "name": "TestChild2",
                "groups": [
                    {"name": "Test Group 3", "jid": "test3@g.us"}
                ]
            }
        ],
        "parent_notification_group": "parent-test@g.us"
    }
    
    # Write config file
    with open("kids_monitoring_config.json", "w") as f:
        json.dump(test_config, f, indent=2)
    
    print("✅ Created test configuration:")
    print(f"📁 Config file: {Path('kids_monitoring_config.json').absolute()}")
    print()
    print("📋 Test configuration:")
    for kid in test_config["kids"]:
        print(f"  👶 {kid['name']}: {len(kid['groups'])} groups")
    print(f"  📱 Parent group: {test_config['parent_notification_group']}")
    print()
    print("🧪 Next steps:")
    print("1. Start Claude Desktop with WhatsApp MCP")
    print("2. Test with: get_kids_monitoring_status()")
    print("3. Test monitoring: monitor_kids_groups(hours_back=1)")
    print()
    print("🔄 To create real config, run:")
    print("   uv run run_init.py")
    print("   (Make sure to run in a proper terminal)")

if __name__ == "__main__":
    create_test_config()