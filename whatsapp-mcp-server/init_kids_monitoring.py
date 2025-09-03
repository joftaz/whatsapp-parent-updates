#!/usr/bin/env python3
"""
Kids WhatsApp Monitoring - Initialization Script

This script helps you set up kids group monitoring by:
1. Checking if WhatsApp bridge is running
2. Testing MCP server connectivity
3. Walking through kid/group configuration
4. Setting up parent notification group
5. Running a test monitoring cycle

Usage: cd whatsapp-mcp-server && uv run run_init.py
"""

import json
import subprocess
import sys
import time
import requests
from pathlib import Path
import os

def print_header(title):
    """Print a formatted header"""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def print_step(step, description):
    """Print a step with formatting"""
    print(f"\n[Step {step}] {description}")
    print("-" * 40)

def check_whatsapp_bridge(port=8080):
    """Check if WhatsApp bridge is running"""
    try:
        response = requests.get(f"http://localhost:{port}", timeout=3)
        return True, f"WhatsApp bridge is running on port {port}"
    except:
        return False, f"WhatsApp bridge is not running on port {port}"

def test_mcp_server():
    """Test if MCP server can be imported"""
    try:
        # We should be running from whatsapp-mcp-server directory
        if not Path("kids_monitoring.py").exists():
            return False, "kids_monitoring.py not found. Run from whatsapp-mcp-server directory"
        
        if not Path("main.py").exists():
            return False, "main.py not found. Run from whatsapp-mcp-server directory"
        
        # Test if we can import the modules using UV in current directory
        result = subprocess.run([
            "uv", "run", "python", "-c", 
            "from kids_monitoring import KidsMonitoringManager; print('MCP server OK')"
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            return True, "MCP server imports successfully"
        else:
            return False, result.stderr or result.stdout
    except Exception as e:
        return False, str(e)

def get_user_input(prompt, validation_func=None):
    """Get user input with optional validation"""
    import sys
    
    while True:
        try:
            # Ensure we're reading from actual terminal
            if not sys.stdin.isatty():
                print("❌ Error: This script requires an interactive terminal.")
                print("Please run this command directly in your terminal, not through a script or IDE.")
                sys.exit(1)
            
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
        except EOFError:
            print("\n❌ Input error occurred.")
            print("Please run this script directly in your terminal:")
            print("  cd whatsapp-mcp-server")
            print("  uv run run_init.py")
            sys.exit(1)
        except KeyboardInterrupt:
            print("\n\nSetup cancelled by user.")
            sys.exit(1)

def setup_kids_interactive():
    """Interactive setup for kids and groups"""
    kids_config = []
    
    print("\n🧒 Let's set up your kids and their WhatsApp groups!")
    print("You can add multiple kids, each with multiple groups.")
    print("Examples of group names: 'Grade 3A', 'Soccer Lions', 'Piano Class', 'School Updates'")
    
    while True:
        kid_name = get_user_input("\nEnter kid's name (or 'done' to finish): ")
        if kid_name.lower() == 'done':
            break
            
        print(f"\n📱 Now let's add WhatsApp groups for {kid_name}")
        print("Enter group names one by one. The system will search your WhatsApp for matches.")
        
        group_names = []
        while True:
            group_name = get_user_input(f"Group name for {kid_name} (or 'done' to finish this kid): ")
            if group_name.lower() == 'done':
                break
            group_names.append(group_name)
            print(f"  ✅ Added: {group_name}")
        
        if group_names:
            kids_config.append({
                "name": kid_name,
                "group_names": group_names
            })
            print(f"\n✅ Configured {kid_name} with {len(group_names)} groups")
        else:
            print(f"⚠️  No groups added for {kid_name}")
    
    return kids_config

def create_test_script(kids_config):
    """Create a test script with the user's configuration"""
    
    # Generate the commands content
    commands_content = []
    commands_content.append("📋 MCP COMMANDS TO RUN IN CLAUDE DESKTOP:")
    commands_content.append("=" * 60)
    commands_content.append("Copy and paste these commands one by one into Claude Desktop")
    commands_content.append("=" * 60)
    
    step = 1
    
    # Step 1: Search for groups for each kid
    for kid in kids_config:
        kid_name = kid["name"]
        group_names = kid["group_names"]
        
        commands_content.append(f"\\n🔍 Step {step}: Search for groups for {kid_name}")
        commands_content.append("-" * 30)
        commands_content.append(f'setup_kid_groups("{kid_name}", {json.dumps(group_names)})')
        commands_content.append("")
        commands_content.append("📝 Review the results and note which groups were found vs suggested.")
        commands_content.append("   For suggested matches, choose the correct JID.")
        step += 1
    
    commands_content.append(f"\\n✅ Step {step}: Confirm each kid's setup")
    commands_content.append("-" * 30)
    commands_content.append("After reviewing the search results, confirm each kid with their correct groups:")
    commands_content.append('confirm_kid_setup("KidName", [{"name": "GroupName", "jid": "group@g.us"}])')
    commands_content.append("")
    commands_content.append("💡 Example:")
    for kid in kids_config:
        commands_content.append(f'# confirm_kid_setup("{kid["name"]}", [')
        for group_name in kid["group_names"]:
            commands_content.append(f'#   {{"name": "{group_name}", "jid": "REPLACE_WITH_ACTUAL_JID@g.us"}},')
        commands_content.append('# ])')
    step += 1
    
    commands_content.append(f"\\n🏠 Step {step}: Set up parent notification group")
    commands_content.append("-" * 30)
    commands_content.append("First, find your parent/family group:")
    commands_content.append('list_chats(query="parent")')
    commands_content.append("# or search for your family group name:")
    commands_content.append('list_chats(query="family")')
    commands_content.append("")
    commands_content.append("Then set it as the notification group:")
    commands_content.append('set_parent_notification_group("your-parent-group@g.us")')
    step += 1
    
    commands_content.append(f"\\n📊 Step {step}: Check configuration status")
    commands_content.append("-" * 30)
    commands_content.append("get_kids_monitoring_status()")
    step += 1
    
    commands_content.append(f"\\n🧪 Step {step}: Run test monitoring")
    commands_content.append("-" * 30)
    commands_content.append("Test with the last 2 hours of messages:")
    commands_content.append("monitor_kids_groups(hours_back=2)")
    commands_content.append("")
    commands_content.append("If that works, try a full day:")
    commands_content.append("monitor_kids_groups(hours_back=24)")
    
    commands_content.append("\\n" + "=" * 60)
    commands_content.append("🎯 USEFUL COMMANDS:")
    commands_content.append("  list_chats() - Browse all your WhatsApp chats")
    commands_content.append("  list_chats(query='school') - Search for chats containing 'school'")
    commands_content.append("  get_kids_monitoring_status() - Check current setup")
    commands_content.append("=" * 60)
    
    # Create the full script
    script_content = f'''#!/usr/bin/env python3
"""
Generated test script for kids monitoring setup
Run these commands in Claude Desktop with the WhatsApp MCP active
"""

import json

# Your kids configuration
KIDS_CONFIG = {json.dumps(kids_config, indent=2)}

def print_mcp_commands():
    """Print the MCP commands you need to run in Claude"""
    commands = {json.dumps(commands_content)}
    for line in commands:
        print(line)

if __name__ == "__main__":
    print_mcp_commands()
'''
    
    with open("test_kids_monitoring.py", "w") as f:
        f.write(script_content)
    
    print("✅ Created test_kids_monitoring.py")

def create_update_script():
    """Create a script for future updates"""
    update_script = '''#!/usr/bin/env python3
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
    print("\\n" + "="*60)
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
    print("\\n➕ Adding a new kid")
    kid_name = get_user_input("Kid's name: ")
    
    print(f"\\nAdding groups for {kid_name}:")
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
    
    print("\\n🔄 Update existing kid")
    print("Current kids:")
    for i, kid in enumerate(config["kids"], 1):
        print(f"{i}. {kid['name']} ({len(kid['groups'])} groups)")
    
    try:
        choice = int(get_user_input("Select kid number to update: ")) - 1
        if 0 <= choice < len(config["kids"]):
            kid = config["kids"][choice]
            print(f"\\nUpdating {kid['name']}")
            print("Current groups:")
            for group in kid["groups"]:
                print(f"  📱 {group['name']}")
            
            print("\\nAdd new groups:")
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
    
    print("\\n📋 MCP COMMANDS TO RUN IN CLAUDE:")
    print("=" * 50)
    
    if action_data.get("action") == "update":
        # Updating existing kid
        kid_name = action_data["kid_name"]
        new_groups = action_data["new_groups"]
        print(f"\\n1. Search for new groups for {kid_name}:")
        print(f"setup_kid_groups(\\"{kid_name}\\", {json.dumps(new_groups)})")
        print("\\n2. After reviewing results, add the new groups to existing config:")
        print("# Use confirm_kid_setup() with BOTH old and new groups")
    else:
        # Adding new kid
        kid_name = action_data["name"]
        group_names = action_data["group_names"]
        print(f"\\n1. Search for groups for {kid_name}:")
        print(f"setup_kid_groups(\\"{kid_name}\\", {json.dumps(group_names)})")
        print("\\n2. Confirm the kid's setup:")
        print('confirm_kid_setup("' + kid_name + '", [{"name": "GroupName", "jid": "group@g.us"}])')
    
    print("\\n3. Check updated status:")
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
    print("\\n🛠️  What would you like to do?")
    print("1. Add a new kid")
    print("2. Add groups to existing kid") 
    print("3. View current configuration")
    print("4. Exit")
    
    choice = get_user_input("\\nChoose option (1-4): ")
    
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
    
    print("\\n" + "=" * 50)
    print("💡 Remember to run the MCP commands in Claude Desktop!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\\n\\nUpdate cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\\n\\nError during update: {e}")
        sys.exit(1)
'''
    
    with open("update_kids_monitoring.py", "w") as f:
        f.write(update_script)
    
    print("✅ Created update_kids_monitoring.py")

def main():
    print_header("Kids WhatsApp Monitoring - Setup Wizard")
    print("This wizard will help you set up monitoring for your kids' WhatsApp groups.")
    print("🏠 Working directory:", Path.cwd())
    
    # Step 1: Check directory structure
    print_step(1, "Checking Directory Structure and Environment")
    if not Path("kids_monitoring.py").exists():
        print("❌ kids_monitoring.py not found!")
        print("Please run this script from the whatsapp-mcp-server directory:")
        print("  cd whatsapp-mcp-server")
        print("  uv run run_init.py")
        sys.exit(1)
    if not Path("main.py").exists():
        print("❌ main.py not found!")
        print("Please run this script from the whatsapp-mcp-server directory.")
        sys.exit(1)
    if not Path("../whatsapp-bridge").exists():
        print("❌ ../whatsapp-bridge directory not found!")
        print("Please ensure whatsapp-bridge directory exists in parent directory.")
        sys.exit(1)
    print("✅ Directory structure looks good")
    print("✅ Running in whatsapp-mcp-server directory with UV environment")
    
    # Step 2: Check WhatsApp Bridge  
    print_step(2, "Checking WhatsApp Bridge")
    
    # Check common ports or get custom port from user
    common_ports = [8080, 8081, 3000, 5000]
    bridge_running = False
    bridge_port = None
    
    for port in common_ports:
        running, message = check_whatsapp_bridge(port)
        if running:
            print(f"✅ {message}")
            bridge_running = True
            bridge_port = port
            break
    
    if not bridge_running:
        print("❌ WhatsApp bridge not found on common ports (8080, 8081, 3000, 5000)")
        custom_port = input("Enter custom port (or press Enter to continue anyway): ").strip()
        
        if custom_port:
            try:
                port = int(custom_port)
                running, message = check_whatsapp_bridge(port)
                if running:
                    print(f"✅ {message}")
                    bridge_port = port
                else:
                    print(f"❌ {message}")
            except ValueError:
                print("❌ Invalid port number")
        
        if not bridge_port:
            print("\n⚠️  WhatsApp bridge is not running!")
            print("To start it:")
            print("  cd whatsapp-bridge && go run main.go")  
            print("  # Or with custom port:")
            print("  cd whatsapp-bridge && go run main.go -port=8081")
            print("Then scan the QR code with your WhatsApp app if needed.")
            response = input("\nPress Enter to continue anyway, or 'q' to quit: ")
            if response.lower() == 'q':
                sys.exit(1)
    
    # Store the detected port for later use
    if bridge_port:
        os.environ['WHATSAPP_BRIDGE_PORT'] = str(bridge_port)
    
    # Step 3: Test MCP Server
    print_step(3, "Testing MCP Server with UV")
    mcp_ok, mcp_message = test_mcp_server()
    if mcp_ok:
        print(f"✅ {mcp_message}")
    else:
        print(f"❌ MCP server test failed: {mcp_message}")
        print("Please check your installation and try again.")
        sys.exit(1)
    
    # Step 4: Interactive Configuration
    print_step(4, "Configure Kids and Groups")
    kids_config = setup_kids_interactive()
    
    if not kids_config:
        print("❌ No kids configured. Exiting.")
        sys.exit(1)
    
    print(f"\n✅ Configuration complete! Set up {len(kids_config)} kids:")
    for kid in kids_config:
        print(f"  👶 {kid['name']}: {len(kid['group_names'])} groups to search")
    
    # Step 5: Create Test Script
    print_step(5, "Creating Scripts")
    create_test_script(kids_config)
    create_update_script()
    
    # Step 6: Next Steps
    print_step(6, "Next Steps")
    print("🎯 WHAT TO DO NEXT:")
    print()
    print("1. 🚀 Make sure Claude Desktop is configured with WhatsApp MCP")
    print("   Check: ~/Library/Application Support/Claude/claude_desktop_config.json")
    print()
    print("2. 📋 Run the test commands in Claude Desktop:")
    print("   uv run python test_kids_monitoring.py")
    print("   Then copy/paste the commands into Claude one by one")
    print()
    print("3. 🔄 For future updates, use:")
    print("   uv run run_update.py")
    print()
    print("4. 🤖 Once setup is complete, run daily monitoring with:")
    print("   monitor_kids_groups(hours_back=24)")
    print("   (Run this command in Claude Desktop)")
    print()
    print("📁 Files created:")
    print("  ✅ test_kids_monitoring.py - Commands for initial setup")
    print("  ✅ update_kids_monitoring.py - Commands for future updates")
    print()
    print("🔒 Privacy:")
    print("  • kids_monitoring_config.json will be git-ignored (private)")
    print("  • kids_monitoring.db will be git-ignored (private)")
    
    print_header("Setup Complete! 🎉")
    print("Your kids monitoring system is ready to configure in Claude Desktop.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nError during setup: {e}")
        sys.exit(1)