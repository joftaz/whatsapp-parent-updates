import json
import os
import sqlite3
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import re
import hashlib
import logging
from anthropic import Anthropic
from dotenv import load_dotenv

class KidsMonitoringManager:
    def __init__(self, config_path: str = "kids_monitoring_config.json"):
        # Load environment variables from .env file
        load_dotenv()
        
        self.config_path = config_path
        self.db_path = "kids_monitoring.db"
        self._init_database()
    
    def _init_database(self):
        """Initialize the notification tracking database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notification_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id TEXT,
                chat_jid TEXT,
                kid_name TEXT,
                group_name TEXT,
                summary_hash TEXT,
                notification_sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(message_id, chat_jid, summary_hash)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS monitoring_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                kids_processed INTEGER,
                messages_analyzed INTEGER,
                notifications_sent INTEGER
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS group_analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_jid TEXT NOT NULL,
                kid_name TEXT NOT NULL,
                group_name TEXT NOT NULL,
                analysis_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_message_timestamp TEXT,
                messages_analyzed_count INTEGER,
                ai_analysis TEXT,
                summary_sent TEXT,
                notification_sent BOOLEAN DEFAULT 0,
                tokens_used_input INTEGER DEFAULT 0,
                tokens_used_output INTEGER DEFAULT 0
            )
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_group_analysis_jid_timestamp 
            ON group_analysis_history(chat_jid, analysis_timestamp DESC)
        ''')
        
        conn.commit()
        conn.close()
    
    def load_config(self) -> Dict[str, Any]:
        """Load the kids monitoring configuration"""
        if not os.path.exists(self.config_path):
            return {"kids": [], "parent_notification_group": ""}
        
        try:
            with open(self.config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading config: {e}")
            return {"kids": [], "parent_notification_group": ""}
    
    def save_config(self, config: Dict[str, Any]):
        """Save the kids monitoring configuration"""
        with open(self.config_path, 'w') as f:
            json.dump(config, f, indent=2)
    
    def setup_kid_groups(self, kid_name: str, group_names: List[str], whatsapp_list_chats_func) -> Dict[str, Any]:
        """
        Setup monitoring for a kid by finding group JIDs from names
        
        Args:
            kid_name: Name of the kid
            group_names: List of group names to search for
            whatsapp_list_chats_func: Function to call whatsapp.list_chats
        
        Returns:
            Dictionary with setup results and suggested matches
        """
        results = {
            "kid_name": kid_name,
            "groups_found": [],
            "groups_not_found": [],
            "suggested_matches": {}
        }
        
        # Search for each group name
        for group_name in group_names:
            # Search for matches
            chats = whatsapp_list_chats_func(query=group_name, limit=20)
            
            exact_matches = []
            partial_matches = []
            
            for chat in chats:
                chat_name = chat.get('name', '').lower()
                search_name = group_name.lower()
                
                # Check if it's a group (contains @g.us)
                if '@g.us' not in chat.get('jid', ''):
                    continue
                
                # Exact match
                if chat_name == search_name:
                    exact_matches.append(chat)
                # Partial match
                elif search_name in chat_name or chat_name in search_name:
                    partial_matches.append(chat)
            
            if exact_matches:
                # Use first exact match
                selected_group = exact_matches[0]
                results["groups_found"].append({
                    "search_name": group_name,
                    "matched_name": selected_group['name'],
                    "jid": selected_group['jid']
                })
            elif partial_matches:
                # Store partial matches for user to choose
                results["groups_not_found"].append(group_name)
                results["suggested_matches"][group_name] = [
                    {"name": chat['name'], "jid": chat['jid']} 
                    for chat in partial_matches[:5]  # Limit to 5 suggestions
                ]
            else:
                results["groups_not_found"].append(group_name)
        
        return results
    
    def confirm_kid_setup(self, kid_name: str, confirmed_groups: List[Dict[str, str]]) -> bool:
        """
        Confirm and save kid's group configuration
        
        Args:
            kid_name: Name of the kid
            confirmed_groups: List of dicts with 'name' and 'jid'
        
        Returns:
            True if successful
        """
        config = self.load_config()
        
        # Remove existing kid if present
        config["kids"] = [k for k in config["kids"] if k["name"] != kid_name]
        
        # Add new kid configuration
        config["kids"].append({
            "name": kid_name,
            "groups": confirmed_groups
        })
        
        self.save_config(config)
        return True
    
    def set_parent_notification_group(self, group_jid: str) -> bool:
        """Set the parent notification group JID"""
        config = self.load_config()
        config["parent_notification_group"] = group_jid
        self.save_config(config)
        return True
    
    def get_monitoring_status(self) -> Dict[str, Any]:
        """Get current monitoring configuration and last run info"""
        config = self.load_config()
        
        # Get last run info
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT run_timestamp, kids_processed, messages_analyzed, notifications_sent 
            FROM monitoring_runs 
            ORDER BY run_timestamp DESC 
            LIMIT 1
        ''')
        last_run = cursor.fetchone()
        conn.close()
        
        return {
            "config": config,
            "last_run": {
                "timestamp": last_run[0] if last_run else None,
                "kids_processed": last_run[1] if last_run else 0,
                "messages_analyzed": last_run[2] if last_run else 0,
                "notifications_sent": last_run[3] if last_run else 0
            } if last_run else None
        }
    
    def analyze_message_importance(self, message_content: str, group_name: str) -> Dict[str, Any]:
        """
        Analyze if a message is important and categorize it
        
        Args:
            message_content: The message text
            group_name: Name of the group
            
        Returns:
            Dictionary with importance analysis
        """
        if not message_content or not message_content.strip():
            return {"important": False, "category": None, "reason": "Empty message"}
        
        content_lower = message_content.lower()
        
        # Event-related keywords
        event_keywords = [
            'meeting', 'event', 'party', 'celebration', 'performance', 
            'rehearsal', 'practice', 'game', 'match', 'tournament',
            'field trip', 'excursion', 'visit', 'assembly', 'ceremony',
            'conference', 'workshop', 'competition', 'show', 'concert'
        ]
        
        # Schedule-related keywords
        schedule_keywords = [
            'tomorrow', 'today', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday',
            'saturday', 'sunday', 'next week', 'this week', 'at ', 'pm', 'am',
            'time', 'schedule', 'changed', 'moved', 'postponed', 'cancelled', 'canceled',
            'rescheduled', 'delay', 'early', 'late'
        ]
        
        # Items/supplies keywords
        items_keywords = [
            'bring', 'need', 'required', 'must have', 'don\'t forget',
            'remember', 'pack', 'uniform', 'equipment', 'supplies',
            'materials', 'homework', 'book', 'notebook', 'folder',
            'lunch', 'water', 'shoes', 'clothes', 'costume', 'gear'
        ]
        
        # Update keywords
        update_keywords = [
            'update', 'change', 'important', 'notice', 'attention',
            'reminder', 'announcement', 'info', 'information', 'alert',
            'urgent', 'please read', 'heads up'
        ]
        
        # Check for date patterns (MM/DD, DD/MM, Month DD, etc.)
        date_patterns = [
            r'\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b',  # MM/DD or MM/DD/YY
            r'\b\d{1,2}\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)',  # DD Jan
            r'\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+\d{1,2}\b',   # Jan DD
            r'\b(january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{1,2}\b'  # January DD
        ]
        
        # Time patterns
        time_patterns = [
            r'\b\d{1,2}:\d{2}\s*(am|pm|AM|PM)\b',  # 3:30 PM
            r'\b\d{1,2}\s*(am|pm|AM|PM)\b',        # 3 PM
            r'\b\d{1,2}:\d{2}\b'                   # 15:30 (24-hour)
        ]
        
        found_categories = []
        reasons = []
        
        # Check for events
        for keyword in event_keywords:
            if keyword in content_lower:
                found_categories.append("event")
                reasons.append(f"Contains '{keyword}'")
                break
        
        # Check for schedule information
        for keyword in schedule_keywords:
            if keyword in content_lower:
                found_categories.append("schedule")
                reasons.append(f"Contains '{keyword}'")
                break
        
        # Check for date/time patterns
        for pattern in date_patterns + time_patterns:
            if re.search(pattern, content_lower):
                if "schedule" not in found_categories:
                    found_categories.append("schedule")
                reasons.append("Contains date/time information")
                break
        
        # Check for items/supplies
        for keyword in items_keywords:
            if keyword in content_lower:
                found_categories.append("supplies")
                reasons.append(f"Contains '{keyword}'")
                break
        
        # Check for updates
        for keyword in update_keywords:
            if keyword in content_lower:
                found_categories.append("update")
                reasons.append(f"Contains '{keyword}'")
                break
        
        is_important = len(found_categories) > 0
        primary_category = found_categories[0] if found_categories else None
        
        return {
            "important": is_important,
            "category": primary_category,
            "all_categories": found_categories,
            "reason": "; ".join(reasons) if reasons else "No important keywords found",
            "message_preview": message_content[:100] + "..." if len(message_content) > 100 else message_content
        }
    
    def generate_summary(self, kid_name: str, group_summaries: List[Dict[str, Any]]) -> str:
        """
        Generate a formatted summary for a kid
        
        Args:
            kid_name: Name of the kid
            group_summaries: List of group summary dictionaries
            
        Returns:
            Formatted summary string
        """
        if not group_summaries:
            return f"No important updates for {kid_name} today."
        
        # Filter out groups with no important messages
        relevant_summaries = [gs for gs in group_summaries if gs.get("important_messages")]
        
        if not relevant_summaries:
            return f"No important updates for {kid_name} today."
        
        summary_lines = [f"📋 *{kid_name} - Updates*"]
        
        for group_summary in relevant_summaries:
            group_name = group_summary["group_name"]
            messages = group_summary["important_messages"]
            
            if not messages:
                continue
            
            summary_lines.append(f"\n🏫 *{group_name}:*")
            
            # Generate AI-powered contextual summaries without categories and remove duplicates
            seen_summaries = set()
            for i, msg in enumerate(messages):
                category = msg["analysis"]["category"] or "update"
                message_content = msg["content"]
                
                # Get context from surrounding messages for better AI understanding
                context_messages = self.get_message_context_for_ai(messages, i, group_name)
                
                # Use AI-powered summary generation with context
                try:
                    contextual_summary = self.generate_ai_summary_with_context(
                        message_content, group_name, category, context_messages
                    )
                except Exception as e:
                    logging.warning(f"Failed to generate AI summary with context, using fallback: {e}")
                    try:
                        contextual_summary = self.generate_ai_summary(message_content, group_name, category)
                    except Exception as e2:
                        logging.warning(f"Failed to generate AI summary, using manual fallback: {e2}")
                        contextual_summary = self.generate_contextual_summary(message_content, category)
                
                # Avoid duplicates
                if contextual_summary not in seen_summaries:
                    seen_summaries.add(contextual_summary)
                    summary_lines.append(f"  • {contextual_summary}")
        
        return "\n".join(summary_lines)
    
    def generate_contextual_summary(self, message_content: str, category: str) -> str:
        """
        Generate a contextual explanatory sentence from a message
        
        Args:
            message_content: The original message content
            category: The message category (event, schedule, supplies, update)
            
        Returns:
            A contextual summary sentence
        """
        content_lower = message_content.lower()
        
        # Extract time patterns
        time_patterns = [
            r'(\d{1,2}):(\d{2})',  # HH:MM
            r'(\d{1,2}):(\d{2})\s*(am|pm)',  # HH:MM am/pm  
            r'ב[־\s]*(\d{1,2}):(\d{2})',  # ב-HH:MM or ב HH:MM
            r'עד\s*(\d{1,2}):(\d{2})',  # עד HH:MM
        ]
        
        # Extract dates
        date_patterns = [
            r'מחר',  # tomorrow
            r'היום',  # today
            r'(יום\s+\w+)',  # day of week
        ]
        
        times_found = []
        for pattern in time_patterns:
            matches = re.findall(pattern, content_lower)
            for match in matches:
                if len(match) >= 2:
                    times_found.append(f"{match[0]}:{match[1]}")
        
        dates_found = []
        for pattern in date_patterns:
            matches = re.findall(pattern, content_lower)
            dates_found.extend(matches)
        
        # Generate contextual summary based on category and content
        if category == "schedule":
            if times_found:
                time = times_found[0]
                if 'מחר' in content_lower:
                    if 'סיום' in content_lower or 'מסיימים' in content_lower or 'סיימו' in content_lower:
                        return f"מחר מסיימים ב-{time}"
                    elif 'יציאה' in content_lower or 'טיול' in content_lower:
                        return f"מחר יוצאים לטיול ב-{time}"
                    elif 'התחלה' in content_lower or 'מתחילים' in content_lower:
                        return f"מחר מתחילים ב-{time}"
                    else:
                        return f"מחר ב-{time}"
                elif 'היום' in content_lower:
                    if 'סיום' in content_lower or 'מסיימים' in content_lower or 'סיימו' in content_lower:
                        return f"היום מסיימים ב-{time}"
                    else:
                        return f"היום ב-{time}"
                else:
                    # Look for more context clues
                    if 'רגיל' in content_lower:
                        return f"שעות רגילות - סיום ב-{time}"
                    elif 'סיום' in content_lower or 'מסיימים' in content_lower or 'סיימו' in content_lower or 'עד' in content_lower:
                        return f"סיום ב-{time}"
                    elif 'מייל' in content_lower or 'הודעה' in content_lower:
                        return f"עדכון מהמייל - שעה {time}"
                    elif 'במערכת' in content_lower:
                        return f"במערכת השעות כתוב {time}"
                    # Check if it's just a time by itself
                    elif message_content.strip() == time or len(message_content.strip()) <= 6:
                        return f"שעה מדויקת: {time}"
                    else:
                        return f"שעה: {time}"
            else:
                # No specific time found, look for other schedule info
                if 'מחר' in content_lower:
                    return "מחר - שינוי במערכת"
                elif 'ביטול' in content_lower:
                    return "ביטול פעילות"
                elif 'דחיית' in content_lower or 'נדחה' in content_lower:
                    return "דחיית פעילות"
        
        elif category == "event":
            if 'מחר' in content_lower:
                if 'טיול' in content_lower:
                    return "מחר יש טיול"
                elif 'מבחן' in content_lower:
                    return "מחר יש מבחן"
                elif 'אירוע' in content_lower or 'חגיגה' in content_lower:
                    return "מחר יש אירוע"
                else:
                    return "מחר יש פעילות מיוחדת"
            elif 'היום' in content_lower:
                return "היום יש אירוע"
        
        elif category == "supplies":
            if 'להביא' in content_lower or 'תביאו' in content_lower:
                if 'מחר' in content_lower:
                    return "מחר צריך להביא חומרים"
                else:
                    return "צריך להביא חומרים"
            elif 'אל תשכחו' in content_lower:
                return "תזכורת - אל תשכחו להביא"
        
        # Fallback - return first 50 characters with context
        return message_content[:60] + ("..." if len(message_content) > 60 else "")
    
    def load_ai_config(self) -> Dict[str, Any]:
        """Load AI configuration with defaults"""
        config = self.load_config()
        return config.get("ai_summarization", {
            "enabled": True,
            "provider": "claude",
            "api_key_env_var": "ANTHROPIC_API_KEY",
            "model": "claude-3-5-haiku-20241022",
            "fallback_to_manual": True,
            "max_chars": 2000,
            "cache_enabled": True,
            "usage_tracking": True
        })
    
    def generate_claude_summary(self, message_content: str, group_name: str, model: str, api_key: str) -> str:
        """
        Generate AI-powered summary using Claude API
        
        Args:
            message_content: The original message content
            group_name: Name of the WhatsApp group
            model: Claude model to use
            api_key: Anthropic API key
            
        Returns:
            AI-generated summary in Hebrew
        """
        try:
            client = Anthropic(api_key=api_key)
            
            prompt = f"""אתה עוזר להורים לנתח הודעות וואטסאפ בעברית מקבוצות בית ספר/פעילויות.

הודעה: "{message_content}"
קבוצה: "{group_name}"

צור סיכום קצר ברור בעברית (מקסימום 40 תווים) שמתמקד ב:
- זמנים/לוחות: "מחר ב-15:00 - [מה קורה]"
- דרישות: "נדרש להביא [פריט]" 
- טפסים/חתימות: "נדרשת חתימה על [סוג מסמך]"
- בעיות: "בעיה ב[מה] - נדרשת פעולה"

החזר רק את הסיכום, בלי הסברים."""

            message = client.messages.create(
                model=model,
                max_tokens=500,  # Increased for comprehensive summaries
                temperature=0.1,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            summary = message.content[0].text.strip()
            
            # Ensure it's not too long (but allow much more for comprehensive summaries)
            max_chars = 1500  # Increased significantly for comprehensive summaries
            if len(summary) > max_chars:
                summary = summary[:max_chars-3] + "..."
            
            return summary
            
        except Exception as e:
            logging.error(f"Claude API error: {str(e)}")
            raise
    
    def generate_ai_summary(self, message_content: str, group_name: str, category: str) -> str:
        """
        Generate AI-powered summary using configured provider
        
        Args:
            message_content: The original message content
            group_name: Name of the WhatsApp group
            category: Message category (event, schedule, supplies, update)
            
        Returns:
            AI-generated contextual summary
        """
        ai_config = self.load_ai_config()
        
        if not ai_config.get("enabled", True):
            # AI disabled, use manual method
            return self.generate_contextual_summary(message_content, category)
        
        try:
            provider = ai_config.get("provider", "claude")
            
            if provider == "claude":
                api_key = os.getenv(ai_config.get("api_key_env_var", "ANTHROPIC_API_KEY"))
                if not api_key:
                    raise ValueError(f"Missing API key: {ai_config.get('api_key_env_var', 'ANTHROPIC_API_KEY')}")
                
                model = ai_config.get("model", "claude-3-5-haiku-20241022")
                return self.generate_claude_summary(message_content, group_name, model, api_key)
            
            else:
                raise ValueError(f"Unsupported AI provider: {provider}")
                
        except Exception as e:
            logging.warning(f"AI summary generation failed: {str(e)}")
            
            # Fallback to manual method if configured
            if ai_config.get("fallback_to_manual", True):
                return self.generate_contextual_summary(message_content, category)
            else:
                raise
    
    def get_message_context_for_ai(self, messages: List[Dict], target_index: int, group_name: str) -> str:
        """
        Get context messages around the target message for better AI understanding
        
        Args:
            messages: List of all important messages
            target_index: Index of the message we're summarizing
            group_name: Name of the WhatsApp group
            
        Returns:
            Formatted context string for AI
        """
        context_before = 2  # Number of messages before
        context_after = 1   # Number of messages after
        
        start_idx = max(0, target_index - context_before)
        end_idx = min(len(messages), target_index + context_after + 1)
        
        context_messages = []
        
        for i in range(start_idx, end_idx):
            msg = messages[i]
            timestamp = msg.get("timestamp", "")[:16]  # YYYY-MM-DD HH:MM
            sender = msg.get("sender", "Unknown")
            content = msg.get("content", "")
            
            if i == target_index:
                # This is the target message
                context_messages.append(f">>> [TARGET MESSAGE] {timestamp}: {content}")
            else:
                # Context message
                context_messages.append(f"{timestamp}: {content[:100]}{'...' if len(content) > 100 else ''}")
        
        return "\n".join(context_messages)
    
    def generate_ai_summary_with_context(self, message_content: str, group_name: str, 
                                        category: str, context_messages: str) -> str:
        """
        Generate AI-powered summary using configured provider with message context
        
        Args:
            message_content: The original message content
            group_name: Name of the WhatsApp group  
            category: Message category (event, schedule, supplies, update)
            context_messages: Context from surrounding messages
            
        Returns:
            AI-generated contextual summary
        """
        ai_config = self.load_ai_config()
        
        if not ai_config.get("enabled", True):
            # AI disabled, use manual method
            return self.generate_contextual_summary(message_content, category)
        
        try:
            provider = ai_config.get("provider", "claude")
            
            if provider == "claude":
                api_key = os.getenv(ai_config.get("api_key_env_var", "ANTHROPIC_API_KEY"))
                if not api_key:
                    raise ValueError(f"Missing API key: {ai_config.get('api_key_env_var', 'ANTHROPIC_API_KEY')}")
                
                model = ai_config.get("model", "claude-3-5-haiku-20241022")
                return self.generate_claude_summary_with_context(
                    message_content, group_name, model, api_key, context_messages
                )
            
            else:
                raise ValueError(f"Unsupported AI provider: {provider}")
                
        except Exception as e:
            logging.warning(f"AI summary with context generation failed: {str(e)}")
            
            # Fallback to regular AI summary without context
            if ai_config.get("fallback_to_manual", True):
                return self.generate_ai_summary(message_content, group_name, category)
            else:
                raise
    
    def generate_claude_summary_with_context(self, message_content: str, group_name: str, 
                                           model: str, api_key: str, context_messages: str) -> str:
        """
        Generate AI-powered summary using Claude API with message context
        
        Args:
            message_content: The original message content
            group_name: Name of the WhatsApp group
            model: Claude model to use
            api_key: Anthropic API key
            context_messages: Context from surrounding messages
            
        Returns:
            AI-generated summary in Hebrew with context understanding
        """
        try:
            client = Anthropic(api_key=api_key)
            
            prompt = f"""אתה עוזר להורים לנתח הודעות וואטסאפ בעברית מקבוצות בית ספר/פעילויות.

קבוצה: "{group_name}"

הקשר של ההודעות (ההודעה הרלוונטית מסומנת עם >>> TARGET MESSAGE):
{context_messages}

צור סיכום קצר ברור בעברית (מקסימום 60 תווים) של ההודעה המסומנת שמתמקד ב:
- זמנים/לוחות: "מחר ב-15:00 - [מה קורה]"
- דרישות: "נדרש להביא [פריט]" 
- טפסים/חתימות: "נדרשת חתימה על [סוג מסמך]"
- בעיות: "בעיה ב[מה] - נדרשת פעולה"
- תשובות לשאלות: "[התשובה/הבהרה]"

השתמש בהקשר כדי להבין למה ההודעה מתייחסת. אם ההודעה עונה על שאלה קודמת, תכלול את התשובה.

החזר רק את הסיכום, בלי הסברים."""

            message = client.messages.create(
                model=model,
                max_tokens=500,  # Increased for comprehensive summaries
                temperature=0.1,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            summary = message.content[0].text.strip()
            
            return summary  # No character limit - AI provides appropriately sized summaries
            
        except Exception as e:
            logging.error(f"Claude API error with context: {str(e)}")
            raise
    
    def get_last_group_analysis(self, chat_jid: str) -> Optional[Dict[str, Any]]:
        """Get the last AI analysis for a specific group"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT analysis_timestamp, last_message_timestamp, ai_analysis, 
                   summary_sent, tokens_used_input, tokens_used_output
            FROM group_analysis_history 
            WHERE chat_jid = ? 
            ORDER BY analysis_timestamp DESC 
            LIMIT 1
        ''', (chat_jid,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                "analysis_timestamp": result[0],
                "last_message_timestamp": result[1],
                "ai_analysis": result[2],
                "summary_sent": result[3],
                "tokens_used_input": result[4],
                "tokens_used_output": result[5]
            }
        return None
    
    def store_group_analysis(self, chat_jid: str, kid_name: str, group_name: str,
                            last_message_timestamp: str, messages_count: int,
                            ai_analysis: str, summary_sent: str = None, 
                            notification_sent: bool = False, 
                            tokens_input: int = 0, tokens_output: int = 0):
        """Store AI analysis results for a group"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO group_analysis_history 
            (chat_jid, kid_name, group_name, last_message_timestamp, 
             messages_analyzed_count, ai_analysis, summary_sent, 
             notification_sent, tokens_used_input, tokens_used_output)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (chat_jid, kid_name, group_name, last_message_timestamp, 
              messages_count, ai_analysis, summary_sent, notification_sent,
              tokens_input, tokens_output))
        conn.commit()
        conn.close()
    
    def generate_comprehensive_group_analysis(self, chat_jid: str, kid_name: str, 
                                            group_name: str, hours_back: int = 24) -> Dict[str, Any]:
        """
        Generate comprehensive AI analysis for a group with full context
        
        Args:
            chat_jid: WhatsApp group JID
            kid_name: Name of the kid
            group_name: Name of the group
            hours_back: Hours to look back for new messages
            
        Returns:
            Dictionary with analysis results and summary
        """
        from whatsapp import list_messages_as_dicts
        
        # Get previous analysis
        last_analysis = self.get_last_group_analysis(chat_jid)
        
        # Determine time window for new messages
        if last_analysis and last_analysis["last_message_timestamp"]:
            after_time = last_analysis["last_message_timestamp"]
        else:
            from datetime import datetime, timedelta, timezone
            cutoff_time = datetime.now(timezone.utc) - timedelta(hours=hours_back)
            after_time = cutoff_time.isoformat()
        
        # Get all new messages since last analysis
        new_messages = list_messages_as_dicts(
            chat_jid=chat_jid,
            after=after_time,
            limit=100  # Increased limit for comprehensive analysis
        )
        
        if not new_messages:
            # No new messages - store empty analysis
            self.store_group_analysis(
                chat_jid, kid_name, group_name, after_time, 0,
                "No new messages", None, False, 0, 0
            )
            return {
                "has_updates": False,
                "summary": None,
                "analysis": "No new messages",
                "messages_count": 0
            }
        
        # Get latest message timestamp for storage
        latest_message_time = max(msg["timestamp"] for msg in new_messages)
        
        try:
            # Generate comprehensive AI analysis
            analysis_result = self.generate_comprehensive_ai_analysis(
                group_name, new_messages, last_analysis
            )
            
            # Store analysis results
            self.store_group_analysis(
                chat_jid, kid_name, group_name, latest_message_time, 
                len(new_messages), analysis_result["full_analysis"],
                analysis_result["summary"], analysis_result["has_important_updates"],
                analysis_result.get("tokens_input", 0), 
                analysis_result.get("tokens_output", 0)
            )
            
            return {
                "has_updates": analysis_result["has_important_updates"],
                "summary": analysis_result["summary"] if analysis_result["has_important_updates"] else None,
                "analysis": analysis_result["full_analysis"],
                "messages_count": len(new_messages),
                "tokens_used": analysis_result.get("tokens_input", 0) + analysis_result.get("tokens_output", 0)
            }
            
        except Exception as e:
            logging.error(f"Failed to generate comprehensive analysis for {group_name}: {e}")
            # Store failure record
            self.store_group_analysis(
                chat_jid, kid_name, group_name, latest_message_time,
                len(new_messages), f"Analysis failed: {str(e)}", None, False, 0, 0
            )
            raise
    
    def generate_comprehensive_ai_analysis(self, group_name: str, new_messages: List[Dict],
                                         last_analysis: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate comprehensive AI analysis using Claude with full context
        
        Args:
            group_name: Name of the WhatsApp group
            new_messages: List of new message dictionaries
            last_analysis: Previous AI analysis results
            
        Returns:
            Dictionary with comprehensive analysis and summary
        """
        ai_config = self.load_ai_config()
        
        if not ai_config.get("enabled", True):
            raise ValueError("AI analysis is disabled")
        
        # Format messages for AI
        formatted_messages = []
        for msg in new_messages:
            timestamp = msg.get("timestamp", "")[:16]  # YYYY-MM-DD HH:MM
            sender = msg.get("sender", "Unknown")
            content = msg.get("content", "")
            formatted_messages.append(f"{timestamp} | {sender}: {content}")
        
        messages_text = "\n".join(formatted_messages)
        
        # Prepare previous context
        previous_context = ""
        if last_analysis and last_analysis.get("ai_analysis"):
            previous_context = f"\nהניתוח הקודם (מ-{last_analysis.get('analysis_timestamp', '')}):\n{last_analysis['ai_analysis']}\n"
        
        # Generate comprehensive AI prompt with kid-specific guidance
        prompt = f"""אתה עוזר להורים לנתח הודעות וואטסאפ בעברית מקבוצות בית ספר/פעילויות של ילדיהם.

קבוצה: "{group_name}"
{previous_context}
הודעות חדשות מאז הניתוח הקודם:
{messages_text}

חפש במיוחד מידע חשוב הקשור לילדים:

🎭 **אירועים וטיולים:**
- טיולים, מבחנים, הצגות, חגיגות, אסיפות, ימי כיף
- תאריכי אירועים חשובים

⏰ **זמנים ולוחות זמנים:**
- שעות התחלה/סיום, איסוף/הורדה 
- שינויים במערכת השעות
- מועדי הרשמה/חתימה/תשלום

🎒 **דברים להביא:**
- חומרים לשיעור, ציוד ספורט, תלבושות מיוחדות
- אוכל לטיולים, כסף לפעילויות
- ספרים, מחברות, פרויקטים

🏫 **מקומות:**
- מיקומי איסוף שונים, כתובות לטיולים
- שינויי מקום לפעילויות

📢 **הודעות חשובות:**
- ביטולים, דחיות, שינויים
- הודעות דחופות מהמורה/הנהלה
- בעיות או תלונות שדורשות תשומת לב הורים

חשוב: היה קפדן מאוד! התעלם מ:
❌ שאלות של הורים (למשל "מתי מתחיל...", "איפה...", "מה...")
❌ דיבורים כלליים ובדיחות  
❌ ברכות ואיחולים
❌ תיאום פנימי בין הורים שלא נוגע לכולם
❌ הודעות על בטיחות שכבר טופלו בהצלחה
❌ צ'אט רגיל שלא דורש פעולה

שלח התראה רק עבור:
✅ הודעות רשמיות מהמוסד/מורים שדורשות פעולת הורים
✅ מידע על אירועים, טיולים, מבחנים עם תאריכים וזמנים ספציפיים  
✅ דרישות דחופות (חתימות, תשלומים, ציוד)
✅ שינויים במערכת השעות או מקומות איסוף
✅ ביטולים או שינויים חשובים

בצע ניתוח קפדני:
1. האם זה מידע רשמי שדורש פעולה/מודעות של הורים?
2. האם זה יותר חשוב מאשר צ'אט רגיל?
3. האם ההורים צריכים לפעול או לדעת על זה?

רק אם התשובה לכל השאלות היא כן - צור סיכום ברור ומועיל (אין הגבלת תווים, כתוב כמה שצריך כדי להעביר את המידע בצורה ברורה)

פורמט התשובה:
IMPORTANT: [YES/NO]
ANALYSIS: [ניתוח מפורט של כל מה שקרה - תמיד כתוב ניתוח גם אם אין מידע חשוב]
SUMMARY: [סיכום קצר של המידע החשוב בלבד, או NONE אם אין מידע חשוב]"""

        try:
            client = Anthropic(api_key=os.getenv(ai_config.get("api_key_env_var", "ANTHROPIC_API_KEY")))
            
            message = client.messages.create(
                model=ai_config.get("model", "claude-3-5-haiku-20241022"),
                max_tokens=800,  # Increased significantly for comprehensive analysis
                temperature=0.1,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            response = message.content[0].text.strip()
            
            # Parse response
            lines = response.split('\n')
            has_important = False
            full_analysis = response
            summary = None
            
            for line in lines:
                if line.startswith("IMPORTANT:"):
                    has_important = "YES" in line.upper()
                elif line.startswith("SUMMARY:"):
                    summary_text = line.replace("SUMMARY:", "").strip()
                    if summary_text and summary_text != "NONE":
                        summary = summary_text  # No character limit - let AI decide proper length
            
            # If important updates found but no explicit summary, use the analysis section
            if has_important and not summary:
                # Extract the ANALYSIS section as summary
                analysis_lines = []
                in_analysis = False
                for line in lines:
                    if line.startswith("ANALYSIS:"):
                        in_analysis = True
                        continue
                    elif in_analysis and line.startswith("SUMMARY:"):
                        break
                    elif in_analysis:
                        analysis_lines.append(line)
                
                if analysis_lines:
                    summary = "\n".join(analysis_lines).strip()
                elif has_important:
                    # Fallback: use entire response as summary if important
                    summary = full_analysis
            
            return {
                "has_important_updates": has_important,
                "full_analysis": full_analysis,
                "summary": summary,
                "tokens_input": message.usage.input_tokens if hasattr(message, 'usage') else 0,
                "tokens_output": message.usage.output_tokens if hasattr(message, 'usage') else 0
            }
            
        except Exception as e:
            logging.error(f"Comprehensive AI analysis failed: {str(e)}")
            raise
    
    def record_notification_sent(self, message_id: str, chat_jid: str, kid_name: str, 
                                group_name: str, summary_hash: str):
        """Record that a notification was sent"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR IGNORE INTO notification_history 
            (message_id, chat_jid, kid_name, group_name, summary_hash)
            VALUES (?, ?, ?, ?, ?)
        ''', (message_id, chat_jid, kid_name, group_name, summary_hash))
        conn.commit()
        conn.close()
    
    def is_already_notified(self, message_id: str, chat_jid: str) -> bool:
        """Check if we already sent a notification for this message"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 1 FROM notification_history 
            WHERE message_id = ? AND chat_jid = ?
        ''', (message_id, chat_jid))
        result = cursor.fetchone()
        conn.close()
        return result is not None
    
    def get_default_hours_back(self) -> int:
        """Get default hours_back based on last run timestamp, or prompt user with timeout"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT run_timestamp 
            FROM monitoring_runs 
            ORDER BY run_timestamp DESC 
            LIMIT 1
        ''')
        last_run = cursor.fetchone()
        conn.close()
        
        if last_run:
            # Calculate hours since last run
            last_run_time = datetime.fromisoformat(last_run[0])
            hours_since = (datetime.now() - last_run_time).total_seconds() / 3600
            return max(1, int(hours_since) + 1)  # Add 1 hour buffer, minimum 1 hour
        else:
            # No previous run - prompt user with timeout
            try:
                import signal
                import sys
                
                def timeout_handler(signum, frame):
                    print("\nNo response received. Defaulting to 24 hours.")
                    raise TimeoutError("User input timeout")
                
                # Set up 2-minute timeout
                signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(120)  # 2 minutes
                
                try:
                    hours = input("No previous monitoring run found. How many hours back to check? (default: 24): ").strip()
                    signal.alarm(0)  # Cancel timeout
                    
                    if not hours:
                        return 24
                    return max(1, int(hours))
                    
                except (ValueError, TimeoutError):
                    return 24
                    
            except ImportError:
                # Fallback for systems without signal module
                return 24

    def record_monitoring_run(self, kids_processed: int, messages_analyzed: int, 
                            notifications_sent: int):
        """Record monitoring run statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO monitoring_runs 
            (kids_processed, messages_analyzed, notifications_sent)
            VALUES (?, ?, ?)
        ''', (kids_processed, messages_analyzed, notifications_sent))
        conn.commit()
        conn.close()
    
    def monitor_groups(self, whatsapp_list_messages_func, whatsapp_send_message_func, 
                      hours_back: Optional[int] = None) -> Dict[str, Any]:
        """
        NEW COMPREHENSIVE: Monitor all configured kids' groups with AI analysis and send summaries
        
        Args:
            whatsapp_list_messages_func: Function to call whatsapp.list_messages (not used in new system)
            whatsapp_send_message_func: Function to call whatsapp.send_message
            hours_back: How many hours back to check for messages (None = auto-calculate from last run)
            
        Returns:
            Dictionary with monitoring results
        """
        # Get default hours_back if not provided
        if hours_back is None:
            hours_back = self.get_default_hours_back()
            
        config = self.load_config()
        
        if not config.get("kids"):
            return {"error": "No kids configured. Use setup_kid_groups first."}
        
        if not config.get("parent_notification_group"):
            return {"error": "No parent notification group set. Use set_parent_notification_group first."}
        
        results = {
            "monitoring_started_at": datetime.now().isoformat(),
            "hours_back": hours_back,
            "kids_processed": 0,
            "messages_analyzed": 0,
            "notifications_sent": 0,
            "summaries": [],
            "total_tokens_used": 0
        }
        
        for kid in config["kids"]:
            kid_name = kid["name"]
            kid_group_summaries = []
            kid_total_messages = 0
            kid_tokens_used = 0
            
            for group in kid["groups"]:
                group_name = group["name"]
                group_jid = group["jid"]
                
                try:
                    # Use new comprehensive AI analysis per group
                    analysis_result = self.generate_comprehensive_group_analysis(
                        group_jid, kid_name, group_name, hours_back
                    )
                    
                    kid_total_messages += analysis_result["messages_count"]
                    kid_tokens_used += analysis_result.get("tokens_used", 0)
                    
                    # If group has important updates, add to kid's summary
                    if analysis_result["has_updates"] and analysis_result["summary"]:
                        kid_group_summaries.append({
                            "group_name": group_name,
                            "group_jid": group_jid,
                            "summary": analysis_result["summary"],
                            "analysis": analysis_result["analysis"]
                        })
                
                except Exception as e:
                    logging.error(f"Error processing group {group_name} for {kid_name}: {e}")
                    continue
            
            results["messages_analyzed"] += kid_total_messages
            results["total_tokens_used"] += kid_tokens_used
            
            # Generate and send comprehensive summary for this kid
            if kid_group_summaries:
                summary_text = self.generate_kid_summary(kid_name, kid_group_summaries)
                
                # Send summary to parent group
                try:
                    success_result = whatsapp_send_message_func(
                        config["parent_notification_group"],
                        summary_text
                    )
                    
                    if success_result.get("success", False):
                        results["notifications_sent"] += 1
                        
                        # Record notifications for each group in this summary
                        import hashlib
                        summary_hash = hashlib.md5(summary_text.encode()).hexdigest()
                        for group_info in kid_group_summaries:
                            self.record_notification_sent(
                                message_id=f"summary_{summary_hash}",
                                chat_jid=group_info["group_jid"],
                                kid_name=kid_name,
                                group_name=group_info["group_name"],
                                summary_hash=summary_hash
                            )
                        
                        results["summaries"].append({
                            "kid_name": kid_name,
                            "summary": summary_text,
                            "sent_successfully": True,
                            "groups_count": len(kid_group_summaries),
                            "tokens_used": kid_tokens_used
                        })
                    else:
                        results["summaries"].append({
                            "kid_name": kid_name,
                            "summary": summary_text,
                            "sent_successfully": False,
                            "error": success_result.get("message", "Unknown error"),
                            "tokens_used": kid_tokens_used
                        })
                        
                except Exception as e:
                    results["summaries"].append({
                        "kid_name": kid_name,
                        "summary": summary_text,
                        "sent_successfully": False,
                        "error": str(e),
                        "tokens_used": kid_tokens_used
                    })
            
            results["kids_processed"] += 1
        
        # Record this monitoring run
        self.record_monitoring_run(
            results["kids_processed"],
            results["messages_analyzed"], 
            results["notifications_sent"]
        )
        
        return results
    
    def generate_kid_summary(self, kid_name: str, group_summaries: List[Dict[str, Any]]) -> str:
        """
        Generate formatted summary for a kid from comprehensive group analyses
        
        Args:
            kid_name: Name of the kid
            group_summaries: List of group summary dictionaries with AI analysis
            
        Returns:
            Formatted summary string for WhatsApp
        """
        if not group_summaries:
            return f"No important updates for {kid_name} today."
        
        summary_lines = [f"📋 *{kid_name} - Updates*"]
        
        for group_summary in group_summaries:
            group_name = group_summary["group_name"]
            summary = group_summary["summary"]
            
            summary_lines.append(f"\n🏫 *{group_name}:*")
            summary_lines.append(f"  • {summary}")
        
        return "\n".join(summary_lines)
    
    def remove_kid(self, kid_name: str) -> Dict[str, Any]:
        """
        Remove a kid completely from monitoring configuration
        
        Args:
            kid_name: Name of the kid to remove
            
        Returns:
            Dictionary with removal result
        """
        config = self.load_config()
        
        # Find the kid
        original_count = len(config.get("kids", []))
        config["kids"] = [k for k in config.get("kids", []) if k["name"] != kid_name]
        
        if len(config["kids"]) == original_count:
            return {
                "success": False,
                "message": f"Kid '{kid_name}' not found in configuration"
            }
        
        self.save_config(config)
        return {
            "success": True,
            "message": f"Kid '{kid_name}' removed successfully",
            "remaining_kids": [k["name"] for k in config["kids"]]
        }
    
    def remove_kid_group(self, kid_name: str, group_name: str) -> Dict[str, Any]:
        """
        Remove a specific group from a kid's monitoring configuration
        
        Args:
            kid_name: Name of the kid
            group_name: Name of the group to remove
            
        Returns:
            Dictionary with removal result
        """
        config = self.load_config()
        
        # Find the kid
        kid_found = False
        group_removed = False
        
        for kid in config.get("kids", []):
            if kid["name"] == kid_name:
                kid_found = True
                original_count = len(kid["groups"])
                kid["groups"] = [g for g in kid["groups"] if g["name"] != group_name]
                
                if len(kid["groups"]) < original_count:
                    group_removed = True
                break
        
        if not kid_found:
            return {
                "success": False,
                "message": f"Kid '{kid_name}' not found in configuration"
            }
        
        if not group_removed:
            return {
                "success": False,
                "message": f"Group '{group_name}' not found for kid '{kid_name}'"
            }
        
        self.save_config(config)
        return {
            "success": True,
            "message": f"Group '{group_name}' removed from '{kid_name}' successfully",
            "remaining_groups": [g["name"] for g in kid["groups"] for kid in config["kids"] if kid["name"] == kid_name][0] if any(k["name"] == kid_name for k in config["kids"]) else []
        }
    
    def update_kid_groups(self, kid_name: str, new_groups: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        Replace all groups for a kid with new groups
        
        Args:
            kid_name: Name of the kid
            new_groups: List of dicts with 'name' and 'jid'
            
        Returns:
            Dictionary with update result
        """
        config = self.load_config()
        
        # Find the kid
        kid_found = False
        for kid in config.get("kids", []):
            if kid["name"] == kid_name:
                kid_found = True
                kid["groups"] = new_groups
                break
        
        if not kid_found:
            return {
                "success": False,
                "message": f"Kid '{kid_name}' not found in configuration"
            }
        
        self.save_config(config)
        return {
            "success": True,
            "message": f"Groups updated for '{kid_name}' successfully",
            "new_groups": [g["name"] for g in new_groups]
        }