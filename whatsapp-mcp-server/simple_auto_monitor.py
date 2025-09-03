#!/usr/bin/env python3
"""
Simple Automatic Kids WhatsApp Monitoring Script

This script directly uses the monitoring manager without MCP dependencies.
"""

import sys
import os
import logging
from datetime import datetime
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kids_monitoring import KidsMonitoringManager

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

def run_monitoring():
    """Run the monitoring using monitor_kids_groups MCP tool"""
    logger = setup_logging()
    
    logger.info("Starting automatic kids monitoring using MCP tool...")
    
    try:
        # Import the MCP function
        from main import monitor_kids_groups
        
        # Run the monitoring (this should work since it's an MCP tool)
        result = monitor_kids_groups(hours_back=24)
        
        logger.info("Monitoring completed:")
        logger.info(f"Result: {result}")
        
        return True
        
    except Exception as e:
        logger.error(f"Error during monitoring: {str(e)}")
        return False

def main():
    """Main function"""
    # Change to script directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # Run monitoring
    success = run_monitoring()
    
    if success:
        print(f"Simple automatic monitoring completed at {datetime.now()}")
        sys.exit(0)
    else:
        print(f"Simple automatic monitoring failed at {datetime.now()}")
        sys.exit(1)

if __name__ == "__main__":
    main()