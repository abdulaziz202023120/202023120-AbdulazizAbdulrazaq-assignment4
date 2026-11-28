# AI Usage Report – Assignment 4 (Personal Web Application)

**Student:** Abdulaziz Abdulrazaq · **ID:** 202023120 · **Course:** SWE 363, Term 261 · **Date:** 28 November 2026

## 1. Tools used and use cases

| Tool | How I used it |
|------|---------------|
| **Claude (Anthropic)**, in the Claude desktop app | My main AI assistant. It found the Assignment 4 brief and rubric on Blackboard and GitHub with me, built on my Assignment 3 code, planned the new features, wrote the code, the tests, the documentation drafts, the slides and the narration script, ran the automated checks and Lighthouse, recorded the demo clips, and prepared the repository files. |
| **Kokoro (open-source text-to-speech model)**, run by Claude in its workspace | Turned my narration script into the voice-over of `presentation/demo-video.mp4`. It reads the script; it is not my own voice. |
| FFmpeg, Playwright and Lighthouse | Ordinary software tools, not AI. Used to assemble the video, to run the browser tests and to measure the site. Listed here so the process is complete. |

I did not use Copilot, Cursor, ChatGPT or any other AI tool for this assignment.

## 2. How the work was split

**What Claude did**

- Read the Assignment 4 page on Blackboard and the instructions and rubric on GitHub, and turned each requirement into a task (repository layout, deployed app, documentation, AI report and evidence, presentation).
- Copied my Assignment 3 portfolio as the starting point and added the new features: quick search (command palette), user guide dialog, reading-progress bar, offline notice with a service worker, web app manifest and icons, custom 404 page and print styles.
- Extended `tests/check_site.py` from 42 to 81 automated checks and ran it, then ran Lighthouse (four mobile runs and one desktop run).
- Drafted `README.md`, `docs/technical-documentation.md` and this report; made the slides (`presentation/slides.pdf`), the narration script, the demo recording and the narrated video.

**What I did**

- Asked Claude to solve the assignment on the day it was due, and to read the instructions and the rubric first, so that the problems of earlier assignments (a private repository in Assignment 2) do not repeat. The repository is public, on my own account, and the site is published with GitHub Pages.
- Kept the content to my real work: the projects on the page are my senior project, Ala Makth, my ISE 422 layout project and this website; the repository list in the video comes from my real GitHub account.
- Reviewed the files, the screenshots, the test and Lighthouse results, the slides and the video before submitting, and went through the key points in section 5 so that I can explain the code.
- Own the final decision on everything that was submitted, including the declaration below.

## 3. Usage log

| ID | Tool (model) | Date | Purpose | Files affected | What I changed and how I verified it |
|----|--------------|------|---------|----------------|------------------------------------------|
| C01 | Claude (Anthropic), Claude desktop app | 2026-11-28 | Find the instructions and rubric, plan, write code, tests, documentation, slides, narration and video, prepare the repository | all files below | One conversation. I set the direction and reviewed the result (section 4). The same chat also holds earlier, unrelated work for other courses; the evidence ZIP contains the full Assignment 4 part, from my first message about the assignment to the submission. |
| A01 | Claude | 2026-11-28 | New markup: progress bar, offline banner, two `<dialog>` elements, Guide and Search buttons, footer guide button, manifest and icon links | `index.html` | Read it against the rubric and the user guide text; verified with the automated checks and screenshots. |
| A02 | Claude | 2026-11-28 | New JavaScript: quick search, user guide dialog, progress bar, offline notice, service worker registration, mobile menu fix | `js/script.js` | Reviewed against section 4.5 to 4.7 of the technical documentation; verified with the 81 automated checks (keyboard use, wrap-around, offline). |
| A03 | Claude | 2026-11-28 | Styles for the new parts, in the existing colour tokens so dark mode works; print styles | `css/styles.css` | Checked desktop light, desktop dark and phone screenshots; looked at the palette list height and fixed it. |
| A04 | Claude | 2026-11-28 | Service worker, web app manifest, custom 404 page, two app icons | `sw.js`, `manifest.webmanifest`, `404.html`, `assets/images/icon-192.png`, `assets/images/icon-512.png` | Verified that the worker installs, that the page opens with the network off, that the manifest icons exist and that the 404 page renders. Icons were made from my existing avatar and compressed. |
| A05 | Claude | 2026-11-28 | Automated checks | `tests/check_site.py` | Ran it until all checks passed (81 of 81); read what each new check proves. Running the suite many times showed one rare timing failure (the `/` shortcut ignored while focus was still being handed back from the closed search box); I had the code fixed and the waits in the tests made event-based, then it passed 10 runs in a row. Firefox and WebKit could not be installed on the test machine, so they were not run. |
| A06 | Claude | 2026-11-28 | Documentation drafts | `README.md`, `docs/technical-documentation.md`, `docs/ai-usage-report.md` | Checked every number against the real runs (tests, Lighthouse). I made sure the documents state the limits (first mobile Lighthouse run 90, Firefox and Safari not run, no back end). |
| A07 | Claude | 2026-11-28 | Slides | `presentation/slides.pdf` | Reviewed every slide for accuracy against the real results; screenshots on the slides are of the real site. |
| A08 | Claude | 2026-11-28 | Narration script for the video | (inside the video) | Read the script; it says only what is true about my work, my tests and my limits. |
| A09 | Claude with Kokoro text-to-speech, FFmpeg, Playwright | 2026-11-28 | Narrated video: screen recording of the site, slides and voice-over | `presentation/demo-video.mp4` | Watched the video; it is 5 to 7 minutes. The demo was recorded on a local copy of the site, using a saved copy of my real repository list, because the recording machine could not call the GitHub API. The voice is text to speech, not my own. |
| A10 | Claude with Claude in Chrome | 2026-11-28 | Final check of the published site in my real Chrome browser after the upload | live GitHub Pages site | Service worker registered, manifest and icon load (HTTP 200), unknown address returns the 404 page, my 4 real repositories load from the GitHub API, Ctrl+K opens quick search and finds "Code on GitHub", no console errors. Firefox and Safari were not tested. |

The AI evidence (the full, unedited conversation and the versions the AI produced before my edits) is
in `202023120-AbdulazizAbdulrazaq-assignment4-ai-evidence.zip`, submitted on Blackboard and not
committed to this repository. Every AI-assisted commit in this repository has an `Assisted-by: Claude (Anthropic)` trailer.

## 4. How I verified the result

| Check | How |
|-------|-----|
| Automated tests | `python tests/check_site.py`: 81 checks in Chromium with a mocked GitHub API; includes keyboard use of the quick search, the guide dialog, the offline mode with the network switched off, six screen widths and a description containing an `<img onerror>` tag to confirm it is shown as text |
| Lighthouse 12.8.2 | Mobile: first run 90 (cold start), then 100 / 100 / 100 / 100 in three runs; desktop: 100 / 100 / 100 / 100 |
| Visual review | Desktop light, desktop dark, phone view, open quick search and open guide |
| Presentation | Watched the video from start to end; checked that it is between 5 and 7 minutes |
| Understanding | Went through the key points below so I can explain them |

## 5. Key points from the AI output that I can explain

- **Quick search:** a `<dialog>` opened with `showModal()`. Ten entries are plain objects `{ label, kind, run }`.
  Typing filters them with `includes`; arrow keys move the active row with wrap-around; Enter runs the choice.
  `Ctrl+K` opens it everywhere, `/` only when I am not typing in a field, so a slash in the contact form still works.
- **Why `<dialog>`:** the browser traps focus inside it and Escape closes it. I return focus to the button that opened it.
- **Service worker:** it saves the page files when it installs and then answers same-site requests with
  "stale while revalidate": show the saved copy at once, refresh it in the background. It does not touch the
  GitHub API, because the page already caches those answers for 30 minutes.
- **Offline notice:** `navigator.onLine` plus the `online` and `offline` events show or hide a red banner.
- **Progress bar:** `scaleX(scrollY / maxScroll)` set once per animation frame with `requestAnimationFrame`;
  a `transform` does not cause layout, so it is cheap.
- **State and safety carried over from earlier assignments:** all storage goes through helpers with
  `try / catch`; all API text is written with `textContent`, never `innerHTML`; the contact form's Send button is
  disabled until the four rules pass.
- **Testing without the network:** Playwright answers the calls to `api.github.com` with fixed data, so the tests
  are repeatable and can simulate a rate limit; `set_offline(True)` simulates having no internet.

## 6. Declaration

I declare that this report and the attached evidence document all of my AI use in this assignment,
with complete and unedited conversations, and that I understand and can explain all the code I
submitted. I understand that undeclared AI use or a false declaration will be treated as plagiarism
according to KFUPM regulations.

**Name:** Abdulaziz Abdulrazaq
**ID:** 202023120
**Date:** 28 November 2026
