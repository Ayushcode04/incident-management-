import axios from 'axios';
import { Incident, IncidentCreate, IncidentFeedback } from '../types/incident';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const incidentApi = {
  createIncident: async (data: IncidentCreate): Promise<Incident> => {
    const response = await api.post<Incident>('/incidents', data);
    return response.data;
  },

  getIncident: async (id: string): Promise<Incident> => {
    const response = await api.get<Incident>(`/incidents/${id}`);
    return response.data;
  },

  listIncidents: async (params?: {
    skip?: number;
    limit?: number;
    severity?: string;
    status?: string;
    service?: string;
  }): Promise<Incident[]> => {
    const response = await api.get<Incident[]>('/incidents', { params });
    return response.data;
  },

  addFeedback: async (id: string, feedback: IncidentFeedback): Promise<Incident> => {
    const response = await api.post<Incident>(`/incidents/${id}/feedback`, feedback);
    return response.data;
  },
};
