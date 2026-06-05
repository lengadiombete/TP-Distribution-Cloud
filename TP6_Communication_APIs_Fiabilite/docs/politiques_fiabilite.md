# L2 - Politiques de fiabilite

## Politique par service

| Service | Timeout | Retries | Backoff | Codes retryables | Idempotency-Key |
|---|---:|---:|---|---|---|
| Auth login | 5s | 1 | 1s + jitter | 502, 503, 504 | Non |
| Auth verify | 3s | 2 | 0.5s + jitter | 502, 503, 504 | Non |
| Documents GET | 10s | 2 | 1s + jitter | 500, 502, 503, 504 | Non |
| Documents POST | 15s | 0 | Aucun retry automatique | Aucun | Oui |
| Search query | 8s | 2 | 1s + jitter | 502, 503 | Non |

## Analyse des scenarios

| Scenario | Risque principal | Politique appliquee | Justification |
|---|---|---|---|
| S1 - Latence elevee | Blocage client et effet cascade | Timeout 10s + circuit breaker si echecs repetes | Evite que le client reste bloque indefiniment |
| S2 - Serveur intermittent | Echecs temporaires 503 | Retry 2 fois avec backoff et jitter | Les erreurs sont transitoires pendant le deploiement |
| S3 - Duplication POST | Creation de deux documents identiques | Idempotency-Key + pas de retry automatique | Les operations d'ecriture ne doivent pas etre rejouees aveuglement |
