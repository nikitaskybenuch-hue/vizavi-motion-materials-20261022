import type { Resolved } from "../src/engine/types";
import dday from "../src/generated/d-day.json";
// Registry of episodes. `npm run new -- <slug>` appends entries here.
export const EPISODES: { slug: string; resolved: Resolved; audioFile?: string; thumbnail: { line1: string; line2: string; sceneIndex: number; frame: number } }[] = [
  { slug: "d-day", resolved: dday as unknown as Resolved, audioFile: (dday as any).hasNarration ? "d-day/mix.wav" : undefined, thumbnail: { line1: "D-DAY", line2: "6 JUNE 1944", sceneIndex: 5, frame: 120 } },
];
