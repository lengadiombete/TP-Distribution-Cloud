TP10 – Objets Distants avec Pyro5

Auteur

Michael LENGADIO MBETE
Université Euromed de Fès (UEMF)
Cycle Ingénieur – Cybersécurité

Objectif

L’objectif de ce TP est de découvrir la programmation distribuée avec Pyro5 (Python Remote Objects).

Le projet met en œuvre un modèle client/serveur permettant à un client distant d’accéder à des objets hébergés sur un serveur via RPC (Remote Procedure Call).

Technologies utilisées

 Python 3
 Pyro5
 Name Server Pyro5

Architecture

Client Pyro5
      │
      ▼
 Name Server
      │
      ▼
DocumentService
      │
      ▼
Documents stockés sur le serveur

Fonctionnement

Serveur

Le serveur expose un objet distant nommé DocumentService.

Fonctions disponibles :

* list_documents()
* get_document_content(doc_id)

Client

Le client :

* se connecte au Name Server
* recherche le service distant
* récupère la liste des documents
* affiche le contenu d’un document

Résultats obtenus

 Création du service distant

 Enregistrement dans le Name Server

 Connexion du client au serveur

 Consultation des documents à distance

 Communication distribuée fonctionnelle

Compétences acquises

* RPC (Remote Procedure Call)
* Architecture client/serveur
* Objets distribués
* Middleware Pyro5
* Communication réseau en Python

Conclusion

Ce TP a permis de comprendre les principes fondamentaux des systèmes distribués et des objets distants. Grâce à Pyro5, il est possible d’exposer des services accessibles à distance tout en conservant une programmation simple orientée objet.