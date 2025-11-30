// Service Worker for Notifications PWA
const CACHE_NAME = 'notifications-pwa-v1';
const urlsToCache = [
  '/notifications/',
  '/static/notifications/pwa/icon.png',
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => cache.addAll(urlsToCache))
  );
});

self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request).then(response => response || fetch(event.request))
  );
});

self.addEventListener('push', event => {
  const data = event.data ? event.data.json() : {};
  const options = {
    body: data.body || '',
    icon: data.icon || '/static/notifications/pwa/icon.png',
    badge: '/static/notifications/pwa/icon.png',
    vibrate: [200, 100, 200],
    data: {
      url: data.url || '/notifications/'
    }
  };

  event.waitUntil(
    self.registration.showNotification(data.head || 'Notification', options)
  );
});

self.addEventListener('notificationclick', event => {
  event.notification.close();
  const url = event.notification.data && event.notification.data.url ? event.notification.data.url : '/notifications/';
  event.waitUntil(clients.openWindow(url));
});