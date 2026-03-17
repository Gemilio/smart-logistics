# Smart-Logistics - Plateforme de Gestion de Livraison

Architecture distribuée composée de deux micro-services communiquant via un réseau overlay Docker Swarm.

## Structure du projet

```
.
├── services-commandes/      # API REST (FastAPI + PostgreSQL)
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── services-livraisons/     # API GraphQL (Apollo Server + MongoDB)
│   ├── index.js
│   ├── package.json
│   └── Dockerfile
├── docker-stack.yml         # Stack Docker Swarm
└── README.md
```

## Prérequis

- Docker Engine 24 ou plus
- Docker Swarm initialisé

---

## 1. Initialiser Docker Swarm

Sur la machine manager (une seule fois) :

```bash
docker swarm init
```


---

## 2. Construire les images Docker

Depuis la racine du projet :

```bash
# Service Commandes
docker build -t smart-logistics/commandes:latest ./services-commandes

# Service Livraisons
docker build -t smart-logistics/livraisons:latest ./services-livraisons
```

---

## 3. Déployer la Stack

```bash
docker stack deploy -c docker-stack.yml smart-logistics
```

---

## 4. Vérifier les services

```bash
# Liste des services et leurs replicas
docker stack services smart-logistics

# Détail des tâches (conteneurs)
docker stack ps smart-logistics
```

---

## 5. Accès aux services

| Service          | URL                                      |
|------------------|------------------------------------------|
| API Commandes    | http://localhost:8000                    |
| Docs OpenAPI     | http://localhost:8000/docs               |
| API Livraisons   | http://localhost:4000/graphql            |
| Portainer        | http://localhost:9000                    |

---

## 6. Exemples d'utilisation

### Service Commandes (REST)

```bash
# Lister les commandes
curl http://localhost:8000/orders

# Créer une commande
curl -X POST http://localhost:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"customer_name":"Alice","product_name":"Laptop","quantity":1,"price":999.99}'

  curl -X POST http://localhost:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"customer_name":"Fabrice","product_name":"Printer","quantity":2,"price":1222.99}'

# Supprimer une commande
curl -X DELETE http://localhost:8000/orders/1
```

### Service Livraisons (GraphQL)

```graphql
# Créer une livraison
mutation {
  createDelivery(orderId: "1", driverName: "Bob") {
    id
    status
    orderId
  }
}

# Mettre à jour le statut
mutation {
  updateStatus(id: "<ID>", status: "IN_TRANSIT") {
    id
    status
    updatedAt
  }
}

# Ajouter une coordonnée GPS
mutation {
  addGpsCoordinate(deliveryId: "<ID>", latitude: 48.8566, longitude: 2.3522) {
    id
    gpsHistory {
      latitude
      longitude
      timestamp
    }
  }
}

# Historique d'une livraison
query {
  delivery(id: "<ID>") {
    orderId
    status
    driverName
    gpsHistory {
      latitude
      longitude
      timestamp
    }
  }
}
```

---

## 7. Mise à l'échelle manuelle

```bash
# Augmenter à 5 replicas pour le service commandes
docker service scale smart-logistics_services-commandes=5
```

---

## 8. Test de résilience

```bash
# Lister les conteneurs du service commandes
docker service ps smart-logistics_services-commandes

# Tuer un conteneur manuellement (Swarm le recrée automatiquement)
docker rm -f <CONTAINER_ID>

# Vérifier que le service reste disponible
curl http://localhost:8000/orders
```

---

## 9. Supprimer la Stack

```bash
docker stack rm smart-logistics
```
