import { useRouter } from 'expo-router';
import { useState } from 'react';
import { Alert, Button, ScrollView, StyleSheet, Text, TextInput } from 'react-native';

const BACKEND_BASE = 'http://localhost:8000';

export default function OnboardScreen() {
  const router = useRouter();
  const [height_cm, setHeightCm] = useState('170');
  const [current_weight_kg, setCurrentWeight] = useState('70');
  const [age, setAge] = useState('30');
  const [gender, setGender] = useState('male');
  const [activity_level, setActivityLevel] = useState('moderate');
  const [primary_goal, setPrimaryGoal] = useState('maintain');
  const [diet_type, setDietType] = useState('omnivore');
  const [meal_count_per_day, setMealCount] = useState('3');
  const [loading, setLoading] = useState(false);

  async function submitOnboarding() {
    setLoading(true);
    try {
      // In a real app, get token from secure storage and include Authorization header
      const token = ''; // TODO: read token from storage after login
      const resp = await fetch(`${BACKEND_BASE}/api/users/onboard/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { Authorization: `Token ${token}` } : {}),
        },
        body: JSON.stringify({
          height_cm,
          current_weight_kg,
          age,
          gender,
          activity_level,
          primary_goal,
          diet_type,
          meal_count_per_day: parseInt(meal_count_per_day, 10),
        }),
      });
      const data = await resp.json();
      if (resp.ok) {
        Alert.alert('Success', 'Onboarding completed.');
        router.push('/');
      } else {
        Alert.alert('Onboarding failed', JSON.stringify(data));
      }
    } catch (err) {
      Alert.alert('Error', String(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <ScrollView contentContainerStyle={styles.container}>
      <Text style={styles.title}>Onboarding</Text>
      <Text>Height (cm)</Text>
      <TextInput style={styles.input} value={height_cm} onChangeText={setHeightCm} keyboardType="numeric" />
      <Text>Weight (kg)</Text>
      <TextInput style={styles.input} value={current_weight_kg} onChangeText={setCurrentWeight} keyboardType="numeric" />
      <Text>Age</Text>
      <TextInput style={styles.input} value={age} onChangeText={setAge} keyboardType="numeric" />
      <Text>Gender</Text>
      <TextInput style={styles.input} value={gender} onChangeText={setGender} />
      <Text>Activity Level</Text>
      <TextInput style={styles.input} value={activity_level} onChangeText={setActivityLevel} />
      <Text>Primary Goal</Text>
      <TextInput style={styles.input} value={primary_goal} onChangeText={setPrimaryGoal} />
      <Text>Diet Type</Text>
      <TextInput style={styles.input} value={diet_type} onChangeText={setDietType} />
      <Text>Meals per day</Text>
      <TextInput style={styles.input} value={meal_count_per_day} onChangeText={setMealCount} keyboardType="numeric" />
      <Button title={loading ? 'Submitting...' : 'Complete Onboarding'} onPress={submitOnboarding} disabled={loading} />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { padding: 16 },
  title: { fontSize: 20, marginBottom: 12 },
  input: { borderWidth: 1, borderColor: '#ccc', padding: 8, marginBottom: 8, borderRadius: 6 },
});
