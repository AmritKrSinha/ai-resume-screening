import axios from 'axios';
import { UploadResponse, ChatResponse, MatchResponse, ChatRequest, MatchRequest } from '../types';

const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// File Upload endpoints
export const uploadResume = async (file: File): Promise<UploadResponse> => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await axios.post(`${API_BASE_URL}/upload/resume`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const uploadJob = async (file: File): Promise<UploadResponse> => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await axios.post(`${API_BASE_URL}/upload/job`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const checkUploadStatus = async (resumeId: string): Promise<{
  resume_id: string;
  chunks_processed: number;
  complete: boolean;
}> => {
  const response = await api.get(`/upload/status/${resumeId}`);
  return response.data;
};

// Chat endpoints
export const askQuestion = async (data: ChatRequest): Promise<ChatResponse> => {
  const response = await api.post('/chat/ask', data);
  return response.data;
};

// Match endpoints - UPDATED with better error handling
export const calculateMatch = async (data: MatchRequest): Promise<MatchResponse> => {
  try {
    console.log('📤 Sending match request:', JSON.stringify(data, null, 2));
    
    const response = await api.post('/match/score', data, {
      headers: {
        'Content-Type': 'application/json',
      },
    });
    
    console.log('📥 Match response:', response.data);
    return response.data;
  } catch (error: any) {
    console.error('❌ Error in calculateMatch:', error.response?.data || error.message);
    throw error;
  }
};

export const getMatch = async (matchId: string) => {
  const response = await api.get(`/match/${matchId}`);
  return response.data;
};

export const getMatchesForResume = async (resumeId: string) => {
  const response = await api.get(`/match/list/${resumeId}`);
  return response.data;
};