# L3 - Matrice de securite

| Surface | Menace | Impact | Controle | Priorite |
|---|---|---|---|---|
| Auth Service | Brute force login | Compromission de compte | Rate limiting, verrouillage temporaire | Critique |
| Auth Service | Vol de token | Acces non autorise | Expiration courte, rotation, revocation | Critique |
| Document Service | Injection dans contenu/titre | Corruption ou XSS | Validation, echappement, taille max | Elevee |
| Document Service | Acces a un document d'autrui | Fuite de donnees | Autorisation par proprietaire/role | Critique |
| Search Service | Query trop grande | Denial of Service | Limite longueur, timeout, pagination | Elevee |
| API Gateway | MITM | Vol de donnees | HTTPS obligatoire | Critique |
| Logs | Donnees sensibles loggees | Fuite d'informations | Masquage tokens/mots de passe | Elevee |

## Gestion du token

1. Generation apres login reussi.
2. Transmission dans l'en-tete `Authorization: Bearer <token>`.
3. Verification a chaque requete protegee.
4. Expiration automatique apres une duree limitee.
5. Revocation lors du logout ou en cas d'incident.
