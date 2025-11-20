import React, { useState, useRef } from 'react';
import { View, Text, Button, ActivityIndicator, Alert } from 'react-native';
import { Camera } from 'expo-camera';
import api from '../services/api';

const EmotionCaptureScreen = ({ navigation }) => {
  const [permission, requestPermission] = Camera.useCameraPermissions();
  const [loading, setLoading] = useState(false);
  const cameraRef = useRef(null);

  if (!permission?.granted) {
    return <View><Button title="Request Permission" onPress={requestPermission} /></View>;
  }

  const capturePhoto = async () => {
    setLoading(true);
    try {
      const photo = await cameraRef.current.takePictureAsync({ base64: true });
      const response = await api.post('/api/emotions/analyze/', { image_base64: photo.base64 });
      navigation.navigate('RecipeSuggestion', { emotion: response.data.emotion });
    } catch (err) {
      Alert.alert('Error', err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={{ flex: 1 }}>
      <Camera style={{ flex: 1 }} ref={cameraRef} />
      {loading && <ActivityIndicator size="large" />}
      <Button title="Capture" onPress={capturePhoto} />
    </View>
  );
};

export default EmotionCaptureScreen;