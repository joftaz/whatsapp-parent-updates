# Kids WhatsApp Monitoring Setup

## 🚀 Quick Start

### 1. Start WhatsApp Bridge
```bash
cd whatsapp-bridge
go run main.go
# Scan QR code if needed
```

### 2. Initial Setup
```bash
cd whatsapp-mcp-server
uv run run_init.py
```

### 3. Future Updates
```bash
cd whatsapp-mcp-server  
uv run run_update.py
```

## 📋 Available Scripts

### `run_init.py`
**First-time setup script**
- Interactive wizard to configure kids and their WhatsApp groups
- Searches your WhatsApp chats to find group JIDs
- Generates test commands for Claude Desktop
- Creates configuration file

**Usage:**
```bash
cd whatsapp-mcp-server
uv run run_init.py
```

### `run_update.py`  
**Configuration update script**
- Add new kids
- Add groups to existing kids
- Remove groups from existing kids  
- Update parent notification group
- View current configuration

**Usage:**
```bash
cd whatsapp-mcp-server
uv run run_update.py
```

## 🔧 MCP Tools Available in Claude

Once configured, these tools are available in Claude Desktop:

### Setup Tools
- `setup_kid_groups(kid_name, group_names)` - Search for groups by name
- `confirm_kid_setup(kid_name, confirmed_groups)` - Save kid configuration
- `set_parent_notification_group(group_jid)` - Set notification target

### Monitoring Tools  
- `monitor_kids_groups(hours_back=24)` - Run monitoring and send summaries
- `get_kids_monitoring_status()` - Check configuration and stats

### WhatsApp Tools (existing)
- `list_chats()` - Browse all WhatsApp chats
- `list_chats(query="school")` - Search chats by keyword
- `send_message(recipient, message)` - Send WhatsApp messages

## 📁 Files Created

- `kids_monitoring_config.json` - Your private configuration (git-ignored)
- `kids_monitoring.db` - Notification tracking database (git-ignored)
- `test_kids_monitoring.py` - Generated test commands (after init)

## 🎯 Typical Workflow

1. **Initial Setup:**
   ```bash
   cd whatsapp-mcp-server
   uv run run_init.py
   ```
   
2. **Run generated test commands in Claude Desktop:**
   ```bash
   uv run python test_kids_monitoring.py
   ```
   Copy/paste the displayed commands into Claude one by one.

3. **Daily monitoring (in Claude Desktop):**
   ```
   monitor_kids_groups(hours_back=24)
   ```

4. **Add new kid later:**
   ```bash
   cd whatsapp-mcp-server
   uv run run_update.py
   # Choose option 1: Add a new kid
   ```

## 🔍 What Gets Monitored

The system analyzes WhatsApp messages for:

### 📅 **Schedule Information**
- Days of the week, dates, times
- Keywords: "tomorrow", "today", "at 3pm", "changed", "moved", "cancelled"

### 🎭 **Events**  
- Keywords: "meeting", "event", "party", "performance", "rehearsal", "practice", "game", "field trip"

### 🎒 **Supplies Needed**
- Keywords: "bring", "need", "required", "don't forget", "remember", "pack", "uniform", "equipment"

### 📢 **Important Updates**
- Keywords: "update", "important", "notice", "attention", "reminder", "announcement", "urgent"

## 📱 Summary Format

Summaries are sent to your parent WhatsApp group in this format:

```
📋 **Alice - Updates**

🏫 **Grade 3A:**
  🎭 Events:
    • [2024-09-03] School assembly tomorrow at 9am
  🎒 Bring/Supplies:
    • [2024-09-02] Please bring art supplies for tomorrow's class

🏫 **Soccer Team:**
  📅 Schedule:
    • [2024-09-02] Practice moved to 4pm Saturday
```

## 🛠️ Troubleshooting

### WhatsApp Bridge Issues
- Ensure bridge is running: `cd whatsapp-bridge && go run main.go`
- Check if QR code needs to be scanned again
- Verify bridge is accessible at `localhost:8080`

### MCP Issues  
- Restart Claude Desktop after configuration changes
- Check Claude Desktop config: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Verify you're in the correct directory: `whatsapp-mcp-server`

### Script Issues
- Always run from `whatsapp-mcp-server` directory
- Use UV: `uv run script_name.py`
- Check UV is installed: `uv --version`

## 🔒 Privacy

- Configuration files are automatically git-ignored
- No sensitive data is stored in version control  
- All processing happens locally on your machine
- Only you control what data is sent to Claude