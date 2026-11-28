export type SpokenWord = { w: string; start: number; end: number };
export type SynthRequest = { id: string; text: string; previousText?: string; nextText?: string; outPath: string; slug: string };
export type SynthResult = { file: string; words?: SpokenWord[] };
export interface TtsProvider {
  name: string;
  /** true when the provider returns word timing (gives frame-accurate subtitles) */
  wordTimestamps: boolean;
  /** stable fingerprint of everything that changes the audio (never includes secrets) */
  fingerprint(): string;
  synthesize(req: SynthRequest): Promise<SynthResult>;
}
