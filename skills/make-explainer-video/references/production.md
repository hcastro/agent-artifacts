# Production and checks

## Build around speech

1. Draft a cue sheet with start, end, spoken line, what moves, and the fact that supports it. Start around 130–155 spoken words per minute for a technical subject. Read a section aloud and adjust for names, numbers, pauses, and the viewer's reading time.
2. Record by thought or section in a consistent voice. Listen across joins for changes in speaker, pronunciation, and volume. Compare the beginning, middle, and end even if the voice setting stayed the same. Use dry speech by default. Leave room to hear an important change. Respect any supplied recording and its actual timing.
3. Draw the example as independently movable parts. Use a deterministic timeline so a corrected shot can render alone. Cut on a real change, preserve the shared object, and show the consequence. Preview at the intended display size, including small screens.
4. Align captions to the actual speech. Break at natural phrases, keep each cue short enough for two lines, and preserve names and units. Check timing again after editing. In a silent cut, visibly render the explanation into the frames so it still works with subtitles disabled.

## Try the renderer

From the skill directory, run `python3 scripts/render_example.py /path/to/output` to try the [example renderer](../scripts/render_example.py). It requires Python 3.10+ with SQLite, Pillow 10.1+, and FFmpeg with libx264. It uses Pillow's built-in font. To substitute a local sans serif TrueType font, pass its path after the output folder.

The renderer runs [the SQLite example](../examples/users.py) and checks its output against the sequence it draws. The two calls run first. The animation stretches the events to 12 seconds for readability. It does not measure latency.

To explain another system, create a new scene in the project. Choose a reproducible input, verify the branch that runs, then update the drawing, timing plan, and captions together. Leave the installed example intact.

## Optional packaging

Run `scripts/package_video.py` from the installed skill folder with paths to project files. It uses Python 3.10+, FFmpeg, and ffprobe on PATH. Use a writable local output directory supporting hard links. It expects a silent H.264 MP4 starting at zero, an optional equal-length WAV, and a UTF-8 JSON file. FFmpeg needs the mov_text encoder for captions and the AAC encoder for narration. Times are seconds from the start. Each caption has a start, end, and single string. Chapters have a start and title.

```json
{
  "chapters": [[0, "Cache miss"], [7, "Cache hit"]],
  "captions": [
    [0.1, 2.4, "The cache has no entry for user 42."],
    [2.5, 4.4, "The function queries SQLite."],
    [4.5, 6.9, "The cache stores the result, Ada."],
    [7.1, 9.3, "The same call finds a cached result."],
    [9.4, 11.9, "Both calls return Ada. SQLite ran one SELECT."]
  ]
}
```

```sh
python3 scripts/package_video.py /project/visuals.mp4 /project/timing.json /project/explainer.mp4 --audio /project/narration.wav
```

Omit `--audio` for silent work. The helper checks timing, packages selectable captions, chapters and optional AAC audio, verifies stream lengths and track counts, and writes a neighboring SRT. It refuses existing outputs. Align the source files before retrying a duration failure. It cannot check speech accuracy, reading speed, or whether the diagram makes sense.

## Watch the export

- Decode the entire file, inspect a contact sheet and watch the hardest changes at normal speed. Check first and last frames, chapter cuts, labels, overlaps, color contrast, and caption placement. Trace one object across every cut. Check arrows against the source.
- Listen to the joined track, especially names, numeric values, pauses, and the final syllable. Check captions against actual speech. Verify the encoded file on playback, including sound and duration.
- Try audio alone for missing explanations and pictures alone for misleading motion. Then watch together once. List the ideas you could recall and the still-unexplained terms. Fix the weakest beat, render it again, and verify the surrounding transition and final export.
- Deliver the finished file and captions with concise notes on evidence and unresolved decisions. Never claim a device test, human comprehension test, or deployment you didn't perform.
