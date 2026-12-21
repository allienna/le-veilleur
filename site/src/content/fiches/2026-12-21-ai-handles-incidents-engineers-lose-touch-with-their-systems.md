---
title: "AI handles incidents, engineers lose touch with their systems"
date: 2026-12-21
url: "https://programmingdigest.net/links/23963/8e384055-4ef6-4411-8656-1644e3ae163f/email"
keywords: ["SRE", "réponse aux incidents", "automatisation", "comprehension debt", "simulation", "MTTR"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-21"]
---

## Résumé
L'auteur, ancien SRE chez LinkedIn et aujourd'hui chez Rootly, salue les outils d'IA qui diagnostiquent et corrigent seuls les incidents. Il s'inquiète toutefois que les ingénieurs perdent le contact avec leurs systèmes. En s'appuyant sur les « ironies de l'automatisation » de Bainbridge (1983) et sur l'aviation, il avance que les incidents de routine servent d'entraînement aux responders. Il propose de compenser par des simulations réalistes, des tabletop exercises et du chaos engineering.

## Points clés
- Les « AI SREs » inspectent les alertes, formulent des hypothèses, interrogent la télémétrie, corrèlent les déploiements récents et appliquent des correctifs.
- Les incidents de routine sont aussi le moyen sûr de développer l'intuition sur le comportement et les pannes d'un système. L'automatisation supprime cette pratique.
- Prédiction de l'auteur : le MTTR moyen baissera, mais le temps de résolution des incidents complexes explosera.
- L'aviation sert de modèle : les pilotes s'entraînent régulièrement en simulateur aux urgences rares, avec un contrôle de compétence tous les six mois selon la FAA.
- Regarder l'IA expliquer son diagnostic ne remplace pas la pratique. Il faut apprendre en faisant, via des simulations (Rootly Academy avec Uptime Labs), des tabletop exercises et du chaos engineering.
- Risque de « comprehension debt » : un écart croissant entre le fonctionnement réel des systèmes et la compréhension qu'en ont les équipes.

## Analyse approfondie
*Note : il s'agit d'une restitution détaillée et fidèle à la structure de l'article, formulée avec mes propres mots. Ce n'est pas une traduction intégrale mot à mot.*

**Introduction.** L'auteur raconte qu'en 2012, comme SRE chez LinkedIn, il avait conçu un prototype de système capable de s'auto-réparer et d'apprendre des incidents passés. L'IA d'alors était loin de ce qu'elle est devenue, mais l'idée est aujourd'hui réalité. Les outils actuels examinent les alertes, émettent des hypothèses, interrogent la télémétrie, corrèlent les déploiements récents et implémentent eux-mêmes le correctif. Il s'en réjouit, mais formule une inquiétude majeure : nous perdons le contact avec nos systèmes.

**Le problème.** Plus ces outils traitent bien les incidents routiniers, moins les humains pratiquent. Lorsqu'un incident ambigu et grave dépasse l'automatisation, les ingénieurs devront reprendre la main avec moins d'entraînement qu'avant. L'auteur apprécie ces « AI SREs », terme qu'il n'aime pas particulièrement, surtout quand ils résolvent de nuit un problème de capacité sans réveiller personne. Mais ces incidents de routine sont justement ce qui permet aux responders de bâtir « en sécurité » leur intuition sur le comportement et les défaillances du système.

**Les ironies de l'automatisation.** La chercheuse en facteurs humains Lisanne Bainbridge a décrit ce paradoxe dans son article de 1983. L'automatisation réduit les occasions de pratiquer le travail courant, tout en laissant aux opérateurs la responsabilité des situations nouvelles et anormales. Ils doivent donc être plus compétents et plus formés qu'avant l'automatisation. L'auteur prédit que le MTTR moyen baissera grâce à la réponse aux incidents assistée par IA, mais que la durée de résolution des incidents complexes augmentera, car les responders auront perdu le contact avec le système.

**La leçon de l'aviation.** L'automatisation gère l'essentiel du vol, mais les pilotes restent responsables de ce qu'elle ne sait pas traiter : pannes moteur, instruments peu fiables, décollages interrompus, décrochages. Ces événements sont extrêmement rares. Les turbines modernes connaissent moins d'un arrêt en vol par 100 000 heures de vol moteur, si bien qu'un pilote peut faire toute sa carrière sans en vivre un hors simulateur. Quand cela arrive, il faut pourtant réagir vite et juste. Sur le vol TransAsia Airways 235, l'hélice du moteur droit s'est mise en drapeau automatiquement peu après le décollage. L'avion pouvait continuer sur son moteur gauche, mais l'équipage a mal identifié la panne. L'appareil a décroché et s'est écrasé 117 secondes après la première alerte. Les pilotes retournent régulièrement en simulateur pour répéter ces urgences. Aux États-Unis, la FAA impose aux commandants une formation récurrente ou un contrôle de compétence tous les six mois, avec notamment des scénarios de panne moteur au décollage.

**Appliquer cette idée au logiciel.** La plupart des incidents logiciels ne mettent pas de vies en jeu, mais ce n'est pas une raison pour renoncer à la maîtrise du métier. La technologie qui crée le problème peut aussi aider à le résoudre. Chez Rootly, l'auteur et son équipe se sont associés à Uptime Labs pour proposer des simulations d'incidents réalistes (Rootly Academy). L'ingénieur y occupe le rôle d'incident commander lors d'une panne simulée de site e-commerce. Il utilise des outils d'observabilité et coordonne des parties prenantes jouées par des LLM dans Slack. Il doit enquêter, garder la réponse organisée et gérer le CEO et le support client. Il s'entraîne ainsi aux compétences utiles en situation réelle : donner du sens à des informations incomplètes, communiquer clairement, coordonner les personnes et piloter la réponse.

**L'IA comme formateur ?** On peut demander à un agent d'expliquer ses étapes, les signaux examinés et les preuves de son diagnostic. Mais expliquer et observer ne remplacent pas la pratique. On peut glaner quelques idées en regardant Serena Williams jouer, mais on n'apprend le tennis que sur le court. Il en va de même pour la réponse aux incidents.

**Apprendre en faisant.** L'auteur a passé plus de cinq ans à bâtir une école d'ingénieurs fondée sur la pédagogie progressive : en présentiel, sans enseignants, avec des projets plutôt que des cours magistraux. Quand Dropbox lui a dit que les diplômés recrutés manquaient encore d'expérience en dépannage, il a créé des projets où les étudiants recevaient une infrastructure cassée à diagnostiquer et réparer. Il estime que, pour la plupart des compétences pratiques, l'apprentissage par la pratique l'emporte largement sur l'enseignement passif.

**Comprehension debt.** À mesure que les LLM font davantage de travail, les équipes risquent d'accumuler une comprehension debt, un écart croissant entre le fonctionnement de leurs systèmes et la compréhension qu'en ont les responders. Les ingénieurs doivent donc interagir régulièrement avec le système qu'ils surveillent, traiter des pannes inconnues, s'exercer sous pression et répéter la coordination et la communication nécessaires lors d'un SEV0. Les tabletop exercises et le chaos engineering ne sont pas nouveaux, mais la pratique compte encore plus à l'ère des LLM.

**Conclusion.** Bainbridge recommandait de donner aux opérateurs un contrôle manuel régulier et d'utiliser la simulation pour éviter l'érosion de leurs compétences. C'est l'ironie de l'automatisation : plus elle réussit, moins les humains risquent d'être prêts le jour où elle échoue.

## Pourquoi ça compte
Cet article met en garde contre un risque organisationnel concret de l'adoption des agents d'IA en SRE et en ops : l'érosion des compétences de diagnostic. Il donne des pistes actionnables (simulations, chaos engineering, entraînement régulier) pour garder des équipes capables de gérer les incidents que l'automatisation ne résout pas.
