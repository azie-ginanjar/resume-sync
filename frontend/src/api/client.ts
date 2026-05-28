/**
 * Typed API Client for the Automated CV Tailor Backend.
 */

export interface ContactInfo {
  email: string;
  phone?: string | null;
  linkedin?: string | null;
  github?: string | null;
  location?: string | null;
}

export interface ExperienceBullet {
  original: string;
  tailored: string;
}

export interface WorkExperience {
  company: string;
  role: string;
  duration: string;
  bullets: ExperienceBullet[];
}

export interface CoverLetter {
  greeting: string;
  opening_hook: string;
  body_paragraphs: string[];
  closing: string;
}

export interface Education {
  degree: string;
  university: string;
  year: string;
}

export interface Project {
  name: string;
  description: string;
}

export interface Certification {
  name: string;
  year: string;
}

export interface Award {
  name: string;
  year: string;
}

export interface ATSDocumentPayload {
  candidate_name: string;
  contact_info: ContactInfo;
  professional_summary: string;
  skills: string[];
  work_experience: WorkExperience[];
  education: Education[];
  projects: Project[];
  certifications: Certification[];
  awards: Award[];
  cover_letter: CoverLetter;
}

export interface TaskDispatchResponse {
  task_id: string;
  status: string;
}

export interface TaskStatusResponse {
  status: string; // 'processing' | 'completed' | 'failed'
  progress?: number;
  result?: ATSDocumentPayload;
  error?: string;
}

const API_BASE = '/api/v1/tailor';

export class ApiClient {
  static async generateTailoredCV(file: File, jobDescription: string): Promise<TaskDispatchResponse> {
    const formData = new FormData();
    formData.append('cv_file', file);
    formData.append('job_description', jobDescription);

    const response = await fetch(`${API_BASE}/generate`, {
      method: 'POST',
      headers: {
        'X-User-Id': 'test-user-123'
      },
      body: formData,
    });

    if (!response.ok) {
      // In a real app, parse error body to show specific messages like Insufficient Credits
      throw new Error(`API Error: ${response.status} ${response.statusText}`);
    }

    return response.json();
  }

  static async pollTaskStatus(taskId: string): Promise<TaskStatusResponse> {
    const response = await fetch(`${API_BASE}/status/${taskId}`);
    if (!response.ok) {
      throw new Error(`Failed to poll status: ${response.statusText}`);
    }
    return response.json();
  }

  static async downloadPdf(payload: ATSDocumentPayload, docType: 'cv' | 'cover_letter'): Promise<void> {
    const response = await fetch(`${API_BASE}/render-pdf?doc_type=${docType}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      throw new Error('Failed to generate PDF');
    }

    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = docType === 'cv' ? 'tailored_cv.pdf' : 'cover_letter.pdf';
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
  }
}
