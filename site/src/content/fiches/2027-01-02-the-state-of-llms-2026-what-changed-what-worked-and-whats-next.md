---
title: "The State of LLMs 2026: What Changed, What Worked, and What’s Next"
date: 2027-01-02
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fmagazine.sebastianraschka.com%2Fp%2Fthe-state-of-llms-2026%3Futm_source=tldrai/1/010001a2d19efb2c-a2bc33a0-2077-4cc9-b62a-4daba3c43f6e-000000/snuEtsBEQDAZ31oI2FsvjYL7S9UnxsEeb6lNtXXV_ow=452"
canonical_url: "https://magazine.sebastianraschka.com/p/the-state-of-llms-2026"
authors: ["Sebastian Raschka"]
keywords: ["modèles à poids ouverts", "architecture des LLM", "cache KV", "post-entraînement", "modèles de décision", "harnais d'agents"]
theme: "IA"
tone: "opinion"
used_in: ["2027-01-02"]
---

## Résumé
Dans son bilan annuel, Sebastian Raschka soutient que les LLM ont progressé en 2026 sur tous les fronts à la fois : architecture, pré-entraînement, apprentissage par renforcement, temps de calcul à l'inférence et harnais d'agents. Les meilleurs modèles à poids ouverts suivraient les modèles propriétaires avec trois à six mois de retard, pour un coût d'usage parfois bien inférieur. Les nouveautés d'architecture visent surtout à économiser mémoire et calcul, et les contextes d'un million de tokens se généralisent. Pour 2027, Raschka attend un écart stable, une forte percée des transformers bouclés et une place durable pour les modèles de décision.

## Points clés
- 98 sorties majeures à poids ouverts recensées en 2026, avec un écart estimé à 113 jours pour Kimi K3.1 Pro au 23 décembre.
- Sur 110 architectures étudiées, 72 utilisent l'attention à requêtes groupées et environ trois sur quatre un mélange d'experts ; les hybrides récurrents atteignent 40 % au second semestre.
- Le volume médian de pré-entraînement déclaré passe de 14,8 à 18,8 billions de tokens, sur un échantillon partiel.
- Les modèles de décision, des classifieurs généralistes peu coûteux, ont été adoptés par presque tous les grands acteurs.
- Prédiction vérifiable : 30 à 50 % des modèles ouverts du second semestre 2027 réutiliseront des blocs en boucle.

## Analyse approfondie
### La mémoire par token commande l'architecture

Le constat le plus parlant de ce bilan est presque conservateur : qui a compris GPT-2 reste bien armé. La plupart des nouveautés s'attaquent à un même poste de dépense, le cache KV. Pour ne pas tout recalculer à chaque mot généré, un modèle conserve des représentations (clés et valeurs) des tokens précédents, et ce cache grossit avec la longueur du contexte.

Trois voies le réduisent. L'attention à requêtes groupées (GQA) fait partager les mêmes clés et valeurs à plusieurs têtes d'attention : Muse Glimmer 1.5, avec 32 têtes de requête pour 2 têtes de clés, divise ainsi son cache par 16. L'attention latente multi-têtes (MLA), venue de DeepSeek, ne stocke qu'un vecteur compressé dont les clés et valeurs sont ensuite reconstituées. Les hybrides récurrents remplacent une partie du cache par une mémoire de taille fixe, mise à jour au fil de la lecture. Des variantes limitent en plus les tokens consultés, soit aux plus récents, soit à ceux qu'un petit module juge les plus pertinents.

L'enjeu dépasse la machine locale. Les poids d'un modèle hébergé ne sont chargés qu'une fois, mais chaque agent actif a son cache. À 128 000 tokens de contexte, gagner 8 Kio par token libère 1 Gio par agent, soit 100 Gio pour cent agents. C'est aussi ce qui rend praticables les fenêtres d'un million de tokens, devenues majoritaires parmi les modèles du second semestre. Raschka précise qu'une telle fenêtre annoncée ne garantit pas une exploitation homogène : la recherche d'information peut se dégrader sur les longs contextes.

Ces pourcentages proviennent d'une galerie tenue par Raschka, qui retient les architectures jugées notables. Ils décrivent ce que les laboratoires publient, pas ce qui est réellement déployé.

### Un écart de quelques mois, mesuré avec une règle élastique

Pour chiffrer le retard des modèles ouverts, Raschka cherche depuis quand un modèle propriétaire offrait un score au moins égal sur l'Artificial Analysis Progress Index. Pour Kimi K3.1 Pro, l'équivalent est Claude Fable 5.1, sorti le 1er septembre : 64 jours à la publication des poids, 113 au 23 décembre faute de meilleur modèle ouvert entre-temps. Le chiffre grandit donc mécaniquement entre deux sorties. DeepSeek V4.1 Flash, presque au même niveau, affiche 152 jours à la même date. La fourchette de trois à six mois résume correctement ces calculs, mais elle dépend d'un indice agrégé. L'hypothèse d'un écart réel de six à neuf mois, en comptant les modèles internes d'OpenAI et d'Anthropic, est présentée comme une simple intuition.

L'argument économique est concret : à score arrondi identique sur le Coding Agent Index (49), une tâche coûte 0,43 $ avec DeepSeek contre 2,94 $ avec Kimi. Chaque modèle était cependant évalué avec son propre agent. Or un autre graphique de l'article montre que GPT-6 Luna et GLM-5.3-Flash sont séparés de 18,4 points dans Devin CLI et de 1,9 point seulement dans Codex. Un classement de modèles ne vaut donc guère hors du harnais, c'est-à-dire de la couche qui gère outils et contexte, dans lequel il a été établi. Une équipe a intérêt à comparer les couples modèle-harnais sur ses propres tâches.

### Des progrès que plusieurs leviers se disputent

La paire GLM-5.2 et GLM-5.3, construite sur le même modèle de base, isole l'effet du post-entraînement. Sur DeepSWE, pousser l'effort de raisonnement de GLM-5.2 au maximum ajoute 7,5 points, puis passer à GLM-5.3 en ajoute 25,2. Raschka signale que Z.ai a par ailleurs porté la limite de temps de deux à six heures dans ses propres mesures, une variable à garder en tête.

Côté pré-entraînement, la preuve vient d'OpenAI : la perte sur une partie de son propre code serait tombée de 0,89 à 0,76 en un an, contre 0,99 à 0,89 sur les trois années précédentes. Raschka y voit l'absence de plafond. La donnée reste celle d'un fournisseur, sur un corpus privé, et la perte n'est qu'un indicateur imparfait des capacités, ce que l'article reconnaît.

Les transformers bouclés repassent la sortie d'un groupe de couches dans les mêmes couches : Nanbeige 4.2 3B atteint ainsi une profondeur effective de 44 blocs avec 22 jeux de poids. Le 11 septembre, [Raschka jugeait ce mécanisme probablement secondaire dans le raccourcissement des raisonnements visibles de GPT-6 Astra](https://allienne.fr/le-veilleur/fiches/2026-09-11-gpt-6-astra-looped-transformers-and-hidden-reasoning/). Le nouveau texte lui accorde davantage : plus de calcul par token signifie moins de tokens de réflexion. L'appui est un test sur un checkpoint d'Inkling et les 500 problèmes de MATH-500, où boucler réduit ces tokens et améliore l'exactitude. Un modèle et un banc mathématique ne suffisent pas à généraliser. La prédiction d'adoption est ambitieuse : cinq modèles bouclés seulement au second semestre 2026, alors qu'il en faudrait au moins 19 un an plus tard.

### Le retour du classifieur, entre commodité et preuve

Un modèle de décision reçoit un texte et une liste d'options, puis renvoie un choix assorti de probabilités, sans rédiger de réponse. Son intérêt est de fonctionner sans réglage spécifique sur des tâches très différentes, du tri de courriels à Tetris. Raschka rapporte 561 requêtes à Jev pour moins de 3 cents, lors d'un tri de factures.

L'article présente ces probabilités comme calibrées, c'est-à-dire fidèles à la fréquence réelle des bonnes réponses, sans le mesurer. Le 22 octobre, [un test de Hamel Husain sur 98 traces d'agent](https://allienne.fr/le-veilleur/fiches/2026-10-22-how-to-use-decision-models-for-evals-hamels-blog/) montrait que plusieurs modèles de ce type estimaient mal le risque et que le seuil par défaut de 0,50 était rarement optimal. Raschka note aussi qu'un classifieur spécialisé peut faire mieux sur une tâche étroite. Le 7 novembre, [Airbnb le chiffrait en production](https://allienne.fr/le-veilleur/fiches/2026-11-07-frontier-quality-at-1-of-the-cost-a-production-benchmark-of-llm-classifiers/) : un petit modèle affiné atteignait un F1 de 0,902 en 35 ms médianes, au niveau des meilleures API propriétaires et bien plus vite. La généralité sert à démarrer ; à fort volume, l'entraînement dédié reste à évaluer.

Le bilan élargit enfin l'intérêt des poids ouverts au-delà du prix : ils protègent du retrait d'un modèle et des refus d'un fournisseur, Raschka citant les restrictions annoncées par Anthropic sur l'aide au pré-entraînement. Cette assurance dépend toutefois du maintien des publications, que des projets réglementaires américains et chinois pourraient encadrer. La prévision d'un écart stable suppose explicitement que les laboratoires voudront, et pourront, continuer à diffuser leurs meilleurs poids.

## Pourquoi ça compte
Ce bilan fournit des repères chiffrés et des prédictions vérifiables pour suivre en 2027 l'écart entre modèles ouverts et propriétaires, le coût mémoire des agents et l'adoption des nouvelles architectures. Il rappelle aussi que le choix d'un modèle ne se sépare plus de celui de son harnais.
