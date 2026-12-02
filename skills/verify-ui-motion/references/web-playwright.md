# Web: record and verify with Playwright

Playwright's video recording captures real frames of the page, and the analyzer reads them the same way it reads an Android recording. Requires Node.js and the `playwright` package with a browser installed (`npm install playwright`, then `npx playwright install chromium`).

## Record the interaction

Video is a browser-context option. Playwright finishes writing the `.webm` file only when the context closes. The Playwright MCP server can't record video, so write a short script:

```js
// record-repro.mjs. Run with: node record-repro.mjs
import { chromium } from 'playwright';

const browser = await chromium.launch();   // add { slowMo: 250 } to space out actions
const context = await browser.newContext({
  viewport: { width: 390, height: 844 },
  recordVideo: { dir: 'recordings', size: { width: 390, height: 844 } },
});
const page = await context.newPage();
await page.goto('http://localhost:3000/');

// Drive the exact repro the user described.
await page.getByRole('link', { name: 'Open thread' }).click();
await page.waitForTimeout(1500);   // let the whole transition land in the video
await page.goBack();
await page.waitForTimeout(1500);

const video = page.video();
await context.close();             // writes the .webm
console.log('video:', await video.path());
await browser.close();
```

- Match the viewport to the bug. A mobile-web regression won't reproduce at 1280 px wide. Set `recordVideo.size` to the viewport, or Playwright scales the video down to fit 800 by 800.
- `slowMo` spreads a fast animation over more frames. Record the before and the after with the same script and the same `slowMo`.
- `waitForTimeout` is the right wait here. The point is to keep recording while the animation plays, not to wait for an element.

## Analyze the recording

```bash
scripts/analyze_recording.sh recordings/VIDEO_ID.webm --diff
scripts/analyze_recording.sh recordings/VIDEO_ID.webm --sheet
```

## Read true state

Query the live DOM rather than trusting how a frame looks:

```js
const box = await page.locator('.thread-card').boundingBox();   // null when hidden
const transform = await page.locator('.feed').evaluate(el => getComputedStyle(el).transform);
const visible = await page.locator('.pill').isVisible();
```

A card mid-transition at `x` near the viewport width is sliding in from the right. A panel offset by its own height is sliding up from the bottom. To catch a value mid-animation, read it in a loop with short waits and log each sample with its time.

## Trace as a screenshot timeline

A trace records screenshots and DOM snapshots per action. It suits stepping through state changes. Use video for timing.

```js
await context.tracing.start({ screenshots: true, snapshots: true });
// ...interaction...
await context.tracing.stop({ path: 'trace.zip' });
```

Open it with `npx playwright show-trace trace.zip`.

## With the Playwright MCP server only

The server's tools cover everything here except video:

- `playwright:browser_navigate` and `playwright:browser_click` drive the repro.
- `playwright:browser_snapshot` returns the accessibility tree.
- `playwright:browser_evaluate` reads `getBoundingClientRect()` and computed styles.
- `playwright:browser_take_screenshot` proves that something is present at one moment.

A string of screenshots is too coarse for animation, flicker or layout shift. For those, write the `recordVideo` script.

## Gotchas

- The `.webm` file is complete only after `context.close()`. Read its path after closing, or call `video.saveAs(dest)` after closing to copy it somewhere stable.
- A single screenshot proves presence, never motion or timing.
