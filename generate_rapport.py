from docx import Document
from docx.shared import Pt, RGBColor, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

doc = Document()

# ── Page margins ─────────────────────────────────────────────────────────────
for section in doc.sections:
    section.top_margin    = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin   = Cm(2.8)
    section.right_margin  = Cm(2.8)

# ── Helpers ──────────────────────────────────────────────────────────────────
def heading(text, level=1):
    p = doc.add_heading(text, level=level)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.runs[0]
    run.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    return p

def body(text):
    p = doc.add_paragraph(text)
    p.runs[0].font.size = Pt(11)
    return p

def bullet(text):
    p = doc.add_paragraph(text, style='List Bullet')
    p.runs[0].font.size = Pt(11)
    return p

def code_block(text):
    for line in text.strip().split('\n'):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(0)
        run = p.add_run(line if line else ' ')
        run.font.name  = 'Courier New'
        run.font.size  = Pt(9)
        run.font.color.rgb = RGBColor(0x24, 0x29, 0x2E)
        # grey background via shading
        pPr = p._p.get_or_add_pPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'),   'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'),  'F0F0F0')
        pPr.append(shd)
    doc.add_paragraph()

def screenshot_placeholder(label):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f'[ Capture d\'écran : {label} ]')
    run.font.size  = Pt(10)
    run.font.italic = True
    run.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
    doc.add_paragraph()

def separator():
    doc.add_paragraph('─' * 80)

# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE DE GARDE
# ═══════════════════════════════════════════════════════════════════════════════
doc.add_paragraph()
doc.add_paragraph()

t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run('DÉVELOPPEMENT D\'APPLICATIONS DISTRIBUÉES')
r.bold = True
r.font.size = Pt(16)
r.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)

doc.add_paragraph()

t2 = doc.add_paragraph()
t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r2 = t2.add_run('Rapport de Projet')
r2.bold = True
r2.font.size = Pt(20)

doc.add_paragraph()

t3 = doc.add_paragraph()
t3.alignment = WD_ALIGN_PARAGRAPH.CENTER
r3 = t3.add_run('Smart-Logistics : Plateforme de Gestion de Livraison')
r3.bold = True
r3.font.size = Pt(14)
r3.font.color.rgb = RGBColor(0x2E, 0x74, 0xB5)

doc.add_paragraph()
doc.add_paragraph()

screenshot_placeholder('Page de garde / Logo établissement')

doc.add_paragraph()

info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
info.add_run('Année universitaire : 2025 – 2026\n').font.size = Pt(11)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
#  1. INTRODUCTION
# ═══════════════════════════════════════════════════════════════════════════════
heading('1. Introduction et contexte du projet')

body(
    "Ce projet a pour objectif de concevoir et déployer une plateforme distribuée "
    "pour l'entreprise fictive « Smart-Logistics ». Cette plateforme assure la gestion "
    "des commandes clients ainsi que le suivi en temps réel des livraisons, en s'appuyant "
    "sur une architecture micro-services."
)

body(
    "Chaque micro-service est indépendant, dispose de sa propre base de données et "
    "communique avec les autres via un réseau sécurisé. L'ensemble est orchestré avec "
    "Docker Swarm pour garantir la haute disponibilité et la résilience."
)

# ═══════════════════════════════════════════════════════════════════════════════
#  2. ARCHITECTURE
# ═══════════════════════════════════════════════════════════════════════════════
heading('2. Architecture technique')

heading('2.1 Schéma d\'architecture', level=2)

body("L'architecture est composée des éléments suivants :")

bullet("Service Commandes  –  API REST (FastAPI + PostgreSQL)  –  port 8000")
bullet("Service Livraisons –  API GraphQL (Apollo Server + MongoDB)  –  port 4000")
bullet("Réseau overlay Docker (logistics-net) isolant les communications inter-services")
bullet("Portainer pour le monitoring  –  port 9000")

doc.add_paragraph()
screenshot_placeholder('Schéma d\'architecture (flux de données entre les deux services)')
doc.add_paragraph()

# ═══════════════════════════════════════════════════════════════════════════════
#  3. JUSTIFICATION DES BASES DE DONNÉES
# ═══════════════════════════════════════════════════════════════════════════════
heading('3. Justification du choix des bases de données')

heading('3.1 PostgreSQL (SQL) — Service Commandes', level=2)

body(
    "Le service Commandes manipule des données fortement structurées : identifiants clients, "
    "références produits, quantités, prix. Ces données nécessitent :"
)
bullet("Des transactions ACID : une commande est soit entièrement enregistrée, soit pas du tout.")
bullet("L'intégrité référentielle : impossibilité de créer une commande sans informations valides.")
bullet("Des requêtes complexes avec filtres et agrégations (SQL est optimal pour cela).")
body("PostgreSQL est donc le choix naturel pour garantir la cohérence des données transactionnelles.")

doc.add_paragraph()

heading('3.2 MongoDB (NoSQL) — Service Livraisons', level=2)

body(
    "Le service Livraisons gère des données hétérogènes et évolutives : statut du colis, "
    "historique GPS, informations du livreur. Ces données nécessitent :"
)
bullet("Une structure flexible : chaque livraison peut avoir un nombre variable de points GPS.")
bullet("Des lectures/écritures fréquentes en temps réel (appends de coordonnées GPS).")
bullet("Un modèle document : toutes les informations d'une livraison dans un seul document MongoDB.")
body("MongoDB offre la flexibilité et les performances nécessaires pour ce type de données dynamiques.")

# ═══════════════════════════════════════════════════════════════════════════════
#  4. SERVICES
# ═══════════════════════════════════════════════════════════════════════════════
heading('4. Description des services')

heading('4.1 Service Commandes (REST / FastAPI)', level=2)

body("Ce service expose trois endpoints REST pour gérer le cycle de vie des commandes :")

# Endpoints table
tbl = doc.add_table(rows=4, cols=3)
tbl.style = 'Table Grid'
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
headers = ['Méthode', 'Endpoint', 'Description']
for i, h in enumerate(headers):
    cell = tbl.rows[0].cells[i]
    cell.text = h
    cell.paragraphs[0].runs[0].bold = True
    cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  '1F497D')
    tcPr.append(shd)

rows_data = [
    ('GET',    '/orders',        'Retourne la liste de toutes les commandes'),
    ('POST',   '/orders',        'Crée une nouvelle commande'),
    ('DELETE', '/orders/{id}',   'Supprime une commande par son identifiant'),
]
for i, (m, ep, desc) in enumerate(rows_data, start=1):
    tbl.rows[i].cells[0].text = m
    tbl.rows[i].cells[1].text = ep
    tbl.rows[i].cells[2].text = desc

doc.add_paragraph()

heading('4.2 Service Livraisons (GraphQL / Apollo Server)', level=2)

body("Ce service expose une interface GraphQL avec les opérations suivantes :")

bullet("Queries : deliveries, delivery(id), deliveryByOrder(orderId), gpsHistory(deliveryId)")
bullet("Mutations : createDelivery, updateStatus, addGpsCoordinate, deleteDelivery")
bullet("Statuts possibles : PENDING → PICKED_UP → IN_TRANSIT → DELIVERED / FAILED")

# ═══════════════════════════════════════════════════════════════════════════════
#  5. DOCKERISATION
# ═══════════════════════════════════════════════════════════════════════════════
heading('5. Dockerisation et déploiement')

heading('5.1 Structure du projet', level=2)

code_block("""\
smart-logistics/
├── services-commandes/
│   ├── main.py              ← API REST FastAPI
│   ├── requirements.txt
│   └── Dockerfile
├── services-livraisons/
│   ├── index.js             ← API GraphQL Apollo Server
│   ├── package.json
│   └── Dockerfile
├── docker-stack.yml         ← Stack Docker Swarm
└── README.md""")

heading('5.2 Optimisation des images Docker', level=2)

bullet("Service Commandes : image python:3.12-slim (légère, sans outils inutiles).")
bullet("Service Livraisons : image node:20-alpine (très légère, basée sur Alpine Linux).")
bullet("Installation des dépendances uniquement en production (--omit=dev / --no-cache-dir).")

heading('5.3 Configuration Docker Swarm (docker-stack.yml)', level=2)

body("Les points clés de la configuration :")
bullet("3 replicas pour chaque service applicatif (commandes et livraisons).")
bullet("Stratégie de mise à jour : parallelism=1, delay=10s (rolling update sans coupure).")
bullet("Réseau overlay logistics-net pour isoler les communications inter-services.")
bullet("Portainer déployé uniquement sur le nœud manager (contrainte de placement).")
bullet("Volumes persistants pour PostgreSQL et MongoDB.")

# ═══════════════════════════════════════════════════════════════════════════════
#  6. PROCÉDURE DE DÉPLOIEMENT
# ═══════════════════════════════════════════════════════════════════════════════
heading('6. Procédure de déploiement')

heading('Étape 1 — Construire les images Docker', level=2)
code_block("""\
# Depuis la racine du projet
docker build -t smart-logistics/commandes:latest ./services-commandes
docker build -t smart-logistics/livraisons:latest ./services-livraisons""")

heading('Étape 2 — Initialiser Docker Swarm', level=2)
code_block("docker swarm init")
body("Cette commande transforme la machine en nœud manager du Swarm.")

heading('Étape 3 — Déployer la Stack', level=2)
code_block("docker stack deploy -c docker-stack.yml smart-logistics")

heading('Étape 4 — Vérifier les services', level=2)
code_block("""\
# Liste des services avec leur nombre de replicas
docker stack services smart-logistics

# Détail des conteneurs (nœud, état, erreurs éventuelles)
docker stack ps smart-logistics""")

screenshot_placeholder('Résultat de "docker stack services smart-logistics" montrant 3/3 replicas')

# ═══════════════════════════════════════════════════════════════════════════════
#  7. TESTS DES APIs
# ═══════════════════════════════════════════════════════════════════════════════
heading('7. Tests des APIs')

heading('7.1 Service Commandes — Tests REST', level=2)

body('Vérification du bon fonctionnement du service :')
code_block("curl http://localhost:8000/health")
screenshot_placeholder('Réponse health check : {"status":"ok","service":"commandes"}')

body('Création de deux commandes :')
code_block("""\
curl -X POST http://localhost:8000/orders \\
  -H "Content-Type: application/json" \\
  -d '{"customer_name":"Alice Dupont","product_name":"Laptop Dell","quantity":2,"price":1299.99}'

curl -X POST http://localhost:8000/orders \\
  -H "Content-Type: application/json" \\
  -d '{"customer_name":"Fabrice Martin","product_name":"Imprimante HP","quantity":1,"price":349.99}'""")

screenshot_placeholder('Réponses JSON des deux commandes créées avec leurs IDs')

body('Récupération de toutes les commandes :')
code_block("curl http://localhost:8000/orders")
screenshot_placeholder('Liste JSON des commandes en base PostgreSQL')

body('Suppression d\'une commande :')
code_block("curl -X DELETE http://localhost:8000/orders/1")
screenshot_placeholder('Code HTTP 204 (suppression réussie)')

heading('7.2 Service Livraisons — Tests GraphQL', level=2)

body('Création d\'une livraison :')
code_block("""\
curl -X POST http://localhost:4000/graphql \\
  -H "Content-Type: application/json" \\
  -d '{"query":"mutation { createDelivery(orderId: \\"2\\", driverName: \\"Bob Martin\\") { id orderId status driverName } }"}'""")
screenshot_placeholder('Réponse GraphQL : livraison créée avec ID MongoDB')

body('Mise à jour du statut :')
code_block("""\
curl -X POST http://localhost:4000/graphql \\
  -H "Content-Type: application/json" \\
  -d '{"query":"mutation { updateStatus(id: \\"<ID>\\", status: \\"IN_TRANSIT\\") { id status updatedAt } }"}'""")
screenshot_placeholder('Réponse : statut mis à jour à IN_TRANSIT')

body('Ajout d\'une coordonnée GPS :')
code_block("""\
curl -X POST http://localhost:4000/graphql \\
  -H "Content-Type: application/json" \\
  -d '{"query":"mutation { addGpsCoordinate(deliveryId: \\"<ID>\\", latitude: 48.8566, longitude: 2.3522) { id gpsHistory { latitude longitude timestamp } } }"}'""")
screenshot_placeholder('Réponse : historique GPS avec coordonnées Paris enregistrées')

body('Consultation de l\'historique complet :')
code_block("""\
curl -X POST http://localhost:4000/graphql \\
  -H "Content-Type: application/json" \\
  -d '{"query":"{ delivery(id: \\"<ID>\\") { orderId status driverName gpsHistory { latitude longitude timestamp } } }"}'""")
screenshot_placeholder('Historique complet GPS de la livraison')

# ═══════════════════════════════════════════════════════════════════════════════
#  8. MONITORING — PORTAINER
# ═══════════════════════════════════════════════════════════════════════════════
heading('8. Monitoring avec Portainer')

body(
    "Portainer est intégré à la stack et accessible à l'adresse http://localhost:9000. "
    "Il permet de visualiser en temps réel l'état des services, des conteneurs, des logs "
    "et des nœuds du Swarm."
)

bullet("Accès : http://localhost:9000")
bullet("Créer un compte administrateur au premier accès.")
bullet("Cliquer sur « Get Started » puis sélectionner l'environnement local.")

screenshot_placeholder('Portainer — Dashboard principal avec les 5 services de la stack')
screenshot_placeholder('Portainer — Vue détaillée des services-commandes avec 3 replicas actifs')
screenshot_placeholder('Portainer — Vue détaillée des services-livraisons avec 3 replicas actifs')

# ═══════════════════════════════════════════════════════════════════════════════
#  9. TEST DE RÉSILIENCE
# ═══════════════════════════════════════════════════════════════════════════════
heading('9. Test de résilience')

body(
    "Ce test démontre que Docker Swarm recrée automatiquement un conteneur après sa "
    "suppression forcée, garantissant la continuité du service."
)

heading('Étape 1 — Lister les conteneurs du service', level=2)
code_block("docker ps | grep commandes")
screenshot_placeholder('Liste des 3 conteneurs du service commandes en cours d\'exécution')

heading('Étape 2 — Supprimer un conteneur manuellement', level=2)
code_block("docker rm -f <CONTAINER_ID>")

heading('Étape 3 — Vérifier que le service répond toujours', level=2)
code_block("curl http://localhost:8000/orders")
screenshot_placeholder('Réponse HTTP 200 : le service reste disponible malgré la perte d\'un conteneur')

heading('Étape 4 — Vérifier que Swarm a recréé le conteneur', level=2)
code_block("docker service ps smart-logistics_services-commandes")
screenshot_placeholder('Ancien conteneur en "Shutdown", nouveau conteneur en "Running" — Swarm a auto-réparé')

body(
    "Résultat : le service est resté disponible pendant toute la durée du test grâce aux "
    "2 replicas restants. Docker Swarm a automatiquement recréé le conteneur manquant "
    "pour revenir à l'état souhaité de 3 replicas."
)

# ═══════════════════════════════════════════════════════════════════════════════
#  10. CONCLUSION
# ═══════════════════════════════════════════════════════════════════════════════
heading('10. Conclusion')

body(
    "Ce projet a permis de mettre en œuvre une architecture micro-services complète et "
    "résiliente pour la plateforme Smart-Logistics. Les principaux enseignements sont :"
)

bullet(
    "La séparation des responsabilités entre les services simplifie la maintenance "
    "et permet de faire évoluer chaque composant indépendamment."
)
bullet(
    "Le choix de la base de données doit être guidé par la nature des données : "
    "SQL pour les données transactionnelles structurées, NoSQL pour les données "
    "flexibles et temps réel."
)
bullet(
    "Docker Swarm simplifie l'orchestration et assure automatiquement la haute "
    "disponibilité grâce aux replicas et à la politique de redémarrage."
)
bullet(
    "Portainer offre une visibilité complète sur l'infrastructure sans avoir à "
    "maîtriser toutes les commandes Docker en ligne de commande."
)

# ═══════════════════════════════════════════════════════════════════════════════
#  Save
# ═══════════════════════════════════════════════════════════════════════════════
output_path = r"c:/Users/HP EliteBook/Desktop/TEST/EXAMEN/Rapport_Smart_Logistics.docx"
doc.save(output_path)
print(f"Document généré : {output_path}")
