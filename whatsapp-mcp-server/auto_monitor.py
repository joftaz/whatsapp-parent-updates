#!/usr/bin/env python3
"""
Automatic Kids WhatsApp Monitoring Script

This script runs the kids monitoring automatically without requiring Claude/Cursor.
Designed to be run via cron job for periodic monitoring.

Usage:
  python auto_monitor.py [--hours-back 24] [--config CONFIG_FILE]
"""

import sys
import os
import argparse
import logging
from datetime import datetime
from pathlib import Path

# Add the current directory to Python path to import local modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kids_monitoring import KidsMonitoringManager
from main import list_messages as mcp_list_messages, send_message as mcp_send_message

def setup_logging():
    """Set up logging for the automatic monitoring"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / "auto_monitor.log"),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger(__name__)

def check_whatsapp_bridge():
    """Check if WhatsApp bridge is running"""
    try:
        # Try to get a simple response from the MCP functions
        from main import list_chats
        list_chats(limit=1)
        return True
    except Exception as e:
        return False

def run_monitoring(hours_back=24, config_file="kids_monitoring_config.json"):
    """Run the kids monitoring process"""
    logger = setup_logging()
    
    logger.info(f"Starting automatic kids monitoring (looking back {hours_back} hours)")
    
    # Check if WhatsApp bridge is running
    if not check_whatsapp_bridge():
        logger.error("WhatsApp bridge is not running or not accessible")
        logger.error("Please start the bridge with: cd whatsapp-bridge && go run main.go")
        return False
    
    # Initialize monitoring manager
    monitoring_manager = KidsMonitoringManager(config_file)
    
    # Check if configuration exists
    config = monitoring_manager.load_config()
    if not config.get("kids"):
        logger.error("No kids configured. Please run setup first.")
        return False
    
    if not config.get("parent_notification_group"):
        logger.error("No parent notification group configured. Please run setup first.")
        return False
    
    logger.info(f"Monitoring {len(config['kids'])} kids")
    for kid in config['kids']:
        logger.info(f"  - {kid['name']}: {len(kid['groups'])} groups")
    
    try:
        # Use MCP functions directly (they return proper dictionaries)
        def list_messages_wrapper(**kwargs):
            return mcp_list_messages(**kwargs)
        
        def send_message_wrapper(recipient, message):
            return mcp_send_message(recipient, message)
        
        # Run monitoring
        result = monitoring_manager.monitor_groups(
            list_messages_wrapper,
            send_message_wrapper,
            hours_back
        )
        
        # Log results
        logger.info(f"Monitoring completed:")
        logger.info(f"  - Kids processed: {result['kids_processed']}")
        logger.info(f"  - Messages analyzed: {result['messages_analyzed']}")
        logger.info(f"  - Notifications sent: {result['notifications_sent']}")
        
        # Log summaries
        for summary in result.get('summaries', []):
            if summary['sent_successfully']:
                logger.info(f"  - Summary sent for {summary['kid_name']}")
            else:
                logger.error(f"  - Failed to send summary for {summary['kid_name']}: {summary.get('error', 'Unknown error')}")
        
        return True
        
    except Exception as e:
        logger.error(f"Error during monitoring: {str(e)}")
        return False

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Automatic Kids WhatsApp Monitoring")
    parser.add_argument("--hours-back", type=int, default=24, 
                       help="Hours back to check for messages (default: 24)")
    parser.add_argument("--config", default="kids_monitoring_config.json",
                       help="Configuration file path (default: kids_monitoring_config.json)")
    
    args = parser.parse_args()
    
    # Change to script directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # Run monitoring
    success = run_monitoring(args.hours_back, args.config)
    
    if success:
        print(f"Automatic monitoring completed successfully at {datetime.now()}")
        sys.exit(0)
    else:
        print(f"Automatic monitoring failed at {datetime.now()}")
        sys.exit(1)

if __name__ == "__main__":
    main()