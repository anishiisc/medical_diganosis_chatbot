/**
 * API Client for Medical Diagnosis Chatbot Backend
 */

import axios, { AxiosInstance, AxiosError } from 'axios';

// Types
export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  success: boolean;
  message: string;
  attempts_remaining: number;
  session_id: string | null;
}

export interface ChatRequest {
  message: string;
  session_id: string;
}

export interface Citation {
  source_file: string;
  page: number | null;
  content_snippet: string;
  relevance_score: number;
}

export interface ChatResponse {
  response: string;
  citations: Citation[];
  guardrail_status: 'passed' | 'blocked' | 'clarification_needed';
  guardrail_message: string | null;
}

export interface HealthResponse {
  status: string;
  rag_status: string;
  timestamp: string;
  version: string;
}

// API Configuration
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// Create axios instance
const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 60000, // 60 second timeout for chat responses
});

// Error handler
const handleApiError = (error: AxiosError): never => {
  if (error.response) {
    // Server responded with error
    const message = (error.response.data as any)?.detail || 'An error occurred';
    throw new Error(message);
  } else if (error.request) {
    // No response received
    throw new Error('Unable to connect to server. Please check if the backend is running.');
  } else {
    // Request setup error
    throw new Error(error.message);
  }
};

// API Functions
export const api = {
  /**
   * Health check endpoint
   */
  healthCheck: async (): Promise<HealthResponse> => {
    try {
      const response = await apiClient.get<HealthResponse>('/health');
      return response.data;
    } catch (error) {
      throw handleApiError(error as AxiosError);
    }
  },

  /**
   * Login endpoint
   */
  login: async (credentials: LoginRequest): Promise<LoginResponse> => {
    try {
      const response = await apiClient.post<LoginResponse>('/auth/login', credentials);
      return response.data;
    } catch (error) {
      throw handleApiError(error as AxiosError);
    }
  },

  /**
   * Chat endpoint
   */
  chat: async (request: ChatRequest): Promise<ChatResponse> => {
    try {
      const response = await apiClient.post<ChatResponse>('/chat', request);
      return response.data;
    } catch (error) {
      throw handleApiError(error as AxiosError);
    }
  },

  /**
   * Get auth status
   */
  getAuthStatus: async (): Promise<any> => {
    try {
      const response = await apiClient.get('/auth/status');
      return response.data;
    } catch (error) {
      throw handleApiError(error as AxiosError);
    }
  },
};

export default api;
