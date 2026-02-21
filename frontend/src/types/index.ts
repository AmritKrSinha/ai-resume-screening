// API Response Types
export interface UploadResponse {
  id: string;
  filename: string;
  skills: string[];
  experience_years: number;
  preview: string;
  status: string;
}

export interface MatchResponse {
  match_id: string;
  score: number;
  strengths: string[];
  gaps: string[];
  insights: string;
  breakdown: {
    skills_match: number;
    semantic_match: number;
    experience_match: number;
    education_match: number;
  };
}

export interface ChatResponse {
  answer: string;
  sources: {
    text: string;
    similarity: number;
  }[];
  session_id: string;
}

export interface ChatRequest {
  question: string;
  resume_id: string;
  session_id?: string;
}

export interface MatchRequest {
  resume_id: string;
  job_id: string;
}

// Component Props Types
export interface FileUploadProps {
  onUploadSuccess: (data: UploadResponse) => void;
  type: 'resume' | 'job';
}

export interface MatchScoreProps {
  score: number;
  breakdown: MatchResponse['breakdown'];
}

export interface ChatInterfaceProps {
  resumeId: string;
}

export interface ResumeHighlightsProps {
  skills: string[];
  experience: number;
  filename: string;
}

export interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg';
}