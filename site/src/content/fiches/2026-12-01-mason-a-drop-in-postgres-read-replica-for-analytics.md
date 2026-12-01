---
title: "Mason: a drop-in Postgres read replica for analytics"
date: 2026-12-01
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fmasondata.ai%2F%3Futm_source=tldrdata/1/010001a22c28abbb-c29c9120-d268-4970-a5dc-b8f486f1e8ca-000000/Oo56mtOO7HZCLfk_6TkbvSbEopK2zNPAFOhV4EM3z4Y=452"
keywords: ["Postgres", "DuckDB", "analytique", "réplica de lecture", "RBAC", "agents IA"]
theme: "Data"
tone: "news"
used_in: ["2026-12-01"]
---

## Résumé
Mason est un outil léger qui se présente comme un remplaçant « drop-in » pour un réplica de lecture Postgres, conçu pour accélérer massivement les requêtes analytiques tout en conservant la même syntaxe SQL et les mêmes résultats. Il fonctionne en synchronisant les données Postgres choisies vers le moteur colonne de DuckDB, puis en réécrivant les requêtes à la volée pour qu'elles s'exécutent le plus vite possible sur ce moteur. Sur des requêtes de type comptage/agrégation sur de grandes tables, les benchmarks montrent des gains allant de 16× à 467× par rapport à Postgres natif, mais Mason reste plus lent pour des lectures ponctuelles par clé primaire. L'outil cible particulièrement les cas d'usage liés aux agents IA, avec contrôle d'accès par rôle, journalisation des requêtes et support natif du protocole MCP.

## Points clés
- Mason tourne comme un unique processus Node.js, installable et exécutable localement en quelques commandes (`npm i -g @mason-data/cli`).
- Il synchronise des tables/colonnes choisies depuis Postgres vers DuckDB, selon trois modes : à la demande, par polling, ou par réplication logique.
- Les requêtes d'agrégation sur de grosses tables sont de 16× à 467× plus rapides qu'avec Postgres natif ; en revanche, les lookups par clé primaire sont 3× à 6× plus lents.
- Fonctionnalités orientées agents IA : un utilisateur par agent, contrôle d'accès par rôle (RBAC), sécurité au niveau des lignes (row-level security), et serveur MCP intégré compatible avec Claude Code ou ChatGPT.
- Compatibilité avec les outils de supervision existants (Prometheus, Grafana, Datadog, CloudWatch) via des endpoints `/metrics` et `/healthz`, plus une interface web (`mason ui`).
- Table « tables générées » équivalente à des vues matérialisées maintenues automatiquement à jour, sans charge supplémentaire sur la base de données source.

## Analyse approfondie
# Un remplacement léger et direct pour votre réplica de lecture Postgres.

Même SQL, mêmes réponses. **Mais extrêmement rapide pour les requêtes analytiques.**

```
SELECT response_code, count(*)
FROM requests
GROUP BY response_code
```
**10 millions de lignes**

Même SQL, même réponse, 81× plus rapide

| response_code | count |
|---|---|
|  | 7 412 604 |
|  | 1 502 931 |
|  | 846 118 |
|  | 238 347 |

AWS m7g.xlarge · 4 vCPU · 16 Gio RAM · EBS gp3

## Pourquoi Mason

- **Léger :** Mason est un unique processus Node.js que vous pouvez exécuter n'importe où. Il conserve toute sa configuration et les données synchronisées localement, dans le dossier où vous l'exécutez.
- **Rapide :** Mason synchronise vos données Postgres dans le moteur colonne de DuckDB, et réécrit vos requêtes Postgres à la volée dans la forme que DuckDB exécute le plus rapidement.
- **Postgres :** Mason est conçu dès le départ pour reproduire la syntaxe et le comportement de Postgres (et non ceux de DuckDB), afin que vous puissiez pointer vos requêtes Postgres existantes vers lui en toute confiance.
- **Réplica de lecture :** Vous choisissez quelles tables et colonnes synchroniser depuis votre base Postgres, et la façon dont chacune reste synchronisée : à la demande, par polling, ou par réplication logique.
- **Conçu pour les agents IA :** Ajoutez un utilisateur par agent, avec un contrôle d'accès basé sur les rôles (RBAC) qui limite les tables, colonnes et lignes que chacun peut lire. Chaque requête est journalisée avec qui l'a exécutée, le SQL envoyé, sa durée d'exécution et, si elle a été refusée, comment la corriger. Mason intègre également le support de MCP.

## Essayez-le en quelques minutes, exécutez-le n'importe où

```
$ npm i -g @mason-data/cli
$ cd my-app
# indiquez à Mason quelle base Postgres synchroniser
$ mason init 'postgres://me:secret@db.example.com:5432/my_db'
# choisissez les tables à synchroniser
$ mason add orders customers
# démarrez Mason localement et attendez la fin de la première synchronisation
$ mason start && mason wait
# obtenez une URL de connexion pour votre client Postgres préféré
$ mason user add me
# obtenez des résultats rapides
$ psql "postgres://me:<password>@localhost:5433/mason" -c "SELECT country, sum(amount) FROM orders JOIN customers ON customers.id = customer_id GROUP BY country"
# ou donnez-le à votre agent de code
$ claude mcp add mason --env MASON_URL="postgres://me:<password>@localhost:5433/mason" -- mason mcp
# terminé ? arrêtez Mason et supprimez sa copie synchronisée de vos données
$ mason stop && mason destroy
```

## Là où Mason est rapide, et là où il ne l'est pas

### Rapide

Les requêtes qui lisent beaucoup de lignes, comme les comptages, sommes et regroupements (group-by) sur de grandes tables. Le genre de requêtes que lancent les tableaux de bord, les rapports et les agents IA.

### Pas rapide

Les requêtes qui récupèrent peu de lignes mais beaucoup de colonnes, comme rechercher une commande précise par son identifiant. Mason est le plus performant lorsque vous interrogez beaucoup de lignes sur peu de colonnes.

| Requête | Postgres (s) | Mason (s) | Mason est |
|---|---|---|---|
| Comptage par statut, 10 M de lignes, 10 clients | 21,721 | 0,2595 | 84× plus rapide |
| Comptage par statut, 100 M de lignes, 1 client | 216,068 | 0,4624 | 467× plus rapide |
| ``` SELECT status, count(*) FROM orders GROUP BY status ORDER BY status ``` |  |  |  |
| Revenu par mois (une jointure), 10 M de lignes, 10 clients | 43,909 | 2,758 | 16× plus rapide |
| Revenu par mois (une jointure), 100 M de lignes, 1 client | 335,059 | 6,685 | 50× plus rapide |
| ``` SELECT date_trunc('month', o.created_at) AS month,        date_trunc('year', c.created_at) AS signup_year,        sum(o.amount) AS revenue FROM orders o JOIN customers c ON c.id = o.customer_id GROUP BY 1, 2 ORDER BY 1, 2 ``` |  |  |  |
| Lookup par clé primaire, 10 M de lignes, 10 clients | 0,0388 | 0,2341 | 6,0× plus lent |
| Lookup par clé primaire, 100 M de lignes, 1 client | 0,0366 | 0,1013 | 2,8× plus lent |
| ``` SELECT * FROM orders WHERE id = '7c9e6679-7425-40de-944b-e07fc1f90ae7' ``` |  |  |  |

À partir d'un démarrage à froid : chaque moteur a été redémarré et le cache de pages vidé avant chaque exécution. 1 ou 10 clients envoient la requête au même instant, et le temps mesuré correspond à l'instant où chaque client a reçu sa réponse, médiane sur 3 exécutions. Les résultats réels varieront selon la taille et la distribution de vos données.

## Fonctionnalités

- **Contrôle d'accès basé sur les rôles :** Mason attribue à chaque outil, agent IA ou client son propre identifiant de connexion, et son rôle déterminé quelles tables et colonnes il peut lire. Vous pouvez ajouter, désactiver ou supprimer un utilisateur à tout moment, et le changement prend effet immédiatement.
- **Sécurité au niveau des lignes :** Vous pouvez limiter chaque utilisateur à ses propres lignes, par exemple les lignes appartenant à un seul client. Mason applique la même limite aux tables liées en suivant leurs clés étrangères.
- **Tables générées :** Elles ressemblent à des vues matérialisées, mais Mason les maintient à jour pour vous. Elles n'ajoutent aucune charge supplémentaire sur votre base de données.
- **MCP :** Mason dispose de son propre serveur MCP, permettant à des agents IA comme Claude Code ou ChatGPT de consulter vos tables et d'exécuter des requêtes. Chaque agent ne peut voir que ce que son rôle autorise.
- **Supervision (monitoring) :** Mason fonctionne avec les outils de supervision que vous utilisez déjà. Prometheus et Grafana peuvent lire ses métriques sur `/metrics`, et les contrôles de disponibilité, Kubernetes et ECS peuvent vérifier son état de santé sur `/healthz`. Il écrit ses logs sur stdout, afin que Datadog ou CloudWatch puissent les collecter. Vous pouvez aussi revenir sur chaque requête, chaque événement de synchronisation et l'activité de Mason, avec `mason logs` et `mason usage`.
- **Listes blanches IP et TLS :** Vous pouvez limiter chaque utilisateur aux adresses IP depuis lesquelles il se connecte. Mason peut également chiffrer chaque connexion, avec votre propre certificat ou avec un certificat qu'il génère pour vous.
- **Interface web :** Exécutez `mason ui` pour ouvrir une page web où vous pouvez ajouter des tables et des utilisateurs. La page affiche aussi en temps réel les requêtes, l'usage et les événements de synchronisation.

## Pourquoi ça compte
Mason illustre une tendance de fond : rendre les bases Postgres existantes directement exploitables par des agents IA et des charges analytiques, sans migration vers un entrepôt de données séparé, tout en ajoutant les garde-fous de sécurité (RBAC, row-level security) désormais indispensables quand des agents autonomes accèdent aux données de production.
