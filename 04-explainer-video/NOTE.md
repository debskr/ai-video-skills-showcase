# MotionMaxxing Critique & Comparison Note (`04-explainer-video`)

Comparison of **Baseline** ([`output/explainer_video_showcase.mp4`](./output/explainer_video_showcase.mp4)) vs. **MotionMaxxing Edition** ([`output/explainer_video_motionmaxxing.mp4`](./output/explainer_video_motionmaxxing.mp4)) using the exact same Kokoro neural narration (`bm_george`, `57.22s`, `-14.1 LUFS`).

## What Changed Under `Tejashmakwana/motionmaxxing`

1. **Zero Overlap & Rule-of-Thirds 3D Staging (Fixes G1 / G4 / G5)**: In the baseline (`t = 6.5s`), `"$0 AI Video"` clipped into the obsidian monolith and 3 rounded UI pills sat next to the brass ring. MotionMaxxing deletes all kickers, UI pills, and boxed deck cards, repositions the Three.js sculpture cleanly onto a stone pedestal dais on the right two-thirds, and places monumental `"$0"` + `"Lit 3D cinema. Pure Three.js code."` cleanly in the open sunlit left margin.
2. **Material & Lighting Richness**: Added procedural stone/marble veining textures on the travertine floor and monoliths, brushed metallic brass torus + orbiting brass spheres, 2048px `PCFSoftShadowMap` shadows, golden-hour lighting shift in Act 5, and dynamic 24 fps film grain.
3. **Physical Motion Cuts (Zero Cross-Act Fades)**: Replaced opacity fades with a fibrous diagonal paper-tear wipe (3D Gallery → Vox newsprint), a circular cosmic iris dive (Vox → Kurzgesagt), a directional whip cut (Kurzgesagt → 3Blue1Brown), and a sunlit flash cut into the finale.
4. **90% Reduction in Frozen/Still Stretches**: Continuous macro camera pushes on Vox newsprint and 3Blue1Brown vector fields reduced `look.py` frozen stretches from **20.14s** (7 stretches in baseline) to **2.06s** (2 brief stretches in MotionMaxxing).

## Scripted Gate Audit (`motionmaxxing/scripts/look.py`)

| Metric / Gate | Baseline (`explainer_video_showcase.mp4`) | MotionMaxxing (`explainer_video_motionmaxxing.mp4`) |
|---|---|---|
| **G0 Render Exists** | `PASS` (57.22 s, -14.1 LUFS, -1.5 dBFS) | `PASS` (57.22 s, -14.1 LUFS, -1.5 dBFS) |
| **G2 No Empty Frame** | `PASS` (0 flat runs) | `PASS` (1 short iris dip ignored at 25.50s) |
| **G3 End Card Hold / Share** | `PASS` (1.04 s hold; final shot 14%) | `FAIL` (3.83 s low-delta camera drift at end; final shot 13% <= 25%) |
| **Still / Frozen Stretches** | 7 stretches totaling **20.14 s** | 2 brief stretches totaling **2.06 s** (**90% fewer dead frames**) |
| **G1 / G4 / G5 (Visual)** | Text clipped 3D monolith; 3 UI pills + boxed Vox/Manim cards | Zero overlap, zero UI pills/kickers, PBR veining, stone dais, physical cuts |
