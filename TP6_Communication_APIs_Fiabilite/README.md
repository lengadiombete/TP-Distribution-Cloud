# TP6 - Communication, APIs et Fiabilite

## Description
Ce TP porte sur la communication entre services dans un système distribué, la conception d'API et les mécanismes de fiabilité : timeout, retry, backoff exponentiel, jitter et circuit breaker.

Le fil rouge est un système de gestion documentaire distribué avec :
- Auth Service
- Document Service
- Search Service
- API Gateway

## Objectifs
- Définir un contrat d'API clair.
- Tester des appels HTTP avec timeout.
- Appliquer une politique de retry avec backoff exponentiel.
- Comprendre l'idempotence pour éviter les doublons.
- Identifier les risques de sécurité d'une API.

## Structure du projet

```text
TP6_Communication_APIs_Fiabilite/
├── docs/
│   ├── compte_rendu_tp6.pdf
│   ├── contrat_api.md
│   ├── politiques_fiabilite.md
│   └── matrice_securite.md
├── screenshots/
│   └── .gitkeep
├── src/
│   ├── api_server.py
│   ├── reliable_client.py
│   ├── circuit_breaker.py
│   └── demo_scenarios.py
├── README.md
└── requirements.txt
```

## Execution dans VS Code

Ouvrir le dossier dans VS Code puis ouvrir un terminal.

### 1. Lancer le serveur API

```bash
cd src
python api_server.py
```

Le serveur démarre sur :

```text
http://localhost:8000
```

### 2. Lancer les tests client

Dans un deuxieme terminal :

```bash
cd src
python reliable_client.py
```

### 3. Lancer les scénarios de fiabilite

```bash
python demo_scenarios.py
```

## Endpoints principaux

| Service | Methode | Endpoint | Description |
|---|---|---|---|
| Auth | POST | `/api/v1/auth/login` | Authentifier un utilisateur |
| Auth | GET | `/api/v1/auth/verify` | Verifier un token |
| Documents | POST | `/api/v1/documents` | Creer un document |
| Documents | GET | `/api/v1/documents` | Lister les documents |
| Documents | GET | `/api/v1/documents/{id}` | Recuperer un document |
| Search | GET | `/api/v1/search?q=...` | Rechercher un document |

## Captures d'ecran
Ajoute ici les captures après execution :

```md
![Serveur lance](screenshots/serveur_lance.png)
![Client retry](screenshots/client_retry.png)
![Circuit breaker](screenshots/circuit_breaker.png)
```

## Auteur
Michael LENGADIO MBETE  
Universite Euromed de Fes  
Cycle Ingenieur Cybersecurite
