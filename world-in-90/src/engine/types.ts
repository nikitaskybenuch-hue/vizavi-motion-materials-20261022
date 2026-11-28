export type Word = { w: string; start: number; end: number };
export type Segment = {
  id: string; text: string; display: string;
  startSec: number; endSec: number; // placement on the final timeline (after tempo)
  words: Word[];
};
export type CaptionChunk = { text: string; start: number; end: number; words: Word[] };
export type ResolvedScene = {
  index: number; segment: string; component: string;
  props: Record<string, any>; sfx: string[];
  fromFrame: number; durationFrames: number;
};
export type Resolved = {
  meta: {
    id: string; slug: string; series: string; episodeNumber: number; title: string; topic: string;
    verifiedThrough: string; ongoingConflict: boolean; fps: number; width: number; height: number; durationSec: number;
  };
  totalFrames: number;
  timingSource: "measured" | "estimated";
  tempo: number;
  segments: Segment[];
  scenes: ResolvedScene[];
  captions: CaptionChunk[];
  endCard: { fromFrame: number; durationFrames: number; title: string; tagline: string; footer: string; globe?: boolean };
  sfxCues: { t: number; name: string }[];
  hasNarration: boolean;
};
