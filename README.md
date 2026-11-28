# Abdulaziz Abdulrazaq – Personal Web Application (Assignment 4)

My personal portfolio for **SWE 363 – Web Engineering & Development (KFUPM, Term 261)**, built with
plain **HTML, CSS and JavaScript** (no framework). This is the final assignment of the portfolio series:
it brings the earlier work together into one finished, responsive and deployed web application, with quick
search, a built-in user guide, offline support, a custom 404 page, clean printing and full documentation.

**Live site:** https://abdulaziz202023120.github.io/202023120-AbdulazizAbdulrazaq-assignment4/

![Home page, light theme](presentation/screenshots/home-light.png)

## What the application does

| Feature | What it does |
|---------|--------------|
| **Quick search** (new) | Press `Ctrl+K` (or `/`) to jump to any section or run an action: switch theme, open the guide, forget my name, print. Works with the keyboard only. |
| **User guide** (new) | A *Guide* button in the menu and the footer opens a short, plain-language help dialog. |
| **Offline support** (new) | After the first visit the page opens without internet; a notice appears while offline. A service worker keeps a copy of the page. |
| **Reading progress bar** (new) | A thin bar at the top shows how far down the page you are. |
| **Print / PDF** (new) | Print styles remove menus and forms for a clean one-page-flow printout. |
| **Custom 404 page** (new) | Unknown addresses show a friendly page with a link home. |
| Remembered visitor name | Type your name once; the greeting uses it on every visit (saved on your device only). |
| Quick facts | Days left in 2026, my public repository count (GitHub API) and a time-on-page timer. |
| Audience view | Recruiter, Professor or Client: a short note and three links to the most useful parts. |
| Project filter + sort | Filter by category and sort by order, name or category; open a card for details. |
| GitHub section | Live repository list with search, language filter and sort; language mix chart; recent activity feed. |
| Contact form | Four validated fields; the Send button stays disabled until all are valid; the draft is saved. No back end yet, so nothing is sent. |
| Dark / light theme | Follows your system by default; the toggle is remembered. |

Kept from earlier assignments: time-of-day greeting, sticky navigation with active-section highlight,
hamburger menu on phones, expandable project details, animations that respect *reduce motion*.

## Tech stack

- HTML5 (semantic sections, native `<dialog>`, ARIA for the interactive parts)
- CSS3 (custom properties, Grid, Flexbox, transitions, print styles); no framework
- Vanilla JavaScript (ES2020: `fetch`, `async/await`, `IntersectionObserver`, `localStorage`, service worker, Unicode regex); no libraries
- GitHub REST API (`/users/{user}/repos`, `/search/repositories`, `/users/{user}/events/public`, no token needed)
- Playwright (Python) for the automated checks, Lighthouse for performance and accessibility
- Hosted with GitHub Pages

## Project structure

```
├── README.md
├── index.html                  # page structure and content
├── 404.html                    # custom "page not found"
├── manifest.webmanifest        # name, colours and icons for "add to home screen"
├── sw.js                       # service worker (offline copy of the page)
├── css/styles.css              # styling, themes, animations, breakpoints, print styles
├── js/script.js                # all interactivity (one function per feature)
├── assets/images/              # SVG avatar and project images, PNG app icons
├── tests/check_site.py         # 81 automated browser checks with a mocked GitHub API
├── docs/
│   ├── ai-usage-report.md      # AI usage log and declaration
│   └── technical-documentation.md
├── presentation/
│   ├── slides.pdf              # slides used in the video
│   ├── demo-video.mp4          # 5 to 7 minute presentation
│   └── screenshots/            # images used in this README and the slides
└── .gitignore
```

## Setup: run it locally

No build step and no dependencies for the site itself. You need a browser and either Python or Node.

1. Clone the repository:
   ```bash
   git clone https://github.com/abdulaziz202023120/202023120-AbdulazizAbdulrazaq-assignment4.git
   cd 202023120-AbdulazizAbdulrazaq-assignment4
   ```
2. Start a small local server (the page calls the GitHub API with `fetch`, and service workers need `http://localhost`):
   ```bash
   python -m http.server 8000
   ```
   or, with Node: `npx serve .`. Then open http://localhost:8000. In VS Code you can use the **Live Server** extension instead.
3. An internet connection is needed for the GitHub parts. Everything else works offline.

> Opening `index.html` by double-click (a `file://` address) also works, but the service worker and offline mode are
> switched off there; this is a browser rule, not a bug.

**Troubleshooting**

| Problem | What to do |
|---------|-----------|
| "GitHub is limiting requests" message | The API allows 60 requests per hour without a token. Wait a few minutes or press **Try again**; saved data is shown meanwhile. |
| I changed the code but the page looks old | The service worker serves a saved copy first. Reload twice, or in the browser tools choose *Application > Service Workers > Unregister*. |
| Quick search does not open | Click on the page first, then press `Ctrl+K`; some browsers keep that shortcut for their own address bar when the page is not focused. |
| Nothing is remembered between visits | Your browser blocks storage (private window). The site still works; it just forgets. |

### Run the automated checks (optional)

```bash
pip install playwright
playwright install chromium
python tests/check_site.py
```

The script starts its own local server and replaces the GitHub API with fixed test data, so it
needs no network and prints one PASS / FAIL line per check (expected: `81/81 checks passed`).

## User guide

The same text is inside the site (*Guide* button).

| I want to… | Do this |
|------------|---------|
| Jump to a section quickly | Press `Ctrl+K` (Mac: `Cmd+K`) or `/`, type a few letters, press `Enter`. `Esc` closes it. |
| Have the site greet me by name | Type your name under the introduction and press **Save**. **Not you? Forget my name** removes it. |
| See what matters for my role | Under *Where should you start?* choose Recruiter, Professor or Client. |
| Browse projects | Choose a category chip, change *Sort by*, press **Show details** on a card. |
| Explore my code | In *Code on GitHub* search, filter by language or sort; read the language mix and recent activity below. |
| Send a message | Fill in name, email, topic and message. **Send message** turns on when all four are valid. Your draft is kept until you send. |
| Switch light or dark | Use the moon / sun button, or the quick search entry *Switch light / dark theme*. |
| Read it offline | Visit once while online. Later the page opens without internet and shows an offline notice. |
| Print or save as PDF | Quick search, *Print this page*; menus and forms are left out. |

## Performance, accessibility and testing

Lighthouse 12.8.2 on a local server (headless Chromium):

| Run | Performance | Accessibility | Best practices | SEO | LCP | CLS |
|-----|-------------|---------------|----------------|-----|-----|-----|
| Mobile, 4 runs | 90 (cold start), then 100, 100, 100 | 100 | 100 | 100 | 1.4 to 1.7 s | 0 |
| Desktop | 100 | 100 | 100 | 100 | 0.4 s | 0 |

81 automated checks pass in Chromium (all features, failure cases, six screen widths from 320 to 1920 px).
Firefox and Safari were not available on my test machine; the code uses only standard features with
fallbacks. Details and the full list of checks: [`docs/technical-documentation.md`](docs/technical-documentation.md#7-testing-performed).

## Documentation

- [`docs/technical-documentation.md`](docs/technical-documentation.md): architecture, every function, caching, error handling, testing, deployment.
- [`docs/ai-usage-report.md`](docs/ai-usage-report.md): AI tools, usage log and my declaration.
- [`presentation/slides.pdf`](presentation/slides.pdf) and [`presentation/demo-video.mp4`](presentation/demo-video.mp4): the presentation.

## AI use (summary)

I used **Claude (Anthropic)** in the Claude desktop app. It read the assignment brief and rubric
with me, planned the new features on top of my Assignment 3 code, wrote the code, tests and documentation
drafts, ran the automated checks and Lighthouse, and produced the slides and the narrated video. I set the direction, kept the
content to my real work, and reviewed every file before it was uploaded. Every AI-assisted commit has an `Assisted-by`
trailer. The full log and my declaration are in [`docs/ai-usage-report.md`](docs/ai-usage-report.md);
the unedited conversation and the AI's first drafts are in the evidence ZIP submitted on Blackboard.

## Author

**Abdulaziz Abdulrazaq** · Student ID 202023120 · KFUPM
GitHub: [@abdulaziz202023120](https://github.com/abdulaziz202023120)
