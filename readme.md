Contexte du projet

L’entreprise YouExpress, spécialisée dans la livraison de colis à l’échelle nationale au Maroc, souhaite mettre en place une solution informatique afin de moderniser et automatiser la gestion de ses opérations logistiques.

Actuellement, la gestion des livraisons repose sur des outils manuels tels que des fichiers Excel et des supports papier. Cette approche limite l’efficacité opérationnelle et génère plusieurs contraintes techniques et organisationnelles, notamment des erreurs de saisie, une faible fiabilité des données, des retards dans le traitement des colis et une absence de suivi en temps réel.

Dans ce contexte, le projet vise à concevoir et développer une application centralisée permettant de structurer les données logistiques, d’automatiser les flux de livraison et d’offrir une meilleure visibilité sur l’état des colis pour les différents acteurs du système.
Objectifs

    Centraliser la gestion des clients expéditeurs, destinataires, colis, livreurs et zones de livraison.
    Suivre le flux d’un colis : création, collecte, stockage, transit, livraison.
    Permettre la recherche et le filtrage des colis (statut, zone, ville, priorité).
    Conserver un historique complet de chaque colis.
    Fournir une API REST documentée.
    Offrir un support client via un chatbot intégré à l’application.

Utilisateurs

    Gestionnaire logistique : supervise toutes les opérations, planifie les tournées, gère les livreurs et le stock.
    Livreur : consulte ses colis assignés et suit sa tournée.
    Client expéditeur : crée des demandes de livraison et reçoit des notifications sur l’état de ses colis.
    Destinataire : reçoit le colis et peut suivre sa livraison.

User Stories

Client expéditeur

    Je veux créer une demande de livraison pour envoyer un colis à un destinataire.
    Je veux consulter la liste de mes colis en cours et livrés pour suivre mes envois.
    Je veux poser mes questions à un chatbot de support (fonctionnement du service, signification des statuts, démarches) pour obtenir une réponse rapide.

Destinataire

    Je veux consulter le statut de colis qui me sont destinés afin de savoir quand les recevoir.
    Je veux poser mes questions à un chatbot de support pour obtenir une réponse rapide sur la réception de mon colis.

Livreur

    Je veux voir la liste de mes colis assignés, avec leurs et zones.
    Je veux mettre à jour le statut des colis au fur et à mesure de la collecte et de la livraison.

Gestionnaire logistique

    Je veux créer un colis en renseignant les informations du client, du destinataire, le poids, la zone, afin de lancer le processus de livraison.
    Je veux consulter la liste de tous les colis, afin de suivre l’état global des livraisons.
    Je veux assigner un colis à un livreur, afin de organiser et planifier les tournées de livraison.
    Je veux filtrer les colis par statut et par zone, afin de retrouver rapidement les informations pertinentes.
    Je veux modifier ou supprimer un colis, afin de corriger des informations erronées ou obsolètes.

Tables principales

    ClientExpéditeur : id, nom, prénom, email, téléphone, adresse
    Destinataire : id, nom, prénom, email, téléphone, adresse
    Livreur : id, nom, prénom, téléphone, véhicule, zoneAssignée
    Colis : id, description, poids, statut (créé, collecté, en stock, en transit, livré), idLivreur, idClientExpéditeur, idDestinataire, idZone, villeDestination
    Zone : id, nom, codePostal (pour organiser les tournées par villes)
    HistoriqueStatut: id, idColis, ancienStatut, nouveauStatut, timestamp, idLivreur

Règle métier : chaque création de colis et chaque changement de statut ajoute automatiquement une ligne dans HistoriqueStatut.
Exigences techniques

Technologies et outils

    FastAPI pour l’API REST
    Pydantic 2 pour la validation et la conversion des données (schémas d’entrée et de sortie)
    SQLAlchemy 2 comme ORM
    PostgreSQL comme base de données
    Alembic pour créer et faire évoluer la base de données (migrations)
    Mapping explicite : fonctions dédiées dans un fichier mapper.py par module (modèle SQLAlchemy → schéma Pydantic)
    Injection de dépendances avec Depends()
    Documentation OpenAPI / Swagger générée automatiquement par FastAPI (/docs)
    Logs avec le module logging de Python (actions importantes : création, affectation, changement de statut)
    Pagination et tri pour toutes les listes importantes
    Configuration via fichier .env (pydantic-settings), versioning Git/GitHub, suivi Jira
    Chatbot de support client : consommation d’un modèle déjà déployé via son API REST, avec un client HTTP (httpx)

Architecture

    Architecture monolithique modulaire, organisée par fonctionnalité (feature-based) avec une Clean Architecture légère : Router → Service → Repository → Base de données. Chaque module est autonome et contient ses propres routes, schémas, modèles, repository, service et mapper.

Contraintes et bonnes pratiques

    Respect de la séparation en couches : un router ne contient aucune logique métier et un repository ne contient aucune règle métier.
    Gestion centralisée des exceptions (exceptions métier personnalisées et handlers globaux).
    Réponses d’erreur cohérentes (code HTTP adapté et message clair).
    Respect de la PEP 8, typage des fonctions, noms explicites et packaging lisible.
    Aucun secret dans le dépôt : utiliser .env et fournir un .env.example.