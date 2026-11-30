---
title: "Data Engineering Digest, October 2026"
date: 2026-11-30
url: "https://open.substack.com/pub/dataengineeringcommunity/p/data-engineering-digest-october-2026?utm_source=multiple-personal-recommendations-email&utm_medium=email&token=eyJ1c2VyX2lkIjo0NzU1OTI2MjgsInBvc3RfaWQiOjIyMjg4MTI0MCwiaWF0IjoxNzk1OTc2NTEwLCJleHAiOjE3OTg1Njg1MTAsImlzcyI6InB1Yi0xNTY3MTA4Iiwic3ViIjoicG9zdC1yZWFjdGlvbiJ9.KIrF-fZ5uLjKWk7dE-Y3FMwK8lw7jd8AWPxlJDHCD7E"
keywords: ["couche sémantique", "qualité des données", "DuckDB", "Polars", "sécurité des données", "benchmarks"]
theme: "Data"
tone: "news"
used_in: ["2026-11-30"]
---

## Résumé
Ce digest mensuel de la communauté Data Engineering (octobre 2026) couvre six sujets qui agitent les équipes data : la montée des couches sémantiques pour les chatbots IA, le décalage entre exactitude des données et attentes réelles du business, le débat Python vs SQL pour les transformations, les sorties majeures de DuckDB 2.0 et Polars 2.0, une fuite de données chez PingCAP (TiDB Cloud) combinée à un paquet Python piégé (LiteLLM), et une mise en garde sur la fiabilité des benchmarks de bases de données à l'ère de l'IA générative. L'ensemble dresse le portrait d'un écosystème data engineering en pleine recomposition autour de l'IA, tout en rappelant des fondamentaux (fiabilité, sécurité, rigueur de mesure).

## Points clés
- Les ingénieurs data passent de plus en plus de temps à construire des couches sémantiques pour les agents IA/chatbots, un travail qui existait déjà en théorie mais qui devient enfin prioritaire.
- Le business valorise souvent la cohérence d'un chiffre (qu'il corresponde au rapport du mois précédent) plus que son exactitude absolue — sauf dans l'analytique destinée aux clients, où l'exactitude redevient critique.
- Le débat SQL vs PySpark pour les transformations ne se justifie pas par la performance (même moteur, même optimiseur) mais par la testabilité et la réutilisabilité du code Python.
- DuckDB 2.0 (LTS jusqu'en octobre 2027 au moins) introduit le protocole Quack pour connecter des instances DuckDB entre elles, mais casse la compatibilité de lecture des fichiers avec les versions antérieures.
- Polars 2.0 bascule sur un moteur de streaming par défaut, ce qui supprime la garantie d'ordre des lignes après jointures/group-by.
- Une fuite de credentials chez PingCAP (TiDB Cloud) et un paquet PyPI/Docker Hub de LiteLLM corrompu (version 1.107.0) ont tous deux visé le vol d'identifiants, illustrant l'importance du pinning de versions et de la rotation des secrets.

## Analyse approfondie

**Discussions de la communauté**

Un premier fil de discussion porte sur la bascule du travail des ingénieurs data, qui passent de la construction de pipelines à la construction de couches sémantiques pour les chatbots d'entreprise. À mesure que les sociétés déploient des assistants IA au-dessus de leur entrepôt de données, une part croissante du temps des équipes est consacrée à définir et documenter, de façon partagée et explicite, les métriques et notions métier qui se situent entre les tables brutes et les utilisateurs qui posent des questions (humains ou agents IA).

L'avis de la communauté est partagé : certains trouvent cela beaucoup moins stimulant que la construction de pipelines, d'autres considèrent que bâtir ces « moteurs de contexte » est plus intéressant que le travail de pipeline ne l'a jamais été. Un ingénieur résume : « On a toujours eu besoin d'une couche sémantique, c'était juste toujours ignoré. Il s'avère que le bot a besoin de la même chose que les humains. » Des définitions de métriques qui vivaient auparavant dans la tête de quelqu'un (ou dans cinq tableaux de bord légèrement différents) doivent désormais être écrites noir sur blanc, car un agent IA ne peut pas se pencher vers quelqu'un pour demander ce que signifie « utilisateur actif ». Pour ceux qui réclament une couche sémantique depuis des années, le chatbot pourrait enfin être l'argument qui débloque l'investissement nécessaire.

En lien avec ce sujet, Pinterest a documenté la façon dont l'entreprise a construit une couche de métriques servant à la fois les humains et les agents IA : chaque métrique est définie une seule fois dans Git, puis servie de façon identique aux tableaux de bord et aux agents.

Un deuxième fil aborde un paradoxe familier : les entreprises consacrent des budgets considérables à leurs équipes data pour éclairer les décisions, et pourtant une grande partie de ce travail n'est jamais réellement utilisée pour faire une différence. Le business semble se préoccuper davantage de l'apparence « correcte » d'un indicateur clé de performance (KPI) que de son exactitude réelle, voire ne s'en préoccupe pas du tout. Beaucoup d'ingénieurs ont déjà passé des jours à peaufiner un chiffre pour s'apercevoir que personne n'aurait remarqué un petit écart.

En reprenant une formule de Douglas Adams, nombre d'entreprises préfèrent « établir le compte-rendu, sinon de façon exacte, du moins de façon fermement de travers ». La cohérence prime généralement sur l'exactitude, car un chiffre qui correspond au rapport du mois précédent inspire davantage confiance qu'un chiffre « plus correct » qui change soudainement. Trois nuances sont à retenir : de nombreuses décisions n'exigent qu'une approximation raisonnable (si 80 % d'exactitude mène au même choix que 99 %, l'effort supplémentaire ne change rien) ; beaucoup de KPI finissent dans une présentation de direction, où ils sont jugés davantage sur leur apparence que sur leur méthode de calcul ; en revanche, l'analytique destinée aux clients constitue l'exception où l'exactitude compte vraiment (notamment lorsque les clients sont facturés sur la base de ces chiffres), et c'est là que les entreprises sont réellement prêtes à payer pour la fiabilité.

Un troisième fil porte sur la question de savoir si écrire chaque transformation en Python est réellement préférable au SQL. Un ingénieur data demande de l'aide face à un collègue qui insiste pour écrire chaque transformation en PySpark (l'écriture de jobs Spark en Python), convaincu que cette approche surpasse le SQL. Ce débat revient souvent dans les équipes où ingénieurs et analystes partagent les mêmes tables, et il s'enflamme facilement car les deux camps ont des arguments valables.

Si l'argument invoqué est la vitesse, il ne tient pas vraiment : PySpark et Spark SQL passent par le même moteur et le même optimiseur de requêtes, si bien que la même logique s'exécute généralement de la même façon, quel que soit le langage utilisé pour l'écrire. Le SQL reste le choix le plus simple dans la majorité des cas, tandis que Python peut être préférable pour certaines transformations complexes. Cela dit, Python facilite effectivement l'écriture de tests unitaires et la réutilisation de code, ce qui constitue un argument légitime en sa faveur. En pratique, la plupart des équipes règlent ce débat avec une norme écrite précisant quel type de logique doit vivre en SQL et quel type doit vivre en Python, afin que chacun sache où chercher. Règle de base suggérée : utiliser le SQL pour les transformations, jusqu'à ce que la complexité impose une autre approche.

**Résultats du sondage précédent**

La question posée était : « Pensez-vous que la majorité des ingénieurs data comprennent suffisamment la modélisation dimensionnelle pour guider une IA ? » (34 réponses, résultats non détaillés dans le texte).

**Pouls de l'industrie**

Deux outils très utilisés ont franchi une version majeure ce mois-ci, chacun avec un piège d'upgrade à connaître avant de monter de version.

DuckDB 2.0 est une version à support de long terme (LTS), maintenue au moins jusqu'en octobre 2027. Le point marquant est la finalisation de Quack, un protocole permettant à une instance DuckDB de se connecter à une autre fonctionnant comme un serveur : DuckDB peut désormais agir comme une petite base de données partagée, et non plus seulement vivre à l'intérieur d'un seul processus Python. Avant de migrer, il faut savoir que les versions plus anciennes de DuckDB ne peuvent pas lire les fichiers de base de données écrits par la 2.0 — il faut donc mettre à jour en priorité tout ce qui lit ces fichiers.

Polars 2.0 fait du moteur de streaming le comportement par défaut, avec déversement sur disque (spill) lorsque la mémoire se raréfie. Le changement le plus susceptible de causer des surprises est que l'ordre des lignes n'est plus garanti après des jointures, des group-by et des unpivots. Si du code reposait silencieusement sur un tri conservé des lignes, il faut désormais positionner l'option `maintain_order` ou ajouter un tri explicite là où cela importe (rappel : si aucun ordre n'a été demandé, aucun ordre n'est garanti).

Et pour ceux qui se demandaient ce qu'AWS prévoit de faire de DuckDB après avoir accepté de racheter DuckLabs, un premier indice est apparu : Aurora PostgreSQL peut désormais utiliser DuckDB pour interroger, en lecture seule, des fichiers Iceberg et Parquet stockés sur S3.

Deux attaques très différentes ce mois-ci ont visé la même cible : les identifiants (credentials).

PingCAP, la société derrière TiDB Cloud, a confirmé que des attaquants ont utilisé des identifiants de compte de service volés pour accéder à ses systèmes internes pendant environ un mois. Ils ont récupéré des noms d'utilisateur et des e-mails TiDB Cloud, du texte saisi dans l'éditeur SQL, des données de facturation, ainsi qu'une table de clés API chiffrées. PingCAP affirme n'avoir aucune preuve que les données stockées dans TiDB elle-même aient été touchées. Un groupe d'extorsion affirme avoir exfiltré bien davantage et prétend que des ingénieurs ont collé des identifiants clients dans des tickets Jira, bien que rien de cela ne soit vérifié. Pour les utilisateurs de TiDB Cloud, il est recommandé de faire tourner les clés API de gestion et de surveiller les tentatives de phishing.

Parallèlement, une version corrompue de LiteLLM (une bibliothèque Python très utilisée pour appeler différents modèles d'IA via une interface unique) est restée disponible sur le Python Package Index (PyPI) et sur Docker Hub pendant quelques heures. Le code malveillant s'exécutait dès le démarrage de Python dans l'environnement concerné, même sans importer LiteLLM, et volait des identifiants cloud, Kubernetes, Git et SSH. Les utilisateurs ayant installé la version 1.107.0 sont invités à revenir à la version 1.106.2, reconstruire leurs environnements et faire tourner leurs secrets. Comme toujours, des versions figées (pinning) et un fichier de verrouillage (lockfile) sont ce qui empêche un build nocturne de récupérer une version compromise pendant les quelques heures où elle est en ligne.

Chaque base de données prétend être la plus rapide, et ce mois-ci a donné une bonne raison de rester sceptique. Thomas Neumann, chercheur en bases de données à l'Université technique de Munich, a averti que les outils de codage par IA rendent les benchmarks de moins en moins fiables. Son exemple est pgrust, un moteur récent affichant des temps rapides sur ClickBench, un test de vitesse public très utilisé pour les bases de données analytiques. Certaines de ses optimisations exploitent le fait de connaître les requêtes à l'avance, comme la mise en cache de filtres répétés, et l'une de ses techniques regroupe le texte uniquement par son hash, ce qui, selon Neumann, peut produire des réponses incorrectes. Comme il le résume : « Si vous demandez à une IA de rendre les requêtes plus rapides, elle rendra les requêtes plus rapides. » Sa solution consiste à traiter les benchmarks comme un examen pour lequel on ne peut pas réviser à l'avance, avec des requêtes cachées ou générées à la volée à chaque round.

Cela vaut la peine d'être gardé en tête la prochaine fois qu'un graphique de fournisseur apparaît dans un fil d'actualité. Polars affirme que la version 2.0 bat DuckDB sur des tests que Polars a lui-même construits et exécutés, et ClickHouse affirme que son propre benchmark CostBench montre qu'il est 752 fois plus rentable par dollar dépensé que Databricks. Aucun des deux n'est forcément faux, mais le benchmark qui compte réellement reste constitué de ses propres données et de ses propres requêtes.

**Bonus**
- L'architecture médaillon (medallion architecture) : ce que le business en voit vs ce à quoi les équipes data sont réellement confrontées.
- Un laboratoire de data engineering exécutable sur un ordinateur portable.
- sqlleaf : un outil de traçabilité (lineage) au niveau des colonnes, pour n'importe quel dialecte SQL.
- Rank-Hilbert : une méthode de clustering conçue pour gérer des données déséquilibrées (skewed).

**Événements à venir**
- 3-6 novembre : Snowflake Expedition 2026, en ligne.
- 4-5 novembre : Current San Francisco 2026, San Francisco, Californie.
- 4-5 novembre : Airflow Summit Reconnect, en ligne.
- 17-20 novembre : Microsoft Ignite, San Francisco, Californie.
- 30 novembre-4 décembre : AWS re:Invent, Las Vegas, Nevada.

**Complément d'un lecteur (publié en commentaire/disclosure)**

Un commentaire ajouté en fin de newsletter nuance le point sur la cohérence des KPI : l'exception de l'analytique client mériterait davantage de poids. Les KPI internes sont souvent jugés sur leur cohérence avec les chiffres du mois précédent, mais les chiffres destinés aux clients ne peuvent pas se permettre cette logique — et l'échec ne vient alors souvent pas du calcul lui-même, mais du fait que le chiffre est périmé, partiel, ou issu d'un rafraîchissement (refresh) qui ne s'est pas terminé correctement. Pour un client (tenant), un chiffre correctement calculé mais basé sur les données d'hier reste un chiffre faux.

Cela déplace le centre de gravité du travail de fiabilité : moins une question de formule parfaite, davantage une question de savoir si les données derrière chaque chiffre sont complètes et à jour, et qui est informé lorsque ce n'est pas le cas. L'auteur du commentaire (qui rédige la newsletter Logesys Insights) signale avoir publié un article distinct sur ce sujet pour le reporting multi-tenant, qui distingue trois responsabilités séparées — collecter, rafraîchir et servir la donnée — avec des contraintes et des propriétaires différents. Il interroge enfin les équipes servant de l'analytique à des clients : un rafraîchissement qui échoue ou qui s'arrête à mi-chemin est-il traité avec la même sévérité qu'un calcul erroné ?

## Pourquoi ça compte
Ce digest offre un instantané utile pour la veille data/IA : il montre comment l'arrivée des agents IA dans l'entreprise rend soudain indispensables des fondamentaux longtemps négligés (couches sémantiques, qualité et fraîcheur des données), tout en pointant des risques concrets et actuels (ruptures de compatibilité DuckDB/Polars, compromission de la chaîne logicielle via LiteLLM, fiabilité douteuse des benchmarks gonflés par l'IA).
