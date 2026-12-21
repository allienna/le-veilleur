---
title: "Raw Before Bronze: When Your Lakehouse Needs a Landing Zone"
date: 2026-12-21
url: "https://open.substack.com/pub/hubertdulay/p/raw-before-bronze-when-your-lakehouse"
authors: ["Hubert Dulay"]
keywords: ["lakehouse", "architecture médaillon", "zone de landing", "Iceberg", "profilage de données", "partitionnement"]
theme: "Data"
tone: "opinion"
used_in: ["2026-12-21"]
---

## Résumé
L'auteur soutient que les architectures médaillon (bronze, silver, gold) omettent une couche essentielle : une zone « raw » placée avant bronze. Raw conserve de façon permanente et immuable les octets exactement tels que la source les a envoyés. Elle constitue le système de record, et bronze n'en est qu'une projection interrogeable. Raw permet aussi de profiler les sources avant de concevoir le schéma et le partitionnement de bronze, puis de reconstruire toutes les couches en cas de problème.

## Points clés
- Raw est un système de record fait de fichiers, sans parsing, sans schéma et sans expiration. Bronze est la première *table* (Iceberg) et reste une couche dérivée, reconstructible depuis raw.
- Chaque couche change une seule chose : bronze change le format (lignes vers Parquet columnaire), silver change la structure (faits et dimensions conformes), gold change le sens (règles métier, métriques).
- Écrire directement dans bronze n'a de sens que si la source joue déjà le rôle de raw (par exemple un topic Kafka à longue rétention, sans compaction, avec un schema registry). Sinon, bronze cumule deux rôles et les remplit mal.
- Raw et bronze se partitionnent par date d'arrivée, jamais par date d'événement. Avec beaucoup de tenants, il faut utiliser `bucket(N, tenant_id)` plutôt que `identity(tenant_id)`.
- Landing d'abord, profilage ensuite (par exemple avec DuckDB), conception de bronze en dernier. Le profil détermine la clé de merge, la stratégie d'historique, le batch ou le streaming, le masquage des champs sensibles et les contrôles de qualité.

## Analyse approfondie
# Raw avant Bronze : quand votre lakehouse a besoin d'une zone de landing

La plupart des schémas d'architecture médaillon commencent à bronze. Les données viennent des sources, atterrissent en bronze, sont nettoyées en silver, puis agrégées en gold. Net et propre.

Mais ce schéma esquive une question qui se pose dès le premier jour de la construction : **où vont les octets avant de devenir une table ?**

Certaines équipes écrivent directement dans Iceberg et font de bronze leur référence de tout ce qui a été reçu. Je pense que c'est à l'envers. Dans un lakehouse récent que j'ai construit, alimenté par des API SaaS, du CDC sur des milliers de bases de données de tenants et des flux Kafka, la couche la plus importante pour la reprise après incident était celle placée devant bronze.

## La frontière des données

Il existe une séparation de longue date entre les données opérationnelles, qui font tourner l'entreprise, et les données analytiques, qui aident à la comprendre. Sur un schéma, elle est tracée comme une ligne nette, avec les applications d'un côté et l'entrepôt de données de l'autre.

En pratique, il n'y a pas de ligne nette. Les données traversent progressivement, et la majeure partie du lakehouse se situe dans la zone de recouvrement.

Tout commence en mouvement. Les topics Kafka, les logs CDC, les webhooks et les appels d'API transportent des données opérationnelles dans la forme propre à la source, généralement de l'Avro ou du JSON orienté lignes, mais déjà en route vers l'analytique. Des connecteurs et des pipelines d'ingestion amènent ensuite beaucoup de ces sources dans le lake, où chaque couche change une seule chose :

- Bronze change le format. Les lignes deviennent des fichiers Parquet columnaires dans Iceberg, partitionnés et compactés, mais les tables suivent toujours le modèle d'objets de la source.
- Silver change la structure. Les objets sources deviennent des faits et dimensions conformes, avec historique, mais les données n'enregistrent toujours que ce qui s'est passé.
- Gold change le sens. Les règles métier, les métriques et les agrégats y sont appliqués. C'est seulement ici que la donnée est pleinement analytique.

Raw précède tous ces changements. C'est le dernier point où vous détenez les données exactement comme la source les a envoyées, ce qui en fait la seule couche à partir de laquelle tout le reste peut être reconstruit.

## Comprendre les sources

La plupart des ingénieurs commencent immédiatement à écrire dans les couches médaillon, en supposant que les données demandent peu de nettoyage. Avant d'ingérer, il faut poser ces questions pour chaque source.

### À propos de la source

1. Comment les données arrivent-elles : API en pull, webhook en push, dépôt de fichiers, extraction de base de données, CDC ou flux ?
2. Peut-on les récupérer à nouveau ? Pendant combien de temps, et la source conserve-t-elle l'historique ou seulement l'état courant ?
3. Le format est-il stable, ou le schéma peut-il dériver (champs personnalisés, JSON imbriqué) ? Existe-t-il un schema registry ?
4. Existe-t-il un ordre fiable : un LSN, un offset, un updated_at avec une précision suffisante ?
5. La source enverra-t-elle des doublons (livraison at-least-once, retries, extractions qui se chevauchent) ?
6. Quelles limites s'appliquent : rate limits, quotas d'API, charge sur la base source, fenêtres d'extraction ?

L'article d'origine présente ici un tableau de toutes les sources possibles pour une architecture médaillon.

Comprendre les sources et leurs limites vous aidera à mieux cerner ce que vous pouvez promettre en matière de SLA.

## Raw n'est pas bronze

Les deux termes sont employés indifféremment, il vaut donc la peine de les définir.

- **Raw** est l'enregistrement permanent et immuable de tout ce que vous avez reçu, exactement tel que vous l'avez reçu : la réponse JSON, le CSV déposé par un fournisseur, le corps du webhook, le message Kafka. Ce sont des fichiers, pas une table. Il n'y a ni parsing ni schéma, et rien n'expire.
- **Bronze** est la première *table* : des données parsées selon un schéma, enrichies de métadonnées d'ingestion et écrites dans Iceberg. Que bronze conserve ou non l'historique, c'est à vous de décider. Comme tout ce qui est en bronze peut être reconstruit depuis raw, bronze est une couche dérivée, pas votre référence.

Raw est votre **système de record**. Bronze en est une **projection** que vous pouvez interroger.

### Écrire directement dans bronze

Écrire directement dans bronze n'a de sens que lorsque la source remplit déjà le rôle de raw : un topic Kafka à longue rétention, sans compaction et avec un schema registry est un log immuable que l'on peut rejouer depuis n'importe quel offset, et il peut donc alimenter bronze en streaming. Le revers est que bronze assume alors deux rôles, sans bien remplir aucun des deux. Les écritures deviennent plus fragiles, puisqu'un problème de schéma bloque l'ingestion, et les lectures pâtissent des petits fichiers tant que la compaction n'a pas rattrapé son retard. Votre historique vit en outre dans le broker, si bien que ses paramètres de rétention et de compaction font désormais partie de votre système de record.

## Partitionner raw et bronze

La façon d'écrire une couche détermine la façon de la partitionner. Raw est toujours en append-only, elle est donc partitionnée par date d'arrivée des données. Pour bronze, tout dépend de la conservation de l'historique : un bronze append-only est également partitionné par date d'arrivée, tandis qu'un bronze qui ne contient que l'état courant est mis à jour sur place et se partitionne donc par clé. Le tableau de l'article d'origine montre les deux cas pour chaque type de source.

Les deux couches se partitionnent par le moment où les données sont **arrivées**, jamais par le moment où elles se sont produites. La date d'arrivée est connue à l'écriture et n'est jamais tardive, si bien qu'une charge n'écrit toujours que dans de nouvelles partitions. Le temps d'événement et les dates métier relèvent de silver.

- **Raw** étant du stockage objet, ses partitions sont des préfixes de chemin : source, objet, date d'arrivée, puis l'exécution ou la plage d'offsets qui identifie une charge.
- **Bronze** utilise le hidden partitioning d'Iceberg sur une colonne d'horodatage d'ingestion (`_ingested_at`). Les requêtes filtrent sur la colonne, et Iceberg élague les partitions sans que personne ait besoin de connaître la disposition.
- **Nombreux tenants :** ne partitionnez jamais par `identity(tenant_id)`. Avec des milliers de tenants, vous obtenez des milliers de petits fichiers par jour. Utilisez plutôt `bucket(N, tenant_id)` ou un tri par tenant.

Dimensionnez les partitions pour que chacune pèse environ 1 Go ou plus, avec des fichiers de 128 à 512 Mo. Si vous vous trompez, la partition evolution d'Iceberg permet de modifier la spec sans réécrire les données existantes.

## Profiler les données

Beaucoup de questions sur une source peuvent être tranchées avec des données plutôt qu'avec des suppositions. Disposer d'une couche raw permet de profiler vos données avant de construire la couche bronze. Commencez par faire atterrir une source en raw, profilez ce qui arrive, puis concevez le schéma et la spec de partitionnement de bronze à partir de ce que vous avez appris. Raw contient tout ce qui est arrivé, et un outil comme DuckDB peut interroger directement les fichiers sans construire de tables. Sans raw, il faudrait concevoir bronze d'abord et découvrir plus tard si l'on avait vu juste.

### Ce qu'il faut mesurer

**Métadonnées de flux et de charge**

- Volume : lignes et octets par exécution et par jour, et vitesse de croissance. Vérifiez si vous recevez le volume complet ou seulement un échantillon.
- Débit : octets et enregistrements par seconde, par partition de topic ou par exécution, en régime soutenu comme en pic. Notez les rafales, comme les chargements de fin de mois ou les backfills.
- Taille des messages et des fichiers, qui indique à quelle fréquence les fichiers seront « roulés » et quelle taille les partitions atteindront.
- Arrival lag : l'écart entre le temps d'événement et le temps d'arrivée, la quantité de données tardives, et leur retard.
- Ordre et doublons : fréquence des clés arrivant dans le désordre, et nombre d'enregistrements répétés.
- Taux de mise à jour : fréquence de modification d'une même clé, ce qui indique la taille que prendrait un change log en bronze.
- Versions de schéma : combien de versions dans le registry et à quelle fréquence de nouveaux champs apparaissent.
- Taux de suppressions et de tombstones.

**Distributions**

- La clé primaire : est-elle unique, reste-t-elle stable dans le temps, et est-elle unique d'un tenant à l'autre ?
- Taux de nulls, cardinalité, valeurs minimale et maximale, et valeurs les plus fréquentes pour chaque champ.
- Skew : quelques tenants, clients ou clés concentrent-ils l'essentiel des données ?
- Présence des champs dans le JSON : quels champs personnalisés ou imbriqués apparaissent, et à quelle fréquence.
- Champs probablement sensibles : valeurs ressemblant à des e-mails, numéros de téléphone, numéros de carte, SSN, données de santé ou secrets.

### Ce que le profil décide

**Conception de bronze**

- La clé primaire devient la clé de merge pour un bronze à état courant et la clé de déduplication pour un bronze append-only. Si elle n'est pas unique d'un tenant à l'autre, ajoutez-y l'identifiant du tenant.
- L'arrival lag et le niveau de fraîcheur dont les consommateurs ont besoin (quotidien, horaire, minutes, secondes) tranchent entre batch et streaming.
- Le taux de mise à jour détermine si bronze conserve l'historique (change log, état courant seul, ou fenêtre).
- Le volume quotidien départage `day()` et `hour()`, voire l'absence de partitionnement pour les petites tables.
- La cardinalité des clés détermine le nombre de buckets dans `bucket(N, key)`.
- Le skew des tenants détermine si le bucketing par tenant suffit, ou si quelques très gros tenants doivent avoir leurs propres tables.
- Les champs à faible cardinalité sur lesquels portent les filtres (type d'événement, région) sont candidats à des partitions `identity()`. Ceux à forte cardinalité sont mieux servis par un ordre de tri.
- L'arrival lag indique aussi la quantité de données tardives qu'une partition par temps d'événement en silver devra absorber.

**Sensibilité**

- Les champs sensibles découverts déterminent ce qui est masqué en bronze et qui peut voir les données non masquées. Partez du principe que le profil en manque certains, et gardez raw verrouillée dans tous les cas.
- Savoir quels tenants et quelles personnes figurent dans les données, et où, est ce qui permet de supprimer les données d'un tenant ou d'une personne dans toutes les couches, raw comprise.
- Les règles de rétention et de résidence (région imposée, durée maximale de conservation) ne sont pas dans les données, il faut donc les demander au propriétaire de la source.

**Opérations**

- Les références mesurées deviennent vos contrôles de complétude : nombre de lignes attendu par exécution, absence de trous dans les offsets, totaux qui concordent avec la source.
- Elles fixent aussi les garde-fous qui bloquent une mauvaise charge : une synchronisation vide, un nombre de lignes qui chute au-delà d'un seuil, un changement de schéma qui casse le parsing.
- Le débit dimensionne le pipeline : combien de consommateurs ou de tâches d'écriture, combien de partitions de topic, et à quelle fréquence commiter. Pour les API, il indique si la rate limit peut suivre.
- Le volume et la taille des fichiers donnent le coût d'ingestion, de stockage et de rejeu.
- La responsabilité n'est pas non plus dans les données. Identifiez qui est propriétaire de la source et qui appeler quand elle casse ou change.

Refaites le profilage régulièrement. Les distributions dérivent avec l'évolution de l'activité, et une spec de partitionnement adaptée aux données de l'an dernier peut ne plus convenir à celles de l'an prochain. La partition evolution d'Iceberg permet de changer la spec sans réécrire ce qui existe déjà.

**Prochain épisode de la série :** les signaux de suppression, ou que faire lorsqu'une source supprime un enregistrement sans jamais le signaler.

*Si vous concevez une couche d'ingestion de lakehouse et souhaitez un deuxième avis, répondez à cet e-mail.*

## Pourquoi ça compte
Cet article propose une pratique concrète pour les équipes data qui montent un lakehouse Iceberg : séparer le système de record (raw) de la couche interrogeable (bronze) rend les reprises, le profilage et la conformité (suppression, résidence) bien plus maîtrisables. C'est un rappel utile pour une veille sur l'architecture data, au moment où l'architecture médaillon est largement adoptée sans toujours se poser la question de la zone de landing.
