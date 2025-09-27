"""
Configuration Management for Waste2Taste API

This module handles all configuration settings for the Waste2Taste API,
including database connections, environment settings, and feature flags.

Configuration is loaded from environment variables with sensible defaults
for development. For production deployment, ensure all required environment
variables are properly set.

Required Environment Variables:
- SNOWFLAKE_ACCOUNT: Your Snowflake account identifier
- SNOWFLAKE_USER: Database username
- SNOWFLAKE_PASSWORD: Database password

Optional Environment Variables (with defaults):
- SNOWFLAKE_DATABASE: Database name (default: WASTE2TASTE_DB)
- SNOWFLAKE_SCHEMA: Schema name (default: PUBLIC)
- SNOWFLAKE_WAREHOUSE: Warehouse name (default: COMPUTE_WH)
- SNOWFLAKE_ROLE: User role (default: ACCOUNTADMIN)
- FLASK_ENV: Environment (default: development)
- FLASK_DEBUG: Debug mode (default: True)
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
# This is useful for development environments
load_dotenv()

class Config:
    """
    Waste2Taste API configuration class.
    
    This class centralizes all configuration settings for the Waste2Taste API
    and provides a clean interface for accessing environment-specific values.
    All sensitive values should be stored as environment variables.
    """
    
    # Snowflake Database Configuration
    # These are required for database connectivity
    SNOWFLAKE_ACCOUNT = os.getenv('SNOWFLAKE_ACCOUNT')
    SNOWFLAKE_USER = os.getenv('SNOWFLAKE_USER')
    SNOWFLAKE_PASSWORD = os.getenv('SNOWFLAKE_PASSWORD')
    
    # Snowflake Database Settings with Defaults
    # These have sensible defaults but can be customized per environment
    SNOWFLAKE_DATABASE = os.getenv('SNOWFLAKE_DATABASE', 'WASTE2TASTE_DB')
    SNOWFLAKE_SCHEMA = os.getenv('SNOWFLAKE_SCHEMA', 'PUBLIC')
    SNOWFLAKE_WAREHOUSE = os.getenv('SNOWFLAKE_WAREHOUSE', 'COMPUTE_WH')
    SNOWFLAKE_ROLE = os.getenv('SNOWFLAKE_ROLE', 'ACCOUNTADMIN')
    
    # Flask Application Settings
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Supabase Configuration
    SUPABASE_URL = os.getenv('SUPABASE_URL')
    SUPABASE_KEY = os.getenv('SUPABASE_KEY')
    SUPABASE_TABLE_NAME = os.getenv('SUPABASE_TABLE_NAME', 'food_disposal_data')
    
    @classmethod
    def validate_config(cls):
        """
        Validate that all required configuration values are present.
        
        Returns:
            tuple: (is_valid: bool, missing_configs: list)
        """
        required_configs = [
            'SNOWFLAKE_ACCOUNT',
            'SNOWFLAKE_USER', 
            'SNOWFLAKE_PASSWORD'
        ]
        
        # Supabase configs are optional for backwards compatibility
        supabase_configs = ['SUPABASE_URL', 'SUPABASE_KEY']
        
        missing = []
        for config in required_configs:
            if not getattr(cls, config):
                missing.append(config)
        
        return len(missing) == 0, missing
    
    @classmethod
    def is_supabase_configured(cls):
        """
        Check if Supabase configuration is available.
        
        Returns:
            bool: True if Supabase is properly configured
        """
        return bool(cls.SUPABASE_URL and cls.SUPABASE_KEY)
    
    @classmethod
    def get_database_url(cls):
        """
        Construct database connection URL for logging/debugging.
        
        Returns:
            str: Sanitized database URL (password masked)
        """
        if not cls.SNOWFLAKE_ACCOUNT:
            return "Database not configured"
            
        return f"{cls.SNOWFLAKE_USER}@{cls.SNOWFLAKE_ACCOUNT}/{cls.SNOWFLAKE_DATABASE}.{cls.SNOWFLAKE_SCHEMA}"