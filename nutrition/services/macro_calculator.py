"""
Macro Calculator Service - Calculate daily macro targets based on user profile.
Inspired by EatThisMuch and fitness calculation standards.
"""

import math


class MacroCalculator:
    """Calculate Total Daily Energy Expenditure (TDEE) and macro distributions."""
    
    @staticmethod
    def calculate_bmr(weight_kg, height_cm, age, gender='male'):
        """
        Calculate Basal Metabolic Rate using Mifflin-St Jeor equation.
        
        Args:
            weight_kg: User weight in kilograms
            height_cm: User height in centimeters
            age: User age in years
            gender: 'male' or 'female'
            
        Returns:
            BMR in calories/day
        """
        if not all([weight_kg, height_cm, age]):
            return None
        
        # Mifflin-St Jeor equation
        if gender.lower() == 'male':
            bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
        else:  # female
            bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161
        
        return max(800, int(bmr))  # Ensure minimum caloric intake
    
    @staticmethod
    def calculate_tdee(weight_kg, height_cm, age, gender='male', activity_level='moderate'):
        """
        Calculate Total Daily Energy Expenditure.
        
        Args:
            weight_kg: User weight in kg
            height_cm: User height in cm
            age: User age in years
            gender: 'male' or 'female'
            activity_level: 'sedentary', 'light', 'moderate', 'active', 'very_active'
            
        Returns:
            TDEE in calories/day
        """
        bmr = MacroCalculator.calculate_bmr(weight_kg, height_cm, age, gender)
        if not bmr:
            return 2000  # Default fallback
        
        # Activity multipliers (Harris-Benedict)
        activity_multipliers = {
            'sedentary': 1.2,       # Little or no exercise
            'light': 1.375,         # 1-3 days/week
            'moderate': 1.55,       # 3-5 days/week (default)
            'active': 1.725,        # 6-7 days/week
            'very_active': 1.9,     # Sports/labor job
        }
        
        multiplier = activity_multipliers.get(activity_level, 1.55)
        tdee = bmr * multiplier
        
        return int(tdee)
    
    @staticmethod
    def get_macro_targets(tdee, goal='maintain', diet_type='omnivore'):
        """
        Get macronutrient targets based on TDEE and goal.
        
        Args:
            tdee: Total daily energy expenditure
            goal: 'lose_weight', 'maintain', 'gain_muscle', 'improve_health'
            diet_type: Dietary type for special considerations
            
        Returns:
            Dictionary with daily targets: calories, protein_g, carbs_g, fat_g
        """
        if not tdee:
            return {
                'daily_calories': 2000,
                'daily_protein_g': 150,
                'daily_carbs_g': 200,
                'daily_fat_g': 65,
            }
        
        # Goal-based adjustments
        goal_profiles = {
            'lose_weight': {
                'calorie_adjustment': -500,  # 500 cal deficit
                'protein_percent': 0.30,      # Higher protein to preserve muscle
                'carbs_percent': 0.40,
                'fat_percent': 0.30,
            },
            'maintain': {
                'calorie_adjustment': 0,
                'protein_percent': 0.25,
                'carbs_percent': 0.45,
                'fat_percent': 0.30,
            },
            'gain_muscle': {
                'calorie_adjustment': 300,   # 300 cal surplus
                'protein_percent': 0.35,      # High protein for muscle building
                'carbs_percent': 0.45,
                'fat_percent': 0.20,
            },
            'improve_health': {
                'calorie_adjustment': 0,
                'protein_percent': 0.25,
                'carbs_percent': 0.50,
                'fat_percent': 0.25,
            },
        }
        
        profile = goal_profiles.get(goal, goal_profiles['maintain'])
        
        # Adjust TDEE based on goal
        adjusted_calories = tdee + profile['calorie_adjustment']
        adjusted_calories = max(800, adjusted_calories)  # Minimum 800 cal
        
        # Adjust macros for vegan/vegetarian (higher carb tolerance)
        if diet_type in ['vegan', 'vegetarian']:
            profile['carbs_percent'] += 0.05
            profile['protein_percent'] -= 0.02
        
        # Calculate macros (protein & carbs = 4 cal/g, fat = 9 cal/g)
        protein_g = int(adjusted_calories * profile['protein_percent'] / 4)
        carbs_g = int(adjusted_calories * profile['carbs_percent'] / 4)
        fat_g = int(adjusted_calories * profile['fat_percent'] / 9)
        
        return {
            'daily_calories': int(adjusted_calories),
            'daily_protein_g': max(30, protein_g),  # Minimum 30g protein
            'daily_carbs_g': max(30, carbs_g),
            'daily_fat_g': max(20, fat_g),
        }
    
    @staticmethod
    def calculate_full_profile(weight_kg, height_cm, age, gender='male',
                              activity_level='moderate', goal='maintain',
                              diet_type='omnivore'):
        """
        Complete calculation: BMR → TDEE → Macro Targets.
        
        Returns:
            Dictionary with all calculated values
        """
        bmr = MacroCalculator.calculate_bmr(weight_kg, height_cm, age, gender)
        tdee = MacroCalculator.calculate_tdee(weight_kg, height_cm, age, gender, activity_level)
        macros = MacroCalculator.get_macro_targets(tdee, goal, diet_type)
        
        return {
            'bmr': bmr,
            'tdee': tdee,
            'daily_calories': macros['daily_calories'],
            'daily_protein_g': macros['daily_protein_g'],
            'daily_carbs_g': macros['daily_carbs_g'],
            'daily_fat_g': macros['daily_fat_g'],
        }
