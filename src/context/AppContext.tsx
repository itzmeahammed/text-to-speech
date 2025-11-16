import React, { createContext, useContext, useState, ReactNode } from 'react';
import apiService, { Voice, GenerateAudioRequest, GenerateAudioResponse } from '../services/api';

// Define the context state interface
interface AppContextState {
  // Text content
  content: string;
  setContent: (content: string) => void;
  
  // Voice selection
  voices: Voice[];
  selectedVoiceId: string;
  setSelectedVoiceId: (voiceId: string) => void;
  isLoadingVoices: boolean;
  
  // Audio generation
  isGenerating: boolean;
  generationProgress: number;
  audioId: string | null;
  audioUrl: string | null;
  
  // Audio playback
  isPlaying: boolean;
  togglePlayback: () => void;
  
  // API functions
  loadVoices: () => Promise<void>;
  generateAudio: () => Promise<void>;
  deleteAudio: () => Promise<void>;
}

// Create the context with default values
const AppContext = createContext<AppContextState | undefined>(undefined);

// Provider component
export const AppProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  // Text content state
  const [content, setContent] = useState<string>('');
  
  // Voice selection state
  const [voices, setVoices] = useState<Voice[]>([]);
  const [selectedVoiceId, setSelectedVoiceId] = useState<string>('');
  const [isLoadingVoices, setIsLoadingVoices] = useState<boolean>(false);
  
  // Audio generation state
  const [isGenerating, setIsGenerating] = useState<boolean>(false);
  const [generationProgress, setGenerationProgress] = useState<number>(0);
  const [audioId, setAudioId] = useState<string | null>(null);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  
  // Audio playback state
  const [isPlaying, setIsPlaying] = useState<boolean>(false);
  const [audioElement, setAudioElement] = useState<HTMLAudioElement | null>(null);
  
  // Load voices from API
  const loadVoices = async (): Promise<void> => {
    try {
      setIsLoadingVoices(true);
      const fetchedVoices = await apiService.getVoices();
      setVoices(fetchedVoices);
      
      // Set the first voice as selected by default if available
      if (fetchedVoices.length > 0 && !selectedVoiceId) {
        setSelectedVoiceId(fetchedVoices[0].voice_id);
      }
    } catch (error) {
      console.error('Error loading voices:', error);
    } finally {
      setIsLoadingVoices(false);
    }
  };
  
  // Generate audio from text
  const generateAudio = async (): Promise<void> => {
    if (!content || !selectedVoiceId) {
      console.error('Content or voice not selected');
      return;
    }
    
    try {
      setIsGenerating(true);
      setGenerationProgress(0);
      
      // Simulate progress updates
      const progressInterval = setInterval(() => {
        setGenerationProgress((prev) => {
          if (prev >= 90) {
            clearInterval(progressInterval);
            return 90;
          }
          return prev + 5;
        });
      }, 300);
      
      // Prepare request data
      const requestData: GenerateAudioRequest = {
        text: content,
        voice_id: selectedVoiceId,
        voice_settings: {
          stability: 0.5,
          similarity_boost: 0.75,
        },
      };
      
      // Call API to generate audio
      const response = await apiService.generateAudio(requestData);
      setAudioId(response.audio_id);
      
      // Set audio URL
      const url = apiService.getAudioUrl(response.audio_id);
      setAudioUrl(url);
      
      // Create audio element
      const audio = new Audio(url);
      audio.addEventListener('ended', () => setIsPlaying(false));
      setAudioElement(audio);
      
      // Complete progress
      clearInterval(progressInterval);
      setGenerationProgress(100);
    } catch (error) {
      console.error('Error generating audio:', error);
    } finally {
      setIsGenerating(false);
    }
  };
  
  // Toggle audio playback
  const togglePlayback = (): void => {
    if (!audioElement) return;
    
    if (isPlaying) {
      audioElement.pause();
      setIsPlaying(false);
    } else {
      audioElement.play().catch(console.error);
      setIsPlaying(true);
    }
  };
  
  // Delete audio
  const deleteAudio = async (): Promise<void> => {
    if (!audioId) return;
    
    try {
      await apiService.deleteAudio(audioId);
      setAudioId(null);
      setAudioUrl(null);
      setIsPlaying(false);
      if (audioElement) {
        audioElement.pause();
        audioElement.src = '';
      }
      setAudioElement(null);
    } catch (error) {
      console.error('Error deleting audio:', error);
    }
  };
  
  // Context value
  const contextValue: AppContextState = {
    content,
    setContent,
    voices,
    selectedVoiceId,
    setSelectedVoiceId,
    isLoadingVoices,
    isGenerating,
    generationProgress,
    audioId,
    audioUrl,
    isPlaying,
    togglePlayback,
    loadVoices,
    generateAudio,
    deleteAudio,
  };
  
  return (
    <AppContext.Provider value={contextValue}>
      {children}
    </AppContext.Provider>
  );
};

// Custom hook to use the context
export const useAppContext = (): AppContextState => {
  const context = useContext(AppContext);
  if (context === undefined) {
    throw new Error('useAppContext must be used within an AppProvider');
  }
  return context;
};