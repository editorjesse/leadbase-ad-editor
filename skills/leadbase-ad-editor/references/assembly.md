# Local assembly

Keep an editable project per style under the recording’s Working Files. Resolve timing from the shared speech cuts and caption data. Account for orientation and source frame rate before compositing. The default canvas is 1080×1920. Keep critical information in the middle 1080×1080 and verify real output with FFprobe.

For style 4 start from the shared camera edit. Put trimmed, muted live-action clips above it and static captions above both. Use fixed crops per insert. For the [synchronized stack](b-roll.md#frame-a-wide-shot), repeat one decoded frame in three rows or align three muted video layers to the same source and timeline range. Keep the cleaned speech as the only audio track. Skip illustration and matting work for this style.

## Tesseract

Reuse an installed Tesseract video skill and CLI 0.1.0 if available. Check `tsrct --version` on PATH or under `~/Library/Application Support/Tesseract/bin` on macOS or `%LOCALAPPDATA%\Tesseract\bin` on Windows. The executable is tsrct.cmd on Windows.

If the technical guide is missing, obtain the publisher’s [plugin archive](https://github.com/mirage-hq/tesseract/releases/download/v0.1.0/tesseract.zip) using normal permissions. Verify SHA-256 `4bb50ed3064c6e4b944142998f6524d95a158fe98f96622ef2fca412851e2efc` before extracting to a new shared Tools subfolder. Refer to the publisher’s TERMS.md and tesseract/skills/tesseract-video/SKILL.md. Follow its references/installation.md to verify platform, download and checksum the matched CLI if needed. Respect system security prompts and third-party licensing. Do not install unrelated plugins. Use the technical guide only for execution. The Leadbase instructions govern format, workflow, delivery, permissions and cleanup.

Use project create, media and font import, inspect, schema --document, checkout and commit with the flags reported by the installed CLI. Use native layers and groups in one composition. Distinguish document seconds from layer milliseconds. Reopen the saved project and inspect actual frames and audio before handoff. Do not infer encoded dimensions from the canvas.

## Local fallback

If the renderer is unavailable or cannot produce the target resolution, use Remotion for editable composition and FFmpeg for encoding. Save scene source, the edit map, media paths and reproducible commands with each recording. Align the voice once, composite camera or matte, illustration, then captions. Preserve sample-accurate voice continuity under cutaways. Render at native output resolution and mux the matching AAC audio with H.264 video. Confirm exact speech endpoints and frame rate. Never bake in a lower-resolution preview or substitute a static image for a moving matte.
