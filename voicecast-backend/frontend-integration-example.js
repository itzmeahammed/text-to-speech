/**
 * VoiceCast Frontend Integration Example
 * 
 * This file demonstrates how to integrate the VoiceCast backend with a React frontend
 * using Axios for API requests.
 */

import axios from 'axios';

// Backend API base URL
const API_BASE_URL = 'http://localhost:8000/api/v1';

/**
 * Fetch available voices from the ElevenLabs API
 * @returns {Promise<Array>} Array of available voices
 */
export const fetchVoices = async () => {
  try {
    const response = await axios.get(`${API_BASE_URL}/voices`);
    return response.data.voices;
  } catch (error) {
    console.error('Error fetching voices:', error);
    throw error;
  }
};

/**
 * Generate audio from text
 * @param {string} text - The blog text to convert to speech
 * @param {string} voiceId - The ElevenLabs voice ID
 * @param {Object} voiceSettings - Optional voice settings
 * @returns {Promise<string>} Audio ID for retrieval
 */
export const generateAudio = async (text, voiceId, voiceSettings = null) => {
  try {
    const payload = {
      text,
      voice_id: voiceId,
    };

    if (voiceSettings) {
      payload.voice_settings = voiceSettings;
    }

    const response = await axios.post(`${API_BASE_URL}/generate-audio`, payload);
    return response.data.audio_id;
  } catch (error) {
    console.error('Error generating audio:', error);
    throw error;
  }
};

/**
 * Get the URL for streaming or downloading the generated audio
 * @param {string} audioId - The audio ID returned from generateAudio
 * @param {boolean} download - Whether to force download (default: false)
 * @returns {string} URL for the audio file
 */
export const getAudioUrl = (audioId, download = false) => {
  return `${API_BASE_URL}/download/${audioId}${download ? '?download=true' : ''}`;
};

/**
 * Delete an audio file
 * @param {string} audioId - The audio ID to delete
 * @returns {Promise<Object>} Response message
 */
export const deleteAudio = async (audioId) => {
  try {
    const response = await axios.delete(`${API_BASE_URL}/audio/${audioId}`);
    return response.data;
  } catch (error) {
    console.error('Error deleting audio:', error);
    throw error;
  }
};

/**
 * Example usage in a React component
 */
/*
import React, { useState, useEffect } from 'react';
import { fetchVoices, generateAudio, getAudioUrl } from './api';

const VoiceCastApp = () => {
  const [voices, setVoices] = useState([]);
  const [selectedVoice, setSelectedVoice] = useState('');
  const [blogText, setBlogText] = useState('');
  const [audioId, setAudioId] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  // Fetch available voices on component mount
  useEffect(() => {
    const loadVoices = async () => {
      try {
        const availableVoices = await fetchVoices();
        setVoices(availableVoices);
        if (availableVoices.length > 0) {
          setSelectedVoice(availableVoices[0].voice_id);
        }
      } catch (err) {
        setError('Failed to load voices');
      }
    };

    loadVoices();
  }, []);

  // Handle form submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError(null);

    try {
      const id = await generateAudio(blogText, selectedVoice);
      setAudioId(id);
    } catch (err) {
      setError('Failed to generate audio');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app-container">
      <h1>VoiceCast</h1>
      
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label>Blog Text</label>
          <textarea 
            value={blogText}
            onChange={(e) => setBlogText(e.target.value)}
            placeholder="Paste your blog content here..."
            required
          />
        </div>
        
        <div className="form-group">
          <label>Select Voice</label>
          <select 
            value={selectedVoice}
            onChange={(e) => setSelectedVoice(e.target.value)}
            required
          >
            {voices.map((voice) => (
              <option key={voice.voice_id} value={voice.voice_id}>
                {voice.name}
              </option>
            ))}
          </select>
        </div>
        
        <button type="submit" disabled={isLoading}>
          {isLoading ? 'Generating...' : 'Generate Audio'}
        </button>
      </form>
      
      {error && <div className="error">{error}</div>}
      
      {audioId && (
        <div className="audio-player">
          <h2>Your Podcast</h2>
          <audio controls src={getAudioUrl(audioId)} />
          <div className="download-button">
            <a href={getAudioUrl(audioId, true)} download>
              Download MP3
            </a>
          </div>
        </div>
      )}
    </div>
  );
};

export default VoiceCastApp;
*/