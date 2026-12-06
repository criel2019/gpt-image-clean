"""Optional generative flatten pass using the OpenAI Images edits API."""
import argparse
import base64
import os
from pathlib import Path

PROMPT = """Image A is the sole edit target. Change only rendering complexity.
Preserve the composition, camera, framing, subjects and poses, object positions,
scale relationships, lighting direction, color palette and story action.
Apply detail_level 1: Clean Simplified. Preserve the original composition and
subject identity, but strongly reduce tiny speckles, glitter-like dots, noisy
micro-texture, excessive fine folds, and busy micro-shading. Organize light and
shadow into broad, clean shapes. Keep only light texture and simplified detail
while maintaining a polished illustration look. Group foliage into large shapes;
simplify bark, stone and wood into broad planes with few intentional lines.
Replace dense ground pebbles with grouped shapes while retaining important
objects and silhouettes. Avoid grain, stippling, tiny random highlights, adding
or removing story objects, altered framing, text, and overall blur.
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='input PNG, JPEG, or WebP')
    parser.add_argument('output', type=Path, help='new output PNG path')
    parser.add_argument('--preserve', default='', help='scene-specific invariants, e.g. positions of important props')
    parser.add_argument('--model', default='gpt-image-2.5-sunburst', help='image editing model (default: gpt-image-2.5-sunburst)')
    parser.add_argument('--size', default='auto', choices=['auto', '1024x1024', '1536x1024', '1024x1536'])
    parser.add_argument('--quality', default='high', choices=['low', 'medium', 'high', 'auto'])
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error('input and output must be different files')
    if args.output.exists():
        parser.error('output already exists; choose a new path')
    if args.output.suffix.lower() != '.png':
        parser.error('output must have a .png extension')
    if not args.input.is_file():
        parser.error('input file does not exist')
    if not os.environ.get('OPENAI_API_KEY'):
        parser.error('set OPENAI_API_KEY before running the generative flatten pass')
    try:
        from openai import OpenAI
    except ImportError:
        parser.error('install the optional openai package to use flatten')
    prompt = PROMPT + ('\nAlso preserve: ' + args.preserve if args.preserve else '')
    with args.input.open('rb') as source:
        response = OpenAI().images.edit(model=args.model, image=source, prompt=prompt,
                                        size=args.size, quality=args.quality, output_format='png')
    if not response.data or not response.data[0].b64_json:
        raise RuntimeError('the image API did not return image data')
    data = base64.b64decode(response.data[0].b64_json, validate=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('xb') as destination:
        destination.write(data)
    print(f'{args.input} -> {args.output}')


if __name__ == '__main__':
    main()
