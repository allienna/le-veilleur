---
title: "Iceberg CDC at Terabyte Scale Without Equality Deletes · Supermetal"
date: 2026-11-30
url: "https://substack.com/redirect/e79e6732-f52d-4995-9920-c08e80f037f4?j=eyJ1IjoiN3Y1bG1jIn0.HlvPOGYPdVknSYzEK1JIj6IFkAFn8zuyjtfU9Mbft9Q"
keywords: ["Apache Iceberg", "CDC", "index clé primaire", "stockage objet", "Supermetal", "benchmark"]
theme: "Data"
tone: "research"
used_in: ["2026-11-30"]
---

## Résumé
Supermetal, éditeur d'un outil de réplication CDC vers Apache Iceberg, annonce un index de clé primaire désormais adossé au stockage objet (via SlateDB) pour son mode "positional-deletes-only", qui évite les equality deletes non supportés par Snowflake et Databricks. Cet index peut croître avec les tables sources à l'échelle du téraoctet sans nécessiter de disque local complet, un cache local (512 Mo par défaut) suffisant à accélérer les lookups. Des benchmarks TPC-H SF1000 (8,66 milliards de lignes) montrent un compromis : le snapshot initial est plus lent (81 min, 1,78 M lignes/s contre 25 min et 5,79 M lignes/s pour les equality deletes), mais le système soutient jusqu'à 20 000 mises à jour/seconde avec une latence sous 37 secondes, pour un coût de lookup d'environ 1,5 centime pour 15,3 millions de changements. L'article détaille l'architecture, la synchronisation de l'index et les coûts de requêtes S3 associés.

## Points clés
- Les equality deletes d'Iceberg ne sont pas supportés par Snowflake ni Databricks ; les positional deletes préservent le libre choix du moteur de requête mais nécessitent un index de clé primaire pour résoudre fichier/position.
- Nouveauté : cet index de clé primaire est désormais adossé au stockage objet (via SlateDB, un key-value store embarqué) plutôt que de reposer entièrement sur le disque local, ce qui permet de répliquer des bases sources à l'échelle du téraoctet.
- Un cache disque local configurable (512 Mo par défaut) accélère les lookups ; dans le benchmark, l'index complet (42,6 Go pour 8,66 milliards de clés) était environ 80 fois plus gros que ce cache.
- La synchronisation de l'index repose sur une comparaison (diff) des manifests Iceberg pour ne retraiter que les fichiers ajoutés/supprimés, et sur un marqueur de séquence de snapshot pour la reprise après crash.
- Sur TPC-H SF1000, le débit de snapshot chute (5,79 M → 1,78 M lignes/s) avec l'index, mais le système tient jusqu'à 20 000 mises à jour/s avec une latence de bout en bout sous 37 secondes.
- Le coût des lookups d'index reste marginal : environ 1,5 centime pour 15,3 millions de changements traités, et environ 0,60 $ par connecteur sur 30 jours en cas de source inactive.

## Analyse approfondie
La promesse d'Apache Iceberg est l'interopérabilité. Écrire une table une seule fois et la requêter depuis n'importe quel moteur. Un writer CDC peut enregistrer les clés des lignes supprimées dans des fichiers equality delete, laissant aux moteurs de requête le soin de faire correspondre ces clés avec les fichiers de données. Snowflake et Databricks ne les supportent pas. Le Copy-on-Write évite les fichiers delete en réécrivant les fichiers de données concernés, y compris leurs lignes inchangées.

Notre précédente version d'Iceberg a introduit un mode Merge on Read (MoR) utilisant uniquement des positional deletes, afin de préserver le libre choix du moteur de requête. Un index local de clé primaire permet à Supermetal de résoudre les mises à jour et suppressions vers des positions exactes de fichier et de ligne. L'index local conserve une correspondance pour chaque clé primaire vivante, si bien que son empreinte disque croît avec le nombre de clés.

Pour les bases de données source à l'échelle du téraoctet, nous avons voulu pousser cette conception plus loin.

Et si l'index pouvait grossir en même temps que les tables Iceberg sur le stockage objet ?

Supermetal propose désormais un index de clé primaire adossé au stockage objet pour ce mode. Les connecteurs peuvent ainsi répliquer une base de données source en croissance sans provisionner de disque local pour l'index complet.

### Associer les clés aux positions de ligne

Le CDC identifie les lignes modifiées par clé primaire. Les positional deletes d'Iceberg ont besoin du fichier de données et de la position de ligne. Supermetal écrit ces fichiers pendant le snapshot initial puis lors du CDC suivant, ce qui lui permet d'enregistrer la position de chaque clé dans l'index et de mettre à jour cette correspondance au fil des changements de lignes.

**Index de clé primaire pour les commandes**

| id | Fichier de données | Position |
|---|---|---|
| 42 | orders-0001.parquet | 17 |
| 43 | orders-0001.parquet | 31 |
| 44 | orders-0002.parquet | 5 |

Pour une mise à jour de la commande 42, l'index renvoie orders-0001.parquet, position 17. Supermetal écrit la ligne de remplacement et un positional delete, puis met à jour la correspondance après le commit Iceberg.

Supermetal émet des deletion vectors pour les tables V3 ou des position delete files pour les tables V2. Les moteurs de requête lisent des fichiers de données et des fichiers delete Iceberg standards, le support dépendant de la version de table.

### Déplacer l'index vers le stockage objet

Le nouvel index utilise SlateDB, un magasin clé-valeur embarqué qui s'exécute dans le process. SlateDB regroupe les mises à jour de l'index en fichiers triés et immuables sur le stockage objet, et les fusionne via une compaction en arrière-plan.

Un cache disque local configurable accélère les lookups, avec une valeur par défaut de 512 Mo par connecteur. L'index complet grossit en même temps que les tables Iceberg sur le stockage objet.

#### L'index vit aux côtés des tables Iceberg

### Mise en cache et lookups

Les tables transactionnelles croissent souvent par insertions, tandis que les mises à jour et suppressions se concentrent sur un petit ensemble de clés « chaudes ». Une table de commandes peut conserver des années d'historique alors que la plupart des changements concernent les commandes récentes. Les lookups répétés sur ces clés réutilisent des blocs mis en cache de l'index de clé primaire, même lorsque l'index complet est bien plus grand que le cache.

Les mises à jour réparties sur l'ensemble du jeu de données sont plus exigeantes car un petit cache couvre une plus faible part des clés accédées. Un cache plus grand peut réduire les requêtes vers le stockage objet en couvrant une plus grande part de cet ensemble de travail.

### Maintenir l'index synchronisé

La compaction de table et les writers externes peuvent déplacer des lignes vers de nouveaux fichiers et de nouvelles positions. Supermetal compare (diffs) les manifests du snapshot indexé et du snapshot Iceberg courant pour identifier les fichiers de données ajoutés et supprimés. Pendant la réparation incrémentale, il invalide les positions de ligne dans les fichiers supprimés et lit les colonnes de clé primaire des fichiers ajoutés pour enregistrer leurs nouvelles positions. Les fichiers de données inchangés ne sont pas réanalysés.

Si les snapshots nécessaires ont expiré, Supermetal reconstruit l'index en lisant les colonnes de clé primaire sur l'ensemble des fichiers de données actuels de la table, en tenant compte des suppressions existantes.

Supermetal valide (commit) les changements de table avant de mettre à jour l'index ; un crash entre ces deux étapes peut donc laisser l'index en retard. L'index enregistre la séquence de snapshot Iceberg qu'il couvre. La récupération compare ce marqueur avec la table validée pour identifier les changements que l'index n'a pas encore appliqués.

### Benchmarks : TPC-H SF1000

Ces benchmarks comparent le coût, côté écriture, des equality deletes avec la construction et la maintenance de l'index de positional delete.

TPC-H SF1000 correspond à l'échelle nominale de 1 To, avec 8 tables et 8 659 989 739 lignes. Nous l'avons d'abord répliqué avec des equality deletes et sans index, puis avec l'index de clé primaire adossé au stockage objet et des deletion vectors. Les deux exécutions ont utilisé la même source, le même hôte de réplication et les mêmes réglages cible.

| Composant | Equality deletes | Mode positional-deletes-only (index PK) |
|---|---|---|
| Source | Amazon RDS pour PostgreSQL sur db.m9g.16xlarge | |
| Hôte de réplication | Une instance EC2 m8azn.3xlarge avec 12 vCPU et 48 Gio de RAM dans us-west-2 | |
| Cible | Iceberg V3 sur S3 | |

Les deux exécutions CDC ont utilisé un intervalle de flush de 30 secondes. Supermetal met en tampon les transactions pendant cette fenêtre, puis flush le lot pour le chargement vers la cible.

La latence de lecture mesure le temps entre le commit source et le moment où le pipeline source traite le changement. La latence d'écriture inclut l'accumulation du lot et le traitement côté cible jusqu'à son achèvement.

Les graphiques montrent une exécution de chaque mode.

#### Référence : Equality deletes

Le snapshot a atteint le temps réel en 25 minutes, avec une moyenne de 5,79 millions de lignes par seconde sur 8,66 milliards de lignes.

La latence de bout en bout maximale observée est restée inférieure à 33 secondes jusqu'à 50 000 mises à jour par seconde. Au palier de 55 000, elle est montée à environ 41 secondes. Dans la vue Breakdown, cette hausse apparaît dans la latence de lecture, tandis que la latence d'écriture reste proche de 30 secondes.

#### Mode positional-deletes-only

La seconde exécution a utilisé le profil Performance de l'index sur stockage objet, qui alloue davantage de mémoire aux écritures d'index et exécute plus de compactions en parallèle pendant les snapshots.

Le pipeline vectorisé de Supermetal traite les données par lots colonnaires via l'encodage Parquet. Le mode positional-deletes-only ajoute un traitement ligne par ligne à ce chemin. Chaque clé primaire doit être extraite et associée à son fichier et sa position de ligne.

Le snapshot a atteint le temps réel en 81 minutes, avec une moyenne de 1,78 million de lignes par seconde. La compaction d'index en arrière-plan s'est poursuivie pendant 68 minutes supplémentaires après le passage du connecteur en CDC. Le test de charge CDC a commencé une fois la compaction terminée, donc ces résultats ne mesurent pas le débit de mise à jour soutenu pendant ce chevauchement.

Après compaction, les fichiers d'index actifs occupaient 42,6 Go pour 8,66 milliards de clés, avec un cache disque local de 512 Mo. L'index actif était environ 80 fois plus volumineux que son cache disque local.

Avec l'index et le même intervalle de flush de 30 secondes, la latence de bout en bout maximale observée est restée inférieure à 37 secondes jusqu'à 20 000 mises à jour par seconde. Au palier de 25 000, les lookups d'index ont pris plus de temps et la latence maximale observée a atteint environ 115 secondes. Le pipeline attend le traitement de la transaction avant de consommer davantage d'enregistrements source, donc les délais de lookup ralentissent aussi la consommation côté source. Cette attente apparaît dans la latence de lecture, tandis que la latence d'écriture reste inférieure à environ 34 secondes.

| Comparaison des snapshots SF1000 | Equality deletes | Mode positional-deletes-only (index PK) |
|---|---|---|
| Temps du snapshot jusqu'au temps réel | 25 minutes | 81 minutes |
| Débit moyen du snapshot | 5,79 millions de lignes/s | 1,78 million de lignes/s |

### Coûts des lookups d'index

Pendant le benchmark CDC jusqu'à 20 000 mises à jour par seconde, Supermetal a lu 15,3 millions de changements. L'index a effectué environ 37 600 requêtes GET durant cet intervalle, soit environ 1,5 centime au tarif S3 Standard GET.

Les coûts de lookup en production dépendent du volume de mises à jour, de la localité des clés et de la taille du cache. Les changements ordonnés du benchmark favorisaient le partage de lecture de blocs et la réutilisation du cache disque local de 512 Mo. Pour un même volume de mises à jour, des changements dispersés dans l'index peuvent nécessiter davantage de requêtes GET. Un cache plus grand peut réduire ces requêtes en retenant une plus grande part des blocs accédés.

Lorsque la source est inactive, le polling en arrière-plan détermine le coût de requête courant. Un test séparé sur SF10 avec les intervalles de polling par défaut a mesuré 0,58 requête GET par seconde, soit environ 0,60 $ par connecteur sur 30 jours. Un polling plus fréquent augmente les coûts de requête. Ces chiffres couvrent les requêtes GET de l'index pendant les intervalles de CDC et d'inactivité mesurés. Le stockage et les autres types de requêtes sont facturés séparément.

### Conclusion

Notre mode positional-deletes-only préserve le libre choix du moteur de requête Iceberg. Le nouvel index de clé primaire adossé au stockage objet porte cette approche à l'échelle du téraoctet pour les bases de données source. L'index complet vit désormais aux côtés des tables Iceberg, et le disque local sert de cache pour garder des lookups rapides.

## Pourquoi ça compte
Ce billet illustre un compromis d'architecture concret dans l'écosystème Iceberg (compatibilité multi-moteurs vs coût de maintenance d'index), avec des chiffres de benchmark précis à l'échelle du téraoctet — une référence utile pour qui évalue des pipelines CDC vers un lakehouse Iceberg compatible Snowflake/Databricks.
