---
title: "baby steps"
date: 2026-12-26
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fsmallcultfollowing.com%2Fbabysteps%2Fblog%2F2026%2F12%2F24%2Fruntime-safety%2F%3Futm_source=tldrnewsletter/1/010001a2acf30865-73cb6ac5-2dc4-426b-8a0c-28c83d8e3b00-000000/yB2e6rSc67HrqmzAKMQGhDwycgn6x0jRC57bAONA-s8=452"
canonical_url: "https://smallcultfollowing.com/babysteps/blog/2026/12/24/runtime-safety/"
authors: ["Niko Matsakis"]
keywords: ["Rust", "vérification formelle", "Verus", "contrats de fonctions", "panic freedom", "agents IA"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-26"]
---

## Résumé
Le billet du blog « baby steps », daté du 24 décembre 2026, propose de faire de la « sûreté d'exécution prouvée » la nouvelle norme de Rust : prouver que le code `unsafe` est correct et que le code sûr ne peut pas paniquer (dépassements d'entiers, indices hors bornes, assertions qui échouent). Il montre avec l'outil Verus qu'une bonne partie de cet objectif est déjà atteignable grâce à des contrats ajoutés au code. Reste à intégrer ces preuves à Rust, soit en adoptant un outil officiel, soit en ouvrant le compilateur à plusieurs prouveurs. L'auteur ne tranche pas entre ces deux voies.

## Points clés
- La sûreté mémoire actuelle laisse deux angles morts : la correction du code `unsafe` est supposée par le compilateur, et un programme peut paniquer tout en restant sûr en mémoire.
- L'objectif est que les bibliothèques très utilisées, à commencer par la bibliothèque standard puis Tokio ou regex, soient prouvées et revérifiées en CI à chaque pull request.
- Verus vérifie une fonction à la fois, ce qui impose d'enrichir les signatures (`requires`, `ensures`, invariants de type, prédicats `spec`).
- Verus dépend d'internes du compilateur et exige une chaîne d'outils figée, mais uniquement pour la vérification.
- Des chantiers sont jugés utiles quelle que soit l'option retenue : pattern types, fonctions `spec`, système d'effets, et accès moins fragile des outils à l'état du compilateur.

## Analyse approfondie

### Ce que la preuve ajoute à la sûreté mémoire
Rust garantit la sûreté mémoire sans ramasse-miettes, mais cette garantie repose sur un pari : tout bloc `unsafe` enveloppé dans une API sûre ne doit jamais permettre un comportement indéfini. Aujourd'hui, ce sont surtout des relecteurs humains qui le vérifient. Par ailleurs, un `unwrap` sur une erreur ne corrompt rien, mais arrête le traitement. Le billet rappelle à ce propos la panne de Cloudflare causée par un tel appel.

Les paniques sont présentées comme un compromis d'ergonomie : les empêcher statiquement demandait une machinerie jugée trop lourde à ajouter à côté du borrow checker. Deux choses auraient changé. Les agents IA peuvent faire le gros du travail de preuve, et ces mêmes agents, côté attaquant, rendent les failles plus dangereuses.

### La mécanique des contrats
L'exemple central est un thermomètre. Une fonction calcule `100 - reading`, où `reading` vient d'une autre fonction. Rien dans la signature Rust n'interdit que la lecture vaille 101, auquel cas la soustraction non signée panique ou reboucle selon la configuration.

La vérification est modulaire : le prouveur examine un corps de fonction à la fois et ne connaît des fonctions appelées que leur signature. C'est ce qui lui permet de passer à l'échelle, mais la signature doit alors en dire davantage. Une clause `requires` fixe ce que l'appelant doit établir, une clause `ensures` ce que la fonction promet en retour. Si l'on retire `ensures reading <= 100`, Verus signale un dépassement possible sur la soustraction.

La borne peut aussi vivre dans le type. Un `Temperature(u32)` doté d'un invariant n'est construit que par une fonction qui renvoie `None` au-delà de 100. Les pattern types, encore à l'état de proposition, permettraient une écriture du genre « un `u32` compris entre 0 et 100 ». Enfin, des fonctions `spec`, purement mathématiques et sans coût à l'exécution, donnent un nom aux prédicats réutilisés.

### Une nuance que les exemples font apparaître
Les deux techniques ne protègent pas de la même façon, et c'est une déduction que le billet ne développe pas. L'auteur souhaite que les utilisateurs qui ne vérifient rien puissent ignorer les contrats. Or un `requires` ignoré n'arrête personne : un appelant non vérifié peut passer 150 au thermomètre, et la soustraction échoue malgré la preuve. L'invariant de type, lui, repose sur un contrôle réel à la construction et protège aussi le Rust ordinaire. Une bibliothèque publique « prouvée » ne le serait donc que pour des appelants qui respectent ses préconditions.

La même réserve pèse sur l'optimisation envisagée, qui consiste à supprimer les contrôles de bornes et de dépassement devenus prouvablement inutiles. Le billet la conditionne à un utilisateur qui vérifie avec Verus à chaque étape. Sans cette condition, une panique pourrait devenir un comportement indéfini.

### Ce qui est démontré et ce qui ne l'est pas
Le texte relève de la prise de position argumentée, illustrée par des extraits de code. Ces extraits montrent que les mécanismes existent, pas qu'ils tiennent sur une grande bibliothèque. Aucun chiffre n'est donné sur le volume d'annotations, le temps de vérification ou le coût en agents. De plus, les contrats que `vstd` fournit pour la bibliothèque standard sont crus sur parole, comme dans le cas de `slice::split_at`. L'auteur veut les rapprocher des implémentations pour les vérifier, dans la lignée du projet verify-rust-std.

L'affirmation que les agents font le travail lourd est la plus fragile, faute d'être étayée ici. Des éléments extérieurs vont dans les deux sens. Le 24 octobre, [Anthropic et Theorem rapportaient des preuves d'absence de crash sur 239 points d'entrée de 123 bibliothèques](https://allienne.fr/le-veilleur/fiches/2026-10-24-llms-are-making-formal-software-verification-feasible-at-a-much-larger-scale/), au niveau du binaire RISC-V et non par contrats dans le source. À l'inverse, le 14 septembre, [une expérience sur une implémentation Rust de Zstd observait des agents produisant avec Verus des preuves triviales](https://allienne.fr/le-veilleur/fiches/2026-09-14-how-well-do-agents-use-test-verification-techniques/) quand on se contentait de leur nommer la technique. Une preuve acceptée par l'outil ne dit donc pas, à elle seule, que la propriété prouvée est utile.

La qualité des spécifications compte autant. Le 25 décembre, [une critique des preuves Lean publiées par Anthropic pointait des spécifications incomplètes et des hypothèses très fortes](https://allienne.fr/le-veilleur/fiches/2026-12-25-making-sense-of-anthropic-s-crypto-dump-symbolic-software/). Le contexte est la cryptographie, mais le risque se transpose : un `requires` trop restrictif rend une preuve facile en reportant le problème sur l'appelant.

### Choisir un outil ou une plateforme
Embarquer Verus ou Anneal avec rustc serait le plus simple, mais figerait un choix alors que les méthodes formelles risquent d'évoluer vite. Laisser chacun apporter son prouveur préserve la diversité, mais les annotations diffèrent d'un outil à l'autre. Un contrat prouvé avec l'un n'est pas forcément exploitable par un appelant qui en utilise un autre. Comme les contrats de la bibliothèque standard servent à tout le monde, cette question d'interopérabilité paraît la plus structurante.

Pour une équipe qui écrit du Rust, rien n'impose de décision immédiate. Il est toutefois possible d'expérimenter Verus sur un module critique (analyse d'entrées, calculs d'indices), avec une chaîne figée en CI et sans contraindre les consommateurs de la bibliothèque. Il faut alors relire les contrats avec le même soin que le code, et conserver des contrôles à l'exécution aux frontières exposées à du code ou à des données non vérifiés.

## Pourquoi ça compte
Le billet laisse entrevoir une évolution possible de Rust, de la sûreté mémoire vers l'absence prouvée de paniques, portée par l'idée que les agents rendent la preuve abordable. Les contrats, les pattern types et le choix entre outil officiel et plateforme ouverte sont les points à suivre.
