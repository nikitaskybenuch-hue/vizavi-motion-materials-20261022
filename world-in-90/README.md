# WORLD IN 90

Reusable production system for **90-second English documentary shorts** (1080×1920, 9:16, 30 fps) —
Remotion + React + Three.js (React Three Fiber, Drei) + TypeScript. Episode 1: **D-Day**.

```
npm install
npm run studio                       # live preview in Remotion Studio
npm run validate -- d-day            # fact-check / editorial gate
npm run audio -- d-day               # narration placement + music/SFX + mix
npm run build:episode -- d-day       # timeline, subtitles.srt, narration-script.txt
npx tsx pipeline/docs-gen.ts d-day   # storyboard.md, sources.md
npm run render -- d-day              # silent video via Remotion, muxed with mix -> final.mp4
npm run thumbnail -- d-day
npm run qc -- d-day                  # final quality check
```
(WebGL runs on software ANGLE/SwiftShader in headless Chromium; on a GPU machine rendering is much faster.)

## Pipeline (11 stages)

| # | Stage | Where |
|---|---|---|
| 1 | Research | `episodes/<slug>/episode.json` → `sources`, `factCheck` |
| 2 | Scriptwriting | `narration[]` (`text` = what the narrator says, `display` = caption text) |
| 3 | Fact-checking | `npm run validate` (blocks pending sources, unnoted disputed facts, banned wording; warns on single-source “confirmed”) |
| 4 | Storyboard | `scenes[]` → generated `deliverables/storyboard.md` |
| 5 | Visual assets | Natural Earth coastlines (public domain), procedural textures; no unlicensed imagery |
| 6 | 3D animation | `src/scenes/*` (GlobeFocus, RegionMap, AtmosphereTimeline, StatBars, EndCard) |
| 7 | English narration | `pipeline/narrate.ts` or clips in `audio/raw/<id>.mp3` |
| 8 | Subtitle sync | `pipeline/build-episode.ts` → `subtitles.srt` + on-screen karaoke captions from the same timing |
| 9 | Audio mixing | `pipeline/audio.ts` + `synth_audio.py` (original score/SFX, sidechain ducking, −14 LUFS) |
| 10 | Rendering | `pipeline/render.ts` |
| 11 | Final QC | `pipeline/qc.ts` → `qc-report.md` |

## Narration (configurable TTS)

House voice direction lives in `config/narration.json` (deep, calm, warm, neutral-American documentary narrator; no trailer voice; same settings every episode). Providers: `elevenlabs` (default), `openai`, `local-files` (pre-recorded clips) — switch with `provider` in the config or `NARRATION_PROVIDER`. Add a provider = one file in `pipeline/tts/` + one line in `pipeline/tts/index.ts`.

**Credentials are environment variables only** (`ELEVENLABS_API_KEY`, `OPENAI_API_KEY`). Copy `.env.example` to `.env` (git-ignored) or export them. `npm run check:secrets` scans for leaked keys before you commit.

```
npm run narrate:test -- d-day   # 1. ~15 s voice test: pace, silence, loudness, pauses, projected episode length (gate)
npm run narrate -- d-day        # 2. all segments; cached, never re-generates unchanged lines; needs a passing test
npm run audio -- d-day          # 3. trims clips by word timestamps, music/SFX, sidechain ducking, -14 LUFS
npm run build:episode -- d-day  # 4. timeline + subtitles.srt from the real word timings
```
Subtitles: with a provider that returns word timestamps (ElevenLabs `with-timestamps`) captions and `subtitles.srt` follow the real speech; otherwise timing is proportional within each measured clip. Dates and numbers are written out in the spoken `text` ("June sixth, nineteen forty-four") while `display` keeps the on-screen form. Listen to the test clip — the numeric checks cannot judge tone.

## New episode
1. `npm run new -- my-slug "My Title"` (copies `episodes/template`, registers it).
2. Fill `episode.json`: research (sources + fact log), script segments, and one scene per segment — pick a scene `component` and set its `props` (coordinates, markers, arrows, timelines, stats). All D-Day specifics live in JSON; the scene library is generic.
3. Run the commands above. Sync is driven by measured narration durations; if narration overruns, the builder speeds it up (max ×1.12) or fails and asks you to shorten.

## Editorial rules (enforced by structure)
- Every claim in the script links to a fact with status `confirmed | disputed | estimate` and sources; non-confirmed facts must say how they appear on screen.
- Ongoing conflicts: set `ongoingConflict: true` and `verifiedThrough`; the date is shown in the HUD.
- Maps draw coastlines only (no anachronistic modern borders), and carry a “stylised map” note.
- No invented quotes, no fabricated “footage”, no graphic violence. Historical photos only if licence is verified and recorded in `sources`.
- Captions/graphics stay inside TikTok/Reels/Shorts UI safe zones (`SAFE` in `src/theme.ts`).
