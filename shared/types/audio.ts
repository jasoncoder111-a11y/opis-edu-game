// public/audio/manifest.json 대응 타입(docs/3-architecture.md 9.2절, ENT-20·ENT-21)

export interface AudioReview {
  selfCheck: string;
  crossCheck: string;
  ownerListening: string;
}

export interface AudioCueEntry {
  cueId: string;
  kind: "SFX" | "BGM";
  file: string;
  format: "audio/mpeg";
  bytes: number;
  durationMs: number;
  loop: boolean;
  loudnessLufs: number;
  truePeakDbtp: number;
  defaultGainDb: number;
  provider: string;
  endpoint: string;
  modelId: string;
  params: Record<string, unknown>;
  prompt: string;
  generatedAt: string;
  plan: string;
  licenseNote: string;
  review: AudioReview;
}

export interface AudioManifest {
  schemaVersion: 1;
  audioVersion: string;
  generatedBy: "scripts/audio";
  cues: AudioCueEntry[];
}
