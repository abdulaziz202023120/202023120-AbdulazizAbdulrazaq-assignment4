/* Service worker: keeps a copy of the page shell so the site opens offline.
   Strategy: "stale while revalidate" for files from this site (show the saved copy at once,
   refresh it in the background). Requests to other sites, such as the GitHub API, are not touched:
   the page code already caches those answers itself and explains errors. */
const CACHE = "portfolio-a4-v1";
const SHELL = [
  "./",
  "index.html",
  "css/styles.css",
  "js/script.js",
  "manifest.webmanifest",
  "404.html",
  "assets/images/profile.svg",
  "assets/images/project-inventory.svg",
  "assets/images/project-layout.svg",
  "assets/images/project-quran.svg",
  "assets/images/project-site.svg",
  "assets/images/icon-192.png",
  "assets/images/icon-512.png",
];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const request = event.request;
  const sameSite = new URL(request.url).origin === self.location.origin;
  if (request.method !== "GET" || !sameSite) return;

  event.respondWith(
    caches.open(CACHE).then(async (cache) => {
      const saved = await cache.match(request, { ignoreSearch: true });
      const refresh = fetch(request)
        .then((response) => {
          if (response.ok) cache.put(request, response.clone());
          return response;
        })
        .catch(() => saved || cache.match("404.html"));
      return saved || refresh;
    })
  );
});
