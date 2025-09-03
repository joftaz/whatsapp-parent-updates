#!/usr/bin/env python3
"""
Kids WhatsApp Monitoring - Update Script

This script helps you update your kids monitoring configuration:
- Add new kids
- Add/remove groups for existing kids  
- Update parent notification group
- View current configuration

Usage: uv run python update_kids_monitoring.py
"""

import json
import sys
from pathlib import Path

def print_header(title):
    """Print a formatted header"""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def load_current_config():
    """Load the current configuration"""
    config_file = Path("whatsapp-mcp-server/kids_monitoring_config.json")
    if config_file.exists():
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading config: {e}")
            return None
    return None

def print_current_config(config):
    """Print the current configuration"""
    if not config or not config.get("kids"):
        print("❌ No kids configured yet.")
        return
    
    print(f"📋 Current Configuration:")
    print(f"Parent Group: {config.get('parent_notification_group', 'Not set')}")
    print(f"Number of Kids: {len(config['kids'])}")
    print()
    
    for i, kid in enumerate(config["kids"], 1):
        print(f"{i}. 👶 {kid['name']} ({len(kid['groups'])} groups)")
        for group in kid["groups"]:
            print(f"   📱 {group['name']}")

def get_user_input(prompt, validation_func=None):
    """Get user input with optional validation"""
    while True:
        response = input(prompt).strip()
        if not response and validation_func:
            print("Please enter a value.")
            continue
        if validation_func:
            if validation_func(response):
                return response
            else:
                print("Invalid input. Please try again.")
        else:
            return response

def add_new_kid():
    """Add a new kid configuration"""
    print("\n➕ Adding a new kid")
    kid_name = get_user_input("Kid's name: ")
    
    print(f"\nAdding groups for {kid_name}:")
    group_names = []
    while True:
        group_name = get_user_input("Group name (or 'done' to finish): ")
        if group_name.lower() == 'done':
            break
        group_names.append(group_name)
        print(f"  ✅ Added: {group_name}")
    
    if group_names:
        return {
            "name": kid_name,
            "group_names": group_names  # Will be converted to proper format in Claude
        }
    return None

def update_existing_kid(config):
    """Update an existing kid's configuration"""
    if not config.get("kids"):
        print("No kids to update.")
        return None
    
    print("\n🔄 Update existing kid")
    print("Current kids:")
    for i, kid in enumerate(config["kids"], 1):
        print(f"{i}. {kid['name']} ({len(kid['groups'])} groups)")
    
    try:
        choice = int(get_user_input("Select kid number to update: ")) - 1
        if 0 <= choice < len(config["kids"]):
            kid = config["kids"][choice]
            print(f"\nUpdating {kid['name']}")
            print("Current groups:")
            for group in kid["groups"]:
                print(f"  📱 {group['name']}")
            
            print("\nAdd new groups:")
            new_groups = []
            while True:
                group_name = get_user_input("New group name (or 'done' to finish): ")
                if group_name.lower() == 'done':
                    break
                new_groups.append(group_name)
                print(f"  ✅ Will add: {group_name}")
            
            if new_groups:
                return {
                    "action": "update",
                    "kid_name": kid["name"], 
                    "new_groups": new_groups
                }
        else:
            print("Invalid selection.")
    except ValueError:
        print("Invalid input.")
    
    return None

def generate_update_commands(action_data):
    """Generate MCP commands for the update"""
    if not action_data:
        return
    
    print("\n📋 MCP COMMANDS TO RUN IN CLAUDE:")
    print("=" * 50)
    
    if action_data.get("action") == "update":
        # Updating existing kid
        kid_name = action_data["kid_name"]
        new_groups = action_data["new_groups"]
        print(f"\n1. Search for new groups for {kid_name}:")
        print(f"setup_kid_groups(\"{kid_name}\", {json.dumps(new_groups)})")
        print("\n2. After reviewing results, add the new groups to existing config:")
        print("# Use confirm_kid_setup() with BOTH old and new groups")
    else:
        # Adding new kid
        kid_name = action_data["name"]
        group_names = action_data["group_names"]
        print(f"\n1. Search for groups for {kid_name}:")
        print(f"setup_kid_groups(\"{kid_name}\", {json.dumps(group_names)})")
        print("\n2. Confirm the kid's setup:")
        print('confirm_kid_setup("' + kid_name + '", [{"name": "GroupName", "jid": "group@g.us"}])')
    
    print("\n3. Check updated status:")
    print("get_kids_monitoring_status()")

def main():
    print_header("Kids Monitoring - Update Configuration")
    
    # Load current configuration
    config = load_current_config()
    if config:
        print_current_config(config)
    else:
        print("❌ No existing configuration found.")
        print("Please run init_kids_monitoring.py first.")
        sys.exit(1)
    
    # Show options
    print("\n🛠️  What would you like to do?")
    print("1. Add a new kid")
    print("2. Add groups to existing kid") 
    print("3. View current configuration")
    print("4. Exit")
    
    choice = get_user_input("\nChoose option (1-4): ")
    
    if choice == "1":
        new_kid = add_new_kid()
        if new_kid:
            generate_update_commands(new_kid)
        else:
            print("No kid added.")
    
    elif choice == "2":
        update_data = update_existing_kid(config)
        if update_data:
            generate_update_commands(update_data)
        else:
            print("No updates made.")
    
    elif choice == "3":
        print_current_config(config)
    
    elif choice == "4":
        print("Goodbye!")
        sys.exit(0)
    
    else:
        print("Invalid choice.")
        sys.exit(1)
    
    print("\n" + "=" * 50)
    print("💡 Remember to run the MCP commands in Claude Desktop!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nUpdate cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nError during update: {e}")
        sys.exit(1)
