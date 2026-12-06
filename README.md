# GPT Image Clean

Clean up noisy AI-generated illustration surfaces with the **GPT Image Clean** raster filter. Optionally run a separate **generative Flatten** pass first to simplify environmental detail more aggressively.

## Example: a room background from an earlier workflow

This is an actual earlier room-background workflow. The original and Clean images below are displayed at full width so the changes to the floor and furniture are easier to see. Open either image for its full resolution (1672 × 941).

### Original

![Original room background](examples/room-original.png)

### Original + Clean

![Room background after Clean](examples/room-clean.png)

Clean smooths small surface variations while keeping the room layout.

### Flatten + regeneration + Clean

![Room background after Flatten, regeneration, and Clean](examples/room-flatten-regenerated-clean.png)

This historical result includes a generative regeneration step in addition to Flatten and Clean. Its much stronger visual change is **not** the effect of Clean alone, and it should not be interpreted as a direct output of this repository's Flatten CLI. Generative steps can redraw objects and change the composition.

## Battlefield comparison

The same scene is shown as the original, Clean, generative Flatten, and Flatten followed by Clean. Flatten can redraw details and substantially change the style; those changes are separate from Clean's raster filtering.

<table>
<tr><th>Original</th><th>Clean</th><th>Flatten (generative)</th><th>Flatten + Clean</th></tr>
<tr>
<td><img src="examples/battlefield-original.png" alt="Original battlefield"></td>
<td><img src="examples/battlefield-clean.png" alt="Battlefield after Clean"></td>
<td><img src="examples/battlefield-flatten.png" alt="Battlefield after generative Flatten"></td>
<td><img src="examples/battlefield-flatten-clean.png" alt="Battlefield after Flatten and Clean"></td>
</tr>
</table>

## Use with an agent

Install [`skills/gpt-image-clean`](skills/gpt-image-clean) as an agent skill. For Codex, copy that directory into `~/.codex/skills/gpt-image-clean`, then start a new session so it can discover the skill. Other agents use their own skill installation locations and may not support the same tools.

Ask the agent to clean an image, flatten it, or flatten it and then clean it. You can also invoke `$gpt-image-clean` explicitly. The agent inspects the image, uses the included local filter for cleanup, and uses its **built-in image editing tool** when Flatten is requested. The built-in editing tool must actually be available in the agent environment; the repository cannot add it. No separate API key is required by this workflow. If the tool is unavailable, the agent will report that it cannot perform Flatten.

The Flatten workflow was developed with reference to [octopus7/ChatGPT-Images-2](https://github.com/octopus7/ChatGPT-Images-2).

Flatten is generative: it can redraw details or change the composition. The agent keeps the original, saves the flattened intermediate separately, and checks the result. When both steps are requested, it applies the local filter to the flattened intermediate.

## Use the local filter directly

Python 3 with `numpy`, `numba`, and `opencv-contrib-python` (including `cv2.ximgproc`) is required. In an environment with those dependencies already available:

```sh
python gpt_image_clean.py input.png clean.png
python gpt_image_clean.py first.png second.png output_directory
python gpt_image_clean.py input.png clean.png --length 22 --range 20 --lines 1.0
```

The filter performs edge-aware denoising and smoothing along local structures, then optionally restores fine lines. The defaults are `--length 22`, `--range 20`, and `--lines 1.0`. It is not a generative model and does not remove backgrounds. The first run includes Numba compilation.

PNG input can have an alpha channel, which the filter copies unchanged. RGB colors at transparent edges can still change. Keep the original and inspect the result, particularly around transparent edges.

For manual installation in a new environment, `pip install -r requirements.txt` installs the required packages. An agent should check the existing environment and must not install or upgrade dependencies without the user's authorization.

## License

Code and examples are provided under the [MIT License](LICENSE).
