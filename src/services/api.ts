import axios from 'axios';

// Define the base URL for the API
const API_BASE_URL = 'http://localhost:8000/api/v1';

// Create an axios instance with the base URL
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Define interfaces for API responses and requests
export interface Voice {
  voice_id: string;
  name: string;
  preview_url?: string;
  category?: string;
  description?: string;
}

export interface VoiceSettings {
  stability: number;
  similarity_boost: number;
}

export interface GenerateAudioRequest {
  text: string;
  voice_id: string;
  voice_settings?: VoiceSettings;
  user_id?: string;
}

export interface GenerateAudioResponse {
  audio_id: string;
}

// API service functions
const apiService = {
  // Get available voices
  getVoices: async (): Promise<Voice[]> => {
    try {
      const response = await apiClient.get('/voices');
      return response.data.voices || [];
    } catch (error) {
      console.error('Error fetching voices:', error);
      throw error;
    }
  },

  // Generate audio from text
  generateAudio: async (data: GenerateAudioRequest): Promise<GenerateAudioResponse> => {
    try {
      const response = await apiClient.post('/generate-audio', data);
      return response.data;
    } catch (error) {
      console.error('Error generating audio:', error);
      throw error;
    }
  },

  // Get audio file URL
  getAudioUrl: (audioId: string, download: boolean = false): string => {
    return `${API_BASE_URL}/download/${audioId}${download ? '?download=true' : ''}`;
  },

  // Delete audio file
  deleteAudio: async (audioId: string): Promise<void> => {
    try {
      await apiClient.delete(`/audio/${audioId}`);
    } catch (error) {
      console.error('Error deleting audio:', error);
      throw error;
    }
  },
};

export default apiService;