"""Animate two calls from examples/users.py with Pillow and FFmpeg."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

SIZE = (1280, 720)
FPS = 30
SECONDS = 12
SECOND_CALL = 7
INK, PAPER, WHITE = '#12243d', '#f2f5fa', '#ffffff'
BLUE, GOLD, MUTED = '#174fb6', '#ffcd51', '#54657c'
CENTERS = (194, 640, 1086)


def read_example():
    example = Path(__file__).resolve().parents[1] / 'examples' / 'users.py'
    calls = json.loads(subprocess.check_output([sys.executable, str(example)], text=True))
    # The illustration assumes this path. Stop if a change invalidates the story.
    if ([c['cache'] for c in calls] != ['miss', 'hit'] or
            [c['total_selects'] for c in calls] != [1, 1] or
            any(c['call'] != 'get_user(42)' or c['result'] != 'Ada' for c in calls)):
        raise ValueError('The example changed. Update the animation and captions.')
    return calls


def timing():
    return {
        'chapters': [[0, 'Cache miss'], [SECOND_CALL, 'Cache hit']],
        'captions': [
            [0.1, 2.4, 'The cache has no entry for user 42.'],
            [2.5, 4.4, 'The function queries SQLite.'],
            [4.5, 6.9, 'The cache stores the result, Ada.'],
            [7.1, 9.3, 'The same call finds a cached result.'],
            [9.4, 11.9, 'Both calls return Ada. SQLite ran one SELECT.'],
        ],
    }


def node(draw, x, kind, value, active, fonts):
    text, large = fonts
    fill, fg = (BLUE, WHITE) if active else (WHITE, INK)
    draw.rounded_rectangle((x-130, 209, x+130, 441), 24, fill, None if active else '#b6c4d7', 3)
    if kind == 'Caller':
        draw.rounded_rectangle((x-42, 244, x+42, 304), 8, outline=fg, width=5)
        draw.line([(x-26, 260), (x-12, 273), (x-26, 286)], fg, 5)
        draw.line((x-4, 286, x+23, 286), fg, 5)
    elif kind == 'get_user':
        for k in (16, 8, 0):
            draw.rounded_rectangle((x-41+k, 239+k, x+25+k, 287+k), 6, fill, fg, 4)
        draw.line((x-28, 262, x+11, 262), fg, 4)
    else:
        draw.ellipse((x-38, 276, x+38, 304), fill, fg, 4)
        draw.rectangle((x-38, 253, x+38, 290), fill)
        for dx in (-36, 36):
            draw.line((x+dx, 251, x+dx, 291), fg, 4)
        draw.arc((x-38, 257, x+38, 284), 0, 180, fg, 4)
        draw.ellipse((x-38, 238, x+38, 266), fill, fg, 4)
    draw.text((x, 347), kind, fg, large, anchor='mm')
    draw.text((x, 400), value, fg if active else MUTED, text, anchor='mm')


def transfer(draw, left, right, progress, label, font):
    direction = 1 if right > left else -1
    start, end = left + 137*direction, right - 137*direction
    draw.line((start, 325, end, 325), BLUE, 5)
    draw.polygon([(end, 325), (end-16*direction, 314), (end-16*direction, 336)], BLUE)
    draw.text(((left+right)/2, 277), label, INK, font, anchor='mm')
    # Smoothstep gives the moving marker a short acceleration and stop.
    x = start + (end-start) * progress**2 * (3-2*progress)
    draw.ellipse((x-13, 312, x+13, 338), GOLD, INK, 3)


def frame(t, calls, fonts):
    text, large = fonts
    image = Image.new('RGB', SIZE, PAPER)
    draw = ImageDraw.Draw(image)
    second = t >= SECOND_CALL
    call = calls[int(second)]
    local = t - SECOND_CALL if second else t
    count = call['total_selects'] if t >= 3.2 else 0
    draw.rounded_rectangle((64, 58, 230, 119), 12, INK)
    draw.text((147, 88), 'Call 2' if second else 'Call 1', WHITE, large, anchor='mm')
    draw.text((259, 88), call['call'], INK, large, anchor='lm')
    draw.text((1119, 88), 'Total SELECTs', INK, text, anchor='rm')
    draw.rounded_rectangle((1140, 54, 1216, 124), 12, GOLD)
    draw.text((1178, 89), str(count), INK, large, anchor='mm')
    for start, end, left in [(0, SECOND_CALL, 64), (SECOND_CALL, SECONDS, 650)]:
        draw.rectangle((left, 153, left+566, 160), '#cdd6e4')
        if t >= start:
            draw.rectangle((left, 153, left + 566*min(1, (t-start)/(end-start)), 160), BLUE)

    caller, cache, db = CENTERS
    name = call['result']
    returned = local >= (3 if second else 5.9)
    if second:
        message = ('The second call finds Ada in the cache.' if not returned
                   else 'Both calls return Ada. SQLite ran one SELECT.')
    elif t < 2.5:
        message = 'No cached result for user 42.'
    elif t < 4.5:
        message = 'The function reads user 42 from SQLite.'
    else:
        message = 'The cache saves Ada for the next call.'
    node(draw, caller, 'Caller', name if returned else 'Waiting', returned, fonts)
    status = 'Cache hit' if second else ('Cached Ada' if t >= 4.5 else 'Cache miss')
    node(draw, cache, 'get_user', status,
         (1 <= local < 2.5 or 4.5 <= t < 5.9) and not returned, fonts)
    node(draw, db, 'SQLite', 'Skipped' if second else ('1 query' if count else 'Idle'),
         2.5 <= t < 4.5, fonts)
    for start, end, a, b, label in [
        (0.2, 1.3, caller, cache, '42'), (2.05, 3.2, cache, db, 'SELECT'),
        (3.45, 4.5, db, cache, name), (4.85, 5.9, cache, caller, name),
        (7.2, 8.3, caller, cache, '42'), (9, 10, cache, caller, name)
    ]:
        if start <= t < end:
            transfer(draw, a, b, (t-start)/(end-start), label, text)
    draw.text((640, 532), message, INK, large, anchor='mm')
    return image


def render(folder, font):
    folder.mkdir(parents=True, exist_ok=True)
    video, plan = folder/'cache.mp4', folder/'cache.json'
    if video.exists() or plan.exists():
        raise ValueError('Use a fresh output directory')
    calls = read_example()
    if font:
        fonts = [ImageFont.truetype(font, size) for size in (33, 45)]
    else:
        try:
            fonts = [ImageFont.load_default(size=size) for size in (33, 45)]
        except TypeError as error:
            raise ValueError('Use Pillow 10.1 or later or pass a font path') from error
    command = ['ffmpeg', '-v', 'error', '-n', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
               '-s', '1280x720', '-r', str(FPS), '-i', '-', '-an', '-c:v', 'libx264',
               '-pix_fmt', 'yuv420p', '-crf', '17', str(video.resolve())]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for n in range(SECONDS * FPS):
            encoder.stdin.write(frame(n / FPS, calls, fonts).tobytes())
    if encoder.returncode:
        raise ValueError('FFmpeg failed to render the example')
    with plan.open('x', encoding='utf8') as stream:
        json.dump(timing(), stream, indent=2)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('font', nargs='?', help='Optional path to a sans serif TrueType font')
    args = parser.parse_args()
    try:
        render(args.folder, args.font)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
