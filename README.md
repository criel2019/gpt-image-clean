# GPT Image Clean

Clean up noisy AI-generated illustration surfaces with the original **GPT Clean v4** raster filter. Optionally run a separate **generative Flatten** pass first to simplify environmental detail more aggressively.

## Example: a room background from an earlier workflow

This is an actual earlier room-background workflow. The original and Clean v4 images below are displayed at full width so the changes to the floor and furniture are easier to see. Open either image for its full resolution (1672 × 941).

### Original

![Original room background](examples/room-original.png)

### Original + Clean v4

![Room background after Clean v4](examples/room-clean-v4.png)

Clean v4 smooths small surface variations while keeping the room layout. See the [floor close-up comparing all three paths](examples/room-floor-comparison.png).

### Flatten + regeneration + Clean v4

![Room background after Flatten, regeneration, and Clean v4](examples/room-flatten-regenerated-clean-v4.png)

This historical result includes a generative regeneration step in addition to Flatten and Clean v4. Its much stronger visual change is **not** the effect of Clean v4 alone, and it should not be interpreted as a direct output of this repository's Flatten CLI. Generative steps can redraw objects and change the composition.


## Battlefield comparison

The same scene is shown as the original, Clean v4, generative Flatten, and Flatten followed by Clean v4. Flatten can redraw details and substantially change the style; those changes are separate from Clean v4's raster filtering.

![Battlefield: original, Clean v4, generative Flatten, and Flatten plus Clean v4](examples/battlefield-comparison.png)

## Install

Python 3 and a virtual environment are recommended. Install the local filter's dependencies in your own environment:

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS / Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

Use **opencv-contrib-python**, which includes `cv2.ximgproc`; the regular `opencv-python` package alone does not. Avoid installing both variants in the same environment. The first run compiles Numba kernels and can take longer.

## Clean v4: local raster filter

```sh
python gpt_clean_v4.py input.png clean.png
python gpt_clean_v4.py first.png second.png output_directory
python gpt_clean_v4.py input.png clean.png --length 22 --range 20 --lines 1.0
```

The filter performs edge-aware denoising and smoothing along local structures, then optionally restores fine lines. Larger `--length` increases smoothing along structure; `--range` controls color range for denoising; `--lines` controls fine-line restoration. The defaults above are the original v4 defaults. The tool is not a generative model and does not remove backgrounds.

The filter accepts 8-bit grayscale, RGB or RGBA raster images; PNG output is recommended. RGBA input retains its alpha channel unchanged in PNG output; RGB colors at transparent edges can still change. Test edge halos against the intended background. Keep an untouched original. Larger images require more memory.

## Optional Flatten: generative image editing

Flatten is a separate API call, not part of the deterministic filter. It needs an OpenAI API key and access to an image-editing model; API usage may incur charges. Install the optional dependency:

```sh
python -m pip install -r requirements-flatten.txt
# Set OPENAI_API_KEY in your environment, then:
python flatten.py input.png flattened.png --preserve "the red flag, shield, stone arch and camera framing"
python gpt_clean_v4.py flattened.png flattened-clean.png
```

On PowerShell, set the key for the current session with `$env:OPENAI_API_KEY = 'your-key'`. Never commit your key. `--model`, `--size` and `--quality` can be changed; see `python flatten.py --help`. The default model is `gpt-image-2.5-sunburst`. The service determines the generated image size; it may differ from the source. Generative editing can move, remove, add, or redraw details and does **not** guarantee exact alpha, identity, geometry, or composition. The v4 step preserves the flattened image's dimensions and PNG alpha, not the original's.

The Flatten prompt is included in [`flatten.py`](flatten.py) and can also be used with another image-editing interface. Name the actual scene elements that matter. The API endpoint sends the input image to the service; do not use private material unless you are comfortable doing so. See the [OpenAI image generation guide](https://developers.openai.com/api/docs/guides/image-generation) and [image edits reference](https://developers.openai.com/api/reference/python/resources/images/methods/edit) for model access, supported sizes and current behavior.

## License

Code and examples are provided under the [MIT License](LICENSE).
