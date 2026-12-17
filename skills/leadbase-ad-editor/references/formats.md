# Visual direction for all four styles

All styles use the same cleaned recorded message and brand profile. Use these constraints while designing. Derive placement, composition and timing from the current action and speech.

## Shared portrait framing and square safety

Output 1080×1920 unless the member requests another delivery size. Its centered square is **x=0–1080, y=420–1500**. Keep faces, important gestures, captions, illustration labels, headline values, qualifiers, and CTA inside that square with interior margin; aim for x=64–1016 and y=484–1436. Background footage/decoration fills the whole portrait canvas. A square-safe composition does not mean placing a landscape/square footage rectangle in a tall colored canvas.

For camera footage in styles 2–4, use **uniform cover scaling and cropping**, never independent width/height stretching. Initial scale is `max(outputWidth/sourceWidth, outputHeight/sourceHeight)`. Use source display dimensions after orientation and sample-aspect-ratio normalization, not encoded dimensions alone. Crop around the actual speaker and adjust by shot/head movement. A larger face is acceptable; a clipped face or distorted person is not. Keep eyes, mouth, and essential head detail within the square, leave caption clearance, and verify opening, middle, end, cuts, and head-motion extremes. Avoid jumpy tracking. If an extreme close-up cannot meet both full-frame and face-safe constraints, explain that specific conflict rather than silently letterboxing or stretching.

The bundled `scripts/media_layout.py` computes an initial proportional cover/crop plan, optionally constrained by a measured source face rectangle. It does not detect or track people. Use normalized, upright source pixels; inspect actual frames after applying the transform. A helper's feasible bounds are not visual verification.

Inspect the face across light changes and edits in all styles. Compare adjacent frames in motion. Smooth distracting exposure or colour shifts locally when useful, preserving natural skin tone and detail. Avoid chasing every frame or promising detail lost to clipping. Recheck the cutout against light and dark fields.

Check an actual centered square crop of representative rendered frames internally. No square-preview interface or extra square MP4 is required. Export a separate square video only if asked.

## Phone-size composition in every brand

Choose typography, illustration shapes, textures, and light/dark treatments from the member's brand. The same principles must work for a white, blue, black, green, or other appropriate palette.

Design the main illustration to occupy the available centered-square interior confidently. Enlarge the meaningful object and relationship, simplify secondary details, and use fewer readable labels instead of a small diagram surrounded by empty space. A product/document cover shown as evidence must be large enough to understand; if its fine print is not part of the message, treat it as texture and show the essential meaning in a readable headline. An arrow and two tiny labels alone rarely explain a substantial idea. Use the outer portrait area for atmosphere and decoration without moving essential information outside square safety.

Judge actual output at about **360×640**, before consulting any example ad. Use a matched example only for an unresolved format question after the design review. Before a full pass, check the opening and each distinct scene's main state, including its largest presenter position. Can the viewer immediately identify the main object, read the caption and essential labels, and follow the relationship without zooming? If not, enlarge, simplify, or sequence the elements; do not solve crowding by shrinking everything. Inspect representative motion too, since a legible still can still pass too quickly. This is an internal check, not a member approval step or another required export.

## Compact, phone-readable captions in every style

- One line per caption, broken into short natural phrases, typically 2–6 words. Preserve all spoken words and useful sentence/list boundaries; do not abbreviate the transcript to force fit.
- Start around **50 px at 1080-wide output** (often 48–56 px depending on the typeface), in a readable medium/semibold weight. Inspect glyph height at phone size with the intended font. This is a starting point, not a rigid font-size target: captions should be comfortably readable rather than visually tiny or dominant. Scale proportionally for another canvas. The current direction supersedes older smaller caption defaults in saved profiles unless the member explicitly prefers them; preserve their font/color choices.
- Default to white text on a closely fitted opaque black box, approximately 14 px horizontal / 7 px vertical padding with a modest radius. Use supplied branding when requested. Avoid a fixed full-width slab or tall empty box.
- Keep line width below roughly 82% of the square's width and choose natural breaks before shrinking the font. Measure the actual chosen font and inspect rendered glyphs; a character count is only a first pass.
- Place captions in a stable zone inside the square, usually near y=1280–1360, adapted to face/graphics. Move the scene or presenter footprint when necessary. Do not cover the mouth, eyes, diagram values, CTA, or disclaimers. Keep the whole box inside the safe margins.
- Time phrases to their recorded words. Read adjacent captions aloud. Keep a noun with its modifiers and a qualification with its claim when they fit. Merge fleeting fragments or shift the break to the nearest natural pause. Recheck width and sync. No karaoke word animation or caption sound effects by default. Preserve explicit caption corrections across revisions.

## 1 — Animation-led story with presenter cutout

### Scene design

Each meaningful spoken point gets a visual scene or a purposeful development of a related scene. Separate scenes should explain different ideas, not mechanically follow every sentence or speech cut. The graphics should **explain the argument**: compare alternatives, show a process, reveal a consequence, build a checklist, demonstrate a change, or resolve a question. A label/icon merely appearing beside the presenter is not enough when the point needs a visual explanation. Reusable styling is useful; a single fixed arrangement throughout is not.

Plan each scene's entry, build, readable hold, and transition from the actual edited speech. Introduce values and relationships as they are explained rather than placing every element at the start. Let a related idea build within a scene; avoid a new unrelated composition for every caption. Calm holds are useful when the viewer is reading. A new scene must have time for its entry, explanation, and readable hold. If it would flash past or the preceding visual still explains the point, extend/develop the preceding scene across the edit instead. Do not fragment the story just to increase scene count; use smooth, purposeful builds and strong focal elements within each distinct scene. Decorative loops may support the environment but cannot substitute for scene progression.

Give major scene beats purposeful background variation within the member's visual identity: for example, a change of tonal field, pattern scale, texture, geometric motif, or restrained light/dark treatment. Choose a few coherent treatments and transition with the idea, not with every caption. Keep contrast clear and motion subordinate to the main illustration. A deliberately minimal brand can use subtle tonal or structural variation; do not impose a busy pattern, the reference's color palette, or a stock motif on every business. Avoid decoration stranded only at the outer edges while the central composition feels underdeveloped.

### Presenter choreography

The animation is the visual anchor; the presenter is a supporting on-screen guide. Give each scene a deliberate presenter position and scale: smaller when evidence needs room, left/right to balance a diagram, and larger when direct emphasis matters. Do not keep the presenter uniformly small just to keep every graphic fully exposed. A larger cutout may overlap nonessential illustration edges or decorative elements, giving the scene depth; keep essential labels, evidence, relationships, and captions unobscured at the moments they must be understood. Reposition or scale within a scene when it helps hand attention to a developing illustration. Use clean transitions with the scene change or a short smooth movement; do not slide the presenter around without a reason. Preserve the person throughout the composition and keep the face and essential gestures square-safe at movement extremes. Reserve space for critical text and relationships rather than separating presenter and illustration into permanently small, isolated regions. Use layering and sequencing to keep both readable.

### Cutout quality

Use a verified local moving-person matting method. A real chroma background may be keyed; an ordinary room cannot be removed by color key alone. Test hair, hat, hands, face, movement, and edge stability over contrasting backgrounds on a short sample before processing the whole clip. Also inspect torso and microphone boundaries for missing patches, retained background, halos, flicker, and accidental rectangular cutoffs; compare with the actual source so real foreground objects are not mistaken for background. Check again against each scene's actual background in the encoded result. Preserve source aspect ratio when scaling the cutout. Matting and alpha import must work in the actual export, not only a preview.

Reuse a working installed method. If new tooling is needed, prefer a documented local video-matting method that shares the existing runtime when practical; inspect model/software licensing and available weights before installing. The official [Robust Video Matting project](https://github.com/PeterL1n/RobustVideoMatting) is one option to evaluate, not a claim of bundled or tested availability. Frame-independent background removal can flicker; it needs temporal quality review. Do not download several competing model stacks speculatively. If a short matte cannot meet quality/capability requirements after bounded repair, return styles 2–4 and explain the specific style-1 blocker without silently substituting another format.

## 2 — Talking head with illustrative cutaways

Watch the cleaned camera edit first. Mark strong expressions, direct promises and reassurance, plus joins, glare and awkward resets. Favour the speaker for trust and the offer when the take supports it. Use animation for a mechanism, comparison or consequence that is clearer to see. Where either choice works, cover rough footage and protect strong performances. A brand close can reinforce the actual next action and any important condition.

Use full-frame, naturally reframed camera footage between **full-screen** animated scenes. Preserve continuous spoken audio. Show a complete change and a readable result before returning to the speaker.

When returning to the camera, aim for **at least about three seconds**, or a complete coherent thought when that needs longer. This is a pacing target, not a rule to pad footage or cut speech: a naturally short final thought or a stronger expression-led boundary can justify less. Avoid repeated one-second camera flashes between animations. Let the viewer reconnect with the speaker before cutting away again.

Plan animated coverage against the actual speech edit map. Place a relevant full-screen cutaway across a restart/retake removal or awkward picture jump, retaining continuous cleaned voice underneath; enter before the jump and remain through a readable explanatory beat. Coverage conceals the visual join, not an unremoved audible restart. If the current illustration still supports the next words, hold it through the cut rather than inserting a very short new animation or camera shot. In style 3, which has no cutaways, choose the cleanest natural cut and reframing while preserving the same complete spoken message.

Reuse the illustration concept, data, assets, and animation logic from style 1 efficiently, but **recompose for style 2's presenter-free space**. Enlarge and reposition the focal objects, labels, and relationships to fill more of the safe area; remove the empty presenter reservation. Layout parameters in shared scene components are preferable to two unrelated implementations. Do not simply hide the cutout and keep the small style-1 layout, or enlarge a finished video until essential content gets cropped. Full-screen backgrounds still fill portrait; important information remains square-safe. Review both layouts separately at phone size.

Remove the recurring top-left business/brand label. Carry the identity through typography, palette, graphics, and purposeful offer/CTA scenes. Do not automatically place a logo on every scene.

For talking-head sections, follow the cover/crop rules above even with a landscape source. A subtle bottom fade in the member's brand color may integrate the picture and support the chosen caption placement. Keep it restrained; do not use large solid bands to avoid filling the frame. Animation scenes and captions share the centered-square requirements.

## 3 — Talking head with captions

Keep the original camera setting, cleanup cuts, full-frame proportional reframing, and compact captions. Apply the same landscape-to-portrait and square-safe face checks as style 2. This style has no presenter cutout or illustrative animation. Do not add complexity through gratuitous punch-ins, music, effects, or a separate review interface.


## 4 — Talking head with B-roll

Follow [live-action B-roll](b-roll.md). Use natural footage, hard cuts, the cleaned voice and static captions. For this style, use only filmed coverage for any alternate picture, including the ending.

## A clean ending shared across all four

Set the shared cleaned-speech endpoint by reviewing the final 2–3 seconds with sound and picture. Preserve the last word's full consonants/decay and any meaningful expression, then stop at a natural engaged moment before a post-take look-away, reset, reach for the camera, or disposable silence. A transcript endpoint or silence detector alone cannot choose that picture boundary. If disengagement overlaps actual speech, preserve the speech and use an appropriate existing illustration/alternate picture when available rather than cutting the word short.

Do not add an arbitrary tail, freeze, fade, musical decay, or new end-card duration to pad the export. Let the final caption and source-backed graphic arrive early enough to be read while the final phrase is spoken. When the member explicitly requests a held end card, provide useful reading time deliberately. Reuse the verified endpoint across all four styles and check each encoded ending; the last caption, animation, or sound effect must not silently extend it. Include this check when delivering style 3 early.
