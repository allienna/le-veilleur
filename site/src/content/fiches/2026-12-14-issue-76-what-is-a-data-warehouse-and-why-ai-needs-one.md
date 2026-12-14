---
title: "Issue #76 - What is a Data Warehouse (and why AI needs one)"
date: 2026-12-14
url: "https://open.substack.com/pub/thedataecosystem/p/issue-76-what-is-a-data-warehouse?utm_source=multiple-personal-recommendations-email&utm_medium=email&token=eyJ1c2VyX2lkIjo0NzU1OTI2MjgsInBvc3RfaWQiOjIyOTAwOTczMywiaWF0IjoxNzk3MTgyOTQwLCJleHAiOjE3OTk3NzQ5NDAsImlzcyI6InB1Yi0yNDg1MjQ2Iiwic3ViIjoicG9zdC1yZWFjdGlvbiJ9.bQP321zRiGk1Q8rR0KDsWJgWKQYJuGFAwxQreXx0bqg"
keywords: ["data warehouse", "IA", "modélisation des données", "couche sémantique", "gouvernance des données", "PME"]
theme: "Data"
tone: "opinion"
used_in: ["2026-12-14"]
---

## Résumé
L'auteur, consultant en data, affirme que le principal frein des entreprises, surtout des PME, est l'absence d'une couche de données commune. Les outils opérationnels (ERP, CRM) font tourner l'entreprise, mais ils ne permettent pas de la comprendre. Le data warehouse centralise, nettoie et relie ces données autour de définitions partagées, et l'IA le rend plus indispensable encore. La technologie est devenue bon marché et simple. Le plus difficile reste la modélisation, les définitions et l'attribution de responsables (ownership).

## Points clés
- Un data warehouse copie, nettoie et connecte les données de tous les systèmes métier. Il permet des analyses transverses et historisées, ce que les ERP et CRM ne savent pas faire. Ces systèmes écrasent leurs données et chacun a son propre vocabulaire.
- Brancher une IA sur des systèmes via MCP ne règle pas la fragmentation sous-jacente. Sans données modélisées, l'IA produit une fausse impression de précision.
- Chiffres cités : chez Anthropic, la précision de Claude passe de 21 % à plus de 95 % avec des définitions métier (mais retombe de 95 % à 65 % en un mois sans mise à jour). Chez dbt Labs, le text-to-SQL brut atteint 64,5 %, contre 98-100 % avec une couche sémantique.
- La technologie n'est plus le problème : seuls 2,7 % des répondants à l'enquête de Joe Reis citent la complexité des outils comme premier frein. Les obstacles principaux sont la dette technique (25,4 %), le manque de direction (21,3 %) et des besoins mal définis (18,8 %).
- Un bon warehouse part des questions métier, avec des définitions partagées et des responsables nommés. Il est fiable, auditable et accessible aux humains comme à l'IA. Il faut commencer par la table la plus importante, en V1, en moins d'un mois, et choisir la plateforme en dernier.

## Analyse approfondie
*Note : cette section suit fidèlement la structure et le propos de l'article, mais elle est rédigée en français de façon condensée. Ce n'est pas une traduction mot à mot.*

**Issue #76 – Qu'est-ce qu'un data warehouse (et pourquoi l'IA en a besoin)** — temps de lecture : 13 minutes.

### Introduction : le problème
L'auteur entend régulièrement, en mission de conseil, des phrases comme « Les données sont en silos », « Elles ne sont pas au bon endroit », « Je n'ai pas accès à ce dont j'ai besoin ». Le problème n°1 qu'il observe est que les parties prenantes métier n'ont pas accès aux données voulues. Celles-ci vivent dans des systèmes difficiles à utiliser. Il faut les extraire à la main, puis enchaîner de nombreuses manipulations Excel pour obtenir le résultat souhaité.

Ce blocage est le plus visible dans les entreprises sans équipe data. Les métiers y travaillent dans des outils opérationnels, sans couche de données commune. Ces organisations n'ont ni l'expertise ni les effectifs pour décloisonner les silos. Ce sont souvent des petites et moyennes structures qui ne s'y sont jamais intéressées. Elles ont pourtant des outils : selon Eurostat, 41 % des petites entreprises de l'UE utilisent un ERP et 25 % un CRM. Mais elles ne rassemblent pas les données produites, et seules 11 % emploient un logiciel de business intelligence.

Une partie de l'explication tient au fait que la plupart des gens, dirigeants compris, ne distinguent pas les outils qui font tourner l'entreprise de ceux qui aident à la comprendre. L'auteur y voit une « tache noire » de l'industrie de la data et le principal frein des équipes et des organisations. Selon lui, l'IA ne le résoudra pas. Malgré la magie de MCP et les promesses des éditeurs SaaS, on ne peut pas connecter une douzaine de systèmes disparates et espérer des réponses instantanées et justes. De plus en plus de gens utilisent l'IA dans ce but, mais sans en tirer la valeur attendue. Les données n'étant pas organisées, les outils d'IA récupèrent des informations ponctuelles dans différents systèmes sans comprendre le contexte global du fonctionnement de l'entreprise.

C'est donc le bon moment pour parler du data warehouse. Il existe depuis des décennies, mais les entreprises découvrent encore leur besoin d'en avoir un. Celles qui en ont déjà réalisent qu'il faut le nettoyer et réfléchir plus stratégiquement à sa structure et à son accessibilité. En résumé : un data warehouse est un référentiel de toutes les données de l'entreprise, des transformations qui les rendent utilisables, et la source qui alimente tous les outils analytiques. Bien fait, il donne à l'entreprise une image unique et fiable d'elle-même, pour ses équipes et désormais pour ses outils d'IA. La technologie est moins chère et plus simple qu'avant, donc le succès tient surtout à la modélisation, aux définitions et aux personnes qui en sont responsables.

L'article laisse de côté les débats Databricks contre Snowflake ou open source contre vendor lock-in. Il explique ce qu'est le warehouse, pourquoi il compte et comment le mettre en œuvre. L'article suivant portera sur le choix de la solution, appuyé sur une étude d'Estuary.

### Ce qu'est vraiment un data warehouse (et pourquoi votre ERP n'en est pas un)
L'auteur s'étonne que la plupart des gens ne sachent pas ce que c'est. Ils ne travaillent pas à plein temps dans la data, l'analytique ou l'IA, et ils sont habitués à Excel et aux outils opérationnels.

**Définition** : un data warehouse est un lieu central où les données de tous les systèmes métier sont copiées, nettoyées et connectées. On peut ainsi répondre à des questions qui couvrent toute l'entreprise et regarder en arrière dans le temps.

Les systèmes opérationnels (ERP, CRM, système financier, base de transactions) montrent l'état courant de l'activité. Chacun est de plus construit autour d'un seul processus (vendre, facturer, expédier), ce qui rend difficile de voir à travers eux. Le warehouse aide à comprendre l'entreprise en rassemblant ces données. Appuyé sur une couche de stockage, il conserve et organise des données historiques et transformées autour d'un jeu unique de définitions. Ces définitions convenues permettent de répondre à des questions transverses, par exemple quels clients sont réellement rentables une fois leur coût de service pris en compte.

Pourquoi ne pas faire les rapports directement sur l'ERP ou le CRM ? Deux raisons reviennent sans cesse :
1. **Les données bougent** : les systèmes opérationnels montrent ce qui est vrai maintenant, donc les enregistrements sont mis à jour et écrasés en permanence. C'est utile pour piloter l'activité, mais cela complique le suivi dans le temps et la fusion des enregistrements.
2. **Chaque système parle sa propre langue** : dans le CRM, un « client » est tout contact susceptible d'acheter. Dans l'ERP, c'est un compte facturé. Aucun n'a tort, mais on ne peut pas les combiner tant que quelqu'un n'a pas décidé comment ils s'articulent.

L'auteur raconte avoir travaillé avec une entreprise de logistique qui utilisait son ERP comme source unique de vérité pour ne pas payer de warehouse. Elle n'a jamais eu de données correctes. L'ERP changeait constamment, donc les chiffres variaient à chaque consultation. Il fallait une équipe gonflée d'environ 20 à 25 directeurs financiers coûteux pour retraiter les données et en tirer des rapports. Si l'on branchait aujourd'hui un outil d'IA sur cet ERP, il n'aurait aucune chance de donner une information correcte (ou elle serait fausse 20 minutes plus tard).

Vient alors la question de 2026 : pourquoi ne pas simplement connecter Claude ou Copilot à tous nos systèmes ? C'est techniquement facile grâce à MCP (Model Context Protocol, le standard ouvert que la plupart des outils d'IA utilisent pour se brancher à d'autres logiciels). Mais connecteurs MCP, plug-ins et agents peuvent rapporter les données du système auquel ils sont branchés. Ils ne résolvent pas la fragmentation sous-jacente. L'IA a toutefois nettement amélioré l'accès aux données du warehouse : plusieurs grands warehouses cloud proposent leurs propres serveurs MCP pour que les agents les interrogent directement, et beaucoup permettent de poser des questions en langage naturel. C'est un grand pas en avant, à condition que l'étape de transformation intermédiaire soit bien faite.

### Petit détour : lakes, lakehouses et medallions
Quelques termes sont souvent confondus avec le data warehouse :
- **Data Lake** : le stockage sous-jacent des données de l'entreprise, dans n'importe quel format. Le stockage est bon marché aujourd'hui, mais les warehouses ne sont pas conçus ainsi. Beaucoup d'entreprises traitent le lake comme une décharge, sans discipline de qualité ni de gouvernance, et il devient un « marécage » (swamp).
- **Lakehouse** : faire tourner un lake et un warehouse en parallèle implique deux systèmes et beaucoup de copies entre eux. Le lakehouse place une gestion de type warehouse sur le stockage du lake et ajoute les fonctions du warehouse (transactions, historique des versions, indexation, SQL rapide). Une seule copie des données sert alors au reporting et au machine learning.
- **Data Architecture** : le plan qui montre quels systèmes détiennent quelles données, comment elles circulent et se connectent, et les standards qui les gardent cohérentes. Choisir un warehouse, un lake ou un lakehouse est une décision d'architecture. Le DAMA Body of Knowledge, texte de référence en gestion des données, en fait une discipline à part entière. C'est aussi une grande part du métier d'architecte de solutions.
- **Architecture en couches (ou « Medallion »)** : les données doivent passer du brut au prêt pour le métier par étapes traçables, testables et corrigeables. L'idée date de plusieurs décennies (Kimball séparait le warehouse en une arrière-salle de chargement et de nettoyage et une salle avant interrogée par les utilisateurs). C'est aujourd'hui l'un des termes les plus en vogue en data engineering, car Databricks l'a nommée et popularisée sous le nom d'architecture medallion : bronze (brut), silver (validé) et gold (prêt pour le métier). Les utilisateurs de dbt parlent de staging, intermediate et marts. Quel que soit le nom, c'est une bonne façon d'organiser son warehouse, et Chris Gambill en a écrit une excellente histoire en mars.
- **Semantic Layer** : même avec un modèle propre, deux dashboards (ou deux outils d'IA) peuvent calculer le chiffre d'affaires de deux façons. Une couche sémantique définit chaque métrique métier une seule fois, avec sa logique et ses filtres, pour que tous les outils donnent la même réponse.

Cette litanie de termes peut dérouter les non-techniciens et les entreprises sans équipe data. Quel que soit le choix, il faudra probablement une forme de data warehouse, avec de la rigueur stratégique et technique, plutôt que de répéter « bronze, silver, gold ». Pour la plupart des PME, le conseil est simple : **commencer par un warehouse et une couche de stockage, passer du temps à modéliser les données selon le fonctionnement de l'organisation, et se concentrer sur les données les plus prioritaires.** La sémantique des noms ne doit pas détourner de l'essentiel.

### Pourquoi l'IA rend le warehouse plus important
La promesse d'une IA qui se branche à différents systèmes et comprend tout seule leur fonctionnement n'est pas très réaliste, d'où l'importance croissante du warehouse. C'est là qu'on commence à donner à l'IA une vraie image du fonctionnement de l'entreprise. Même Anthropic a expliqué en juin que, pour permettre l'analytique en libre-service avec Claude, il ne faut pas commencer par pointer Claude vers un warehouse et laisser les agents tourner. Cela « peut créer une fausse impression de précision ». D'après leurs chiffres :
- Sans ensemble organisé de données et de skills, la précision de Claude sur leurs évaluations analytiques « n'a pas dépassé 21 % ». Les agents avaient besoin d'instructions et de définitions métier pour trouver les éléments et apprendre à mener une analyse.
- Avec des skills, la précision a dépassé 95 % en agrégé, et environ 99 % dans certains domaines. Les agents suivent des chemins préétablis et apprennent à partir de définitions fixées, si bien que chaque outil calcule de la même manière.

C'est de l'architecture et de la modélisation de base, dont dépend tout travail sérieux en IA. Mais il faut fournir le travail humain. Fournir à l'agent des milliers de requêtes passées ne fait presque pas bouger la précision. Les définitions générées par IA font moins bien qu'un ensemble plus restreint rédigé par des humains. Comme le dit l'article d'Anthropic, l'IA peut écrire la documentation, mais un humain doit créer et posséder la définition.

Une fois en place, il faut maintenir le dispositif à jour. Chez Anthropic, quand personne n'a tenu les définitions à jour, la précision est passée d'environ 95 % à 65 % en un mois. D'où l'importance de l'ownership (la gouvernance des données, « ma vieille amie »).

D'autres travaux racontent la même histoire :
- **Benchmark 2026 de dbt Labs** : transformer les questions directement en SQL sur les tables brutes (text-to-SQL) donnait 64,5 % de bonnes réponses. Après modélisation des données, on passe à 84-90 %, et via une couche sémantique à 98-100 %. Selon eux, le text-to-SQL « vous donnera joyeusement un mauvais chiffre ». Malheureusement, la plupart des entreprises continuent d'utiliser cette approche langage naturel vers SQL sans données correctement modélisées.
- **Étude 2026 de Rumiantsau et Fokeev** : un document de 4 Ko de définitions métier a amélioré trois modèles de pointe de 17 à 23 points. Avec ces définitions, les modèles sont quasi indiscernables sur les tâches courantes. Plutôt que de se demander s'il faut utiliser ChatGPT, Claude ou Gemini, mieux vaut chercher comment appuyer l'outil d'IA sur le bon contexte.

Avoir un warehouse qui réunit les données de toute l'entreprise est donc essentiel. Il doit être soutenu par la modélisation, les définitions métier, et la sémantique et le contexte pertinents. « Contexte » est un buzzword agaçant, mais pour que l'IA fonctionne durablement, le warehouse doit rester unifié et résoudre la fragmentation sémantique probablement présente dans l'entreprise.

### La technologie est devenue la partie facile
Le principal argument est que la technologie est bien plus simple et moins chère qu'il y a dix ans. Les warehouses cloud se marient bien avec des couches de stockage bon marché. Il ne faut pas beaucoup de crédits pour exécuter du SQL simple. Des outils managés gèrent le chargement des données (voir l'approche CDC, change data capture, dans l'article de l'auteur sur la dette data). L'IA écrit une grande part du code des pipelines, ce qui réduit le besoin en ressources de data engineering. Le choix de la bonne approche sera traité la semaine suivante, avec coûts, vitesse et preuves.

La difficulté, comme toujours, est le manque de direction, d'ownership, et la difficulté d'obtenir ce qu'il faut des métiers. L'enquête 2026 State of Data Engineering de Joe Reis (1 101 praticiens) éclaire le terrain :
- Les data warehouses (ou lakehouses, qui en sont une extension) représentent **80 %** des lieux où ces ingénieurs stockent et traitent les données. C'est le signe le plus net qu'un warehouse est nécessaire pour travailler correctement avec les données.
- **2,7 %** seulement citent la complexité des outils comme principal goulot d'étranglement, contre la dette technique et l'héritage (25,4 %), le manque de direction (21,3 %) et des exigences mal définies (18,8 %).
- Le manque d'ownership clair est la deuxième douleur de modélisation, cité par **50,7 %**. Si le métier n'est pas impliqué ou n'a pas de responsables désignés, les livrables ne produiront pas la valeur attendue par les dirigeants.
- Dans une enquête de suivi, **42,5 %** disent que les décisions de modélisation sont prises par « celui qui construit le pipeline ». Ce n'est pas une bonne pratique : les utilisateurs métier, qui se serviront régulièrement des données, devraient participer à la modélisation. Souvent ils n'ont pas le temps ou sont tenus à distance.

Ben Rogojan (Seattle Data Guy) a fait le même constat il y a quelques semaines : la vitesse n'est plus le problème depuis longtemps, et le dernier kilomètre consiste à bien définir les définitions métier. Quand des voix indépendantes disent la même chose, c'est que le sujet est au cœur des préoccupations. C'est la « tache noire » évoquée au début : nous sommes devenus très bons pour construire des pipelines, et avons consacré bien trop peu de temps à décider ce que signifient les données et à qui elles appartiennent.

### À quoi ressemble un bon warehouse (et par où commencer)
Voici ce que l'auteur recherche, et comment il les construit pour ses clients :
1. **Construit autour des questions et résultats métier** : un problème courant est un warehouse qui reproduit les systèmes sources table pour table. Les tables deviennent inutilisables pour les métiers car trop techniques et alambiquées. Il faut partir des questions auxquelles le métier doit répondre, ce qui aide à prioriser l'ingestion et à structurer la couche de présentation (gold).
2. **Définitions partagées avec des responsables nommés** : pendant la modélisation, il est crucial de créer des définitions convenues avec chaque équipe métier. L'auteur distingue en général des KPI d'entreprise, des KPI par équipe et des métriques qui alimentent ces KPI. Chacun doit avoir un responsable métier qui maintient la définition à jour.
3. **Fiable et auditable** : le warehouse vit souvent isolé du reste de l'entreprise, ce qui réduit la confiance et l'usage. Un catalogue, des tests et un accès facile aux sources de données créent la confiance nécessaire pour en tirer de la valeur.
4. **Réponses accessibles aux humains et à l'IA** : il faut décider vers quoi sort la couche de présentation. Pour les humains, est-ce un dashboard, un rapport, un outil opérationnel ou un dépôt de données assisté par IA interrogeable en langage naturel ? Et comment l'IA s'y branche-t-elle ? Définir la sortie aide à structurer le warehouse et à rester cohérent pour les utilisateurs humains comme IA.

À l'inverse, une approche purement technique, sans architecture ni réflexion stratégique, donne souvent :
- **Déversement des données telles quelles** : l'ingénieur ou l'analyste charge tout sans modéliser. On a simplement déplacé le désordre des outils opérationnels vers la couche analytique.
- **Conçu pour l'équipe data** : techniquement impressionnant, mais personne dans le métier ne l'ouvre, n'en possède les données ou ne les comprend.
- **Une seule grosse table (ou modèle)** : l'équipe data tente de modéliser toute l'entreprise d'un coup dans une seule table. L'auteur l'a vu dans des entreprises à des milliards de dollars, et cela fait exploser les coûts.

**Par où commencer ?** Rendre la table la plus importante de l'entreprise accessible aux utilisateurs métier, même en V1. Organiser un appel avec les parties prenantes, qui diront si c'est utile et ce qui manque. Bien fait, cela représente moins d'un mois de travail, et on peut étendre à d'autres jeux de données tant que les cas d'usage sont identifiés et priorisés.

L'auteur applique actuellement cette méthode avec une entreprise de logistique de taille moyenne qui venait de passer à un nouvel ERP (différent du précédent). Ils ont d'abord rencontré chaque responsable d'équipe pour cartographier le fonctionnement réel de l'entreprise. Puis ils ont travaillé les définitions et priorisé les données à exposer pour répondre aux questions clés. Le premier cas d'usage a été : « comment rendre les données de stock ou d'ERP accessibles aux commerciaux pour qu'ils aient une vue en direct de ce qu'ils peuvent vendre ? » Cela n'a pas à être parfait du premier coup : c'est un processus itératif nourri par les retours des équipes opérations et ventes.

Tout le monde n'a pas besoin d'un data warehouse. Si l'on fonctionne avec un seul système et une poignée de personnes, on peut probablement s'en passer pour l'instant. Mais dès que les données sont réparties sur plusieurs systèmes, qu'on veut faire de l'analytique et qu'on commence à intégrer l'IA aux workflows, on atteint un plateau sans warehouse ni couche de stockage. L'auteur a volontairement laissé de côté le choix de la plateforme : **choisir la plateforme en dernier**, car les besoins métier généraux comptent le plus. Il faut connaître ses questions, ses définitions et ses responsables.

### Conclusion et suite
L'idée à retenir : un data warehouse donne à l'organisation une couche qui permet à ses équipes et à ses outils d'IA de décider plus intelligemment à partir de la même compréhension de l'entreprise. Ce n'est plus techniquement difficile. La partie dure est désormais stratégique : décider quelles données comptent, ce qu'elles signifient, à qui elles appartiennent et comment elles sont utilisées. L'auteur y voit l'écart que l'industrie de la data doit combler, et une grande part de son travail auprès de clients PME et mid-market. Il invite ceux qui font face à des systèmes déconnectés et à un déploiement d'IA au point mort à le contacter.

La semaine suivante, l'article portera sur le choix et la mise en place d'un data warehouse selon les cas d'usage, avec des données de benchmark sur les principales plateformes tirées d'un rapport d'Estuary.

## Pourquoi ça compte
L'article rappelle que la fiabilité des agents IA en entreprise dépend moins du modèle choisi que de la qualité du socle de données : modélisation, définitions métier tenues à jour, couche sémantique. Pour une veille tech, il fournit des chiffres concrets (Anthropic, dbt Labs, enquête Joe Reis) à opposer à l'idée que « brancher l'IA via MCP suffit ».
