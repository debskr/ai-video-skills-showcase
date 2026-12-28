# MotionMaxxing Critique & Comparison Note (`03-motion-skills`)

Comparison of **Baseline** ([`output/motion_skills_showcase.mp4`](./output/motion_skills_showcase.mp4)) vs. **MotionMaxxing Edition** ([`output/motion_skills_motionmaxxing.mp4`](./output/motion_skills_motionmaxxing.mp4)) using the exact same Kokoro neural narration (`bf_emma`, `39.53s`, `-14.2 LUFS`).

## What Changed Under `Tejashmakwana/motionmaxxing`

1. **Surface vs. Flat Swatch**: Replaced flat `#F6F2E9` fill with a pre-baked tactile cotton-rag paper plate, raking diagonal studio window light, contact shadows, and dynamic 24 fps organic film grain.
2. **Measured Pro Eases**: Swapped generic cubic easing for curves fitted to 53 human-made films from `motionmaxxing/runtime/motion.js` (`snapSettle = snapRamp(0.942, 0.118)`, `softLand = expoOut(3.41)`, `whip = powerOut(2.52)`, `popOver`, `accelExit`, `crashOut`).
3. **Zero Kickers, Zero Deck Cards, Zero Cross-Act Fades**: Removed tracked-caps kickers (`MOTION ART DIRECTION...`, `PACK 01`) and the 4-card deck layout. Replaced fade transitions with motion-cut physical handoffs (carrier bar → staircase → whip bar race → live plotted `snapRamp` curve with moving companion block).
4. **Oversize Arrival & Speech-Rhythm Kinetic Type**: Hero `56` lands from `2.75x` oversize with subtle directional smear; words unmask cleanly ahead of Kokoro speech cues.
5. **Camera Magnification**: Dynamic camera push tracks the rising red apex of the acceleration staircase and leans into the spring-weighted rank overtake.

## Scripted Gate Audit (`motionmaxxing/scripts/look.py`)

| Metric / Gate | Baseline (`motion_skills_showcase.mp4`) | MotionMaxxing (`motion_skills_motionmaxxing.mp4`) |
|---|---|---|
| **G0 Render Exists** | `PASS` (39.53 s, -14.2 LUFS, -1.2 dBFS) | `PASS` (39.53 s, -14.2 LUFS, -1.2 dBFS) |
| **G2 No Empty Frame** | `PASS` (1 short dip ignored at 0.00s) | `PASS` (0 dips) |
| **G3 End Card Hold** | `FAIL` (3.29 s > 1.40 s) | `FAIL` (3.12 s > 1.40 s — light-ground minimal resolve has low pixel delta; next pass would add a crisp contrast cut before the 1.2s resolve) |
| **Mean Luma Motion** | `0.3 / 255` | `0.9 / 255` (**3x livelier**) |
| **G1 / G4 / G5 (Visual)** | Clean warm paper, but uses tracked-caps kickers & 4-card deck | Zero kickers, zero boxed cards, tactile sunlit surface, one clear hero per frame |
