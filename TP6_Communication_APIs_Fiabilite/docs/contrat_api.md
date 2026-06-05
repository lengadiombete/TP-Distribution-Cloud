# L1 - Contrat d'API

## Auth Service

| Methode | Endpoint | Payload | Reponse OK | Erreurs | Idempotence | Securite |
|---|---|---|---|---|---|---|
| POST | /api/v1/auth/login | username, password | 200 + token | 400, 401, 429, 500 | Non | HTTPS, rate limiting |
| GET | /api/v1/auth/verify | Header Authorization | 200 + valid=true | 401, 403 | Oui | Token Bearer |
| POST | /api/v1/auth/logout | Header Authorization | 204 | 401 | Oui | Invalidation token |

## Document Service

| Methode | Endpoint | Payload | Reponse OK | Erreurs | Idempotence | Securite |
|---|---|---|---|---|---|---|
| POST | /api/v1/documents | title, content, tags | 201 + document | 400, 401, 409, 500 | Non, sauf Idempotency-Key | Validation, token |
| GET | /api/v1/documents | page, per_page | 200 + liste paginee | 401, 429, 500 | Oui | Pagination obligatoire |
| GET | /api/v1/documents/{id} | - | 200 + document | 401, 404 | Oui | Controle d'acces |
| PUT | /api/v1/documents/{id} | title, content, tags | 200 + document | 400, 401, 404, 409 | Oui | Controle proprietaire |
| DELETE | /api/v1/documents/{id} | - | 204 | 401, 403, 404 | Oui | Role admin/proprietaire |

## Search Service

| Methode | Endpoint | Payload | Reponse OK | Erreurs | Idempotence | Securite |
|---|---|---|---|---|---|---|
| GET | /api/v1/search?q=mot | query, page | 200 + resultats | 400, 401, 429, 503 | Oui | Limite taille query |
