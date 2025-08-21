const CACHE_NAME = "pwa_crwb-db-cache-v2.21";  // Увеличь версию при каждом обновлении
const urlsToCache = [
  "/crwb/login/",
  "/crwb/register/",
  "/crwb/dispatch/",
  "/crwb/crew/",
  "/crwb/mspa/",
  "/static/pwa_crwb/css/styles.css",
  "/static/pwa_crwb/pwa/manifest.json",
  "/static/pwa_crwb/pwa/icon.png",
];

// Установка кеша и немедленная активация нового Service Worker
self.addEventListener("install", function (event) {
  self.skipWaiting();  // мгновенная активация
  event.waitUntil(
    caches.open(CACHE_NAME).then(function (cache) {
      return cache.addAll(urlsToCache);
    })
  );
});

// Активация и удаление старого кеша
self.addEventListener("activate", function (event) {
  const cacheWhitelist = [CACHE_NAME];
  event.waitUntil(
    caches.keys().then(function (keyList) {
      return Promise.all(
        keyList.map(function (key) {
          if (!cacheWhitelist.includes(key)) {
            return caches.delete(key);
          }
        })
      );
    }).then(() => self.clients.claim())
  );
});

// Отдаём кеш при запросах
self.addEventListener("fetch", function (event) {
  event.respondWith(
    caches.match(event.request).then(function (response) {
      // Если есть в кеше — отдаём
      if (response) {
        return response;
      }
      // Если нет — пробуем сеть и потом кешируем
      return fetch(event.request).then(function (networkResponse) {
        if (!networkResponse || networkResponse.status !== 200 || networkResponse.type !== "basic") {
          return networkResponse;
        }
        const responseToCache = networkResponse.clone();
        caches.open(CACHE_NAME).then(function (cache) {
          cache.put(event.request, responseToCache);
        });
        return networkResponse;
      });
    }).catch(() => {
      // Можно добавить offline.html, если нужно
    })
  );
});
