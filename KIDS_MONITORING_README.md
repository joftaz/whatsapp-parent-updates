# 👨‍👩‍👧‍👦 Kids WhatsApp Monitoring System

An intelligent AI-powered monitoring system for tracking your children's WhatsApp school and activity groups. Get automatic notifications about important events, schedules, and requirements without having to constantly check multiple group chats.

## ✨ Features

### 🤖 AI-Powered Analysis
- **Claude API Integration** - Uses Anthropic's Claude for intelligent Hebrew message analysis
- **Context-Aware Summaries** - AI understands conversation context and references
- **Smart Filtering** - Only sends notifications for truly important information
- **Configurable AI** - Enable/disable AI or switch providers via MCP tools

### 📱 WhatsApp Integration
- **Multi-Kid Support** - Monitor multiple children across different groups
- **Group Management** - Add/remove groups and kids via MCP tools
- **Automatic Processing** - Runs twice daily via cron (7 AM & 7 PM)
- **Duplicate Prevention** - Tracks processed messages to avoid spam

### 🎯 Intelligent Filtering
The system looks specifically for:
- 🎭 **Events & Trips** - School events, field trips, performances, assemblies
- ⏰ **Schedule Changes** - Time modifications, pickup changes, cancellations  
- 🎒 **Requirements** - Items to bring, uniforms, equipment, supplies
- 🏫 **Location Updates** - Pickup locations, venue changes
- 📢 **Official Notifications** - Urgent announcements requiring parent action

**Automatically ignores:**
- ❌ Casual parent conversations and questions
- ❌ Social chat and jokes
- ❌ Internal coordination that doesn't affect all parents
- ❌ Already-resolved safety notifications

## 🚀 Quick Setup

### 1. Prerequisites
- WhatsApp MCP Server already running
- Python 3.11+ with UV package manager
- Anthropic Claude API key

### 2. Initialize Kids Monitoring
```bash
cd whatsapp-mcp-server
uv run run_init.py
```
Follow the interactive wizard to:
- Add your kids and their WhatsApp groups
- Configure parent notification group
- Generate test commands

### 3. Configure AI (Optional)
```bash
# Create .env file with your API key
echo "ANTHROPIC_API_KEY=sk-ant-api03-your-key-here" > .env
```

### 4. Set Up Automatic Monitoring
```bash
# Add to crontab for twice-daily monitoring
crontab -e
# Add this line:
0 7,19 * * * python3 /path/to/whatsapp-mcp/run_monitor.py >> /path/to/whatsapp-mcp/cron.log 2>&1
```

## 📊 Usage Examples

### MCP Tools Available in Claude Desktop/Cursor

#### Setup & Management
```python
# Initial setup
setup_kid_groups("Alice", ["Grade 3A", "Soccer Team"])
confirm_kid_setup("Alice", [{"name": "Grade 3A", "jid": "123@g.us"}])

# Management  
remove_kid_group("Alice", "Old Group")
update_kid_groups("Alice", [{"name": "New Class", "jid": "456@g.us"}])

# Configuration
set_parent_notification_group("parents@g.us")
get_kids_monitoring_status()
```

#### AI Configuration
```python
# Enable/disable AI
set_ai_enabled(true)
set_ai_enabled(false)

# Change AI provider
set_ai_provider("claude", "claude-3-5-haiku-20241022")
get_ai_config()
```

#### Daily Monitoring
```python
# Run monitoring manually
monitor_kids_groups(hours_back=24)

# Check status
get_kids_monitoring_status()
```

### Example Notifications

**Before (Manual Patterns):**
```
📋 **Alice - Updates**

🏫 **Grade 3A:**
  📅 Schedule:
    • [2024-09-03] שעה: 15:00
    • [2024-09-03] מחר ב...
```

**After (AI-Powered):**
```
📋 *Alice - Updates*

🏫 *Grade 3A:*
  • מחר איסוף מוקדם ב-15:00 בגלל אירוע מיוחד
  • נדרש להביא ציוד אמנות לשיעור של יום רביעי
  • חתמו על אישור טיול עד יום חמישי
```

## 💰 Cost Analysis

### Claude API Pricing (Current Setup)
- **Model**: Claude 3.5 Haiku (most cost-effective)
- **Input**: $0.25 per 1M tokens
- **Output**: $1.25 per 1M tokens

### Actual Usage & Costs
- **Per message analysis**: ~170 input tokens + ~20 output tokens = $0.00006
- **Daily monitoring**: ~10-20 important messages = $0.0006-0.0012
- **Monthly cost**: **~$0.02-0.04** (less than 5 cents!)
- **Budget safety**: Well within $10/month limit (can handle 12,800 analyses)

## 🛠️ Architecture

### Components
1. **KidsMonitoringManager** - Core AI analysis and configuration management
2. **MCP Tools** - Claude Desktop/Cursor integration for management
3. **Automated Scripts** - Cron-based monitoring execution
4. **Database Storage** - Analysis history and deduplication tracking

### Data Flow
1. **Message Collection** - Gets new WhatsApp messages since last analysis
2. **Context Building** - Includes previous AI analysis and conversation history  
3. **AI Analysis** - Claude analyzes full context for important information
4. **Smart Filtering** - Only sends notifications for actionable items
5. **Summary Generation** - Creates clear, contextual Hebrew summaries
6. **Delivery** - Sends formatted notifications to parent WhatsApp group

### Database Schema
- **`group_analysis_history`** - Stores AI analysis results per group
- **`notification_history`** - Tracks sent notifications to prevent duplicates
- **`monitoring_runs`** - Logs monitoring execution statistics

## 🔧 Configuration

### AI Configuration (`kids_monitoring_config.json`)
```json
{
  "ai_summarization": {
    "enabled": true,
    "provider": "claude",
    "model": "claude-3-5-haiku-20241022",
    "api_key_env_var": "ANTHROPIC_API_KEY",
    "fallback_to_manual": true,
    "cache_enabled": true,
    "usage_tracking": true
  }
}
```

### Environment Variables (`.env`)
```bash
ANTHROPIC_API_KEY=sk-ant-api03-your-actual-api-key-here
```

## 📝 File Structure

### Core Files
- **`kids_monitoring.py`** - Main monitoring logic with AI integration
- **`main.py`** - MCP server with kids monitoring tools
- **`run_monitor.py`** - Cron script for automatic execution
- **`kids_monitoring_config.json`** - Configuration (git-ignored)
- **`.env`** - API keys (git-ignored)

### Setup Scripts
- **`run_init.py`** - Interactive setup wizard
- **`run_update.py`** - Configuration update tool

### Auto-Generated
- **`kids_monitoring.db`** - Analysis history and tracking
- **`logs/`** - Monitoring execution logs
- **`cron.log`** - Automated monitoring output

## 🔒 Privacy & Security

- **Local Processing** - All data stays on your machine
- **Secure Storage** - Configuration files are git-ignored
- **API Key Safety** - Stored in `.env` file, not committed to git
- **No External Dependencies** - Only sends to Claude API for analysis
- **Conversation Privacy** - Only processes messages you configure

## 🚀 Advanced Features

### Real-Time Management
- Add/remove kids and groups without restarting
- Enable/disable AI analysis dynamically
- Switch AI providers and models on the fly
- View detailed analysis history and token usage

### Smart Processing
- **Incremental Analysis** - Only processes new messages since last run
- **Context Preservation** - Maintains conversation understanding across runs
- **Graceful Degradation** - Falls back to manual patterns if AI fails
- **Cost Optimization** - Efficient token usage with smart context windowing

### Monitoring & Debugging
- **Comprehensive Logging** - Detailed execution logs and error tracking
- **Usage Statistics** - Token consumption and cost monitoring
- **Status Reporting** - MCP tools for checking system health
- **Manual Testing** - Easy script execution for troubleshooting

## 🎯 Best Practices

### For Parents
- **Review initial setup** - Ensure all important groups are monitored
- **Set notification preferences** - Configure which parent group receives updates
- **Regular maintenance** - Occasionally check kids monitoring status
- **Cost monitoring** - Review monthly AI usage if needed

### For System Administration
- **Monitor logs** - Check `cron.log` for execution issues
- **Database maintenance** - Periodic cleanup of old analysis history
- **API key rotation** - Update `.env` file when keys expire
- **Backup configuration** - Keep copy of `kids_monitoring_config.json`

## 📈 Future Enhancements

### Planned Features
- **Multiple AI Providers** - OpenAI, local models support
- **Advanced Filtering** - Custom importance rules per kid/group
- **Rich Notifications** - Media attachments, links, formatting
- **Analytics Dashboard** - Usage statistics and trends
- **Multi-Language Support** - Beyond Hebrew/English

### Integration Possibilities
- **Calendar Integration** - Auto-add events to family calendar
- **Task Management** - Create reminders for required items
- **Communication Hub** - Centralized family notification system

---

**💡 Tips**: Start with the basic setup and enable AI analysis for best results. The system is designed to be minimally invasive while keeping you informed of truly important updates about your children's activities.

**🆘 Support**: Use the MCP tools in Claude Desktop for configuration management, or run the setup scripts for interactive configuration.