---
title: "The EU takes aim at cloud lock-in. Will CIOs get more leverage?"
date: 2026-12-15
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.informationweek.com%2Fcloud-computing%2Fthe-eu-is-taking-aim-at-cloud-lock-in-will-cios-get-more-leverage-%3Futm_source=tldrit/1/010001a274b6f047-385d3c8a-58ef-436b-b552-3f45cbd2b03a-000000/-p5n86CUeJs8WgO2TtncisBPl28ykhFOdFja18iNq3k=452"
keywords: ["cloud", "lock-in", "Digital Markets Act", "souveraineté numérique", "portabilité", "négociation contractuelle"]
theme: "Tech"
tone: "news"
used_in: ["2026-12-15"]
---

## Résumé
Le 8 décembre, la Commission européenne a désigné AWS et Microsoft Azure comme « gatekeepers » au titre du Digital Markets Act (DMA). Elle estime que leur taille et leurs fonctionnalités propriétaires freinent le changement de fournisseur. Selon les deux experts cités, l'effet immédiat se verra surtout dans les négociations de renouvellement de contrat, pas dans l'emplacement des applications. Les dépendances techniques, notamment autour des services cloud et IA propriétaires, resteront difficiles à lever. Les DSI devraient donc tester concrètement la portabilité d'une application avant leur prochaine négociation.

## Points clés
- AWS et Azure ont été désignés gatekeepers le 8 décembre sous le DMA et ont six mois pour se conformer. Selon la BCE, ils représentaient ensemble 55 % du marché européen du cloud en 2025.
- Le Data Act, en vigueur depuis septembre 2025, doit supprimer à partir du 12 janvier les frais de changement de fournisseur couverts, dont les frais d'egress. Récupérer ses données ne rend pas pour autant les applications portables.
- Les premiers gains attendus concernent le levier de négociation lors des renouvellements : une alternative crédible peut améliorer les prix, les conditions et la flexibilité des engagements.
- Les petits fournisseurs (souveraineté, spécialisation sectorielle) pourraient en profiter, surtout sur les nouvelles charges de travail. Google Cloud pourrait aussi en bénéficier.
- Les améliorations techniques pourraient se diffuser hors d'Europe, mais pas forcément les concessions commerciales. Il ne faut rien budgéter tant que ce n'est pas écrit dans son propre contrat.
- Conseil central : tester la sortie en migrant une application représentative, et envisager une couche d'abstraction (observabilité, DevOps, FinOps) indépendante des outils natifs des hyperscalers.

## Analyse approfondie
*Note : cette section est une restitution détaillée et fidèle dans mes propres mots, non une traduction intégrale de l'article d'InformationWeek, dont je ne reproduis pas le texte complet.*

### L'UE s'attaque au cloud lock-in : les DSI auront-ils plus de poids ?
Les nouvelles règles renforcent la position des DSI face aux fournisseurs. Cependant, les dépendances techniques et le peu d'alternatives pourraient laisser les workloads où ils sont. L'UE veut faciliter la sortie des clouds propriétaires, mais changer les règles ne rend pas forcément le changement plus simple.

Le 8 décembre, la Commission a désigné AWS et Microsoft Azure comme gatekeepers au titre du DMA. Elle considère que leur échelle, leurs écosystèmes étendus et leurs fonctionnalités techniques propriétaires compliquent la migration vers des concurrents. Le DMA vise à rendre les marchés numériques plus équitables et plus contestables, en identifiant des gatekeepers soumis à des obligations et interdictions. Les deux fournisseurs ont six mois pour s'y conformer.

Cette décision accroît la pression réglementaire sur les plus grands acteurs du cloud. Reste à savoir ce que les clients entreprises en tireront. Selon la BCE, AWS et Microsoft cumulaient 55 % du marché européen en 2025. L'UE traite donc la dépendance au cloud comme un enjeu de concurrence, au-delà du simple choix technologique.

Mark Lynd (Netsync, responsable du conseil et de la stratégie pour dirigeants) s'attend à ce que les premiers effets apparaissent dans les négociations : selon lui, cela changera la conversation de renouvellement avant de changer l'endroit où tournent les applications.

### L'accès aux données ne règle pas le lock-in applicatif
Changer de cloud ne se limite pas à transférer des données. Les applications peuvent dépendre de bases de données, d'outils, de permissions et d'autres services propriétaires qu'il faut remplacer ou reconstruire. Il faut aussi compter le temps d'ingénierie, les compétences, les tests et les risques opérationnels.

Le Data Act, entré en application en septembre 2025 et distinct du DMA, traite certains obstacles financiers et procéduraux. Les frais de changement de fournisseur couverts, y compris les frais d'egress associés, doivent disparaître à partir du 12 janvier pour les clients de l'UE. Mais extraire ses données à moindre coût ne rend pas les applications qui les utilisent portables.

Lynd décrit ce qui reste à faire après l'extraction : son équipe doit reconstruire les permissions, remplacer les services dont l'application dépend et prouver qu'elle fonctionne de l'autre côté. C'est particulièrement ardu dans les secteurs régulés ou les organisations aux exigences fortes de gouvernance, risque et conformité (GRC).

Par elle-même, la désignation DMA n'oblige pas AWS et Azure à rendre tous leurs services interopérables. La Commission examine par ailleurs si le cadre réglementaire actuel suffit pour la concurrence dans le cloud, et si des exigences d'interopérabilité supplémentaires sont nécessaires. Selon l'issue, les fournisseurs pourraient se voir imposer des règles plus strictes.

### Les premiers gains viendront au renouvellement
Le DMA pourrait pousser les fournisseurs à améliorer l'interopérabilité et la portabilité des données et des workloads. Richard Simon (CTO de T-Systems International) anticipe aussi des évolutions des licences, des engagements contractuels et des pratiques tarifaires qui dissuadent d'utiliser des clouds concurrents. L'ampleur dépendra de la mise en œuvre par les fournisseurs et des exigences finales de la Commission.

Certaines dépendances seront plus dures à traiter. Simon affirme que les dépendances techniques, en particulier autour des services cloud et IA propriétaires, resteront un défi, et il s'attend à un impact « substantiel mais évolutif, plutôt qu'immédiat ».

Les fournisseurs offrent plus que de l'infrastructure : leurs services intégrés apportent des avantages de performance, de développement et d'exploitation. Les clients ont souvent choisi des outils propriétaires parce qu'ils simplifiaient ou accéléraient le développement, et ces bénéfices ne disparaissent pas avec la réglementation. Selon Simon, lever les barrières à la sortie ne crée pas forcément un argumentaire économique convaincant pour partir : migrer peut coûter plus cher et être plus risqué que rester.

Pour autant, il n'est pas nécessaire de migrer pour en profiter : la simple possibilité de changer rééquilibre le rapport de force. Une alternative concurrentielle crédible renforce la position du client lors des renouvellements, avec de meilleurs prix, des conditions commerciales plus favorables et plus de flexibilité sur les engagements de dépenses futurs.

Le défi est d'établir cette crédibilité. Lynd recommande de tester qu'une application peut tourner ailleurs avant d'entamer la discussion. Il préfère arriver avec une application dont il sait qu'elle peut être déplacée plutôt qu'avec un plan de sortie de 40 pages jamais testé.

### Un argument en faveur des petits fournisseurs
Les fournisseurs plus petits pourraient aussi y gagner, si les clients migrent plus facilement certains workloads ou envisagent des alternatives pour leurs nouveaux projets. Lynd pense qu'ils auront de meilleures chances, surtout quand les entreprises choisiront où déployer leur prochain workload.

Simon voit des opportunités pour les acteurs qui se différencient par la souveraineté numérique, des capacités sectorielles, des services spécialisés, le prix ou l'expérience client, plutôt que par la taille. Les fournisseurs européens ne seraient pas les seuls gagnants : Google Cloud pourrait lui aussi en bénéficier de façon significative.

L'opportunité devrait se matérialiser d'abord sur de nouveaux workloads et des migrations sélectives, pas par un remplacement massif d'AWS et d'Azure. Les alternatives devront encore convaincre sur la fonctionnalité, l'échelle, la fiabilité et le support.

### Au-delà des frontières européennes
La réglementation ne s'applique qu'au territoire de l'UE. Mais AWS et Microsoft exploitent des plateformes mondiales, donc certaines améliorations d'ingénierie faites pour se conformer pourraient profiter à des clients hors d'Europe. Les concessions commerciales sont une autre affaire.

Lynd s'attend à ce que les améliorations techniques arrivent aux États-Unis avant les changements contractuels équivalents. Simon prévoit lui aussi que les fournisseurs seront sélectifs pour étendre mondialement des concessions qui touchent aux revenus, aux marges, aux licences ou aux conditions commerciales.

Les multinationales pourraient toutefois exiger une parité commerciale avec leurs homologues européens, ce qui rendrait les différences régionales plus difficiles à maintenir. Simon ne s'attend pas pour autant à ce que les fournisseurs répliquent volontairement toutes les obligations européennes dans le monde. Lynd conseille aux acheteurs américains de vérifier précisément quels services et régions sont couverts par une concession, et de ne pas budgéter une concession européenne tant qu'elle n'est pas confirmée dans leur propre contrat.

### Testez la sortie avant d'en avoir besoin
AWS et Microsoft ont six mois, mais les DSI peuvent et doivent agir dès maintenant, en commençant par évaluer leur dépendance à chaque fournisseur. Lynd et Simon recommandent de tester la portabilité plutôt que de se reposer sur des plans de sortie théoriques.

Lynd suggère de choisir une application représentative avant l'échéance d'un renouvellement et d'essayer de la faire tourner sur une autre plateforme, en mesurant les heures d'ingénierie, les coûts, les dépendances et la durée nécessaires. Cela donnerait aux achats une vision plus concrète de leurs options, même si l'effort varie selon l'application et l'environnement.

Simon propose aussi une couche d'abstraction cloud qui déplace des capacités opérationnelles (observabilité, DevOps, platform engineering, FinOps) hors des outils natifs des hyperscalers vers un control plane indépendant. Cela renforcerait l'indépendance opérationnelle, mais sa faisabilité et son coût dépendent de l'architecture existante.

L'effet de l'intervention européenne prendra du temps à évaluer. Les changements de clauses contractuelles ou d'accès aux données pourraient se voir assez vite, ceux sur la portabilité applicative et la concurrence plus tard. Les DSI devront donc aller au-delà des engagements de conformité des fournisseurs et vérifier si le coût, la complexité, la durée et le risque d'un déménagement ont réellement changé. Lynd résume : un bouton d'export est utile, mais une application qui fonctionne de l'autre côté est une preuve plus solide.

## Pourquoi ça compte
La désignation d'AWS et d'Azure comme gatekeepers est un signal réglementaire majeur pour la stratégie cloud, la souveraineté numérique et la négociation des contrats. Pour une veille tech, l'article rappelle que la portabilité réelle se prouve par des tests, pas par des textes.
