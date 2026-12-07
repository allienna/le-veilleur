---
title: "What Is DuckDB for Graphs?"
date: 2026-12-07
url: "https://substack.com/redirect/ffa3ac3b-3c22-4e1e-b4e8-302384755c88?j=eyJ1IjoiN3Y1bG1jIn0.HlvPOGYPdVknSYzEK1JIj6IFkAFn8zuyjtfU9Mbft9Q"
keywords: ["DuckDB", "graphes", "CSR", "bases de données graphe", "requêtes multi-hop", "LadybugDB"]
theme: "Data"
tone: "research"
used_in: ["2026-12-07"]
---

## Résumé

L'article démonte la promesse « DuckDB pour les graphes » portée par l'extension communautaire DuckPGQ, qui permet d'écrire des requêtes de type GRAPH_TABLE / MATCH directement en SQL sur DuckDB. L'auteur montre que les motifs de longueur fixe sont simplement réécrits en jointures SQL classiques (donc fiables), mais que tout le reste — parcours de longueur variable, plus court chemin, composantes connexes, PageRank — repose sur une structure CSR (Compressed Sparse Row) reconstruite en mémoire à chaque requête puis jetée, ce qui casse sous transactions et reste lent sur les jointures explosives. En face, LadybugDB (héritier de KuzuDB) persiste le CSR sur disque et conserve un moteur dédié aux graphes, ce qui le rend correct en continu et 15× à 44× plus rapide sur les requêtes à forte explosion combinatoire, et jusqu'à 24× plus rapide que Neo4j sur des requêtes interactives complexes.

## Points clés

- DuckPGQ traduit les motifs `MATCH` de longueur fixe en jointures SQL DuckDB classiques, qui héritent donc du moteur relationnel et de la cohérence MVCC — ces requêtes sont correctes.
- Pour tout le reste (chemins de longueur variable, `ANY SHORTEST`, accessibilité, algorithmes de graphe), DuckPGQ reconstruit un CSR éphémère en mémoire à chaque requête, indexé directement par le rowid de stockage brut de DuckDB — sans contrôle de bornes.
- Conséquence : une insertion en transaction suivie d'une requête de chemin provoque un segmentation fault ; une suppression de nœud committée rend la table durablement incapable de répondre à des requêtes de chemin (même après `VACUUM`).
- Sur des bancs d'essai count-only (LSQB), DuckDB 2.0.1 gagne sur 7 requêtes sur 9, mais LadybugDB est 15× puis 44× plus rapide sur les deux requêtes à forte explosion combinatoire (269 et 285 millions de combinaisons intermédiaires).
- Sur un banc de 30 requêtes multi-hop simples (LDBC SNB SF1), LadybugDB bat DuckPGQ sur 22 requêtes sur 30 (gain géométrique moyen de 1,65×) ; DuckPGQ n'est tout simplement pas présent dans le banc de requêtes interactives complexes (IC1–IC14), où LadybugDB va jusqu'à 24× plus vite que Neo4j.
- DuckDB a adopté des techniques avancées de jointure (sideways information passing, worst-case optimal join) qui le rendent très compétitif sur les jointures plates, mais l'absence de CSR persistant sur disque reste le facteur structurel qui limite ses performances sur les graphes complexes.

## Analyse approfondie

**La promesse, et ce que DuckDB exécute réellement.** DuckDB s'est imposé comme moteur colonne embarqué, mono-fichier, sous licence MIT, à exécution vectorisée, capable de traiter des requêtes analytiques sur un simple ordinateur portable plus vite que des clusters coûtant dix fois plus cher. Naturellement, quand des équipes abordent des données connectées (réseaux sociaux, détection de fraude, graphes de connaissance, mémoire d'agents IA), la question « DuckDB fait-il les graphes ? » se pose. La réponse promue par l'extension communautaire DuckPGQ (`INSTALL duckpgq FROM community`) consiste à déclarer une vue de graphe de propriétés SQL:2023 sur des tables DuckDB classiques et à écrire des requêtes `GRAPH_TABLE (... MATCH ...)` directement en SQL, sans base de données séparée ni nouveau format de fichier.

Mais l'exécution se scinde en deux chemins radicalement différents. Les motifs `MATCH` de longueur fixe sont réécrits par `PGQMatchFunction::MatchBindReplace` en jointures SQL ordinaires de DuckDB : ils héritent donc de l'optimiseur relationnel et de l'isolation MVCC, car ce sont littéralement des jointures SQL. Tout le reste — parcours de longueur variable, `ANY SHORTEST`, accessibilité, composantes faiblement connexes, PageRank, clustering — ne peut pas être réduit à des jointures plates. Pour chacune de ces requêtes, DuckPGQ scanne les tables pour construire à la volée une structure CSR (Compressed Sparse Row) éphémère en mémoire, exécute le parcours de chemin sur cette structure, puis la jette une fois la requête terminée.

**Rappel sur le CSR : rowid denses, bitmasks et stockage sur disque.** Pour comprendre à la fois pourquoi DuckPGQ casse sous mutation et pourquoi un moteur de graphe natif prend 15× à 44× d'avance sur les jointures multi-hop lourdes, il faut regarder la structure CSR, cœur du parcours de graphe rapide. Plutôt que de disperser les arêtes dans une table de jointure plate et de sonder une table de hachage à chaque saut, le CSR regroupe toutes les arêtes dans deux tableaux contigus : un tableau d'offsets indexé par un identifiant de sommet dense 0..N-1, et un tableau plat de voisins (avec colonnes de propriétés d'arêtes alignées). Lire tous les voisins du sommet v devient une simple découpe en O(1) — `neighbors[offsets[v] .. offsets[v+1]]` — lue séquentiellement, donc très favorable au cache CPU.

Cet espace de rowid dense 0..N-1 rend aussi efficace le traitement par jointures à base de bitmasks : chaque sommet occupant un offset entier compact, tout sous-ensemble filtré de sommets (par exemple tous les « Person » correspondant à un prédicat, ou tous les nœuds atteints au deuxième saut) devient un bitmask dense — un bit par sommet, donc un million de sommets tient dans 125 Ko de cache L2. Lors des jointures multi-hop et du « sideways information passing » (SIP), vérifier qu'un voisin candidat est valide se réduit à un simple test de bit (`mask[v >> 6] & (1ULL << (v & 63))`) au lieu de hacher des clés et sonder une table de hachage de plusieurs mégaoctets. Ce même espace d'offsets denses transforme aussi les ensembles visités en BFS et les frontières d'algorithmes de graphe en bitsets plats.

Le clivage architectural porte sur l'endroit où vit ce CSR. LadybugDB maintient des structures CSR dédiées sur disque, partitionnées en groupes de nœuds — en-têtes d'offsets compressés, listes de voisins et colonnes de propriétés d'arêtes gérées par son gestionnaire de buffer, avec mises à jour et suppressions suivies proprement dans le stockage par groupe de nœuds (et lisibles directement depuis Parquet/S3 via le format « icebug »). Les graphes persistent sous forme CSR, dépassent la taille de la RAM, et sont prêts à être parcourus immédiatement, sans coût de reconstruction. DuckDB, lui, n'a aucun format CSR sur disque : DuckPGQ construit son CSR uniquement en mémoire, via des scans complets de table à chaque requête de chemin, et le jette à la fin. Pire : parce que DuckPGQ tente d'obtenir des offsets denses « gratuitement » en indexant son CSR en mémoire directement avec le rowid de stockage brut de DuckDB, les mutations transactionnelles le cassent immédiatement.

**D'abord, la correction : que se passe-t-il quand le graphe change ?** Avant de comparer les temps de réponse, une base de données doit survivre à des transactions SQL ordinaires. Des tests MVCC standards (visibilité de ses propres écritures, atomicité du rollback, visibilité des suppressions, cohérence entre requêtes répétées) ont été menés sur DuckPGQ avec un graphe à trois nœuds (Person(1..3), Knows(1→2, 2→3)), en comparant chaque requête PGQ à du SQL classique dans la même transaction.

Le `MATCH` de longueur fixe a passé tous les tests, puisque DuckPGQ le réécrit simplement en jointures DuckDB. Mais toute requête touchant le CSR éphémère de DuckPGQ — chemins de longueur variable, `ANY SHORTEST`, accessibilité, algorithmes de graphe — a échoué sous mutation ordinaire. La cause est architecturale : `CreateCsrVertexFunction` indexe des tableaux C directement avec le rowid de stockage brut de DuckDB (`csr->v[src+2] = cnt`) sans aucune vérification de bornes, en supposant que le rowid est toujours dense dans [0, count). Le stockage MVCC de DuckDB ne garantit jamais cette invariante.

Les lignes non committées à l'intérieur d'une transaction reçoivent des rowid temporaires de l'ordre de 2^55 (36 028 797 018 960 000). Insérer un sommet dans un `BEGIN` puis exécuter une requête de plus court chemin — le motif applicatif le plus basique, « créer un nœud, parcourir depuis lui » — provoque une écriture de tableau non vérifiée qui tue immédiatement le processus de base de données par une erreur de segmentation.

Supprimer un sommet est encore pire, car cela ne requiert aucune transaction ouverte. Un `DELETE FROM Person WHERE id = 2` committé laisse des rowid {0, 2} avec un compte de 2. Chaque requête de chemin suivante alloue un vecteur de taille 2, tente d'indexer la position 2, lève l'erreur `INTERNAL Error: Attempted to access index 2 within vector of size 2`, et invalide définitivement le handle de base de données, forçant un redémarrage. Exécuter `VACUUM Person` ne compacte pas les rowid — la table reste durablement cassée pour les requêtes de chemin jusqu'à être reconstruite de zéro.

```
-- 1. INSERT transactionnel + requête de chemin → segfault du processus
BEGIN;
INSERT INTO Person VALUES (4, 'Dave');  -- rowid local à la transaction ≈ 2^55
SELECT count(*) FROM GRAPH_TABLE (
    pg MATCH p = ANY SHORTEST (a:Person)-[k:Knows]->{1,3}(b:Person)
    COLUMNS (a.name AS an, b.name AS bn)
);
-- Résultat : Segmentation fault dans CreateCsrVertexFunction (processus mort)

-- 2. DELETE committé + requête de chemin → crash permanent et invalidation de la base
DELETE FROM Person WHERE id = 2;       -- laisse un trou de rowid {0, 2}, count = 2
DELETE FROM Knows  WHERE src = 1;
SELECT count(*) FROM GRAPH_TABLE (
    pg MATCH p = ANY SHORTEST (a:Person)-[k:Knows]->{1,3}(b:Person)
    COLUMNS (a.name AS an, b.name AS bn)
);
-- Résultat : INTERNAL Error: Attempted to access index 2 within vector of size 2
-- Résultat : FATAL: database invalidated, must restart (VACUUM ne corrige rien)
```

Deux autres défauts apparaissent même sans supprimer de sommet. Chaque fragment CSR généré code en dur l'identifiant CSR 0 (`create_csr_vertex(0, …)`), si bien que combiner deux requêtes de chemin dans une même instruction via `UNION ALL` ajoute deux fois les arêtes dans le même vecteur de taille fixe et lève une erreur interne — même sur des tables en lecture seule, committées et sans trou. Et une insertion non committée portant uniquement sur une arête évite le segfault (les rowid de sommets restent denses) mais fuit le rowid de stockage transitoire ([0, 36 028 797 018 960 000, 2]) directement au client via `element_id(p)`.

| Test transactionnel | DuckPGQ | LadybugDB |
|---|---|---|
| Insertion + requête de chemin dans une transaction | Segfault du processus dans CreateCsrVertexFunction | Résultats corrects selon le snapshot |
| Suppression d'un sommet, puis requêtes | Crash permanent + handle de base invalidé | Correct immédiatement |
| UNION ALL de deux requêtes de chemin | Erreur interne (id CSR 0 codé en dur) | Correct |
| Identité d'élément sur une arête non committée | Fuite du rowid de stockage transitoire (≈ 2^55) | Identifiants logiques stables |
| Recherches MATCH de longueur fixe | Correct (réécrit en jointures SQL) | Correct |

Tant que DuckPGQ n'indexera pas son CSR par des identifiants denses calculés au niveau du snapshot plutôt que par le rowid brut, ne vérifiera pas les bornes d'écriture du CSR, et n'allouera pas des identifiants CSR distincts par CTE, le `MATCH` de longueur fixe reste la seule partie de l'extension à respecter le contrat transactionnel — et il ne nécessite pas d'extension de graphe pour exécuter de simples jointures SQL.

**Et la vitesse brute des requêtes ? Trois charges de travail comparées.** En laissant de côté les mutations et en se concentrant sur les performances en lecture, la réponse à « DuckDB exécute-t-il bien les requêtes de graphe ? » dépend fortement de la forme de la requête.

*1. Motifs de sous-graphes de comptage uniquement (LSQB).* Le Labelled Subgraph Query Benchmark (LSQB), banc d'essai non officiel largement utilisé pour comparer des motifs de graphe de longueur fixe à comptage uniquement, comporte neuf requêtes. Le partage entre DuckDB 2.0.1 et Ladybug 0.23.1 est révélateur de la différence entre exécution relationnelle et exécution orientée graphe :

| Requête | Compte | DuckDB 2.0.1 (s) | Ladybug 0.23.1 (s) | Plus rapide | Gain |
|---|---|---|---|---|---|
| 1 | 45 515 831 | 0,0938 | 0,1906 | DuckDB | 2,03× |
| 2 | 277 454 | 0,0191 | 0,1379 | DuckDB | 7,22× |
| 3 | 140 736 | 0,0267 | 0,7340 | DuckDB | 27,49× |
| 4 | 3 461 431 | 0,0640 | 0,3065 | DuckDB | 4,79× |
| 5 | 3 703 494 | 0,0725 | 0,1008 | DuckDB | 1,39× |
| 6 | 285 509 755 | 0,9933 | 0,0663 | Ladybug | 14,98× |
| 7 | 6 456 925 | 0,0856 | 0,5372 | DuckDB | 6,28× |
| 8 | 1 848 731 | 0,0834 | 0,2042 | DuckDB | 2,45× |
| 9 | 268 837 983 | 1,0166 | 0,0231 | Ladybug | 44,01× |

Sur sept des neuf motifs à comptage uniquement — jointures relationnelles plates et schémas en étoile à fanout modeste — DuckDB 2.0.1 est nettement plus rapide : c'est exactement ce que son moteur de jointure par hachage est conçu pour dominer. Mais sur les requêtes 6 et 9, où le graphe cesse de ressembler à une jointure en étoile plate et explose en 269 à 285 millions de combinaisons « ami d'un ami » (KNOWS–KNOWS–HAS_INTEREST, plus l'anti-jointure NOT KNOWS pour la requête 9), les jointures binaires plates doivent matérialiser cette explosion intermédiaire ; les listes d'adjacence CSR persistantes et l'exécution factorisée de LadybugDB gardent les liaisons répétées compressées, finissant 15× plus vite sur la requête 6 et 44× plus vite sur la requête 9.

*2. 30 requêtes multi-hop simples sur LDBC SNB SF1 (graph-benchmark-ldbc).* Les requêtes à comptage uniquement ressemblent rarement aux applications de production, qui filtrent, parcourent plusieurs sauts et projettent des attributs de nœuds et d'arêtes. Dans le banc de 30 requêtes de HDC Labs sur le graphe LDBC SNB SF1 (3,18 millions de nœuds, 17,26 millions de relations ; résultats indépendants et non audités, non issus des résultats officiels LDBC), Ladybug 0.23.0 et DuckPGQ sur DuckDB 1.5.6 ont été testés sur la même machine Apple M5, avec six index secondaires ART identiques.

Il faut préciser ce que ce banc mesure réellement : la plupart des 30 requêtes sont de simples recherches sélectives de longueur fixe, exécutées en une ou deux millisecondes. C'est pourquoi le grand gagnant sur beaucoup de ces petites requêtes est FalkorDB, une base dérivée de RedisGraph qui s'appuie sur des jointures en boucle imbriquée indexée (INLJ) pour chaque requête — quand les requêtes sont simples, le moteur avec la structure la plus simple et le moindre coût fixe par requête gagne. Le compromis apparaît immédiatement sur q30, la seule jointure lourde du banc, où le planificateur de FalkorDB associe environ 447 millions de candidats et dépasse les 10 secondes (61,9 s sans limite).

Comme les 30 requêtes sont toutes des motifs `MATCH` de longueur fixe, DuckPGQ reste entièrement sur son chemin sûr de jointures SQL et ne touche jamais à son chemin CSR défaillant. Même sur cette tranche favorable, Ladybug 0.23.0 est plus rapide que DuckPGQ 1.5.6 sur 22 des 30 requêtes, avec un gain moyen géométrique de 1,65× sur l'ensemble du banc (et jusqu'à 5,2× plus rapide sur les parcours sélectifs). DuckPGQ gagne 8 des 30 requêtes, menées par des motifs orientés scan comme q7, q5 et q30.

| Tranche (banc SF1, 30 requêtes) | Ladybug 0.23.0 (ms) | DuckPGQ 1.5.6 (ms) | Ratio |
|---|---|---|---|
| q2 · filtre créateur + contenu | 0,664 | 3,450 | Ladybug 5,20× |
| q4 · parcours multi-hop | 0,346 | 1,545 | Ladybug 4,47× |
| q16 · chemin filtré | 0,773 | 3,400 | Ladybug 4,40× |
| q22 · jointure multi-hop | 1,555 | 5,143 | Ladybug 3,31× |
| q7 · meilleure victoire DuckPGQ | 6,508 | 2,666 | DuckPGQ 2,44× |
| q30 · plus grosse jointure du banc | 42,825 | 26,809 | DuckPGQ 1,60× |
| Les 30 requêtes (Ladybug plus rapide sur 22/30) | 79,24 total | 84,35 total | 1,65× moyenne géométrique |

*3. Requêtes de graphe interactives complexes (graph-benchmark-ldbc-complex).* La troisième charge de travail est celle où les bases orientées graphe gagnent réellement leur place. Le banc complexe de HDC Labs adapte les 14 requêtes de lecture complexes LDBC SNB Interactive (IC1–IC14) sur SF1 (à nouveau indépendant et non audité, non issu des résultats officiels LDBC). Ces requêtes combinent recherche de plus court chemin bornée (`shortestPath((p)-[:knows*1..3]-(friend))` dans IC1), énumération de `allShortestPaths` avec scoring de chaque saut par les réponses bidirectionnelles aux posts et commentaires (IC14), des clauses `OPTIONAL MATCH` chaînées, des agrégations `collect()` imbriquées, et un classement multi-hop.

À noter : DuckPGQ est totalement absent de ce banc. Seuls Neo4j, Kuzu, LadybugDB et lance-csr exécutent les 14 requêtes complexes face aux réponses de référence. Ladybug 0.22.1 valide chaque vérification de réponse de référence, affiche la latence moyenne la plus basse de tous les moteurs testés sur 6 des 14 requêtes (IC4, IC6, IC8, IC10, IC11, IC14), et va jusqu'à 24× plus vite que Neo4j — tandis que Neo4j garde l'avantage, de peu, sur les requêtes IC7 et IC13, très ponctuelles.

| Requête | Neo4j 2026.09.0 (ms) | Kuzu 0.11.3 (ms) | Ladybug 0.22.1 (ms) | Ladybug vs Neo4j |
|---|---|---|---|---|
| IC1 | 51,4 | 13,5 | 36,8 | 1,40× |
| IC2 | 44,7 | 25,0 | 6,1 | 7,34× |
| IC3 | 894,9 | 105,2 | 116,3 | 7,69× |
| IC4 | 13,1 | 29,7 | 5,6 | 2,34× |
| IC5 | 1 022,6 | 747,7 | 263,0 | 3,89× |
| IC6 | 231,2 | 1 114,8 | 9,6 | 23,97× |
| IC7 | 7,1 | 453,7 | 304,7 | 0,02× |
| IC8 | 3,0 | 73,4 | 0,9 | 3,44× |
| IC9 | 802,3 | 131,0 | 57,1 | 14,05× |
| IC10 | 91,7 | 74,9 | 11,5 | 7,94× |
| IC11 | 11,0 | 4,7 | 1,7 | 6,53× |
| IC12 | 133,9 | 92,3 | 22,8 | 5,88× |
| IC13 | 0,9 | 14,2 | 48,5 | 0,02× |
| IC14 | 522,6 | 1 871,2 | 88,0 | 5,94× |

**Algorithmes de jointure : ce que DuckDB a adopté, et où les écarts subsistent.** Il faut reconnaître l'évolution de DuckDB : il a implémenté le « sideways information passing » (SIP), des techniques de « worst-case optimal join » (WCOJ) et plusieurs autres idées d'exécution décrites dans l'article VLDB/CIDR de Kuzu. Ces améliorations expliquent en grande partie pourquoi DuckDB 2.0.1 est si fort sur les jointures plates à comptage uniquement comme les requêtes LSQB 1 à 5, 7 et 8.

Mais des écarts nets subsistent — à la fois sur les jointures explosives plusieurs-à-plusieurs (15× sur la requête 6 de LSQB, 44× sur la requête 9) et sur les charges de travail interactives complexes (IC1–IC14) — pour deux raisons structurelles :

D'abord, la finalité graphe. L'optimiseur, les opérateurs physiques et la feuille de route de DuckDB sont centrés sur le SQL relationnel généraliste sur tables plates. Dans LadybugDB, l'exécution orientée graphe est la charge de travail principale : des représentations de tuples factorisées qui gardent compressées les liaisons de voisins à valeurs multiples plutôt que de matérialiser des produits cartésiens intermédiaires de 285 millions de lignes, des plans de jointure ASP et WCOJ câblés directement dans la planification des motifs Cypher, des opérateurs natifs bidirectionnels de plus court chemin et de jointure récursive, et une estimation de cardinalité conçue pour les distributions de degré très asymétriques.

Ensuite, le CSR sur disque. Les algorithmes de jointure ne fonctionnent pas isolément — ils reposent sur une couche de stockage. Parce que LadybugDB persiste les listes d'adjacence CSR sur disque avec des offsets de groupes de nœuds denses, les opérateurs de jointure peuvent scanner directement des tranches de voisins contiguës, appliquer des filtres de semi-jointure par bitmask dense en cache, et évaluer des intersections multi-voies et des anti-jointures (comme le NOT KNOWS de la requête 9 de LSQB) sans scanner des tables d'arêtes plates pour construire des tables de hachage ou reconstruire un CSR en mémoire à chaque requête. Sans CSR persistant sur disque, même de bons algorithmes de jointure relationnelle continuent de payer le coût du stockage tabulaire plat sous-jacent.

**Ce que signifie vraiment « DuckDB pour les graphes ».** Rien de tout cela ne constitue un argument contre DuckDB. DuckDB excelle en analytique relationnelle, et si les requêtes de graphe ne sont en réalité que des jointures en étoile à deux ou trois tables sur des tables statiques, du SQL DuckDB classique suffira largement. Ce que montrent les tests de correction et les bancs d'essai est plus simple : plaquer une syntaxe de graphe sur un moteur relationnel via un CSR éphémère reconstruit à chaque requête n'équivaut pas à construire un moteur de classe DuckDB dédié aux graphes.

Ce qui a rendu DuckDB transformateur pour les tables n'a jamais été la syntaxe seule. C'était la conception, dès le départ, de la couche de stockage, du moteur d'exécution et de l'empaquetage autour de la charge de travail — colonnes compressées, opérateurs vectorisés, intégration sans dépendance, licence MIT. LadybugDB (qui prolonge l'héritage de recherche CIDR/VLDB 2023 et VLDB 2025 de KuzuDB) applique cette même philosophie, nativement, aux graphes de propriétés : listes d'adjacence CSR colonnes persistantes, exécution factorisée qui tient face à des parcours plusieurs-à-plusieurs de 285 millions de lignes, transactions ACID qui ne plantent pas à l'insertion ou à la suppression d'un sommet, Cypher portable, recherche vectorielle filtrée NaviX évaluée par les pairs, et plus de 220 algorithmes de graphe zéro-copie dans Icebug.

Et il n'est pas nécessaire de choisir l'un en abandonnant l'autre : LadybugDB embarque une extension DuckDB native qui attache directement les fichiers DuckDB, à côté de Parquet, Arrow, Iceberg, Delta, Postgres et du format « icebug » sur stockage objet. DuckDB peut ainsi gérer l'analytique relationnelle sur les tables, tandis que LadybugDB prend en charge le graphe.

## Pourquoi ça compte

Cet article éclaire un piège fréquent en architecture data : confondre « avoir une syntaxe de graphe » et « avoir un moteur de graphe », ce qui est critique pour toute équipe qui envisage DuckPGQ en production sur des graphes mutables ou à forte connectivité plutôt que sur des tables statiques et des jointures simples.
