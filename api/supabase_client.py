"""
Supabase Client for Waste2Taste API

This module handles all interactions with the Supabase database for storing
and retrieving food disposal data from Raspberry Pi sensors.

Key Features:
- Fetch latest disposal data for analysis
- Store new disposal measurements from sensors
- Handle connection errors gracefully
- Convert data between Supabase and API formats
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from supabase import create_client, Client
from config import Config

logger = logging.getLogger(__name__)

class SupabaseClient:
    """
    Client for interacting with Supabase database for food disposal data.
    
    This class provides methods to fetch disposal data for analysis and
    store new measurements from Raspberry Pi sensors.
    """
    
    def __init__(self):
        """
        Initialize the Supabase client.
        
        Raises:
            ValueError: If Supabase configuration is missing
            Exception: If connection to Supabase fails
        """
        self.client: Optional[Client] = None
        self.table_name = Config.SUPABASE_TABLE_NAME
        
        if not Config.is_supabase_configured():
            logger.warning("Supabase not configured - auto-fetch features will be disabled")
            return
            
        try:
            self.client = create_client(Config.SUPABASE_URL, Config.SUPABASE_KEY)
            logger.info("Successfully connected to Supabase")
            
            # Test the connection
            self._test_connection()
            
        except Exception as e:
            logger.error(f"Failed to initialize Supabase client: {str(e)}")
            raise
    
    def _test_connection(self):
        """
        Test the Supabase connection by attempting a simple query.
        
        Raises:
            Exception: If connection test fails
        """
        try:
            # Simple query to test connection
            result = self.client.table(self.table_name).select("id").limit(1).execute()
            logger.debug("Supabase connection test successful")
        except Exception as e:
            logger.error(f"Supabase connection test failed: {str(e)}")
            raise
    
    def is_available(self) -> bool:
        """
        Check if Supabase client is available and configured.
        
        Returns:
            bool: True if client is ready to use
        """
        return self.client is not None
    
    def fetch_latest_disposal_data(self, hours_back: int = 24, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Fetch the latest food disposal data from Supabase.
        
        Args:
            hours_back (int): How many hours back to fetch data (default: 24)
            limit (int): Maximum number of records to fetch (default: 100)
            
        Returns:
            List[Dict]: List of disposal data in API format
            
        Raises:
            Exception: If Supabase query fails
        """
        if not self.is_available():
            raise Exception("Supabase client not available")
        
        try:
            # Calculate the timestamp threshold
            threshold_time = datetime.now() - timedelta(hours=hours_back)
            threshold_iso = threshold_time.isoformat()
            
            logger.info(f"Fetching disposal data from last {hours_back} hours (since {threshold_iso})")
            
            # Query recent disposal data
            result = self.client.table(self.table_name)\
                .select("food_name, disposal_mass, timestamp, location, session_id")\
                .gte("timestamp", threshold_iso)\
                .order("timestamp", desc=True)\
                .limit(limit)\
                .execute()
            
            if not result.data:
                logger.info("No recent disposal data found in Supabase")
                return []
            
            logger.info(f"Retrieved {len(result.data)} disposal records from Supabase")
            
            # Convert to API format
            api_data = []
            for record in result.data:
                api_data.append({
                    "food_name": record["food_name"],
                    "disposal_mass": float(record["disposal_mass"])
                })
            
            return api_data
            
        except Exception as e:
            logger.error(f"Failed to fetch disposal data: {str(e)}")
            raise
    
    def store_disposal_data(self, food_name: str, disposal_mass: float, 
                          location: Optional[str] = None, session_id: Optional[str] = None) -> bool:
        """
        Store a new disposal measurement in Supabase.
        
        Args:
            food_name (str): Name of the food item
            disposal_mass (float): Mass of food disposed (in grams or units)
            location (str, optional): Location identifier (e.g., "dining_hall_1")
            session_id (str, optional): Session ID to group related measurements
            
        Returns:
            bool: True if storage was successful
        """
        if not self.is_available():
            logger.warning("Supabase not available - cannot store disposal data")
            return False
        
        try:
            data = {
                "food_name": food_name,
                "disposal_mass": disposal_mass,
                "timestamp": datetime.now().isoformat()
            }
            
            if location:
                data["location"] = location
            if session_id:
                data["session_id"] = session_id
            
            result = self.client.table(self.table_name).insert(data).execute()
            
            if result.data:
                logger.info(f"Successfully stored disposal data: {food_name} - {disposal_mass}")
                return True
            else:
                logger.error("Failed to store disposal data - no data returned")
                return False
                
        except Exception as e:
            logger.error(f"Error storing disposal data: {str(e)}")
            return False
    
    def store_bulk_disposal_data(self, disposal_records: List[Dict[str, Any]]) -> bool:
        """
        Store multiple disposal measurements in a single transaction.
        
        Args:
            disposal_records (List[Dict]): List of disposal records to store
                Each record should have: food_name, disposal_mass
                Optional: location, session_id
                
        Returns:
            bool: True if all records were stored successfully
        """
        if not self.is_available():
            logger.warning("Supabase not available - cannot store bulk disposal data")
            return False
        
        if not disposal_records:
            logger.warning("No disposal records provided for bulk storage")
            return False
        
        try:
            # Prepare records with timestamps
            prepared_records = []
            current_time = datetime.now().isoformat()
            
            for record in disposal_records:
                data = {
                    "food_name": record["food_name"],
                    "disposal_mass": float(record["disposal_mass"]),
                    "timestamp": current_time
                }
                
                if "location" in record:
                    data["location"] = record["location"]
                if "session_id" in record:
                    data["session_id"] = record["session_id"]
                    
                prepared_records.append(data)
            
            result = self.client.table(self.table_name).insert(prepared_records).execute()
            
            if result.data:
                logger.info(f"Successfully stored {len(prepared_records)} disposal records")
                return True
            else:
                logger.error("Failed to store bulk disposal data - no data returned")
                return False
                
        except Exception as e:
            logger.error(f"Error storing bulk disposal data: {str(e)}")
            return False
    
    def get_disposal_summary(self, hours_back: int = 24) -> Dict[str, Any]:
        """
        Get summary statistics for recent disposal data.
        
        Args:
            hours_back (int): How many hours back to analyze (default: 24)
            
        Returns:
            Dict: Summary statistics including total records, unique foods, etc.
        """
        if not self.is_available():
            return {"error": "Supabase not available"}
        
        try:
            # Calculate the timestamp threshold
            threshold_time = datetime.now() - timedelta(hours=hours_back)
            threshold_iso = threshold_time.isoformat()
            
            # Get recent records
            result = self.client.table(self.table_name)\
                .select("food_name, disposal_mass, timestamp")\
                .gte("timestamp", threshold_iso)\
                .execute()
            
            if not result.data:
                return {
                    "total_records": 0,
                    "unique_foods": 0,
                    "total_disposal_mass": 0,
                    "average_disposal_mass": 0,
                    "time_range_hours": hours_back
                }
            
            records = result.data
            total_mass = sum(float(r["disposal_mass"]) for r in records)
            unique_foods = len(set(r["food_name"] for r in records))
            
            return {
                "total_records": len(records),
                "unique_foods": unique_foods,
                "total_disposal_mass": round(total_mass, 2),
                "average_disposal_mass": round(total_mass / len(records), 2),
                "time_range_hours": hours_back,
                "oldest_record": min(r["timestamp"] for r in records),
                "newest_record": max(r["timestamp"] for r in records)
            }
            
        except Exception as e:
            logger.error(f"Error getting disposal summary: {str(e)}")
            return {"error": str(e)}
    
    def close(self):
        """
        Close the Supabase client connection.
        
        Note: The Supabase Python client doesn't require explicit closing,
        but this method is provided for consistency with other database clients.
        """
        if self.client:
            logger.info("Supabase client connection closed")
            self.client = None