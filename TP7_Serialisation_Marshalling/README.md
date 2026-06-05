# TP7 - Sérialisation et Marshalling en Python

## Objectif
Ce TP présente la sérialisation, la désérialisation, le marshalling et l'unmarshalling dans un contexte d'applications réparties. Le travail couvre JSON, Protobuf, validation stricte, versioning et sécurité contre la désérialisation non sécurisée.

## Contenu du dépôt

```text
TP7_Serialisation_Marshalling/
├── README.md
├── requirements.txt
├── docs/
│   └── compte_rendu_tp7.pdf
└── src/
    ├── document_contract.py
    ├── versioning_json.py
    ├── document.proto
    ├── protobuf_demo.py
    └── hmac_integrity.py
```

## TP7.1 - Contrat JSON + validation stricte
Le fichier `src/document_contract.py` contient :
- les dataclasses `Document` et `UserPublic` ;
- la sérialisation JSON ;
- la désérialisation avec validation stricte ;
- l'exclusion des champs sensibles ;
- des tests valides et invalides.

Exécution :

```bash
cd src
python document_contract.py
```

## TP7.2 - Versioning JSON
Le fichier `src/versioning_json.py` implémente un lecteur v2 compatible avec les payloads v1.

Stratégie choisie : les champs inconnus sont tolérés pour la compatibilité, mais ils ne sont pas stockés ni réémis.

Exécution :

```bash
cd src
python versioning_json.py
```

## TP7.3 - Protobuf
Le fichier `src/document.proto` décrit le contrat Protobuf.

Installation :

```bash
pip install -r requirements.txt
```

Compilation :

```bash
cd src
python -m grpc_tools.protoc -I. --python_out=. document.proto
```

Exécution :

```bash
python protobuf_demo.py
```

## TP7.4 - Politique pickle
La politique de sécurité est détaillée dans le compte rendu PDF. Résumé :
- `pickle` est interdit pour toute entrée réseau ou non fiable ;
- JSON + validation ou Protobuf + schéma sont privilégiés ;
- les payloads inter-services doivent être protégés par TLS, HMAC et validation stricte.

## Lab sécurité - HMAC
Le fichier `src/hmac_integrity.py` montre comment signer un payload JSON et vérifier son intégrité.

```bash
cd src
python hmac_integrity.py
```

## Captures d'écran

### Validation du contrat JSON
![Validation](screenshots/execution_document_contract.png)

### Gestion du versioning
![Versioning](screenshots/execution_versioning_json.png)

### Vérification HMAC
![HMAC](screenshots/execution_hmac_integrity.png)

## Conclusion
Le TP montre que la sérialisation n'est pas seulement un problème de format. Elle nécessite un contrat clair, une validation stricte, une gestion du versioning et des contrôles de sécurité adaptés.
