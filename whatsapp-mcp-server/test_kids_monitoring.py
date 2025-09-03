#!/usr/bin/env python3
"""
Generated test script for kids monitoring setup
Run these commands in Claude Desktop with the WhatsApp MCP active
"""

import json

# Your kids configuration
KIDS_CONFIG = [
  {
    "name": "\u05e8\u05d0\u05e9\u05d9\u05ea",
    "group_names": [
      "\u05db\u05d9\u05ea\u05d4 \u05d7' \u05d4\u05d3\u05de\u05d5\u05e7\u05e8\u05d8\u05d9 \u05d4\u05e4\u05ea\u05d5\u05d7",
      "\u05d8\u05dc\u05d0\u05dc",
      "\u05e7\u05d5\u05e0\u05d2 \u05e4\u05d5 7-12 \u05d1\u05d9\u05ea \u05e6'\u05e8\u05e0\u05e8\ud83c\udf8e",
      "\u05db\u05d9\u05ea\u05d4 \u05d5' \u05d4\u05e4\u05ea\u05d5\u05d7- \u05e7\u05d1\u05d5\u05e6\u05ea \u05d4\u05d5\u05e8\u05d9\u05dd"
    ]
  }
]

def print_mcp_commands():
    """Print the MCP commands you need to run in Claude"""
    commands = ["\ud83d\udccb MCP COMMANDS TO RUN IN CLAUDE DESKTOP:", "============================================================", "Copy and paste these commands one by one into Claude Desktop", "============================================================", "\\n\ud83d\udd0d Step 1: Search for groups for \u05e8\u05d0\u05e9\u05d9\u05ea", "------------------------------", "setup_kid_groups(\"\u05e8\u05d0\u05e9\u05d9\u05ea\", [\"\\u05db\\u05d9\\u05ea\\u05d4 \\u05d7' \\u05d4\\u05d3\\u05de\\u05d5\\u05e7\\u05e8\\u05d8\\u05d9 \\u05d4\\u05e4\\u05ea\\u05d5\\u05d7\", \"\\u05d8\\u05dc\\u05d0\\u05dc\", \"\\u05e7\\u05d5\\u05e0\\u05d2 \\u05e4\\u05d5 7-12 \\u05d1\\u05d9\\u05ea \\u05e6'\\u05e8\\u05e0\\u05e8\\ud83c\\udf8e\", \"\\u05db\\u05d9\\u05ea\\u05d4 \\u05d5' \\u05d4\\u05e4\\u05ea\\u05d5\\u05d7- \\u05e7\\u05d1\\u05d5\\u05e6\\u05ea \\u05d4\\u05d5\\u05e8\\u05d9\\u05dd\"])", "", "\ud83d\udcdd Review the results and note which groups were found vs suggested.", "   For suggested matches, choose the correct JID.", "\\n\u2705 Step 2: Confirm each kid's setup", "------------------------------", "After reviewing the search results, confirm each kid with their correct groups:", "confirm_kid_setup(\"KidName\", [{\"name\": \"GroupName\", \"jid\": \"group@g.us\"}])", "", "\ud83d\udca1 Example:", "# confirm_kid_setup(\"\u05e8\u05d0\u05e9\u05d9\u05ea\", [", "#   {\"name\": \"\u05db\u05d9\u05ea\u05d4 \u05d7' \u05d4\u05d3\u05de\u05d5\u05e7\u05e8\u05d8\u05d9 \u05d4\u05e4\u05ea\u05d5\u05d7\", \"jid\": \"REPLACE_WITH_ACTUAL_JID@g.us\"},", "#   {\"name\": \"\u05d8\u05dc\u05d0\u05dc\", \"jid\": \"REPLACE_WITH_ACTUAL_JID@g.us\"},", "#   {\"name\": \"\u05e7\u05d5\u05e0\u05d2 \u05e4\u05d5 7-12 \u05d1\u05d9\u05ea \u05e6'\u05e8\u05e0\u05e8\ud83c\udf8e\", \"jid\": \"REPLACE_WITH_ACTUAL_JID@g.us\"},", "#   {\"name\": \"\u05db\u05d9\u05ea\u05d4 \u05d5' \u05d4\u05e4\u05ea\u05d5\u05d7- \u05e7\u05d1\u05d5\u05e6\u05ea \u05d4\u05d5\u05e8\u05d9\u05dd\", \"jid\": \"REPLACE_WITH_ACTUAL_JID@g.us\"},", "# ])", "\\n\ud83c\udfe0 Step 3: Set up parent notification group", "------------------------------", "First, find your parent/family group:", "list_chats(query=\"parent\")", "# or search for your family group name:", "list_chats(query=\"family\")", "", "Then set it as the notification group:", "set_parent_notification_group(\"your-parent-group@g.us\")", "\\n\ud83d\udcca Step 4: Check configuration status", "------------------------------", "get_kids_monitoring_status()", "\\n\ud83e\uddea Step 5: Run test monitoring", "------------------------------", "Test with the last 2 hours of messages:", "monitor_kids_groups(hours_back=2)", "", "If that works, try a full day:", "monitor_kids_groups(hours_back=24)", "\\n============================================================", "\ud83c\udfaf USEFUL COMMANDS:", "  list_chats() - Browse all your WhatsApp chats", "  list_chats(query='school') - Search for chats containing 'school'", "  get_kids_monitoring_status() - Check current setup", "============================================================"]
    for line in commands:
        print(line)

if __name__ == "__main__":
    print_mcp_commands()
