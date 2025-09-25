// SAMA MAIRIE Documentation - Service Worker
// Version 1.0.0

const CACHE_NAME = 'sama-mairie-docs-v1';
const urlsToCache = [
  '/',
  '/index.html',
  '/css/main.css',
  '/js/main.js',
  '/modules/environnement.html',
  '/modules/services-citoyens.html',
  '/modules/etat-civil.html',
  '/modules/fiscalite.html',
  '/modules/urbanisme.html',
  '/modules/services-techniques.html',
  '/modules/citoyen.html',
  '/modules/rh-plus.html',
  '/modules/rh-deploy.html',
  '/assets/favicon.svg',
  '/config.json'
];

// Installation du Service Worker
self.addEventListener('install', function(event) {
  console.log('SAMA MAIRIE Docs SW: Installing...');
  
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(function(cache) {
        console.log('SAMA MAIRIE Docs SW: Caching files');
        return cache.addAll(urlsToCache);
      })
      .then(function() {
        console.log('SAMA MAIRIE Docs SW: Installation complete');
        return self.skipWaiting();
      })
  );
});

// Activation du Service Worker
self.addEventListener('activate', function(event) {
  console.log('SAMA MAIRIE Docs SW: Activating...');
  
  event.waitUntil(
    caches.keys().then(function(cacheNames) {
      return Promise.all(
        cacheNames.map(function(cacheName) {
          if (cacheName !== CACHE_NAME) {
            console.log('SAMA MAIRIE Docs SW: Deleting old cache:', cacheName);
            return caches.delete(cacheName);
          }
        })
      );
    }).then(function() {
      console.log('SAMA MAIRIE Docs SW: Activation complete');
      return self.clients.claim();
    })
  );
});

// Interception des requêtes
self.addEventListener('fetch', function(event) {
  // Stratégie Cache First pour les ressources statiques
  if (event.request.destination === 'style' || 
      event.request.destination === 'script' || 
      event.request.destination === 'image') {
    
    event.respondWith(
      caches.match(event.request)
        .then(function(response) {
          if (response) {
            return response;
          }
          return fetch(event.request);
        })
    );
    return;
  }
  
  // Stratégie Network First pour les pages HTML
  if (event.request.destination === 'document') {
    event.respondWith(
      fetch(event.request)
        .then(function(response) {
          // Mettre en cache la nouvelle version
          if (response.status === 200) {
            const responseClone = response.clone();
            caches.open(CACHE_NAME)
              .then(function(cache) {
                cache.put(event.request, responseClone);
              });
          }
          return response;
        })
        .catch(function() {
          // Fallback vers le cache si offline
          return caches.match(event.request)
            .then(function(response) {
              if (response) {
                return response;
              }
              // Page offline par défaut
              return caches.match('/index.html');
            });
        })
    );
    return;
  }
  
  // Stratégie par défaut
  event.respondWith(
    caches.match(event.request)
      .then(function(response) {
        return response || fetch(event.request);
      })
  );
});

// Gestion des messages
self.addEventListener('message', function(event) {
  if (event.data && event.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  }
});

// Notification de mise à jour
self.addEventListener('updatefound', function(event) {
  console.log('SAMA MAIRIE Docs SW: Update found');
  
  // Notifier le client qu'une mise à jour est disponible
  self.clients.matchAll().then(function(clients) {
    clients.forEach(function(client) {
      client.postMessage({
        type: 'UPDATE_AVAILABLE',
        message: 'Une nouvelle version de la documentation est disponible'
      });
    });
  });
});