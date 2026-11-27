# HUMANITY — 90 s vertical motion film (1080×1920, 30 fps)

`humanity_90s_9x16.mp4` — fully procedural: every frame is a pure function of time
(Skia vector renderer + bloom/grain), with a synthesized score. Last frame == first frame, so it loops seamlessly.

Rebuild: `pip install skia-python numpy pillow` (+ ffmpeg), then
`python audio.py score.wav && OUT=/tmp/hum python render.py all`
and mux `video_silent.mp4` + `score.wav`.

Files: `engine.py` (camera/glow/text/post) · `scenes_a.py` (scenes 1–3) · `scenes_b.py` (scenes 4–7) · `render.py` (compositor, transitions, parallel render) · `audio.py` (score).
