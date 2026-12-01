---
title: "Indeed Case Study"
date: 2026-12-01
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Faws.amazon.com%2Fsolutions%2Fcase-studies%2Findeed-s3-tables-case-study%2F%3Ftrk=d84fa3fb-e078-410a-bce6-8270df6b652b/1/010001a22c28abbb-c29c9120-d268-4970-a5dc-b8f486f1e8ca-000000/4kldt62Q5fjBxLGxgrBStgaYcYXREtQE_YGPJfOX9zY=452"
keywords: ["data lake", "Apache Iceberg", "Amazon S3 Tables", "AWS", "migration cloud", "gouvernance des données"]
theme: "Data"
tone: "news"
used_in: ["2026-12-01"]
---

## Résumé
Indeed a migré son data lake de 101 pétaoctets vers Apache Iceberg sur Amazon S3 Tables, après avoir déjà basculé entièrement vers AWS suite à une tempête de glace ayant menacé son datacenter d'Austin. Le passage d'un format Hive/ORC auto-géré à S3 Tables permet à Indeed d'automatiser la maintenance d'Iceberg (compaction, gestion des snapshots, nettoyage des fichiers orphelins), de simplifier la gouvernance sur 18 000 jeux de données et 530 millions d'objets S3, et de soutenir 190 000 requêtes quotidiennes sans interruption. L'entreprise anticipe plus de 1 000 heures d'ingénierie économisées par an et 10 % d'économies de coûts par rapport à son ancienne infrastructure. Cette modernisation vise aussi à préparer le data lake pour des usages pilotés par l'IA, notamment l'interrogation en langage naturel et l'accès par des agents IA.

## Points clés
- Migration d'un data lake de 101 pétaoctets de Hive/ORC vers Apache Iceberg sur Amazon S3 Tables.
- Plus de 1 000 heures de développement économisées par an et 10 % de réduction des coûts par rapport au data lake d'origine.
- Les politiques de ressources au niveau de la table remplacent le tagging individuel de 530 millions d'objets S3, rendant les changements de politique quasi instantanés au lieu de plus de 10 heures.
- S3 Tables offre une maintenance entièrement gérée (compaction, expiration des snapshots, suppression des fichiers non référencés) et un débit transactionnel multiplié par 10, éliminant les incidents de limitation de débit.
- Stratégie de double catalogue reliant S3 Tables au AWS Glue Data Catalog existant, permettant une bascule progressive compatible avec les quatre moteurs de requête d'Indeed, dont Athena.
- La modernisation des données positionne Indeed pour des cas d'usage IA : interrogation en langage naturel et accès des agents IA au data lake via un modèle sémantique.

## Analyse approfondie
# Indeed modernise un data lake à l'échelle du pétaoctet grâce à Amazon S3 Tables

En migrant son data lake de 101 pétaoctets vers Apache Iceberg sur Amazon S3 Tables, Indeed va économiser plus de 1 000 heures d'ingénierie par an, libérant du temps pour l'innovation grâce à une architecture managée et ouverte.

## Bénéfices

- heures de développement récupérées annuellement
- 1 000+

- économies de coûts annuelles réalisées par rapport au data lake d'origine
- 10 %

## Vue d'ensemble

Indeed, le site d'emploi n°1 mondial et un leader mondial de la mise en relation et du recrutement, connecte 685 millions de profils de chercheurs d'emploi avec plus de 3,5 millions d'employeurs dans le monde, répartis dans 60 pays. Les données sont le moteur de chaque mise en relation, alimentant les modèles de machine learning et les systèmes d'IA qui aident à associer les bonnes personnes aux bonnes opportunités. Mais alors que le data lake d'Indeed atteignait l'échelle du pétaoctet, la charge opérationnelle de sa maintenance menaçait de dépasser la capacité d'innovation de l'équipe. En migrant vers Amazon S3 Tables, Indeed élimine des milliers d'heures de maintenance manuelle, simplifie la gouvernance sur 18 000 jeux de données, et positionne son infrastructure de données pour soutenir la prochaine génération de mise en relation emploi pilotée par l'IA, tout en maintenant 190 000 requêtes par jour sans interruption.

## À propos d'Indeed

Plus de personnes trouvent un emploi sur Indeed que n'importe où ailleurs. En tant que site d'emploi n°1 mondial (Comscore, Total Visits, mars 2026), Indeed est une plateforme de recrutement mondiale connectant plus de 685 millions de profils de chercheurs d'emploi avec 3,5 millions d'employeurs dans plus de 60 pays. Indeed utilise l'IA et les données en temps réel pour mettre en relation les personnes avec des opportunités pertinentes et aider les employeurs à recruter plus rapidement.

### Opportunité | Faire évoluer une place de marché de l'emploi pilotée par les données sur AWS

La mission d'Indeed est d'aider les gens à trouver un emploi. Derrière chaque résultat de recherche, chaque recommandation de mise en relation et chaque insight propulsé par l'IA, se trouve un data lake qui sert des milliers d'utilisateurs internes uniques exécutant 190 000 requêtes par jour à travers des équipes couvrant le développement produit, le marketing, les ventes et la data science. « Les données sont primordiales pour notre mission, à la fois directement et indirectement », explique Chris Voss, directeur de la plateforme de données chez Indeed. « Directement, nous avons besoin de données de haute qualité avec de nombreux signaux différents pour nos algorithmes de mise en relation. Indirectement, nous en avons besoin pour les tests A/B, le reporting financier, l'analyse marketing et nos organisations commerciales. Nous démocratisons l'accès aux données car nous pensons que cela a fait une différence matérielle dans le succès d'Indeed. »

### Défi | Une tempête de glace soudaine a forcé Indeed à repenser toute son infrastructure de données

Indeed a choisi de passer d'une infrastructure cloud hybride à un hébergement 100 % sur Amazon Web Services (AWS) après qu'une violente tempête de glace a presque mis hors service le datacenter de l'entreprise à Austin, au Texas, menaçant la continuité de l'activité. « Nous sommes passés de 'nous ne pouvons pas nous permettre de migrer vers le cloud' à 'si le réseau électrique du Texas tombait en panne pendant un mois, nous serions en faillite' », se souvient David Schwartz, responsable d'ingénierie chez Indeed. « Soudainement, la résilience est devenue une priorité absolue pour nous. » L'entreprise a migré toute son infrastructure Hadoop sur site vers AWS, incluant Amazon S3 pour le stockage, Amazon EMR avec Apache Spark pour le traitement big data, AWS Glue Data Catalog pour la gestion des métadonnées, et Amazon Athena pour les requêtes serverless. Une migration initiale « lift-and-shift » a donné à Indeed la redondance, la scalabilité et la tranquillité d'esprit nécessaires pour croître sans les limitations du matériel physique.

À la mi-2023, la migration était terminée, mais les besoins en données d'Indeed avaient déjà dépassé le format Hive/ORC historique qu'elle avait emporté vers le cloud. Les équipes de data science réécrivaient des années de données plusieurs fois par jour, car le modèle d'écriture unique de Hive nécessitait de réécrire des partitions entières pour une simple mise à jour d'une seule ligne. Les requêtes sur des tables comportant des milliers de partitions prenaient des heures. Les changements de schéma nécessitaient de supprimer des tables entières et de les recharger depuis zéro. Le passage des données vers Apache Iceberg sur Amazon S3 a apporté l'évolution de schéma, l'élagage de partitions, l'interopérabilité multi-moteurs et les mises à jour au niveau des lignes, transformant des réécritures complètes de tables coûteuses en opérations légères sur snapshots. S3 a fourni une durabilité et une disponibilité inégalées, ainsi que la capacité de stocker quasiment n'importe quel volume de données.

### Solution | Adopter Amazon S3 Tables pour éliminer le travail indifférencié à l'échelle du pétaoctet

Indeed a commencé à exécuter Iceberg sur Amazon S3 fin 2023, mais l'exploitation du format à grande échelle s'est révélée plus difficile que son adoption. L'équipe a construit une application de maintenance personnalisée utilisant des jobs Spark sur un cluster Amazon EMR pour gérer la compaction, l'expiration des snapshots et la suppression des fichiers orphelins. L'application exécutait 200 000 jobs Spark par mois, consommait plus de 1 000 heures de développement par an en maintenance, et ne parvenait toujours pas à suivre le rythme des systèmes à forte vélocité d'écriture. « Obtenir une maintenance qui ne soit pas seulement rentable, mais aussi suffisamment rapide pour suivre certains systèmes, est une tâche d'ingénierie difficile », explique Schwartz. « Nous en sommes arrivés au point où notre propre maintenance d'Iceberg prenait trop de temps. En tant que manager, je préfère largement compter sur AWS pour résoudre ce défi. »

Lorsque AWS a introduit Amazon S3 Tables, l'équipe d'Indeed en a immédiatement perçu le potentiel. S3 Tables est spécifiquement conçu pour le stockage Apache Iceberg, fournissant la compaction automatisée, la gestion des snapshots et le nettoyage des fichiers non référencés en tant que capacités entièrement gérées. Après avoir mené une analyse coûts-bénéfices, Indeed a choisi Amazon S3 Tables plutôt qu'un Iceberg auto-géré pour trois raisons : une maintenance automatisée éliminant le besoin d'une infrastructure Spark personnalisée, des politiques de ressources au niveau de la table remplaçant le tagging par objet sur 530 millions d'objets, et une augmentation intégrée de 10x du débit transactionnel résolvant les incidents de limitation de débit ayant causé plusieurs pannes de haute sévérité. « La politique de ressources au niveau de la table change tout », déclare Venkatesh, Tech Lead de l'équipe Data Lake chez Indeed. « Auparavant, nous taguions individuellement chacun de nos 530 millions d'objets S3 lors de l'ingestion. Maintenant, nous définissons une seule politique sur la table. Si une politique change, nous la mettons à jour en quelques microsecondes au lieu de retaguer des millions d'objets, ce qui dans certains cas avait pris plus de 10 heures pour une seule table. »

La migration d'Indeed d'un Iceberg auto-géré vers S3 Tables utilise une stratégie de liaison à double catalogue qui connecte le catalogue S3 Tables au AWS Glue Data Catalog existant d'Indeed. Cette approche maintient une compatibilité totale avec les quatre moteurs de requête de l'entreprise, dont Athena, tout en permettant une bascule progressive qui maintient le volume de requêtes quotidien sans interruption.

Indeed apprécie également que S3 Tables propose S3 Intelligent-Tiering et la réplication automatique, qui ont remplacé une stratégie de sauvegarde complexe stockant chaque réécriture de partition dans Amazon S3 Glacier Deep Archive. La nouvelle approche maintient 30 jours de snapshots non courants dans une réplique vivante, permettant une récupération à un point précis dans le temps sans le coût et la complexité des jobs de réplication par lots.

### Résultat | Construire une fondation de données prête pour l'IA pour aider plus de personnes à trouver un emploi

La migration d'Indeed vers S3 Tables produit déjà des résultats mesurables. L'entreprise s'attend à éliminer plus de 1 000 heures de développement annuelles auparavant consacrées à la maintenance d'Iceberg, à récupérer quatre mois-développeur pour du travail produit, et à réaliser 10 % d'économies de coûts par rapport à son data lake existant en supprimant la surcharge de calcul des jobs de compaction auto-gérés. Indeed prévoit également de simplifier ses pipelines de données en écrivant directement dans S3 Tables, éliminant les copies de données dupliquées et réduisant le coût de la réplication. L'intégration de nouvelles équipes productrices de données devrait passer d'une journée complète de configuration manuelle à quelques minutes. La reclassification de sécurité, qui nécessitait auparavant de retaguer des millions d'objets sur plusieurs semaines, ne prendra désormais qu'une seule mise à jour de politique sur 18 000 jeux de données.

« Disposer d'une solution gérée qui est effectivement l'expert de la gestion d'Iceberg, plutôt que de devoir posséder cette expertise nous-mêmes, la maintenir, la faire évoluer avec l'écosystème, les avantages sont clairs », déclare Schwartz.

Cette modernisation des données positionne Indeed pour ce qui vient ensuite. L'entreprise a construit un outil interne d'interrogation de données en langage naturel propulsé par l'IA et commence à exploiter la modélisation sémantique pour rendre son data lake accessible aux agents IA. Le rôle d'Iceberg comme format de premier plan pour les modèles sémantiques et son interopérabilité entre les moteurs signifient que chaque jeu de données migré vers S3 Tables devient immédiatement disponible pour ces nouveaux workflows pilotés par l'IA. « Alors que nous mettons en place Iceberg et le catalogue REST, nos clients auront accès à toutes les données, partout où ils le souhaitent », déclare Voss. « Je veux voir comment l'entreprise transforme cela en meilleurs résultats pour les chercheurs d'emploi et les employeurs. »

Pour Indeed, le chemin parcouru depuis un cluster Hadoop sur site à Austin jusqu'à un data lake géré et prêt pour l'IA sur AWS est plus qu'une migration technique. C'est l'infrastructure qui permet d'aider les gens à trouver un emploi plus rapidement, plus précisément, et à une échelle qui continue de croître.

> Disposer d'une solution gérée où AWS est l'expert de la gestion d'Iceberg, plutôt que de maintenir cette expertise nous-mêmes, tout en conservant la liberté d'utiliser l'outil ou le moteur de notre choix, les avantages sont clairs.
>
> — David Schwartz, responsable d'ingénierie, Indeed

## Pourquoi ça compte
Cette étude de cas illustre une tendance de fond dans l'écosystème data : le passage d'Iceberg auto-géré vers des offres managées (S3 Tables) pour réduire la charge opérationnelle à grande échelle, tout en préparant les data lakes à être consommés par des agents IA — un signal utile pour toute veille sur l'évolution des architectures lakehouse.
