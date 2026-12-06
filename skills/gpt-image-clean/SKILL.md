---
name: gpt-image-clean
description: Clean AI-generated image surfaces and optionally flatten noisy backgrounds with a built-in image editing tool. Use for GPT Image Clean, surface cleanup, or flattening followed by cleanup.
---

# GPT Image Clean

Use the bundled `scripts/gpt_image_clean.py`. It uses edge-aware filtering and structure-aligned smoothing with optional line restoration. It is a raster filter, not an image-generation or background-removal tool.

## Workflow

1. Inspect the source visually, keep it unchanged, and select a separate output path.
2. Check the existing Python environment has `numpy`, `numba`, and `cv2.ximgproc` from `opencv-contrib-python`. Do not install or upgrade dependencies without the user's authorization.
3. Run `python <skill-dir>/scripts/gpt_image_clean.py <input.png> <output.png>`. For multiple inputs: `python <skill-dir>/scripts/gpt_image_clean.py <input1.png> <input2.png> <output-directory>`; the directory receives names ending in `_clean.png`.
4. Defaults: `--length 22` (smoothing along structure), `--range 20` (denoising color range), `--lines 1.0` (line restoration). Adjust only when visual evidence warrants it; compare at actual size for softened intentional detail and boundary artifacts.
5. The script copies the input PNG alpha channel unchanged; verify dimensions and alpha against the input for transparent assets and inspect the rendered result. It does not guarantee that RGB at transparent edges is free of halos.

## Flatten and combined workflow

The Flatten workflow was developed with reference to [octopus7/ChatGPT-Images-2](https://github.com/octopus7/ChatGPT-Images-2).

When the user asks for Flatten alone or Flatten followed by cleanup, read and follow `references/flatten-noisy-image-backgrounds.md` and `references/prompt-templates.md`. Use the agent's available built-in image editing tool with the source image as the edit target. Follow the tool's own instructions for supplying local images and saving the result. Do not require a separate API key or switch to an API-based fallback. If no built-in image editing tool is available, explain that Flatten cannot be performed in this environment; do not imply it ran.

1. Inspect the input, then perform the reference-based image edit with the exact required detail-level clause. Preserve subject, pose, composition, and transparency. For isolated character sprites, adapt surface simplification to the character only at the user's explicit request, preserve the design, and note any AI-edit drift.
2. Keep the untouched original and save the flattened intermediate separately. Inspect the intermediate for composition and subject changes.
3. If cleanup was also requested, run the bundled `scripts/gpt_image_clean.py` on the flattened intermediate, not on the original.
4. Inspect the final output and confirm its dimensions and alpha channel match its flattened input. Present original, intermediate, and final as separate files when useful. Do not promise pixel-perfect geometry across the generative flatten pass.

