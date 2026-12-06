---
name: flatten-noisy-image-backgrounds
description: Repair AI-generated or reference-edited raster images whose backgrounds remain mottled, sizzling, speckled, crawling, over-textured, or visually noisy after ordinary simplification. Use when users say a background is 얼룩덜룩, 지글지글, noisy, grainy, too detailed, or ask to flatten forest, ground, rock, wood, foliage, or environmental rendering while preserving composition, characters, poses, lighting, and story elements; especially for anime or storyboard batches and failed detail_level 1 cleanup attempts.
---

# Flatten Noisy Image Backgrounds

Remove high-frequency surface noise without deleting scene content or changing the story composition. Treat this as a reference-based image edit, not a fresh reinterpretation.

## Core distinction

Separate these two concepts:

- **Content density:** the trees, rocks, path, portal, campfire, characters, props, depth layers, and spatial relationships that must remain.
- **Surface detail density:** individual leaves, needles, twigs, bark cracks, pebble fields, stone pitting, moss flecks, stipple, grain, scattered highlights, and busy micro-shading that should be flattened.

Preserve content density. Reduce surface detail density aggressively.

Do not pair a cleanup request with phrases such as `highly detailed environment`, `rich material texture`, `preserve detailed textures`, or `dense environmental detail`. These phrases override simplification in practice. Preserve required objects by naming them explicitly instead.

## Workflow

### 1. Inspect at actual pixel scale

View the input at high or original detail. Identify where high-frequency noise remains:

- foliage or conifer needles
- bark or wood crack grids
- ground pebble fields
- rock mottling, pitting, or moss flecks
- granular ash or charcoal
- scattered light dots or edge shimmer
- fabric, fur, or flame micro-noise

Do not diagnose only from dimensions, similarity scores, or generation success metadata.

### 2. Choose the correct pass

Use a first-pass transformation only when character identity, style, or scene conversion is still needed. Use the original image as the edit target and label all style references by role.

Use a second-pass background cleanup when the characters and composition are already acceptable but the environment remains noisy. This is the preferred repair path for failed simplification:

1. Use the accepted current result as Image A.
2. Prefer Image A as the sole reference to avoid competing style/detail signals.
3. State that only rendering complexity may change.
4. Enumerate every composition invariant.
5. Apply the exact Level 1 clause.
6. Add material-specific flattening instructions.

### 3. Apply the exact Level 1 clause

Include this wording directly in every edit prompt:

> Apply detail_level 1: Clean Simplified. Preserve the original composition and subject identity, but strongly reduce tiny speckles, glitter-like dots, noisy micro-texture, excessive fine folds, and busy micro-shading. Organize light and shadow into broad, clean shapes. Keep only light texture and simplified detail while maintaining a polished illustration look.

`detail_level 1` is a prompt-controlled rendering instruction. Do not confuse it with an API or tool input-image `detail` field. Output quality and reference decoding detail do not replace this prompt clause.

### 4. Flatten the background explicitly

Require large, clean cel-shaded masses and only two or three broad value bands per depth layer.

Use concrete material rules:

- Trees and foliage: grouped silhouettes; no individual leaves, needles, or tiny twigs.
- Trunks: smooth graphic columns; no bark lines or repeated cracks.
- Ground: a few broad path and shadow shapes; no pebble field, granular soil, or dappled patches.
- Rocks: large smooth planes; no pitting, mottling, moss flecks, stipple, or scattered chips.
- Logs and charcoal: a few broad seams and planes; no dense crack grid or granular ash.
- Sky: smooth gradient with only a few simple clouds or story-required stars.
- Portal, sparks, and fire: retain only story-required glow shapes; remove random glitter and repeated hot pixels.

Read `references/prompt-templates.md` before composing a live edit prompt.

### 5. Preserve invariants

List the exact subjects, poses, camera, crop, prop locations, scale relationships, lighting direction, palette, and story action that must not change.

Use language such as:

`Change only rendering complexity. Preserve the exact composition, camera, framing, identities, poses, lighting, palette, props, and story action.`

Do not say only `keep everything the same`; enumerate important elements.

### 6. Validate one representative frame

For a large batch, first choose a frame with the worst combination of foliage, ground, rocks, and props. Generate one pilot and inspect it visually.

Pass the pilot only if:

- broad background shapes replace mottled texture
- individual foliage and ground noise are gone
- rocks and logs no longer show repeated micro-patterns
- characters and story elements remain intact
- the result is crisp rather than blurry or plastic

After a passing pilot, run the final requested batch with the same base rules and scene-specific invariants. When using a concurrent batch runner, include every final requested image in one launch wave.

### 7. Inspect every final image

Open every result at high or original detail. Check composition, character count, limb integrity, prop presence, background frequency, and story-required glow.

Do not call the task complete solely because generation returned success or dimensions matched.

If one frame remains noisy, edit that result again as the sole target and strengthen only the failed material rule. Do not restart all creative styling unless identity or composition also failed.

## Batch and output rules

- Keep originals unchanged.
- Save cleanup results in a new versioned folder.
- Use exact requested dimensions.
- Save the final prompt set or request JSON and generation manifest when the execution path provides them.
- For environment-only frames, explicitly forbid characters and do not add character style references.
- For character frames, preserve the already accepted character rendering and simplify only environmental and material surfaces.

## Failure patterns to avoid

- Adding `detail_level 1` while also requesting rich or highly detailed scenery.
- Regenerating from the noisy original with several competing references when only the background needs repair.
- Using generic phrases such as `cleaner background` without naming the unwanted textures.
- Removing trees, rocks, or props instead of simplifying their surfaces.
- Blurring the whole image as a substitute for clean shape organization.
- Trusting file size, SSIM, or API validation instead of viewing the output.

