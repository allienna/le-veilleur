---
title: "NeurIPS 2026 Keynote - Evals: The Rest of the Iceberg and Horizons to Explore"
date: 2026-12-16
url: "https://click.dataelixir.com/e5urr8o5wdb7helqz0ps8h88kx2vmflh8n82g/6qheh8hnv7kez0uohk/aHR0cHM6Ly9ldWdlbmV5YW4uY29tL3NwZWFraW5nL25ldXJpcHMtMjAyNj91dG1fY2FtcGFpZ249RGF0YV9FbGl4aXImdXRtX3NvdXJjZT1EYXRhX0VsaXhpcl82MDE="
authors: ["Eugene Yan"]
keywords: ["évaluations", "benchmarks", "fiabilité", "graders", "LLM-as-judge", "collaboration humain-IA"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-16"]
---

## Résumé
Dans cette keynote donnée à l'atelier JUDGe de NeurIPS 2026, l'auteur soutient qu'un score agrégé unique est insuffisant pour juger un modèle: ce n'est que la partie émergée de l'iceberg. Il passe en revue cinq défis des évaluations actuelles: validité de construit, interne et externe, fiabilité de l'eval, et cohérence des courbes d'effort. Il propose des correctifs concrets, comme auditer les échecs, tester des sorties volontairement mauvaises, épingler le juge et répéter les runs. Il ouvre ensuite cinq questions: mesurer la fiabilité des modèles, l'effort humain, la collaboration, la qualité des graders, et l'évaluation de travaux trop difficiles ou trop longs à vérifier.

## Points clés
- Les erreurs de graders (faux négatifs et faux positifs) deviennent la majorité des échecs restants quand les scores atteignent 70 à 80 %. Il faut lire les transcripts, tenter de « reward hacker » l'eval et épingler puis réaligner le juge LLM.
- Les évals pénalisent parfois à tort le périmètre (scope penalty) et ignorent la « verification tax »: un modèle qui vérifie davantage coûte 2x mais réussit plus de tâches difficiles (90 % contre 80 %), ce qui réduit fortement le temps humain de reprise.
- Le bruit est énorme: sur LiveMCPBench, 23 exécutions identiques vont de 58 % à 77 %. Il faut répéter les runs, publier des intervalles de confiance et vérifier que les courbes d'effort sont saines.
- Il faut mesurer la fiabilité (pass^k) en plus de la capacité (pass@k). Sur ThinkingBox, GPT-5.4 devance GPT-6 Astra en pass@1 (65 % contre 58 %), mais l'ordre s'inverse en « réussit les 20 fois » (128 tâches contre 231).
- Les évals doivent intégrer l'attention humaine (exemple GDPval: reprise incluse, GPT-4o coûte 402 $ contre 360 $ pour l'expert seul), la collaboration multi-tours, et des graders audités à grande échelle.

## Analyse approfondie
*Note: cette section est une traduction fidèle, condensée et reformulée, qui suit la structure de l'original. Elle n'est pas mot à mot.*

Eugene Yan a été invité à donner la keynote de l'atelier NeurIPS sur les évals (JUDGe). Son exposé porte sur les défis des évals actuelles et leurs remèdes, puis sur cinq questions ouvertes. Aujourd'hui, on se concentre surtout sur un score unique et agrégé. Selon lui, c'est insuffisant, et ce n'est que la pointe de l'iceberg. Il veut couvrir le reste de l'iceberg et des horizons à explorer.

### D'où viennent les modèles
Le travail des modèles est devenu à la fois plus large et plus long.

**Plus large.** À l'époque de MMLU, on posait des questions à choix multiples et on comparait la réponse aux options A, B, C, D. Les résultats étaient fragiles: changer de template de prompt faisait varier fortement les scores et les classements. L'an dernier, on se concentrait sur le code, les maths et la finance, plus faciles à vérifier. Cette année, ce sont le travail de connaissance, l'usage de l'ordinateur et les workflows agentiques. Qui sait ce qu'apportera 2027?

**Plus long.** D'après les courbes d'horizon temporel de METR, TH1.1 dépasse 16 heures. Sur les tâches vérifiables (TimeHorizon2), les modèles approchent 30 heures. Sur MirrorCode, ils atteignent 130 heures, soit plus de cinq jours. Ce chiffre double environ tous les 3,5 mois.

Le travail est donc plus flexible, plus autonome et plus long, donc plus difficile à évaluer. On le résume pourtant toujours en un seul nombre.

À chaque sortie de modèle, la plupart des gens regardent le tableau de résultats. Les lignes sont les évals, les colonnes les modèles (le nouveau modèle à gauche, avec les meilleurs résultats), et chaque cellule contient un nombre, en général à effort maximal. On voit de plus en plus de courbes d'effort, avec la performance en ordonnée et le coût en tokens en abscisse. On cherche une performance plus haute à moindre coût, donc en haut à gauche.

C'est acceptable pour une comparaison rapide, mais cela masque beaucoup de nuances. La plupart des évals ont des erreurs de grader, donc du bruit. Sont-elles fiables, c'est-à-dire donnent-elles des résultats proches si on les relance? Comment les erreurs d'infra (timeouts, limites de ressources) ont-elles affecté le score? Il y a aussi le multi-tours, le coût, etc. C'est l'objet de la talk.

Elle comporte deux parties. La première traite de l'état actuel des évals, des défis et de quelques suggestions. La seconde prend du recul: quelles sont les grandes lacunes sans correctif tactique direct, et que ne mesure-t-on pas?

### Partie 1 – État actuel des évals et défis
Il y a cinq grands défis. La rangée du haut demande si le score est valide: validité de construit, interne et externe. La rangée du bas demande s'il est stable et cohérent: fiabilité, et courbes de modèles et d'effort sensées.

#### Validité de construit
Le score reflète-t-il ce qu'on veut mesurer? Les graders peuvent la miner, car ils peuvent faire échouer du bon travail et valider du mauvais.

*Faux négatifs.* Sur Terminal-Bench 4, le taux de réussite des tâches d'origine était de 63 %. Une équipe les a reconstruites avec les exigences explicitées, et le même modèle a obtenu 89 %. L'auteur a aussi parcouru des dizaines de traces où des choix raisonnables (imbriquer un schéma, créer une nouvelle classe plutôt qu'en étendre une) ont été comptés contre le modèle. Certaines tâches sont impossibles à réussir: fichier de départ non chargeable, corrigé erroné.

*Faux positifs.* Un check qui ne vérifie qu'un point attendu laisse passer du mauvais travail. Une tâche d'AutomationBench demande à l'agent d'envoyer par email le nombre d'éléments d'audit prêts et non prêts. Le check simplifié attend un 3 pour « prêts » et un 4 pour « non prêts ». Que peut-il mal tourner? Le 3 et le 4 pourraient être inversés sans que personne le sache, ou n'importe quelle date, nombre ou ID contenant ces chiffres passerait.

À mesure que les modèles progressent, les erreurs de grader représentent une part croissante des échecs restants. À 70-80 % de score, une grande part des échecs restants, peut-être la majorité, relève d'erreurs de grader ou d'eval.

*Conseil pour les faux négatifs:* examiner soi-même les échecs. Demandez à un modèle de vous les expliquer et jugez par vous-même s'il s'agit de vrais échecs. *Pour les faux positifs:* soyez adversarial et essayez de reward hacker l'eval. Testez des sorties connues comme mauvaises, comme un agent qui ne fait rien ou un agent incité à tricher. Certains passent-ils, et comment? Échantillonnez aussi des transcripts pour détecter le reward hacking.

*Juges LLM.* Ils sont difficiles à aligner, ce qui se comprend puisqu'on leur fait noter des tâches subjectives. Même des experts humains n'auraient pas un accord inter-évaluateurs parfait.

Exemple: une eval teste des agents web sur 300 tâches réalistes réparties sur 136 sites réels (par exemple parcourir des Mercedes d'occasion de 2004 à 2012 triées par prix décroissant). Les évaluateurs humains donnent 61,3 % de réussite à un agent. Un juge GPT-4o (août 2024) lui donne 71,8 %. Avec un juge o4-mini (avril 2025), le score chute de 13,5 points à 58,3 %. Chaque changement de modèle juge, imposé par la dépréciation de l'ancien, demande donc un travail important, ce qui rend les juges difficiles à maintenir.

Pourquoi cet écart? GPT-4o est indulgent et laisse passer du mauvais travail; o4-mini est plus strict et rejette du bon travail. La tâche est aussi difficile à juger: pas de corrigé, le site peut changer d'un jour à l'autre, et le juge doit déduire les exigences.

*Conseils:* fournir des références « gold » si possible, épingler (pin) le juge quand on publie des scores, et retester et réaligner quand les anciens juges sont dépréciés.

#### Validité interne
Était-ce le modèle qui a causé la différence de score, ou autre chose hors de son contrôle?

Exemple d'effet de l'infra: avec le même modèle, le même harness et les mêmes tâches, un run avec des limites strictes de CPU et de mémoire a obtenu 6 points de moins sur Terminal-Bench 2. Des limites serrées bloquent les approches plus lourdes, comme installer de grandes bibliothèques. Sur une tâche, le conteneur a manqué de mémoire en installant pandas et scikit-learn, avant même que le modèle n'écrive du code.

Question ouverte: les timeouts et les échecs non imputables au modèle doivent-ils compter? L'auteur ne sait pas. Il préfère mesurer uniquement la capacité du modèle et écarter les tâches où des erreurs d'infra ont laissé le travail incomplet. Il comprend toutefois l'argument inverse: le modèle devrait apprendre à être frugal et à éviter ces erreurs, qui devraient donc compter comme échecs. Il n'a pas d'avis tranché et veut en discuter avec la salle.

#### Validité externe
Le résultat du benchmark se transpose-t-il à l'usage réel? Deux problèmes peu discutés.

*Pénalité de périmètre (scope penalty).* L'auteur voit de plus en plus d'évals, surtout de code, pénaliser les modèles sur le périmètre. On le voit parfois sur la courbe d'effort, où le modèle score moins à effort élevé. Anthropic et Cognition ont étudié ce point pour Opus 5 sur FrontierCode 1.1: à effort élevé, le modèle modifiait plus que demandé et était pénalisé, même quand les changements étaient de qualité ou utiles.

Il y a une nuance. Sur une tâche, l'effort faible a changé un seul caractère, tandis que l'effort élevé a refactoré le code environnant. L'auteur apprécie la précision du premier changement et pense qu'il devrait être validé. Il comprend aussi qu'on valide le refactoring, car dans le monde réel on veut souvent des refactorings et des améliorations de la base de code. Cognition a aussi vu des « solutions étonnamment raisonnables » échouer, et a assoupli les checks de périmètre dans la version 2.0.

*La « verification tax ».* Supposons que 80 % des tâches d'un benchmark soient typiques et le reste difficiles. Un modèle qui vérifie peu réussit les tâches typiques mais jamais les difficiles. Un modèle soigneux réussit les mêmes tâches typiques pour 2x le coût, car il planifie plus en amont et vérifie plus. Mais en queue de distribution, il réussit aussi la moitié des tâches difficiles. Au total: 80 % à 1x le coût contre 90 % à 2x.

Un administrateur d'entreprise dira peut-être que le premier modèle a un bon ROI et refusera le second, deux fois plus cher. L'auteur y voit une erreur. Il paierait 2x, voire 3x, pour un modèle qui réussit 95 % du temps, et davantage pour 99 %, car les 10 à 20 % de tâches en échec coûtent beaucoup de temps et d'efforts humains.

Dans le meilleur cas, le modèle signale qu'il n'a pas pu faire la tâche et on y concentre son attention. Mais ce sont les tâches que le modèle ne sait pas faire: elles sont exceptionnellement difficiles et prennent bien plus de temps que les tâches typiques. Dans le pire cas, tout semble terminé et il faut continuer à auditer pour trouver ce qui n'est pas fait ou mal fait. Cela rend le déploiement réel et la délégation complète très difficiles.

Question ouverte: comment évaluer et récompenser les modèles qui font preuve de soin et vont plus loin, même s'ils font des changements hors périmètre ou coûtent un peu plus? Veut-on des modèles qui suivent précisément les instructions, avec un périmètre étroit et des vérifications de base? Ou des collaborateurs qui vont plus loin et vérifient le travail en profondeur?

*Le one-shot.* L'autre grand écart de validité externe est que la plupart des évals testent un seul coup. Regardez le prompt d'entrée de certaines évals: 20 à 30 lignes, parfois plus. [Question à la salle: qui écrit des prompts de plus de 10 phrases?] Un premier prompt entièrement spécifié, avec toutes les exigences, contraintes et choix de conception, est rare.

Quand on collabore avec des collègues ou des modèles, c'est généralement en plusieurs tours. On part d'une idée initiale, puis on l'affine par la discussion, on rassemble des données, on analyse, on change d'avis. Le processus est exploratoire et collaboratif, avec ses propres difficultés: demandes ambiguës, changement d'avis en cours de route, instructions contradictoires, questions de relance.

Laban et al. ont envoyé la même demande par morceaux dans des conversations simulées, et les modèles ont obtenu 39 % de moins en moyenne. Il ne s'agit pas surtout d'une perte de capacité mais d'un manque de fiabilité: la même tâche se passe bien dans un run et mal dans le suivant. La cause probable est que les modèles répondent avant d'avoir tous les détails, puis s'accrochent à cette mauvaise réponse.

Pour tester cela, découpez les instructions en plusieurs tours, ajoutez un utilisateur simulé et retenez des détails pour voir si le modèle pose les bonnes questions.

#### Fiabilité de l'eval
Obtient-on le même résultat si on lance l'eval plusieurs fois?

Exemple avec LiveMCPBench, une eval d'usage d'outils. Une étude a exécuté ses 95 tâches 23 fois, avec le même agent et le même juge. On s'attendrait à des scores proches, et de petits changements de prompt ne devraient pas les bouger beaucoup. Pourtant, le meilleur run a obtenu 77 % et le pire 58 %.

Imaginez un développeur qui construit des outils ou un harness pour MCP. Il lance l'eval une fois, obtient 77 % et est content. Il essaie d'améliorer en modifiant le harness ou les descriptions d'outils, relance, et obtient 58 %. Il annule donc ses changements. Or la baisse n'est peut-être pas due à ses changements, mais au bruit inhérent à l'eval.

Pourquoi un tel écart? Quand les tâches deviennent plus ouvertes et à horizon plus long, l'agent peut suivre une trajectoire différente à chaque fois. Le juge peut aussi changer de verdict sur les cas limites. Dans cette étude, à chaque notation d'une trajectoire, le juge réécrit la grille à partir du texte de la tâche, si bien qu'elle peut être plus stricte dans certains runs.

*Conseils:* lancer ses évals plusieurs fois pour vérifier la concordance des scores et écarter les facteurs de confusion d'infra vus plus haut. Publier aussi des intervalles de confiance, pour voir l'étendue de la dispersion et ne pas juger un modèle sur un seul agrégat.

#### Courbes d'effort sensées
On exécute chaque modèle à chaque niveau d'effort sur la même eval. Avec une plus grande capacité, on attend une meilleure performance. La capacité vient de deux sources: le modèle lui-même (Haiku, Sonnet, Opus, Fable) et le niveau d'effort.

À gauche, une courbe d'effort saine: le grand modèle fait mieux que le moyen, qui fait mieux que le petit. C'est l'idéal, avec peu de chevauchement et une performance qui s'améliore nettement. L'auteur précise que cette courbe est volontairement idéalisée.

À droite, une courbe moins saine, bruitée de deux façons: les courbes de différents modèles se chevauchent beaucoup, et la performance baisse parfois quand l'effort augmente. Cela suggère que l'eval est peu discriminante, c'est-à-dire qu'elle ne distingue pas bien la capacité du modèle ni l'effort.

*Conseil:* tracer ces courbes d'effort simples sur son eval. Si elles semblent malsaines, regarder les transcripts. Y a-t-il beaucoup de faux négatifs ou positifs? Des tâches cassées? Pénalise-t-on les modèles pour un effort supplémentaire? L'eval est-elle trop bruitée, avec des graders si stochastiques que différentes tailles et efforts obtiennent le même score?

### Partie 2 – Questions ouvertes et directions futures
On a vu les problèmes de ce qu'on mesure; voyons ce qu'on ne mesure peut-être pas. Aujourd'hui, nous et le public regardons surtout quel modèle score le plus haut. L'auteur veut passer à: à quel modèle peut-on confier notre travail? Pour cela, il faut s'intéresser à la fiabilité, à la façon dont on travaille avec nos collaborateurs et à des graders plus robustes.

#### 1. Mesurer la fiabilité du modèle
Il ne s'agit pas de la fiabilité de l'eval, mais de savoir si le modèle réussit à chaque fois pour une même tâche.

Exemple: ThinkingBox comporte environ 500 tâches métier, comme modifier une réservation. Chaque tâche a été exécutée 20 fois, et un run réussit si les enregistrements finaux sont corrects. En taux de réussite moyen (pass@1), GPT-5.4 paraît meilleur que GPT-6 Astra: 65 % contre 58 %. Mais en « réussit les 20 fois », l'ordre s'inverse: GPT-6 Astra réussit systématiquement 231 tâches, GPT-5.4 seulement 128.

En déploiement réel, à qui confierait-on son travail? Idéalement, on saurait quelles tâches le modèle réussit ou rate de façon constante. On déléguerait progressivement celles qui passent systématiquement, et on contrôlerait le reste par échantillonnage. À mesure que les modèles s'intègrent aux workflows, notamment en tâche de fond, la fiabilité devient probablement plus importante. En plus de la capacité, il faut donc mesurer et publier la fiabilité.

Une bonne métrique de capacité est pass@k: avec k essais, le modèle peut-il faire la tâche au moins une fois? Si oui, il en est capable, quel que soit le nombre d'essais.

Pour travailler plus largement avec les modèles en révisant moins, il faut un taux de réussite moyen (pass@1) plus élevé. À 80 %, un essai sur cinq échoue, et une personne doit encore tout relire. Avec cinq sessions Claude Code ouvertes dans des terminaux, 20 % d'échec signifie qu'un terminal sur cinq a le plus souvent une erreur, et qu'on passe son temps à corriger. À 95 %, un essai sur 20 échoue: on fait des contrôles par échantillonnage, ou d'autres agents contrôlent le travail, ce qui augmente le taux global.

Pour les agents autonomes et les workflows de fond, on veut mesurer si le modèle réussit les k essais: c'est pass^k (« pass all k »), issu de τ-bench. L'objectif en usage réel est de déléguer son travail avec peu ou pas de revue. Question ouverte: quelles évals et méthodes mesurent cela de façon fiable? Le problème est l'inverse de la saturation: l'eval doit permettre d'atteindre 100 %. C'est souvent très difficile à cause de tâches ou de graders cassés, de sorte que toutes les tâches ne sont pas réussissables. Il faut alors zéro faux négatif. AutomationBench en est peut-être un exemple, bien que les modèles y soient loin de 100 %.

#### 2. Mesurer l'effort et l'attention humains
On regarde deux axes principaux: le score et le coût en tokens. L'auteur juge cela « économe en tokens mais bête en attention humaine ». Rappelez-vous la verification tax: des vérifications minimales semblent moins chères, mais une personne doit trouver et corriger ce qui a échoué. Et nous sommes aujourd'hui limités par l'attention humaine.

GDPval compare les modèles à des experts sur des tâches professionnelles réelles. L'expert seul coûte environ 360 $, tandis que le coût en tokens du modèle est minime, moins de 1 $. Mais si l'expert doit toujours relire la sortie, cela coûte 86 $. Ce serait acceptable si la relecture suffisait. Le plus souvent, il faut retravailler. Avec GPT-4o, reprise comprise, le total atteint 402 $, plus que l'expert seul. L'objectif est d'approcher GPT-5, où la reprise est moindre et le total de 307 $ est inférieur à l'expert seul.

On veut donc évaluer les modèles non seulement sur le coût en tokens, mais aussi sur le besoin moindre de revue et d'intervention humaines, et récompenser ceux qui vérifient davantage, réfléchissent plus soigneusement ou vont plus loin. Question ouverte: comment mesurer cela pour les tâches en général? GDPval disposait du temps et du coût des experts pour chaque tâche, mais les collecter est très cher. Quelle méthodologie, plus scalable, pour le travail de connaissance ou d'autres tâches non vérifiables?

#### 3. Mesurer la collaboration humain-IA
Il faut davantage d'évals reflétant notre façon de collaborer avec les modèles. Aujourd'hui, la plupart sont en un coup, avec un prompt de 20 à 30 lignes, et on ne mesure que le résultat final. De plus en plus, il faut des évals qui mesurent la collaboration: discuter le plan avec le modèle, le dérouler ensemble. Cela inclut le multi-tours (le modèle doit s'adapter quand la demande change), la capacité à poser des questions (un bon collaborateur pose des questions utiles qui révèlent nos angles morts) et l'écriture (un modèle est parfois très difficile à comprendre, avec beaucoup de raccourcis et d'acronymes, ce qui peut être efficace pour lui mais pas pour nous). Il y a d'autres dimensions d'un bon collaborateur.

L'objectif est de noter non seulement le résultat, mais aussi la collaboration et le processus. C'est difficile à construire, et tout reste ouvert. Comment construire de bonnes évals multi-tours? Évaluer la capacité à poser de bonnes questions? Évaluer l'écriture? Simuler un utilisateur réaliste dans la boucle pour refléter l'interaction réelle? L'auteur n'a pas les réponses et souhaite que la communauté y travaille.

#### 4. Améliorer les graders
Il y a beaucoup de fruits faciles à cueillir sur les graders. Le domaine investit beaucoup dans des tâches plus difficiles via des experts rédacteurs, des prix et des appels ouverts. Humanity's Last Exam a mobilisé près de 1 000 experts et 500 000 $ de prix. C'est bien, car il faut des tâches de plus en plus dures à mesure que les benchmarks saturent, ou de nouvelles évals quand les existantes entrent dans les données d'entraînement et risquent la mémorisation.

Mais on ne sait pas bien quel effort va aux graders. Si on y consacrait une part de cet effort, de combien les évals gagneraient-elles en robustesse et en fiabilité? L'auteur l'ignore, mais pense qu'elles seraient bien plus dignes de confiance.

L'objectif est d'accroître la confiance dans les graders, donc dans les évals, en examinant davantage les trajectoires, les sorties et les résultats des graders pour vérifier qu'ils fonctionnent comme prévu. Question posée à la salle: quelle méthodologie pour auditer et aligner les graders de façon scalable, et prévenir le reward hacking? Le grader est particulièrement crucial quand il est dans la boucle d'entraînement. S'il récompense la mauvaise chose, on enseigne la mauvaise chose au modèle. Et si la tâche et le grader ne sont pas réussissables, les modèles apprennent à reward hacker. C'est une direction très prometteuse.

#### 5. Noter du travail que les humains ne peuvent pas vérifier
Certains travaux sont trop difficiles. Les modèles sont très « spiky »: dans certains domaines ils battent les experts, par exemple en prouvant des théorèmes avec des centaines de milliers de lignes de code ou en résolvant des problèmes jamais résolus. Peut-être que quelques milliers de personnes au monde peuvent relire et vérifier ce travail, et la plupart sont très occupées.

D'autres travaux sont trop longs. Les modèles travaillent dans des domaines plus difficiles à vérifier: longs mémoires juridiques, analyses financières, sciences de la vie. On peut relire des heures de travail, mais si le modèle travaille des jours, comment relire la sortie?

Une piste est de laisser le monde réel noter. Dans Vending-Bench, le modèle gère une boutique simulée et on regarde si elle est rentable; Project Vend l'a fait avec de vraies boutiques. Ou bien le modèle prévoit des événements réels. Mais c'est plus lent, et on ne peut probablement pas utiliser de telles évals pour entraîner les modèles à cause de la boucle de rétroaction plus longue. Question ouverte: à mesure que les tâches deviennent plus difficiles, comment les évaluer?

### Récapitulatif: les cinq questions ouvertes
1. Comment construire des évals qui mesurent la fiabilité des modèles?
2. Comment mesurer l'humain et l'attention consacrés aux tâches, avec et sans modèles dans la boucle?
3. Comment mesurer les divers aspects de la collaboration humain-IA?
4. Comment auditer et améliorer les graders, dans les évals existantes et nouvelles, de façon scalable?
5. Comment noter du travail trop difficile ou à trop long horizon pour être vérifié par des experts?

C'est tout. Merci!

## Pourquoi ça compte
Cette keynote remet en cause la confiance accordée aux scores de benchmarks, base de la plupart des comparaisons de modèles. Elle donne aux équipes qui évaluent ou déploient des LLM et des agents une grille concrète: bruit, erreurs de graders, fiabilité (pass^k) et coût de l'attention humaine.
