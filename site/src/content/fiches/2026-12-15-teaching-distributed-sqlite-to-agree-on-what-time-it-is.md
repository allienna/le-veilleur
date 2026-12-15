---
title: "Teaching distributed SQLite to agree on what time it is"
date: 2026-12-15
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fphilipotoole.com%2Fteaching-distributed-sqlite-to-agree-on-what-time-it-is%2F%3Futm_source=tldrdev/1/010001a2747d8a10-eeff6172-8d81-40d0-9e0b-3e3b7b75a264-000000/ZckyYzRZ7cHqD_wSXFlSEatAq7Tln7sWtdCXqIvn1uM=452"
authors: ["Philip O'Toole"]
keywords: ["SQLite", "rqlite", "Raft", "réplication", "VFS", "déterminisme"]
theme: "Software"
tone: "research"
used_in: ["2026-12-15"]
---

## Résumé

rqlite est une base relationnelle distribuée construite sur SQLite et le protocole de consensus Raft. Elle réplique les instructions SQL telles quelles (réplication par instructions), ce qui pose problème avec les fonctions non déterministes comme `CURRENT_TIMESTAMP`. Jusqu'ici, rqlite réécrivait le SQL pour y injecter l'heure en littéral, une méthode fragile. La version 10.9.0 adopte une autre approche: un VFS d'horloge (« Clock VFS ») fige l'heure que SQLite perçoit pendant l'exécution de chaque entrée du log, et tous les nœuds obtiennent donc les mêmes valeurs.

## Points clés

- La réplication par instructions de rqlite peut produire des données différentes d'un nœud à l'autre dès qu'une instruction appelle une fonction non déterministe, par exemple `datetime('now')`.
- L'ancienne solution, qui consistait à réécrire le SQL, avait trois défauts: un parseur incomplet, l'absence de prise en charge de « now » passé en paramètre lié, et l'impossibilité de gérer les colonnes avec `DEFAULT CURRENT_TIMESTAMP`.
- La nouvelle solution surcharge uniquement `xCurrentTime` et `xCurrentTimeInt64` du VFS de SQLite. Les autres appels sont délégués au VFS par défaut.
- Le nœud qui reçoit la requête enregistre l'horodatage dans l'entrée Raft. Chaque nœud « épingle » ensuite l'horloge à cette valeur pendant l'exécution, y compris lors d'un rejeu après redémarrage. L'épinglage ne vaut que pour la connexion en écriture et dure le temps de l'instruction.
- Il reste des limites: le modificateur `localtime` avec des fuseaux horaires différents, les extensions qui lisent l'horloge directement, et la dérive des horloges des nœuds. Les fonctions aléatoires sont la prochaine étape.

## Analyse approfondie

_Cette section suit la structure de l'article original. C'est une restitution détaillée rédigée en français, pas une traduction mot à mot._

### Contexte

L'auteur présente rqlite comme une base relationnelle légère, open source et tolérante aux pannes, fondée sur SQLite et sur Raft. La version 10.9.0 permet pour la première fois à tous les nœuds d'un cluster de s'accorder sur le sens de `CURRENT_TIMESTAMP`. La correction ne consiste pas à réécrire le SQL. Elle consiste à prendre le contrôle de l'horloge de SQLite.

### Comprendre le problème

Depuis sa première version, rqlite pratique une réplication par instructions (*statement-based replication*). Les instructions SQL sont en général stockées dans le log Raft sous la forme exacte où elles ont été reçues. Chaque nœud lit ce log et applique les instructions à sa copie locale de SQLite.

Une instruction qui contient une fonction non déterministe peut alors donner des données différentes selon le nœud, ce qui ne doit pas arriver. L'exemple donné est `INSERT INTO foo (n) VALUES(datetime('now'))`. Chaque nœud évalue `datetime()` de son côté et obtient presque sûrement une valeur légèrement différente. Un nœud qui rejoint le cluster plus tard et rejoue le log Raft obtiendra lui aussi une valeur différente.

### L'ancienne solution

Le nœud qui recevait la requête analysait chaque instruction SQL. Si elle contenait une fonction temporelle non déterministe, il la réécrivait en remplaçant la valeur par l'heure courante sous forme littérale. Le schéma de l'article montre cette logique. Le log Raft est en réalité présent sur chaque nœud, et le « nœud récepteur » est l'un des nœuds 1, 2 ou 3.

### Une approche imparfaite

Cette méthode avait des limites, toutes documentées mais gênantes à l'usage:

1. La couverture du parseur SQL n'était pas complète. Des rapports de bugs signalaient parfois des instructions SQLite valides qui n'étaient pas analysées. Ils se corrigeaient facilement, mais il restait difficile de garantir une couverture complète de la syntaxe.
2. rqlite ne réécrivait pas les fonctions temporelles quand l'instruction était paramétrée et que *now* était un paramètre lié (**bound**).
3. Le client pouvait éviter ces deux problèmes en fournissant des horodatages littéraux, donc en évitant toute instruction non déterministe. Le troisième problème était inévitable: les tables dont des colonnes ont pour valeur par défaut l'heure courante.

L'auteur donne l'exemple d'une table `notes` avec `created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP`. Ce schéma est très courant, donc ne pas le gérer correctement était un défaut important. Si le client n'indiquait pas `created_at`, chaque nœud pouvait y mettre une valeur légèrement différente. Pire, un nœud qui rejouait le log plus tard obtenait un horodatage encore plus tardif.

### Le VFS de SQLite entre en scène

Le VFS est la couche d'abstraction qui rend SQLite portable d'un système d'exploitation à l'autre. Il expose deux fonctions: `xCurrentTime` (qui renvoie un `double`) et `xCurrentTimeInt64` (qui renvoie un entier 64 bits). SQLite les appelle pour savoir quelle heure il est « maintenant ». On peut donc contrôler l'heure que SQLite croit avoir.

Il n'est pas nécessaire d'écrire un VFS complet. Tous les autres appels sont transmis au VFS par défaut, et seules ces deux fonctions sont gérées par le *Clock VFS*.

Le fonctionnement est le suivant. Comme avant, le nœud récepteur relève l'horodatage courant. Au lieu de réécrire l'instruction, il l'enregistre avec le SQL dans l'entrée du log Raft. Quand chaque nœud traite cette entrée, il configure d'abord le Clock VFS pour qu'il renvoie l'heure enregistrée chaque fois que SQLite demande l'heure. L'auteur appelle cela le *clock pinning*. Il s'applique aussi au rejeu du log après un redémarrage.

Deux précisions importantes: l'épinglage n'existe que pendant l'exécution de l'instruction, et il ne concerne que la connexion en écriture. Les connexions en lecture seule ne sont jamais épinglées. Un second schéma montre comment tous les nœuds obtiennent les mêmes horodatages.

### Les signes d'une bonne solution

La correction passe du texte SQL à l'environnement d'exécution de SQLite. Elle couvre donc tout ce qui lit l'horloge: valeurs par défaut, triggers, « now » en paramètre lié, et instructions que le parseur ne sait pas traiter. L'objectif était de résoudre la fragilité du parsing, et le problème de `CURRENT_TIMESTAMP` s'est résolu en chemin. Pour l'auteur, une conception qui résout aussi un second problème est une meilleure approche.

### Presque à toute épreuve

Certaines limites subsistent. Aucune n'est nouvelle, elles existaient dans les versions précédentes:

- Le modificateur `localtime` peut encore donner des résultats différents si les nœuds sont dans des fuseaux horaires différents.
- Des extensions SQLite peuvent lire l'horloge directement, en contournant le VFS.
- Si les horloges des nœuds sont décalées, cela pose aussi problème. L'auteur y voit une question d'exploitation, que la documentation doit traiter.

### Prochaines étapes

L'autre grande catégorie de fonctions non déterministes est celle des fonctions aléatoires. Par exemple, `INSERT INTO foo (n) VALUES(random())` produira presque sûrement des données différentes sur chaque nœud si rqlite n'intervient pas. rqlite réécrit aujourd'hui ces fonctions, avec en grande partie les mêmes défauts. Le hasard sera donc le prochain chantier, avec peut-être une approche un peu différente.

**Mise à jour:** la deuxième partie de la série est publiée. Elle explique comment la génération de nombres aléatoires a été corrigée (« Loading the dice in SQLite »).

## Pourquoi ça compte

Le cas montre comment résoudre le déterminisme d'une réplication par instructions en agissant sur l'environnement d'exécution plutôt que sur le texte SQL. Cette approche s'applique à tout système qui réplique des commandes (bases distribuées, machines à états répliquées, event sourcing).
