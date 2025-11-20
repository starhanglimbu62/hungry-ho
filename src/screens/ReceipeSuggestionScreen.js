import * as Sharing from 'expo-sharing';
import { useEffect, useState } from 'react';
import { ActivityIndicator, Alert, Image, ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import api from '../services/api';

const RecipeSuggestionScreen = ({ route, navigation }) => {
  const { emotion } = route.params;
  const [suggestions, setSuggestions] = useState([]);
  const [serverMessage, setServerMessage] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchSuggestions = async () => {
      try {
        const response = await api.get('/api/recipes/suggestions/', {
          params: { emotion, pantryOnly: true }, // Added pantryOnly to ensure only pantry-based suggestions
        });
        setSuggestions(response.data.data || []);
        setServerMessage(response.data.message || null);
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
        <>
          {suggestions.length === 0 ? (
            <View style={styles.emptyContainer}>
              <Text style={styles.emptyTitle}>No recipes right now</Text>
              <Text style={styles.emptySubtitle}>{serverMessage || 'We could not find any recipes made entirely from your pantry for this emotion.'}</Text>
              <TouchableOpacity style={styles.openPantryButton} onPress={() => navigation?.navigate?.('Pantry') }>
                <Text style={styles.openPantryButtonText}>Open Pantry</Text>
              </TouchableOpacity>
            </View>
          ) : (
            <ScrollView>
              {suggestions.map((sug) => {
            const recipe = sug.recipe || sug;
            return (
              <View key={recipe.id} style={styles.card}>
                {recipe.image_url ? (
                  <Image source={{ uri: recipe.image_url }} style={styles.image} />
                ) : (
                  <View style={styles.placeholderImage}><Text style={styles.placeholderText}>{recipe.name?.charAt(0) || 'R'}</Text></View>
                )}
                <View style={styles.cardBody}>
                  <Text style={styles.recipeName}>{recipe.name}</Text>
                  <Text style={styles.meta}>{recipe.mood_category} • {recipe.calories} kcal</Text>

                  <View style={styles.ingredientRow}>
                    {(sug.matching_ingredients || []).slice(0,4).map((ing) => (
                      <View key={ing} style={[styles.ingredientBadge, styles.matchingBadge]}>
                        <Text style={styles.badgeText}>{ing}</Text>
                      </View>
                    ))}
                    {(sug.missing_ingredients || []).slice(0,4).map((ing) => (
                      <View key={ing} style={[styles.ingredientBadge, styles.missingBadge]}>
                        <Text style={styles.badgeText}>{ing}</Text>
                      </View>
                    ))}
                  </View>

                  <View style={styles.actionsRow}>
                    <TouchableOpacity style={styles.primaryButton} onPress={() => handleAccept(recipe.id)}>
                      <Text style={styles.primaryButtonText}>Cook this</Text>
                    </TouchableOpacity>
                    <TouchableOpacity style={styles.secondaryButton} onPress={() => shareRecipe(recipe)}>
                      <Text style={styles.secondaryButtonText}>Share</Text>
                    </TouchableOpacity>
                  </View>
                </View>
              </View>
            )
              })}
            </ScrollView>
          )}
        </>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  // As in previous response
  container: { flex: 1, padding: 16, backgroundColor: '#FAFAF8' },
  title: { fontSize: 20, fontWeight: '700', marginBottom: 12 },
  card: { backgroundColor: '#fff', marginBottom: 12, borderRadius: 12, overflow: 'hidden', flexDirection: 'row', elevation: 2, shadowColor: '#000', shadowOpacity: 0.06, shadowRadius: 6, shadowOffset: { width: 0, height: 2 } },
  image: { width: 110, height: 110, resizeMode: 'cover' },
  placeholderImage: { width: 110, height: 110, backgroundColor: '#eee', alignItems: 'center', justifyContent: 'center' },
  placeholderText: { fontSize: 28, color: '#666', fontWeight: '700' },
  cardBody: { flex: 1, padding: 12 },
  recipeName: { fontSize: 16, fontWeight: '700', marginBottom: 4 },
  meta: { color: '#666', marginBottom: 8 },
  ingredientRow: { flexDirection: 'row', flexWrap: 'wrap', marginBottom: 10 },
  ingredientBadge: { paddingHorizontal: 8, paddingVertical: 4, borderRadius: 999, marginRight: 6, marginBottom: 6 },
  matchingBadge: { backgroundColor: '#E6F7EA' },
  missingBadge: { backgroundColor: '#FFF2F0' },
  badgeText: { fontSize: 12, color: '#333' },
  actionsRow: { flexDirection: 'row', marginTop: 6 },
  primaryButton: { backgroundColor: '#2B8A3E', paddingVertical: 8, paddingHorizontal: 14, borderRadius: 8, marginRight: 8 },
  primaryButtonText: { color: '#fff', fontWeight: '700' },
  secondaryButton: { borderWidth: 1, borderColor: '#DDD', paddingVertical: 8, paddingHorizontal: 14, borderRadius: 8 },
  secondaryButtonText: { color: '#333' }
  ,
  emptyContainer: { flex: 1, alignItems: 'center', justifyContent: 'center', paddingTop: 60 },
  emptyTitle: { fontSize: 18, fontWeight: '700', marginBottom: 8 },
  emptySubtitle: { color: '#666', textAlign: 'center', paddingHorizontal: 32, marginBottom: 16 },
  openPantryButton: { backgroundColor: '#FF7A59', paddingVertical: 10, paddingHorizontal: 18, borderRadius: 10 },
  openPantryButtonText: { color: '#fff', fontWeight: '700' }
});

export default RecipeSuggestionScreen;