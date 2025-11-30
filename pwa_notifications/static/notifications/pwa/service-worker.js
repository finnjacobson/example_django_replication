// Service Worker for Notifications PWA
const CACHE_NAME = 'notifications-pwa-v1';
const urlsToCache = [
  '/notifications/',
  '/static/notifications/pwa/icon.png',
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => cache.addAll(urlsToCache))
  );
});

self.addEventListener('fetch', (event) => {
  event.respondWith(
    caches.match(event.request)
      .then((response) => {
        return response || fetch(event.request);
      })
  );
});

// Helper function to get and increment badge count
async function getBadgeCount() {
  try {
    const cache = await caches.open(CACHE_NAME);
    const cached = await cache.match('/badge-count');
    if (cached) {
      const data = await cached.json();
      return data.count || 0;
    }
  } catch (e) {
    console.error('Error getting badge count:', e);
  }
  return 0;
}

async function setBadgeCount(count) {
  try {
    const cache = await caches.open(CACHE_NAME);
    const response = new Response(JSON.stringify({ count: count }), {
      headers: { 'Content-Type': 'application/json' }
    });
    await cache.put('/badge-count', response);
    
    // Set badge using Badge API - notify all clients
    const clients = await self.clients.matchAll();
    clients.forEach(client => {
      client.postMessage({ type: 'SET_BADGE', count: count });
    });
  } catch (e) {
    console.error('Error setting badge count:', e);
  }
}

self.addEventListener('push', async (event) => {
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

  // Increment badge count
  const currentCount = await getBadgeCount();
  const newCount = currentCount + 1;
  await setBadgeCount(newCount);

  event.waitUntil(
    self.registration.showNotification(data.head || 'Notification', options)
  );
});

self.addEventListener('notificationclick', async (event) => {
  event.notification.close();
  
  // Clear badge when notification is clicked
  await setBadgeCount(0);
  
  const url = event.notification.data && event.notification.data.url ? event.notification.data.url : '/notifications/';
  event.waitUntil(clients.openWindow(url));
});

// Handle messages from clients
self.addEventListener('message', async (event) => {
  if (event.data && event.data.type === 'CLEAR_BADGE') {
    await setBadgeCount(0);
  }
});
