"""Mux a rendered explainer with timed captions, chapters and optional narration."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import tempfile


def probe(path):
    result = subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-show_chapters',
        '-of', 'json', str(path.resolve())])
    return json.loads(result)


def track(info, kind):
    tracks = [s for s in info['streams'] if s['codec_type'] == kind]
    if len(tracks) != 1:
        raise ValueError(f'Expected one {kind} track, found {len(tracks)}')
    return tracks[0]


def millis(value):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError(f'Expected a nonnegative timestamp in seconds, got {value!r}')
    return round(value * 1000)


def stamp(ms):
    minutes, rest = divmod(ms, 60000)
    hours, minutes = divmod(minutes, 60)
    return f'{hours:02}:{minutes:02}:{rest // 1000:02},{rest % 1000:03}'


def timeline(plan, duration):
    captions, metadata = [], [';FFMETADATA1']
    last = 0
    for i, (start, end, words) in enumerate(plan['captions'], 1):
        a, b = millis(start), millis(end)
        if not last <= a < b <= duration or not words.strip() or '\n' in words or '\r' in words:
            raise ValueError(f'Check caption {i} for overlap, bounds, or empty/multiline text')
        captions.append(f'{i}\n{stamp(a)} --> {stamp(b)}\n{words.strip()}\n')
        last = b
    if not captions:
        raise ValueError('At least one caption is required')
    chapters = plan['chapters']
    if not chapters or millis(chapters[0][0]) != 0:
        raise ValueError('Start the first chapter at zero')
    for i, (start, title) in enumerate(chapters):
        a = millis(start)
        b = millis(chapters[i + 1][0]) if i + 1 < len(chapters) else duration
        if a >= b or not title.strip() or '\n' in title or '\r' in title:
            raise ValueError(f'Check chapter {i + 1} for order, bounds, or invalid title')
        escaped = ''.join(('\\' if c in '\\=;#' else '') + c for c in title)
        metadata.extend(['[CHAPTER]', 'TIMEBASE=1/1000', f'START={a}', f'END={b}', 'title=' + escaped])
    return '\n'.join(captions), '\n'.join(metadata) + '\n'


def package(args):
    video, output = args.video.resolve(), args.output.resolve()
    if output.suffix.lower() != '.mp4' or output.exists() or output.with_suffix('.srt').exists():
        raise ValueError('Choose a fresh .mp4 and .srt output name')
    source = probe(video)
    v = track(source, 'video')
    if v['codec_name'] != 'h264' or any(s['codec_type'] == 'audio' for s in source['streams']):
        raise ValueError('Supply a silent H.264 video and pass narration separately')
    duration = millis(float(v['duration']))
    plan = json.loads(args.plan.read_text(encoding='utf8'))
    subs, chapters = timeline(plan, duration)
    # Allow minor frame rounding and AAC encoder padding, never trim a line to fit.
    tolerance = 100
    if args.audio:
        length = millis(float(track(probe(args.audio), 'audio')['duration']))
        if abs(length - duration) > tolerance:
            raise ValueError(f'Align narration ({length} ms) with video ({duration} ms)')
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        tmp = Path(directory)
        srt, meta, movie = tmp/'sub.srt', tmp/'chapters.txt', tmp/'movie.mp4'
        srt.write_text(subs, encoding='utf8')
        meta.write_text(chapters, encoding='utf8')
        cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-n', '-i', video,
               '-i', srt, '-f', 'ffmetadata', '-i', meta]
        if args.audio:
            cmd += ['-i', args.audio.resolve()]
        cmd += ['-map', '0:v:0']
        if args.audio:
            cmd += ['-map', '3:a:0', '-c:a', 'aac', '-b:a', '160k']
        cmd += ['-map', '1:s:0', '-map_metadata', '2', '-map_chapters', '2',
                '-c:v', 'copy', '-c:s', 'mov_text', '-disposition:s:0',
                '0' if args.audio else 'default', '-movflags', '+faststart', movie]
        subprocess.run(cmd, check=True)
        result = probe(movie)
        for kind in ['video'] + (['audio'] if args.audio else []):
            if abs(millis(float(track(result, kind)['duration'])) - duration) > tolerance:
                raise ValueError(f'Unexpected output {kind} length')
        track(result, 'subtitle')
        if len(result['chapters']) != len(plan['chapters']):
            raise ValueError('Chapter count changed during mux')
        for actual, (start, title) in zip(result['chapters'], plan['chapters']):
            if (actual.get('tags', {}).get('title') != title or
                    millis(float(actual['start_time'])) != millis(start)):
                raise ValueError('Chapter title or timestamp changed during mux')
        # Exclusive creation protects earlier exports even when two jobs finish together.
        output.hardlink_to(movie)
        output.with_suffix('.srt').hardlink_to(srt)
    print(f'{duration / 1000:g}s, {len(plan["captions"])} captions, {len(plan["chapters"])} chapters')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('video', 'plan', 'output'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--audio', type=Path)
    try:
        package(parser.parse_args())
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError,
            subprocess.CalledProcessError) as error:
        parser.error(str(error))
