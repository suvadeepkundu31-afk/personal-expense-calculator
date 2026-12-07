/* Expense Calculator — offline cache. Caches the app shell only, never API calls. */
var CACHE = "expense-calc-v1";
self.addEventListener("install", function (event) {
  event.waitUntil(
    caches.open(CACHE).then(function (cache) { return cache.add("./"); })
  );
});
self.addEventListener("fetch", function (event) {
  if (event.request.method !== "GET") return;
  if (event.request.url.indexOf("/api/") !== -1) return; // never cache API calls
  event.respondWith(
    caches.match(event.request).then(function (hit) {
      if (hit) return hit;
      return fetch(event.request).then(function (res) {
        var copy = res.clone();
        caches.open(CACHE).then(function (cache) { cache.put(event.request, copy); });
        return res;
      });
    }).catch(function () { return caches.match("./"); })
  );
});
