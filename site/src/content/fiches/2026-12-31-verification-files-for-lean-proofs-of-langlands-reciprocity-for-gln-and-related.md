---
title: "Verification files for Lean proofs of Langlands reciprocity for GLn and related results"
date: 2026-12-31
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fmath.mit.edu%2F~drew%2Fgln%2F%3Futm_source=tldrai/1/010001a2c75137d2-13613cd9-ca82-4a2b-8f6c-41a732318bcb-000000/8o49UKuYIw2-zb_HMbdvq0uBw6tixAFMU9CMianQFAU=452"
canonical_url: "https://math.mit.edu/~drew/gln/"
authors: ["Andrew V. Sutherland"]
keywords: ["Lean", "vérification formelle", "programme de Langlands", "noyau de preuve", "reproductibilité", "preuves mathématiques"]
theme: "Tech"
tone: "research"
used_in: ["2026-12-31"]
---

## Résumé
Andrew V. Sutherland (MIT) publie les fichiers permettant de revérifier une bibliothèque Lean de 18 millions de lignes présentée comme démontrant la réciprocité de Langlands pour GLn et des résultats liés. Sur 8 contrôles menés sur une machine isolée, 6 réussissent et 2 ne rendent aucun verdict, l'export étant trop gros pour le vérificateur con-ron, et aucun ne rejette les preuves. La page précise que ces contrôles ne disent pas si les énoncés vérifiés signifient ce que leurs noms suggèrent.

## Points clés
- Le fichier de référence désigne 3 858 théorèmes, dont 29 résultats principaux, et n'autorise que les axiomes `propext`, `Classical.choice` et `Quot.sound`.
- L'export publié pèse 99,7 Go non compressé (12,2 Go compressé) et contient 2 314 919 déclarations, dépendances Mathlib et Lean comprises.
- La construction et la vérification ont eu lieu sur deux machines distinctes, réseau coupé, la seconde ne recevant jamais les sources de la bibliothèque.
- Le contrôle principal, `comparator`, n'a abouti qu'après un réglage de l'allocateur mémoire, en 18 h 30.
- con-ron a accepté les premiers 72 % des déclarations mais n'a pas examiné le reste.

## Analyse approfondie
### Vérifier sans faire confiance à ce qui a produit la preuve
L'objet le plus singulier de cette page n'est pas un article de mathématiques mais un fichier de 1,7 milliard de lignes. Lean est un assistant de preuve : l'utilisateur, ou un programme, écrit des démonstrations à l'aide de tactiques, qui fabriquent des termes formels. Un noyau, programme bien plus restreint, relit ensuite ces termes un à un. L'« export » met à plat toutes les déclarations dont dépendent les théorèmes, jusqu'à la bibliothèque de base de Lean, dans un format texte que plusieurs noyaux savent lire.

La conséquence est posée nettement : cet export est une donnée non fiable, et la façon dont il a été fabriqué n'importe pas. Il suffit qu'un noyau revérifie tout, et qu'un second outil, `comparator`, confirme que chaque théorème a exactement l'énoncé attendu et n'utilise aucun axiome supplémentaire. L'énoncé attendu vient d'un fichier séparé, `Challenge.lean`, qui contient les théorèmes sans leur démonstration et que la machine de contrôle compile elle-même, avec Mathlib reconstruit depuis les sources.

Le protocole pousse cette logique loin. La machine de construction est détruite à 18 h 58, celle de contrôle créée à 18 h 59 dans une autre zone AWS. Les outils de vérification sont pris dans une version de Lean plus récente (4.36) que celle des preuves (4.34.1), pour éviter de charger les fichiers compilés de la bibliothèque, ce qui reviendrait à exécuter son code sur la machine qui la juge.

La même logique couvre deux entorses signalées à la construction. Cinq lignes qui bloquaient la compilation ont été supprimées, sans toucher aux déclarations selon la page. L'arrêt sur « panic » a aussi été désactivé, car une tactique interne de Lean en produisait 942 dans quatre modules. L'argument tient : une tactique défaillante ne peut pas faire passer une preuve fausse, puisque le résultat est relu par les noyaux.

### Le décompte des succès demande à être lu de près
La formule « 6 contrôles sur 8 » mérite une précision, tirée du tableau : l'un des huit est la simple génération de l'export de référence, qui ne vérifie aucune preuve. Restent cinq réussites substantielles : `comparator` avec le noyau par défaut de Lean, con-leche en mode comparaison, con-leche seul, Lean « paranoid » et nanoda. La diversité des vérificateurs compte, car un même défaut a moins de chances de se retrouver dans plusieurs implémentations. La page ne détaille toutefois pas à quel point ces noyaux sont indépendants les uns des autres.

Les difficultés rencontrées sont surtout des questions de taille. Avec ses réglages par défaut, le noyau de Lean tournait encore après 42 heures, occupant environ 110 Go de mémoire. Une variable d'environnement, qui fait collecter moins souvent la mémoire libérée, a permis d'aboutir en 18 h 30. Comme `comparator` vide l'environnement de son bac à sable, il a fallu remplacer l'outil d'isolation `bwrap` par un script de quatre lignes qui y réinjecte la variable. Toute la confiance dans ce résultat suppose que ce script ne change rien d'autre ; il est publié, avec la tentative ratée qui l'a précédé.

con-ron, lui, sature sa capacité interne en expressions vers 1,2 milliard de lignes. Des essais sur des préfixes de l'export montrent qu'il accepte 1 662 498 déclarations, mais il n'a ni vu le reste ni comparé les théorèmes à la référence. Par ailleurs, les versions de con-leche et con-ron livrées avec Lean 4.36 refusaient de se prononcer, faute de gérer un type inductif utilisé dans les preuves. Ces abstentions ne sont pas des rejets, et la page les distingue correctement. Elles montrent néanmoins qu'à cette échelle, l'écosystème des vérificateurs indépendants atteint ses limites.

### La question ouverte tient dans 37 779 lignes de définitions
Un noyau certifie qu'une preuve établit un énoncé, pas que cet énoncé est le bon. Or le fichier de référence définit sur Mathlib tout le vocabulaire de ses théorèmes, en 37 779 lignes. Les 29 résultats principaux sont des conjonctions, jusqu'à 62 clauses, de propositions elles-mêmes définies dans ce fichier.

Les noms sont spectaculaires : `grandRiemann`, `ramanujan_selberg`, `section_conjecture_theorem`. Plusieurs évoquent des conjectures réputées ouvertes et majeures. La déduction qui s'impose est qu'une définition subtilement trop faible ou trop particulière suffirait à rendre un théorème exact mais bien moins fort que son titre, sans qu'aucun des contrôles ne le détecte. Le risque n'est pas théorique : le 25 décembre, [une critique de notes d'Anthropic formalisées en Lean](https://allienne.fr/le-veilleur/fiches/2026-12-25-making-sense-of-anthropic-s-crypto-dump-symbolic-software/) relevait des preuves dont les hypothèses, modèles ou bornes restaient loin de ce que les titres promettaient. La page de Sutherland n'affirme rien sur la fidélité des énoncés et le dit explicitement. La relecture mathématique des définitions reste donc entièrement à faire.

Pour ce qu'elle prétend établir, la démonstration est solide : des mesures, avec empreintes cryptographiques, scripts, journaux et chronologies des machines, et des échecs exposés autant que les succès. La reproduction reste coûteuse, avec 70 à 135 Go de mémoire selon le noyau, mais ne demande pas de reconstruire la bibliothèque. Le schéma dépasse les mathématiques : séparer le producteur du juge, traiter l'artefact comme non fiable et écrire la spécification à part permet d'accepter un travail qu'aucun humain ne relira ligne à ligne. L'effort de relecture se déplace alors vers la spécification, qui peut elle-même être très volumineuse.

## Pourquoi ça compte
Cette page offre un protocole détaillé et public pour auditer des preuves formelles gigantesques, et en montre les limites concrètes d'outillage. Elle rappelle surtout qu'un « vérifié en Lean » ne vaut que ce que valent les définitions des énoncés.
