---
title: "Extensible Software in the age of LLMs | Jeremy Morrell"
date: 2026-12-04
url: "https://leadershipintech.com/links/23856/3d78f33c-7ca0-4e03-9c70-68e56918a4cd/email"
authors: ["Jeremy Morrell"]
keywords: ["logiciel extensible", "LLM", "sandboxing", "capacités (capabilities)", "Cloudflare Workers", "plateforme multi-tenant"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-04"]
---

## Résumé

Jeremy Morrell soutient que les LLM permettent désormais de créer du « logiciel pour une seule personne », taillé sur mesure pour des besoins marginaux que les éditeurs ne peuvent pas rentabiliser. Il défend l'idée d'un « Extensible Software » sur le web : des applications dotées d'un cœur solide et auditable, que les utilisateurs pourraient étendre eux-mêmes simplement en demandant à un LLM de générer l'extension. Il montre que Salesforce a déjà résolu ce problème à grande échelle depuis 2007 avec Apex, et que les primitives modernes (isolats V8, microVM, WASM/WASI) permettent de reproduire cette approche à moindre coût. Il présente enfin les Dynamic Workers de Cloudflare comme la solution la plus aboutie en 2026 pour construire ce type de plateforme.

## Points clés

- Les logiciels actuels servent le "gros" de la courbe de demande ; les LLM permettent de combler la longue traîne des besoins individuels via du code généré à la demande (ex. : Pi, qualifié de logiciel « LLM-native »).
- L'auteur identifie plusieurs terrains d'application concrets : agents IA personnalisables, plateformes internes d'entreprise, outils de support client, plateformes d'observabilité.
- Rendre une application extensible pose des problèmes de sécurité majeurs (fuite de identifiants, déni de service, attaques Spectre, minage de cryptomonnaie) que le modèle de plugin « à la Obsidian » ne résout pas pour des données sensibles.
- Salesforce, dès 2007, a prouvé la viabilité d'une plateforme multi-tenant programmable (langage Apex) ; l'auteur en tire les propriétés techniques requises aujourd'hui : coût quasi nul à l'exécution, démarrage à froid très rapide, contrôle fin des limites, isolation forte, et actions encadrées par des « capabilities » plutôt que par des clés d'API larges.
- Plusieurs familles de technologies peuvent servir de socle : interpréteurs embarqués, isolats V8, microVM (Firecracker, libkrun...), WASM/WASI — toutes combinables entre elles.
- Les Dynamic Workers de Cloudflare sont présentés comme la brique la plus complète actuellement disponible, car ils intègrent nativement observabilité (OpenTelemetry), stockage multi-tenant, exécution durable, contrôle de version et accès à des LLM hébergés.

## Analyse approfondie

**Le logiciel devient « mou »**

L'auteur part d'un constat simple : les équipes produit n'ont ni le temps ni l'intérêt économique à couvrir tous les besoins possibles de leurs utilisateurs, sous peine de rendre l'interface illisible pour tout le monde. Les LLM changent la donne car ils permettent de produire, à la demande, du logiciel taillé pour un seul usager — ce que Morrell appelle le « Software for One ». Il cite Pete Koomen (Y Combinator) et son concept de « Small Software », et prend l'exemple de l'outil Pi comme prototype de ce qu'il nomme le « logiciel LLM-native » : un noyau robuste, mais que l'on peut étendre simplement en formulant une demande en langage naturel, les extensions créées pouvant ensuite être partagées avec d'autres utilisateurs. Pour lui, cette capacité — demander du code et l'obtenir instantanément — est une nouveauté radicale qui, pour l'instant, ne profite qu'à des outils « locaux » à forte barrière technique (agents IA, IDE, mods de jeux vidéo, extensions Blender/CAO). Son hypothèse centrale est que le web, « le système de distribution logiciel le plus réussi au monde », ne doit pas être laissé en dehors de ce mouvement : les LLM abaissent le coût de création des extensions, et les nouvelles primitives de sandboxing en abaissent le coût de déploiement et de sécurisation. Il précise travailler chez Cloudflare et avoir été influencé par les écrits de Kenton Varda, ce qui l'amènera plus loin à défendre les Dynamic Workers.

**Ce que cela pourrait donner concrètement**

Morrell décrit le mécanisme recherché : au lieu de webhooks lourds à opérer, il voudrait pouvoir brancher sa propre logique directement sur les événements d'une application (« quand j'ajoute ce tag, exécute ma fonction », « fais cette action chaque jour »), sans même avoir à coder lui-même — un assistant générerait le code et le connecterait aux bons points d'extension. Il illustre avec des exemples personnels : faire envoyer automatiquement vers sa liseuse tout article mis en favori de plus de 4000 mots, faire surveiller chaque semaine les nouvelles publications arXiv de sa spécialité et les résumer, ou corriger le mauvais rendu d'un site particulier dans son agrégateur de flux.

Il détaille ensuite quatre domaines où cette approche serait précieuse :

- *Agents IA* : des outils comme Pi, DeepSeek ou OpenCode permettent déjà de générer de petites extensions TypeScript branchées sur des hooks stables (outils, commandes, événements, interface), sans alourdir le cœur de l'outil. Mais leur public reste restreint : il faut être à l'aise pour exécuter du code non audité sur sa machine, ce qui exclut la plupart des métiers non techniques (comptables, médecins, avocats...).
- *Plateforme interne d'entreprise* : de nombreuses sociétés laissent déjà leurs employés « vibe-coder » de petits outils internes, mais cela crée une dette de maintenance et des risques de conformité majeurs (accès aux données, rotation des jetons, fuites vers des tiers, RGPD). L'auteur imagine une plateforme où le code tourne sans jetons exposés, avec un accès aux données entièrement géré par une équipe plateforme — ce qui, note-t-il, correspond en substance à « Cloudflare OS ».
- *Plateforme de support client* : pouvoir créer ses propres vues agrégeant les données pertinentes pour chaque ticket, déclencher des agents d'investigation automatique, ajouter des boutons d'action courants, et partager ces extensions avec son équipe.
- *Plateforme d'observabilité* : la plupart des outils convergent vers les mêmes briques (recherche de logs, vue en cascade des traces, dashboards de métriques). Mais les systèmes modernes, de plus en plus stateful et pilotés par des agents non déterministes, demanderaient des visualisations personnalisées, des transformations de données à l'ingestion, des scripts déclenchés par des alarmes, ou des liens automatiques vers des identifiants de ressources internes.

**Les obstacles : la sécurité d'abord**

L'auteur reconnaît que rendre une application web extensible est bien plus difficile qu'il ne l'a laissé entendre. Il prend l'exemple d'Obsidian, excellent modèle d'extensibilité pour un outil de notes, mais dont le modèle de confiance (il faut croire chaque plugin installé, la revue humaine et la vérification des auteurs faisant office de garde-fou) ne tient plus face à des données sensibles (dossiers clients, transactions, messages privés). Il liste les risques inhérents à l'exécution de code arbitraire : plantages ou boucles infinies qui ne doivent jamais affecter le service, fuite de clés vers des tiers, exfiltration de données sensibles, abus en déni de service (subi ou provoqué), attaques de type Spectre, minage de cryptomonnaie sur l'infrastructure hôte, etc.

**Salesforce : la preuve que c'est possible**

Morrell rappelle que Salesforce résout ce problème à grande échelle depuis 2007 (avant même AWS S3/EC2), via son propre langage, Apex, exécuté en multi-tenant. Il montre, par des exemples comparés (un endpoint REST personnalisé en Apex face à son équivalent en Cloudflare Worker ; une tâche planifiée Apex face à un `scheduled` Worker), que la logique est la même : exposer une route personnalisée ou exécuter du code sur un cron sans jamais avoir à gérer soi-même un serveur, l'authentification, le routage ou l'isolation entre clients. Salesforce a dû, à l'époque, construire de zéro un compilateur, un système de types, un runtime, une bibliothèque standard, un débogueur et tout un écosystème de formation — coût justifié par la valeur business de la personnalisation. L'auteur estime qu'on peut s'inspirer de cette réussite sans la copier, car 2026 offre beaucoup plus d'options techniques.

**Les propriétés requises d'une nouvelle primitive**

Pour bâtir ce type de système aujourd'hui, Morrell identifie cinq exigences :

1. *Un coût quasi nul à l'exécution* : impossible de dédier un conteneur par utilisateur à l'échelle de milliers ou millions d'usagers ; il faut viser un coût proche de zéro au repos et des fractions de centime par exécution, en tenant compte du coût de compilation, de stockage des artefacts et de collecte des logs.
2. *Un démarrage à froid très rapide* : si le code utilisateur est sur le chemin critique d'une requête, un cold start de l'ordre de la milliseconde est nécessaire ; les extensions purement événementielles ou planifiées peuvent tolérer plus de latence.
3. *Un contrôle fin des limites* : il faut pouvoir plafonner CPU, mémoire, nombre et taille des requêtes réseau, volume de logs, etc. Il illustre avec une anecdote d'un ingénieur Heroku : un tutoriel populaire faisait déployer une boucle infinie `while True: print("hello world!")`, générant des millions de lignes de logs par seconde sans aucune limite naturelle.
4. *Une frontière d'isolation solide*, à la fois contre les pannes (un crash ou une boucle infinie d'un utilisateur ne doit affecter personne d'autre) et contre les attaques malveillantes, y compris les attaques par exécution spéculative comme Spectre.
5. *La capacité d'agir, mais en sécurité* : un code qui ne peut rien faire est inutile. L'auteur détaille la tension entre les approches : exposer une clé API brute (dangereux, risque de fuite ou de détournement en DoS), passer par un proxy avec jeton opaque (meilleur, mais la logique de filtrage devient vite complexe et difficile à sécuriser exhaustivement, comme le montre son exemple détaillé de proxy filtrant uniquement la lecture d'un email précis), ou enfin adopter le modèle des **capacités** (« capabilities ») : ne transmettre au code non fiable qu'une référence vers une fonction précise et déjà autorisée (par exemple une fonction qui ne peut récupérer qu'un email précis déjà approuvé), plutôt qu'un accès large. Sans accès ambiant aux entrées/sorties, le code ne peut agir que via les références qui lui ont été explicitement passées — ce qui supprime presque tout risque de fuite de données et simplifie énormément le raisonnement sur la sécurité. L'auteur note aussi qu'un modèle de capacités, défini via des types TypeScript, est bien plus efficace à générer pour un LLM qu'une documentation OpenAPI complète — un peu comme IFTTT, qui n'expose jamais une clé Twitter brute mais une fonction `twitter.post_new_tweet()`.

**Quelles technologies choisir ?**

Morrell relève que ces exigences sont exactement celles d'une plateforme d'exécution d'agents IA — ce n'est pas un hasard, le problème sous-jacent (exécuter du code pour un utilisateur non fiable) est identique. Il passe en revue plusieurs familles de solutions, non exclusives entre elles :

- *Interpréteurs embarqués* (Lua, QuickJS, ou langage maison) : l'approche historique de Salesforce, toujours valable aujourd'hui.
- *Isolats V8* : aboutissement naturel de l'approche interpréteur (bytecode, JIT...), en s'appuyant sur les investissements massifs de Google dans le moteur V8. Cloudflare Workers en est l'exemple le plus connu, mais il cite aussi `celld`, `isolated-vm` (Node) et `secure-exec` (Rivet).
- *MicroVM* : des VM allégées au strict minimum, démarrant en moins d'une seconde, offrant un environnement POSIX complet capable d'exécuter des binaires avec un accès étendu au CPU/RAM, moyennant un peu plus de surcharge que les isolats. L'écosystème est très actif : Firecracker, `libkrun`, AWS Lambda MicroVMs, `@deno/sandbox`, smolvm, Tensorlake, Daytona, etc. Même si l'on choisit une autre primitive d'isolation, les microVM restent utiles pour la compilation/le test des extensions.
- *WASM + WASI* : WebAssembly démarre sans aucune capacité native (pas de requêtes HTTP, pas de variables d'environnement par défaut), ce qui en fait un candidat intéressant pour la sécurité ; WASI définit l'interface standard par laquelle l'hôte accorde des capacités au code WASM non fiable. Cette approche permet d'accueillir n'importe quel langage compilable en WASM, au prix d'une chaîne d'outils plus complexe. WASM peut lui-même tourner dans un isolat V8 ou une microVM. Quelle que soit la primitive choisie, l'auteur recommande d'envisager un protocole de capacités de type Object Capability (par ex. Cap'n Web) plutôt qu'un simple proxy.

**Le cas des Dynamic Workers de Cloudflare**

L'auteur présente les Dynamic Workers de Cloudflare comme répondant à l'ensemble des critères énoncés, et comme le framework le plus proche d'une solution prête à l'emploi en 2026 pour construire une application web extensible — bien au-delà du seul cas d'usage « code mode »/agents mis en avant dans leur communication. Il souligne plusieurs briques que l'on devrait sinon construire soi-même :

- *Observabilité* : traçage OpenTelemetry natif dans le runtime, avec un contrôle fin sur la télémétrie émise — un sujet qu'il dit suivre de près dans son métier.
- *Stockage multi-tenant* : chaque utilisateur peut disposer de sa propre base SQLite via les « Durable Object facets », ou de son propre bucket R2.
- *Exécution durable* : à l'image de Temporal, les Dynamic Workflows permettent à une extension d'agir sur des minutes ou des jours, avec retries et backoff gérés automatiquement.
- *Contrôle de version* : possibilité d'intégrer un système de versionnement des extensions sans dépendre de GitHub.
- *LLM hébergés* : via Workers AI, les utilisateurs peuvent appeler un LLM depuis leurs propres extensions (avec des budgets de tokens et limites de débit adaptés), en plus de pouvoir utiliser un LLM pour rédiger ces extensions.
- *Outillage JavaScript auto-hébergé* : comme une bonne partie de l'outillage JS (ex. le transpileur Sucrase) est lui-même écrit en JavaScript, la compilation/test du code utilisateur peut se faire sans conteneur ni VM séparée.

**Démonstration et conclusion**

Morrell évoque avoir transformé son propre blog statique en une mini-plateforme de « vibe coding », sous la forme d'un scraper personnalisable exécuté sur Cloudflare Workers, avec un prompt LLM intégré pour écrire sa propre extension (détails renvoyés à un guide séparé, pour ne pas alourdir cet article). Il conclut sur un ton plus personnel : après presque dix ans passés sur des plateformes, il insiste sur le fait que « transformer son application en plateforme » est un exercice difficile — conception, exploitation, debug — mais aussi profondément gratifiant, tant pour le créateur que pour les utilisateurs, dont la créativité dépasse souvent ce qu'on avait imaginé possible. Il cite en annexe ses influences : les écrits de Kenton Varda, Cloudflare OS, le concept de « Malleable Software » d'Ink & Switch, et l'essai d'Andy Matuschak sur les « deux tyrannies accidentelles » des applications et de la programmation. Il ajoute en note de bas de page qu'un petit nombre d'utilisateurs créera toujours la majorité des extensions d'un écosystème donné, qu'il faudra aussi penser à isoler le code personnalisé côté client (sujet qu'il réserve pour un futur article), et qu'il a volontairement choisi de ne pas exposer d'usage gratuit de LLM au public sur sa démo pour des raisons budgétaires.

## Pourquoi ça compte

Ce texte éclaire une tendance de fond pour la veille IA/Software : à mesure que les LLM abaissent le coût de génération de code, le vrai verrou technique se déplace vers les primitives de sandboxing et les modèles de capacités permettant d'exécuter ce code en sécurité pour des tiers non fiables — un sujet stratégique pour toute entreprise envisageant d'ouvrir ses produits à l'extensibilité pilotée par IA.
