# make-explainer-video

This skill lets your coding agent turn a code path, a pull request, or a design proposal into a short animated video. The agent reads the source, traces one example through the system, and renders an MP4 with captions and optional narration.

Use it to walk a reviewer through a change that spans several files, show a new teammate how a request reaches a worker, or explain a design before you build it.

## Install the skill

Run this command from your project directory.

```bash
npx skills add hcastro/agent-artifacts --skill make-explainer-video
```

Choose your coding agent when prompted. To install the skill across all your projects, add `--global`. See [Install a skill](https://github.com/hcastro/agent-artifacts#install-a-skill) for prerequisites and updates.

The optional [packaging script](scripts/package_video.py) requires Python 3.10+, FFmpeg, and ffprobe. The [example renderer](scripts/render_example.py) also uses Pillow 10.1+. You can request a script or storyboard without installing these tools.

## Use it in your repository

Open your project in a coding agent that can read files, run commands, and inspect rendered frames. Point it at the diff, test, or design document you want to explain.

- **Code review.** “Compare this branch with `main`. Make a 60-second video showing what happens when the same webhook arrives twice. Show where the two implementations diverge.”
- **Onboarding.** “Trace `POST /exports` from the route handler to the worker. Make a narrated walkthrough for someone joining the backend team. Show when the client gets a job ID and when the file becomes available.”
- **Design review.** “Use the migration proposal to show which database serves reads during each phase. Start with a storyboard so we can check the cutover sequence.”

The agent writes the script and creates the animation for your project. For code walkthroughs, it checks the sequence against the implementation and runs a local example when possible. For proposals, it labels behavior that hasn’t shipped.

## What you get

For a finished video, the agent returns an MP4 and a separate `.srt` caption file. For narration, provide a recording or enable a speech tool. Without audio, the agent produces a silent cut with on-screen explanations and a timed script.

You can also ask for just a script or storyboard. For an existing video, ask the agent to shorten it, keep the original, and retime the captions.

For the full workflow, see [the agent instructions](SKILL.md), [how to plan the visuals](references/visual-method.md), and [how to render and verify the video](references/production.md).
