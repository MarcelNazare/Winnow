export type CropMode = "auto" | "center" | "left" | "right";
export type CaptionStyle = "founder" | "minimal" | "bold";
export type ClipStatus = "pending" | "rendering" | "rendered" | "failed";

export interface Clip {
  id: string;
  project_id: string;
  rank: number;
  title: string;
  hook: string;
  reason: string;
  cta: string;
  score: number;
  start_ms: number;
  end_ms: number;
  status: ClipStatus;
  crop_mode: CropMode;
  crop_x: number | null;
  caption_style: CaptionStyle;
  output_path: string | null;
  error: string | null;
  created_at: string;
  updated_at: string;
}

export interface UpdateClipRequest {
  title?: string;
  hook?: string;
  reason?: string;
  cta?: string;
  start_ms?: number;
  end_ms?: number;
  crop_mode?: CropMode;
  crop_x?: number;
  caption_style?: CaptionStyle;
}
