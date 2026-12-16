---
title: "Continuous change data synchronization for Delta Lake | Google Cloud Blog"
date: 2026-12-16
url: "https://cloud.google.com/blog/products/data-analytics/continuous-change-data-synchronization-for-delta-lake/"
authors: ["Chamikara Jayalath"]
keywords: ["Delta Lake", "Apache Iceberg", "Dataflow", "Change Data Capture", "Lakehouse", "Apache Beam"]
theme: "Data"
tone: "tutorial"
used_in: ["2026-12-16"]
---

## Résumé
Google Cloud présente une méthode pour synchroniser Delta Lake avec le « borderless Lakehouse » de Google, qui repose sur Apache Iceberg. Elle s'appuie sur Dataflow (Apache Beam) et sur de nouveaux connecteurs d'E/S dédiés. La synchronisation se fait en deux phases : une copie initiale en masse, puis des synchronisations CDC planifiées qui utilisent le Change Data Feed de Delta Lake. L'article détaille aussi la gestion de l'évolution de schéma et l'orchestration par exécutions batch répétées.

## Points clés
- Apache Beam et Dataflow disposent de connecteurs dédiés : un connecteur Delta Lake (lecture de tables complètes et du Change Data Feed) et un connecteur Lakehouse/Iceberg (écriture via un catalogue REST Iceberg).
- Les deux connecteurs utilisent l'architecture managed I/O de Dataflow, qui apporte automatiquement les dernières mises à jour.
- La synchronisation se déroule en deux temps : une copie initiale à une version donnée, puis une synchronisation CDC planifiée. La seconde exige que `delta.enableChangeDataFeed = true` soit activé sur la table source.
- Les changements (insert, delete, update pre-image, update post-image) sont appliqués grâce aux clés primaires et à des versions de commit croissantes, ce qui garantit l'ordre des événements.
- L'évolution de schéma demande une intervention manuelle : arrêter le job avant le changement, modifier le schéma cible, puis reprendre au commit suivant.
- La synchronisation continue est obtenue par des jobs batch lancés via Flex Templates et orchestrés, par exemple, avec Airflow.

## Analyse approfondie
##### Chamikara Jayalath

Ingénieur logiciel senior

À mesure que les architectures de données évoluent, les organisations doivent souvent migrer ou synchroniser en continu des données entre des solutions de stockage de type Lakehouse. Un scénario courant consiste à synchroniser un lakehouse Delta Lake avec le Lakehouse « borderless » de Google, qui repose sur Apache Iceberg. Les solutions existantes n'offrent pas de mécanisme à la fois scalable et efficace pour cette synchronisation. Google Cloud Dataflow, construit sur Apache Beam, fournit un cadre robuste de traitement de données à grande échelle grâce à des fonctionnalités clés comme l'autoscaling et le dynamic work rebalancing. Ces fonctionnalités permettent à Dataflow de réaliser à la fois les migrations initiales en masse de Delta Lake vers le borderless Lakehouse et les synchronisations ultérieures en Change Data Capture (CDC), de manière scalable et efficace.

## Avancées récentes des connecteurs Dataflow

Apache Iceberg et Delta Lake sont des formats de tables ouverts qui permettent de gérer des data lakes à grande échelle. Ces deux formats ajoutent des métadonnées au-dessus de systèmes de stockage objet comme Google Cloud Storage pour offrir des fonctionnalités telles que les transactions ACID, l'évolution de schéma et le time travel. Les deux produits disposent d'un large écosystème open source et sont très utilisés dans l'industrie.

Apache Iceberg est conçu pour être neutre vis-à-vis des fournisseurs et utilise une structure de manifestes arborescente pour suivre les fichiers de données. Delta Lake est principalement utilisé dans l'écosystème Spark et Databricks et s'appuie sur des fichiers de journal de transactions en écriture anticipée (write ahead) pour suivre les données.

Apache Beam et Google Cloud Dataflow ont introduit des connecteurs d'E/S dédiés pour Delta Lake et Iceberg, ce qui simplifie considérablement la construction des pipelines :

- **Connecteur Delta Lake :** permet la lecture à haut débit de tables Delta Lake complètes ainsi que l'interrogation du Change Data Feed (CDF) de Delta Lake. Voir le connecteur Delta Lake d'Apache Beam pour le code source et les détails techniques.
- **Connecteur Lakehouse / Iceberg :** permet l'ingestion directe d'enregistrements Beam dans des tables Apache Iceberg. Ce connecteur peut servir à écrire des données dans n'importe quelle table Iceberg via un catalogue REST Iceberg, y compris les tables disponibles dans le borderless Lakehouse. Voir le connecteur Iceberg d'Apache Beam pour plus de détails.

Ces deux connecteurs sont implémentés avec l'architecture managed I/O de Dataflow, ce qui permet au service Dataflow d'intégrer automatiquement les dernières mises à jour et améliorations des connecteurs.

La synchronisation des données de Delta Lake vers le borderless Lakehouse se fait en deux phases :

- Une synchronisation initiale pour importer les données de Delta Lake vers le borderless Lakehouse à une version donnée.
- Une synchronisation planifiée pour importer les données modifiées après la synchronisation initiale. (Avant cela, le Change Data Feed de Delta Lake doit être activé.)

## Synchronisation initiale des données

Avant de démarrer la synchronisation continue des changements, une copie initiale en masse des snapshots de tables existants doit être exécutée. Des solutions existantes, comme le job builder Dataflow pour les tables Delta Lake ou un pipeline personnalisé en Beam SQL, Java ou Python, peuvent être utilisées pour établir la parité de base des tables.

Pour une migration initiale rapide via le shell Beam SQL :

(L'extrait de code de la source n'est pas reproduit dans le contenu fourni.)

Pour un script SQL de bout en bout, voir l'exemple Apache Beam.

## Change Data Capture (CDC) pour la synchronisation ultérieure

Pour propager les modifications en cours sans recopier des tables entières, il faut activer le Change Data Feed (CDF) de Delta Lake :

- Définir la propriété de table `delta.enableChangeDataFeed = true` sur votre table Delta Lake. Notez que le CDF ne capture que les changements produits après l'activation de ce paramètre.
- Les jobs Dataflow lisent les enregistrements CDC entre des identifiants de commit ou des horodatages de début et de fin spécifiés (bornes incluses).
- Dataflow applique les enregistrements de changement (insert, delete, update pre-image, update post-image) à la table Lakehouse en aval, en utilisant les identifiants de clé primaire et des versions de commit strictement croissantes pour garantir l'ordre des événements.

### Exemple de pipeline CDC

Le change data capture de Delta Lake vers Lakehouse peut être réalisé avec Beam Java, Python ou SQL.

Par exemple, vous pouvez exécuter la requête SQL suivante depuis le shell Beam SQL pour migrer les données de changement entre les versions de commit `my_start_version` et `my_end_version` (incluses).

Ou bien vous pouvez exécuter un pipeline Beam Java.

Pour des exemples complets de bout en bout, voir les exemples Apache Beam pour Beam SQL et Java.

### Gestion de l'évolution de schéma

Vous pouvez effectuer la migration CDC même si le schéma de la table Delta Lake d'origine évolue. Il suffit de déterminer l'identifiant de commit ou l'horodatage auquel le schéma change dans la table Delta Lake source. Ensuite, les données au schéma modifié peuvent être migrées en suivant ces étapes :

- Exécuter le job batch CDC Dataflow jusqu'au commit ou à l'horodatage qui précède le changement de schéma.
- Appliquer la modification de schéma correspondante à la table Lakehouse cible.
- Reprendre le job CDC Dataflow suivant en partant du commit mis à jour.

Ce processus peut être répété si la table Delta Lake subit plusieurs changements de schéma.

### Exécution répétée et orchestration

Vous pouvez obtenir une synchronisation continue avec des jobs Dataflow batch en invoquant des Dataflow Flex Templates à une fréquence planifiée. Des orchestrateurs tels que Managed Service for Apache Airflow peuvent utiliser le `DataflowStartFlexTemplateOperator` pour transmettre automatiquement des bornes de commit de début et de fin qui avancent. Notez que si le schéma de la table source change, vous devez intervenir manuellement et suivre les étapes de la section précédente. Sinon, le job Dataflow échouera avec des erreurs de validation, afin d'éviter que les données soient migrées avec un schéma incorrect. Pour plus de détails, voir l'exemple Apache Beam.

## Conclusion

De nombreux clients ont besoin de synchroniser leurs dépôts Delta Lake existants avec des tables Iceberg, par exemple les tables disponibles dans le borderless Lakehouse. Les avancées récentes de Dataflow, qui s'ajoutent à des fonctionnalités existantes comme l'autoscaling et le dynamic work rebalancing, offrent une solution très scalable et efficace pour réaliser cette synchronisation. Dataflow peut servir à la fois pour une migration initiale en masse et pour planifier des synchronisations ultérieures, afin de déplacer efficacement les données de changement entre les tables Delta Lake et Iceberg.

Pour plus d'informations, voir la documentation du Borderless Lakehouse sur l'import de données de Delta Lake vers Lakehouse avec le Job builder, et sur la migration des données de changement de Delta Lake vers Lakehouse avec Dataflow.

## Pourquoi ça compte
L'interopérabilité entre formats de tables ouverts (Delta Lake et Iceberg) est un enjeu central des architectures lakehouse, et cette approche réduit le risque de dépendance à un écosystème. Pour une veille data, elle montre aussi comment les grands clouds industrialisent la migration et la synchronisation CDC entre formats concurrents.
