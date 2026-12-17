# Openverse sound effects

Whenever an edit needs sound effects, **search Openverse to find the best suitable options**. Use [Openverse's API](https://api.openverse.org/v1/) or its public search interface; do not make an unrelated sound-generation service or another stock library the default. Follow the existing [sound principles](../../video-editing-principles/references/sound.md) for cue purpose, synchronization, and mixing.

## Search and choose

Use `GET https://api.openverse.org/v1/audio/` with a concise `q` describing the sound, such as “soft whoosh,” “gentle paper flip,” or “subtle click.” Search for the actual action and the desired texture. Use a small result shortlist, audition the candidates, and reuse a coherent palette across the animated styles. Relevance ranking, a title, or a waveform does not prove a sound fits the scene.

For a first pass, prefer public-domain/CC0 candidates, for example:

```text
GET https://api.openverse.org/v1/audio/?q=soft%20whoosh&license=cc0,pdm&page_size=5
```

Check the current API documentation when changing filters. Anonymous access is available subject to limits; use existing authorized credentials only when available. Cache searches and downloads, respect rate limits/Retry-After, and avoid repeated broad queries or bulk downloads. No account registration is a member setup requirement. If the API is unavailable, try Openverse's public website. If neither works, continue the video without added effects and briefly identify the limitation; optional sound sourcing must not block any export.

Openverse indexes files hosted elsewhere. Inspect the actual result and publisher landing page, verify that the downloadable file is the intended sound, and confirm its stated license before use. Never assume every result is cleared for a paid ad. Prefer verified CC0/public-domain sounds to keep delivery simple; skip noncommercial, no-derivatives, unclear, or incompatible terms for this advertising workflow. If a different license needs attribution or other obligations, use it only when those requirements can actually accompany the ad; a credits file left on the member's computer does not by itself establish compliance after upload. Choose another suitable sound when those requirements cannot be met. See the official [CC0](https://creativecommons.org/publicdomain/zero/1.0/) and [CC BY](https://creativecommons.org/licenses/by/4.0/) explanations when applicable.

## Tasteful use

- Audition a material sound for a meaningful physical action, such as a sheet tearing or a part seating. Compare with silence under dialogue. Drop repeated transition whooshes and any cue that competes with the voice or suggests an unsupported outcome.
- Use a cue only where it improves the scene. Do not add a sound to every caption, icon, cut, or sentence. Style 3 normally stays voice-led and needs no effects merely to match the animated styles.
- Match the audible action/peak to the visual beat. Trim excess silence, tame harsh transients, and use short fades so files do not click or end abruptly.
- Keep speech clearly in front. Audition the combined mix at normal and low volume, and check that consonants and quiet words remain intelligible. Adjust per sound rather than applying one gain to every asset; follow the shared encoded-output loudness/peak checks.
- Avoid cartoonish, dramatic, repetitive, or unrelated effects unless specifically requested. Synthetic accents must not suggest a real product made a sound it did not make. Do not add music as an automatic consequence of this instruction.

## Files and revisions

Download selected audio into this recording's `Working Files/Audio/`. Use normal local media tools in either Codex desktop or Claude Code to inspect/decode it; a successful HTTP download can still be an HTML landing page. Keep cues separate from speech and animation clips so they can be changed without rebuilding good animation. Record source-in/out, edited-time anchor, gain, fades, and affected styles in the working cue manifest. A removed or retimed scene must remove or retime its cue too. Reuse shared timing when a cue serves the same action in styles 1/2; do not force it into style 3.

Keep a compact provenance record for each used sound in the retained `project.json`: title, creator, Openverse ID, publisher/source URL, license and license URL, retrieval date, required attribution, and any edits. Preserve any needed credits alongside the final exports, and ensure required attribution can accompany publication. These small records survive ordinary working-file cleanup. Local downloaded clips and cue/render intermediates remain disposable after explicit completion under the calling skill's cleanup policy.
