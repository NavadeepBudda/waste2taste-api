"""
Waste2Taste Food Data Analysis Module

This module provides comprehensive analysis of food disposal data from university
dining halls for the Waste2Taste project. It processes raw disposal data to 
identify patterns, trends, and insights that can help improve food quality and 
reduce waste.

Key Features:
- Data validation and cleaning
- Food ranking by disposal mass (higher disposal = more disliked)
- Statistical analysis of disposal patterns
- Insight generation for actionable recommendations

The analyzer follows a multi-step process:
1. Validate input data format and content
2. Clean and normalize food names and values
3. Rank foods by disposal mass to identify least popular items
4. Calculate comprehensive statistics
5. Generate actionable insights and recommendations
"""

import pandas as pd
import logging
from typing import List, Dict, Any, Tuple
from datetime import datetime

# Configure logging for the food analyzer
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FoodAnalyzer:
    """
    Analyzes food disposal data for the Waste2Taste project.
    
    This class processes food disposal data from dining halls to identify
    the most disliked foods (highest disposal mass) and generate statistical
    insights that can guide food service improvements and waste reduction.
    
    Attributes:
        analysis_results (dict): Cached results from the last analysis
    """
    def __init__(self):
        """
        Initialize the FoodAnalyzer.
        
        Sets up the analyzer with empty analysis results that will be
        populated when data is processed.
        """
        self.analysis_results = None
        logger.info("FoodAnalyzer initialized")
    
    def validate_input_data(self, food_data: List[Dict[str, Any]]) -> Tuple[bool, str]:
        """
        Validate the format and content of food disposal data.
        
        This method performs comprehensive validation to ensure the input data
        is properly formatted and contains valid values. It checks for:
        - Proper data structure (list of dictionaries)
        - Required fields presence
        - Data type validation
        - Value range validation
        
        Args:
            food_data: List of dictionaries containing food disposal information
                      Each item should have 'food_name' (str) and 'disposal_mass' (number)
        
        Returns:
            Tuple containing:
            - bool: True if data is valid, False otherwise
            - str: Descriptive message about validation result
        
        Example:
            valid_data = [
                {"food_name": "Pizza", "disposal_mass": 12.5},
                {"food_name": "Salad", "disposal_mass": 8.0}
            ]
        """
        logger.debug(f"Validating input data with {len(food_data) if food_data else 0} items")
        
        # Check if data exists
        if not food_data:
            logger.warning("No food data provided for validation")
            return False, "No food data provided"
        
        # Check if data is a list
        if not isinstance(food_data, list):
            logger.error(f"Food data must be a list, got {type(food_data)}")
            return False, "Food data must be a list"
        
        # Define required fields for each food item
        required_fields = ['food_name', 'disposal_mass']
        
        # Validate each item in the list
        for i, item in enumerate(food_data):
            if not isinstance(item, dict):
                logger.error(f"Item {i} is not a dictionary: {type(item)}")
                return False, f"Item {i} must be a dictionary"
            
            # Check for required fields
            for field in required_fields:
                if field not in item:
                    logger.error(f"Item {i} missing required field: {field}")
                    return False, f"Item {i} missing required field: {field}"
            
            # Validate food_name
            if not isinstance(item['food_name'], str) or not item['food_name'].strip():
                logger.error(f"Item {i} has invalid food_name: {item.get('food_name')}")
                return False, f"Item {i} food_name must be a non-empty string"
            
            # Validate disposal_mass
            try:
                mass = float(item['disposal_mass'])
                if mass < 0:
                    logger.error(f"Item {i} has negative disposal_mass: {mass}")
                    return False, f"Item {i} disposal_mass must be non-negative"
                # Normalize the value to float
                item['disposal_mass'] = mass
            except (ValueError, TypeError):
                logger.error(f"Item {i} has invalid disposal_mass: {item.get('disposal_mass')}")
                return False, f"Item {i} disposal_mass must be a valid number"
        
        logger.info(f"Successfully validated {len(food_data)} food items")
        return True, "Valid input data"
    
    def clean_and_normalize_data(self, food_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Clean and normalize food data for consistent processing.
        
        This method standardizes food names and ensures consistent data formatting:
        - Trims whitespace from food names
        - Converts food names to title case for consistency
        - Ensures disposal mass values are proper floats
        
        Args:
            food_data: List of validated food items
            
        Returns:
            List of cleaned and normalized food items
            
        Example:
            Input: [{"food_name": " pizza ", "disposal_mass": "12.5"}]
            Output: [{"food_name": "Pizza", "disposal_mass": 12.5}]
        """
        logger.debug(f"Cleaning and normalizing {len(food_data)} food items")
        cleaned_data = []
        
        for item in food_data:
            # Clean and normalize the food name
            cleaned_name = item['food_name'].strip().title()
            
            # Ensure disposal mass is a proper float
            cleaned_mass = float(item['disposal_mass'])
            
            cleaned_item = {
                'food_name': cleaned_name,
                'disposal_mass': cleaned_mass
            }
            cleaned_data.append(cleaned_item)
        
        logger.info(f"Successfully cleaned and normalized {len(cleaned_data)} food items")
        return cleaned_data
    
    def rank_foods_by_disposal(self, food_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Rank foods by disposal mass to identify most disliked items.
        
        Foods are ranked by disposal mass in descending order, meaning:
        - Rank 1 = Highest disposal mass = Most disliked food
        - Higher disposal mass indicates students are throwing away more of that food
        - Lower disposal mass indicates better acceptance/preference
        
        Args:
            food_data: List of cleaned food items with disposal mass data
            
        Returns:
            List of food items ranked by disposal mass (highest first)
            Each item includes original data plus a 'rank' field
            
        Example:
            Input: [{"food_name": "Pizza", "disposal_mass": 5.0},
                   {"food_name": "Salad", "disposal_mass": 15.0}]
            Output: [{"food_name": "Salad", "disposal_mass": 15.0, "rank": 1},
                    {"food_name": "Pizza", "disposal_mass": 5.0, "rank": 2}]
        """
        logger.debug(f"Ranking {len(food_data)} foods by disposal mass")
        
        # Convert to pandas DataFrame for easier sorting and ranking
        df = pd.DataFrame(food_data)
        
        # Sort by disposal mass in DESCENDING order
        # Higher disposal mass = more disliked = higher priority for improvement
        df_sorted = df.sort_values('disposal_mass', ascending=False)
        
        # Add rank column (1 = most disliked)
        df_sorted['rank'] = range(1, len(df_sorted) + 1)
        
        # Convert back to list of dictionaries
        ranked_foods = []
        for _, row in df_sorted.iterrows():
            ranked_foods.append({
                'food_name': row['food_name'],
                'disposal_mass': row['disposal_mass'],
                'rank': int(row['rank'])
            })
        
        logger.info(f"Successfully ranked {len(ranked_foods)} foods by disposal mass")
        logger.debug(f"Most disliked food: {ranked_foods[0]['food_name']} (disposal: {ranked_foods[0]['disposal_mass']})")
        
        return ranked_foods
    
    def identify_most_disliked(self, ranked_foods: List[Dict[str, Any]], 
                              top_n: int = 10) -> List[Dict[str, Any]]:
        """
        Identify the top N most disliked foods for recommendation generation.
        
        This method selects the foods with the highest disposal mass from
        the ranked list. These foods are the best candidates for recipe
        improvements since they represent the largest waste/dissatisfaction.
        
        Args:
            ranked_foods: List of foods ranked by disposal mass (highest first)
            top_n: Maximum number of foods to return (default: 10)
            
        Returns:
            List of the top N most disliked foods
            
        Note:
            If fewer foods are available than requested, returns all available foods.
        """
        # Ensure we don't request more foods than available
        actual_count = min(top_n, len(ranked_foods))
        most_disliked = ranked_foods[:actual_count]
        
        logger.info(f"Identified top {len(most_disliked)} most disliked foods for improvement")
        
        if len(most_disliked) > 0:
            logger.debug(f"Top disliked food: {most_disliked[0]['food_name']} (rank {most_disliked[0]['rank']})")
        
        return most_disliked
    
    def calculate_disposal_statistics(self, food_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate comprehensive statistical analysis of food disposal data.
        
        This method computes various statistical measures that provide insights
        into disposal patterns and can guide decision-making for food service
        improvements.
        
        Args:
            food_data: List of food items with disposal mass data
            
        Returns:
            Dictionary containing statistical measures:
            - total_items: Number of food items analyzed
            - total_disposal_mass: Sum of all disposal masses
            - average_disposal_mass: Mean disposal mass
            - min_disposal_mass: Lowest disposal mass
            - max_disposal_mass: Highest disposal mass
            - median_disposal_mass: Middle value when sorted
            
        Returns empty dict if no data provided.
        """
        logger.debug(f"Calculating disposal statistics for {len(food_data)} items")
        
        # Handle empty data case
        if not food_data:
            logger.warning("No food data provided for statistics calculation")
            return {}
        
        # Extract disposal masses for statistical calculations
        masses = [item['disposal_mass'] for item in food_data]
        
        # Calculate comprehensive statistics
        stats = {
            'total_items': len(food_data),
            'total_disposal_mass': sum(masses),
            'average_disposal_mass': sum(masses) / len(masses),
            'min_disposal_mass': min(masses),
            'max_disposal_mass': max(masses),
            'median_disposal_mass': sorted(masses)[len(masses) // 2]
        }
        
        logger.info(f"Calculated disposal statistics for {stats['total_items']} items")
        logger.debug(f"Average disposal: {stats['average_disposal_mass']:.2f}, Range: {stats['min_disposal_mass']}-{stats['max_disposal_mass']}")
        
        return stats
    
    def generate_insights(self, ranked_foods: List[Dict[str, Any]], 
                         stats: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate actionable insights from food disposal analysis.
        
        This method creates comprehensive insights that help food service staff
        understand disposal patterns and make informed decisions about menu
        improvements and food preparation strategies.
        
        Args:
            ranked_foods: List of foods ranked by disposal mass
            stats: Statistical summary of disposal data
            
        Returns:
            Dictionary containing detailed insights and recommendations
            
        Insights Include:
        - Analysis metadata (timestamp, counts)
        - Top and bottom performers
        - Statistical distributions
        - Actionable recommendations
        """
        logger.debug("Generating insights from disposal analysis")
        
        # Handle empty data case
        if not ranked_foods:
            logger.warning("No ranked foods data available for insights")
            return {}
        
        # Identify top and bottom performers
        most_disliked = ranked_foods[:5]  # Top 5 worst performers
        least_disliked = ranked_foods[-5:]  # Top 5 best performers
        
        # Build comprehensive insights dictionary
        insights = {
            'analysis_timestamp': datetime.now().isoformat(),
            'total_foods_analyzed': len(ranked_foods),
            'disposal_statistics': stats,
            
            # Performance rankings
            'most_disliked_foods': [item['food_name'] for item in most_disliked],
            'least_disliked_foods': [item['food_name'] for item in least_disliked],
            
            # Disposal mass range analysis
            'disposal_mass_range': {
                'highest_disposal': {
                    'food_name': ranked_foods[0]['food_name'],
                    'mass': ranked_foods[0]['disposal_mass'],
                    'rank': ranked_foods[0]['rank']
                },
                'lowest_disposal': {
                    'food_name': ranked_foods[-1]['food_name'],
                    'mass': ranked_foods[-1]['disposal_mass'],
                    'rank': ranked_foods[-1]['rank']
                }
            }
        }
        
        # Add below-average analysis if statistics are available
        if stats.get('average_disposal_mass'):
            below_average = [item for item in ranked_foods 
                           if item['disposal_mass'] < stats['average_disposal_mass']]
            insights['foods_below_average_disposal'] = len(below_average)
            insights['percentage_below_average'] = (len(below_average) / len(ranked_foods)) * 100
            
            # Add recommendations based on distribution
            if insights['percentage_below_average'] < 30:
                insights['recommendation'] = "Most foods have high disposal rates. Consider comprehensive menu review."
            elif insights['percentage_below_average'] > 70:
                insights['recommendation'] = "Most foods are well-accepted. Focus on improving the few problematic items."
            else:
                insights['recommendation'] = "Mixed performance. Target specific high-disposal items for improvement."
        
        logger.info("Successfully generated comprehensive insights")
        logger.debug(f"Most problematic food: {insights['most_disliked_foods'][0] if insights['most_disliked_foods'] else 'None'}")
        
        return insights
    
    def process_food_data(self, raw_food_data: List[Dict[str, Any]], 
                         top_n_disliked: int = 10) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        Main processing pipeline for food disposal data analysis.
        
        This is the primary method that orchestrates the complete analysis workflow:
        1. Validates input data format and content
        2. Cleans and normalizes the data
        3. Ranks foods by disposal mass
        4. Identifies most problematic foods
        5. Calculates comprehensive statistics
        6. Generates actionable insights
        
        Args:
            raw_food_data: List of raw food disposal data from dining halls
            top_n_disliked: Number of most disliked foods to identify (default: 10)
            
        Returns:
            Tuple containing:
            - List of most disliked foods (for recipe recommendations)
            - Dictionary of insights and analysis results
            
        Raises:
            ValueError: If input data validation fails
            
        Example Usage:
            analyzer = FoodAnalyzer()
            most_disliked, insights = analyzer.process_food_data(disposal_data, 5)
        """
        logger.info(f"Starting comprehensive food data analysis for {len(raw_food_data)} items")
        
        # Step 1: Validate input data
        logger.info("Step 1: Validating input data...")
        is_valid, message = self.validate_input_data(raw_food_data)
        if not is_valid:
            logger.error(f"Data validation failed: {message}")
            raise ValueError(f"Invalid input data: {message}")
        
        # Step 2: Clean and normalize data
        logger.info("Step 2: Cleaning and normalizing data...")
        cleaned_data = self.clean_and_normalize_data(raw_food_data)
        
        # Step 3: Rank foods by disposal mass
        logger.info("Step 3: Ranking foods by disposal mass...")
        ranked_foods = self.rank_foods_by_disposal(cleaned_data)
        
        # Step 4: Identify most disliked foods for improvement
        logger.info(f"Step 4: Identifying top {top_n_disliked} most disliked foods...")
        most_disliked = self.identify_most_disliked(ranked_foods, top_n_disliked)
        
        # Step 5: Calculate statistical analysis
        logger.info("Step 5: Calculating disposal statistics...")
        stats = self.calculate_disposal_statistics(cleaned_data)
        
        # Step 6: Generate actionable insights
        logger.info("Step 6: Generating insights and recommendations...")
        insights = self.generate_insights(ranked_foods, stats)
        
        # Cache results for potential future use
        self.analysis_results = {
            'ranked_foods': ranked_foods,
            'most_disliked': most_disliked,
            'statistics': stats,
            'insights': insights,
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        logger.info(f"Successfully completed comprehensive analysis for {len(cleaned_data)} items")
        logger.info(f"Identified {len(most_disliked)} foods for improvement recommendations")
        
        return most_disliked, insights