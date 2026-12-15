---
title: "More Software Factories Won't Fix the Real Bottleneck - Martinelli"
date: 2026-12-15
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fmartinelli.ch%2Fmore-software-factories-wont-fix-the-real-bottleneck%2F%3Futm_source=tldrit/1/010001a274b6f047-385d3c8a-58ef-436b-b552-3f45cbd2b03a-000000/i3aSOqB345huTaxm4uqfmyydOzZgb-f0CzO9MFQFIMw=452"
authors: ["Martinelli"]
keywords: ["software factories", "théorie des contraintes", "exigences", "spec-driven development", "agents IA", "experts métier"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-15"]
---

## Résumé
L'auteur soutient que multiplier les « software factories » pilotées par des agents IA ne résout pas le vrai goulot d'étranglement. Ces usines supposent que les exigences sont déjà claires, alors que les définir est la partie difficile. Le code étant devenu bon marché, la contrainte s'est déplacée en amont, vers la décision de ce qu'il faut construire. Il faut donc investir dans le temps des experts métier, l'ingénierie des exigences et des spécifications légères et traçables.

## Points clés
- Presque toutes les software factories supposent à tort que les exigences sont déjà écrites, de façon claire et complète.
- Selon la théorie des contraintes de Goldratt, accélérer une étape qui n'est plus le goulot d'étranglement n'accélère pas le système. Aujourd'hui, la contrainte est de savoir quoi construire.
- Une usine alimentée par des exigences floues comble les trous par des hypothèses. Elle produit un résultat qui semble fini mais qui est faux, et la revue retombe sur les experts métier (SME), déjà la ressource la plus rare.
- Les exigences se découvrent plutôt qu'elles ne se collectent. L'implémentation bon marché sert à raccourcir la boucle de feedback, pas à livrer.
- Les agents savent poser de bonnes questions, mais les décisions métier reviennent à des personnes qui ont la connaissance du domaine et l'autorité pour trancher. Il faut investir dans le temps des SME, la business analysis, des spécifications légères et la traçabilité spécification → code → tests.

## Analyse approfondie
Tout le monde construit des software factories aujourd'hui. Des agents prennent un ticket, écrivent le code, lancent les tests et ouvrent une pull request. Certains parlent même d'usines qui fonctionnent sans aucun humain dans la boucle. L'argument est simple : plus d'agents, plus de production, des coûts plus bas.

Mais presque toutes ces usines partagent une hypothèse discrète : les exigences existent déjà. Quelqu'un a écrit, clairement et complètement, ce que le logiciel doit faire. L'usine n'a plus qu'à le transformer en code.

D'après mon expérience, cette hypothèse est fausse. Des exigences claires sont la partie difficile. Et avec l'IA, elles sont devenues le nouveau goulot d'étranglement. Investir dans davantage de software factories ne résout donc pas le problème.

### Le goulot d'étranglement s'est déplacé
La théorie des contraintes d'Eliyahu Goldratt dit qu'un système n'est jamais plus rapide que son étape la plus lente. Si l'on accélère n'importe quelle autre étape, le système entier n'en va pas plus vite. Le travail s'accumule simplement devant le goulot.

Pendant des décennies, écrire du code était lent et coûteux. C'était souvent la contrainte, et il était donc logique d'y investir : de meilleurs langages, de meilleurs frameworks, de meilleurs outils.

L'IA a changé la donne. Le code est désormais bon marché et rapide. La contrainte s'est déplacée en amont, vers la connaissance de ce qu'il faut construire : comprendre le métier, trouver les règles, régler les cas limites et prendre les décisions. Une nouvelle software factory accélère une étape qui n'est plus le goulot.

### Une usine construit plus vite la mauvaise chose
C'est pire qu'une absence d'amélioration. Une usine alimentée par des exigences vagues ne s'arrête pas. Elle comble les trous avec des hypothèses. Le résultat semble terminé, il compile, il passe ses propres tests. Et il est faux.

Quelqu'un doit le détecter. Ce quelqu'un est l'expert métier (subject matter expert, SME), la personne qui connaît le métier. La même qui est déjà le goulot d'étranglement. Plus de production signifie plus de revue, et cette revue retombe sur les personnes les plus rares du projet.

Dans les applications métier, je le constate sans cesse : les équipes ont besoin de plus de capacité d'experts métier que de capacité de développement. Sur l'un de mes projets actuels, je suis le seul développeur, et je travaille avec deux SME. Sur d'autres, les développeurs sont eux-mêmes les SME, et ils passent environ deux tiers de leur temps sur le travail de domaine plutôt que sur le code. Une software factory ne vous donne pas plus de cette capacité. Elle la consomme.

### Les exigences se découvrent, elles ne se collectent pas
Pour être juste, construire vite peut aider, si on s'en sert correctement.

Les exigences ne traînent pas quelque part en attendant d'être écrites. Elles se découvrent. Souvent, un SME ne sait ce qu'il veut qu'en voyant quelque chose de concret et en disant : « Non, pas comme ça. »

Une implémentation bon marché raccourcit considérablement cette boucle de feedback. On peut montrer un écran fonctionnel pendant la réunion même où l'on discute du cas d'usage. C'est une vraie valeur.

Mais l'objectif est différent. On construit pour apprendre quelle est l'exigence, pas pour livrer. Le résultat d'une telle session est une meilleure spécification, pas une pull request mergée. Utilisée ainsi, l'usine sert l'ingénierie des exigences au lieu de supposer qu'elle est déjà faite.

### « Mais nos agents écrivent aussi les specs »
Certains éditeurs répondront que leurs agents posent aussi les questions et rédigent les spécifications. Et les agents sont bons pour poser des questions. Ils trouvent les lacunes, les contradictions et les flux alternatifs manquants plus vite que la plupart des gens.

Mais poser une question n'est pas y répondre. Un client peut-il annuler gratuitement une réservation d'hôtel 24 heures avant l'arrivée, ou 48 ? Qui peut outrepasser une limite de crédit ? Ce sont des décisions métier. Seule une personne qui a la connaissance du domaine et l'autorité pour décider peut les prendre.

Un agent qui répond lui-même à ces questions devine. Et une supposition dans une spécification est pire qu'une lacune, car personne ne la voit.

### Où investir à la place
Si le goulot d'étranglement est de savoir quoi construire, c'est là qu'il faut investir :

- **Le temps des SME.** Libérez les personnes qui connaissent le métier. Faites du travail de domaine leur métier, et non quelque chose qu'ils font après leur vrai travail.
- **La business analysis et l'ingénierie des exigences.** Ces compétences valent plus avec l'IA, pas moins.
- **Des spécifications peu coûteuses à écrire, relire et modifier.** Des cas d'usage avec des règles métier claires, un glossaire, un modèle d'entités. Assez petits et lisibles pour qu'un SME puisse les relire en quelques minutes.
- **La traçabilité de la spécification vers le code et les tests.** Quand le code est généré, c'est la spécification que l'on maintient. Il faut pouvoir vérifier rapidement si le code correspond toujours à elle.

C'est l'idée derrière le Spec-Driven Development et l'AI Unified Process : placer la spécification au centre, et laisser l'IA faire le travail autour.

### Conclusion
Les software factories ne sont pas inutiles. Mais elles optimisent une étape qui n'est plus la contrainte. Avant d'investir dans davantage d'agents qui construisent, investissez dans les personnes et les pratiques qui décident de ce qu'il faut construire.

Une software factory sans spécification n'est qu'un moyen plus rapide de construire la mauvaise chose.

## Pourquoi ça compte
Alors que les agents de code se généralisent, ce texte rappelle que le gain de productivité réel dépend de la qualité des exigences et de la disponibilité des experts métier, pas du volume de code généré. C'est une grille de lecture utile pour évaluer les promesses des outils d'automatisation du développement et orienter les investissements vers le Spec-Driven Development.
