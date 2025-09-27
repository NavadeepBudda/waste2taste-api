"""
Waste2Taste Snowflake Database Client

This module provides a comprehensive interface for interacting with Snowflake
database services for the Waste2Taste project, including traditional database 
operations and AI-powered recommendations using Snowflake Cortex.

Key Features:
- Database connection management with automatic reconnection
- Table initialization and schema management
- Food disposal data storage and retrieval
- AI-powered recipe recommendations using Snowflake Cortex
- Recommendation storage and analytics
- Robust error handling and fallback mechanisms

Database Schema:
- FOOD_DISPOSAL_DATA: Stores raw food disposal information
- FOOD_RECOMMENDATIONS: Stores generated recipe recommendations

AI Integration:
- Uses Snowflake Cortex (Mixtral-8x7b) for intelligent recipe analysis
- Provides structured recipe improvement suggestions
- Handles AI service failures gracefully with fallback recommendations
"""

import snowflake.connector
from snowflake.snowpark import Session
import pandas as pd
import logging
from typing import Dict, Any, Optional, List
from config import Config

# Configure logging for database operations
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Attempt to import Snowflake ML registry for advanced features
# This is optional and the system works without it
try:
    from snowflake.ml import registry
    ML_REGISTRY_AVAILABLE = True
    logger.debug("Snowflake ML Registry available")
except ImportError:
    ML_REGISTRY_AVAILABLE = False
    registry = None
    logger.debug("Snowflake ML Registry not available - using basic functionality")

class SnowflakeClient:
    """
    Comprehensive Snowflake database client for the Waste2Taste project.
    
    This class manages all interactions with Snowflake for the Waste2Taste API,
    including:
    - Database connections and session management
    - Data storage and retrieval operations
    - AI-powered recommendation generation
    - Error handling and recovery
    
    The client automatically handles connection issues and provides
    fallback mechanisms for robust operation in production environments.
    
    Attributes:
        connection: Direct Snowflake database connection
        session: Snowpark session for advanced operations
        model_registry: ML model registry (if available)
    """
    def __init__(self):
        self.connection = None
        self.session = None
        self.model_registry = None
        self._connect()
    
    def _connect(self):
        try:
            self.connection = snowflake.connector.connect(
                account=Config.SNOWFLAKE_ACCOUNT,
                user=Config.SNOWFLAKE_USER,
                password=Config.SNOWFLAKE_PASSWORD,
                database=Config.SNOWFLAKE_DATABASE,
                schema=Config.SNOWFLAKE_SCHEMA,
                warehouse=Config.SNOWFLAKE_WAREHOUSE,
                role=Config.SNOWFLAKE_ROLE
            )
            
            connection_params = {
                "account": Config.SNOWFLAKE_ACCOUNT,
                "user": Config.SNOWFLAKE_USER,
                "password": Config.SNOWFLAKE_PASSWORD,
                "database": Config.SNOWFLAKE_DATABASE,
                "schema": Config.SNOWFLAKE_SCHEMA,
                "warehouse": Config.SNOWFLAKE_WAREHOUSE,
                "role": Config.SNOWFLAKE_ROLE
            }
            
            self.session = Session.builder.configs(connection_params).create()
            
            if ML_REGISTRY_AVAILABLE and registry:
                try:
                    self.model_registry = registry.Registry(session=self.session)
                except:
                    self.model_registry = None
                    logger.warning("ML Registry not available, using basic functionality")
            else:
                self.model_registry = None
                logger.warning("ML Registry not available, using basic functionality")
            
            self._initialize_database()
            logger.info("Successfully connected to Snowflake")
            
        except Exception as e:
            logger.error(f"Failed to connect to Snowflake: {str(e)}")
            raise
    
    def _initialize_database(self):
        try:
            cursor = self.connection.cursor()
            
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {Config.SNOWFLAKE_DATABASE}")
            cursor.execute(f"USE DATABASE {Config.SNOWFLAKE_DATABASE}")
            cursor.execute(f"CREATE SCHEMA IF NOT EXISTS {Config.SNOWFLAKE_SCHEMA}")
            cursor.execute(f"USE SCHEMA {Config.SNOWFLAKE_SCHEMA}")
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS FOOD_DISPOSAL_DATA (
                    ID NUMBER AUTOINCREMENT PRIMARY KEY,
                    FOOD_NAME STRING NOT NULL,
                    DISPOSAL_MASS FLOAT NOT NULL,
                    ANALYSIS_DATE TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                    CREATED_AT TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS FOOD_RECOMMENDATIONS (
                    ID NUMBER AUTOINCREMENT PRIMARY KEY,
                    FOOD_NAME STRING NOT NULL,
                    DISPOSAL_MASS FLOAT NOT NULL,
                    DISLIKE_RANK INTEGER NOT NULL,
                    ALTERNATIVE_RECIPE STRING NOT NULL,
                    SIMILAR_INGREDIENTS STRING,
                    IMPROVEMENTS STRING,
                    ESTIMATED_POPULARITY FLOAT,
                    CREATED_AT TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
                )
            """)
            
            cursor.close()
            logger.info("Database initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize database: {str(e)}")
            raise
    
    def store_food_data(self, food_data: List[Dict[str, Any]]) -> bool:
        try:
            cursor = self.connection.cursor()
            
            for item in food_data:
                cursor.execute("""
                    INSERT INTO FOOD_DISPOSAL_DATA (FOOD_NAME, DISPOSAL_MASS)
                    VALUES (%s, %s)
                """, (item['food_name'], item['disposal_mass']))
            
            self.connection.commit()
            cursor.close()
            logger.info(f"Stored {len(food_data)} food items in database")
            return True
            
        except Exception as e:
            logger.error(f"Failed to store food data: {str(e)}")
            return False
    
    def get_ranked_food_data(self) -> List[Dict[str, Any]]:
        try:
            cursor = self.connection.cursor()
            
            cursor.execute("""
                SELECT FOOD_NAME, DISPOSAL_MASS,
                       ROW_NUMBER() OVER (ORDER BY DISPOSAL_MASS DESC) as DISLIKE_RANK
                FROM FOOD_DISPOSAL_DATA
                WHERE ANALYSIS_DATE >= CURRENT_DATE()
                ORDER BY DISPOSAL_MASS DESC
            """)
            
            results = cursor.fetchall()
            cursor.close()
            
            ranked_foods = []
            for i, row in enumerate(results, 1):
                ranked_foods.append({
                    'food_name': row[0],
                    'disposal_mass': row[1],
                    'rank': i  # Add the rank field that's expected
                })
            
            return ranked_foods
            
        except Exception as e:
            logger.error(f"Failed to get ranked food data: {str(e)}")
            return []
    
    def generate_ai_recommendations(self, food_name: str) -> Dict[str, Any]:
        try:
            # Check if connection is still valid
            if not self.connection:
                logger.info("No connection, reconnecting...")
                self._connect()
            
            prompt = f"""You are a professional chef assistant. The food item '{food_name}' has been identified as one of the least liked items in a university dining hall based on disposal data.

Please provide EXACTLY in this format:
RECIPE: [Alternative recipe name using similar ingredients]
INGREDIENTS: [List 3-5 likely original ingredients, comma separated]
IMPROVEMENTS: [Specific cooking/seasoning improvements for students]
POPULARITY: [Score from 1-10, number only]

Keep suggestions practical for dining hall preparation and student preferences.
Focus on familiar flavors, better seasoning, improved texture, or modern presentation."""

            # Use proper SQL escaping for the prompt
            escaped_prompt = prompt.replace("'", "''")
            
            # Execute the Cortex AI query using connection cursor
            cursor = self.connection.cursor()
            query = f"""
                SELECT SNOWFLAKE.CORTEX.COMPLETE(
                    'mixtral-8x7b',
                    '{escaped_prompt}'
                ) as recommendation
            """
            
            logger.info(f"Executing AI query for {food_name}")
            cursor.execute(query)
            result = cursor.fetchall()
            cursor.close()
            
            if result and len(result) > 0:
                recommendation_text = result[0][0]  # First row, first column
                logger.info(f"AI recommendation received for {food_name}: {recommendation_text[:100]}...")
                return self._parse_ai_recommendation(recommendation_text, food_name)
            else:
                logger.warning(f"No AI response for {food_name}, using fallback")
                return self._fallback_recommendation(food_name)
            
        except Exception as e:
            logger.error(f"Failed to generate AI recommendation for {food_name}: {str(e)}")
            logger.error(f"Error details: {type(e).__name__}")
            return self._fallback_recommendation(food_name)
    
    def _parse_ai_recommendation(self, ai_response: str, food_name: str) -> Dict[str, Any]:
        try:
            logger.info(f"Parsing AI response for {food_name}: {ai_response[:200]}...")
            
            lines = ai_response.strip().split('\n')
            
            recipe_name = f"Enhanced {food_name}"
            ingredients = [food_name.lower()]
            improvements = "Enhanced seasoning and presentation"
            popularity = 7.0
            
            # Find improvements section which might span multiple lines
            improvements_started = False
            improvements_lines = []
            
            for i, line in enumerate(lines):
                line = line.strip()
                if line.upper().startswith('RECIPE:'):
                    recipe_name = line.split(':', 1)[1].strip()
                    if recipe_name.startswith('[') and recipe_name.endswith(']'):
                        recipe_name = recipe_name[1:-1]
                    improvements_started = False
                
                elif line.upper().startswith('INGREDIENTS:'):
                    ing_text = line.split(':', 1)[1].strip()
                    if ing_text.startswith('[') and ing_text.endswith(']'):
                        ing_text = ing_text[1:-1]
                    ingredients = [ing.strip() for ing in ing_text.split(',') if ing.strip()]
                    improvements_started = False
                
                elif line.upper().startswith('IMPROVEMENTS:'):
                    imp_text = line.split(':', 1)[1].strip()
                    if imp_text:
                        improvements_lines.append(imp_text)
                    improvements_started = True
                
                elif line.upper().startswith('POPULARITY:'):
                    improvements_started = False
                    try:
                        import re
                        pop_text = line.split(':', 1)[1].strip()
                        if pop_text.startswith('[') and pop_text.endswith(']'):
                            pop_text = pop_text[1:-1]
                        numbers = re.findall(r'\d+\.?\d*', pop_text)
                        if numbers:
                            popularity = float(numbers[0])
                            # Ensure popularity is between 1-10
                            popularity = max(1.0, min(10.0, popularity))
                    except:
                        popularity = 7.0
                
                elif improvements_started and line and not line.upper().startswith(('RECIPE:', 'INGREDIENTS:', 'POPULARITY:')):
                    improvements_lines.append(line)
            
            # Join all improvement lines
            if improvements_lines:
                improvements = ' '.join(improvements_lines)
            
            result = {
                'recipe_name': recipe_name,
                'similar_ingredients': ingredients,
                'improvements': improvements,
                'estimated_popularity': popularity
            }
            
            logger.info(f"Successfully parsed AI recommendation for {food_name}: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to parse AI recommendation: {str(e)}")
            return self._fallback_recommendation(food_name)
    
    def _fallback_recommendation(self, food_name: str) -> Dict[str, Any]:
        return {
            'recipe_name': f"Improved {food_name}",
            'similar_ingredients': [food_name.lower()],
            'improvements': "Enhanced seasoning, better cooking technique, and improved presentation",
            'estimated_popularity': 7.0
        }
    
    def store_recommendations(self, recommendations: List[Dict[str, Any]]) -> bool:
        try:
            cursor = self.connection.cursor()
            
            for rec in recommendations:
                cursor.execute("""
                    INSERT INTO FOOD_RECOMMENDATIONS 
                    (FOOD_NAME, DISPOSAL_MASS, DISLIKE_RANK, ALTERNATIVE_RECIPE, 
                     SIMILAR_INGREDIENTS, IMPROVEMENTS, ESTIMATED_POPULARITY)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (
                    rec['food_name'],
                    rec['disposal_mass'],
                    rec['rank'],
                    rec['alternative_recipes'][0]['recipe_name'],
                    str(rec['alternative_recipes'][0]['similar_ingredients']),
                    rec['alternative_recipes'][0]['improvements'],
                    rec['alternative_recipes'][0]['estimated_popularity']
                ))
            
            self.connection.commit()
            cursor.close()
            logger.info(f"Stored {len(recommendations)} recommendations")
            return True
            
        except Exception as e:
            logger.error(f"Failed to store recommendations: {str(e)}")
            return False
    
    def close(self):
        # Don't automatically close connections in a web app context
        # if self.connection:
        #     self.connection.close()
        # if self.session:
        #     self.session.close()
        # logger.info("Snowflake connections closed")
        pass