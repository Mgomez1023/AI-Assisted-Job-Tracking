export type ApplicationStatus =
  | 'Maybe Apply'
  | 'Applied'
  | 'Interviewing'
  | 'Offer'
  | 'Rejected';

export const STATUSES: ApplicationStatus[] = [
  'Maybe Apply',
  'Applied',
  'Interviewing',
  'Offer',
  'Rejected',
];

export interface Application {
  id: number;
  company: string;
  job_title: string;
  date_applied: string | null;
  status: ApplicationStatus;
  link: string | null;
  notes: string | null;
  created_at: string;
  updated_at: string;
}

export interface ApplicationCreate {
  company: string;
  job_title: string;
  date_applied?: string;
  status: ApplicationStatus;
  link?: string;
  notes?: string;
}

export interface ApplicationUpdate {
  company?: string;
  job_title?: string;
  date_applied?: string;
  status?: ApplicationStatus;
  link?: string;
  notes?: string;
}

export interface Resume {
  id: number;
  content: string;
  created_at: string;
}

export interface ResumeReviewResponse {
  summary: string;
  feedback: string[];
  ats_issues: string[];
  rewrite_suggestions: string[];
  ideal_job_types: string[];
  mock_mode: boolean;
}

export interface ResumeUploadResponse {
  resume: Resume;
  insights: ResumeReviewResponse;
}

export interface JobIntakeResponse {
  company: string;
  title: string;
  key_skills: string[];
  seniority: string;
  location_remote: string;
  match_score: number;
  match_notes: string;
  suggested_notes: string;
  mock_mode: boolean;
}

export type AIActionType =
  | 'add_application'
  | 'update_application'
  | 'list_applications'
  | 'append_notes';

export interface AIAction {
  action: AIActionType;
  payload: Record<string, unknown>;
}

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
}

export interface AIChatResponse {
  message: string;
  proposed_action: AIAction | null;
  mock_mode: boolean;
}

export interface AIStatus {
  mock_mode: boolean;
  model: string;
  base_url: string;
}
