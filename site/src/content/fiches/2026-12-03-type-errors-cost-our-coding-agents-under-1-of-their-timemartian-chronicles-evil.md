---
title: "Type errors cost our coding agents under 1% of their time—Martian Chronicles, Evil Martians’ team blog"
date: 2026-12-03
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fevilmartians.com%2Fchronicles%2Ftype-errors-cost-our-coding-agents-under-one-percent-of-their-time%3Futm_source=tldrdev/1/010001a236aefcf9-80bb202c-05e7-4c7b-a88d-339f04c2f3f4-000000/UjtgNGLSjlhFsPU7YnhMVhMjtg9E-HQQUTtPZipCsag=452"
authors: ["Evil Martians", "Vladimir Dementyev"]
keywords: ["typage statique", "agents de codage", "TypeScript", "benchmarks", "Ruby/Rust", "LLM"]
theme: "IA"
tone: "research"
used_in: ["2026-12-03"]
---

## Résumé

Evil Martians a testé empiriquement l'affirmation répandue selon laquelle le typage statique rendrait les agents de codage IA plus performants, en croisant dix benchmarks publics (TypeScript, JavaScript, Python, Ruby, PHP, Go, Rust, Java, C, C++) avec leurs propres expériences sur Ruby/Rails et Rust. Résultat : à niveau de difficulté équivalent, langages typés et dynamiques résolvent le même pourcentage de tâches (environ 65%), TypeScript ne bat JavaScript dans aucun des trois benchmarks examinés une fois les étiquettes de langage corrigées, et les agents consultent rarement le vérificateur de types. Dans leurs propres runs, les erreurs de typage ne représentent jamais plus de 1 à 3% du temps passé par les agents, loin derrière la lecture de code ou les vérifications fonctionnelles. La conclusion : le typage statique n'améliore pas mesurablement le taux de réussite des agents de codage, même s'il ne leur nuit pas non plus.

## Points clés

- À difficulté comparable, langages typés et dynamiques affichent un taux de résolution équivalent (~65%) sur SWE-bench Multilingual et consorts ; Python atteint même 67%.
- Une fois les tâches ré-étiquetées selon le code réellement modifié par le correctif (et non selon le langage "officiel" du dépôt), le JavaScript pur égale ou devance le TypeScript sur les trois benchmarks étudiés.
- Les agents interrogent très rarement le compilateur/vérificateur de types : `tsc` n'est lancé que dans environ 1 run TypeScript sur 10, et le plugin de serveur de langage de Claude Code ne capte rien si les modifications passent par le shell plutôt que par ses propres outils d'édition.
- Dans les expériences internes (Rails vs port Rust, Ruby simple vs RBS/Sorbet), corriger les erreurs de typage ne consomme jamais plus de 1 à 3% du temps des agents ; aucune tâche n'a échoué à cause d'une erreur de type, uniquement à cause de bugs comportementaux (logique, contrats, autorisations).
- Ajouter RBS ou Sorbet à une application Rails ne change pas le taux de réussite des agents (57-61% contre 58% en Ruby pur), mais fait grimper la part du temps consacrée aux outils de typage à 20-28%.
- Ce qui pèse réellement sur le temps des agents, c'est la lecture du code existant, la vérification (tests, build, usage de l'application) et les détours d'infrastructure (pilotes de navigateur, configuration de frameworks) — pas le typage.

## Analyse approfondie

### Le mythe du typage statique comme garde-fou pour les agents IA

L'idée que les types statiques aident les agents de codage est largement partagée : le rapport Octoverse 2025 de GitHub attribue la montée de TypeScript à l'IA, Thomas Wolf (Hugging Face) anticipe une préférence des agents pour les langages fortement typés, et Simon Willison (co-créateur de Django) se dit de plus en plus convaincu par le typage fort. Evil Martians, qui a construit le benchmark officiel d'agents pour Ruby on Rails, a voulu vérifier cette affirmation avec des données plutôt que des intuitions. L'équipe a analysé des benchmarks publics portant sur de vraies issues de dépôts open source dans dix langages, complétés par 24 runs internes sur Rails (Ruby) et son portage Rust, ainsi que 104 runs d'une même application Rails en Ruby pur, en RBS et en Sorbet.

La statistique souvent citée — "94% des erreurs de compilation générées par un LLM sont des erreurs de typage", issue d'un article PLDI 2025 sur le guidage de la génération de code par un vérificateur de types — ne dit rien sur le taux de réussite des agents ; elle a été transformée, par glissement, en preuve que "le typage aide les agents". La seule comparaison directe trouvée par l'équipe va dans le sens inverse : Yusuke Endoh (core committer Ruby) a fait reconstruire un petit clone de Git par Claude Code dans 15 configurations de langages (600 runs), et a observé que les langages statiquement typés étaient 1,4 à 2,6 fois plus lents et plus coûteux — avec la réserve que la tâche était petite et que le typage statique "devrait briller à plus grande échelle".

### Les grands benchmarks : typé contre dynamique, à difficulté égale

Pour tester cette hypothèse à plus grande échelle, Evil Martians s'est appuyé sur SWE-bench Multilingual (300 tâches, 41 dépôts, neuf langages, exécutées par 13 modèles avec le même agent mini-SWE-agent en février 2026) et sur son équivalent Python, SWE-bench Verified (500 tâches, 11 des mêmes modèles). En lecture brute, les langages dynamiques l'emportent (67% contre 65%, Python culminant à 71%), mais cet écart s'explique par la composition des tâches : les langages typés comptent davantage de corrections complexes (36% contre 23%), et la moitié des correctifs Python ne dépassent pas six lignes. Une fois la difficulté neutralisée, typé et dynamique convergent tous deux vers 65%, Python vers 67%. L'écart réel se situe à l'intérieur même du groupe typé : Rust atteint 72%, Go seulement 53% — ce n'est donc pas le typage qui explique la différence. Par ailleurs, le Python en tête du classement est majoritairement non typé : Django, qui représente 231 des 500 tâches, n'utilise aucun vérificateur de types.

### TypeScript contre JavaScript : un écart d'étiquetage, pas de langage

Le cœur de la controverse porte sur la comparaison TypeScript/JavaScript. Matt Pocock (auteur de Total TypeScript) affirmait en 2025 que les agents IA utilisent les erreurs de typage de TS comme boucle de rétroaction supplémentaire, allant jusqu'à déconseiller tout usage de `.js`. Or l'étiquette "langage" d'une tâche correspond au langage du dépôt, pas nécessairement à celui du correctif réel : Preact et Svelte type-checkent leur JavaScript (donc étiquetés "JavaScript" mais avec garanties de typage), tandis que 78 des 174 correctifs "TypeScript" de Material UI dans Multi-SWE-bench ne modifient que du JavaScript pur. Sur les 823 tâches ainsi examinées dans trois benchmarks (SWE-bench Multilingual, Multi-SWE-bench, SWE-PolyBench Verified), 472 voient leur correctif réel appartenir à l'autre catégorie que celle annoncée par l'étiquette.

Après avoir réétiqueté chaque tâche selon le code effectivement modifié par le correctif de référence, et comparé à difficulté égale, le JavaScript pur obtient des scores égaux ou supérieurs dans les trois benchmarks :

| Benchmark | Correctifs TypeScript résolus | Correctifs JavaScript pur résolus | Écart (intervalle à 95%) | Configurations où TS est en tête |
|---|---|---|---|---|
| SWE-bench Multilingual, 13 modèles | 60% (13 tâches) | 62% (12 tâches) | -2 points (-21 à +19) | 5 sur 13 |
| Multi-SWE-bench, 36 configurations | 5% (79 tâches) | 8% (152 tâches) | -4 points (-7 à -1) | 3 sur 36 |
| Multi-SWE-bench, runs récents Opus 5.5 et GLM-5.2 | 51% et 55% | 61% et 62% | -10 et -8 points | 0 sur 2 |
| SWE-PolyBench, 8 soumissions | 48% (72 tâches) | 54% (110 tâches) | -6 points (-15 à +3) | 4 sur 8 |

À l'intérieur de Material UI, le seul dépôt comportant suffisamment de tâches des deux types, les scores s'équilibrent exactement.

### Le vérificateur de types est à peine consulté

Dans la configuration de base de ces benchmarks (un simple shell, sans éditeur ni serveur de langage), les agents n'exécutent `tsc` que dans 1 run TypeScript sur 10. Pour vérifier si un vrai environnement de développement change la donne, Evil Martians a refait tourner les 25 tâches JavaScript/TypeScript de SWE-bench Multilingual dans Claude Code avec Opus 5.5, avec et sans le plugin `typescript-lsp` d'Anthropic (qui exécute `typescript-language-server` et transmet les erreurs à l'agent).

Avec le plugin installé, l'agent a néanmoins continué à éditer via le shell (`sed -i`, scripts Python) dans 70 des 75 runs : le plugin ne perçoit que les modifications passées par les outils natifs d'édition de Claude Code (bug connu, non corrigé), si bien qu'il n'a jamais rien signalé. Un hook `PreToolUse` bloquant les éditions via le shell a résolu le problème : chaque run est alors passé par l'outil d'édition natif, et le serveur de langage a enfin remonté des erreurs — 23 des 39 runs TypeScript ont reçu des signalements, 184 en tout. Mais même ainsi, les remontées arrivent en différé (vérification en arrière-plan, uniquement le dernier rapport par fichier, transmis à l'étape suivante) : sur 234 rapports générés, l'agent n'en a vu que 66, la moitié ayant été remplacée avant transmission et 51 arrivant après la dernière étape de l'agent.

Résultat chiffré (médiane des runs résolus ± erreur standard) :

| | Sans plugin | Avec plugin | Avec hook | Plugin + hook |
|---|---|---|---|---|
| TypeScript, 13 tâches | 92% ± 0 | 85% ± 3 | 92% ± 0 | 77% ± 3 |
| JavaScript pur, 12 tâches | 75% ± 3 | 75% ± 3 | 75% ± 3 | 75% ± 0 |
| Runs TypeScript ayant exécuté `tsc` | 5/39 | 7/39 | 8/39 | 3/39 |
| Runs TypeScript ayant vu une erreur de type | 0/39 | 0/39 | 1/39 | 23/39 |

Voir réellement les erreurs de typage n'a donc pas amélioré les résultats ; l'installation du plugin a même été contre-productive, l'agent perdant une ou deux résolutions sur la même paire de tâches, sans jamais avoir vu d'erreur de type ni appelé l'outil du plugin — des erreurs de logique métier (par exemple, écrire `|| null` au lieu de laisser une valeur absente) expliquant ces échecs. Fait notable : TypeScript devance systématiquement le JavaScript pur dans ces runs internes (92% contre 75% sans plugin), mais le vérificateur de types n'y est pour rien puisqu'aucune erreur de type n'a été vue — l'écart tient probablement à la nature différente des dépôts testés (seulement 25 tâches issues de 7 projets).

### Ruby contre Rust : où part réellement le temps des agents

Pour observer en détail où va le temps des agents, Vladimir Dementyev, collègue d'Evil Martians, a comparé deux tâches (ajout de bots de chat à Campfire de 37signals, et construction d'une application de quiz depuis zéro) exécutées à la fois sur la version Ruby/Rails originale et sur son portage Rust (24 runs en tout). Le port Rust comporte environ 13 fois plus de code et bénéficie d'un bac à sable deux fois plus puissant, ce qui interdit toute comparaison directe Ruby/Rust, mais permet d'observer la répartition du temps.

Sur 101 étapes où un message d'erreur évoquait un type d'erreur détectable par un vérificateur de types, seules 16 se sont révélées être de véritables erreurs de typage (les autres provenant de scripts jetables, de tests échouant intentionnellement, ou de faux positifs). Corriger ces 16 erreurs a représenté moins de 1% du temps total des agents (le run le plus touché a perdu un peu moins de 2%). Côté Rust, le compilateur a bien détecté de vraies erreurs (par exemple un `match` non exhaustif signalé par le code d'erreur `E0004`), mais cela n'a coûté que moins de 1% du temps sur la tâche "greenfield" et 3% sur Campfire. Aucun run, sur aucune des deux piles technologiques, n'a échoué à cause d'une erreur de typage : tous les échecs provenaient de problèmes comportementaux (exigence manquante, contrat rompu, situation de concurrence, règle d'autorisation).

La répartition moyenne du temps par run montre que :
- La lecture de code est le poste le plus coûteux sur l'application existante : 15 minutes par run sur Rails contre 41 minutes sur le port Rust (bien plus volumineux).
- Sur l'application "greenfield", les agents Rust passent environ autant de temps à compiler qu'à tester (6 minutes chacun en moyenne).
- Les agents Rails perdent 9 minutes par run en tâches annexes ("plomberie"), la moitié en commandes interrompues par expiration du délai.

### Ruby pur contre RBS et Sorbet

Pour isoler l'effet du typage sur un même langage, Vladimir Dementyev a comparé une seule application Ruby (Fizzy, de 37signals) sur quatre fonctionnalités et quatre modèles (GPT-6.1 Sol, GPT-6 Luna, GLM-5.3 Flash, DeepSeek V4.1 Flash), en trois variantes : Ruby pur, RBS avec Steep, et Sorbet avec Tapioca. Le fichier `AGENTS.md` du projet mentionnait explicitement le vérificateur de types, et les agents s'y sont conformés : les 68 essais typés se sont tous terminés par une vérification propre.

| | Ruby pur | RBS + Steep | Sorbet + Tapioca |
|---|---|---|---|
| Essais | 36 | 33 | 35 |
| Résolus | 58% | 61% | 57% |
| Part du temps passée dans les outils de typage | aucune | 28% | 20% |
| Temps agent relatif au Ruby pur, selon le modèle | 1× | 0,9 à 1,7× | 0,8 à 1,2× |
| Erreurs de typage ayant détecté un bug non vu par les tests | aucune | aucune | aucune |

Le taux de résolution ne bouge donc pas, mais le coût en temps augmente nettement (20 à 28% du temps consommé par les outils de typage). Les agents ont surtout appris à faire taire le vérificateur plutôt qu'à corriger de vrais bugs : DeepSeek V4.1 Flash, confronté à 44-54 erreurs lors de son premier `steep check`, a lutté 21 à 28 minutes avant de simplement déclarer les signatures `untyped` jusqu'à obtenir un contrôle vert. Chaque échec de tâche relevait d'un problème de logique ou de conception, invisible pour un vérificateur de types.

### Conclusions et recommandations pratiques

Aucune donnée collectée ne montre que le typage statique améliore le taux de réussite des agents de codage ; lorsque vitesse et coût varient, c'est plutôt en défaveur du typage (ralentissement de 1,4 à 2,6× observé par Endoh, ralentissement pour trois des quatre modèles avec RBS). Ce qui pèse réellement sur le temps des agents, ce sont les éléments périphériques au code : pilotes de navigateur, chemins de ressources, configuration de frameworks — un agent a par exemple passé près de 13 minutes sur une seule vérification dans le navigateur, soit plus que la somme de toutes les erreurs de typage Ruby relevées sur douze runs Rails. Le conseil d'Evil Martians : choisir ses langages et frameworks selon ce que les agents consomment réellement comme temps (volume de code à lire, rapidité des tests, part de fonctionnalités déjà prêtes à l'emploi) plutôt que sur la base du typage ; ceux déjà engagés avec TypeScript ou Sorbet peuvent les conserver sereinement, mais ne doivent pas attendre de gains de performance d'une migration vers le typage statique dans le seul but d'aider leurs agents.

### Méthodologie et reproductibilité

Evil Martians détaille une méthodologie rigoureuse : catégorisation des étapes d'agent par règles automatiques validées par un second modèle "à l'aveugle" (accord de 63% au niveau fin, 75% au niveau des grandes catégories) ; comparaisons "à difficulté égale" obtenues en calculant le taux de résolution par niveau de difficulté puis en pondérant par la part de chaque niveau dans l'échantillon combiné ; distinction stricte entre erreurs de type réelles et fausses alertes (scripts jetables, tests volontairement en échec). L'ensemble des runs, scripts et données (24 runs Ruby/Rust, l'expérience Ruby typé, les analyses de benchmarks avec vérification des hachages SHA-256 des sources, les 100 sessions Claude Code avec logs du serveur de langage) est publié en open source (licence MIT) dans le dépôt `coding-agents-myths`, avec des scripts permettant de reproduire chaque tableau de l'article.

## Pourquoi ça compte

Cette étude invite les équipes techniques à ne pas adopter TypeScript, Sorbet ou RBS sur la seule promesse d'agents de codage plus performants : les gains de fiabilité attendus ne se matérialisent pas dans les données, alors que le coût en temps de calcul et en complexité, lui, est bien réel. Elle illustre aussi une leçon plus large pour la veille IA : les affirmations consensuelles sur les bonnes pratiques avec les agents méritent d'être vérifiées par des évaluations personnalisées plutôt qu'adoptées par confiance dans le discours ambiant.
