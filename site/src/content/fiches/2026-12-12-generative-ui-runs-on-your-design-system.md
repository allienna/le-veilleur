---
title: "Generative UI Runs on Your Design System"
date: 2026-12-12
url: "https://fdoml.r.a.d.sendibm1.com/mk/cl/f/sh/SMK1E8tHeGgDybQ4MKascsyIZ9Oy/4-OAWbFKdWSC"
authors: ["Andrii"]
keywords: ["interface générative", "design system", "ChatGPT", "catalogue de composants", "UX", "fallback"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-12"]
---

## Résumé
L'article soutient que, pour l'UI générative, le design system devient un contrat entre l'équipe produit et le modèle. Depuis le déploiement d'« Intelligent UI » dans ChatGPT le 7 octobre 2026, le modèle assemble des interfaces natives à partir d'un catalogue de composants. L'auteur, designer produit, passe en revue les enjeux de conception : composants lisibles par une machine, états intermédiaires pendant le streaming, frontière entre ce que le modèle génère et ce qui tourne en local, et fallbacks. Il conclut que ce que le modèle peut utiliser, sa marge de liberté et sa réaction face à une demande impossible restent des décisions de design.

## Points clés
- Deux approches coexistent. La génération à partir d'un catalogue de composants convient quand les besoins sont bien compris. La génération entièrement libre convient mieux aux demandes larges ou mal définies.
- Le design system a désormais un nouveau lecteur, le modèle. La question n'est plus « le composant est-il documenté ? » mais « un modèle sait-il quand l'utiliser et quand ne pas l'utiliser ? ».
- Pendant le streaming, l'interface est inachevée (tableau partiel, graphique sans données, formulaire pas encore prêt). Il faut concevoir ce qui apparaît d'abord, ce qui reste stable, ce que l'utilisateur peut toucher et comment l'interface se rétablit après une erreur.
- Le modèle construit l'outil, puis les interactions locales (par exemple un slider qui recalcule un total) tournent sans nouvel appel au modèle. Il faut décider ce qui relève d'un nouveau raisonnement et ce qui met à jour l'outil déjà affiché.
- Il faut définir le fallback avant d'en avoir besoin : réponse en texte, question de clarification ou composant dédié. L'auteur le préfère à une génération libre par défaut.
- Quatre étapes pour démarrer : auditer le design system pour un lecteur machine, définir ce que le modèle ne doit jamais construire, concevoir les états intermédiaires, décider du fallback.

## Analyse approfondie
*Note : cette section est une restitution française détaillée et fidèle à la structure de l'article. Ce n'est pas une traduction intégrale mot à mot.*

**Introduction.** OpenAI a commencé à déployer Intelligent UI dans ChatGPT le 7 octobre 2026. Une question peut recevoir une réponse accompagnée d'un formulaire, d'un graphique ou d'une calculatrice fonctionnelle conçue pour l'occasion. Google avait présenté des expériences d'UI générative dans Gemini en novembre 2025. La distinction utile porte sur la part de l'interface que le modèle génère lui-même.

Le lendemain, l'équipe OpenUI a publié une analyse (teardown) de l'implémentation de ChatGPT. Elle décrit un modèle qui assemble des interfaces natives à partir d'un catalogue de composants, avec une voie séparée pour des mini-apps personnalisées. Ce catalogue montre comment un design system peut devenir un contrat pour le modèle.

L'UI générative inclut aussi des interfaces entièrement générées, sans composants prédéfinis. L'auteur juge la génération par composants adaptée lorsque les besoins des utilisateurs et les scénarios produit sont compris. La génération complète peut servir pour des demandes plus larges ou des scénarios moins définis. Le choix dépend du produit. Dans l'approche par composants, le design system est l'un des artefacts de design clés que l'équipe possède.

**Dans un catalogue de composants, le modèle compose.** La « dynamic view » de Google conçoit et code une réponse interactive sur mesure pour chaque prompt. L'approche native d'OpenAI donne au modèle d'autres briques. Ce sont deux manières de créer une interface à l'exécution, avec des usages et des contraintes différents.

OpenAI décrit une bibliothèque de composants natifs « streamables » et un compilateur. D'après la reconstruction d'OpenUI, le modèle choisit des composants dans la bibliothèque de ChatGPT, puis décrit leur agencement et leur comportement. ChatGPT vérifie cette description au regard des règles de la bibliothèque avant d'afficher l'interface.

La question pratique est de savoir avec quoi on laisse le modèle construire. Un catalogue clair donne à l'équipe le contrôle des pièces disponibles, mais le modèle décide toujours lesquelles figurent dans la réponse et comment les disposer. L'auteur situe la qualité à deux endroits : la bibliothèque doit couvrir les cas d'usage du produit, et le modèle doit bien choisir et combiner les composants. De bonnes pièces comptent pour une part substantielle de la qualité de l'UI, mais elles ne suffisent pas à garantir le succès.

**Votre design system devient le contrat.** OpenUI décrit un catalogue de composants natifs, de design tokens et de composites préconstruits. Dans les réponses web examinées, les interfaces ressemblaient à ChatGPT. C'est une photographie de l'implémentation actuelle, pas une garantie valable pour tous les systèmes génératifs ou toutes les plateformes.

Ce catalogue est un design system doté d'un nouveau lecteur. Les designers doivent comprendre ses composants, les ingénieurs les implémenter, et un modèle doit disposer d'assez d'indications pour les choisir en fonction de la demande. Les questions changent donc. On ne demande plus « ce composant est-il documenté ? » mais « un modèle peut-il savoir quand l'utiliser et quand ne pas le faire ? ». On ne demande plus « avons-nous des tokens ? » mais « quelles contraintes ce produit doit-il imposer ? ».

D'après l'expérience de l'auteur, les descriptions et contraintes des composants guident le modèle, tandis que les lacunes laissent place à des hypothèses. Un catalogue doit rendre ses usages prévus lisibles, sans supposer que la documentation seule garantit la bonne composition. Sur un autre projet, qui n'est pas encore présentable, l'auteur a travaillé avec un jeu de composants sur mesure qui a bien fonctionné et est resté aligné avec le design system global. Un catalogue propre au produit peut donc étendre le système de façon cohérente.

L'équipe de The Gradient a rencontré ce problème de sortie en construisant Norvana, un compagnon de santé personnel nativement IA. Oleg Gasioshyn, partner fondateur et directeur du design de The Gradient, qui a conçu Norvana, décrit dans son retour d'expérience l'arbitrage entre texte brut, gabarits rigides et sortie libre. Ce qui a fonctionné est une bibliothèque de blocs de texte, de cartes de métriques, de visualisations de biomarqueurs et de détails nutritionnels. Le modèle choisit les blocs et leur ordre via des tool calls, tandis que l'équipe en dessine l'apparence. Certains parcours restent fixes, avec la possibilité d'ajouter une carte lorsqu'un repas affecte un biomarqueur hors plage. L'objectif est un catalogue que le modèle sait bien utiliser, avec une couverture suffisante pour les besoins du produit.

**Concevoir l'UI générative pour l'écran à moitié construit.** Le texte en streaming est facile à suivre : chaque mot arrive à la suite du précédent. Streamer une interface pose un autre problème de design. Pendant une partie de la réponse, l'interface est inachevée : un tableau peut avoir trois lignes sur dix, un graphique un axe sans données, un formulaire peut apparaître avant que l'utilisateur sache s'il est utilisable.

Dans les réponses capturées, OpenUI a observé des mises à jour répétées toutes les quelques centaines de millisecondes, la préservation de l'état des contrôles et la conservation de la dernière interface fonctionnelle en cas d'échec d'une mise à jour. Ces observations viennent de leur reconstruction du client web.

Le travail de design consiste à décider ce qui apparaît en premier, ce qui reste immobile et ce que l'utilisateur peut toucher avant la fin de la réponse. Le mouvement peut aider à signaler que l'interface est encore en train de grandir, plutôt que de laisser l'utilisateur interpréter un saut. Dans le travail de l'auteur, les composants ont déjà des états de chargement, d'erreur et des vues alternatives selon le contenu. L'UI générative ajoute la question de leur comportement quand l'interface arrive par morceaux. Cet entre-deux demande une conception délibérée : quand un contrôle devient disponible, ce que voit l'utilisateur tant que du contenu manque, et comment l'interface se rétablit si la partie suivante ne peut pas s'afficher.

**Le modèle construit l'outil. Les interactions locales tournent sans lui.** Pour les équipes produit, une distinction utile oppose la génération d'un outil à son utilisation. Dans l'exemple de tarification d'OpenUI, faire glisser un slider recalcule le total localement, sans nouvel appel au modèle. Le modèle décide de l'outil dont l'utilisateur a besoin et l'assemble. Les contrôles locaux se comportent ensuite comme un logiciel ordinaire. Une nouvelle question est une action différente : OpenUI décrit aussi des boutons et des formulaires qui envoient un nouveau message au modèle.

Le modèle peut aussi choisir le type d'interaction, pas seulement le contenu. Gasioshyn décrit Norvana posant une question de clarification à choix tactile lorsqu'il ne sait pas ce que l'utilisateur a photographié dans son assiette, et répondant directement lorsqu'il est sûr de lui. Le contexte détermine s'il demande ou répond, sans que le designer ait à cartographier chaque branche à l'avance.

La question de design devient donc : où tracer la ligne ? Que doit générer le modèle une seule fois, et que l'utilisateur doit-il pouvoir explorer sans redemander ? Quelle action nécessite un nouveau raisonnement, et laquelle doit simplement mettre à jour l'outil déjà à l'écran ? Une fonctionnalité générative utile peut remettre à l'utilisateur un instrument fonctionnel, avec un chemin clair de retour vers la conversation lorsqu'une nouvelle réponse du modèle est nécessaire.

**Concevoir le fallback avant d'en avoir besoin.** Aucun jeu de composants ne couvre tout. OpenUI décrit une voie « AppBlock » pour des mini-apps en HTML, CSS et JavaScript personnalisés, par exemple une boîte à rythmes. Elle se situe en dehors du catalogue de composants natifs. C'est un choix d'implémentation, pas une exigence pour tous les produits.

Un produit peut choisir une autre réponse lorsque son catalogue ne répond pas à une demande : répondre en texte, ou proposer un composant de repli conçu à cet effet, comme un formulaire demandant à l'utilisateur de préciser son besoin. Pour un usage produit aujourd'hui, l'auteur choisirait ces fallbacks avant d'autoriser une génération d'UI sans restriction. D'après son expérience, la sortie actuelle des modèles ne lui donne pas assez de confiance pour faire de la génération libre le fallback par défaut. La décision dépend du produit et du besoin de l'utilisateur : il faut définir ce qui se passe quand les composants disponibles ne suffisent pas, et intégrer cette réponse à l'expérience. Un fallback peut être utile sans inventer une nouvelle interface.

**Dans ChatGPT, la réponse native parle ChatGPT.** Une réponse native générée adopte le langage visuel du produit hôte. Les exemples d'OpenUI montrent l'interface familière de ChatGPT. Pour les marques, cela pose une question produit : où l'interaction a-t-elle lieu ?

On peut imaginer un calculateur de prêt immobilier, un comparateur d'offres télécom ou un vérificateur de symptômes apparaissant dans une réponse de ChatGPT. Ces scénarios sont hypothétiques, pas des déploiements documentés. L'utilisateur pourrait interagir avec l'outil généré avant d'ouvrir le produit de la marque. Les marques peuvent aussi proposer leur propre UI d'application dans ChatGPT. Les réponses natives générées et les expériences d'applications sont des surfaces différentes. L'opportunité pour une équipe produit est de décider quelles interactions appartiennent à sa propre expérience et lesquelles peuvent passer par un hôte.

Pour les équipes de la fintech et de la santé, cette décision inclut la façon dont l'interface communique le contexte et la confiance. Une fonctionnalité générative à base de composants, à l'intérieur de leur propre produit, peut utiliser leur catalogue, leurs tokens et leurs règles. L'UI générative n'est pas nécessaire pour tous les produits ni tous les scénarios. D'après l'auteur, elle peut améliorer l'expérience en raccourcissant le chemin vers ce dont l'utilisateur a besoin. Y recourir, et avec quelle liberté, dépend des besoins du client.

**Par où commencer.** La plupart des équipes partiront du système qu'elles ont déjà. Il leur faut un cas d'usage produit clair avant de décider quelle part de génération d'interface introduire.

1. Auditer le design system pour un lecteur machine : un modèle pourrait-il choisir le bon composant à partir de sa seule description ?
2. Définir ce que le modèle ne doit jamais construire, et pas seulement ce qu'il peut construire.
3. Concevoir les états intermédiaires (partiel, en croissance, en récupération), en s'appuyant sur les états de chargement, d'erreur et dépendants du contenu dont les composants ont déjà besoin.
4. Décider du fallback avant qu'une requête d'utilisateur n'impose la décision. Texte, questions de clarification et composants dédiés sont des options.

Les modèles savent déjà générer des interfaces. Ce avec quoi ils construisent, où ils ont de la liberté et comment l'expérience gère une demande qu'elle ne peut pas satisfaire restent des décisions de design. L'article se termine par une invitation à réfléchir à ce que cela donnerait pour son propre produit.

*À propos de l'auteur :* Andrii est designer produit et accompagne des produits d'un brief initial jusqu'à une version finalisée (discovery, design, handoff, support aux développeurs). Il travaille surtout sur des SaaS B2B, des outils internes et des écrans riches en données. Il structure aussi la livraison du design (specs claires, planification simple, collaboration étroite avec les développeurs). Il se concentre actuellement sur le prototypage piloté par l'IA avec React et React Native, pour transformer plus vite des idées en prototypes testables.

## Pourquoi ça compte
L'UI générative passe du démonstrateur à un déploiement grand public avec ChatGPT, ce qui fait du design system un actif stratégique lisible par les modèles. Pour une veille tech, l'article donne un cadre pratique (catalogue, états intermédiaires, fallbacks, interactions locales) pour concevoir des produits qui intègrent ces interfaces.
