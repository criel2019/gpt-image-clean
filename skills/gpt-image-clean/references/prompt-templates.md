# Prompt templates

Use these templates after inspecting the actual image. Replace bracketed fields with scene-specific facts.

## Required Level 1 clause

Apply detail_level 1: Clean Simplified. Preserve the original composition and subject identity, but strongly reduce tiny speckles, glitter-like dots, noisy micro-texture, excessive fine folds, and busy micro-shading. Organize light and shadow into broad, clean shapes. Keep only light texture and simplified detail while maintaining a polished illustration look.

## Second-pass background cleanup

```text
Image A is the current generated image and the sole edit target.

Preserve the exact [camera and framing], [characters and poses], [required props and locations], [scale relationships], [lighting direction], [color palette], and [story action]. Change only rendering complexity.

Apply detail_level 1: Clean Simplified. Preserve the original composition and subject identity, but strongly reduce tiny speckles, glitter-like dots, noisy micro-texture, excessive fine folds, and busy micro-shading. Organize light and shadow into broad, clean shapes. Keep only light texture and simplified detail while maintaining a polished illustration look.

Flatten the environment into large clean cel-shaded silhouette masses with only two or three broad value bands per depth layer. Group tree canopies into simple shapes; no individual leaves, needles, or tiny twigs. Use smooth graphic trunks without bark lines. Replace ground pebbles and dappled patches with a few broad path shapes. Render boulders, [portal rocks], [campfire stones], and [logs] with large simple planes and very few intentional lines; no pitting, moss flecks, mottling, stipple, or repeated cracks. Use a smooth sky gradient with only a few simple clouds or story-required stars.

Keep [accepted characters] clean and unchanged. Retain only story-required [portal glow, spark, flame rim, lantern glow]. The finished image must look like clean anime production cel art, not a detailed digital painting.

No texture brush, grain, dot shading, edge shimmer, random highlights, or high-frequency contrast. Do not zoom, crop, remove story elements, add objects, or alter the scene.
```

## Environment-only charcoal or campfire frame

```text
Image A is the exact edit target. Preserve the camera, crop, log placement, stone ring, lighting, palette, smoke, and the single story-required ember or spark. Keep zero characters, zero portal, and no active flame unless visible in Image A.

[Insert the required Level 1 clause.]

Replace dense log crack grids with a few broad charcoal planes and minimal seams. Turn ash and rubble into a small number of grouped shapes. Render stones with two or three smooth value planes. Remove granular particles, pitting, mottling, stipple, repeated chips, and tiny highlights. Keep the ember or spark as the only delicate bright detail.
```

## Negative list

```text
mottled background, sizzling texture, crawling texture, high-frequency detail, speckling, stippling, granular shading, dappled noise, individual leaves, individual needles, tiny twigs, bark cracks, moss flecks, pebble fields, stone pitting, repeated tiny highlights, glitter, film grain, painterly grit, photorealistic texture, busy micro-shading, sharpened texture, edge shimmer, extra characters, altered pose, altered framing, tighter crop, missing story elements, text, logo, watermark
```

## Pilot selection

Choose a representative frame containing as many of these as possible:

- foreground ground texture
- several forest depth layers
- large rocks or portal slabs
- campfire stones and logs
- at least one accepted character that must remain unchanged

Inspect the pilot at actual pixel scale before launching the final batch.

## Scene-specific override examples

- Farewell portal: preserve the raised hands, portal placement, lantern crop, dead campfire, and relative character scale.
- Hug: preserve the exact embrace, closed eyes, hand placement, bandage, and nearby campfire.
- Portrait: preserve the face, expression, gaze, hand gesture, crop, and costume; simplify only the forest, rocks, path, and campfire.
- First ember: preserve one ember line and one smoke curl; forbid characters, silhouettes, portal, and flame.
- Last spark: preserve the single spark and intentionally faint distant silhouettes; keep the spark as the only bright orange point.

