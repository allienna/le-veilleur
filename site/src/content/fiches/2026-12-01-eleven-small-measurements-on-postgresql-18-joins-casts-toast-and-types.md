---
title: "Eleven small measurements on PostgreSQL 18: joins, casts, TOAST and types"
date: 2026-12-01
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fexplainmeasured.com%2Fposts%2Fjoins-casts-toast-pg18%3Futm_source=tldrdata/1/010001a22c28abbb-c29c9120-d268-4970-a5dc-b8f486f1e8ca-000000/p_WB-7NDi6tvlZ5uWR0oUFNREInrStA2jTjWgJRts48=452"
keywords: ["PostgreSQL", "benchmarks", "index", "requêtes SQL", "TOAST", "performance"]
theme: "Data"
tone: "research"
used_in: ["2026-12-01"]
---

## Résumé
Cet article présente onze micro-benchmarks réalisés sur PostgreSQL 18.6 pour tester des hypothèses courantes de performance : équivalence entre EXISTS/IN et JOIN+DISTINCT, perte d'utilisation d'index avec des fonctions ou des types mal castés, impact du TOAST sur les lectures, coût de stockage selon le type de colonne (char/varchar/text, timestamptz/text), écart entre `pg_class.reltuples` et l'estimation réelle du planificateur, performance comparée des protocoles pgbench (simple/extended/prepared), et équivalence entre un OR combiné et un UNION. L'auteur conclut que deux résultats ont changé sa façon d'écrire des requêtes : l'absence de transformation automatique d'un LEFT JOIN en anti-join, et le cast numérique implicite qui désactive silencieusement un index bigint.

## Points clés
- EXISTS et IN sont optimisés par le planificateur en un même semi-join, bien plus rapide qu'un JOIN suivi d'un DISTINCT équivalent.
- Le planificateur ne transforme pas automatiquement un `LEFT JOIN ... WHERE col IS NULL` en anti-join, contrairement à `NOT EXISTS`.
- Appliquer une fonction sur une colonne indexée (ex. `date(created_at)`) ou comparer avec un littéral du mauvais type (numeric au lieu de bigint) empêche l'utilisation de l'index correspondant.
- Le TOAST déplace les grandes valeurs hors de la ligne principale, ce qui accélère les requêtes qui n'accèdent pas à cette colonne.
- `varchar` et `text` sont identiques en taille sur disque et en performance ; `char(20)` est plus lourd car il stocke le remplissage par espaces.
- `pg_class.reltuples` ne se met à jour qu'après un ANALYZE, mais le planificateur ajuste malgré tout ses estimations à la taille réelle actuelle de la table.

## Analyse approfondie
# Onze petites mesures sur PostgreSQL 18 : joins, casts, TOAST et types

Une nouvelle série de petites mesures. Deux d'entre elles ont changé la façon dont j'écris mes requêtes. Les autres ont surtout confirmé des choses que je n'avais que lues.

## Configuration

PostgreSQL 18.6, compilé depuis les sources, paramètres par défaut (work_mem 4 Mo, shared_buffers 128 Mo, 2 workers parallèles par gather). La collation de la base est C. MacBook Air M5, 10 cœurs, 24 Go de RAM, SSD interne. Même machine que mon article précédent.

La table principale contient 2 000 000 de lignes. Les temps de requête correspondent au temps d'exécution de `EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)`, médiane de 5 exécutions après une exécution de chauffe (3 exécutions pour les plus lentes). Les buffers proviennent du nœud supérieur du plan. Les tailles sont en Mo décimaux. Quand j'ai désactivé les workers parallèles, je le précise. Le script et les résultats bruts sont liés en bas de page.

## Les joins qui demandent « y a-t-il une correspondance »

200 000 clients et 2 000 000 de commandes, avec un index sur `orders.c_id`. 150 000 clients ont des commandes. Workers parallèles désactivés.

| Requête | Temps | Buffers |
|---|---|---|
| `WHERE EXISTS (SELECT 1 FROM o ...)` | 60,6 ms | 2 510 |
| `WHERE id IN (SELECT c_id FROM o)` | 60,2 ms | 2 510 |
| `SELECT DISTINCT c.id FROM c JOIN o ...` | 305,9 ms | 11 892 |

EXISTS et IN sont devenus le même semi-join. La version JOIN a construit les 2 millions de lignes jointes avant d'en supprimer les doublons.

Dans l'autre sens, les 50 000 clients sans commande :

| Requête | Temps | Plan |
|---|---|---|
| `NOT EXISTS (...)` | 61,5 ms | Merge Anti Join |
| `LEFT JOIN o ... WHERE o.id IS NULL` | 213,7 ms | Hash Right Join, puis un filtre |

Je m'attendais à ce que le planificateur transforme aussi le LEFT JOIN en anti-join. Ce n'a pas été le cas, avec le test IS NULL sur `o.id`. Je n'ai pas testé la version qui vérifie la colonne de jointure `o.c_id` à la place.

## Quand un index cesse d'être utilisé

Un index sur `created_at`, une journée de lignes :

| Filtre | Temps | Buffers |
|---|---|---|
| `date(created_at AT TIME ZONE 'UTC') = '2026-03-01'` | 47,6 ms | 24 692 |
| `created_at >= '2026-03-01 00:00+00' AND created_at < '2026-03-02 00:00+00'` | 0,34 ms | 28 |

La version avec fonction a lu la table entière. L'index porte sur `created_at`, pas sur ce que renvoie la fonction.

La même chose se produit avec un littéral du mauvais type. `WHERE id = 1234567` sur la clé primaire bigint a pris 0,036 ms. `WHERE id = 1234567.0` a pris 32,8 ms avec un parallel sequential scan. Le littéral numérique force PostgreSQL à comparer en numeric, ce qui impose un cast de la colonne à chaque ligne, et l'index bigint ne peut alors plus aider.

## TOAST

20 000 lignes, chacune avec une valeur texte en hexadécimal aléatoire. Les valeurs dépassant environ 2 ko sont déplacées hors de la ligne, dans la table TOAST.

| Taille de la valeur | Table principale | Table TOAST | `sum(id)` | `sum(length(body))` |
|---|---|---|---|---|
| 1 ko | 23,4 Mo | 0 Mo | 2,69 ms | 16,9 ms |
| 3 ko | 1,0 Mo | 81,9 Mo | 0,59 ms | 63,8 ms |
| 10 ko | 1,0 Mo | 245,8 Mo | 0,57 ms | 208,9 ms |

Les requêtes qui ne touchent pas la grosse colonne sont devenues plus rapides une fois celle-ci déplacée. Les valeurs de 1 ko sont restées en ligne, donc même `sum(id)` devait lire 23,4 Mo.

## Types

2 000 000 de codes courts comme `code42`, stockés de trois façons, workers parallèles désactivés :

| Type | Table | `WHERE v = 'code42'` |
|---|---|---|
| `char(20)` | 104,4 Mo | 49,4 ms |
| `varchar(20)` | 87,0 Mo | 41,5 ms |
| `text` | 87,0 Mo | 39,7 ms |

`char(20)` complète chaque valeur avec des espaces jusqu'à 20 caractères et stocke ce remplissage. varchar et text donnent le même résultat.

Timestamps stockés en texte à la place (`'2026-03-01 00:00:10'`) :

|  | timestamptz | text |
|---|---|---|
| Octets par valeur | 8 | 20 |
| Index | 44,9 Mo | 81,2 Mo |
| Plage d'une semaine | 2,08 ms, 170 buffers | 2,22 ms, 302 buffers |

La plage en texte ne fonctionne que parce que ce format se trie dans le même ordre que les dates, et que la collation de la base est C.

`sum()` sur 2M de valeurs, workers parallèles désactivés : numeric 98,5 ms, bigint 77,2 ms, double precision 80,2 ms.

## Compter et estimer

`count(*)` sur les 2M de lignes a pris 21,4 ms. Lire `pg_class.reltuples` a pris 0,015 ms et indiquait 2 000 000. Après l'insertion de 200 000 lignes supplémentaires sans ANALYZE, reltuples indiquait toujours 2 000 000, mais `EXPLAIN SELECT * FROM t` estimait 2 151 385. Le planificateur ajuste la densité stockée à la taille actuelle de la table, donc son estimation évolue même quand reltuples ne change pas.

## Les protocoles de pgbench

Recherches ligne par ligne par clé primaire aléatoire, un client, 10 secondes, médiane de 3 :

| `-M` | Transactions par seconde |
|---|---|
| simple | 52 680 |
| extended | 47 337 |
| prepared | 69 168 |

Extended sans requêtes préparées était le plus lent. Il envoie une étape de parse à chaque fois. Prepared ne fait le parse et la planification qu'une seule fois.

## OR contre UNION

Avec un index sur chacune des colonnes `a` et `b`, `WHERE a = 42 OR b = 7` a pris 2,24 ms. Le planificateur a combiné les deux index avec un BitmapOr. Réécrire la requête en UNION de deux requêtes a pris 2,62 ms et lu les mêmes 4 010 buffers. Ici, les deux approches se sont révélées équivalentes.

## Fichiers

- run.py : tous les tests ci-dessus, dans l'ordre. Il contient aussi trois tests que j'ai laissés de côté : un test de préfixe LIKE qui ne montre rien sur une base en collation C, et deux tests d'index composites dont les données ne correspondaient à aucune ligne.
- results.json : sortie brute, incluant chaque exécution.

## Pourquoi ça compte
Ces mesures concrètes illustrent des pièges fréquents et silencieux de PostgreSQL (cast numérique implicite, fonction appliquée à une colonne indexée, LEFT JOIN non optimisé en anti-join) qui dégradent les performances en production — un rappel utile pour toute équipe exploitant PostgreSQL à grande échelle.
