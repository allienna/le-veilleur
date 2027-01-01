---
title: "Break or die"
date: 2027-01-01
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Ffzakaria.com%2F2026%2F12%2F30%2Fbreak-or-die%3Futm_source=tldrnewsletter/1/010001a2cbd28134-c9f253cf-67a0-4648-abe0-c7caf724a461-000000/jlDzIOkre3ALTtRjcaIEsh3toc9A8CVjxKBYWYKgQd8=452"
canonical_url: "https://fzakaria.com/2026/12/30/break-or-die"
authors: ["Farid Zakaria"]
keywords: ["langages de programmation", "rétrocompatibilité", "Rust", "agents de code", "migration de code", "écosystème open source"]
theme: "Software"
tone: "opinion"
used_in: ["2027-01-01"]
---

## Résumé
Farid Zakaria soutient que la rétrocompatibilité n'est plus une vertu pour un langage de programmation : avec l'IA, n'importe quel langage peut reprendre les fonctionnalités des autres, et seule la volonté de changer le distinguerait encore. Il s'appuie sur Blood, nouveau langage de Kit Langton dont l'auteur se dit prêt à tout modifier, et sur les migrations vers Rust revendiquées par Shopify (depuis Ruby) et Anthropic (depuis Python). Il prédit que l'attachement de Rust à la stabilité causera sa perte. Les utilisateurs devront, selon lui, s'adapter en continu avec l'aide de l'IA et de l'automatisation.

## Points clés
- La compatibilité s'imposait quand migrer coûtait très cher : Python 3.0 est sorti en décembre 2008, et Python 2 n'a été retiré qu'en janvier 2020.
- Les migrations rapides vers Rust laisseraient penser qu'en sortir sera encore plus facile.
- Le versionnage sémantique est jugé trompeur, et suivre en permanence la dernière version serait la seule stratégie viable, pour les bibliothèques comme pour les langages.
- Les effets de réseau des écosystèmes ne protégeraient pas les langages en place, puisqu'une poignée de contributeurs construit ces écosystèmes et que l'IA les amorce plus vite.
- Huit jours après son lancement, Blood affichait 27 677 étoiles, 1 341 forks et 1 977 dépôts sous le sujet `blood-lang`.

## Analyse approfondie
### La prime au changement repose sur une migration supposée presque gratuite

L'originalité du billet est de retourner un argument de vente. Un langage promet d'ordinaire que le code écrit aujourd'hui fonctionnera demain, et Rust présente même cette stabilité comme un livrable. Zakaria y voit un handicap mortel.

Le raisonnement tient en trois temps. La compatibilité était un mal nécessaire : elle freinait l'évolution des langages, mais réécrire une base de code coûtait plus cher encore. L'IA aurait fait tomber ce coût. Enfin, si toute bonne idée peut être copiée d'un langage à l'autre, l'avantage revient à celui qui peut l'intégrer sans être retenu par ses choix passés. Blood, dont le billet cite les effets vérifiés à la compilation (grosso modo, le compilateur contrôle ce qu'une fonction a le droit de faire en plus de calculer un résultat), sert d'emblème.

Le troisième temps a une vraie force : certaines idées se greffent mal après coup, et un langage lié par ses anciennes décisions doit les contourner. En revanche, la conclusion selon laquelle la volonté de changer serait le seul facteur restant n'est pas démontrée. La maturité du compilateur, les performances, l'outillage ou la stabilité elle-même restent des critères de choix, que le billet n'écarte pas un par un.

La pièce décisive est le coût de migration. Les cas de Shopify et d'Anthropic sont invoqués sans durée, volume de code ni taux de défauts. Zakaria en déduit que quitter Rust, plus strict et explicite sur la mémoire, serait encore plus simple. L'extrapolation est fragile : un code source rigoureux aide à comprendre l'intention, mais la sûreté du portage dépend aussi des tests et de ce que vérifie le langage d'arrivée, qui dans le scénario décrit est jeune et mouvant. Le 26 octobre, [l'examen d'une réécriture de Campfire menée par DHH avec des agents](https://allienne.fr/le-veilleur/fiches/2026-10-26-i-m-sorry-but-you-still-have-to-think/) montrait que des choix implicites, sur la compatibilité ou la tolérance aux pertes de messages, changeaient le comportement sous charge, au point que la version Rust perdait jusqu'à 99 % des notifications. Porter vite ne garantit donc pas de porter à l'identique.

### S'adapter en continu suppose des agents à jour

Sur les versions, l'argument s'appuie sur la loi de Hyrum : avec assez d'utilisateurs, tout comportement observable d'un système finit par être exploité par quelqu'un, y compris ceux que personne n'avait promis. Dès lors, le numéro de version sémantique, censé signaler par son premier chiffre les ruptures de compatibilité, prédit mal ce qui cassera. Zakaria préconise de « vivre à HEAD », c'est-à-dire de suivre la dernière version du code, avec au besoin des jalons datés (CalVer) pour marquer les états aboutis.

La loi de Hyrum montre que toute modification peut casser quelque chose, pas que toutes les ruptures se valent. Changer un détail non documenté et réécrire la syntaxe n'imposent pas le même travail. La promesse que les utilisateurs suivront grâce à l'IA est posée sans mesure. Or les modèles connaissent surtout ce qui existait à leur entraînement. Le 21 novembre, [une évaluation publiée par Stripe](https://allienne.fr/le-veilleur/fiches/2026-11-21-stripe-evals-measuring-real-world-coding-agent-performance/) relevait que des agents de code employaient des paramètres d'API obsolètes : 7 % des références, ramenées à 1,3 % avec un plugin fourni par l'éditeur. Un langage qui change sans cesse devrait sans doute livrer ce type d'outillage avec chaque rupture.

Le billet ne dit pas non plus qui paie. L'auteur d'un langage gagne en liberté, tandis que chaque équipe utilisatrice hérite des migrations, des revues et des régressions, à un rythme qu'elle ne choisit pas. La durée de la transition Python 2 vers 3 illustre ce que ce transfert a pu coûter ; affirmer que les temps ont changé ne suffit pas à le faire disparaître.

Rust offre par ailleurs une voie intermédiaire que le billet n'aborde pas : les « éditions » permettent d'introduire certains changements incompatibles, adoptés paquet par paquet, tout en laissant les anciens et les nouveaux compiler ensemble. Le choix réel ne se réduit donc pas à figer ou casser.

### 27 677 étoiles ne font pas encore un écosystème

Selon Zakaria, les effets de réseau ont toujours été une illusion : la règle du 1 % veut qu'une minorité infime produise l'essentiel, ce qu'il dit avoir observé chez Amazon, Google et Meta. Même admise, cette concentration décrit qui écrit les bibliothèques, pas pourquoi elles durent. Les nombreux utilisateurs qui signalent les bogues, documentent les usages et justifient la maintenance comptent aussi.

Les chiffres de Blood mesurent une curiosité spectaculaire après huit jours. Étoiles, forks et dépôts étiquetés ne disent rien du code en production, de la qualité des bibliothèques ni de leur survie à la prochaine rupture. L'IA n'efface pas forcément l'avance des langages établis : le 24 décembre, [un plaidoyer pour les langages typés](https://allienne.fr/le-veilleur/fiches/2026-12-24-why-i-prefer-typed-languages-for-ai-coding/) relevait, chiffres de GitHub à l'appui, que le codage assisté se concentre sur cinq langages, et jugeait précieuse la forte présence de TypeScript dans les données d'entraînement.

Le billet reste une prise de position, dont l'auteur admet ignorer l'aboutissement. Pour une équipe, il pose une question utile avant d'adopter un jeune langage : ses tests et son outillage permettraient-ils d'absorber une rupture fréquente ? Pour un prototype, le pari peut être peu risqué ; pour un système à maintenir des années, le billet n'apporte pas de quoi le justifier.

## Pourquoi ça compte
La baisse du coût des réécritures par les agents rouvre l'arbitrage entre stabilité et évolution des langages et des bibliothèques. Le sujet à surveiller est la capacité réelle des équipes et de leurs agents à suivre des ruptures répétées sans régressions.
