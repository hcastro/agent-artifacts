# Agent artifacts

Reusable skills for coding agents that support the open [Agent Skills](https://agentskills.io/) format. Each skill is a folder with a `SKILL.md` file that tells the agent what the skill does and when to use it, plus optional scripts, reference files, and templates.

## Skills

The following table lists each skill in this repository and what it needs before you use it:

| Skill | What it does | Setup |
|-------|--------------|-------|
| [`build-interactive-course`](skills/build-interactive-course) | Builds a Socratic course as one self-contained HTML file that teaches a concept, topic, technology, or codebase: proposed concepts, research with evidence, independent fact-checks, interactive components such as predict-then-reveal and step-through replays, levels, and progress that stays in the browser. Also tutors from the progress the page exports. | Read access to the sources. Python 3.8 or later. Node.js with Playwright for the learner test. Optional: subagents. |
| [`capture-pr-evidence`](skills/capture-pr-evidence) | Captures screenshots and short video of a user-facing change and attaches them to a pull request. Keeps a durable copy outside the repository and never commits media. | Install `adb` for Android and Playwright for web, and authenticate `gh`. Optional: sign in to github.com in the Playwright browser for automated upload. Works with the optional [`verify-ui-motion`](skills/verify-ui-motion) skill, and with a `pull-request` skill that isn't in this repository. |
| [`developer-docs-style`](skills/developer-docs-style) | Writes, edits, and reviews developer documentation in the style of the Google developer documentation style guide, with core rules, a review format, and references for voice, structure, punctuation, reference docs, images, and word choice. | None. |
| [`download-social-video`](skills/download-social-video) | Saves a video from Instagram, TikTok, X, or any other site yt-dlp supports as an MP4 that plays in QuickTime and on iPhone, and can shrink it under a size you choose for sharing. | `bash`, `yt-dlp`, and FFmpeg (`brew install yt-dlp ffmpeg`). Optional: a signed-in browser for private posts. |
| [`drive-ios-device`](skills/drive-ios-device) | Drives a paired iPhone or iPad over Wi-Fi, verifies results in native apps, and times navigation with a temporary XCUITest runner. | macOS, Xcode, Python 3.9+, Ruby with xcodeproj, a paired device running iOS or iPadOS 18+, and development signing. See the [setup guide](skills/drive-ios-device/README.md#set-up-the-mac-and-device). |
| [`evernote`](skills/evernote) | Searches, reads, creates, and updates Evernote notes and tags with bundled TypeScript scripts, converts markdown to ENML, and appends to named note sections. | Node.js 18 or later. Run `npm install` in the skill folder, export `EVERNOTE_TOKEN` (an OAuth token from a full-access API key, or a developer token you already have), then run `npx tsx scripts/auth-verify.ts`. |
| [`improve-engagement`](skills/improve-engagement) | Makes a correct but dense draft engaging to read, then proves it: a structure pass and a voice pass on one sample, a blind read test by fresh reader agents, a fidelity check, and your pick. | An agent with subagents. Python 3.8 or later for the scripts. Optional: `natural-voice` or your own style rules. |
| [`improve-react-performance`](skills/improve-react-performance) | Finds and fixes slow rendering in React and React Native apps. Profiles the slow interaction first, sorts the problem into one of three classes, applies the matching fix, and profiles again to confirm it. | A profiler: React DevTools and the browser Performance panel on the web, or React Native DevTools with `adb` or Xcode Instruments on mobile. Optional: `verify-ui-motion` and `strategic-code-design`. |
| [`jira`](skills/jira) | Queries and updates Jira Cloud tickets. Uses `acli` for JQL searches, views, transitions, and assignment, and REST API v3 with ADF for rich-text descriptions, comments, and custom fields such as story points. Asks before any write. | Install `acli` (`brew tap atlassian/homebrew-acli && brew install acli`) and export `JIRA_EMAIL`, `JIRA_API_TOKEN`, and `JIRA_BASE_URL` in your shell profile. Optional: say "configure jira" to write a `.jira-config.json` file with your field and board IDs. |
| [`lastpass`](skills/lastpass) | Searches, reads, generates, creates, updates, moves, and exports LastPass vault entries through `lpass`, with rules that keep passwords out of the transcript. | Install `lastpass-cli` and sign in with `lpass login EMAIL`, where `EMAIL` is your LastPass account email. |
| [`make-explainer-video`](skills/make-explainer-video) | Turns a code path, pull request, or design proposal into a short animated MP4 with captions and optional narration. Can also produce a script or storyboard. | The optional video scripts use Python 3.10+, FFmpeg, and ffprobe. The example renderer also needs Pillow 10.1+. For narration, provide a recording or enable a speech tool. |
| [`natural-voice`](skills/natural-voice) | Writes and edits text the way a person talks, from a voice profile with defined rules and Bad/Better examples, and builds new profiles from another writer's samples. | None. Profiles you build go in `profiles/`, which git ignores. |
| [`orchestrate`](skills/orchestrate) | Delegates implementation and tests to a worker on request. The lead handles research and verifies the combined result against the original request. | A coding agent with permission to run workers. Without delegation, the lead prepares a handoff brief. |
| [`presenter-deck`](skills/presenter-deck) | Turns HTML slides into a presentable page with a presenter view, speaker notes, a timer, and a synced audience window. | Python 3. For `check_deck.mjs`, Node.js with Playwright and Chromium (`npm i -g playwright && npx playwright install chromium`). |
| [`qmd-memory`](skills/qmd-memory) | Searches project knowledge and private notes with qmd, retrieves relevant sections, and saves dated discoveries. Works across repositories with configurable indexes. | Install qmd 2.8 or later and set `QMD_KB_PATH`. Run the helper's `setup` command to build the indexes. See the skill README for per-project configuration and publishing. |
| [`read-long-screenshot`](skills/read-long-screenshot) | Reads a full-page or scrolling screenshot at full detail by slicing it into overlapping tiles for detailed inspection. | Python 3 with Pillow (`python3 -m pip install pillow`), or `sips` on macOS. |
| [`research-social-video`](skills/research-social-video) | Researches Instagram posts, Reels, ordered carousels and saved collections with originals, timestamped frames and local speech transcription. Includes a TikTok download path. Uses shell and image-viewing tools. | Python 3.11+, FFmpeg, yt-dlp, and a signed-in research browser profile for Instagram. Optional MLX Whisper runtime and local model for speech on Apple Silicon. |
| [`run-design-tournament`](skills/run-design-tournament) | Runs a blind, multi-round tournament between design directions, with rubric scoring by lens judges, a code tally, and owner checkpoints. | An agent with subagents or workflow orchestration. Headless Chrome or Playwright for renders. |
| [`strategic-code-design`](skills/strategic-code-design) | Reviews and shapes code design for low complexity with deep modules, information hiding, simple error models, and a severity rubric for reviews. | None. The optional scanner needs Python 3.8 or later and uses only the standard library. |
| [`verify-ui-motion`](skills/verify-ui-motion) | Proves what a UI does over time before the agent calls a bug reproduced or fixed. Records the real interaction on Android or the web and measures how much each frame changed, so freezes, stutters, flicker, and layout shift show up with frame numbers. | `ffmpeg` and ImageMagick. `adb` and a device for Android, or Node.js with Playwright for the web. |
| [`write-implementation-plan`](skills/write-implementation-plan) | Writes a self-contained HTML plan with real code excerpts, diffs, Mermaid diagrams, and a step checklist before coding starts. | None. The page loads fonts, highlight.js 11.9.0, and Mermaid 11.4.1 from CDNs. |

Each skill's folder has a `README.md` with setup and usage in more detail. To open it, click the skill's name in the table.

## Install a skill

Use the [Skills CLI](https://skills.sh/docs) to install a skill for your coding agent. It requires Node.js 22.20 or later. From your project directory, run:

```bash
npx skills add hcastro/agent-artifacts --skill natural-voice
```

Replace `natural-voice` with a name from the [Skills](#skills) table and choose your agent when prompted. Skills install in the current project by default; add `--global` to make them available across your projects.

Complete the setup in the skill's README, then ask your agent to use it. Each skill lists the tools and runtime dependencies it needs.

For updates, run `npx skills check` and `npx skills update`. See the [Skills CLI reference](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) for other installation and management options.

## Repository layout

The repository has the following structure:

```
agent-artifacts/
├── README.md          # This document
├── skills/            # One folder per skill
│   ├── README.md      # Points back to this document
│   └── SKILL_NAME/
│       ├── SKILL.md   # Frontmatter and instructions for the agent
│       ├── README.md  # Setup and usage for people
│       ├── scripts/   # Code the agent runs
│       ├── references/
│       ├── assets/
│       └── evals/     # Test prompts and expected behavior
├── CONTRIBUTING.md    # Conventions for adding a skill
└── LICENSE
```

Each skill folder holds only the parts it uses.

## Add a skill

To add a skill, see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

This repository uses the MIT License. For details, see [LICENSE](LICENSE).

## Acknowledgments

- [Anthropic skills](https://github.com/anthropics/skills): the skill-creator template and skill patterns.
- [Evernote JavaScript SDK](https://github.com/evernote/evernote-sdk-js): used by the `evernote` skill.
- [Google developer documentation style guide](https://developers.google.com/style): the source of the rules in the `developer-docs-style` skill.
- [qmd](https://github.com/tobi/qmd): the markdown search engine behind the `qmd-memory` skill.
