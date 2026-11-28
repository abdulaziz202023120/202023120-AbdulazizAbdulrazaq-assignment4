"""
Automated checks for the portfolio (Assignment 4).

Run:  python tests/check_site.py                 (Chromium)
      python tests/check_site.py firefox webkit  (other engines, after `playwright install firefox webkit`)
Needs: pip install playwright && playwright install chromium

The GitHub API is replaced with fixed sample data, so the tests do not use the
network and give the same result every time.
"""
import functools
import http.server
import json
import pathlib
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent

OWN = [
    {"full_name": "me/alpha", "name": "alpha", "description": "First tool", "language": "JavaScript",
     "stargazers_count": 3, "updated_at": "2026-11-10T10:00:00Z", "html_url": "https://github.com/me/alpha", "fork": False},
    {"full_name": "me/beta", "name": "beta", "description": "<img src=x onerror=window.__xss=1>", "language": "Python",
     "stargazers_count": 1, "updated_at": "2026-11-12T10:00:00Z", "html_url": "https://github.com/me/beta", "fork": False},
    {"full_name": "me/gamma", "name": "gamma", "description": None, "language": "JavaScript",
     "stargazers_count": 0, "updated_at": "2026-11-01T10:00:00Z", "html_url": "https://github.com/me/gamma", "fork": False},
    {"full_name": "me/forked", "name": "forked", "description": "skip me", "language": "C",
     "stargazers_count": 9, "updated_at": "2026-11-13T10:00:00Z", "html_url": "https://github.com/me/forked", "fork": True},
]
EVENTS = [
    {"type": "PushEvent", "repo": {"name": "me/alpha"}, "payload": {"size": 2}, "created_at": "2026-11-19T10:00:00Z"},
    {"type": "WatchEvent", "repo": {"name": "x/other"}, "payload": {}, "created_at": "2026-11-18T10:00:00Z"},
    {"type": "SomethingElseEvent", "repo": {"name": "x/y"}, "payload": {}, "created_at": "2026-11-17T10:00:00Z"},
]

results = []


def check(name, condition, detail=""):
    results.append((name, bool(condition)))
    print(("PASS  " if condition else "FAIL  ") + name + (f"  [{detail}]" if detail and not condition else ""))


def mock_api(page, mode="ok"):
    def handler(route):
        url = route.request.url
        if mode == "rate":
            route.fulfill(status=403, body="{}", content_type="application/json")
        elif "/search/repositories" in url:
            route.fulfill(json={"items": []})
        elif "/events/public" in url:
            route.fulfill(json=EVENTS)
        elif "/repos" in url:
            route.fulfill(json=OWN)
        else:
            route.fulfill(status=404, body="{}")
    page.route("https://api.github.com/**", handler)


def new_page(browser, mode="ok", width=1280, height=900, init_script=None):
    context = browser.new_context(viewport={"width": width, "height": height})
    if init_script:
        context.add_init_script(init_script)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    mock_api(page, mode)
    return page, errors


def main():
    engines = [a for a in sys.argv[1:] if a in ("chromium", "firefox", "webkit")] or ["chromium"]
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args, **kwargs):  # keep the test output short
            pass

    handler = functools.partial(Quiet, directory=str(ROOT))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}/index.html"

    with sync_playwright() as p:
        engine = engines[0]
        print(f"Browser engine: {engine}")
        browser = getattr(p, engine).launch()

        # ---- 1. Load, repositories, language mix, activity, stats ----
        page, errors = new_page(browser)
        page.goto(base)
        page.wait_for_selector("#repoList .repo-card:not(.skeleton)")
        check("no console errors on load", not errors, errors)
        check("forks are skipped (3 repos shown)", page.locator("#repoList .repo-card").count() == 3)
        check("repo count stat = 3", page.inner_text("#repoCount") == "3")
        check("API text is not run as HTML (no XSS)", page.evaluate("window.__xss") is None)
        check("language bars: JavaScript 67%", "67%" in page.inner_text("#langBars"))
        check("activity shows 2 known events, skips unknown", page.locator("#activityList li").count() == 2)
        check("activity text for push event", "Pushed 2 commits to alpha" in page.inner_text("#activityList"))
        check("countdown is a number", page.inner_text("#countdownDays").isdigit())
        page.wait_for_function("document.getElementById('siteTimer').textContent !== '00:00'", timeout=6000)
        check("timer ticks", page.inner_text("#siteTimer") != "00:00")

        # search + language + sort
        page.fill("#repoSearch", "beta")
        check("repo search narrows list", page.locator("#repoList .repo-card").count() == 1)
        page.fill("#repoSearch", "zzz")
        check("repo search empty message", "No repositories match" in page.inner_text("#repoStatus"))
        page.fill("#repoSearch", "")
        page.select_option("#repoLanguage", "JavaScript")
        check("language filter", page.locator("#repoList .repo-card").count() == 2)
        page.select_option("#repoLanguage", "all")
        page.select_option("#repoSort", "name")
        first = page.locator("#repoList .repo-card h3").first.inner_text()
        check("repo sort by name", first == "alpha", first)

        # ---- 2. Project filter + sort ----
        page.click("[data-category='engineering']")
        visible = page.locator("#projectGrid .project-card:not([hidden])").count()
        check("category filter: engineering shows 2", visible == 2, visible)
        page.select_option("#projectSort", "name")
        names = page.locator("#projectGrid .project-card:not([hidden]) h3").all_inner_texts()
        check("filter and sort combine", names == sorted(names) and len(names) == 2, names)
        page.click("[data-category='software']")
        check("category filter: software shows 1", page.locator("#projectGrid .project-card:not([hidden])").count() == 1)
        check("project status text", "Showing 1 of 4" in page.inner_text("#projectStatus"))
        page.click("[data-category='all']")
        page.click(".details-toggle >> nth=0")
        check("details toggle opens", page.get_attribute(".details-toggle >> nth=0", "aria-expanded") == "true")

        # ---- 3. Audience view persists ----
        page.click("[data-audience='professor']")
        check("audience shows links", page.locator("#audienceLinks li").count() == 3)
        check("audience chip pressed", page.get_attribute("[data-audience='professor']", "aria-pressed") == "true")
        page.reload()
        page.wait_for_selector("#audienceLinks li")
        check("audience choice remembered after reload", page.get_attribute("[data-audience='professor']", "aria-pressed") == "true")

        # ---- 4. Visitor name ----
        page.fill("#visitorName", "1")
        page.click("#visitorForm button[type=submit]")
        check("bad name rejected", "2 to 30 letters" in page.inner_text("#visitorError"))
        page.fill("#visitorName", "Sara")
        page.click("#visitorForm button[type=submit]")
        check("greeting uses saved name", "Sara" in page.inner_text("#greeting"))
        page.reload()
        check("name remembered after reload", "Sara" in page.inner_text("#greeting"))
        page.click("#visitorClear")
        check("forget name works", "Sara" not in page.inner_text("#greeting"))

        # ---- 5. Contact form ----
        check("send disabled at start", page.is_disabled("#sendButton"))
        page.fill("#name", "Ali")
        page.fill("#email", "not-an-email")
        page.select_option("#topic", "question")
        page.fill("#message", "Hello there, nice site!")
        check("send still disabled with bad email", page.is_disabled("#sendButton"))
        page.fill("#email", "ali@example.com")
        check("send enabled when all valid", not page.is_disabled("#sendButton"))
        page.fill("#message", "short")
        check("send disabled again when message too short", page.is_disabled("#sendButton"))
        page.fill("#message", "Hello there, nice site!")
        page.reload()
        check("draft restored after reload", page.input_value("#name") == "Ali" and page.input_value("#topic") == "question")
        check("send enabled after draft restore", not page.is_disabled("#sendButton"))
        page.click("#sendButton")
        check("success message shown", "Thanks, Ali" in page.inner_text("#formStatus"))
        check("form cleared and disabled after send", page.input_value("#name") == "" and page.is_disabled("#sendButton"))
        page.fill("#name", "A")
        page.locator("#name").blur()
        check("blur shows error", "at least 2" in page.inner_text("#nameError"))

        # ---- 6. Theme toggle ----
        page.click("#themeToggle")
        theme = page.evaluate("document.documentElement.getAttribute('data-theme')")
        page.reload()
        check("theme remembered", page.evaluate("document.documentElement.getAttribute('data-theme')") == theme)
        page.context.close()

        # ---- 7. Responsive: no sideways scroll from phone to wide desktop ----
        for width, height in ((320, 640), (375, 800), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)):
            page, errors = new_page(browser, width=width, height=height)
            page.goto(base)
            page.wait_for_selector("#repoList .repo-card:not(.skeleton)")
            overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            check(f"no horizontal scroll at {width}px", overflow <= 0, overflow)
            page.context.close()

        # ---- 8. Rate limit: clear message + retry ----
        page, errors = new_page(browser, mode="rate")
        page.goto(base)
        page.wait_for_selector("#repoStatus .btn")
        check("rate-limit message", "limiting requests" in page.inner_text("#repoStatus"))
        check("rate-limit: activity message", "limiting" in page.inner_text("#activityStatus"))
        check("rate-limit: repo count n/a", page.inner_text("#repoCount") == "n/a")
        page.unroute("https://api.github.com/**")
        mock_api(page, "ok")
        page.click("#repoStatus .btn")
        page.wait_for_selector("#repoList .repo-card:not(.skeleton)")
        check("Try again recovers", page.locator("#repoList .repo-card").count() == 3)
        page.context.close()

        # ---- 9. Storage blocked: page still works ----
        blocked = "Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked')}});"
        page, errors = new_page(browser, init_script=blocked)
        page.goto(base)
        page.wait_for_selector("#repoList .repo-card:not(.skeleton)")
        page.click("[data-audience='client']")
        check("works with storage blocked", page.locator("#audienceLinks li").count() == 3)
        check("no uncaught errors with storage blocked", not [e for e in errors if "blocked" in e and "Uncaught" in e], errors)
        page.context.close()

        # ---- 10. Quick search (command palette) ----
        page, errors = new_page(browser)
        page.goto(base)
        page.wait_for_selector("#repoList .repo-card:not(.skeleton)")
        check("palette closed at start", not page.is_visible("#paletteDialog"))
        page.keyboard.press("Control+k")
        check("Ctrl+K opens the quick search", page.is_visible("#paletteDialog"))
        check("input is focused", page.evaluate("document.activeElement.id") == "paletteInput")
        check("all 10 entries listed", page.locator("#paletteList li").count() == 10)
        page.keyboard.type("proj")
        check("typing filters the list", page.locator("#paletteList li").count() == 1 and "Projects" in page.inner_text("#paletteList"))
        page.keyboard.press("Enter")
        check("Enter closes the palette", not page.is_visible("#paletteDialog"))
        page.wait_for_function("location.hash === '#projects'", timeout=5000)
        check("Enter jumped to the section (hash)", page.evaluate("location.hash") == "#projects")
        page.keyboard.press("/")
        check("/ opens the quick search", page.is_visible("#paletteDialog"))
        page.keyboard.type("zzzz")
        check("no match message", page.is_visible("#paletteEmpty") and page.locator("#paletteList li").count() == 0)
        page.keyboard.press("Escape")
        check("Escape closes the palette", not page.is_visible("#paletteDialog"))
        page.keyboard.press("Control+k")
        page.keyboard.type("theme")
        before = page.evaluate("document.documentElement.getAttribute('data-theme')")
        page.keyboard.press("Enter")
        after = page.evaluate("document.documentElement.getAttribute('data-theme')")
        check("theme action switches the theme", before != after, (before, after))
        page.keyboard.press("Control+k")
        page.keyboard.press("ArrowDown")
        check("arrow key moves the selection", page.get_attribute("#palette-option-1", "aria-selected") == "true")
        page.keyboard.press("ArrowUp")
        page.keyboard.press("ArrowUp")
        check("selection wraps around", page.get_attribute("#palette-option-9", "aria-selected") == "true")
        page.keyboard.press("Escape")
        page.focus("#name")
        page.keyboard.type("/")
        check("/ typed in a field does not open the palette", not page.is_visible("#paletteDialog") and page.input_value("#name") == "/")
        check("no console errors in palette", not errors, errors)
        page.context.close()

        # ---- 11. User guide ----
        page, errors = new_page(browser)
        page.goto(base)
        page.click("#guideOpen")
        check("guide opens from the menu", page.is_visible("#guideDialog"))
        check("guide has 7 topics", page.locator("#guideDialog dt").count() == 7)
        page.keyboard.press("Escape")
        check("Escape closes the guide", not page.is_visible("#guideDialog"))
        check("focus returns to the button", page.evaluate("document.activeElement.id") == "guideOpen")
        page.click("#guideOpenFooter")
        page.click("#guideDialog [data-close]")
        check("guide opens from the footer and the X closes it", not page.is_visible("#guideDialog"))
        page.context.close()

        # ---- 12. Reading progress bar ----
        page, errors = new_page(browser)
        page.goto(base)
        start = page.evaluate("getComputedStyle(document.getElementById('readProgress')).transform")
        page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
        page.wait_for_function("document.getElementById('readProgress').style.transform === 'scaleX(1)'", timeout=5000)
        end = page.evaluate("document.getElementById('readProgress').style.transform")
        check("progress bar empty at the top", start in ("none", "matrix(0, 0, 0, 1, 0, 0)"), start)
        check("progress bar full at the bottom", end == "scaleX(1)", end)
        page.context.close()

        # ---- 13. Offline banner and service worker ----
        page, errors = new_page(browser)
        page.goto(base)
        check("offline banner hidden when online", not page.is_visible("#offlineBanner"))
        page.context.set_offline(True)
        page.wait_for_selector("#offlineBanner", state="visible", timeout=5000)
        check("offline banner shown when offline", page.is_visible("#offlineBanner"))
        page.context.set_offline(False)
        page.wait_for_selector("#offlineBanner", state="hidden", timeout=5000)
        check("offline banner hidden again when back online", not page.is_visible("#offlineBanner"))
        page.context.close()

        if engine == "chromium":
            context = browser.new_context()
            page = context.new_page()
            mock_api(page)
            page.goto(base)
            ready = page.evaluate("navigator.serviceWorker.ready.then(() => true)")
            check("service worker registered and active", ready is True)
            page.reload()  # now controlled by the worker
            page.wait_for_function("navigator.serviceWorker.controller !== null")
            context.set_offline(True)
            page.goto(base)
            check("page opens while fully offline", "Abdulaziz Abdulrazaq" in page.inner_text("h1"))
            check("styles load from the cache offline", page.evaluate("getComputedStyle(document.body).fontFamily").strip() != "")
            context.close()

        # ---- 14. Static files ----
        manifest = json.loads((ROOT / "manifest.webmanifest").read_text())
        check("manifest has name, start_url and icons", manifest["name"] and manifest["start_url"] and len(manifest["icons"]) >= 2)
        check("manifest icons exist", all((ROOT / i["src"]).exists() for i in manifest["icons"]))
        check("404 page exists", "404" in (ROOT / "404.html").read_text())
        page, errors = new_page(browser)
        page.goto(base.replace("index.html", "404.html"))
        check("404 page renders a home link", page.is_visible("#home"))
        page.context.close()

        # ---- 15. Links and images: nothing broken ----
        page, errors = new_page(browser)
        page.goto(base)
        page.wait_for_selector("#repoList .repo-card:not(.skeleton)")
        broken = page.evaluate("[...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)")
        check("every image loads", not broken, broken)
        anchors = page.evaluate("[...document.querySelectorAll('a[href^=\"#\"]')].map(a => a.getAttribute('href')).filter(h => h.length > 1 && !document.querySelector(h))")
        check("every in-page link has a target", not anchors, anchors)
        page.context.close()

        browser.close()
    server.shutdown()

    failed = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
