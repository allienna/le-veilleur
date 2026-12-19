---
title: "What happens after an agent pull request merges · Siddhant Khare"
date: 2026-12-19
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fsiddhantkhare.com%2Fwriting%2Fwhat-happens-after-an-agent-pull-request-merges%3Futm_source=tldrdev/1/010001a28915b5c2-f2dae1cd-c54f-4309-9161-50cfb33b3b69-000000/F3q-_6KVo4ZnYo4QayY_wJGqc3_CGGNRPg1Styixgj8=452"
authors: ["Siddhant Khare"]
keywords: ["agents de code", "pull requests", "revue de code", "CI", "qualité logicielle", "Claude Code"]
theme: "IA"
tone: "research"
used_in: ["2026-12-19"]
---

## Résumé
Siddhant Khare a analysé 84 589 pull requests fusionnées (66 767 d'agents, 17 822 humaines) dans 200 dépôts GitHub publics populaires. Il a suivi pendant 28 jours le sort des lignes ajoutées. Les pull requests d'agents sont des « mauvais merges » (revertées ou corrigées) deux fois plus souvent que les humaines : 13,7 % contre 7,0 %. L'essentiel de l'écart vient de la taille, et à taille égale il n'est plus significatif. Une revue humaine ne change pas ces taux pour les agents, alors qu'une CI au vert est le seul signal associé à moins de corrections. L'auteur en tire sept recommandations pratiques et détaille les limites de l'étude, qui ne mesure que des associations.

## Points clés
- Taux de « mauvais merge » à 28 jours : 13,7 % pour les pull requests d'agents, 7,0 % pour les humaines. Les reverts sont rares dans les deux groupes (0,2 %).
- La taille explique l'essentiel de l'écart. 29 % des pull requests d'agents dépassent 500 lignes, contre 15 % des humaines. Dans le même dépôt et la même tranche de taille, l'écart tombe à +1,1 point, avec un intervalle qui inclut zéro.
- Environ la moitié des pull requests signalées contenaient un vrai défaut. Pondéré par cette précision, cela donne environ 6 % de pull requests d'agents défectueuses contre 3,5 % pour les humaines. L'audit a été fait par deux modèles d'IA, sans vérification humaine.
- Une revue humaine n'est pas associée à moins de corrections pour les agents. Une CI au vert l'est, à hauteur d'environ 2 points de moins dans les deux groupes. La présence de tests dans le diff est associée à plus de corrections, pas à moins.
- Dans 79 % des cas, le correctif d'un mauvais merge d'agent est lui-même une pull request d'agent, et dans 64 % il vient du même auteur. Le premier correctif arrive après une médiane de 34 heures, contre 53 pour les humains.
- Recommandations : budget de taille, pas de merge sur CI rouge ou en attente, conservation des résultats de CI, revue ciblée sur l'environnement d'exécution, tests qui échouent sans le changement, correctifs qui citent la PR corrigée, mesure de son propre taux.

## Analyse approfondie
*Note : cette section suit fidèlement la structure et le contenu de la source, mais en version condensée et reformulée, pas en traduction mot à mot.*

### Contexte et question
En novembre, l'auteur avait écrit sur ce que les pull requests d'agents imposent à leur relecteur. La plupart avaient été fusionnées sans revue par une autre personne. Un lecteur a posé la question qui compte pour ceux qui dirigent des équipes : quand une pull request d'agent est fusionnée, à quelle fréquence l'équipe le paie-t-elle plus tard, et à quel prix ?

L'auteur a pris 200 dépôts publics populaires et actifs où des agents de code ouvrent des pull requests. Il a retenu toutes les pull requests fusionnées du 1er septembre au 26 octobre 2026. Il a suivi chaque ligne ajoutée sur la branche par défaut pendant 28 jours, en notant quels changements ultérieurs l'ont revertée ou corrigée. Il a comparé les pull requests d'agents à celles d'humains fusionnées dans les mêmes dépôts, les mêmes semaines. Cela représente 84 589 pull requests : 66 767 avec un marqueur d'agent et 17 822 d'humains qui n'en ont jamais utilisé dans ce dépôt. Le protocole, les scripts et les résultats complets sont publics dans agent-pr-studies.

Tous les chiffres sont des associations observées dans des dépôts publics. Aucun ne dit que les agents, les revues ou les tests causent quoi que ce soit.

L'auteur développe agent-trace, un outil open source qui enregistre ce que font les agents de code, il avait donc intérêt à obtenir certaines réponses. Il a figé le protocole dans un commit avant la collecte et signale chaque analyse ajoutée après avoir vu des résultats.

### Un mauvais merge : revert, ou correction sur ses propres lignes
Une pull request fusionnée est un **mauvais merge** si, dans les 28 jours, elle a été revertée ou si un correctif ultérieur a modifié les lignes qu'elle a ajoutées. Un correctif compte s'il nomme la pull request, ou s'il modifie au moins 2 de ses lignes, que ces lignes représentent au moins la moitié de ce que le correctif change dans les pull requests suivies, et qu'il arrive sous 14 jours. Ces seuils ont été choisis sur un pilote de 5 dépôts, avant la collecte complète.

Un correctif qui touche une ligne ne prouve pas que la ligne était fautive. Une fonctionnalité ultérieure peut s'intituler `fix(...)`, et un refactoring peut toucher des lignes au passage. L'auteur a donc vérifié un échantillon de 200 pull requests signalées ou non. La vérification a été faite par deux modèles d'IA, pas par une personne.

### Les pull requests d'agents sont corrigées deux fois plus souvent, et la taille explique l'essentiel
Dans les 28 jours suivant le merge, pour les pull requests d'agents puis les humaines :
- mauvais merge (revert ou correction) : 13,7 % contre 7,0 % ;
- reverts : 0,2 % contre 0,2 % ;
- mauvais merge corrigé sous 72 heures : 10,1 % contre 5,2 % ;
- toute modification ultérieure de ses lignes : 62,6 % contre 41,8 %.

Le groupe « humain » désigne ici la comparaison stricte : des pull requests de personnes sans marqueur d'agent, qui n'ont jamais ouvert de pull request marquée dans ce dépôt. Les différences sont exprimées en points de pourcentage : 13,7 % moins 7,0 % font 6,7 points, soit environ 7 mauvais merges de plus pour 100 pull requests d'agents. Cet écart brut diminue quand on compare des situations comparables :
- **Dans le même dépôt**, les pull requests d'agents sont des mauvais merges 3,5 points plus souvent, soit 3 à 4 de plus pour 100 (intervalle à 95 % : +2,3 à +4,8, sur 167 dépôts). Le taux d'agents est plus élevé dans 109 dépôts, plus bas dans 47, égal dans 11.
- **Dans le même dépôt et la même tranche de taille**, l'écart est de 1,1 point, soit environ 1 de plus pour 100 (−0,2 à +2,4, 140 dépôts). Cet intervalle inclut zéro.

La raison est la taille. 29 % des pull requests d'agents changent plus de 500 lignes, contre 15 % des humaines. Les grosses pull requests sont plus souvent corrigées dans les deux groupes. Parmi les mauvais merges d'agents, 58 % étaient de grosses pull requests.

Certaines mesures restent au-dessus de zéro à taille égale, notamment les correctifs qui nomment explicitement la pull request (+1,7 point, +0,3 à +3,1) et toute modification ultérieure de ses lignes (+7,1 points). Le code d'agent est donc retravaillé plus souvent en général, pas seulement corrigé.

87 % des pull requests d'agents portent un marqueur Claude Code : ces chiffres concernent surtout Claude Code. Claude Code (+3,7 points) et Cursor (+3,0) sont au-dessus du taux humain dans les mêmes dépôts. Copilot coding agent et Devin n'apparaissent que dans 16 et 10 dépôts, et leurs intervalles incluent zéro.

### Environ la moitié des signalements étaient de vrais défauts
Deux évaluateurs IA ont lu 200 pull requests auditées et les changements qui les ont révisées. Chacun a codé chaque ligne sans connaître le groupe, l'outil, l'auteur, ni les étiquettes de l'autre. L'évaluateur 1 était Claude Opus 5.5, le modèle qui a écrit les scripts de l'étude et fixé les seuils. L'évaluateur 2 était Claude Fable 5.2, dans une session séparée. **Aucune personne n'a vérifié ces étiquettes.** L'auteur comptait les coder lui-même et ne l'a pas fait.

Part des mauvais merges signalés confirmés comme défaut introduit par la pull request :
- évaluateur 1 : 42 % pour les agents (25 sur 60), 50 % pour les humains (30 sur 60) ;
- évaluateur 2 : 43 % pour les agents (26 sur 60), 47 % pour les humains (28 sur 60).

Les deux évaluateurs sont d'accord sur 93,5 % des lignes (kappa de Cohen 0,85, intervalle à 95 % de 0,76 à 0,92). La précision est proche dans les deux groupes, donc la comparaison n'est guère faussée par elle, mais les taux le sont. Pondéré par la précision, environ **6 % des pull requests d'agents et 3,5 % des humaines** ont introduit un défaut corrigé ou reverté sous 28 jours.

Peu de défauts se cachaient hors des signalements. Parmi les pull requests signalées seulement par une règle plus lâche, 5 % à 15 % étaient de vrais défauts. Parmi celles retravaillées mais non signalées, 5 %. Les correctifs à titre neutre, comme « update parser », sont invisibles pour cette méthode.

### Un bug d'agent coûte à peu près autant, et il est corrigé plus vite par le même auteur
Parmi les mauvais merges, les correctifs ont révisé une médiane de 8 lignes de la pull request d'agent (7 pour les humaines) et ont pris un seul changement. Le premier correctif arrive après une médiane de **34 heures** pour les pull requests d'agents, contre 53 heures pour les humaines.

Ce qui frappe, c'est l'auteur du correctif. Pour **79 %** des mauvais merges d'agents, le correctif est lui-même une pull request d'agent, et pour 64 % il vient du même auteur. Pour les mauvais merges humains, ces parts sont de 26 % et 35 %. La boucle habituelle est un changement d'agent, puis un correctif d'agent un ou deux jours plus tard, de la même personne.

Le surcoût se voit dans la fréquence, pas dans la taille. Pour 100 pull requests fusionnées, celles d'agents ont attiré 19,5 changements correctifs, contre 9,0 pour les humaines. Ce chiffre n'est pas ajusté par dépôt ni par taille.

### Une revue humaine n'a rien changé pour les pull requests d'agents
Seules 34 % des pull requests d'agents ont reçu une revue humaine avant le merge, contre 59 % des humaines. En comparant revues et non revues dans le même dépôt, la variation du taux de mauvais merge est la suivante (en points, avec intervalles ; « à taille égale » entre crochets) :
- **Revue humaine** : agents −0,9 (−3,8 à +2,1) [−1,1 (−4,0 à +1,5)] ; humains −2,5 (−7,7 à +1,7) [−3,0 (−8,1 à +0,2)].
- **CI au vert** (76 % des pull requests d'agents, 84 % des humaines) : agents −2,3 (−3,4 à −1,2) [−1,8 (−2,8 à −0,7)] ; humains −3,2 (−5,6 à −1,1) [−2,4 (−4,4 à −0,7)].
- **Tests dans le diff** (68 % des agents, 54 % des humains) : agents +10,5 (+9,2 à +11,9) [+4,8 (+3,5 à +6,1)] ; humains +7,0 (+5,3 à +9,3) [+2,9 (+1,4 à +4,9)].
- **Fils de discussion de revue** (38 % des agents, 35 % des humains) : agents +8,4 (+6,3 à +10,5) [+3,9 (+2,0 à +5,5)] ; humains +4,8 (+3,0 à +7,0) [+1,8 (+0,7 à +3,6)].

−2 signifie environ 2 mauvais merges de moins pour 100 pull requests avec le signal que sans. Les colonnes « à taille égale » ont été ajoutées après avoir vu les deux premières : elles sont exploratoires.

Une pull request d'agent revue a mal tourné à peu près aussi souvent qu'une non revue, quelle que soit la taille. Approuver une pull request ne revient pas à repérer ce qui ne va pas. Pour les pull requests humaines, il y a un faible indice inverse : à taille égale, les revues ont mal tourné 3 points de moins, avec un intervalle qui touche à peine zéro et seulement 34 dépôts. C'est une piste à tester, pas un résultat.

### Une CI au vert, seul signal associé à moins de corrections
Les pull requests dont le dernier commit avait une CI au vert sont des mauvais merges environ 2 points de moins, soit 2 de moins pour 100, dans les deux groupes, dans le même dépôt et à taille égale. Parmi les pull requests d'agents avec un résultat de CI, 76 % étaient au vert. Parmi celles qui ont mal tourné, 69 % l'étaient.

Depuis le 1er octobre 2026, GitHub supprime les checks, exécutions de workflows et statuts de commit après la période de rétention, soit au plus 90 jours pour les dépôts publics. Certains dépôts de l'étude ont été récupérés plus de 90 jours après leurs premiers merges. L'auteur a donc écarté leurs plus anciens résultats de CI plutôt que de lire un check supprimé comme « pas de CI ». Il a aussi relancé l'analyse sur les 135 dépôts récupérés en novembre, quand aucun merge n'avait encore 90 jours, avec la même conclusion.

### Des tests dans le diff vont avec plus de corrections, pas moins
Les pull requests qui modifient un fichier de test ont mal tourné plus souvent. À taille égale, cette différence est réduite de moitié (+4,8 points pour les agents) sans disparaître. Les fils de revue et la revue automatisée se comportent de la même façon.

L'auteur ne lit pas cela comme « les tests causent des bugs ». Un fichier de test accompagne des changements de comportement plutôt que de documentation ou de configuration. Ses lignes peuvent aussi être révisées par des correctifs : 80 % des correctifs ont touché des fichiers de test. Et, comme dans son article précédent, un fichier de test modifié indique où regarder, pas ce qui a été exécuté.

### Cinq mauvais merges, sans noms
Ces cas viennent de mauvais merges d'agents confirmés par les deux évaluateurs et documentés par un revert, un correctif qui les référence ou une issue fermée. Ils ont été choisis pour montrer des types d'échecs différents : ils illustrent les chiffres sans rien estimer, et ne nomment ni dépôt ni personne.

1. **Une panne de mises à jour en direct, corrigée le jour même.** Dans une application collaborative de 5 000 à 20 000 étoiles, une pull request Claude Code (environ 1 250 lignes) a changé la connexion au service d'équipe. Fusionnée une heure après son ouverture, avec CI au vert et sans revue humaine. Une synchronisation en arrière-plan réinitialisait la connexion en direct de chaque équipe à chaque exécution, si bien que les messages des autres n'apparaissaient plus. Le même auteur l'a corrigé 10 heures plus tard avec deux lignes.
2. **Un gros portage de fonctionnalité avec dix correctifs.** Dans une plateforme web de 5 000 à 20 000 étoiles, une pull request Claude Code a porté toute une fonctionnalité : environ 27 000 lignes ajoutées. Fusionnée sans revue humaine, CI en échec. La fonctionnalité ne listait des entrées que sur l'un des sites de la plateforme, et une page de jugement ramenait des paires que l'utilisateur venait d'ignorer. Une version a été taguée avant le premier correctif, arrivé 36 heures après le merge. Dix correctifs de deux personnes ont suivi.
3. **Un changement revu qui a cassé des requêtes pendant une semaine.** Dans une bibliothèque Python de plus de 20 000 étoiles, une pull request Devin d'environ 180 lignes a ajouté une vérification de contenu au routeur de requêtes. Une personne l'a revue et approuvée. La vérification s'exécutait sur toutes les routes et transformait certaines requêtes sans rapport en erreurs serveur. Un test d'intégration planifié l'a détectée, et le correctif d'une ligne est arrivé environ 7 jours plus tard, après le tag d'une version.
4. **Un pipeline de release qui a demandé 25 correctifs.** Dans un outil pour développeurs de plus de 20 000 étoiles, une pull request Claude Code a ajouté une application de bureau et ses jobs de release, au sein d'environ 230 000 lignes ajoutées, auto-fusionnée avec CI au vert et sans revue humaine. Les jobs ne pouvaient ni compiler ni signer l'application sur Windows et macOS. Le premier correctif est arrivé 4 heures plus tard. Au total, le détecteur a compté 25 changements correctifs par trois personnes.
5. **Un test qui a mis toutes les pull requests au rouge.** Dans un framework C# de 1 000 à 5 000 étoiles, une pull request Claude Code a livré un correctif avec un nouveau test. Fusionnée en quelques minutes, sans revue humaine et avec CI en échec. Le test passait sur la machine de l'auteur et échouait en CI : les pull requests des autres contributeurs ont échoué pendant 8,5 heures, jusqu'à ce que le même auteur corrige le test.

Quatre des cinq ont été fusionnées sans revue humaine, et trois avec une CI en échec sur leur dernier commit. Celle qui avait été revue a quand même livré son défaut pendant une semaine.

### Ce que je ferais avec ça dans une équipe
1. **Donner un budget de taille aux pull requests d'agents.** L'essentiel de l'écart vient de la taille. Demander à l'agent de découper en pull requests de moins d'environ 500 lignes modifiées, et de séparer refactorings, fichiers générés et changements de comportement. Quand un changement ne peut pas être découpé, c'est celui qui mérite le temps d'une personne.
2. **Ne pas fusionner de pull requests d'agents sur CI rouge ou en attente.** Une CI au vert est le seul signal au merge associé à moins de corrections. Rendre les checks obligatoires et empêcher l'auto-merge de se déclencher avant que les checks lents n'aient répondu. Trois des cinq cas ont été fusionnés avec une CI en échec.
3. **Conserver le résultat de CI avec le changement.** Si la CI au merge est le meilleur prédicteur disponible, il ne faut pas la laisser expirer avec la rétention de GitHub. Noter au merge quels checks ont réussi, échoué ou tournaient encore, et le stocker avec les enregistrements d'audit. `agent-strace review` peut l'écrire sous forme d'enregistrement de changement (`--ci-checks --change-record change-record.json`). Une étape qui copie les résultats de checks vers son propre stockage convient aussi.
4. **Orienter la revue humaine vers ce que la CI ne voit pas.** Une approbation n'a pas changé les probabilités. Pour les défauts d'agents confirmés, la raison la plus fréquente selon les évaluateurs était qu'aucune personne n'avait revu. La suivante était un défaut visible seulement dans un environnement précis : un OS, un runtime, une configuration. Quelques-uns venaient de code hors du diff, y compris des changements qui passaient chacun la CI seuls et cassaient main ensemble. (Les évaluateurs ne s'accordent que faiblement sur ces raisons.) Il faut donc demander aux relecteurs de vérifier où le changement s'exécute et ce qui l'appelle, plutôt que de lire chaque ligne. Une merge queue, ou une règle imposant que la branche soit à jour avant le merge, attrape le dernier cas.
5. **Demander un test qui échoue sans le changement.** Un fichier de test dans le diff ne signifiait pas moins de corrections. Demander à l'agent d'ajouter ou de modifier un test qui échoue sans son changement, et d'indiquer la commande qui l'a exécuté.
6. **Faire nommer à chaque correctif ce qu'il corrige.** La plupart des bugs d'agents ont été corrigés en quelques jours par l'agent du même auteur. On ne voit cette boucle que si le correctif nomme la pull request d'origine. Demander « Fixes a regression from #1234 » ou « Reverts #1234 » dans le titre ou la description.
7. **Mesurer son propre taux.** Sur les pull requests fusionnées le mois dernier, compter les reverts et les correctifs qui nomment une pull request dans les 28 jours. Comparer agents et humains dans le même dépôt et la même tranche de taille, pas sur toute l'organisation. Si les correctifs nomment ce qu'ils corrigent (étape 6), cela prend un après-midi. Les scripts sont dans agent-pr-studies.

L'essentiel tient en quelques lignes d'`AGENTS.md` :

```
## Pull requests
- Keep each pull request under about 500 changed lines. Put refactors,
  generated files and behavior changes in separate pull requests.
- Do not ask for a merge while a required check is failing or still running.
- Add or change a test that fails without your change, and say which
  command ran it.
- When a change fixes or reverts an earlier pull request, name it in the
  title or description: "Fixes a regression from #1234" or "Reverts #1234".
```

### Ce que cela ne peut pas dire
- **Ce sont des associations.** Les pull requests d'agents et d'humains diffèrent par la tâche, l'auteur et l'équipe, même dans un même dépôt. La taille explique une partie de l'écart, le reste n'est pas mesuré.
- **Environ la moitié des signalements sont faux, et une IA a décidé laquelle.** Deux modèles Claude ont codé l'audit et sont d'accord entre eux, mais ils pourraient partager des angles morts. Aucune personne n'a vérifié leurs étiquettes.
- **Le groupe agents est surtout Claude Code.** Les chiffres disent peu des outils présents dans peu de dépôts.
- **Dépôts publics et populaires uniquement.** 1 000 étoiles ou plus, actifs, avec des agents qui ouvrent déjà des pull requests. Les plus gros projets sont sous-représentés, car certains n'ont pas pu être énumérés ou clonés.
- **Seuls les correctifs à titre de type « fix » sont vus.** Un correctif intitulé « update parser » est invisible, et un correctif après 14 jours ne compte que s'il nomme la pull request.
- **Revue sur GitHub uniquement.** Une revue par appel ou par chat ne compte pas. Les revues d'agents publiées depuis le compte d'une personne comptent comme humaines.
- **La CI a été lue à la collecte, pas au merge.** Un check exécuté après le merge peut apparaître comme l'état au moment du merge.

### Méthode
Le protocole a été figé dans un commit le 26 novembre 2026, avant la collecte complète. Les changements ultérieurs sont consignés comme déviations, avec la date et l'indication de si un résultat avait déjà été calculé. Il y en a dix. Les plus utiles pour lire l'article sont résumées ci-dessous.

**Dépôts.** Ils ont été proposés à partir des échantillons de pull requests d'agents des études précédentes, en gardant ceux qui comptent au moins 2 pull requests d'agents confirmées, puis consultés sur GitHub :
- dans les échantillons de septembre et octobre : 73 472 dépôts ;
- proposés (2 pull requests d'agents confirmées ou plus) : 21 812 ;
- éligibles (1 000 étoiles ou plus, un push depuis le 1er novembre, 4 Go maximum, ni fork, ni miroir, ni archive, ni organisation d'un éditeur d'outil) : 435 ;
- visités, dans un ordre aléatoire à graine fixe : 291 ;
- **inclus : 200**.

Un dépôt était inclus si, parmi les pull requests fusionnées du 1er septembre au 26 octobre 2026, il avait au moins 30 pull requests fusionnées, 5 auteurs humains, 5 pull requests d'agents et 5 humaines, et au moins 80 % d'entre elles reliées à des commits de la branche par défaut. 72 dépôts visités ont échoué à cette règle, 11 à la correspondance, et 8 n'ont pas pu être collectés en quatre tentatives. Sur les 200, 89 ont de 1 000 à 5 000 étoiles, 55 de 5 000 à 20 000 et 56 plus de 20 000. La liste des dépôts éligibles indique leur décision d'inclusion, sans aucun résultat.

**Groupes.**
- **Agent :** une pull request avec un marqueur d'agent de code : pied de page ou lien de session Claude Code, lien d'agent Cursor, lien de tâche Codex, trail Entire, ou bot Copilot coding agent ou Devin comme auteur.
- **Humain (strict) :** ouverte par une personne sans tel marqueur, sans co-auteur IA ni mention « generated with », et sans pull request marquée à son nom dans ce dépôt. Un usage d'agent sans marqueur compte comme humain, ce qui tire toute différence vers zéro.
- Les bots qui ne sont pas des agents, comme les mises à jour de dépendances et l'automatisation de release, sont exclus.

**Suivi et résultats.** Pour chaque dépôt, l'auteur a cloné la branche par défaut, relié chaque commit de merge, squash ou rebase à sa pull request, et rejoué l'historique first-parent jusqu'au 24 novembre 2026. Chaque ligne non vide ajoutée a été suivie, sauf les lock files et les fichiers vendored, générés ou minifiés. Un commit ultérieur qui modifie ou supprime une ligne suivie la révise. Chaque changement ultérieur a été classé comme revert, fix, trivial fix, mécanique ou autre, d'après son titre, sa branche et ses labels.

Les taux ont des intervalles à 95 % obtenus par rééchantillonnage des dépôts (2 000 tirages). « Même dépôt » désigne la moyenne pondérée par la taille des différences intra-dépôt, sur les dépôts ayant au moins 5 pull requests dans chaque groupe. Les tranches de taille sont jusqu'à 50 lignes modifiées, jusqu'à 500, et plus de 500.

Résultats à 28 jours, avec agents, humains, différence agents moins humains dans le même dépôt, puis dans le même dépôt et la même tranche de taille :
- mauvais merge : 13,7 % (12,1 à 15,2) ; 7,0 % (5,1 à 9,4) ; +3,5 (+2,3 à +4,8) ; +1,1 (−0,2 à +2,4) ;
- corrigé sous 72 heures : 10,1 % ; 5,2 % ; +2,1 (+1,1 à +3,3) ; +0,5 (−0,6 à +1,5) ;
- le correctif nomme la pull request : 17,2 % ; 10,3 % ; +2,7 (+1,1 à +4,5) ; +1,7 (+0,3 à +3,1) ;
- sans plafond de 14 jours pour les correctifs par recouvrement de lignes : 16,4 % ; 8,5 % ; +4,0 (+2,6 à +5,5) ; +1,1 (−0,4 à +2,5) ;
- tout correctif touchant une ligne (règle brouillon) : 34,4 % ; 17,5 % ; +8,2 (+5,7 à +10,8) ; +4,1 (+1,4 à +6,5).

**Audit.** L'audit a tiré 100 pull requests par groupe avec une graine fixe : 60 mauvais merges, 20 signalés seulement par la règle plus lâche et 20 retravaillés mais non signalés. Les feuilles masquaient le groupe, l'outil, l'auteur et l'échantillon. Chaque évaluateur a lu la pull request, ses changements révisants et leurs diffs, et a noté si un changement corrigeait un défaut, si la pull request l'avait introduit, ainsi que son type, son mode d'échappement et sa gravité.

L'auteur comptait coder toute la feuille lui-même comme évaluateur humain, avec Claude Opus 5.5 comme évaluateur IA. Il n'a pas eu les 17 à 33 heures nécessaires. À la place, un second évaluateur IA, Claude Fable 5.2, a codé toute la feuille dans une session qui n'a vu aucune étiquette du premier. Une vérification humaine de 40 lignes était prévue et a été abandonnée avant tout codage. Les deux changements sont consignés comme déviations.

**Changements après la fixation du plan.** Les plus pertinents :
1. Un second évaluateur a été ajouté, puis remplacé par un second évaluateur IA (voir ci-dessus).
2. La feuille d'audit a été modifiée pour ne plus montrer quelles lignes le détecteur avait signalées.
3. La collecte a été interrompue trois semaines quand l'ordinateur portable qui la faisait tourner s'est mis en veille. Comme GitHub supprime désormais les checks après la rétention, les résultats de CI sont exclus pour les pull requests fusionnées plus de 90 jours avant la récupération de leur dépôt, et l'analyse de CI a été relancée sur les dépôts récupérés en novembre.
4. Les cas ne sont publiés que sans noms.
5. Huit dépôts qui ont échoué aux quatre tentatives de collecte ont été écartés. Cinq d'entre eux sont de gros projets très actifs.
6. La comparaison « à taille égale » des signaux de revue a été ajoutée après les premiers résultats. Elle est exploratoire.

### Données
Le protocole, les scripts, les résultats complets avec leurs tableaux et la liste des 435 dépôts éligibles sont dans agent-pr-studies, sous licence MIT pour le code et CC BY 4.0 pour le reste. Les données brutes restent privées. Les tableaux ne nomment aucune personne et aucun tableau ne relie un résultat à un dépôt.

*L'auteur écrit sur les agents de code IA, l'infrastructure d'agents et la sécurité.*

## Pourquoi ça compte
Cette étude chiffrée apporte une mesure empirique, sur un large échantillon, du coût différé des pull requests d'agents. Elle montre que la taille et la CI comptent plus que l'approbation humaine, et en tire des règles concrètes pour encadrer l'usage des agents de code en équipe. Ses limites sont claires : simples associations, et audit réalisé par des IA sans vérification humaine.
