---
title: "What I learnt from a year of building apps: I don't want to build apps"
date: 2027-01-02
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fedconway.substack.com%2Fp%2Fwhat-i-learnt-from-a-year-of-building%3Futm_source=tldrnewsletter/1/010001a2d0fe9a7c-f4da4a96-48bd-42ef-848e-91ac3e90e7e4-000000/xHYBx69Z4VBRbcUn_Dp6vFvfwyxGtxDINLwhE0YLF7o=452"
canonical_url: "https://edconway.substack.com/p/what-i-learnt-from-a-year-of-building"
authors: ["Ed Conway"]
keywords: ["vibe coding", "agents de code", "développement d'applications", "maintenance logicielle", "non-développeurs", "build vs buy"]
theme: "IA"
tone: "opinion"
used_in: ["2027-01-02"]
---

## Résumé
Après un an à créer des applications avec Claude Code, Codex et Cursor, Ed Conway conclut ne pas vouloir faire le métier de développeur d'applications. Les agents de code produisent en quelques minutes un premier jet souvent impressionnant, mais l'amener au niveau voulu reste un travail itératif et frustrant. Conway a ainsi abandonné son gestionnaire de tâches pour revenir à l'outil utilisé auparavant. Son billet en déduit que l'incapacité à coder n'était pas le véritable obstacle.

## Points clés
- Une application externalisée il y a quelques années, coûteuse et jamais vraiment aboutie, a été refaite en mieux par Claude en quelques minutes.
- Conway a construit des outils pour ses propres besoins : carte des champs pétroliers de la mer du Nord, stationnement à Londres, météo replacée dans son contexte, tâches Obsidian sur Apple Watch.
- La difficulté surgit après le premier prototype : les corrections cassent d'autres choses et consomment des tokens.
- Comme l'impression 3D n'a pas fait de chaque foyer un atelier, la baisse de la barrière technique ne donne pas à chacun l'envie de fabriquer.
- Une réponse de lecteur, signée d'une personne qui se dit développeuse, signale des failles de sécurité et des incohérences de données dans les réalisations assistées par IA.

## Analyse approfondie
### Le prototype est devenu gratuit, pas la possession du logiciel

Le plus singulier est le sens du parcours : un an d'enthousiasme pratique, qui aboutit à rendre une partie du travail à d'autres. Le point de départ est une expérience d'externalisation, avec des développeurs en partie en Inde. Conway y avait découvert que commander un logiciel est déjà une compétence : il faut formuler sa vision avec précision. Sa manière d'écrire, où les idées se précisent en avançant, s'y prêtait mal.

Un agent de code (un modèle d'IA qui écrit et modifie lui-même les fichiers d'un projet) semble lever cette contrainte, puisqu'une idée vague suffit pour obtenir un résultat à regarder. Selon le récit, Claude Code ressemblait d'abord à l'équipe sous-traitante, qui exécutait fidèlement des consignes même incohérentes, avant de devenir bien plus autonome.

Le cycle décrit ensuite est régulier. Le premier jet éblouit, au point qu'on s'annonce développeur à ses proches. Puis vient le moment de reprendre la barre : chaque demande fait avancer de deux pas et reculer d'un, quelque chose casse, et ni l'utilisateur ni l'IA ne savent toujours pourquoi. L'agent transporte directement le débutant à la phase de débogage, la moins gratifiante.

Le cas du gestionnaire de tâches est le plus parlant. L'application pour téléphone et montre fonctionnait assez bien. Elle a pourtant été abandonnée, parce que l'ergonomie, le serveur et la synchronisation restaient à la charge de son auteur. Revenir à l'ancien outil, c'était rendre ces problèmes à quelqu'un d'autre. Ce que Conway recommence à payer relève donc moins de l'écriture de code que de la responsabilité durable d'un produit.

L'application météo, elle, est conservée malgré ses bogues. Elle compare la température du jour à la moyenne sur cinq ans ou aux jours précédents, ce que les applications courantes négligent. On peut en déduire, même si le billet ne le formule pas ainsi, qu'un outil maison survit quand il répond à un manque que le marché ne comble pas et que ses défauts ne gênent que son auteur. Quand une offre existante suffit, la corvée l'emporte.

### « Ne pas vouloir » recouvre aussi « ne pas savoir »

La thèse est que, l'obstacle du code ayant disparu, reste celui de l'envie. Le récit ne sépare pourtant pas les deux. Ce qui transforme le plaisir en corvée, ce sont des pannes dont l'origine échappe à l'utilisateur, donc une limite technique autant qu'un manque de goût. Quelqu'un qui sait diagnostiquer une régression vivrait sans doute cette phase autrement.

La réponse de lecteur va dans ce sens. Elle cite des utilisateurs identifiés par un numéro à un endroit et par leur nom à un autre, et juge que ses propres gains de productivité avec l'IA tiennent à ce qu'elle sait déjà, à peu près, ce qu'elle fait. Écrire le code serait la partie facile, contrairement à la sécurité, au passage à l'échelle et aux tests.

Cet écart a fait l'objet d'une mesure. Le 24 décembre, [un audit de 36 applications générées sur six plateformes](https://allienne.fr/le-veilleur/fiches/2026-12-24-i-audited-36-apps-across-6-ai-coding-platforms-which-held-up/), pourtant parties de cahiers des charges détaillés, n'en jugeait aucune prête à héberger en un seul passage, et une seule après correction, surtout à cause de défauts de logique métier derrière une interface fonctionnelle. Son auteur édite l'outil d'audit employé, ce qui invite à la prudence. Le résultat suggère néanmoins que la frustration de Conway ne vient pas seulement d'un manque de persévérance, et qu'une application qui semble marcher peut rester loin d'être fiable.

### Un témoignage sur le désir, pas une prévision sur le métier

La preuve est un retour d'expérience individuel, honnête sur ses échecs, sans durées, coûts ni volumes de tokens. Il montre bien comment l'enthousiasme s'use, mais ne dit pas à quelle fréquence cela arrive aux autres, ni ce que sont devenues toutes les applications citées.

L'analogie avec l'impression 3D est l'argument le plus large : pouvoir fabriquer ne signifie pas vouloir le faire, et le traitement de texte n'a pas supprimé l'édition. Le billet en reconnaît la faiblesse, puisque l'IA progresse bien plus vite. La conclusion rassurante dépend en effet de la persistance de la phase pénible. Si les agents apprennent à corriger sans casser, une partie du « je n'en ai pas envie » pourrait s'évaporer. Conway admet aussi que, pour un besoin d'application, son premier réflexe est désormais un LLM plutôt qu'un développeur chargé du code de base : la réassurance vaut davantage pour les éditeurs de produits entretenus que pour la sous-traitance d'exécution.

Pour les organisations où des non-développeurs créent leurs outils, la déduction utile concerne le lendemain du prototype. L'élan initial ne garantit pas qu'une personne voudra encore maintenir l'outil quelques mois plus tard. La question du repreneur, ou de l'abandon assumé, mérite d'être posée avant que d'autres en dépendent.

## Pourquoi ça compte
Ce témoignage distingue la capacité de produire une application de la volonté de l'entretenir, une nuance utile face aux annonces sur la fin des éditeurs de logiciels. Il reste un cas individuel, à suivre à mesure que les agents progressent sur le débogage et la maintenance.
