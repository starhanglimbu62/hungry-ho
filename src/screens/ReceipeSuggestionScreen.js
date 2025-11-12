import React, { useState, useEffect } from 'react';
import { View, Text, Image, ScrollView, TouchableOpacity, StyleSheet, ActivityIndicator, Alert } from 'react-native';
import * as Sharing from 'expo-sharing';
import api from '../services/api';

const RecipeSuggestionScreen = ({ route }) => {
  const { emotion } = route.params;
  const [suggestions, setSuggestions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchSuggestions = async () => {
      try {
        const response = await api.get('/api/recipes/suggestions/', { params: { emotion } });
        setSuggestions(response.data);
      } catch (err) {
        Alert.alert('Error', err.message);
      } finally {
        setLoading(false);
      }
    };
    fetchSuggestions();
  }, [emotion]);

  const handleAccept = async (id) => {
    try {
      await api.post(`/api/recipes/suggestions/${id}/accept/`);
      Alert.alert('Accepted!');
    } catch (err) {
      Alert.alert('Error', err.message);
    }
  };

  const shareRecipe = (recipe) => {
    Sharing.shareAsync(`Check out ${recipe.name}!`);
  };

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Recipes for {emotion}</Text>
      {loading ? <ActivityIndicator /> : (
        <ScrollView>
          {suggestions.map((recipe) => (
            <View key={recipe.id} style={styles.card}>
              {recipe.image_url && <Image source={{ uri: recipe.image_url }} style={styles.image} />}
              <Text style={styles.recipeName}>{recipe.name}</Text>
              {/* Ingredients, instructions, nutrition as in previous */}
              <TouchableOpacity style={styles.button} onPress={() => handleAccept(recipe.id)}>
                <Text>Accept</Text>
              </TouchableOpacity>
              <TouchableOpacity onPress={() => shareRecipe(recipe)}>
                <Text>Share</Text>
              </TouchableOpacity>
            </View>
          ))}
        </ScrollView>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  // As in previous response
  container: { flex: 1, padding: 16, backgroundColor: '#f8f8f8' },
  // etc.
});

export default RecipeSuggestionScreen;