---
title: "Variant in hudi-rs: Semi-Structured Data Without a JVM | Apache Hudi"
date: 2026-12-22
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fhudi.apache.org%2Fblog%2F2026%2F12%2F17%2Fvariant-in-hudi-rs%3Futm_source=tldrdata/1/010001a2984e434e-1208d5e7-3216-45a9-8a4c-0a8351a58598-000000/bnk3lnHdQ-Ta9URWFtFmJv6MGigVpNfO51Df1MSiVME=452"
keywords: ["Apache Hudi", "Variant", "hudi-rs", "shredding", "données semi-structurées", "Parquet"]
theme: "Data"
tone: "tutorial"
used_in: ["2026-12-22"]
---

## Résumé
hudi-rs 0.7.0 lit et écrit les colonnes `VARIANT` de Hudi sans JVM. Il conserve chaque événement semi-structuré tel quel, permet d'interroger des champs individuels avec un type précis, et exploite le shredding pour ignorer les row groups qui ne peuvent pas satisfaire un filtre. L'article explique l'encodage binaire Variant (`metadata` et `value`), détaille le schéma Parquet shreddé, puis propose des exemples en Rust, DataFusion, Python et DuckDB. Sur S3, les benchmarks montrent hudi-rs 1,4 à 1,9 fois plus rapide que Spark sur des scans complets. Le gain le plus net vient du saut de row groups sur des données COW shreddées et triées.

## Points clés
- Variant est un encodage binaire ouvert pour les données semi-structurées. Il est né dans Spark, fait désormais partie de la spécification Parquet, et Hudi l'utilise depuis la version 1.2.
- Un Variant est stocké en deux champs binaires : `metadata` (dictionnaire des noms de clés) et `value` (données encodées). Cela permet d'atteindre un champ sans décoder le reste de l'objet.
- Le shredding extrait des champs choisis vers des colonnes Parquet typées. Les valeurs qui ne correspondent pas au type, comme `"n/a"` à la place d'un entier, restent dans un résidu binaire, donc aucune donnée d'origine n'est perdue. Les statistiques min/max par row group deviennent utilisables.
- Trois optimisations de lecture : réutiliser le tableau typé décodé, projeter avant de fusionner les mises à jour MOR, et sauter des row groups. Chacune n'est sûre que sous conditions précises.
- Benchmark (524 288 lignes, S3, instance à 2 vCPU) : environ 2,3 s pour hudi-rs sur les scans complets, quel que soit le layout. Pour le scan sélectif sur COW shreddé et trié : 612 ms, contre 2 281 ms sans shredding et 3 630 ms pour Spark.

## Analyse approfondie
Cette section suit la structure de l'article. Les longs blocs de code sont décrits plutôt que reproduits, et les termes techniques sont gardés en anglais.

**Introduction.** hudi-rs 0.7.0 lit et écrit les colonnes Hudi `VARIANT` sans JVM. On peut garder chaque événement intact, interroger des champs individuels, et utiliser le shredding pour ignorer les row groups qui ne peuvent pas correspondre à un filtre.

### Pourquoi Variant ?
Les logs applicatifs, réponses d'API, attributs produit et sorties d'outils d'agents IA contiennent souvent des données semi-structurées. Quand le format évolue, on veut conserver chaque payload tout en pouvant interroger des champs individuels.

Exemple : un log de clickstream, où l'on cherche les événements avec plus de deux clics. Deux producteurs reportent pourtant le compteur différemment :

```
[
  {"user": "alice", "clicks": 3},
  {"user": "bob", "clicks": "n/a", "tags": ["new"]}
]
```

On veut que l'événement d'Alice corresponde, tout en gardant le `"n/a"` d'origine de Bob et son nouveau champ `tags`. Une chaîne JSON préserve les deux événements, mais chaque requête doit analyser du texte pour retrouver le compteur. Avec une colonne Hudi `VARIANT`, on peut demander `clicks` comme entier et récupérer malgré tout l'événement original de Bob. Les exemples sont fournis en Rust, DataFusion, Python et DuckDB.

### Comment Variant stocke les données
Variant est un encodage binaire ouvert pour les données semi-structurées. Il est né avec le `VariantType` de Spark, puis est entré dans la spécification Parquet. Hudi l'utilise depuis la 1.2, et hudi-rs aussi.

Un Variant est stocké dans deux champs binaires. `metadata` contient un dictionnaire des noms de clés, `value` contient les données encodées. Pour trouver `"alice"`, le lecteur cherche `user` dans le dictionnaire, puis suit son identifiant de champ jusqu'à l'offset dans l'index de l'objet. Il saute directement à la chaîne sans décoder le nombre de clics.

### Lire les octets de metadata et de value
- **En-tête** (`0x11`). Les bits 0–3 indiquent la version 1. Le bit 4 marque les clés comme triées et uniques. Les bits 6–7 encodent `offset_size_minus_one` : en ajoutant un, on obtient la largeur en octets du champ de taille du dictionnaire et de chaque offset de clé. Ici les bits valent `00`, donc chaque champ occupe un octet.
- **Taille du dictionnaire** (`0x02`). Le dictionnaire contient deux clés.
- **Offsets des clés** (`0x00 0x06 0x0A`). Les deux premiers offsets marquent le début de chaque clé, le dernier marque la fin des octets de clés.
- **Octets UTF-8 des clés** (`clicksuser`). Les octets 0–5 forment `clicks` (ID 0), les octets 6–9 forment `user` (ID 1).

L'objet possède un jeu d'offsets distinct vers ses valeurs encodées. Pour `user`, l'offset 2 pointe vers `0x15`. Les deux bits de poids faible identifient une chaîne courte, et les six bits supérieurs donnent sa longueur (`0x15 >> 2 = 5`). Le lecteur prend donc les cinq octets suivants pour obtenir `alice`.

### Pourquoi le shredding aide
Jusqu'ici, chaque événement est **unshredded**. L'index de l'objet aide à trouver `clicks` dans un événement, mais Parquet voit l'objet entier comme une valeur binaire. Ses statistiques ne peuvent donc pas dire si un événement d'un row group dépasse deux clics.

Le shredding déplace des champs choisis vers des colonnes Parquet typées. Supposons une chaîne pour `user` et un `INT64` pour `clicks`. Le compteur d'Alice va dans la colonne entière. Le `"n/a"` de Bob reste dans `clicks.value`, le **résidu** binaire de ce champ, et son `tags` reste dans le résidu de plus haut niveau de l'objet.

Le slot typé de Bob est null alors que la clé est présente. Demander un entier renvoie un `NULL` SQL, tandis que lire l'événement complet restitue `"n/a"` depuis le résidu.

Parquet peut alors compresser les compteurs comme des entiers et enregistrer leur minimum et maximum par row group. Quand ces bornes couvrent tous les compteurs, un lecteur peut ignorer les row groups qui ne peuvent pas correspondre au filtre.

### Le schéma Parquet et les quatre layouts possibles d'un champ
Le schéma est un groupe optionnel `payload (VARIANT(1))` contenant : `metadata` (binaire requis), `value` (binaire optionnel, le résidu de ce qui n'a pas été shreddé) et un groupe optionnel `typed_value`. Ce dernier contient un sous-groupe par champ shreddé, ici `user` (`value` binaire utilisé si `user` n'est pas une chaîne, et `typed_value` de type STRING) et `clicks` (`value` utilisé si `clicks` n'est pas un entier, et `typed_value` de type int64).

| `value` résiduel | `typed_value` | Signification |
|---|---|---|
| Absent | Absent | Un champ d'objet manquant |
| Présent | Absent | La valeur encodée, y compris un null Variant explicite |
| Absent | Présent | Une valeur entièrement shreddée |
| Présent | Présent | Un objet avec des champs shreddés et des champs résiduels |

Un `NULL` SQL pour la colonne entière est représenté par un groupe externe absent. Un null Variant est une valeur présente avec son propre encodage binaire.

### Lire et écrire du Variant dans Hudi
Hudi définit `VARIANT` dans son système de types, et hudi-rs le prend en charge dans les tables copy-on-write (COW) comme merge-on-read (MOR).

Des fichiers d'une même table peuvent utiliser des layouts différents. Un ancien fichier peut stocker l'événement entier en binaire tandis qu'un plus récent shredde `clicks`. Une requête voit toujours une seule colonne `payload`. Quand elle demande l'événement complet, hudi-rs combine les champs typés avec le résidu.

Les appelants Rust peuvent choisir les champs à shredder à chaque append ou upsert. La compatibilité avec Spark selon la version est décrite dans le tableau de support des moteurs pour Variant.

### Essayer
L'exemple crée une table COW dans un répertoire neuf `/tmp/hudi/events`, y écrit un fichier d'événements unshredded et un autre avec des champs shreddés, puis lit la même table depuis Rust, DataFusion, Python et DuckDB.

**Créer la table en Rust.** Les trois extraits d'écriture s'exécutent à la suite dans une fonction async Tokio retournant `Result<(), Box<dyn std::error::Error>>`. Dépendances à ajouter :

```
cargo add hudi@0.7 arrow-array@59 arrow-schema@59 futures
cargo add parquet@59 --features variant_experimental
cargo add tokio --features macros,rt-multi-thread
```

`Table::create` utilise par défaut la version de table 9, requise par hudi-rs pour écrire du Variant. Le premier extrait définit une fonction `events` qui convertit des chaînes JSON en Variant logique via `json_to_variant`. Il crée ensuite une table COW (`with_table_name("events")`, clé d'enregistrement `id`) et y ajoute les deux événements de l'introduction plus un `NULL` SQL.

Le deuxième extrait ajoute deux événements de plus avec `append_with` et une option `variant_shredding`, qui associe la colonne `payload` à une struct (`user` en Utf8, `clicks` en Int64). Les champs de Carol correspondent au schéma de shredding, tandis que le tableau de la ligne 5 reste dans le résidu.

À ce stade, les deux fichiers ont des layouts différents. Mettre à jour le compteur d'Alice de 3 à 4 par un `upsert` simple réécrit son fichier sans shredding, donc la table conserve les deux layouts.

**Lire l'objet complet en Rust.** `Table::read` récupère un Variant complet, avec une projection sur `id` et `payload`. Il faut tester le `NULL` SQL avant d'inspecter l'objet. Le code construit un `VariantArray`, saute les lignes nulles, lit chaque valeur avec `try_value` et affiche `user` quand la valeur est un objet. La recherche de champ gère aussi les lignes dont le payload est un tableau.

**Projeter et filtrer en Rust.** Pour répondre à la question initiale, on demande `clicks` comme entier et on garde les valeurs supérieures à deux. Le code utilise `VariantScan` avec `TypedVariantPath::new("clicks", DataType::Int64)` en projection et un `VariantPredicate` (`col("payload").gt("2")`), puis `read_stream_with_variant`. Le lecteur en streaming renvoie `id` et une colonne `Int64` nullable nommée `payload`.

Le résultat inclut le compteur mis à jour d'Alice et l'événement de Carol, `(1, 4)` et `(4, 7)`. Le `"n/a"` de Bob devient un `NULL` SQL pour cette comparaison, mais la lecture de son payload complet renvoie toujours la chaîne d'origine.

**Requête DataFusion SQL.** Il faut `cargo add hudi@0.7 --features datafusion` et `cargo add datafusion@55`. On enregistre les fonctions typées dans la session avec `register_variant_functions(&ctx)`, puis on enregistre la table (`HudiDataSource`). La requête est :

```
SELECT id, variant_get_int64(payload, 'clicks') AS clicks
FROM events WHERE variant_get_int64(payload, 'clicks') > 2 ORDER BY id
```

Le provider peut pousser la projection et la comparaison dans le scan Hudi. Dans le plan physique, on cherche `variant_predicates=1` et `variant_projection=payload` sur `HudiScanExec`. Une requête qui sélectionne aussi le `payload` d'origine a besoin de la colonne complète.

**Lire depuis Python.** Installation : `uv pip install hudi pyarrow`. La table PyArrow expose les octets encodés et le nom de l'extension Arrow (`b'arrow.parquet.variant'`). Une valeur non nulle se présente comme `{'metadata': b'...', 'value': b'...'}`.

**Interroger depuis DuckDB.** L'extension DuckDB Hudi transmet des batches Arrow à DuckDB, qui expose la colonne comme `VARIANT` natif. La prochaine version de l'extension, construite sur hudi-rs 0.7.0, lira les colonnes Variant unshreddées et shreddées dans les tables COW et MOR. En attendant, il faut construire l'extension localement, lancer DuckDB avec `-unsigned` et adapter le chemin :

```
LOAD '/path/to/hudi.duckdb_extension';
SELECT id, TRY_CAST(payload.clicks AS BIGINT) AS clicks
FROM hudi_scan('/tmp/hudi/events')
WHERE TRY_CAST(payload.clicks AS BIGINT) > 2
ORDER BY id;
```

### Rendre les scans Variant rapides
Les requêtes Rust et DataFusion ci-dessus n'extraient que `clicks` de chaque payload. Le lecteur en streaming de hudi-rs peut réduire le travail de lecture et de filtrage de ces compteurs de trois façons.

**Optimisation 1 : réutiliser le tableau typé.** Pour un batch contenant les trois clics d'origine d'Alice et les sept de Carol, tous deux stockés en entiers, le lecteur peut réutiliser le tableau décodé par Parquet sans reconstruire aucun des deux événements.

**Optimisation 2 : projeter avant de fusionner les mises à jour.** Sur une table MOR, la même mise à jour pourrait laisser le compteur d'origine d'Alice (trois) dans le fichier de base et le nouveau (quatre) dans un log. Si la clé et le timestamp déterminent quelle ligne l'emporte, hudi-rs peut extraire les deux compteurs d'abord. Le merger ne transporte alors que les compteurs et les champs nécessaires pour désigner le gagnant.

**Optimisation 3 : ignorer des row groups.** Le filtre sélectionne les événements avec plus de deux clics. Dans la figure de l'article, les row groups 1 et 2 ont tous deux un maximum typé de deux. Dans le premier, cela couvre tous les compteurs, donc hudi-rs saute le groupe. Dans le second, une valeur manque aux statistiques, et seule la lecture du résidu permet de savoir si elle correspond.

### Quand ces optimisations sont sûres
**Réutiliser un tableau typé.** Le lecteur en streaming charge la colonne Parquet de plus haut niveau. Il peut réutiliser le tableau d'entiers quand chaque ligne a un compteur typé valide sans résidu. Des champs sans rapport peuvent encore avoir des résidus. Si le `"n/a"` de Bob apparaît dans le batch, le lecteur vérifie les valeurs encodées de tout le batch.

**Projeter avant une fusion.** La projection anticipée est sûre quand la clé, les champs d'ordonnancement et les marqueurs de suppression déterminent le gagnant. Certaines règles ont besoin de l'objet d'origine. Supposons qu'une mise à jour remplace l'événement d'Alice par `{"user":"alice"}` : le nouvel événement n'a pas de compteur. L'extraire d'abord produirait un `NULL` SQL, que `IGNORE_DEFAULTS` pourrait interpréter comme « garder l'ancien compteur ». Fusionner d'abord les objets donne le bon résultat : un compteur absent.

**Ignorer des row groups.** Les bornes doivent être exactes, utiliser le bon ordre de tri et couvrir toutes les lignes. Un slot typé manquant peut cacher une correspondance dans le résidu. Si un file group a des logs à fusionner, une mise à jour peut aussi changer le compteur, donc le lecteur filtre les lignes gagnantes.

### Résultats du benchmark
hudi-rs et Hudi Spark ont été comparés sur Amazon S3, avec 524 288 lignes réparties en huit fichiers de base par table. COW et MOR ont été testés, avec et sans shredding. Chaque requête comptait et sommait le champ entier `qty` de la colonne Variant `v`. Le scan complet incluait toutes les lignes, le scan sélectif environ 5 %. Les deux moteurs ont renvoyé les mêmes résultats à chaque exécution.

Sur ces scans complets, Spark a mis **1,4 à 1,9 fois** plus de temps que hudi-rs. Le shredding a eu peu d'effet sur les scans complets : hudi-rs a pris environ **2,3 secondes** pour les quatre layouts. La plus grande amélioration vient du saut de row groups lors des scans sélectifs.

La plus grande différence concerne les **données COW shreddées et triées sur le champ interrogé**. Seules 24 288 lignes qualifiaient, et le lecteur pouvait ignorer la plupart des row groups. La requête Rust a pris **612,39 ms**, contre 2 281,44 ms sur la table COW unshreddée et **3 630,34 ms** pour Spark.

L'ordre compte. Si les grandes et petites valeurs étaient dispersées dans le fichier, davantage de row groups chevaucheraient le seuil. Dans le test MOR, chaque file group avait une mise à jour en log, donc le lecteur a vérifié les lignes fusionnées et les temps des scans sélectifs sont restés proches de ceux des scans complets.

### Méthode de mesure
**Données et requêtes.** Le champ `v.qty` a servi pour le benchmark. Le writer natif a généré les lignes dans l'ordre des ID avec `qty = id`, soit huit fichiers de base compressés en Snappy et 128 row groups. Chaque file group MOR avait aussi une mise à jour en log, unshreddée, fixant `qty = 524287 - id`. Les deux requêtes calculaient `COUNT(qty)` et `SUM(qty)`, la requête sélective ajoutant `WHERE qty >= 500000`.

**Exécution.** Les deux moteurs tournaient sur la même instance EC2 à deux vCPU (`m7i-flex.large`), dans la même région AWS que le bucket S3 (`us-east-2`). Spark 4.1.4 avec Hudi 1.2.1 utilisait deux slots de tâches locaux (`local[2]`) et le réglage par défaut `spark.sql.variant.pushVariantIntoScan=true`. Un DataFrame PySpark extrayait `try_variant_get(v, '$.qty', 'bigint')`, appliquait le filtre au besoin et agrégeait. Le lecteur Rust en streaming gérait la projection et le filtrage, et le consommateur Rust calculait les agrégats. Le runtime utilisait deux workers Tokio avec jusqu'à deux transformations de batch en vol par étape sur le pool bloquant.

**Chronométrage.** Chaque visite démarrait un processus JVM ou Rust neuf et exécutait deux tours de warmup sur les huit workloads. Pour chaque workload, une requête de warmup était suivie immédiatement d'une requête chronométrée. L'ordre de visite Spark → hudi-rs → hudi-rs → Spark a été répété trois fois. Les graphiques montrent la médiane de six visites par moteur et par workload.

À cette échelle, la planification et l'ordonnancement des requêtes par Spark peuvent représenter une part substantielle du temps écoulé. Les performances sur des tables plus grandes peuvent différer.

### Prochaines étapes
La feuille de route initiale est terminée. Les prochaines étapes incluent l'inférence des cibles de shredding à partir des données, la prise en charge de cibles Variant imbriquées et l'extension de l'extraction SQL aux décimaux et aux timestamps.

Les retours se partagent sur GitHub ou dans le Slack de la communauté Hudi.

## Pourquoi ça compte
Les payloads semi-structurés (logs, sorties d'agents IA, API) sont partout dans les lakehouses, et Variant, désormais standardisé dans Parquet, devient le format pivot pour les interroger sans perdre la donnée brute. Que hudi-rs lise et filtre ce format sans JVM, avec des gains mesurés face à Spark, intéresse directement les équipes data qui veulent des moteurs légers et interopérables (Rust, DataFusion, DuckDB, Python).
