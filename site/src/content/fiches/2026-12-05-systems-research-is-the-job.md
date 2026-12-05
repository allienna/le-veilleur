---
title: "Systems research is the job"
date: 2026-12-05
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Frakyll.org%2Fsystems-research%2F%3Futm_source=tldrnewsletter/1/010001a240d2f556-8497a69f-0361-4412-be13-dd823d8bc4d1-000000/veIukkGj5wbUc3wvI6ZOU6t_Nr8_vw-aomSLEWBAg5A=452"
keywords: ["recherche systèmes", "prototypage", "ingénierie logicielle", "infrastructure", "exploration technique"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-05"]
---

## Résumé

L'auteur défend la recherche en systèmes comme discipline à part entière, où l'on construit des prototypes jetables pour découvrir la forme réelle d'un problème plutôt que pour livrer un produit fini à une date fixée à l'avance. Il la compare aux débuts de l'informatique, une époque où tout restait à inventer et où exploration et construction ne formaient qu'une seule démarche. Il observe qu'aujourd'hui, avec la recomposition rapide de la pile logicielle, cette approche redevient pertinente, alors même qu'une grande partie de l'industrie continue d'appliquer à des projets encore immatures des pratiques pensées pour des systèmes déjà stabilisés. Il conclut en affirmant vouloir poursuivre ce type de travail exploratoire toute sa carrière.

## Points clés

- La recherche systèmes se distingue de l'ingénierie classique : son but est la compréhension, pas un livrable attendu à une date donnée.
- Les prototypes jetables — mis sous charge réelle, qu'on peut casser et mesurer — sont l'artefact principal de ce travail, pas les démos.
- « Se tromper vite » est présenté comme une forme de progrès : une conception qui échoue en une semaine épargne une année de travail inutile.
- La largeur de vue (toucher au kernel, au réseau, au stockage, à l'API, à l'utilisateur) est nécessaire car les problèmes intéressants se situent aux frontières entre ces couches.
- Le bouleversement actuel de la pile logicielle recréerait les conditions des débuts de la tech, où les blocs de construction établis ne suffisent plus à raisonner par premiers principes.
- L'auteur pointe un décalage actuel : trop d'efforts consacrés à des pratiques de systèmes matures sur des projets qui ne sont pas encore aboutis.

## Analyse approfondie

### On a l'impression de revivre les débuts, mais dans une phase différente

Certains des ingénieurs les plus brillants que j'admire ont passé des années dans cet espace entre l'ingénierie système et la recherche académique. Ils construisent de vrais systèmes, mais pas selon une date de lancement ou une forme décidée à l'avance par quelqu'un d'autre. Ils explorent, mais ne s'arrêtent pas à la publication d'un article. Ce qu'ils produisent, c'est de la compréhension, et les systèmes sont le moyen d'y arriver.

Cela me rappelle les débuts de la tech, quand tout restait à construire. Il n'existait rien sur quoi s'appuyer, aucun artefact préalable dont on pouvait tirer des leçons. Si vous vouliez une base de données distribuée, un ordonnanceur (scheduler), ou un système de traçage, vous en construisiez un. Et en le construisant, vous découvriez quel était réellement le problème.

À l'époque, explorer et construire n'étaient pas des phases séparées. On n'écrivait pas un document de conception (design doc), ne le faisait pas approuver, puis ne l'implémentait pas ensuite. On écrivait une première version, on la lançait, on la regardait s'effondrer, et on apprenait quelque chose qu'on n'aurait jamais pu apprendre sur un tableau blanc. Le système était l'expérience.

Au fil des années, une grande partie de ce travail s'est sédimentée en infrastructure. Les problèmes ont reçu des noms, les solutions se sont standardisées, et le travail est passé de la découverte de ce qu'il fallait construire à l'exploitation et au raffinement de ce qui existait déjà. C'est une bonne chose. C'est à cela que ressemble la maturité. Mais cela a aussi rendu le travail exploratoire sur les systèmes plus rare, et ceux qui le pratiquaient encore ont dû justifier qu'il ne s'agissait pas simplement d'« ingénierie sans feuille de route ».

En regardant ce que nous avons construit récemment, je vois dix fois plus d'efforts consacrés à des activités qui n'ont de sens que pour des systèmes matures, alors que le projet lui-même n'est même pas terminé.

### Le rythme est différent

Le travail sur les systèmes façon recherche tourne sur une horloge différente. Il s'organise autour de questions : on ne sait pas encore quelle est la bonne forme, et le moyen le plus rapide de le découvrir est de construire quelque chose d'assez petit pour être jetable et d'assez réel pour être honnête.

Cela change beaucoup de choses :

- **Les prototypes sont l'artefact principal.** Pas des démos, mais des systèmes fonctionnels sur lesquels on peut mettre de la charge, qu'on peut casser et mesurer.
- **Se tromper, c'est progresser.** La majeure partie de la valeur vient du fait d'écarter rapidement des pistes. Une conception qui s'effondre en une semaine vous a fait gagner une année.
- **La largeur de vue peut être un outil essentiel.** On finit par toucher au kernel, au réseau, à la couche de stockage, à l'API et à l'utilisateur, car les problèmes intéressants se situent aux frontières entre ces éléments.

### Pourquoi maintenant

Nous sommes de retour dans une période où tout doit être reconstruit. La forme du logiciel change plus vite que notre infrastructure ne peut suivre. Les contraintes autour desquelles nos systèmes ont été conçus évoluent, et les frontières que nous avions tracées entre les systèmes ne tiennent plus.

Quand les contraintes évoluent ainsi, les briques existantes cessent de s'assembler proprement, et on ne peut plus raisonner jusqu'à la réponse par les seuls premiers principes. Il faut construire des couches pour découvrir comment le système va converger. C'est exactement le mode de fonctionnement que la recherche en systèmes a toujours adopté.

En ce moment, la pile technologique dans son ensemble ressemble à un chantier chaotique. Tout le monde enveloppe (wrap) tout le monde, et chaque couche prétend être celle qui pilote l'ensemble. Les équipes qui s'en sortent bien sont celles à l'aise avec le fait de ne pas connaître la réponse. C'est un peu comme revenir au point de départ, sauf que cette fois nous en savons beaucoup plus, et les outils nous permettent de construire et de jeter des systèmes bien plus vite qu'auparavant. C'est la partie que je trouve la plus excitante.

### Qu'ai-je envie de faire ?

Honnêtement, ça. La recherche en systèmes est ce qui m'a le plus comblée. Il y a une joie particulière à partir d'une question vague, à construire quelque chose pour la sonder, et à regarder le problème révéler sa forme réelle. Faire cela signifie accepter un taux d'échec que la plupart des travaux d'ingénierie ne toléreraient jamais. On a la chance de se tromper de façon intéressante chaque semaine. On a la chance de garder toute la pile en tête et de trouver l'unique endroit où tout se connecte.

Je ferais n'importe quoi pour continuer à faire ce travail jusqu'à la fin de ma vie.

## Pourquoi ça compte

Ce texte invite à distinguer explicitement exploration et exécution dans les projets logiciels actuels, à l'heure où l'IA et de nouvelles contraintes rebattent les cartes de toute la pile technique ; c'est une grille de lecture utile pour toute équipe tech qui doit choisir entre processus mature et prototypage rapide.
