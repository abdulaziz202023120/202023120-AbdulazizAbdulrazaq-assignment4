# Technical Documentation (Assignment 4: Personal Web Application)

## 1. Overview

The portfolio is a static, single-page web application: one HTML file, one stylesheet and one
script, with no build tool and no library. It grew over four assignments: A1 page and theme, A2 live GitHub
data and a validated form, A3 features that depend on the visitor, and **A4 (this version)**, which turns it
into a finished product: quick search, a built-in user guide, offline support, a custom 404 page,
print styles, a reading-progress bar, wider testing and full documentation.

```
Browser ──loads──> index.html ──> css/styles.css
   │                    │
   │                    └──> js/script.js ──fetch──> api.github.com
   │                               │                   /users/abdulaziz202023120/repos
   │                               │                   /search/repositories   (course repos)
   │                               │                   /users/abdulaziz202023120/events/public
   │                               │
   │                               └──> localStorage: theme, repoCache, activityCache,
   │                                                  contactDraft, visitorName, audience
   │
   └──registers──> sw.js (service worker) ──> Cache Storage "portfolio-a4-v1"
                       (saved copy of the page shell, used when the network is gone)
manifest.webmanifest  -> name, colours and icons for "add to home screen"
404.html              -> shown by GitHub Pages for an unknown address
```

### 1.1 What is new in Assignment 4

| Feature | Where | Why it was added |
|---------|-------|------------------|
| **Quick search** (command palette), `Ctrl+K` or `/` | `initPalette()`, `#paletteDialog` | A fast, keyboard-first way to reach any section or action; also helps screen-reader and keyboard users |
| **User guide** dialog | `initGuide()`, `#guideDialog` | Clear in-page help for visitors; same text as the README user guide |
| **Reading progress bar** | `initProgress()`, `#readProgress` | Shows how far down a long page you are, one update per animation frame |
| **Offline notice** and **service worker** | `initOffline()`, `initServiceWorker()`, `sw.js` | The page opens without internet after the first visit; the visitor is told when they are offline |
| **Web app manifest** and icons | `manifest.webmanifest`, `assets/images/icon-*.png` | Name, theme colour and icons when the site is added to a phone's home screen |
| **Custom 404 page** | `404.html` | A friendly dead-end instead of GitHub's default page |
| **Print styles** | end of `css/styles.css` | "Print this page" gives a clean printout or PDF without menus and forms |
| **Wider tests** | `tests/check_site.py` | 81 checks (was 42): quick search, guide, progress bar, offline, service worker, 6 screen widths, broken images and links |

## 2. Page structure (`index.html`)

| Element | Purpose |
|---------|---------|
| `<header class="site-header">` | Sticky navigation, hamburger button, theme toggle |
| `<section id="about">` | Greeting, name, introduction, **name form**, **quick-facts row**, avatar |
| `<section id="audience">` | **New.** Three chips (Recruiter / Professor / Client) and a panel with a note and links |
| `<section id="skills">` | Four skill cards |
| `<section id="projects">` | **Category chips + sort menu**, four project cards (each with a details panel), empty note |
| `<section id="github">` | Repository search / language / sort, repository list, **language mix** and **recent activity** panels |
| `<section id="contact">` | Contact form with name, email, **topic**, message, counter, disabled Send button and hint |
| `<footer>` | Copyright, GitHub link, **user-guide button**, back to top |
| `.read-progress`, `.offline-banner` | **New.** Thin progress bar at the top of the window; red notice shown only while offline |
| `<dialog id="guideDialog">`, `<dialog id="paletteDialog">` | **New.** Native dialogs: the browser traps focus inside and Escape closes them |

Accessibility:

- Chips are real `<button>`s with `aria-pressed`; the audience panel and all status lines use
  `aria-live="polite"`, so changes are announced.
- Every input has a visible `<label>`; error text is in an `aria-live` element and invalid fields get `aria-invalid`.
- The language bars are decorative (`aria-hidden`); the same numbers are in the text next to them.
- A skip link, visible focus outlines, `lang` on the Arabic project name, and a `<noscript>` note.
- The two new dialogs use the native `<dialog>` element with `showModal()`, so focus stays inside, Escape closes them and
  the page behind cannot be tabbed into. When a dialog closes, focus returns to the button that opened it.
- The quick search follows the combobox pattern: `role="combobox"` input, `role="listbox"` list, `aria-selected` on the
  active option and `aria-activedescendant` on the input; an empty result is announced through a `role="status"` line.
- The progress bar is `aria-hidden` (decorative); the offline banner is `role="status"`.
- Lighthouse accessibility score: 100.

## 3. Styling (`css/styles.css`)

The last two blocks of the stylesheet hold everything new in A3 and A4, using the same colour tokens as before (so dark
mode works without extra rules): chips, visitor form, quick-facts row, audience panel, project
controls, the two GitHub panels (two columns above 900 px, one column below), the select field in the
form and the disabled button style. The A4 block adds the progress bar, offline banner, dialogs, quick-search list,
`kbd` keys and a `@media print` section (hides navigation, controls, dialogs and the contact form, shows every
section without its fade-in state, black text on white). A global `[hidden] { display: none !important; }` rule makes the
`hidden` attribute always win over `display: grid` or `flex`.

## 4. JavaScript (`js/script.js`)

One function per feature, called from a single `DOMContentLoaded` handler.

| Function | New in A3? | What it does |
|----------|------------|--------------|
| `initVisitor()` | yes | Validates a name, saves it in `localStorage`, builds the greeting with `greetingText(name)`, "forget my name" |
| `initStats()` | yes | Days left in 2026 (`daysUntil`), time-on-page timer (`formatDuration`), paused by `visibilitychange` |
| `initAudience()` | yes | Builds the note and links for the chosen audience from the `AUDIENCES` table; remembers the choice |
| `initProjectFilters()` | yes | Category filter combined with sort; re-appends cards in order so their open or closed state is kept |
| `initRepos()` | extended | As in A2, plus the repository count and the language bars |
| `languageShares()`, `renderLanguageBars()` | yes | Count repositories per language and draw one bar per language |
| `initActivity()`, `describeEvent()`, `timeAgo()` | yes | Load public events, turn each into one sentence, show the latest six |
| `initContactForm()` | extended | Four rules, silent validity check for the Send button, validation on blur, draft with topic |
| `initGuide()` | **A4** | Opens the user guide from the menu or the footer; the backdrop, the X and Escape close it; focus returns to the opener |
| `initPalette()` | **A4** | Builds the list of 10 entries (6 sections, 4 actions), filters as you type, arrow keys with wrap-around, Enter runs the choice |
| `initProgress()` | **A4** | Sets `scaleX(scrollY / maxScroll)` on the progress bar once per animation frame |
| `initOffline()` | **A4** | Shows or hides the offline banner from `navigator.onLine` and the `online` / `offline` events |
| `initServiceWorker()` | **A4** | Registers `sw.js`; failures are ignored so the site still works without it |
| `openDialog()`, `closeDialog()` | **A4** | Use `showModal()` / `close()`, with a plain `open` attribute fallback for very old browsers |
| `initThemeToggle`, `initMobileNav`, `initActiveLinks`, `initReveal`, `initProjectDetails` | no | Unchanged (the mobile menu now also closes when Guide or Search is chosen) |

All `localStorage` access goes through `readStorage`, `writeStorage` and `removeStorage`, which
catch errors, because storage can be blocked or full. If it is, every feature still works for the current visit.

### 4.1 Remembered name

The name must match `/^[\p{L}][\p{L} .'-]{1,29}$/u`: it starts with a letter (any language), has
2 to 30 characters, and may contain letters, spaces, dots, hyphens and apostrophes. Anything else shows
"Please use 2 to 30 letters…" and keeps focus in the box. The name is only ever written with
`textContent`, so it cannot inject HTML.

### 4.2 Project filter and sort together

Each project card carries `data-category`, `data-order` and `data-name`. `render()` sorts the cards by
the chosen key (featured order, name, or category then name), sets `hidden` on cards that do not match
the category, and appends the cards back in the new order. Moving existing nodes (instead of rebuilding
them) keeps each card's expanded state. The status line reads "Showing 2 of 4 projects.", and an empty
note appears if a filter ever matches nothing.

### 4.3 GitHub data

| Data | Request | Cache | Failure behaviour |
|------|---------|-------|-------------------|
| Repositories | `/users/{user}/repos` and `/search/repositories` in parallel, merged by `full_name`, forks removed | `repoCache`, 30 min | Rate-limit or connection message with **Try again**; an old cached copy is shown if there is one |
| Activity | `/users/{user}/events/public` | `activityCache`, 30 min | Clear one-line message; cached events if available |

The GitHub API allows 60 unauthenticated requests per hour, so both responses are cached.
Language share is `round(count / total × 100)` per language; repositories without a language count as "Other".
`describeEvent()` supports push, create, pull request, issue, star, fork and release events and ignores
all other types.

### 4.4 Contact form

| Field | Rule |
|-------|------|
| Name | at least 2 characters |
| Email | matches `name@domain.tld` |
| Topic | one of the three options must be chosen |
| Message | at least 10 characters (maximum 1000) |

`isFormValid()` runs the four rules without showing any message and sets `sendButton.disabled`.
Errors are shown when a field is left (`blur`) and while correcting an invalid field. The
draft `{ name, email, topic, message }` is saved on every change and restored on the next visit.
A successful submit resets the form, deletes the draft and disables the button again.

### 4.5 Quick search (command palette)

`Ctrl+K` (or `Cmd+K`) opens it from anywhere; `/` opens it when the visitor is not typing in a field, so typing
a slash in the contact form still works (an input inside a closed dialog does not count as "typing"). The ten entries are plain objects `{ label, kind, run }`. `render()`
filters them with a case-insensitive `includes` on label and kind, rebuilds the list with `textContent`
(never `innerHTML`) and marks the active row. Section entries scroll smoothly (instantly when the visitor
prefers reduced motion) and update the address hash with `history.replaceState`. Action entries click the real
buttons (theme toggle, "forget my name") or call `window.print()`, so there is only one implementation of each action.

### 4.6 Offline support

`sw.js` caches the page shell (HTML, CSS, JS, images, manifest, 404 page) during `install` and answers
same-site `GET` requests with **stale-while-revalidate**: the saved copy is returned at once and refreshed in the
background. Requests to other sites (the GitHub API) are not touched, because the page code already keeps its own
30-minute cache and explains errors. The cache name is versioned (`portfolio-a4-v1`); `activate` deletes old
caches. Service workers need `https` or `localhost`, which GitHub Pages provides.

### 4.7 Error handling summary

| Situation | What the visitor sees |
|-----------|----------------------|
| GitHub rate limit or no connection | Plain-language message with **Try again**; cached data if available |
| No internet at all | Red offline notice; the page itself still opens from the service worker cache |
| Storage blocked (private window) | Everything works for the visit; nothing is remembered |
| JavaScript disabled | `<noscript>` note and the static content |
| Service worker or `<dialog>` unsupported | Site works without offline mode; dialogs open as plain boxes |
| Unknown address on GitHub Pages | Custom 404 page with a link home |
| Invalid form field | Message under the field after leaving it; Send stays disabled |

## 5. Performance

Measured with Lighthouse 12.8.2 (local server, headless Chromium, simulated mobile and desktop). The mobile run was
repeated four times:

| Run | Performance | Accessibility | Best practices | SEO | LCP | TBT | CLS |
|-----|-------------|---------------|----------------|-----|-----|-----|-----|
| Mobile, run 1 (cold start) | 90 | 100 | 100 | 100 | 1.4 s | 410 ms | 0 |
| Mobile, runs 2 to 4 | 100 | 100 | 100 | 100 | 1.5 to 1.7 s | 0 to 60 ms | 0 |
| Desktop | 100 | 100 | 100 | 100 | 0.4 s | 0 ms | 0 |

The first mobile run was slower because the browser and the local server were starting; the three runs after it
were all 100. I report both so the numbers are honest.

What keeps it fast: no framework or web font; one HTML, one CSS and one JS file (about 100 KB in total, including the service worker);
`defer` on the script; `loading="lazy"` and explicit `width`/`height` on project images (so nothing
jumps: CLS 0); cached API responses; `preconnect` to `api.github.com`; a favicon, so the browser makes no
failing request for one; icons compressed to a 64-colour palette (3 KB and 10 KB); the service worker serves repeat visits from the cache; the progress bar uses a `transform`, which does not cause layout.

## 6. Browser and device compatibility

Uses CSS Grid, custom properties, `fetch`, `async/await`, `IntersectionObserver`, `replaceChildren()`,
`Object.fromEntries`, the `<dialog>` element, service workers and Unicode property escapes in regular
expressions. All are supported in current Chrome, Edge, Firefox and Safari. Fallbacks: no `IntersectionObserver`
means sections show immediately; no service worker means no offline mode, nothing else; no `showModal()` means the dialog
opens as a plain box; blocked storage means nothing is remembered but nothing breaks; no JavaScript shows a
`<noscript>` note and the static content.

What I actually tested:

| Target | How | Result |
|--------|-----|--------|
| Chromium (Chrome and Edge engine) | 81 automated checks with Playwright | all pass |
| Screen widths 320, 375, 768, 1024, 1440, 1920 px | automated check for horizontal scrolling | none at any width |
| Phone layout (390 px) | screenshots, including the open menu and quick search | readable, no overlap |
| Light and dark theme | screenshots | both readable; contrast checked by Lighthouse (accessibility 100) |
| Real Chrome on Windows | opened the published GitHub Pages site and used it | works: offline copy registered, GitHub data loads, quick search opens, no console errors (log entry A10 in the AI usage report) |
| Firefox and Safari engines | **not run**: the test machine could not download them | supported by the standards used above; to be checked on a real device |

## 7. Testing performed

`tests/check_site.py` runs 81 checks in Chromium with Playwright (run `python tests/check_site.py`). The GitHub API is replaced with fixed
data (3 normal repositories, 1 fork, one description that contains an `<img onerror>` tag, 3 events of which
one is an unsupported type), so the results are repeatable and failures can be tested on purpose.

| Area | Checks |
|------|--------|
| Load | No console errors; the fork is skipped; repo count stat is 3; the `<img onerror>` text is not run as HTML |
| GitHub extras | JavaScript 67 % in the language mix; 2 of 3 events shown; "Pushed 2 commits to alpha"; countdown is a number; timer ticks |
| Repositories | Search narrows and shows an empty message; language filter; sort by name |
| Projects | Engineering shows 2, Software shows 1, All restores; filter and sort combine; status text; details toggle |
| Audience | Three links appear; chip is pressed; choice survives a reload |
| Name | Bad name rejected; greeting uses the name; survives a reload; "forget" works |
| Contact form | Send disabled at the start, with a bad email, with a short message; enabled when valid; draft and topic restored after reload; success message; form cleared and button disabled again; error on blur |
| Theme | Choice survives a reload |
| Layout | No horizontal scroll at 320, 375, 768, 1024, 1440 and 1920 px |
| Failure | Rate limit (403) shows the message, activity message and "n/a"; **Try again** recovers |
| Blocked storage | `localStorage` throwing on every access: page still works, no uncaught error |
| **Quick search (A4)** | Opens with Ctrl+K and with `/`; input focused; 10 entries; typing filters; Enter closes and jumps (hash `#projects`); no-match message; Escape closes; theme action switches the theme; arrow keys move and wrap; `/` typed in a form field does not open it; no console errors |
| **User guide (A4)** | Opens from the menu and from the footer; 7 topics; Escape and the X close it; focus returns to the opener |
| **Progress bar (A4)** | Empty at the top, `scaleX(1)` at the bottom |
| **Offline (A4)** | Banner hidden online, shown offline, hidden again; service worker registered and active; with the network fully off the page still opens and is styled |
| **Static files (A4)** | Manifest has name, start URL and icons and the icon files exist; 404 page exists and renders its home link; every image loads; every in-page `#link` has a target |

Result: **81 / 81 passed.** Manual review: desktop light, desktop dark and mobile screenshots, and Lighthouse (section 5).

## 8. Deployment

The site is plain static files, so it is hosted for free with **GitHub Pages**: repository *Settings > Pages >
Deploy from a branch > `main` / root*. Live address:
`https://abdulaziz202023120.github.io/202023120-AbdulazizAbdulrazaq-assignment4/`. There is no build step: a push to
`main` is the deployment (Pages publishes in about a minute). Everything uses relative paths, so the site works
under the repository sub-folder; `404.html` builds its home link from the first path segment for the same reason.

To release a change: edit, run `python tests/check_site.py`, commit, push, wait for the Pages build, open the live
address and reload twice (the service worker serves the saved copy first and refreshes it in the background).

## 9. Known limits and next steps

- The contact form has no backend, so a message is not sent (planned later in the course).
- The activity feed only shows what GitHub's public events API returns (recent events, up to 90 days).
- Project images are placeholders; real screenshots would replace them.
- Firefox and Safari were not run in my automated tests (see section 6); they should be checked on real devices.
- After a code change the service worker name `portfolio-a4-v1` must be raised (for example to `v2`) so visitors
  do not keep an old copy for longer than one reload.
- Next steps for the course project work: a real back end for the contact form (Express and a database) and a login-free
  guestbook; a deployment pipeline with automatic tests (GitHub Actions) on every push.
