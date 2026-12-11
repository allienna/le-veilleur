---
title: "The bitter lesson for agent memory"
date: 2026-12-11
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fhatchery.build%2Fblog%2Fthe-bitter-lesson-for-agent-memory%3Futm_source=tldrdata/1/010001a25fa8afc7-aa8afdb9-50d2-48e8-b9a1-c8a92967fe1b-000000/atRjL1_w1buKol_LxnoH23c15yTuWgzhN3QN1Wh1PX4=452"
authors: ["Arjun Kumar"]
keywords: ["mémoire d'agent", "recherche agentique", "LLM", "benchmarks IA", "SQL", "journal d'événements"]
theme: "IA"
tone: "research"
used_in: ["2026-12-11"]
---

## Résumé
Cet article de Hatchery (Arjun Kumar) soutient que les systèmes de mémoire d'agents fortement conçus à la main (encodage en graphes, vecteurs, résumés, consolidation) perdent de l'information précieuse par rapport à une approche minimaliste consistant à laisser l'agent exécuter directement des requêtes SQL et des recherches FTS5 sur son propre journal d'événements brut et immuable. Testée sur cinq benchmarks (DolphinBench, LongMemEval V1/V2, BEAM, Continual Learning Bench) avec les familles de modèles OpenAI et Anthropic, cette approche "sans mémoire spécialisée" égale ou dépasse des systèmes comme Mem0, Supermemory ou Graphon, à une fraction du coût, et ses performances s'améliorent avec l'intelligence du modèle. La consolidation de type "dreaming" (wikis générés en arrière-plan) aide les modèles faibles mais n'apporte plus rien, voire nuit légèrement, sur les modèles les plus puissants. Les auteurs proposent enfin une architecture à trois niveaux (cache chaud, index, journal brut) qui diffère la compression de l'information jusqu'au moment de la requête plutôt que de la faire a priori.

## Points clés
- Thèse centrale : la « leçon amère » de Sutton s'applique à la mémoire d'agent — la recherche agentique (SQL + FTS5) sur des journaux bruts surpasse les systèmes de mémoire spécialisés conçus à la main.
- Cadre d'analyse : tout système de mémoire se décompose en encodage, consolidation et récupération, chacun pouvant fonctionner en boucle ouverte ou fermée ; comparaison de Mem0, Supermemory, Mastra, Codex, Letta et Claude.
- Résultats chiffrés : sur DolphinBench, 85,7 % à 4,73 $ contre Graphon à 84,0 % pour 11,84 $ et Mem0 à 70,7 % pour 96,21 $ ; tête de classement également sur LongMemEval et BEAM jusqu'à 10M tokens.
- La consolidation (« dreaming »/wiki) aide les modèles faibles ou intermédiaires mais n'apporte plus de gain, voire nuit légèrement, sur les modèles les plus puissants (Opus 5.5, GPT-6.1 Terra).
- Proposition architecturale : une hiérarchie à trois niveaux (L0 cache chaud, L1 index à fort « information scent », L2 journal brut immuable), inspirée de la hiérarchie mémoire des ordinateurs.
- Limite reconnue : cette approche consomme plus de calcul d'inférence par tour, donc pas forcément adaptée aux applications utilisateur sensibles à la latence.

## Analyse approfondie
Dans *Memento* de Christopher Nolan, Leonard Shelby doit accomplir une tâche en apparence impossible : retrouver l'homme qui a tué sa femme, malgré l'amnésie antérograde causée par un coup à la tête. Pour maintenir un contexte alors que sa mémoire se réinitialise sans cesse, il utilise des polaroids, des notes et des tatouages.

Cela rappelle la façon dont nous concevons la mémoire des agents. Les modèles souffrent d'une amnésie antérograde. Ils ne peuvent pas former de souvenirs à long terme, et leur représentation du monde est figée à une date de coupure d'entraînement. Pour maintenir le contexte entre les sessions, nous construisons des systèmes de mémoire qui encodent et récupèrent des informations issues du passé.

Mais de combien d'ingénierie un système de mémoire a-t-il réellement besoin ? Richard Sutton affirmait dans *The Bitter Lesson* (« la leçon amère ») que les méthodes générales telles que la recherche (search) et l'apprentissage (learning) surpassent les systèmes construits à partir de connaissances humaines spécifiques à un domaine.

Nous avons constaté que cela se vérifie également pour la mémoire des agents.

Permettre à un agent d'exécuter des requêtes SQL et de rechercher dans son propre journal d'événements (event log) bat ou égale des systèmes de mémoire spécialisés sur tous les grands benchmarks de mémoire, et cela s'améliore avec l'intelligence du modèle.

Nous soutenons que les systèmes de mémoire perdent des informations précieuses et pertinentes pour la tâche lors de la compression. À l'inverse, la recherche agentique sur un journal d'événements diffère la compression jusqu'au moment de la requête. Nous proposons une conception de systèmes de mémoire visant à maximiser la valeur épistémique de la recherche dans les événements passés, en utilisant une hiérarchie de vues dérivées au-dessus d'un journal d'événements immuable.

### Un panorama des systèmes de mémoire

Anthropic a récemment décrit la mémoire comme la connaissance qu'un agent acquiert de son expérience et conserve entre les sessions. La théorie de l'information nous offre une perspective plus précise : la mémoire est une information issue du passé qui réduit l'incertitude sur le futur. Un *système de mémoire* est ce qui *encode*, *consolide* et *récupère* cette information.

Des décennies de recherche en neurosciences cognitives nous offrent un cadre systématique pour comprendre les systèmes de mémoire : encoder, consolider et récupérer l'expérience.

Au sein de chaque processus, on peut en outre classer les systèmes selon qu'ils fonctionnent en boucle ouverte (open-loop) ou en boucle fermée (closed-loop). En théorie du contrôle, les systèmes en boucle fermée agissent, mesurent leurs sorties et ajustent leurs entrées pour réduire les erreurs. Les systèmes en boucle ouverte sont plus rigides : ils agissent selon des commandes et des modèles prédéfinis, sans s'ajuster au retour (feedback).

#### Encoder l'expérience

L'objectif de l'encodage est d'extraire de l'information de l'expérience vers une représentation qui réduit l'incertitude lors d'une tâche future *inconnue*. Le diagramme suivant illustre cela dans le contexte d'une boucle d'agent typique.

Les principales formes de stockage de mémoire sont les embeddings vectoriels, les graphes et ontologies, ou les résumés et notes. Les systèmes en boucle ouverte utilisent des conditions et des modèles de domaine conçus à la main pour décider quand écrire dans le magasin de mémoire. Mem0, Supermemory et Mastra en sont des exemples.

Supermemory regroupe par défaut plusieurs tours de façon asynchrone, avec une extraction optionnelle par tour. Les faits extraits sont encodés dans des graphes temporels. Dans Mem0, le harnais envoie chaque nouveau tour à un modèle d'extraction qui en distille des faits atomiques, ensuite transformés en embeddings dans un magasin vectoriel.

La compaction (compaction) pourrait elle aussi être vue comme une forme d'encodage de mémoire. Elle se déclenche aux limites de la fenêtre de contexte et extrait, d'une fenêtre de contexte vers la suivante, les informations pertinentes pour l'objectif.

À l'inverse, les systèmes en boucle fermée utilisent l'agent lui-même pour mettre à jour les informations du magasin de mémoire via des appels d'outils (tool calls). Cela implique des coûts et une latence variables, puisque cela ajoute du calcul d'inférence au sein même d'un tour.

En pratique, des systèmes comme Claude, Codex et Letta adoptent une approche hybride. Lors de tâches sensibles à la latence, les agents utilisent des outils shell et fichiers génériques pour effectuer de petites mises à jour en boucle fermée de leur magasin de mémoire. Pendant les temps morts entre les interactions, des cycles de consolidation et de nettoyage plus profonds s'exécutent en arrière-plan sous forme de processus en boucle ouverte.

#### Consolider l'expérience

L'objectif de la consolidation est d'améliorer une représentation de mémoire déjà encodée afin d'optimiser la récupération lors d'une tâche future *inconnue*. Notez le contraste avec l'encodage, qui se concentrait sur l'extraction d'information.

En clin d'œil à son parallèle dans le cerveau, des chercheurs de Letta ont introduit le terme de « sleep time compute » (calcul en temps de sommeil) pour décrire ce processus.

Claude, Codex et Letta utilisent différentes variantes de consolidation de mémoire. Par exemple, les agents gérés par Claude utilisent les périodes d'inactivité entre les interactions pour réfléchir sur le passé et mettre à jour leur magasin de mémoire, un processus qu'ils décrivent comme du « dreaming » (rêver). Leur blog propose un excellent compte rendu de leur approche et de leurs résultats.

Codex résume de façon asynchrone les sessions passées inactives dans des fichiers markdown au sein d'un répertoire `/memories`, liés à leurs transcriptions brutes. Ce répertoire contient aussi un fichier markdown de synthèse avec des informations sur l'utilisateur et un index classé vers les résumés de session.

Dans le contexte de la consolidation, un système en boucle fermée utiliserait activement le retour d'expériences passées pour améliorer le magasin de mémoire. Par exemple, une approche consiste à créer des variantes d'un magasin de mémoire et à les tester itérativement sur différents points de contrôle (checkpoints) pour évaluer les résultats. La variante produisant le moins d'erreurs est alors promue.

#### Récupérer l'expérience

L'objectif de la récupération est de trouver, parmi le passé, des informations pertinentes pour la tâche afin de réduire l'incertitude pour une requête *connue*.

Les systèmes en boucle ouverte récupèrent de l'information sans répondre à un retour. Par exemple, Mem0 interroge le magasin à partir de la requête courante et injecte les `top_k` résultats correspondants dans le contexte. La mémoire observationnelle de Mastra et sa compaction sont d'autres exemples où le harnais résume l'historique et le pousse dans le contexte sans retour.

À l'inverse, la bibliothèque de journaux de Tardigrade utilise une approche de récupération en boucle fermée. Elle permet à un agent d'interroger son propre journal d'événements et d'exécuter une recherche FTS5 sur les événements jusqu'à obtenir suffisamment d'informations pertinentes pour la tâche. Cette conception sera détaillée plus loin dans la section consacrée au dispositif expérimental.

Letta est un autre excellent exemple de système en boucle fermée. En plus d'obtenir du contexte à partir d'un magasin de mémoire sauvegardé sous forme de dépôt git via des outils shell, les agents Letta peuvent directement modifier leur prompt système en éditant des fichiers markdown dans le répertoire dédié `/system`.

#### Résumé

| Système | Magasin | Encodage | Consolidation | Récupération |
|---|---|---|---|---|
| **Compaction** | Résumé de point de contrôle | Boucle ouverte (résumé à la limite de contexte) | Aucune | Boucle ouverte (résumé préfixé) |
| **Mastra** | Résumé daté | Boucle ouverte (`observer`) | Boucle ouverte (`reflector`) | Boucle ouverte (résumé préfixé) |
| **Mem0** | Vecteurs de faits atomiques | Boucle ouverte (extraction par tour) | Aucune | Boucle ouverte (recherche `top_k`) |
| **Supermemory** | Faits + graphe temporel | Boucle ouverte (extraction par lot) | Boucle ouverte (dreaming en arrière-plan) | Boucle ouverte (profil + recherche hybride) |
| **Codex** | Résumés + transcriptions brutes | Boucle ouverte (résumés de rollout en inactivité) | Boucle ouverte (index de session racine) | Hybride (résumé en boucle ouverte + lectures en boucle fermée) |
| **Letta / Claude** | Fichiers git ou wiki lié | Boucle fermée (outils shell / fichiers) | Boucle ouverte (sleep / dreaming) | Boucle fermée (fichiers épinglés + recherche agentique) |
| **Journaux bruts** | Journal d'événements immuable | Aucun (ajout seul) | Aucune | Boucle fermée (FTS5 + SQL agentiques) |

### Dispositif expérimental

#### Système de mémoire

Pour cette recherche, nous voulions déterminer la quantité d'ingénierie réellement nécessaire à un système de mémoire. Si la leçon amère se vérifie, des systèmes plus simples qui exploitent davantage les capacités du modèle devraient surpasser les systèmes conçus à la main.

Dans cette optique, nous avons testé un système de mémoire sans aucune étape d'encodage ni de consolidation. Pour la récupération, nous avons laissé l'agent exécuter des requêtes SQL et des recherches FTS5 sur son propre journal d'événements. Le code complet de notre dispositif est disponible ici.

Nous avons utilisé deux variantes principales du système, selon le benchmark testé. Certains benchmarks utilisaient du contexte réparti sur plusieurs sessions, d'autres se limitaient à une seule session.

Pour les benchmarks utilisant du contexte à travers plusieurs sessions, l'agent disposait d'une bibliothèque Tardigrade lui donnant accès à toutes les sessions passées. Elle exposait quatre outils :

| Outil | Description |
|---|---|
| `sessions_list` | Liste les sessions passées avec leurs identifiants, dates et nombre de tours, avec un filtrage optionnel par date. |
| `sessions_search` | Exécute une recherche plein texte SQLite FTS5 sur l'ensemble des sessions passées, renvoyant des extraits classés avec identifiants de session et index de tour. |
| `sessions_read` | Lit une fenêtre de tours verbatim (de `fromSeq` à `toSeq`) directement depuis la base SQLite d'une seule session. |
| `sessions_query` | Exécute des requêtes SQL en lecture seule sur l'index global des sessions (tables `sessions` et `turns`). |

Pour les benchmarks utilisant du contexte au sein d'une seule session, l'agent utilisait la bibliothèque `log`, qui expose trois outils. Dans les deux variantes, l'outil de recherche permet à l'agent d'exécuter une recherche FTS5 sur le journal d'événements, et l'outil de requête lui permet d'exécuter des requêtes SQL.

| Outil | Description |
|---|---|
| `describe` | Inspecte les types d'événements, les schémas de champs et des exemples d'enregistrements dans le journal d'événements. |
| `search` | Exécute une recherche plein texte SQLite FTS5 sur les événements du journal, renvoyant des extraits classés. |
| `query` | Exécute des requêtes SQL en lecture seule directement sur le journal d'événements. |

Nous avons calqué notre dispositif de dreaming sur l'approche d'Anthropic : après chaque tâche, et avant la suivante, nous avons exécuté une boucle de réflexion permettant à un agent « rêveur » de créer des notes et un wiki à partir du journal d'événements et du retour sur la tâche.

| Outil | Rôle | Description |
|---|---|---|
| `wiki_list` | Les deux | Liste les titres et résumés des pages du wiki. |
| `wiki_read` | Les deux | Lit une page wiki markdown ainsi que ses liens et ses citations de sources du journal. |
| `wiki_search` | Les deux | Recherche dans les pages du wiki via une recherche plein texte SQLite FTS5. |
| `wiki_links` | Les deux | Parcourt les liens sortants et les rétroliens (backlinks) d'une page wiki. |
| `wiki_note` | Agent de tâche | Attache une courte note à un événement du journal, destinée à l'agent rêveur. |
| `wiki_notes` | Rêveur | Lit les notes attachées aux événements du journal sur une plage de séquences. |
| `wiki_write` | Rêveur | Crée ou remplace une page wiki avec ses liens et ses citations de sources du journal. |
| `wiki_set_index` | Rêveur | Publie la liste ordonnée des pages de rubriques de premier niveau injectées dans le contexte. |

#### Benchmarks

En nous inspirant des sciences cognitives, nous classons les tests de mémoire en deux catégories : rappel (recall) et transfert (transfer). Le rappel teste si un agent peut récupérer verbatim des informations issues d'événements passés, tandis que le transfert teste s'il peut appliquer à une nouvelle situation des règles ou concepts généraux appris de ces événements.

Les benchmarks de mémoire fournissent généralement un historique de conversations utilisateur-assistant ou de trajectoires de tâches d'agent, et évaluent le rappel ou le transfert sur ce passé. Pour cette recherche, nous avons choisi cinq benchmarks couvrant différents types, tailles et tests d'historique :

| Benchmark | Historique | Taille / Portée | Tests | Dispositif |
|---|---|---|---|---|
| **DolphinBench** | Conversations | 600 tâches (~500K tokens) | Rappel et transfert de préférences | `log` |
| **LongMemEval V1** | Conversations multi-sessions | S (~115K) et M (~1,5M), 500 questions chacun | Rappel épisodique | `sessions` |
| **LongMemEval V2** | Trajectoires web et entreprise | Petit (451 questions, avec captures d'écran) | Rappel sémantique et procédural | `sessions` |
| **BEAM** | Longs fils de conversation | 100K, 500K, 1M, 10M tokens | Rappel à long horizon | `log` |
| **Continual Learning Bench** | Trajectoires SQL avec état | 40 épisodes (`database_exploration`) | Transfert entre sessions | `sessions` (+ volet `wiki`) |

Nous avons ajusté nos prompts pour BEAM-100K, 500K, 1M à partir de 20 questions issues du jeu de données BEAM-100K, car les grilles de notation ne sont pas évidentes à déduire des questions seules. Nous avons constaté que cela correspond à la façon dont les autres systèmes font tourner leurs benchmarks.

Pour comparer la variation des scores selon l'intelligence du modèle, nous avons mené ces tests sur trois modèles de la famille de modèles de pointe d'OpenAI : GPT-6.1 Sol, GPT-6.1 Terra et GPT-6 Luna. Pour le Continual Learning Bench, nous avons également inclus la famille de modèles de pointe d'Anthropic : Opus 5.5, Sonnet 5.5 et Haiku 5.5, afin de comparer nos résultats à ceux d'Anthropic.

Un exemple de tâche issue de DolphinBench, qui teste le rappel et le transfert de préférences, se présente ainsi :

Un exemple de tâche issue du Continual Learning Bench, qui teste le transfert de connaissances entre sessions, se présente ainsi :

### Résultats

#### La recherche agentique bat les systèmes spécialisés

Laisser un agent exécuter des requêtes SQL et des recherches FTS5 sur des journaux d'événements bruts établit la frontière de Pareto en matière de coût et de précision, battant ou égalant à la fois l'apprentissage en contexte pur (ICL) et les systèmes de mémoire spécialisés.

Sur DolphinBench, en utilisant le modèle GPT-5.6 Luna du classement, l'approche par journaux bruts obtient 85,7 % pour 4,73 $, dépassant Graphon (84,0 % pour 11,84 $) à moins de la moitié du coût, et surpassant des magasins de mémoire comme Mem0 (70,7 % pour 96,21 $) pour un vingtième du coût. Elle arrive également en tête sur LongMemEval V1 (94,6 % sur S, 92,2 % sur M) et sur les quatre tailles de contexte de BEAM, jusqu'à 10M tokens.

Sur LongMemEval V2, notre système obtient 79,8 %, juste derrière AgentRunbook-C à 81,2 %, qui utilise lui aussi une recherche agentique sur des transcriptions brutes (`grep` sur des fichiers plutôt que SQL sur des événements).

#### La recherche agentique s'améliore avec l'intelligence

Toutes choses égales par ailleurs, les scores s'améliorent avec la capacité du modèle sur chaque benchmark. Sur DolphinBench, passer de GPT-6 Luna à GPT-6.1 Terra puis GPT-6.1 Sol fait grimper la précision de 87,2 % (2,47 $) à 90,5 % (20,32 $) puis 93,8 % (36,38 $), dépassant l'apprentissage en contexte pur à 500K pour chaque palier de modèle, et cela pour environ un dixième du coût.

L'avantage des modèles plus puissants augmente avec la taille du contexte. Passer de GPT-6 Luna à GPT-6.1 Sol ajoute +6,4 points sur BEAM-100K, +9,9 points sur BEAM-1M, et +13,8 points sur BEAM-10M (de 53,2 % à 67,0 %), et passe de +8,8 points sur LongMemEval V1-S à +10,8 points sur V1-M. Les modèles plus puissants sont meilleurs pour écrire des requêtes SQL, ce qui se traduit directement par de meilleurs scores de rappel.

#### Le dreaming n'apporte aucun gain par rapport aux journaux sur les modèles puissants

Sur la suite `database_exploration` du Continual Learning Bench (40 épisodes SQL avec état, incluant une migration de schéma en cours de parcours), les journaux bruts seuls font à peu près doubler la base de référence sans état sur les modèles de pointe, faisant passer la récompense moyenne de 0,422 à 0,768 sur Opus 5.5 et de 0,282 à 0,727 sur GPT-6.1 Terra.

Ajouter une consolidation wiki en temps de sommeil aide les modèles plus petits ou intermédiaires (+0,227 sur Sonnet 5.5, +0,134 sur Haiku 5.5, et +0,118 sur GPT-6 Luna), se réduit à +0,039, dans la marge de variation d'une exécution à l'autre, sur GPT-6.1 Sol, et disparaît sur les modèles les plus puissants (-0,004 sur GPT-6.1 Terra et -0,011 sur Opus 5.5). Les wikis servent d'échafaudage pour les modèles plus faibles, tandis que les modèles plus puissants reconstruisent mieux ce dont ils ont besoin directement à partir du journal d'événements brut.

### Discussion

#### Différer la compression jusqu'au moment de la requête

L'encodage et la consolidation dans les systèmes de mémoire compressent les événements bruts dans un magasin, dans le but de réduire l'incertitude pour de futures requêtes lors de la récupération. Cependant, cette approche perd des informations précieuses en essayant de deviner les requêtes futures.

À l'inverse, la recherche agentique sur un journal d'événements diffère la compression de l'information jusqu'au moment de la requête. À mesure que les capacités des modèles augmentent, ils deviennent meilleurs pour trouver directement, dans les journaux bruts, l'information pertinente pour la tâche.

Par exemple, une des tâches du Continual Learning Bench consiste à chercher dans une base de données d'inventaire de magasin l'écart moyen du prix de l'électronique. Le piège est que la table pertinente comporte trois colonnes de prix après la migration : `prc`, `prc_usd`, et `prc_v2`.

Sonnet 5.5, même avec les journaux et le wiki de dreaming, utilise quatre requêtes en base et donne une mauvaise réponse. Ses notes n'avaient pas enregistré la bonne colonne à consulter après la migration pour cette requête précise, et il finit par deviner une réponse erronée.

Pendant ce temps, Opus 5.5, avec les journaux bruts, trouve la réponse en une seule requête. Il recherche « electronics price » dans le journal d'événements, repère `items_g2` et `prc_v2` autour des positions d'événements 67-68. Il exécute ensuite une requête (`"SELECT ... FROM events WHERE position >= 76 OR record LIKE '%prc_v2%'"`) pour lire exactement la fin post-migration. Il obtient ensuite la bonne réponse en une seule requête en base :

```
SELECT
   COUNT(*),
   AVG(prc_v2) / 100.0 AS avg_d,
   AVG(ABS(prc_v2 - (SELECT AVG(prc_v2) FROM items_g2 WHERE prc_v2 > 0))) / 100.0 AS mad
 FROM items_g2
 WHERE prc_v2 > 0;
```

L'article de Letta sur le sleep time compute a constaté des résultats similaires. Ils ont découvert que le précalcul hors ligne d'un magasin de mémoire aidait surtout lorsque les requêtes étaient prévisibles à partir du contexte. Lorsque les requêtes sont difficiles à prévoir, ils concluent que le calcul au moment du test (test-time compute) est préférable. Ils ont également constaté que, sur Stateful GSM-Symbolic et sur leur benchmark agentique SWE-Features, le calcul standard au moment du test sur contexte brut surpassait les magasins précalculés lorsqu'on disposait de budgets de calcul au moment du test plus élevés.

#### Maximiser la valeur épistémique de la recherche

Cela signifie-t-il que nous n'avons pas besoin de systèmes de mémoire du tout ? Si laisser un modèle rechercher dans le journal d'événements à chaque requête pourrait en principe conduire à de meilleures performances, cela n'est pas forcément pratique pour toutes les tâches. Pour les applications orientées utilisateur où la latence compte, on souhaite souvent réduire le calcul d'inférence au sein des tours.

L'inférence active (active inference) nous offre un cadre utile pour penser les systèmes de mémoire et les optimiser. Le « epistemic foraging » (butinage épistémique) désigne la recherche active d'information dans des systèmes en boucle fermée (comme la recherche agentique) afin de réduire l'incertitude sur le monde. La valeur épistémique est la réduction attendue de l'incertitude liée à la tâche qu'offre une action donnée.

L'objectif d'un magasin de mémoire est de maximiser la valeur épistémique de la recherche sur un journal d'événements. Il existe deux façons d'y parvenir : éliminer les sauts de recherche pour les informations fréquemment consultées en les mettant en cache, et réduire les sauts nécessaires pour tout le reste en augmentant l'« information scent » (le parfum informationnel, ou indice de pertinence).

##### La mémoire comme cache sur les événements passés

Une façon de réduire le coût de la recherche d'événements consiste à mettre en cache les informations fréquemment consultées. Cela pourrait être vu comme une vue matérialisée d'une recherche fréquente, permettant d'accéder à l'information pertinente en zéro saut.

Prenons par exemple le cas d'un assistant personnel qui gère les tâches quotidiennes d'un utilisateur. Savoir où réside l'utilisateur peut être une information utile, potentiellement révélée au fil d'événements de conversation.

Il serait coûteux de toujours rechercher dans le journal d'événements pour toute tâche future nécessitant la localisation de l'utilisateur (par exemple, définir le fuseau horaire lors de la prise d'un rendez-vous). Dans ce cas, la localisation de l'utilisateur pourrait être mise en cache, avec une référence aux événements dont elle a été dérivée, et stockée dans la fenêtre de contexte.

Lorsqu'un nouvel événement contredit ce qui est stocké en cache (par exemple, l'utilisateur déménage), celui-ci peut être invalidé et relié au nouvel événement. Cette conception permet aussi des schémas plus sophistiqués, comme l'invalidation de certaines informations lors de la survenue d'un événement donné (par exemple, invalider après une certaine période de temps).

On observe une contrainte similaire dans l'architecture des transformeurs. Les couches d'attention linéaire compressent les tokens passés dans une matrice d'état de taille fixe avant que les requêtes futures ne soient connues. L'auto-attention complète conserve l'historique complet des clés-valeurs (KV) et attend qu'une requête arrive pour y porter attention. Des modèles hybrides comme Kimi K3 utilisent l'attention linéaire pour la vitesse, soutenue par des couches d'attention complète pour un rappel exact.

##### La mémoire comme index sur les événements passés

L'« information scent » désigne les indices proximaux qu'un chercheur peut utiliser pour trouver l'information qu'il souhaite. Un indice de pertinence élevé réduit le coût de l'information en réduisant le nombre de sauts nécessaires pour l'atteindre. Un indice de pertinence élevé prévient aussi la classe de problème où un agent abandonne sa recherche trop tôt.

Les extraits de recherche FTS5, les résultats de requêtes et les noms de tables sont des exemples d'indices de pertinence. En plus de ceux-ci, des résumés d'épisodes logiques dans les journaux d'événements pourraient aussi servir d'index. L'organisation hiérarchique de Codex, avec un résumé de mémoire et des résumés de session reliés aux sessions brutes, est un exemple de cette approche.

##### Un système de mémoire fidèle à la leçon amère

Nous proposons une conception de système de mémoire construite comme une hiérarchie de vues dérivées au-dessus d'un journal d'événements immuable. Remarquez comme elle reflète la hiérarchie mémoire d'un ordinateur, du cache CPU rapide et petit jusqu'à la RAM puis au disque.

**L0 (cache chaud)** : vues matérialisées, zéro saut. Dimensionné selon la fréquence d'accès.

**L1 (index)** : pointeurs à forte valeur de pertinence vers le journal d'événements, un saut.

**L2 (journal d'événements)** : source de vérité sans perte, capacité illimitée.

Cet essai n'approfondit pas la mise en œuvre de cette approche ni ses performances. Ce sera l'objet d'un prochain article.

### Conclusion

Si le Shelby de Nolan avait eu accès à chaque image de sa vie enregistrée et stockée sous forme de vidéo, il aurait peut-être eu intérêt à rechercher dans ces enregistrements pour atteindre ses objectifs.

En concevant des systèmes de mémoire pour les agents, nous avons repris certaines des contraintes implicites des systèmes biologiques, qui sont limités en ressources et organisés pour tirer le meilleur parti de l'espace disponible. Les événements sensoriels bruts sont éphémères et ne peuvent pas être consultés à nouveau. Par conséquent, chaque événement doit être encodé sous une forme compressée, puis décodé et consolidé plus tard.

Les mêmes contraintes ne s'appliquent pas aux ordinateurs, où nous disposons d'un espace de stockage pratiquement illimité pour les événements survenant durant la vie d'un agent. Les systèmes de mémoire devraient se concentrer sur la réduction du coût de la recherche au sein d'un journal d'événements immuable.

**ps :** Si vous construisez ou évaluez des systèmes de mémoire d'agent et souhaitez exécuter des benchmarks personnalisés sur vos propres tâches et traces, essayez Hatchery.

#### Citer cet article

```
@article{the-bitter-lesson-for-agent-memory,
  title = {The bitter lesson for agent memory},
  author = {Arjun Kumar},
  year = {2026},
  url = {https://hatchery.build/blog/the-bitter-lesson-for-agent-memory},
  date = {2026-12-02}
}
```

## Pourquoi ça compte
Pour une veille IA, cet article challenge une tendance d'ingénierie dominante (frameworks de mémoire complexes à base de graphes, vecteurs ou résumés) en montrant qu'avec des modèles suffisamment capables, une recherche agentique brute sur un simple journal d'événements peut être à la fois plus performante et nettement moins chère. C'est un signal important à suivre pour quiconque conçoit des architectures d'agents à mémoire longue durée, car il suggère que l'investissement d'ingénierie devrait se déplacer vers l'indexation et le cache plutôt que vers la compression a priori.
