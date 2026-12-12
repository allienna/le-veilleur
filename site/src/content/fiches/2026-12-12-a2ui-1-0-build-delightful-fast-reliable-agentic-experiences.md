---
title: "A2UI 1.0: Build delightful, fast, reliable, agentic experiences"
date: 2026-12-12
url: "https://fdoml.r.a.d.sendibm1.com/mk/cl/f/sh/SMK1E8tHeGtwst3yietqoXZmVkZU/kWPSO6-BCb3h"
keywords: ["A2UI", "interface générative", "agents IA", "MCP Apps", "rendu natif", "protocole ouvert"]
theme: "IA"
tone: "news"
used_in: ["2026-12-12"]
---

## Résumé
Google publie A2UI 1.0, première version stable de son protocole ouvert pour l'interface générative. L'agent décrit ce qu'il faut afficher, et chaque application dessine l'interface avec ses propres composants natifs, au lieu de répondre par un mur de texte. Des SDK de rendu (web, Android, iOS) et des SDK d'agent (Python, TypeScript, Dart) sont disponibles. Atlassian, Alation, Bloomberg et ByteDance construisent déjà avec A2UI, et le protocole fonctionne aussi avec MCP Apps.

## Points clés
- A2UI 1.0 est le premier release stable d'un protocole ouvert qui permet aux agents IA de répondre avec des écrans interactifs (formulaires, graphiques) plutôt qu'avec du texte.
- L'agent décrit la vue et l'application la rend de façon sécurisée avec ses composants natifs, avec la même latence et la même fidélité dans une app maison ou dans un assistant tiers hébergeant des MCP apps (Gemini, Claude).
- Les outils disponibles : SDK de rendu pour le web, Android et iOS, et SDK d'agent pour Python, TypeScript et Dart. Le support de Jetpack Compose pour la 1.0 arrive bientôt.
- Des cas d'usage concrets existent : Atlassian dans Jira, les feeds de l'Alation Intelligence Operating System (AIOS), le renderer Lynx de ByteDance et Gemini Notebook.
- A2UI et MCP Apps sont complémentaires. Alation utilise déjà les deux pour afficher ses feeds A2UI dans Claude.

## Analyse approfondie
Aujourd'hui, les interactions des utilisateurs avec les agents en sont au stade où se trouvaient les ordinateurs à l'ère du terminal : capables, mais répondant à presque tout en texte. Les utilisateurs peuvent demander n'importe quoi à un agent en tapant ou en parlant, et ce qui revient est généralement un mur de texte, une mauvaise manière de comparer trois produits ou de modifier et d'approuver un plan détaillé.

Aujourd'hui, nous publions A2UI 1.0, la première version stable de notre protocole ouvert pour l'interface générative (generative UI). Il permet aux agents IA de répondre avec des écrans interactifs, comme un formulaire à confirmer ou un graphique. Les développeurs peuvent l'utiliser dès maintenant grâce à des SDK de rendu open source pour le web, Android et iOS, et à des SDK d'agent pour Python, TypeScript et Dart. Des entreprises comme Atlassian, Alation, Bloomberg et ByteDance construisent déjà avec.

Avec A2UI, l'agent décrit ce qu'il faut afficher, et chaque application dessine l'interface avec ses propres composants natifs. L'application reçoit les messages A2UI et chacune rend le contenu de manière sécurisée et à vitesse native. Les utilisateurs bénéficient de la même faible latence, de la même grande confiance et de la même fidélité native complète, qu'ils accèdent à l'agent d'une entreprise dans sa propre application ou dans un assistant IA tiers qui héberge des MCP apps, comme Gemini ou Claude.

Vous vous réveillez malade. Pour traverser la matinée, il faut six applications : réserver une visite en visio, déplacer vos réunions, prévenir votre équipe, activer une réponse d'absence, demander à votre partenaire d'aller chercher les enfants à l'école et commander une soupe. Demandez plutôt à un agent uniquement textuel, et vous obtenez un mur de texte numéroté, puis des tours et des tours de « lesquels ? ». A2UI ne gérera pas votre journée de maladie, mais il donne aux développeurs le cadre pour construire un agent qui le peut. Cet agent pourrait répondre avec une seule vue des six applications. Modifier votre plan se résume à quelques taps au lieu d'une nouvelle série de messages, et rien n'est envoyé tant que vous n'avez pas confirmé.

La même sortie d'agent fonctionne sur n'importe quel écran. Demandez à un agent de « déplacer le dîner avec Priya à vendredi » : il peut répondre avec une vue unique qui aligne votre calendrier, les tables disponibles d'une application de réservation de restaurant et les tarifs d'une application de VTC, de sorte que l'horaire qui convient à tout le monde saute aux yeux. Le développeur construit cette vue une seule fois avec A2UI, et elle s'affiche nativement sur votre téléphone comme sur votre ordinateur portable.

Dans ces deux exemples, A2UI est le framework qui simplifie la construction de ces expériences sur plusieurs plateformes. Les développeurs construisent l'agent et choisissent les plateformes sur lesquelles il fonctionne. A2UI leur fournit le protocole que l'agent utilise pour décrire chaque vue, un moyen de combiner dans une même vue des composants issus de différentes applications, et des renderers qui la dessinent nativement sur le web, Android et iOS.

Nouveau sur A2UI ? Commencez par l'A2UI Playground de CopilotKit ou consultez les exemples sectoriels.

**Atlassian**

Atlassian intègre A2UI dans Jira, où les équipes peuvent assigner des work items à des agents IA. Lorsqu'un agent a besoin d'un complément de la part de l'équipe pour terminer un work item, par exemple un détail manquant ou une décision, il le demande via une carte interactive dans le work item, et l'équipe répond directement dans Jira.

**Alation**

L'Alation Intelligence Operating System (AIOS) construit ses feeds avec A2UI : cartes de métriques, graphiques, etc. Chaque graphique peut afficher la requête SQL et les données qui le sous-tendent. Demandez à Claude un feed sur les produits rentables, et le feed s'affiche dans la conversation grâce à A2UI, avec des cartes de métriques, des graphiques et des composants personnalisés. Le même feed, avec les mêmes informations, peut être consulté directement dans Alation avec une mise en page presque identique.

> « L'Alation Intelligence Operating System (AIOS) apporte des artefacts contenant données, graphiques et analyses directement là où les équipes travaillent, avec une transparence sur l'origine de chaque chiffre. A2UI fournit l'échafaudage d'interface interactive qui donne à ces artefacts l'allure d'applications sur mesure, très soignées, qu'ils soient utilisés dans Alation ou dans les assistants IA que nos clients utilisent déjà. »
> — GT Volpe, Vice President of Product Management chez Alation

**ByteDance**

ByteDance a publié en juin 2026 un renderer A2UI pour Lynx, son framework multiplateforme. Lynx garde les écrans diffusés en streaming fluides et fournit un ensemble de composants par défaut construits sur sa bibliothèque `lynx-ui`. Dans le Lynx GenUI Playground, on peut voir des messages A2UI rendus nativement, par exemple sous la forme d'un planificateur de voyage de deux jours à Kyoto. Lynx prend en charge A2UI 0.9 aujourd'hui et s'adapte à la 1.0 avec l'équipe A2UI.

> « A2UI va dans la bonne direction : il sépare la manière dont un modèle produit une interface de la manière dont une application la rend. Des formats d'inférence interchangeables et des macros rendent la génération efficace, et même les LLM peuvent être remplacés par un modèle de type System 1. Dans notre playground, un modèle de décision comme Jev choisit des composants et des valeurs au lieu d'écrire du texte, puis le SDK construit les écrans A2UI que Lynx rend nativement. »
> — Shouqun Liu, Engineering Lead pour Lynx chez ByteDance

**Google : Gemini Notebook et Gemini Enterprise**

Demandez un diaporama à Gemini Notebook et il répond avec une carte qui pose deux questions : diapositives de présentateur ou deck détaillé, et sur quels sujets se concentrer. Une carte de revue suit, avec le format, le focus et le style visuel, que vous pouvez modifier avant de générer le deck. Les mêmes cartes guident les Video Overviews sur le web et sur mobile.

Les organisations peuvent enregistrer leurs propres agents qui répondent avec A2UI. Gemini rend ces réponses à l'aide des composants de sa galerie de composants A2UI, et prend en charge A2UI 0.9.1 aujourd'hui. La documentation Google Cloud explique comment enregistrer un agent et en héberger un sur Cloud Run.

Plusieurs autres équipes de Google, dont certaines derrière nos plus grands produits, construisent des fonctionnalités avec A2UI qui ne sont pas encore lancées. Nous en dirons plus à mesure qu'elles sortiront.

**A2UI et MCP Apps**

A2UI et MCP Apps fonctionnent ensemble. Alation utilise déjà les deux pour afficher ses feeds A2UI dans Claude. Notre article de juin, A2UI + MCP Apps, présente trois façons de les combiner, et le guide A2UI in MCP Apps montre comment exécuter des écrans A2UI à l'intérieur d'une MCP App.

**Prochaines étapes**

Le support de Jetpack Compose pour la 1.0 arrive bientôt. Les agents de Gemini Enterprise peuvent déjà utiliser A2UI, et nous travaillons à la mise à niveau de Gemini Enterprise vers A2UI 1.0. La roadmap A2UI couvre le reste, des primitives de design system qui s'affichent nativement sur chaque plateforme jusqu'au support SDK officiel de modèles de décision comme Jev.

Nous avons collaboré avec des partenaires qui ont construit des démos A2UI 1.0 dans différents secteurs pour vous inspirer sur la manière d'adapter A2UI à vos cas d'usage. Découvrez ce qu'ils ont construit :

## Pourquoi ça compte
A2UI 1.0 pose un standard ouvert pour dépasser le tout-texte des agents, avec un rendu natif et sécurisé qui s'articule avec MCP Apps. Pour une veille tech, c'est un signal fort sur la standardisation de l'interface générative et sur la façon dont les éditeurs devront exposer leurs agents.
