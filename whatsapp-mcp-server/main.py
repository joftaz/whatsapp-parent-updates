from typing import List, Dict, Any, Optional
from mcp.server.fastmcp import FastMCP
from whatsapp import (
    search_contacts as whatsapp_search_contacts,
    list_messages as whatsapp_list_messages,
    list_messages_as_dicts as whatsapp_list_messages_as_dicts,
    list_chats as whatsapp_list_chats,
    get_chat as whatsapp_get_chat,
    get_direct_chat_by_contact as whatsapp_get_direct_chat_by_contact,
    get_contact_chats as whatsapp_get_contact_chats,
    get_last_interaction as whatsapp_get_last_interaction,
    get_message_context as whatsapp_get_message_context,
    send_message as whatsapp_send_message,
    send_file as whatsapp_send_file,
    send_audio_message as whatsapp_audio_voice_message,
    download_media as whatsapp_download_media
)
from kids_monitoring import KidsMonitoringManager

# Initialize FastMCP server
mcp = FastMCP("whatsapp")

# Initialize Kids Monitoring Manager
monitoring_manager = KidsMonitoringManager()

@mcp.tool()
def search_contacts(query: str) -> List[Dict[str, Any]]:
    """Search WhatsApp contacts by name or phone number.
    
    Args:
        query: Search term to match against contact names or phone numbers
    """
    contacts = whatsapp_search_contacts(query)
    return contacts

@mcp.tool()
def list_messages(
    after: Optional[str] = None,
    before: Optional[str] = None,
    sender_phone_number: Optional[str] = None,
    chat_jid: Optional[str] = None,
    query: Optional[str] = None,
    limit: int = 20,
    page: int = 0,
    include_context: bool = True,
    context_before: int = 1,
    context_after: int = 1
) -> List[Dict[str, Any]]:
    """Get WhatsApp messages matching specified criteria with optional context.
    
    Args:
        after: Optional ISO-8601 formatted string to only return messages after this date
        before: Optional ISO-8601 formatted string to only return messages before this date
        sender_phone_number: Optional phone number to filter messages by sender
        chat_jid: Optional chat JID to filter messages by chat
        query: Optional search term to filter messages by content
        limit: Maximum number of messages to return (default 20)
        page: Page number for pagination (default 0)
        include_context: Whether to include messages before and after matches (default True)
        context_before: Number of messages to include before each match (default 1)
        context_after: Number of messages to include after each match (default 1)
    """
    messages = whatsapp_list_messages_as_dicts(
        after=after,
        before=before,
        sender_phone_number=sender_phone_number,
        chat_jid=chat_jid,
        query=query,
        limit=limit,
        page=page
    )
    return messages

@mcp.tool()
def list_chats(
    query: Optional[str] = None,
    limit: int = 20,
    page: int = 0,
    include_last_message: bool = True,
    sort_by: str = "last_active"
) -> List[Dict[str, Any]]:
    """Get WhatsApp chats matching specified criteria.
    
    Args:
        query: Optional search term to filter chats by name or JID
        limit: Maximum number of chats to return (default 20)
        page: Page number for pagination (default 0)
        include_last_message: Whether to include the last message in each chat (default True)
        sort_by: Field to sort results by, either "last_active" or "name" (default "last_active")
    """
    chats = whatsapp_list_chats(
        query=query,
        limit=limit,
        page=page,
        include_last_message=include_last_message,
        sort_by=sort_by
    )
    return chats

@mcp.tool()
def get_chat(chat_jid: str, include_last_message: bool = True) -> Dict[str, Any]:
    """Get WhatsApp chat metadata by JID.
    
    Args:
        chat_jid: The JID of the chat to retrieve
        include_last_message: Whether to include the last message (default True)
    """
    chat = whatsapp_get_chat(chat_jid, include_last_message)
    return chat

@mcp.tool()
def get_direct_chat_by_contact(sender_phone_number: str) -> Dict[str, Any]:
    """Get WhatsApp chat metadata by sender phone number.
    
    Args:
        sender_phone_number: The phone number to search for
    """
    chat = whatsapp_get_direct_chat_by_contact(sender_phone_number)
    return chat

@mcp.tool()
def get_contact_chats(jid: str, limit: int = 20, page: int = 0) -> List[Dict[str, Any]]:
    """Get all WhatsApp chats involving the contact.
    
    Args:
        jid: The contact's JID to search for
        limit: Maximum number of chats to return (default 20)
        page: Page number for pagination (default 0)
    """
    chats = whatsapp_get_contact_chats(jid, limit, page)
    return chats

@mcp.tool()
def get_last_interaction(jid: str) -> str:
    """Get most recent WhatsApp message involving the contact.
    
    Args:
        jid: The JID of the contact to search for
    """
    message = whatsapp_get_last_interaction(jid)
    return message

@mcp.tool()
def get_message_context(
    message_id: str,
    before: int = 5,
    after: int = 5
) -> Dict[str, Any]:
    """Get context around a specific WhatsApp message.
    
    Args:
        message_id: The ID of the message to get context for
        before: Number of messages to include before the target message (default 5)
        after: Number of messages to include after the target message (default 5)
    """
    context = whatsapp_get_message_context(message_id, before, after)
    return context

@mcp.tool()
def send_message(
    recipient: str,
    message: str
) -> Dict[str, Any]:
    """Send a WhatsApp message to a person or group. For group chats use the JID.

    Args:
        recipient: The recipient - either a phone number with country code but no + or other symbols,
                 or a JID (e.g., "123456789@s.whatsapp.net" or a group JID like "123456789@g.us")
        message: The message text to send
    
    Returns:
        A dictionary containing success status and a status message
    """
    # Validate input
    if not recipient:
        return {
            "success": False,
            "message": "Recipient must be provided"
        }
    
    # Call the whatsapp_send_message function with the unified recipient parameter
    success, status_message = whatsapp_send_message(recipient, message)
    return {
        "success": success,
        "message": status_message
    }

@mcp.tool()
def send_file(recipient: str, media_path: str) -> Dict[str, Any]:
    """Send a file such as a picture, raw audio, video or document via WhatsApp to the specified recipient. For group messages use the JID.
    
    Args:
        recipient: The recipient - either a phone number with country code but no + or other symbols,
                 or a JID (e.g., "123456789@s.whatsapp.net" or a group JID like "123456789@g.us")
        media_path: The absolute path to the media file to send (image, video, document)
    
    Returns:
        A dictionary containing success status and a status message
    """
    
    # Call the whatsapp_send_file function
    success, status_message = whatsapp_send_file(recipient, media_path)
    return {
        "success": success,
        "message": status_message
    }

@mcp.tool()
def send_audio_message(recipient: str, media_path: str) -> Dict[str, Any]:
    """Send any audio file as a WhatsApp audio message to the specified recipient. For group messages use the JID. If it errors due to ffmpeg not being installed, use send_file instead.
    
    Args:
        recipient: The recipient - either a phone number with country code but no + or other symbols,
                 or a JID (e.g., "123456789@s.whatsapp.net" or a group JID like "123456789@g.us")
        media_path: The absolute path to the audio file to send (will be converted to Opus .ogg if it's not a .ogg file)
    
    Returns:
        A dictionary containing success status and a status message
    """
    success, status_message = whatsapp_audio_voice_message(recipient, media_path)
    return {
        "success": success,
        "message": status_message
    }

@mcp.tool()
def download_media(message_id: str, chat_jid: str) -> Dict[str, Any]:
    """Download media from a WhatsApp message and get the local file path.
    
    Args:
        message_id: The ID of the message containing the media
        chat_jid: The JID of the chat containing the message
    
    Returns:
        A dictionary containing success status, a status message, and the file path if successful
    """
    file_path = whatsapp_download_media(message_id, chat_jid)
    
    if file_path:
        return {
            "success": True,
            "message": "Media downloaded successfully",
            "file_path": file_path
        }
    else:
        return {
            "success": False,
            "message": "Failed to download media"
        }

# Kids Monitoring Tools
@mcp.tool()
def setup_kid_groups(kid_name: str, group_names: List[str]) -> Dict[str, Any]:
    """Setup monitoring for a kid by searching for group JIDs from group names.
    
    Args:
        kid_name: Name of the kid (e.g., "Alice", "Bob")
        group_names: List of group names to search for (e.g., ["Grade 3A", "Soccer Team"])
    
    Returns:
        Dictionary with found groups, not found groups, and suggested matches for manual selection
    """
    try:
        result = monitoring_manager.setup_kid_groups(
            kid_name, 
            group_names, 
            lambda **kwargs: whatsapp_list_chats(**kwargs)
        )
        return result
    except Exception as e:
        return {
            "error": f"Failed to setup kid groups: {str(e)}"
        }

@mcp.tool()
def confirm_kid_setup(kid_name: str, confirmed_groups: List[Dict[str, str]]) -> Dict[str, Any]:
    """Confirm and save a kid's group configuration after reviewing setup results.
    
    Args:
        kid_name: Name of the kid
        confirmed_groups: List of confirmed groups, each with 'name' and 'jid' keys
                         Example: [{"name": "Grade 3A", "jid": "123456@g.us"}]
    
    Returns:
        Success status and message
    """
    try:
        success = monitoring_manager.confirm_kid_setup(kid_name, confirmed_groups)
        return {
            "success": success,
            "message": f"Successfully saved configuration for {kid_name} with {len(confirmed_groups)} groups"
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Failed to save kid configuration: {str(e)}"
        }

@mcp.tool()
def set_parent_notification_group(group_jid: str) -> Dict[str, Any]:
    """Set the WhatsApp group where monitoring summaries will be sent.
    
    Args:
        group_jid: JID of the parent notification group (e.g., "parent-updates@g.us")
                  Use list_chats to find the correct JID
    
    Returns:
        Success status and message
    """
    try:
        success = monitoring_manager.set_parent_notification_group(group_jid)
        return {
            "success": success,
            "message": f"Parent notification group set to: {group_jid}"
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Failed to set parent notification group: {str(e)}"
        }

@mcp.tool()
def monitor_kids_groups(hours_back: Optional[int] = None) -> Dict[str, Any]:
    """Monitor all configured kids' groups for important messages and send summaries.
    
    Args:
        hours_back: How many hours back to check for new messages (None = auto-calculate from last run, or prompt user if no previous runs)
    
    Returns:
        Monitoring results including summaries sent and statistics
    """
    try:
        def send_message_wrapper(recipient, message):
            success, status_message = whatsapp_send_message(recipient, message)
            return {"success": success, "message": status_message}
            
        result = monitoring_manager.monitor_groups(
            lambda **kwargs: whatsapp_list_messages_as_dicts(**kwargs),
            send_message_wrapper,
            hours_back
        )
        return result
    except Exception as e:
        return {
            "error": f"Failed to monitor kids groups: {str(e)}"
        }

@mcp.tool()  
def get_kids_monitoring_status() -> Dict[str, Any]:
    """Get current kids monitoring configuration and last run information.
    
    Returns:
        Current configuration, last run statistics, and setup status
    """
    try:
        status = monitoring_manager.get_monitoring_status()
        return status
    except Exception as e:
        return {
            "error": f"Failed to get monitoring status: {str(e)}"
        }

@mcp.tool()
def remove_kid(kid_name: str) -> Dict[str, Any]:
    """Remove a kid completely from monitoring configuration.
    
    Args:
        kid_name: Name of the kid to remove from monitoring
    
    Returns:
        Success status and remaining kids list
    """
    try:
        result = monitoring_manager.remove_kid(kid_name)
        return result
    except Exception as e:
        return {
            "success": False,
            "message": f"Failed to remove kid: {str(e)}"
        }

@mcp.tool()
def remove_kid_group(kid_name: str, group_name: str) -> Dict[str, Any]:
    """Remove a specific group from a kid's monitoring configuration.
    
    Args:
        kid_name: Name of the kid
        group_name: Name of the group to remove
    
    Returns:
        Success status and remaining groups for the kid
    """
    try:
        result = monitoring_manager.remove_kid_group(kid_name, group_name)
        return result
    except Exception as e:
        return {
            "success": False,
            "message": f"Failed to remove group: {str(e)}"
        }

@mcp.tool()
def update_kid_groups(kid_name: str, new_groups: List[Dict[str, str]]) -> Dict[str, Any]:
    """Replace all groups for a kid with new groups.
    
    Args:
        kid_name: Name of the kid
        new_groups: List of group dictionaries with 'name' and 'jid' keys
                   Example: [{"name": "Class A", "jid": "123@g.us"}]
    
    Returns:
        Success status and new groups list
    """
    try:
        result = monitoring_manager.update_kid_groups(kid_name, new_groups)
        return result
    except Exception as e:
        return {
            "success": False,
            "message": f"Failed to update kid groups: {str(e)}"
        }

@mcp.tool()
def get_ai_config() -> Dict[str, Any]:
    """Get current AI summarization configuration.
    
    Returns:
        Current AI configuration settings
    """
    try:
        ai_config = monitoring_manager.load_ai_config()
        return {
            "success": True,
            "ai_config": ai_config
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Failed to get AI config: {str(e)}"
        }

@mcp.tool()
def set_ai_enabled(enabled: bool) -> Dict[str, Any]:
    """Enable or disable AI summarization.
    
    Args:
        enabled: True to enable AI, False to disable
    
    Returns:
        Success status and updated configuration
    """
    try:
        config = monitoring_manager.load_config()
        if "ai_summarization" not in config:
            config["ai_summarization"] = monitoring_manager.load_ai_config()
        
        config["ai_summarization"]["enabled"] = enabled
        monitoring_manager.save_config(config)
        
        return {
            "success": True,
            "message": f"AI summarization {'enabled' if enabled else 'disabled'}",
            "ai_enabled": enabled
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Failed to update AI config: {str(e)}"
        }

@mcp.tool()
def set_ai_provider(provider: str, model: str = None, api_key_env_var: str = None) -> Dict[str, Any]:
    """Set AI provider and model.
    
    Args:
        provider: AI provider name (e.g., 'claude', 'openai')
        model: Model name (optional, will use defaults)
        api_key_env_var: Environment variable for API key (optional)
    
    Returns:
        Success status and updated configuration
    """
    try:
        config = monitoring_manager.load_config()
        if "ai_summarization" not in config:
            config["ai_summarization"] = monitoring_manager.load_ai_config()
        
        config["ai_summarization"]["provider"] = provider
        
        if model:
            config["ai_summarization"]["model"] = model
        
        if api_key_env_var:
            config["ai_summarization"]["api_key_env_var"] = api_key_env_var
        
        monitoring_manager.save_config(config)
        
        return {
            "success": True,
            "message": f"AI provider set to {provider}" + (f" with model {model}" if model else ""),
            "provider": provider,
            "model": config["ai_summarization"]["model"]
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Failed to update AI provider: {str(e)}"
        }

if __name__ == "__main__":
    # Initialize and run the server
    mcp.run(transport='stdio')