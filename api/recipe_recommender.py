"""
Waste2Taste Recipe Recommendation Engine

This module generates improved recipe recommendations for the Waste2Taste project,
targeting foods that have high disposal rates in university dining halls. It uses 
AI-powered suggestions combined with predefined ingredient mappings and cooking 
techniques to create actionable recommendations for food service staff.

Key Features:
- AI-powered recipe improvements using Snowflake Cortex
- Predefined ingredient mappings for common food categories
- Cooking technique suggestions tailored for student preferences
- Fallback recommendations for when AI services are unavailable
- Popularity scoring based on disposal patterns and food types

The recommendation process:
1. Analyze food name to determine category and likely ingredients
2. Generate AI-powered improvement suggestions using Snowflake Cortex
3. Create recipe alternatives that address identified issues
4. Provide cooking tips and ingredient suggestions
5. Estimate popularity scores for the improved recipes
"""

import logging
from typing import List, Dict, Any
from snowflake_client import SnowflakeClient

# Configure logging for the recommendation engine
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RecipeRecommender:
    """
    Generates improved recipe recommendations for the Waste2Taste project.
    
    This class combines AI-powered suggestions with predefined knowledge
    about ingredients and cooking techniques to create actionable
    recommendations for improving food quality in dining halls and
    reducing food waste.
    
    The recommender uses:
    - Snowflake Cortex AI for intelligent recipe analysis
    - Predefined ingredient mappings for common food categories
    - Cooking technique database optimized for student preferences
    - Fallback systems for robust operation
    
    Attributes:
        sf_client: Snowflake client for AI recommendations
        ingredient_mappings: Dictionary of food categories to ingredients
        cooking_techniques: Database of improvement techniques
    """
    def __init__(self, snowflake_client: SnowflakeClient):
        """
        Initialize the Recipe Recommender with required services and data.
        
        Sets up the recommendation engine with access to AI services and
        preloads ingredient mappings and cooking techniques for fast lookup.
        
        Args:
            snowflake_client: Configured Snowflake client for AI recommendations
        """
        self.sf_client = snowflake_client
        
        # Load predefined data for ingredient and technique recommendations
        logger.info("Loading ingredient mappings and cooking techniques...")
        self.ingredient_mappings = self._load_ingredient_mappings()
        self.cooking_techniques = self._load_cooking_techniques()
        
        logger.info(f"RecipeRecommender initialized with {len(self.ingredient_mappings)} food categories")
    
    def _load_ingredient_mappings(self) -> Dict[str, List[str]]:
        """
        Load predefined ingredient mappings for common food categories.
        
        This method provides ingredient suggestions based on food categories,
        helping to identify what ingredients are likely used in various dishes.
        Used as a fallback when AI recommendations are unavailable.
        
        Returns:
            Dictionary mapping food categories to typical ingredient lists
        """
        return {
            'pizza': ['dough', 'tomato sauce', 'cheese', 'pepperoni', 'vegetables'],
            'pasta': ['pasta', 'tomato sauce', 'cheese', 'herbs', 'garlic'],
            'salad': ['lettuce', 'vegetables', 'dressing', 'protein', 'nuts'],
            'sandwich': ['bread', 'meat', 'cheese', 'vegetables', 'condiments'],
            'soup': ['broth', 'vegetables', 'protein', 'herbs', 'spices'],
            'rice': ['rice', 'vegetables', 'protein', 'sauce', 'spices'],
            'chicken': ['chicken', 'spices', 'vegetables', 'sauce', 'herbs'],
            'beef': ['beef', 'vegetables', 'spices', 'sauce', 'herbs'],
            'fish': ['fish', 'lemon', 'herbs', 'vegetables', 'oil'],
            'burger': ['bun', 'patty', 'cheese', 'vegetables', 'sauce'],
            'taco': ['tortilla', 'meat', 'cheese', 'vegetables', 'salsa'],
            'stir fry': ['vegetables', 'protein', 'sauce', 'oil', 'spices'],
            'casserole': ['base ingredient', 'sauce', 'cheese', 'vegetables', 'herbs']
        }
    
    def _load_cooking_techniques(self) -> Dict[str, List[str]]:
        """
        Load cooking techniques and preferences tailored for student dining.
        
        This method provides improvement suggestions based on successful
        practices in university dining halls and student preference research.
        Techniques are categorized for easy application.
        
        Returns:
            Dictionary containing categorized cooking techniques and preferences
        """
        return {
            'improvement_techniques': [
                'Marinate proteins for better flavor',
                'Use fresh herbs instead of dried',
                'Add aromatic vegetables (onions, garlic)',
                'Season in layers throughout cooking',
                'Use high-quality spices',
                'Control cooking temperature better',
                'Add texture with nuts or seeds',
                'Use umami-rich ingredients',
                'Balance flavors (sweet, salty, sour, bitter)',
                'Improve presentation and plating'
            ],
            'student_preferences': [
                'Familiar flavors',
                'Instagram-worthy presentation',
                'Customizable options',
                'Comfort food variations',
                'International fusion',
                'Healthier versions of favorites',
                'Interactive eating experience',
                'Bold, pronounced flavors',
                'Quick service style',
                'Sustainable ingredients'
            ]
        }
    
    def _estimate_ingredients(self, food_name: str) -> List[str]:
        food_name_lower = food_name.lower()
        
        for food_type, ingredients in self.ingredient_mappings.items():
            if food_type in food_name_lower or any(word in food_name_lower for word in food_type.split()):
                return ingredients
        
        common_ingredients = ['protein', 'vegetables', 'seasoning', 'base ingredient']
        return common_ingredients
    
    def _generate_improvement_suggestions(self, food_name: str) -> str:
        food_name_lower = food_name.lower()
        suggestions = []
        
        if 'bland' in food_name_lower or 'plain' in food_name_lower:
            suggestions.extend([
                'Enhance seasoning with garlic, herbs, and spices',
                'Add umami depth with parmesan or mushrooms'
            ])
        
        if 'chicken' in food_name_lower:
            suggestions.extend([
                'Marinate chicken in herbs and citrus',
                'Use crispy coating or grilling for better texture'
            ])
        
        if 'vegetable' in food_name_lower or 'salad' in food_name_lower:
            suggestions.extend([
                'Add protein and healthy fats',
                'Use varied textures and colorful ingredients'
            ])
        
        if 'pasta' in food_name_lower:
            suggestions.extend([
                'Use fresh pasta and quality sauce',
                'Add cheese and fresh herbs'
            ])
        
        if not suggestions:
            suggestions = [
                'Improve seasoning and flavor balance',
                'Enhance visual presentation',
                'Add textural variety'
            ]
        
        return '; '.join(suggestions[:3])
    
    def _calculate_popularity_score(self, food_name: str, disposal_rank: int, total_foods: int) -> float:
        base_score = 5.0
        
        rank_factor = (total_foods - disposal_rank + 1) / total_foods
        popularity_from_rank = 3.0 + (rank_factor * 4.0)
        
        food_name_lower = food_name.lower()
        
        if any(popular in food_name_lower for popular in ['pizza', 'burger', 'taco', 'pasta']):
            popularity_from_rank += 1.0
        elif any(healthy in food_name_lower for healthy in ['salad', 'vegetable', 'quinoa']):
            popularity_from_rank += 0.5
        
        return min(10.0, max(1.0, popularity_from_rank))
    
    def generate_recommendations_for_food(self, food_item: Dict[str, Any], 
                                        total_foods: int = 1) -> List[Dict[str, Any]]:
        food_name = food_item['food_name']
        
        try:
            ai_recommendation = self.sf_client.generate_ai_recommendations(food_name)
            
            recipe_name = ai_recommendation.get('recipe_name', f"Improved {food_name}")
            ingredients = ai_recommendation.get('similar_ingredients', self._estimate_ingredients(food_name))
            improvements = ai_recommendation.get('improvements', self._generate_improvement_suggestions(food_name))
            ai_popularity = ai_recommendation.get('estimated_popularity', 7.0)
            
        except Exception as e:
            logger.warning(f"AI recommendation failed for {food_name}, using fallback: {str(e)}")
            recipe_name = f"Enhanced {food_name}"
            ingredients = self._estimate_ingredients(food_name)
            improvements = self._generate_improvement_suggestions(food_name)
            ai_popularity = self._calculate_popularity_score(food_name, food_item.get('rank', 1), total_foods)
        
        recommendation = {
            'recipe_name': recipe_name,
            'similar_ingredients': ingredients,
            'improvements': improvements,
            'estimated_popularity': ai_popularity
        }
        
        return [recommendation]
    
    def generate_bulk_recommendations(self, disliked_foods: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        recommendations = []
        total_foods = len(disliked_foods)
        
        for food_item in disliked_foods:
            try:
                food_recommendations = self.generate_recommendations_for_food(food_item, total_foods)
                
                recommendation_entry = {
                    'food_name': food_item['food_name'],
                    'disposal_mass': food_item['disposal_mass'],
                    'rank': food_item['rank'],
                    'alternative_recipes': food_recommendations
                }
                
                recommendations.append(recommendation_entry)
                logger.info(f"Generated recommendation for {food_item['food_name']}")
                
            except Exception as e:
                logger.error(f"Failed to generate recommendation for {food_item['food_name']}: {str(e)}")
                
                fallback_recommendation = {
                    'food_name': food_item['food_name'],
                    'disposal_mass': food_item['disposal_mass'],
                    'rank': food_item['rank'],
                    'alternative_recipes': [{
                        'recipe_name': f"Improved {food_item['food_name']}",
                        'similar_ingredients': self._estimate_ingredients(food_item['food_name']),
                        'improvements': 'Enhanced seasoning, better cooking technique, and improved presentation',
                        'estimated_popularity': 7.0
                    }]
                }
                
                recommendations.append(fallback_recommendation)
        
        logger.info(f"Generated {len(recommendations)} total recommendations")
        return recommendations
    
    def get_cooking_tips(self) -> Dict[str, List[str]]:
        return {
            'general_improvements': self.cooking_techniques['improvement_techniques'][:5],
            'student_preferences': self.cooking_techniques['student_preferences'][:5]
        }
    
    def get_ingredient_suggestions(self, food_category: str) -> List[str]:
        food_category_lower = food_category.lower()
        
        for category, ingredients in self.ingredient_mappings.items():
            if category in food_category_lower:
                return ingredients
        
        return ['protein', 'vegetables', 'seasoning', 'sauce', 'herbs']