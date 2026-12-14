---
title: "AI skills for analysts and BI developers"
date: 2026-12-14
url: "https://open.substack.com/pub/nastengraph/p/ai-skills-for-analysts-and-bi-developers?utm_source=multiple-personal-recommendations-email&utm_medium=email&token=eyJ1c2VyX2lkIjo0NzU1OTI2MjgsInBvc3RfaWQiOjIyOTEwMTY5NCwiaWF0IjoxNzk3MTgyOTQwLCJleHAiOjE3OTk3NzQ5NDAsImlzcyI6InB1Yi0yNTYzODc2Iiwic3ViIjoicG9zdC1yZWFjdGlvbiJ9.4S_LoPFhkukFkiolGMbSnayJY7E-_PRFgzJpSrAMNkk"
authors: ["Nastengraph"]
keywords: ["skills IA", "analystes BI", "visualisation de données", "validation des données", "Tableau et Power BI", "gouvernance des données"]
theme: "Data"
tone: "opinion"
used_in: ["2026-12-14"]
---

## Résumé
L'auteur propose une sélection, classée par tâche, de « skills » d'IA destinés aux analystes et aux développeurs BI. Elle couvre la visualisation, la validation de données, le SQL/dbt/Excel, Tableau, Power BI, Superset/Redash et la gouvernance. Selon lui, un skill ne résout pas tout, mais il consigne par écrit des vérifications qu'un analyste, même expérimenté, peut oublier de demander. Il a testé les skills d'analyse du plugin data d'Anthropic sur un jeu de données Airbnb, et il recommande de commencer par un seul skill sur une tâche bien connue, avec et sans skill, puis de comparer.

## Points clés
- Un skill donne un bon point de départ et rend les vérifications analytiques plus faciles à retenir et à répéter. Les projets communautaires hébergés sur GitHub profitent en outre de l'expérience de chacun.
- La liste est classée par tâche : visualisation et dashboards, analyse et validation, SQL/dbt/Excel, Tableau, Power BI, Superset et Redash, stratégie BI et gouvernance. Certains skills viennent des éditeurs, d'autres de la communauté, et tous n'ont pas été testés en conditions réelles.
- Test sur le jeu de données Airbnb (74 111 annonces) : le skill de validation signale le piège de `log_price`, car présenter 119,35 comme moyenne arithmétique la sous-estimerait de 25,6 %. Le skill d'analyse montre que le classement des villes s'inverse (NYC contre DC) une fois la comparaison restreinte à un type de logement comparable.
- Pour un dashboard existant, l'enchaînement suggéré est : Roast my chart → Validate data → Analyze. Pour une nouvelle analyse, on part de la question et on explore les données avant de penser aux graphiques.
- Les skills ne remplacent pas la revue humaine : il faut ajouter ses propres questions sur le contexte métier (qui utilise le dashboard, quelle décision il éclaire, ce qu'on peut retirer).

## Analyse approfondie
Je ne suis pas un gros utilisateur de skills, mais j'ai constaté une différence avec et sans. Et parfois, je suis simplement trop paresseux pour écrire les miens.

Je suis aussi d'accord avec Enrico Bertini : les skills peuvent bien fonctionner comme projets développés par la communauté. Chacun apporte une expérience différente, repère des erreurs et ajoute des vérifications que d'autres pourraient manquer. C'est une bonne chose de voir ces projets sur GitHub, où d'autres peuvent contribuer.

Un skill ne réglera pas tout à votre place, mais il peut fournir un bon point de départ. C'est particulièrement vrai pour le travail analytique : même un analyste expérimenté peut oublier de demander à l'IA de vérifier quelque chose qu'il vérifierait normalement lui-même. Avoir ces vérifications écrites dans un skill facilite leur mémorisation et leur répétition.

Voici donc une sélection pour les analystes et les développeurs BI, regroupée par tâche. Certains skills viennent des équipes qui conçoivent les produits, d'autres sont des projets communautaires. Je ne les ai pas tous testés sur de vrais projets : considérez cela comme une présélection à essayer.

### Visualisation de données et dashboards

- **Roast my chart — holtzy**
Un second regard sur un graphique : surcharge visuelle, échelles trompeuses, couleurs, libellés, et éléments précis à corriger. Utile quand un graphique est techniquement correct mais reste difficile à lire.

**Retour d'expérience :** il produit une bonne checklist de points à revoir. Je n'avais pas de jeu de données, donc les libellés étaient approximatifs.

- **Data visualization — NTCoding**
Aide au choix du type de graphique, à la hiérarchie visuelle, aux interactions et à l'implémentation.

Pour la revue d'un dashboard, j'ajouterais quelques questions de mon cru :

- Qui va l'utiliser ?
- Que doivent-ils comprendre ?
- Quelle décision vont-ils prendre ?
- Pourquoi ont-ils besoin de ce niveau de détail ?
- Que pourrait-on retirer sans perdre beaucoup de valeur ?

**Retour d'expérience :** une revue visuelle peut améliorer la lisibilité. Ces questions permettent de vérifier si le dashboard est utile au départ.

### Analyse et validation des données

J'ai utilisé le jeu de données des prix Airbnb pour les tester.

Ces quatre skills proviennent du plugin data d'Anthropic :

- **Explore data**
Pour démarrer avec un jeu de données inconnu : comprendre sa structure, repérer les valeurs manquantes, les doublons et les enregistrements suspects.

**74 111 annonces**, 29 colonnes, six villes.

Aucun identifiant d'annonce en double, aucune ligne entièrement dupliquée.

La ville, le type de logement et `log_price` sont complets.

**24,7 %** des taux de réponse des hôtes et **22,6 %** des notes sont manquants.

La date d'avis la plus récente est le **5 octobre 2017**. Ce sont des données historiques, pas un instantané du marché actuel.

Une distinction utile : **15 819 des 16 722 notes manquantes appartiennent à des annonces sans aucun avis.** **903 autres annonces** ont des avis mais pas de note — celles-ci méritent une investigation.

- **Validate data**
Revoit les calculs, les agrégations, les dénominateurs, les comparaisons de périodes, et vérifie si les conclusions sont étayées par les données.

**Le principal piège de calcul est `log_price`.**

En supposant qu'il stocke des logarithmes naturels :

Présenter 119,35 comme moyenne arithmétique la sous-estimerait de **25,6 %**.

L'hypothèse du logarithme naturel est fortement étayée : l'exponentielle de chaque valeur donne un nombre pratiquement égal à un entier. En revanche, l'archive ZIP ne contient aucune documentation confirmant la devise ni la période du prix.

**Vérifications réussies :** nombre de lignes, totaux par segment, moyennes pondérées et médianes par ville recalculées de façon indépendante.

**Signalé :** 44 annonces ont un premier avis antérieur à `host_since`. Cela demande des éclaircissements ; ce n'est pas automatiquement la preuve de données erronées.

**Évaluation : à partager avec des réserves.** Les comparaisons descriptives sont étayées. Les revenus, le taux d'occupation, les prix actuels et les tendances de prix ne peuvent pas être établis à partir de ce fichier.

- **Analyze**
Traite une question métier, investigue des variations et compare des segments.

**San Francisco a le prix reconstitué médian le plus élevé : 165.** Mais les moyennes racontent une autre histoire dans certaines villes.

La moyenne de Washington, DC est de **218**, alors que sa médiane est de **125**. La queue de distribution des prix élevés tire la moyenne bien au-dessus de l'annonce typique.

Le type de logement compte aussi :

Les comparaisons entre villes mélangent des types et des tailles de logements différents. En se limitant aux **logements entiers pouvant accueillir deux personnes**, la médiane de NYC est de **145**, contre **119** à DC — l'inverse du classement des médianes globales. C'est un sous-ensemble plus comparable, même si d'autres différences entre les biens subsistent.

- **Statistical analysis**
Explore les tendances, les anomalies, les différences statistiques et l'incertitude.

Pour un dashboard existant, un bon point de départ est :

**Roast my chart → Validate data → Analyze**

On examine ce que voient les utilisateurs, on vérifie les calculs, puis on investigue la question métier.

Pour une nouvelle analyse, je commencerais par la question et j'explorerais les données avant de penser aux graphiques.

### SQL, modèles de données et Excel

- **SQL Queries — Anthropic**
Écriture et amélioration de SQL analytique, y compris CTE, fonctions de fenêtrage, agrégations, et différences entre PostgreSQL, BigQuery, Snowflake, Databricks et les autres dialectes.
- **dbt Agent Skills — dbt Labs**
Une collection officielle pour construire et modifier des modèles dbt, écrire des tests, explorer des sources, définir des métriques et des modèles sémantiques, et investiguer les exécutions en échec. Pertinent si votre travail BI inclut la préparation des données qui alimentent le dashboard.
- **XLSX — Anthropic**
Création et édition de feuilles de calcul, travail sur les formules, mise en forme de tableaux, ajout de graphiques et nettoyage d'exports. Pour la part de l'analytique qui se termine encore par « peux-tu m'envoyer un fichier Excel ? ».

### Tableau

Des skills pour les calculs, la revue de dashboards, la documentation et le maintien d'un site Tableau gérable.

- **Tableau Calc Engine** — écrire, déboguer et optimiser des champs calculés, des expressions LOD et des calculs de table. Aide aussi à traduire une logique SQL en formules Tableau.
- **VizCritique Pro Desktop** — examiner le design visuel d'un dashboard et identifier des améliorations. Fait partie de la collection Tableau Studio.
- **Workbook Optimizer** — investiguer des problèmes de performance à partir d'un fichier `.twb` ou `.twbx`.
- **Tableau Scribe** — générer de la documentation de dashboards et des dictionnaires de métriques à partir de vues et de sources de données en direct.
- **Tableau Governance Scanner** — repérer les dashboards obsolètes, les workbooks inutilisés, les problèmes de nommage, les sources non certifiées et les métadonnées manquantes. Utile pour un nettoyage de site ; il n'audite pas les permissions.
- **Tableau Data Quality Sentinel** — examiner les noms de champs, les types, les calculs et les lacunes de documentation. Il contrôle les métadonnées, donc il ne dira pas si les lignes sous-jacentes contiennent des doublons ou des valeurs manquantes.
- **Query Tableau Data — The Action Company** — découvrir et interroger des sources de données Tableau publiées. La même collection inclut **Tableau Semantics**, qui indique à un agent comment interpréter des workbooks et des sources de données précis.

### Power BI

- **Power BI Authoring — Microsoft**
Un bundle officiel pour les modèles sémantiques et les rapports : schémas en étoile, DAX, projets PBIP, pages de rapport, visuels et validation des définitions PBIR.

Ce serait mon premier réflexe pour Power BI. Certains workflows nécessitent aussi des outils MCP ou CLI pour travailler avec le modèle et Power BI Desktop.

- **Power BI Agentic Development — Data Goblin**
Une collection plus large de plugins et de skills couvrant les modèles sémantiques, DAX, TMDL, les rapports et Microsoft Fabric. Le skill Semantic Model, par exemple, couvre les mesures, les relations, la sécurité au niveau des lignes (row-level security), les groupes de calcul et les revues de modèle.

### Superset et Redash

Deux skills communautaires aux usages assez spécifiques :

- **Superset — TerminalSkills**
 Couvre le déploiement, les connexions aux bases de données, SQL Lab, les graphiques et dashboards via l'API REST, et le contrôle d'accès. C'est davantage une référence technique pour un agent qu'un guide de conception de dashboards. Ce n'est pas un skill officiel d'Apache. Voir aussi **Apache Superset MCP — Apache** et **mcp-superset — bintocher.**
- **Redash API Query — shujunfeng1**
 Exécute des requêtes Redash enregistrées avec des paramètres, gère les jobs asynchrones et les résultats en cache, et exporte en JSON, CSV ou XLSX. Utile pour des tâches du type « télécharge ce rapport pour ces dates ». Nécessite un accès à l'API Redash et le script Python inclus. Voir aussi **Redash MCP — suthio.**

### Stratégie BI et gouvernance des données

- **DataHub**
  - **DataHub Enrich** — ajouter des propriétaires, des descriptions, des tags et des termes de glossaire à un catalogue de données. Utile quand les tables existent mais que personne ne sait qui les maintient ni ce que signifient les champs.
  - **DataHub Lineage** — tracer l'origine des données et ce qui en dépend. Aide à répondre à « quels dashboards risquent de casser si on modifie cette table ? »
  - **DataHub Quality** — investiguer les contrôles qualité en échec et les incidents. Les actions disponibles dépendent de l'usage de DataHub Open Source ou Cloud.

- **BI Strategy et DG Strategy par Alexander Barakov**
Aide à structurer une stratégie BI ou à en revoir une existante, via des entretiens, une évaluation de maturité et une priorisation. Utile pour discuter de ce que l'entreprise attend de l'analytique et de ce qu'il faut développer ensuite.
- **Data Quality Frameworks — wshobson** — transforme des exigences de qualité en règles de validation, tests dbt et data contracts. Plus pertinent pour les analytics engineers et les développeurs qui implémentent les contrôles.

Une base de connaissances et des skills pour développer un programme de gouvernance des données. Pertinent quand les questions portent sur la propriété des données, les définitions partagées, les responsabilités en matière de qualité et la personne qui approuve les changements de métriques.

Je commencerais par un seul skill et une tâche que vous maîtrisez bien. Essayez avec et sans le skill, puis comparez : a-t-il détecté quelque chose que vous aviez manqué, posé une question utile, ou fait gagner du temps de retouche ?

Pour moi, l'intérêt est d'avoir des vérifications que j'aurais sinon à formuler à chaque fois. Je relirais quand même le résultat et j'ajouterais mes propres questions, surtout sur le contexte métier.

Si vous avez essayé l'un d'eux en situation réelle, j'aimerais savoir ce qui a aidé et ce qui n'a pas fonctionné. Les autres recommandations sont aussi les bienvenues.

*Commentaires de lecteurs :*

> C'est tellement utile ! J'adore la façon dont vous abordez les skills de manière systématique ! Vous m'avez donné envie d'en faire beaucoup plus dans ce domaine.

> J'adore les diagrammes avant/après que vous avez montrés, je vais les essayer et voir comment ils fonctionnent. Ça a l'air génial 🤩

## Pourquoi ça compte
Les skills deviennent un moyen concret d'intégrer de bonnes pratiques analytiques (validation, contrôle des dénominateurs, revue de visualisation) dans le travail assisté par IA. Pour une veille data/BI, cette sélection cartographie l'écosystème actuel par outil (Tableau, Power BI, dbt, DataHub) et montre sur un cas réel à quoi servent ces garde-fous.
