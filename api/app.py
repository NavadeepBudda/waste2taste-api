"""
Waste2Taste API

This Flask application is the backend API for the Waste2Taste project, which analyzes 
food disposal data from university dining halls and generates recipe recommendations 
based on the most disliked foods to reduce food waste.

Key Features:
- Analyze food disposal data to identify least popular items
- Generate improved recipe recommendations using AI
- Store data and recommendations in Snowflake database
- Provide analytics and insights on food preferences

Main Endpoints:
- /analyze-food-data: Process food disposal data and generate recommendations
- /get-recommendations: Retrieve existing recommendations from database
- /cooking-tips: Get general cooking improvement suggestions
- /ingredient-suggestions/<category>: Get ingredient suggestions for food categories
- /analytics: Get detailed analytics on food disposal patterns
"""

from flask import Flask, request, jsonify
import logging
from datetime import datetime
from typing import Dict, Any, List
import traceback

# Import custom modules for food analysis and recommendations
from config import Config
from snowflake_client import SnowflakeClient
from food_analyzer import FoodAnalyzer
from recipe_recommender import RecipeRecommender
from supabase_client import SupabaseClient

# Configure logging for debugging and monitoring
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask application
app = Flask(__name__)
app.config.from_object(Config)

# Global service instances - initialized at startup
sf_client = None          # Snowflake database client
food_analyzer = None      # Food data analysis service
recipe_recommender = None # Recipe recommendation service
supabase_client = None    # Supabase database client

# CORS (Cross-Origin Resource Sharing) configuration
# This allows the API to be accessed from web applications running on different domains
@app.after_request
def after_request(response):
    """
    Add CORS headers to all responses to allow cross-origin requests.
    
    This enables the API to be called from web browsers and mobile apps
    that might be hosted on different domains than the API server.
    
    Args:
        response: Flask response object
        
    Returns:
        Modified response with CORS headers
    """
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

def initialize_services():
    """
    Initialize all required services for the application.
    
    This function sets up the database connection, food analyzer, and recipe
    recommender. It's called once at application startup to ensure all
    services are available for API endpoints.
    
    Services initialized:
    - SnowflakeClient: Handles database operations and AI recommendations
    - FoodAnalyzer: Processes and analyzes food disposal data
    - RecipeRecommender: Generates improved recipe suggestions
    - SupabaseClient: Handles food disposal data from Raspberry Pi sensors
    
    Returns:
        bool: True if all services initialized successfully, False otherwise
    """
    global sf_client, food_analyzer, recipe_recommender, supabase_client
    
    try:
        logger.info("Initializing application services...")
        
        # Initialize Snowflake database client
        logger.info("Connecting to Snowflake database...")
        sf_client = SnowflakeClient()
        
        # Initialize food data analyzer
        logger.info("Setting up food analyzer...")
        food_analyzer = FoodAnalyzer()
        
        # Initialize recipe recommendation engine
        logger.info("Setting up recipe recommender...")
        recipe_recommender = RecipeRecommender(sf_client)
        
        # Initialize Supabase client (optional)
        logger.info("Setting up Supabase client...")
        try:
            supabase_client = SupabaseClient()
            if supabase_client.is_available():
                logger.info("Supabase client initialized successfully")
            else:
                logger.info("Supabase client not configured - auto-fetch features disabled")
        except Exception as e:
            logger.warning(f"Supabase client initialization failed: {str(e)}")
            logger.info("Continuing without Supabase - manual mode only")
            supabase_client = None
        
        logger.info("All services initialized successfully")
        return True
        
    except Exception as e:
        logger.error(f"Failed to initialize services: {str(e)}")
        logger.error(f"Error type: {type(e).__name__}")
        logger.error("Stack trace:", exc_info=True)
        return False

def startup():
    """
    Perform application startup procedures.
    
    This function is called when the module loads to initialize all
    required services. If initialization fails, the application will
    still start but some endpoints may not function properly.
    """
    logger.info("Starting Waste2Taste API...")
    success = initialize_services()
    
    if not success:
        logger.error("Failed to initialize services. Some endpoints may not work.")
        logger.warning("Application will continue but functionality may be limited.")
    else:
        logger.info("Application startup completed successfully")

# Initialize services when module loads
# This ensures all required services are available when the application starts
startup()

@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint to verify API availability.
    
    This endpoint can be used by load balancers, monitoring systems,
    and deployment tools to verify that the API is running properly.
    
    Returns:
        JSON response with status information and 200 status code
        
    Example Response:
        {
            "status": "healthy",
            "timestamp": "2024-01-01T12:00:00",
            "service": "Food Recommendation API"
        }
    """
    logger.debug("Health check requested")
    
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'Waste2Taste API'
    }), 200

@app.route('/analyze-food-data', methods=['POST'])
def analyze_food_data():
    """
    Analyze food disposal data and generate recipe recommendations.
    
    This is the main endpoint for processing food disposal data from dining halls.
    It analyzes the data to identify the most disliked foods (highest disposal mass)
    and generates improved recipe recommendations using AI.
    
    Expected Request Body:
        {
            "food_data": [
                {
                    "food_name": "Chicken Curry",
                    "disposal_mass": 15.5
                },
                ...
            ],
            "top_n_recommendations": 10  // Optional, defaults to 10
        }
    
    Returns:
        JSON response with analysis results and recommendations
        
    Process Flow:
        1. Validate incoming JSON data
        2. Clean and normalize food data
        3. Rank foods by disposal mass (higher = more disliked)
        4. Generate AI-powered recipe improvements
        5. Store data and recommendations in database
        6. Return analysis summary and recommendations
    """
    try:
        logger.info("Received food data analysis request")
        
        # Validate request format
        if not request.is_json:
            logger.warning("Non-JSON request received")
            return jsonify({
                'error': 'Request must be JSON',
                'timestamp': datetime.now().isoformat()
            }), 400
        
        data = request.get_json()
        logger.debug(f"Request data keys: {list(data.keys()) if data else 'None'}")
        
        # Check if auto-fetch from Supabase is requested
        fetch_from_supabase = data.get('fetch_from_supabase', False)
        
        if fetch_from_supabase:
            if not supabase_client or not supabase_client.is_available():
                return jsonify({
                    'error': 'Supabase not configured - cannot auto-fetch data',
                    'suggestion': 'Use manual mode by providing food_data field',
                    'timestamp': datetime.now().isoformat()
                }), 400
            
            try:
                # Fetch data from Supabase
                hours_back = data.get('hours_back', 24)
                logger.info(f"Auto-fetching disposal data from Supabase (last {hours_back} hours)")
                food_data = supabase_client.fetch_latest_disposal_data(hours_back=hours_back)
                
                if not food_data:
                    return jsonify({
                        'error': 'No recent disposal data found in Supabase',
                        'suggestion': 'Check if Raspberry Pi is sending data or use manual mode',
                        'timestamp': datetime.now().isoformat()
                    }), 400
                    
                logger.info(f"Successfully fetched {len(food_data)} records from Supabase")
                
            except Exception as e:
                logger.error(f"Failed to fetch data from Supabase: {str(e)}")
                return jsonify({
                    'error': 'Failed to fetch data from Supabase',
                    'message': str(e),
                    'suggestion': 'Use manual mode by providing food_data field',
                    'timestamp': datetime.now().isoformat()
                }), 500
        else:
            # Validate required fields for manual mode
            if 'food_data' not in data:
                logger.warning("Missing food_data field in request")
                return jsonify({
                    'error': 'Missing required field: food_data',
                    'suggestion': 'Provide food_data array or set fetch_from_supabase: true',
                    'timestamp': datetime.now().isoformat()
                }), 400
            
            food_data = data['food_data']
        
        top_n = data.get('top_n_recommendations', 10)
        
        # Validate and sanitize top_n parameter
        if not isinstance(top_n, int) or top_n <= 0:
            logger.warning(f"Invalid top_n value: {top_n}, using default of 10")
            top_n = 10
        
        logger.info(f"Processing food data analysis for {len(food_data)} items, top {top_n} recommendations")
        
        # Step 1: Analyze food data to identify most disliked items
        logger.info("Step 1: Analyzing food disposal patterns...")
        most_disliked_foods, insights = food_analyzer.process_food_data(food_data, top_n)
        logger.info(f"Identified {len(most_disliked_foods)} most disliked foods")
        
        # Step 2: Store raw food data in database for future analysis
        logger.info("Step 2: Storing food data in database...")
        storage_success = sf_client.store_food_data(food_data)
        if not storage_success:
            logger.warning("Failed to store food data, continuing with analysis")
        
        # Step 3: Generate AI-powered recipe recommendations
        logger.info("Step 3: Generating AI-powered recipe recommendations...")
        recommendations = recipe_recommender.generate_bulk_recommendations(most_disliked_foods)
        logger.info(f"Generated {len(recommendations)} recipe recommendations")
        
        # Step 4: Store recommendations for future retrieval
        logger.info("Step 4: Storing recommendations in database...")
        rec_storage_success = sf_client.store_recommendations(recommendations)
        if not rec_storage_success:
            logger.warning("Failed to store recommendations, but analysis completed")
        
        # Prepare response with comprehensive results
        response_data = {
            'status': 'success',
            'timestamp': datetime.now().isoformat(),
            'data_source': 'supabase' if fetch_from_supabase else 'manual',
            'analysis_summary': {
                'total_foods_analyzed': len(food_data),
                'most_disliked_count': len(most_disliked_foods),
                'recommendations_generated': len(recommendations),
                'data_stored': storage_success,
                'recommendations_stored': rec_storage_success
            },
            'most_disliked_foods': recommendations,
            'insights': insights
        }
        
        logger.info(f"Successfully completed analysis for {len(food_data)} food items")
        return jsonify(response_data), 200
        
    except ValueError as e:
        # Handle validation errors (bad input data format)
        logger.error(f"Validation error in food data analysis: {str(e)}")
        return jsonify({
            'error': f'Validation error: {str(e)}',
            'timestamp': datetime.now().isoformat(),
            'suggestion': 'Please check that food_data contains valid food_name and disposal_mass fields'
        }), 400
        
    except Exception as e:
        # Handle unexpected errors with full logging for debugging
        logger.error(f"Internal server error during food data analysis: {str(e)}")
        logger.error(f"Error type: {type(e).__name__}")
        logger.error("Full stack trace:", exc_info=True)
        
        return jsonify({
            'error': 'Internal server error',
            'message': str(e),
            'timestamp': datetime.now().isoformat(),
            'suggestion': 'Please contact support if this error persists'
        }), 500

@app.route('/analyze-food-data-auto', methods=['POST'])
def analyze_food_data_auto():
    """
    Automatically fetch disposal data from Supabase and generate recommendations.
    
    This endpoint automatically fetches the latest food disposal data from Supabase
    (populated by Raspberry Pi sensors) and generates AI-powered recommendations.
    
    Expected Request Body:
        {
            "hours_back": 24,  // Optional, how many hours back to fetch (default: 24)
            "top_n_recommendations": 10  // Optional, defaults to 10
        }
    
    Returns:
        JSON response with analysis results and recommendations
        
    Process Flow:
        1. Fetch latest disposal data from Supabase
        2. Analyze data to identify most disliked foods
        3. Generate AI-powered recipe improvements
        4. Store results and return analysis summary
    """
    try:
        logger.info("Received auto-fetch food data analysis request")
        
        # Check if Supabase is available
        if not supabase_client or not supabase_client.is_available():
            return jsonify({
                'error': 'Supabase not configured',
                'message': 'Auto-fetch feature requires Supabase configuration',
                'suggestion': 'Use /analyze-food-data endpoint with manual data input',
                'timestamp': datetime.now().isoformat()
            }), 400
        
        # Parse request data
        data = request.get_json() if request.is_json else {}
        hours_back = data.get('hours_back', 24)
        top_n = data.get('top_n_recommendations', 10)
        
        # Validate parameters
        if not isinstance(hours_back, int) or hours_back <= 0:
            hours_back = 24
        if not isinstance(top_n, int) or top_n <= 0:
            top_n = 10
            
        logger.info(f"Auto-fetching disposal data from last {hours_back} hours")
        
        # Fetch data from Supabase
        try:
            food_data = supabase_client.fetch_latest_disposal_data(hours_back=hours_back)
            
            if not food_data:
                return jsonify({
                    'error': 'No recent disposal data found',
                    'message': f'No disposal data found in the last {hours_back} hours',
                    'suggestion': 'Check if Raspberry Pi sensors are sending data to Supabase',
                    'timestamp': datetime.now().isoformat()
                }), 404
                
        except Exception as e:
            logger.error(f"Failed to fetch data from Supabase: {str(e)}")
            return jsonify({
                'error': 'Failed to fetch data from Supabase',
                'message': str(e),
                'timestamp': datetime.now().isoformat()
            }), 500
        
        logger.info(f"Successfully fetched {len(food_data)} disposal records")
        
        # Step 1: Analyze food data to identify most disliked items
        logger.info("Step 1: Analyzing food disposal patterns...")
        most_disliked_foods, insights = food_analyzer.process_food_data(food_data, top_n)
        logger.info(f"Identified {len(most_disliked_foods)} most disliked foods")
        
        # Step 2: Store raw food data in Snowflake database
        logger.info("Step 2: Storing food data in database...")
        storage_success = sf_client.store_food_data(food_data)
        if not storage_success:
            logger.warning("Failed to store food data, continuing with analysis")
        
        # Step 3: Generate AI-powered recipe recommendations
        logger.info("Step 3: Generating AI-powered recipe recommendations...")
        recommendations = recipe_recommender.generate_bulk_recommendations(most_disliked_foods)
        logger.info(f"Generated {len(recommendations)} recipe recommendations")
        
        # Step 4: Store recommendations for future retrieval
        logger.info("Step 4: Storing recommendations in database...")
        rec_storage_success = sf_client.store_recommendations(recommendations)
        if not rec_storage_success:
            logger.warning("Failed to store recommendations, but analysis completed")
        
        # Get Supabase summary for additional context
        supabase_summary = supabase_client.get_disposal_summary(hours_back=hours_back)
        
        # Prepare response
        response_data = {
            'status': 'success',
            'timestamp': datetime.now().isoformat(),
            'data_source': 'supabase_auto',
            'supabase_summary': supabase_summary,
            'analysis_summary': {
                'total_foods_analyzed': len(food_data),
                'most_disliked_count': len(most_disliked_foods),
                'recommendations_generated': len(recommendations),
                'data_stored': storage_success,
                'recommendations_stored': rec_storage_success,
                'hours_back': hours_back
            },
            'most_disliked_foods': recommendations,
            'insights': insights
        }
        
        logger.info(f"Successfully completed auto-analysis for {len(food_data)} food items")
        return jsonify(response_data), 200
        
    except Exception as e:
        logger.error(f"Internal server error during auto food data analysis: {str(e)}")
        logger.error(f"Error type: {type(e).__name__}")
        logger.error("Full stack trace:", exc_info=True)
        
        return jsonify({
            'error': 'Internal server error',
            'message': str(e),
            'timestamp': datetime.now().isoformat(),
            'suggestion': 'Please contact support if this error persists'
        }), 500

@app.route('/store-disposal-data', methods=['POST'])
def store_disposal_data():
    """
    Store food disposal data from Raspberry Pi sensors into Supabase.
    
    This endpoint is designed to be called by Raspberry Pi devices to store
    disposal measurements in real-time as they occur in dining halls.
    
    Expected Request Body:
        {
            "food_name": "Pizza",
            "disposal_mass": 15.3,
            "location": "dining_hall_1",  // Optional
            "session_id": "session_123"   // Optional
        }
        
        OR for bulk storage:
        {
            "disposal_records": [
                {"food_name": "Pizza", "disposal_mass": 15.3},
                {"food_name": "Salad", "disposal_mass": 8.7}
            ],
            "location": "dining_hall_1",  // Optional, applied to all records
            "session_id": "session_123"   // Optional, applied to all records
        }
    
    Returns:
        JSON response confirming storage success
    """
    try:
        logger.info("Received disposal data storage request")
        
        # Check if Supabase is available
        if not supabase_client or not supabase_client.is_available():
            return jsonify({
                'error': 'Supabase not configured',
                'message': 'Data storage requires Supabase configuration',
                'timestamp': datetime.now().isoformat()
            }), 400
        
        # Validate request format
        if not request.is_json:
            return jsonify({
                'error': 'Request must be JSON',
                'timestamp': datetime.now().isoformat()
            }), 400
        
        data = request.get_json()
        
        # Check for bulk storage format
        if 'disposal_records' in data:
            # Bulk storage
            disposal_records = data['disposal_records']
            location = data.get('location')
            session_id = data.get('session_id')
            
            if not isinstance(disposal_records, list) or not disposal_records:
                return jsonify({
                    'error': 'disposal_records must be a non-empty array',
                    'timestamp': datetime.now().isoformat()
                }), 400
            
            # Add location and session_id to all records if provided
            for record in disposal_records:
                if location:
                    record['location'] = location
                if session_id:
                    record['session_id'] = session_id
            
            # Store bulk data
            success = supabase_client.store_bulk_disposal_data(disposal_records)
            
            if success:
                logger.info(f"Successfully stored {len(disposal_records)} disposal records")
                return jsonify({
                    'status': 'success',
                    'message': f'Successfully stored {len(disposal_records)} disposal records',
                    'records_stored': len(disposal_records),
                    'timestamp': datetime.now().isoformat()
                }), 200
            else:
                return jsonify({
                    'error': 'Failed to store disposal records',
                    'timestamp': datetime.now().isoformat()
                }), 500
        
        else:
            # Single record storage
            food_name = data.get('food_name')
            disposal_mass = data.get('disposal_mass')
            location = data.get('location')
            session_id = data.get('session_id')
            
            # Validate required fields
            if not food_name or disposal_mass is None:
                return jsonify({
                    'error': 'Missing required fields: food_name and disposal_mass',
                    'timestamp': datetime.now().isoformat()
                }), 400
            
            # Validate disposal_mass is numeric
            try:
                disposal_mass = float(disposal_mass)
            except (ValueError, TypeError):
                return jsonify({
                    'error': 'disposal_mass must be a valid number',
                    'timestamp': datetime.now().isoformat()
                }), 400
            
            # Store single record
            success = supabase_client.store_disposal_data(
                food_name=food_name,
                disposal_mass=disposal_mass,
                location=location,
                session_id=session_id
            )
            
            if success:
                logger.info(f"Successfully stored disposal data: {food_name} - {disposal_mass}")
                return jsonify({
                    'status': 'success',
                    'message': 'Disposal data stored successfully',
                    'food_name': food_name,
                    'disposal_mass': disposal_mass,
                    'timestamp': datetime.now().isoformat()
                }), 200
            else:
                return jsonify({
                    'error': 'Failed to store disposal data',
                    'timestamp': datetime.now().isoformat()
                }), 500
        
    except Exception as e:
        logger.error(f"Error storing disposal data: {str(e)}")
        logger.error(f"Error type: {type(e).__name__}")
        logger.error("Stack trace:", exc_info=True)
        
        return jsonify({
            'error': 'Internal server error',
            'message': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/get-recommendations', methods=['GET'])
def get_recommendations():
    """
    Retrieve existing food recommendations from the database.
    
    This endpoint fetches previously stored food disposal data, ranks it,
    and generates fresh recommendations. Useful for getting recommendations
    without submitting new data.
    
    Query Parameters:
        limit (int): Maximum number of recommendations to return (default: 10)
        
    Returns:
        JSON response with ranked food recommendations
        
    Example Usage:
        GET /get-recommendations?limit=5
    """
    try:
        logger.info("Retrieving existing recommendations")
        
        # Parse and validate limit parameter
        limit = request.args.get('limit', 10, type=int)
        if limit <= 0:
            logger.warning(f"Invalid limit value: {limit}, using default of 10")
            limit = 10
        
        logger.debug(f"Fetching top {limit} recommendations")
        
        # Get ranked food data from database
        ranked_foods = sf_client.get_ranked_food_data()
        logger.info(f"Retrieved {len(ranked_foods)} ranked food items from database")
        
        # Handle case where no data is available
        if not ranked_foods:
            logger.info("No food data available in database")
            return jsonify({
                'status': 'success',
                'message': 'No food data available',
                'most_disliked_foods': [],
                'timestamp': datetime.now().isoformat()
            }), 200
        
        # Get top N most disliked foods and generate recommendations
        most_disliked = ranked_foods[:limit]
        logger.info(f"Generating recommendations for top {len(most_disliked)} disliked foods")
        
        recommendations = recipe_recommender.generate_bulk_recommendations(most_disliked)
        
        response_data = {
            'status': 'success',
            'timestamp': datetime.now().isoformat(),
            'total_available': len(ranked_foods),
            'returned_count': len(recommendations),
            'most_disliked_foods': recommendations
        }
        
        logger.info(f"Successfully returned {len(recommendations)} recommendations")
        return jsonify(response_data), 200
        
    except Exception as e:
        logger.error(f"Error retrieving recommendations: {str(e)}")
        logger.error(f"Error type: {type(e).__name__}")
        logger.error("Stack trace:", exc_info=True)
        
        return jsonify({
            'error': 'Failed to retrieve recommendations',
            'message': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/cooking-tips', methods=['GET'])
def get_cooking_tips():
    """
    Get general cooking tips and improvement suggestions.
    
    This endpoint provides generic cooking advice that can help improve
    food quality in dining halls. Tips are categorized by improvement
    techniques and student preferences.
    
    Returns:
        JSON response with categorized cooking tips
        
    Example Response:
        {
            "cooking_tips": {
                "general_improvements": [...],
                "student_preferences": [...]
            }
        }
    """
    try:
        logger.info("Retrieving cooking tips")
        
        # Get cooking tips from recipe recommender
        tips = recipe_recommender.get_cooking_tips()
        logger.debug(f"Retrieved cooking tips with {len(tips)} categories")
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.now().isoformat(),
            'cooking_tips': tips
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving cooking tips: {str(e)}")
        logger.error(f"Error type: {type(e).__name__}")
        
        return jsonify({
            'error': 'Failed to retrieve cooking tips',
            'message': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/ingredient-suggestions/<food_category>', methods=['GET'])
def get_ingredient_suggestions(food_category):
    """
    Get ingredient suggestions for a specific food category.
    
    This endpoint provides ingredient recommendations based on food categories
    like 'pizza', 'pasta', 'salad', etc. Useful for understanding what
    ingredients are typically used in different types of dishes.
    
    Args:
        food_category (str): The food category to get suggestions for
        
    Returns:
        JSON response with ingredient suggestions for the category
        
    Example Usage:
        GET /ingredient-suggestions/pizza
        GET /ingredient-suggestions/pasta
    """
    try:
        logger.info(f"Retrieving ingredient suggestions for category: {food_category}")
        
        # Get ingredient suggestions from recipe recommender
        suggestions = recipe_recommender.get_ingredient_suggestions(food_category)
        logger.debug(f"Found {len(suggestions)} ingredient suggestions for {food_category}")
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.now().isoformat(),
            'food_category': food_category,
            'ingredient_suggestions': suggestions
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving ingredient suggestions for {food_category}: {str(e)}")
        logger.error(f"Error type: {type(e).__name__}")
        
        return jsonify({
            'error': 'Failed to retrieve ingredient suggestions',
            'message': str(e),
            'food_category': food_category,
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/analytics', methods=['GET'])
def get_analytics():
    """
    Get detailed analytics on food disposal patterns and trends.
    
    This endpoint provides comprehensive analytics including disposal statistics,
    insights about food preferences, and trends in the data. Useful for
    understanding overall food waste patterns and student preferences.
    
    Returns:
        JSON response with detailed analytics and insights
        
    Analytics Include:
        - Basic disposal statistics (mean, median, min, max)
        - Most and least disliked foods
        - Disposal mass distribution
        - Trend analysis and insights
    """
    try:
        logger.info("Retrieving analytics data")
        
        # Get ranked food data from database
        ranked_foods = sf_client.get_ranked_food_data()
        logger.info(f"Retrieved {len(ranked_foods)} food items for analytics")
        
        # Handle case where no data is available
        if not ranked_foods:
            logger.info("No data available for analytics")
            return jsonify({
                'status': 'success',
                'message': 'No data available for analytics',
                'analytics': {},
                'timestamp': datetime.now().isoformat()
            }), 200
        
        # Calculate detailed statistics
        logger.info("Calculating disposal statistics...")
        stats = food_analyzer.calculate_disposal_statistics(ranked_foods)
        
        # Generate insights and trends
        logger.info("Generating analytical insights...")
        insights = food_analyzer.generate_insights(ranked_foods, stats)
        
        analytics_data = {
            'status': 'success',
            'timestamp': datetime.now().isoformat(),
            'data_summary': {
                'total_food_items': len(ranked_foods),
                'analysis_date': datetime.now().date().isoformat()
            },
            'analytics': {
                'statistics': stats,
                'insights': insights
            }
        }
        
        logger.info("Successfully generated analytics report")
        return jsonify(analytics_data), 200
        
    except Exception as e:
        logger.error(f"Error retrieving analytics: {str(e)}")
        logger.error(f"Error type: {type(e).__name__}")
        logger.error("Stack trace:", exc_info=True)
        
        return jsonify({
            'error': 'Failed to retrieve analytics',
            'message': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

# Global Error Handlers
# These handle common HTTP errors and provide consistent error responses

@app.errorhandler(404)
def not_found(error):
    """
    Handle 404 Not Found errors.
    
    This occurs when a client requests an endpoint that doesn't exist.
    
    Args:
        error: The error object (automatically passed by Flask)
        
    Returns:
        JSON error response with 404 status code
    """
    logger.warning(f"404 error: {request.method} {request.path} not found")
    return jsonify({
        'error': 'Endpoint not found',
        'message': 'The requested endpoint does not exist',
        'requested_path': request.path,
        'method': request.method,
        'timestamp': datetime.now().isoformat()
    }), 404

@app.errorhandler(405)
def method_not_allowed(error):
    """
    Handle 405 Method Not Allowed errors.
    
    This occurs when a client uses an HTTP method that isn't supported
    for a particular endpoint (e.g., POST to a GET-only endpoint).
    
    Args:
        error: The error object (automatically passed by Flask)
        
    Returns:
        JSON error response with 405 status code
    """
    logger.warning(f"405 error: {request.method} not allowed for {request.path}")
    return jsonify({
        'error': 'Method not allowed',
        'message': f'The HTTP method {request.method} is not allowed for this endpoint',
        'requested_path': request.path,
        'method': request.method,
        'timestamp': datetime.now().isoformat()
    }), 405

@app.errorhandler(500)
def internal_error(error):
    """
    Handle 500 Internal Server Error.
    
    This is a catch-all for unexpected server errors that aren't
    handled elsewhere in the application.
    
    Args:
        error: The error object (automatically passed by Flask)
        
    Returns:
        JSON error response with 500 status code
    """
    logger.error(f"500 error: Internal server error on {request.method} {request.path}")
    logger.error(f"Error details: {str(error)}")
    
    return jsonify({
        'error': 'Internal server error',
        'message': 'An unexpected error occurred',
        'timestamp': datetime.now().isoformat()
    }), 500

# Database Connection Management
# Note: In production, database connections should be managed properly
# The teardown handler was removed to prevent premature connection closing
# in a web application context where connections may be reused

# @app.teardown_appcontext
# def close_db(error):
#     """
#     Close database connections when request context ends.
#     Currently disabled to prevent connection issues in production.
#     """
#     if sf_client:
#         sf_client.close()

if __name__ == '__main__':
    """
    Application entry point for development server.
    
    This starts the Flask development server with configuration suitable
    for team development and testing. The server is configured to:
    - Accept connections from any IP (0.0.0.0) for team access
    - Run on port 5001 to avoid conflicts with other services
    - Use debug mode based on configuration
    
    For production deployment, use a proper WSGI server like Gunicorn.
    """
    logger.info("Starting Waste2Taste API development server...")
    logger.info(f"Server will be accessible at http://0.0.0.0:5001")
    logger.info(f"Debug mode: {Config.FLASK_DEBUG}")
    logger.info("Press Ctrl+C to stop the server")
    
    # Start the development server
    app.run(
        host='0.0.0.0',  # Allow access from other devices on the network
        port=5001,       # Use port 5001 to avoid conflicts
        debug=Config.FLASK_DEBUG  # Enable/disable debug mode from config
    )