---
title: "More output, less progress?"
date: 2026-12-23
url: "https://elinkc09.newsletter.manager.dev/ss/c/u001.Yvuu5RUQFtbMIciNWvvH_G1XDPxePGlEXxQImIG71K4vSigUa-SQGeAt-tIFUppx0fSwNrn8S0gXxYaam1m0bNXOa523jbz-2y3a1GYrw1feSTvmORguAodd1ba_YqaAy9pLIwB2cIRNMTfilsjo-Elu_c49FdbVg3yRn7GhZhC0fVJ14pX27kVaK7mOtETrhPr_o_qrYMG4xYuQ2OTfOCzw5ZABJLA0SAuglKsJUmYsnmb78VKwlYMywI2JMZFVs5b-bCKYSBhKFQU-DcIssYf9anfrEG7OG4SU_hXGIaj6Jb39IoZ2soBuO-2I3V7knGkYoHl6mICLAZ_mP_DQdRJRwR8g13nlbh84Nw8XAzE/4ws/HmOwYjNbQJmLrdjaXg_tdQ/h11/h001.o_h1UlnwA4g3NleEARoHo71UAV0s6skKbqaE0Gd_PFY"
authors: ["Francisco"]
keywords: ["productivité IA", "alignement d'équipe", "visualisation", "documents de conception", "collaboration interdisciplinaire", "gestion de projet"]
theme: "Leadership"
tone: "opinion"
used_in: ["2026-12-23"]
---

## Résumé
L'IA fait exploser la production de chaque ingénieur, mais elle amplifie aussi les désalignements entre ingénierie, produit et design, jusqu'à bloquer des projets. Francisco, VP Engineering chez Braze, propose de construire d'abord une représentation visuelle partagée de ce qui s'est réellement passé (une timeline) avant de débattre des solutions. Dans son cas, cette timeline a révélé un déséquilibre entre planification et exécution ainsi qu'un fonctionnement séquentiel entre disciplines. Cela a mené à deux correctifs et à une refonte des documents techniques, plus courts et fondés sur des diagrammes d'architecture.

## Points clés
- L'IA accélère certaines étapes (code, prototypes, tests) bien plus que d'autres (revues, arbitrage). Le volume de production augmente, la confusion aussi.
- On industrialise l'alignement des agents, mais on néglige l'alignement des personnes, qui sont celles qui pilotent ces agents. Un désalignement est donc amplifié.
- Les design docs longs générés par IA désengagent les ingénieurs au lieu de les aligner.
- Reconstituer une timeline du projet à partir des docs, de Slack, de Jira et des commits crée une réalité partagée. Elle met en cause le processus et non les personnes.
- Deux correctifs ont été adoptés : ne pas attendre les designs finaux pour démarrer le développement, et organiser un kickoff commun produit, design et ingénierie.
- Les documents techniques suivent désormais une grille d'évaluation qui privilégie des docs courts, de haut niveau, avec des diagrammes d'architecture.

## Analyse approfondie
*Note : cette section est une restitution détaillée et structurée de l'article, reformulée en français. Ce n'est pas une traduction intégrale mot à mot.*

**Introduction (de la newsletter hôte).** Quand chaque ingénieur produit beaucoup plus, de petits désalignements peuvent vite devenir des projets bloqués, voire des catastrophes, surtout entre disciplines. Aligner ingénieurs, PM et designers a toujours été difficile, et c'est encore plus dur aujourd'hui. L'approche de Francisco : avant de débattre de ce qu'il faut faire, construire grâce à des visualisations une image commune de ce qui s'est réellement passé. Il est VP of Engineering chez Braze à New York et auteur de « Leading Effective Software Teams ». Il écrit sur l'efficacité des équipes logicielles sous l'angle de la pensée systémique. Ceci est son article invité.

**Le problème.**
Il y a quelques mois, un Staff engineer de l'équipe lui a dit : « On a l'impression de reculer dans notre façon de gérer les projets. » Son projet était bloqué :
- les ingénieurs se sentaient bloqués faute de direction suffisante de la part du design ;
- les designers se sentaient poussés à livrer un travail sous-optimal ;
- le product manager, au milieu, tentait de coordonner une voie tout en peinant à suivre toutes les possibilités.

La situation a été escaladée vers l'auteur et ses pairs du design et du product management. Eux non plus n'arrivaient pas à s'accorder : beaucoup d'opinions, peu de faits. Ils se retrouvaient dans une discussion asynchrone à six, qui tournait en rond.

Le problème n'était pas propre à ce projet. On peut désormais produire beaucoup plus vite dans de nombreux domaines : prototypes faciles à construire, code plus facile à écrire, tests faciles à exécuter. Mais ce surplus de production s'accompagne de bruit : la production a augmenté, la confusion aussi. L'IA accélère certaines parties du processus bien plus que d'autres, et on regarde rarement l'effet sur l'ensemble. On accélère la livraison de code sans penser aux revues. On accélère le prototypage sans penser à la façon de choisir parmi toutes les options. C'est exactement ce qui se passait ici : beaucoup de production de la part de tous, mais aucun accord.

À l'échelle de l'industrie, on construit de bons outils pour aligner les agents, avec de nouveaux harnesses chaque semaine. On parle en revanche peu de la manière de mieux aligner les gens dans ce nouveau contexte. Or **ce sont les gens qui pilotent les agents**. Quand chacun peut produire dix fois plus, tout désalignement entre eux est lui aussi amplifié.

**L'exemple des design docs.** Avant l'IA, les documents de conception technique servaient à aligner l'équipe sur la façon d'implémenter une fonctionnalité ou une solution. Ils rassemblaient les avis et orientaient le groupe vers une vision commune. Imparfaits, ils étaient « assez bons ». Avec l'IA, on obtient de très longs documents générés par des agents, que peu de gens lisent et que moins encore comprennent. Au lieu d'aligner le groupe, ils sont devenus un moyen de désengager les ingénieurs de la conversation. (Un trait d'humour de l'auteur : « Voici mon point de vue, dans un document de vingt pages que (l'IA) vient d'écrire. — Ton collègue »).

**Dessiner plutôt que débattre.**
Il fallait d'abord s'arrêter et s'accorder sur ce qui s'était réellement passé. L'outil le plus simple reste la visualisation : les documents s'allongent et deviennent confus, alors qu'un visuel se comprend en quelques secondes. Les information radiators, ces grands affichages partagés que toute l'équipe regarde (comme un tableau agile), rassemblent les perspectives, et comptent d'autant plus que la complexité croît.

L'équipe a cessé de tourner en rond en cartographiant la timeline du projet : qu'est-ce qui s'est passé, et quand ? Elle l'a construite à partir des documents, des conversations Slack, des tickets Jira et des commits de code. L'alignement est alors venu presque naturellement.

Planifier le projet avait pris un mois, écrire le code un mois aussi, et tous ont convenu que ce n'était pas le bon équilibre. Les responsables du design ont reconnu qu'il fallait itérer plus vite, et tous ont vu que l'équipe ne collaborait pas assez étroitement entre disciplines. Cet écart pèse bien plus à l'ère de l'IA : quelques semaines de planification étaient du bruit quand l'exécution prenait des mois, mais deviennent un goulot d'étranglement majeur quand construire peut prendre des jours.

La timeline a aussi placé la responsabilité là où elle devait être : sur un processus défaillant, et non sur des personnes à qui l'on pointerait du doigt. Il était plus facile de s'accorder en discutant d'une réalité partagée plutôt que d'opinions concurrentes. Une fois les problèmes clairs, aligner les solutions a été bien plus simple.

**Correctif 1 : ne pas attendre les designs finaux.** La timeline montrait une longue planification avant le début du développement. Il a donc été convenu que les designs n'avaient pas besoin d'être finaux avant que l'ingénierie ne démarre. Avant l'IA, cela aurait entraîné beaucoup de rework pour les ingénieurs ; aujourd'hui, ce rework coûte bien moins cher. Les designers ont aussi pu finir leur travail dans le temps nécessaire, sans bloquer les ingénieurs.

**Correctif 2 : démarrer ensemble.** Le graphique a aussi montré que l'équipe travaillait de façon séquentielle : le produit définit les exigences, puis le design crée les visuels, puis les ingénieurs construisent. Personne ne voulait de ce fonctionnement. Le kickoff a donc changé : le PM, le lead design et le lead engineering finalisent désormais ensemble le document d'exigences, ce qui impose une collaboration interdisciplinaire dès le début de chaque initiative.

Ces deux changements ont rendu le projet suivant beaucoup plus fluide, avec une équipe plus rapide en planification comme en exécution.

**Rien de tout cela n'est un concept nouveau.** Le développement produit itératif est ce à quoi tous aspiraient en théorie, comme « bonne pratique ». Mais cet exemple montre comment la pratique peut s'éloigner de la théorie quand tout va plus vite : les gens sont occupés et distraits, et il devient facile de manquer la forêt à force de regarder les arbres.

**Retour sur les design docs.** La même idée a réglé le problème. L'équipe a défini une grille plus exigeante pour les documents techniques, autour d'un seul objectif : une discussion éclairée et une compréhension partagée entre ingénieurs. Les docs sont maintenant plus courts et de plus haut niveau, et utilisent des **diagrammes d'architecture** pour expliquer le système de bout en bout, au lieu de vingt pages de détails d'implémentation. La grille fonctionne aussi pour les docs écrits par IA, et les documents sont bien plus faciles à lire (et à comprendre).

**À essayer dans votre équipe.** L'un des grands avantages de l'IA est de rendre ce type d'analyse bien plus accessible. Le graphique de l'auteur a demandé quelques prompts et quelques heures de vérification des faits (il était globalement exact). Les données se trouvent déjà dans les outils que l'équipe utilise chaque jour. La démarche proposée : choisir un projet livré récemment et construire sa timeline, depuis la première discussion jusqu'à la mise en production. On rassemble docs, fils Slack, tickets et commits, on demande à un LLM de reconstituer ce qui s'est passé et quand, puis on vérifie avec les personnes concernées. L'auteur garantit que l'exercice sera intéressant si on ne l'a jamais fait.

*(L'article se termine par une rubrique de lectures de la semaine de la newsletter, dont le contenu n'est pas repris ici.)*

## Pourquoi ça compte
Le goulot d'étranglement se déplace de la production vers l'alignement humain, et ce point est encore peu traité dans les discussions sur l'IA. L'article propose une pratique simple et reproductible (la timeline reconstituée par LLM puis vérifiée) pour les équipes d'ingénierie qui s'adaptent à ce changement.
