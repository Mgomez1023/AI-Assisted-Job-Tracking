import {
  AIAction,
  AIChatResponse,
  AIStatus,
  Application,
  ApplicationCreate,
  ApplicationStatus,
  ApplicationUpdate,
  JobIntakeResponse,
  Resume,
  ResumeReviewResponse,
  ResumeUploadResponse,
  ChatMessage,
} from './types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000';

export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const isFormDataBody = typeof FormData !== 'undefined' && init?.body instanceof FormData;
  const headers = new Headers(init?.headers);
  if (!isFormDataBody && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers,
  });

  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const data = (await response.json()) as { detail?: string };
      if (data.detail) {
        detail = data.detail;
      }
    } catch {
      // Intentionally ignore JSON parse failures for non-JSON errors.
    }
    throw new ApiError(response.status, detail);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export async function getApplications(status?: ApplicationStatus): Promise<Application[]> {
  const query = status ? `?status=${encodeURIComponent(status)}` : '';
  return request<Application[]>(`/applications${query}`);
}

export async function createApplication(payload: ApplicationCreate): Promise<Application> {
  return request<Application>('/applications', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export async function updateApplication(id: number, payload: ApplicationUpdate): Promise<Application> {
  return request<Application>(`/applications/${id}`, {
    method: 'PUT',
    body: JSON.stringify(payload),
  });
}

export async function deleteApplication(id: number): Promise<void> {
  await request(`/applications/${id}`, {
    method: 'DELETE',
  });
}

export async function getResume(): Promise<Resume> {
  return request<Resume>('/resume');
}

export async function saveResume(content: string): Promise<Resume> {
  return request<Resume>('/resume', {
    method: 'POST',
    body: JSON.stringify({ content }),
  });
}

export async function uploadResumePdf(file: File): Promise<ResumeUploadResponse> {
  const form = new FormData();
  form.append('file', file);
  return request<ResumeUploadResponse>('/resume/upload-pdf', {
    method: 'POST',
    body: form,
  });
}

export async function resumeReview(prompt?: string): Promise<ResumeReviewResponse> {
  return request<ResumeReviewResponse>('/ai/resume-review', {
    method: 'POST',
    body: JSON.stringify({ prompt: prompt || null }),
  });
}

export async function jobIntake(jobText: string, url?: string): Promise<JobIntakeResponse> {
  return request<JobIntakeResponse>('/ai/job-intake', {
    method: 'POST',
    body: JSON.stringify({ job_text: jobText, url: url || null }),
  });
}

export async function aiChat(messages: ChatMessage[]): Promise<AIChatResponse> {
  return request<AIChatResponse>('/ai/chat', {
    method: 'POST',
    body: JSON.stringify({ messages }),
  });
}

export async function applyAiAction(proposal: AIAction): Promise<unknown> {
  return request<unknown>('/ai/apply-action', {
    method: 'POST',
    body: JSON.stringify({ proposal }),
  });
}

export async function getAiStatus(): Promise<AIStatus> {
  return request<AIStatus>('/ai/status');
}
