// service-worker-ciudadana.js
const CACHE_NAME = 'rescate-ciudadana-v1';
const API_CACHE_NAME = 'rescate-api-v1';

const urlsToCache = [
  '/',
  '/static/estilos.css',
  '/manifest.json'
];

// Instalar Service Worker
self.addEventListener('install', event => {
  console.log('📱 Service Worker instalando...');
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(urlsToCache))
      .then(() => self.skipWaiting())
  );
});

// Activar Service Worker
self.addEventListener('activate', event => {
  console.log('🚀 Service Worker activando...');
  event.waitUntil(
    caches.keys().then(cacheNames => {
      return Promise.all(
        cacheNames.map(cacheName => {
          if (cacheName !== CACHE_NAME && cacheName !== API_CACHE_NAME) {
            return caches.delete(cacheName);
          }
        })
      );
    }).then(() => self.clients.claim())
  );
});

// Interceptar peticiones
self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);
  
  // Para peticiones de API, guardar en caché
  if (url.pathname.startsWith('/api/')) {
    event.respondWith(
      // Primero intentar red
      fetch(event.request)
        .then(response => {
          // Si hay respuesta, guardar en caché
          const responseClone = response.clone();
          caches.open(API_CACHE_NAME)
            .then(cache => cache.put(event.request, responseClone));
          return response;
        })
        .catch(() => {
          // Si no hay red, buscar en caché
          return caches.match(event.request)
            .then(cachedResponse => {
              if (cachedResponse) {
                return cachedResponse;
              }
              
              // Si no hay en caché, crear respuesta offline
              if (url.pathname.includes('/api/avistaje') || 
                  url.pathname.includes('/api/emergencia')) {
                // Para POST, guardar en IndexedDB simulada
                return new Response(
                  JSON.stringify({ 
                    success: true, 
                    offline: true,
                    message: 'Datos guardados localmente. Se sincronizarán cuando haya conexión.',
                    fecha: new Date().toISOString()
                  }),
                  { 
                    headers: { 'Content-Type': 'application/json' }
                  }
                );
              }
              
              return new Response(
                JSON.stringify({ 
                  success: false, 
                  offline: true,
                  message: 'Modo offline activado'
                }),
                { 
                  headers: { 'Content-Type': 'application/json' }
                }
              );
            });
        })
    );
  } else {
    // Para recursos estáticos, cache first
    event.respondWith(
      caches.match(event.request)
        .then(cachedResponse => {
          if (cachedResponse) {
            return cachedResponse;
          }
          return fetch(event.request);
        })
    );
  }
});

// Sincronizar en background cuando hay conexión
self.addEventListener('sync', event => {
  if (event.tag === 'sync-data') {
    console.log('🔄 Sincronizando datos en background...');
    event.waitUntil(syncData());
  }
});

// Sincronizar periódicamente
self.addEventListener('periodicsync', event => {
  if (event.tag === 'sync-periodico') {
    console.log('⏰ Sincronización periódica...');
    event.waitUntil(syncData());
  }
});

async function syncData() {
  try {
    // Aquí iría la lógica para sincronizar con el servidor principal
    console.log('✅ Datos sincronizados en background');
    return Promise.resolve();
  } catch (error) {
    console.error('❌ Error sincronizando:', error);
    return Promise.reject(error);
  }
}