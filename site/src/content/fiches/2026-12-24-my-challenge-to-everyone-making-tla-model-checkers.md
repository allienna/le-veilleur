---
title: "My challenge to everyone making TLA+ model checkers"
date: 2026-12-24
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fbuttondown.com%2Fhillelwayne%2Farchive%2Fmy-challenge-to-everyone-making-tla-model-checkers%2F%3Futm_source=tldrdev/1/010001a2a2d526ab-d3f41dde-24d2-4bfb-8128-228e98a574f9-000000/DZHwJ6Z54TFnjo3s9omrxXS0S3gxtIRb__BPba31JfA=452"
authors: ["Hillel Wayne"]
keywords: ["TLA+", "model checking", "vérification formelle", "TLC", "raffinement", "systèmes distribués"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-24"]
---

## Résumé
Hillel Wayne constate qu'en 2026 le nombre de model checkers TLA+ est passé de deux (TLC et Apalache) à vingt-deux, la plupart codés avec des agents IA. Ces outils revendiquent des accélérations de 100x à 4 500x. Comme ils valident leur correction par differential testing contre TLC, ils ne savent faire que ce que TLC fait déjà, en plus rapide. L'auteur les défie d'implémenter des fonctionnalités de TLA+ que TLC ne gère pas (`\EE`, `-+->`, réels et temps réel, équations « normales » étendues). Il conclut en défendant l'utilité du model checking face aux preuves complètes générées par IA.

## Points clés
- Passage de 2 à 22 model checkers TLA+ en un an, souvent « vibe-codés », avec des gains de vitesse annoncés de 100x, voire 4 500x (WarpSpec, basé GPU).
- Le differential testing contre TLC rend ces outils fiables mais les enferme dans le périmètre de TLC, qui ne gère pas tout TLA+.
- Fonctionnalité prioritaire pour l'auteur : la quantification existentielle temporelle `\EE`, qui permet un raffinement sans mapping complet et ouvre l'encapsulation, les variables auxiliaires et les monitors.
- Autres chantiers : l'opérateur `-+->`, les réels et le temps réel, des formes d'équations que TLC rejette sans raison fondamentale (`<><<A>>_v`, ordre des conjoints), ainsi que la wishlist d'Andrew Helwer.
- Le model checking reste utile même avec des preuves par agents : une preuve de Raft à 1 200 $ de tokens porte sur un modèle de 1,6 million d'états, qu'un checker rapide vérifierait en un dixième de seconde avant la preuve.

## Analyse approfondie
# Mon défi à tous ceux qui conçoivent des model checkers TLA+

## Ne nous construisez pas juste un cheval plus rapide.

*Monsieur, un nouveau model checker TLA+ vibe-codé vient d'apparaître* — Andrew Helwer, tous les trois jours environ

Au début de 2026, il existait deux model checkers TLA+ : TLC (le checker officiel, fourni avec les outils) et Apalache.

À une semaine de la fin de 2026, il y en a 22.

Beaucoup affirment vérifier des specs 100 fois plus vite que TLC, l'un d'eux allant jusqu'à 4 500x.<sup>1</sup> Ces chiffres ne me surprennent pas. TLC est un programme Java de 1997 et, même si énormément de travail a été consacré à son optimisation, les agents sont *très* bons en hill-climbing sur la performance.

Le hill-climbing n'est possible que si l'on sait que le nouveau checker est *correct*. Pour valider la correction, les agents font du differential testing de leurs résultats contre TLC sur la même spec. Cela rend tous ces nouveaux checkers moins intéressants à mes yeux, car ils ne peuvent faire que ce que TLC fait, *en plus rapide*.<sup>2</sup> Ils ne peuvent pas gérer les fonctionnalités de TLA+ que TLC *ne sait pas* vérifier, et elles sont bien plus nombreuses qu'on ne le croit !

Si vous écrivez un nouveau model checker TLA+, mon défi est le suivant : élargissez la frontière de ce que nous pouvons vérifier et essayez d'implémenter l'une des fonctionnalités non supportées ci-dessous.

### `\EE`

C'est la fonctionnalité qui m'intéresse le plus, et peut-être la plus difficile.

Le raffinement consiste à prouver que chaque trace d'une spécification est aussi une trace valide d'une autre spécification. Voici comment l'écrire en TLA+ :

```
VARIABLES xhist, bar
\* ...
Abstract == INSTANCE Abstract 
            WITH   x <- Last(xhist), 
                 foo <- bar
THEOREM Spec => Abstract!Spec
```
Cela dit que si l'on prend `Last(xhist)` et `bar` dans la spec courante et qu'on les utilise pour remplacer `x` et `foo` dans la spec abstraite, alors chaque trace de la spec courante est une trace de la spec abstraite. Notez que cela exige d'exprimer entièrement le **refinement mapping** entre les deux spécifications. Avec `\EE`, on pourrait plutôt écrire :

```
Abstract(foo) == INSTANCE Abstract 
                 WITH x <- Last(xhist)
THEOREM Spec => \EE foo : Abstract(foo)!Spec
```
Cela dit qu'il existe une séquence de valeurs pour `foo` telle que l'implémentation raffine l'abstraction. Autrement dit, l'implémentation raffine l'abstraction *si l'on ignore `foo`*.<sup>3</sup> Cela ouvre des cas d'usage vraiment passionnants ! On pourrait ne raffiner qu'une partie d'un système plus vaste, avec une « spec d'interaction » abstraite et plusieurs specs de « composants » détaillées. Cela permet d'ajouter de la machinerie de vérification, comme des variables auxiliaires et des monitors, aux specs abstraites sans avoir à les réimplémenter dans les raffinements. Cela permet aussi de modéliser et de manipuler l'encapsulation et les variables privées.

Je suppose que c'est un cauchemar de calcul à vérifier, ce qui explique pourquoi TLC ne l'a pas. Mais si vous annoncez des accélérations de 100x, vous pouvez vous permettre un ralentissement de 50x sur une fonctionnalité vraiment géniale.

### `-+->`

`F -+-> G` signifie que G reste vraie au moins un état de plus que F. C'est un opérateur assez obscur, qui apparaît peu en dehors du livre de Lamport, *Specifying Systems*. Lamport note qu'il serait utile pour exprimer des spécifications temporelles ouvertes et distinguer les machines de leur environnement.

Si vous essayez de le supporter, gardez en tête que :

1. `-+->` est défini entre des *formules temporelles*, donc `F -+-> []<>G` est valide aussi.
2. Il ne se « réactive » pas si F passe de faux à vrai, ce qui explique pourquoi on ne peut pas le remplacer par `[][F => G']_v`.

### Réels et temps réel

Les nombres réels font partie de la sémantique de TLA+, et `1.2 / 3.5` passe le vérificateur syntaxique, mais TLC ne sait pas les traiter. C'est plutôt gênant pour la traduction automatique de code vers TLA+, puisque les seuls nombres utilisables sont des entiers. Et bien d'autres choses du même genre.

Même si vous supportez les réels, vous aurez affaire aux personnes qui veulent des *nombres à virgule flottante*, et il faudra alors vous farcir la réimplémentation d'IEEE 754 en TLA+. Cela, au moins, peut se faire au niveau d'une bibliothèque.

TLA+ possède aussi un module de temps réel dans les modules standard, qui permet d'exprimer des contraintes comme « X doit arriver dans les cinq secondes suivant Y ». Cela ouvrirait la voie à de meilleures propriétés temps réel et à de la liveness bornée.

Attendez-vous à ce que les réels comme les specs temps réel fassent exploser votre espace d'états.

### Élargissement des « équations normales »

Certaines formes d'équations ressemblent à celles que TLC sait vérifier, mais TLC ne peut pas les vérifier.

Par exemple, `[]<><<A>>_v` est la propriété « chaque trace contient un nombre infini d'actions A qui modifient la valeur de v ». TLC la gère très bien ! Il *ne peut pas* gérer `<><<A>>_v`, la propriété « chaque trace contient *au moins une* action A qui modifie v ». Il n'y a aucune raison, hormis le coût d'opportunité pour les développeurs, pour qu'on ne puisse pas la vérifier !

Autre exemple :

```
Fine == [][counter' >= counter]_vars
Nope == OnlyIncConf => [][counter' >= counter]_vars
```
`Fine` dit que `counter` ne peut qu'augmenter, jamais diminuer. `Nope` dit que, *si `OnlyIncConf` est vrai dans l'état initial*, `counter` ne peut qu'augmenter. TLC peut vérifier `Fine` mais pas `Nope`.

Certaines actions sont aussi inexprimables :

```
Fine ==
    /\ x' = x + 1
    /\ x' > x
Nope ==
    /\ x' > x
    /\ x' = x + 1
```
Bien qu'elles aient exactement le même sens formel, TLC plante s'il tente d'explorer `Nope`. Cela impose un ordre malheureux sur les conjoints.

### La wishlist d'Andrew

Andrew fait avec TLA+ beaucoup de choses très différentes de ce que je fais, alors, par souci d'exhaustivité, je lui ai demandé ce qu'il voudrait voir dans l'un de ces nouveaux checkers. Voici les trois choses qu'il a citées :

1. Vérifier l'équation `ENABLED Next^+ /\ P`, ce qui permettrait de vérifier des propriétés d'atteignabilité. Ici, `Next^+` est défini récursivement comme `Next \/ Next \cdot Next^+`. Il faudrait donc aussi supporter la composition d'actions et les actions récursives.
2. Un linting vérifiant qu'une formule de fairness est machine-closed.
3. Des types de données monotones. Ce serait une extension du model checker plutôt qu'une chose déjà présente dans TLA+.

Puisqu'on parle d'extensions de model checker, autant ajouter « la vérification de liveness sur les symmetry sets » et la symétrie ordinale.

### Fonctionnalités que je ne m'attends pas à voir implémentées un jour

Le `CHOOSE` non borné et la quantification sur des ensembles infinis. Ils font techniquement partie de la spécification TLA+, mais... ils sont infinis.

Je ne pense pas que ces fonctionnalités soient impossibles, et la plupart sont tout à fait faisables, mais je m'attends à ce qu'elles représentent des défis plus difficiles pour les auteurs de nouveaux model checkers. En effet, on ne peut plus se contenter de « correspond à TLC » comme critère de correction.

Par ailleurs, il y a peu d'incitation à implémenter ces fonctionnalités, car aucune spec existante ne les utilise et personne (sauf moi) ne va modifier son model checker juste pour obtenir `-+->`.

## Bonus : pourquoi se donner la peine de faire du model checking ?

Certaines personnes m'ont dit que le model checking est une impasse parce que l'avenir appartient aux preuves complètes, mon grand ! Plus besoin de ronger des espaces d'états quand votre agent peut sortir 5 000 lignes de TLAPS !

Nous avons mené quelques expériences chez Antithesis et avons réussi à prouver un modèle de Raft avec 1 200 $ de tokens d'API et plusieurs heures de temps réel. Le modèle comptait 1,6 million d'états. Si nous pouvions le model-checker en un dixième de seconde, nous pourrions effectuer 500 cycles de « check-debug-fix » au prix d'un retard de *une minute* sur notre preuve formelle. On ne peut prouver que ce qui est *effectivement* correct, donc c'est une bonne idée de vérifier que la spec n'est pas complètement cassée avant de commencer.

1. C'est parce que WarpSpec est, aussi impressionnant que cela paraisse, basé sur GPU. Cela dit, la plupart des modèles sur lesquels ces checkers font leurs benchmarks sont bien plus simples que les modèles coriaces sur lesquels j'ai été engagé comme contractuel, et la complexité de la spec joue un rôle énorme dans la vitesse du model checking. Je ne sais donc pas si ces benchmarks tiendront sur des specs « difficiles ». ↩
2. Mais cela reste un peu intéressant. Un model checking plus rapide réduit le besoin de la compétence difficile qu'est l'optimisation des temps d'exécution des modèles. Si l'on n'a plus besoin d'optimiser ses specs, on peut modéliser les choses plus fidèlement. Et un model checking rapide permet d'intégrer la vérification dans des boucles de feedback plus serrées, ce qui est un changement transformateur. ↩
3. Plus précisément, qu'on peut trouver une valeur de `foo` pour chaque pas de la spec abstraite telle que la trace de cette spec abstraite soit équivalente à une trace de la spec implémentée (modulo stuttering). ↩

## Pourquoi ça compte
La génération de code par agents fait exploser l'offre d'outils de vérification formelle, mais l'évaluation par comparaison à un oracle existant plafonne leur apport réel : un enseignement transposable à d'autres domaines où l'on réimplémente un outil établi. Pour une veille sur la fiabilité des systèmes distribués, cet article éclaire aussi la complémentarité entre model checking rapide et preuves formelles assistées par IA.
