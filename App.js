import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createStackNavigator } from '@react-navigation/stack';
import EmotionCaptureScreen from './src/screens/EmotionCaptureScreen';
import RecipeSuggestionScreen from './src/screens/RecipeSuggestionScreen';
import PantryManagementScreen from './src/screens/PantryManagementScreen';
import NutritionDashboardScreen from './src/screens/NutritionDashboardScreen';
import ShoppingListScreen from './src/screens/ShoppingListScreen';
import MealPlanningScreen from './src/screens/MealPlanningScreen';
import EatOutSuggestionsScreen from './src/screens/EatOutSuggestionsScreen';
// Add login/register screens as needed

const Stack = createStackNavigator();

export default function App() {
  return (
    <NavigationContainer>
      <Stack.Navigator>
        <Stack.Screen name="EmotionCapture" component={EmotionCaptureScreen} />
        <Stack.Screen name="RecipeSuggestion" component={RecipeSuggestionScreen} />
        <Stack.Screen name="PantryManagement" component={PantryManagementScreen} />
        <Stack.Screen name="NutritionDashboard" component={NutritionDashboardScreen} />
        <Stack.Screen name="ShoppingList" component={ShoppingListScreen} />
        <Stack.Screen name="MealPlanning" component={MealPlanningScreen} />
        <Stack.Screen name="EatOutSuggestions" component={EatOutSuggestionsScreen} />
      </Stack.Navigator>
    </NavigationContainer>
  );
}