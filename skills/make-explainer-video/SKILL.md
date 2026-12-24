---
name: make-explainer-video
description: Creates an animated explainer video for a viewer encountering a subject for the first time. Use when someone wants a narrated walkthrough of how something works, a shorter cut of an existing explainer, or a script or storyboard for an animated lesson. A request to summarize an existing clip, record a UI demo, or explain something in prose alone is outside this workflow.
---

# Make an explainer video

Design for someone who sees this once while slightly distracted. Use a single concrete example as the thread. Aim for two or three things a friend could explain back afterward. A short clip may teach just one. Choose the shortest runtime that lets the viewer see what changed and why. If the user specifies a duration, plan around it.

## Production checklist

- [ ] Identify the viewer, the decision or question, and what the viewer already knows. Write the answer in plain language first.
- [ ] Check the claims against the supplied material and primary sources. Mark observed behavior, proposed behavior, and examples separately. Use invented data for sensitive situations. Keep a private evidence list with links and limitations.
- [ ] Choose an example whose starting state, change, and outcome are visible. Write down what survives across shots. For an abstract subject, follow one instance through a comparison or counterexample.
- [ ] Write the opening for someone who missed the meeting. Give the subject a literal title. Introduce the person or object, what's happening, and why the change matters before giving the mechanism a name.
- [ ] Build a timed script and storyboard together. Read [the visual method](references/visual-method.md) for reference analysis, layout, timing, and examples across subjects.
- [ ] Draft a representative sequence including the hardest transformation. Watch at playback size and speed. Revise the visual or simplify the sentence if the viewer has to pause to connect them.
- [ ] Use the supplied recording or an authorized speech tool for narration. Adjust the cue times to the actual reading. Render, caption, and verify the requested cut using [production and checks](references/production.md).
- [ ] Return the requested deliverables, state what was verified, and identify approximations or missing elements. Keep editable inputs separate from the export.

Honor requests for just an outline, style analysis, script, or storyboard. For a video request, continue through export when tools allow. If audio is unavailable, provide the timed narration and a captioned visual cut, clearly labeled as silent. Don't imply that speech was recorded.

## Explaining code

Trace the behavior from a real entry point. Pick an input that exposes the decision the viewer needs to understand. Read the implementation and relevant tests. When feasible, run a local example and compare the result to what the animation shows. Make it clear which behavior you observed, which you inferred, and which is still a proposal. Use the names developers will find in the code. A moving arrow shows order unless you have actual timing data.

For a pull request, keep the input fixed across the comparison. Show the first place the old and new paths differ and the consequence at the call site.

## Shortening an existing explainer

Inspect the original and list the moments that establish the question, demonstrate the mechanism, and resolve the example. Keep the tradeoff or limitation that could change the viewer's decision. Cut side topics and repeated explanations first. Listen for references to missing scenes. Preserve natural pauses, rebuild the captions and chapter times, and export to a separate file. Check the new cut on its own.

## Editing for one viewing

For every sentence, ask what the viewer now knows that they didn't know five seconds ago. Introduce a term where it solves an actual problem. Use the audience's exact job titles. Speak naturally to one person. Save a memorable turn of phrase for a genuine discovery. Remove teaser questions, repeated slogans, and introductions to the presentation itself.

For each beat write the spoken line, the visible change, and what the viewer should infer. Give related steps a shared home under one of the main ideas. If a fourth idea competes for attention, offer a follow-up or move supporting material to the notes. Preserve details needed to understand a risk or make a decision.

End by returning to the original example and showing what someone can do differently. Test once without pausing. Can a new viewer describe the situation, explain the change, and predict what happens if one condition changes? If the answer depends on a tiny label, an assumed fact, or a second viewing, revise and replay that sequence. Distinguish your own review from actual viewer feedback.

## Tools

Use the available drawing or animation stack. For a working drawing example, run or adapt `scripts/render_example.py` with Python 3.10+, Pillow 10.1+ and FFmpeg with libx264. The optional packaging script needs Python 3.10+, FFmpeg and ffprobe. It takes a rendered silent H.264 video, timed captions and chapter titles, and optional recorded narration. It does no speech synthesis or illustration. Run it as described in the production reference. Keep personal project paths, brand assets, source recordings, and access configuration outside the skill.
