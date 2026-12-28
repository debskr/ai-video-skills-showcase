# AI Video Skills Showcase

A curated, reproducible showcase of four open-source agentic video-creation skill repositories — plus a direct **Before vs. After** quality comparison applying **[Tejashmakwana/motionmaxxing](https://github.com/Tejashmakwana/motionmaxxing)** — all narrated with local **[Kokoro ONNX v1.0](https://github.com/thewh1teagle/kokoro-onnx)** neural TTS and mastered to broadcast **`-14 LUFS`** at `$0` API cost.

## Repository Structure

| Folder | Source Skill | Kokoro Voice | Rendered Examples |
|---|---|---|---|
| [`01-openmontage/`](./01-openmontage/) | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | `am_michael` | [`openmontage_showcase.mp4`](./01-openmontage/output/openmontage_showcase.mp4) · [`screenshot.png`](./01-openmontage/output/screenshot.png) |
| [`02-openmotion/`](./02-openmotion/) | [nexu-io/openmotion](https://github.com/nexu-io/openmotion) | `af_bella` | [`openmotion_showcase.mp4`](./02-openmotion/output/openmotion_showcase.mp4) · [`screenshot.png`](./02-openmotion/output/screenshot.png) |
| [`03-motion-skills/`](./03-motion-skills/) | [iart-ai/motion-skills](https://github.com/iart-ai/motion-skills) + [motionmaxxing](https://github.com/Tejashmakwana/motionmaxxing) | `bf_emma` | Baseline: [`motion_skills_showcase.mp4`](./03-motion-skills/output/motion_skills_showcase.mp4)<br>MotionMaxxing: [`motion_skills_motionmaxxing.mp4`](./03-motion-skills/output/motion_skills_motionmaxxing.mp4) ([`NOTE.md`](./03-motion-skills/NOTE.md)) |
| [`04-explainer-video/`](./04-explainer-video/) | [doorlessai/explainer-video](https://github.com/doorlessai/explainer-video) + [motionmaxxing](https://github.com/Tejashmakwana/motionmaxxing) | `bm_george` | Baseline: [`explainer_video_showcase.mp4`](./04-explainer-video/output/explainer_video_showcase.mp4)<br>MotionMaxxing: [`explainer_video_motionmaxxing.mp4`](./04-explainer-video/output/explainer_video_motionmaxxing.mp4) ([`NOTE.md`](./04-explainer-video/NOTE.md)) |
| [`shared/`](./shared/) | Shared Kokoro TTS, `-14 LUFS` audio master, deterministic Playwright + FFmpeg renderer | — | [`kokoro_voiceover.py`](./shared/kokoro_voiceover.py), [`audio_master.py`](./shared/audio_master.py), [`render_video.mjs`](./shared/render_video.mjs) |

## Production Pipeline

1. **Kokoro Neural Voiceover (`shared/kokoro_voiceover.py`)** — Generates 24 kHz neural narration per act, trims silence, aligns word-level cues, and exports `voiceover.wav`, `timeline.json`, and `captions.srt`.
2. **Broadcast Audio Mastering (`shared/audio_master.py`)** — Layers mood-matched procedural underscore + transition Foley, sidechain-ducks BGM during speech (`-10.5 dB`), and normalizes to `-14 LUFS` (`-1.5 dBTP`).
3. **Deterministic HD Rendering (`shared/render_video.mjs`)** — Drives each HTML/Canvas/Three.js composition via `window.__seek(t)` at 24 fps, pipes frames to FFmpeg (`H.264 + AAC +faststart`), and captures a lossless PNG hero screenshot.
4. **MotionMaxxing Gate Audits** — Both `03-motion-skills` and `04-explainer-video` include side-by-side `motionmaxxing` editions audited with `motionmaxxing/scripts/look.py` and documented in `NOTE.md`.
