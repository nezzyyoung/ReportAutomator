"""
Configuration Manager for Report Automator
Handles client configurations and application settings
"""

import json
import os
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

class ConfigManager:
    def __init__(self, config_file='config/clients.json'):
        """Initialize the configuration manager"""
        self.config_file = config_file
        self.config_dir = os.path.dirname(config_file)
        self._ensure_config_directory()
        self._load_default_config()
    
    def _ensure_config_directory(self):
        """Ensure the config directory exists"""
        if not os.path.exists(self.config_dir):
            os.makedirs(self.config_dir)
    
    def _load_default_config(self):
        """Load or create default configuration"""
        if not os.path.exists(self.config_file):
            default_config = {
                "clients": {
                    "client_001": {
                        "name": "ABC Corporation",
                        "email": "client@abccorp.com",
                        "report_type": "pdf",
                        "schedule": "weekly",
                        "data_source": "data/abc_corp_data.xlsx",
                        "template": "business_report",
                        "send_time": "09:00",
                        "timezone": "UTC"
                    },
                    "boss": {
                        "name": "Boss Name",
                        "email": "boss@company.com",
                        "report_type": "excel",
                        "schedule": "daily",
                        "data_source": "data/company_summary.xlsx",
                        "template": "executive_summary",
                        "send_time": "08:00",
                        "timezone": "UTC"
                    }
                }
            }
            self._save_config(default_config)
            logger.info("Created default client configuration")
        
        with open(self.config_file, 'r') as f:
            self.config = json.load(f)
    
    def _save_config(self, config):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=4)
    
    def get_client_config(self, client_id: str) -> Optional[Dict]:
        """Get configuration for a specific client"""
        return self.config.get('clients', {}).get(client_id)
    
    def get_all_clients(self) -> List[str]:
        """Get list of all client IDs"""
        return list(self.config.get('clients', {}).keys())
    
    def add_client(self, client_id: str, client_config: Dict):
        """Add a new client configuration"""
        if 'clients' not in self.config:
            self.config['clients'] = {}
        
        self.config['clients'][client_id] = client_config
        self._save_config(self.config)
        logger.info(f"Added client configuration for: {client_id}")
    
    def update_client(self, client_id: str, client_config: Dict):
        """Update existing client configuration"""
        if client_id in self.config.get('clients', {}):
            self.config['clients'][client_id].update(client_config)
            self._save_config(self.config)
            logger.info(f"Updated client configuration for: {client_id}")
        else:
            logger.warning(f"Client not found: {client_id}")
    
    def remove_client(self, client_id: str):
        """Remove a client configuration"""
        if client_id in self.config.get('clients', {}):
            del self.config['clients'][client_id]
            self._save_config(self.config)
            logger.info(f"Removed client configuration for: {client_id}")
        else:
            logger.warning(f"Client not found: {client_id}")
    
    def get_app_config(self, key: str, default=None):
        """Get application configuration value"""
        return self.config.get(key, default)
