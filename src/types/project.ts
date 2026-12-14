import type { Clip } from "./clip";

export type ProjectStatus =
  | "created"
  | "probed"
  | "transcribing"
  | "transcribed"
  | "selecting"
  | "ready"
  | "error";

export interface MediaInfo {
  duration_ms: number;
  width: number;
  height: number;
  fps: number;
  video_codec: string;
  audio_codec: string;
  has_audio: boolean;
  file_size_bytes: number;
}

export interface WordTimestamp {
  word: string;
  start_ms: number;
  end_ms: number;
  probability: number;
}

export interface TranscriptSegment {
  id: number;
  start_ms: number;
  end_ms: number;
  text: string;
  words: WordTimestamp[];
}

export interface Transcript {
  project_id: string;
  language: string;
  duration_ms: number;
  segments: TranscriptSegment[];
}

export interface Project {
  id: string;
  name: string;
  source_path: string;
  status: ProjectStatus;
  media: MediaInfo | null;
  error: string | null;
  created_at: string;
  updated_at: string;
  clip_count: number;
  rendered_count: number;
}

export interface ProjectDetail extends Project {
  transcript: Transcript | null;
  clips: Clip[];
}
