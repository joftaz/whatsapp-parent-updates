#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Clean MCP Commands for Kids Monitoring Setup
Run these commands in Claude Desktop with the WhatsApp MCP active
"""

def print_commands():
    """Print the MCP commands to run in Claude Desktop"""
    
    print("📋 MCP COMMANDS TO RUN IN CLAUDE DESKTOP:")
    print("=" * 60)
    print("Copy and paste these commands one by one into Claude Desktop")
    print("=" * 60)
    
    print("\n🔍 Step 1: Search for groups for each kid")
    print("-" * 40)
    
    print('\n1. ראשית - Search for groups:')
    print('setup_kid_groups("ראשית", ["כיתה ח\' הדמוקרטי הפתוח"])')
    
    print('\n2. סיף - Search for groups:')
    print('setup_kid_groups("סיף", ["🐥🐣משפחתון האפרוחים 2025/26🐣🐥", "אמהות ואבות גן האפרוחים 🥳"])')
    
    print('\n3. טלאל - Search for groups:')
    print('setup_kid_groups("טלאל", ["קונג פו 7-12 בית צ\'רנר🎎", "כיתה ו\' הפתוח- קבוצת הורים"])')
    
    print('\n4. כאנור - Search for groups:')
    print('setup_kid_groups("כאנור", ["גן יפה נוף תשפ\\"ה🌸 הורים בלבד"])')
    
    print("\n" + "="*60)
    print("✅ Step 2: After reviewing search results, confirm each kid")
    print("-" * 40)
    print("Use confirm_kid_setup() with the correct JIDs from search results:")
    print()
    print('Example format:')
    print('confirm_kid_setup("ראשית", [')
    print('  {"name": "כיתה ח\' הדמוקרטי הפתוח", "jid": "ACTUAL_GROUP_JID@g.us"}')
    print('])')
    print()
    print("Repeat for all 4 kids with their actual group JIDs.")
    
    print("\n" + "="*60)
    print("🏠 Step 3: Set up parent notification group")  
    print("-" * 40)
    print("Find your parent/family group:")
    print('list_chats(query="הורים")')
    print('list_chats(query="משפחה")')
    print('list_chats(query="parent")')
    print()
    print("Then set it:")
    print('set_parent_notification_group("YOUR_PARENT_GROUP_JID@g.us")')
    
    print("\n" + "="*60)
    print("📊 Step 4: Check configuration")
    print("-" * 40)
    print("get_kids_monitoring_status()")
    
    print("\n" + "="*60)
    print("🧪 Step 5: Test monitoring")
    print("-" * 40)
    print("Test with recent messages:")
    print("monitor_kids_groups(hours_back=2)")
    print()
    print("If that works, try a full day:")
    print("monitor_kids_groups(hours_back=24)")
    
    print("\n" + "="*60)
    print("🎯 USEFUL COMMANDS:")
    print("  list_chats() - Browse all your WhatsApp chats")
    print("  list_chats(query='בית ספר') - Search Hebrew terms")  
    print("  get_kids_monitoring_status() - Check current setup")
    print("=" * 60)

if __name__ == "__main__":
    print_commands()