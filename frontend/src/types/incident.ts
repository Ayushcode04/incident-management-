export type SeverityLevel = 'P0' | 'P1' | 'P2' | 'P3' | 'P4';
export type IncidentCategory = 'infrastructure' | 'application' | 'network' | 'database' | 'security' | 'other';
export type IncidentStatus = 'open' | 'in_progress' | 'resolved' | 'closed';

export interface AIClassification {
  severity?: SeverityLevel;
  category?: IncidentCategory;
  confidence?: number;
  summary?: string;
  recommended_actions?: string[];
  similar_incidents?: string[];
}

export interface IncidentFeedback {
  severity?: SeverityLevel;
  category?: IncidentCategory;
  summary?: string;
  feedback_notes?: string;
}

export interface Incident {
  _id?: string;
  id?: string;
  title: string;
  description: string;
  service: string;
  reporter: string;
  status: IncidentStatus;
  severity?: SeverityLevel;
  category?: IncidentCategory;
  tags: string[];
  metadata: Record<string, any>;
  ai_classification?: AIClassification;
  human_feedback?: IncidentFeedback;
  created_at: string;
  updated_at: string;
}

export interface IncidentCreate {
  title: string;
  description: string;
  service: string;
  reporter: string;
  tags?: string[];
  metadata?: Record<string, any>;
}
