---
title: "Don’t Pay Claude API Rates"
date: 2026-12-22
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Flukasschwab.me%2Fblog%2Fgen%2Fdont-pay-claude-api-rates.html%3Futm_source=tldrdev/1/010001a2988909e4-24b07e8f-e44f-446a-b5bd-9fe5340bea72-000000/I4xh4gUrX9LvfGxzbu383Yr6Hd0sswnqBjlP101kO4w=452"
authors: ["Lukas Schwab"]
keywords: ["Anthropic", "tarification API", "rapport coût-intelligence", "benchmarks", "Artificial Analysis", "OpenAI"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-22"]
---

## Résumé
L'auteur soutient que les tarifs de l'API d'Anthropic sont injustifiés. À capacité égale, les modèles Claude coûtent bien plus cher par tâche que ceux de la concurrence, surtout ceux d'OpenAI. S'appuyant sur l'Intelligence Index d'Artificial Analysis, il montre qu'un seul modèle Claude (Fable 5.2) se trouve sur la frontière de Pareto, et uniquement grâce à son score maximal. Les prix par token sont identiques chez OpenAI et Anthropic. L'écart vient donc de la consommation de tokens, bien plus élevée chez Claude. Il conseille de comparer le coût par tâche plutôt que le prix par token, et de réfléchir à deux fois avant de payer les tarifs de l'API Anthropic.

## Points clés
- Selon l'Intelligence Index d'Artificial Analysis, seul Fable 5.2 est sur la frontière de Pareto coût-intelligence, uniquement parce qu'il a le score le plus élevé. Tous les autres modèles Claude sont battus à la fois en coût et en intelligence.
- Sur une échelle linéaire et en coût par tâche, OpenAI offre le plus d'intelligence pour des budgets de 0,25 $ à 25 $. Au-delà, Claude Fable 5.2 apporte +0,74 point pour 4,3 fois le prix de GPT-6.3 Astra.
- Les prix par token sont identiques (8 $/M en entrée, 40 $/M en sortie pour Fable et Astra). Les modèles Claude consomment beaucoup plus de tokens pour le même travail, ce qui explique l'écart de coût par tâche.
- Il faut raisonner en coût par tâche plutôt qu'en prix par token. L'auteur critique aussi les axes logarithmiques des benchmarks et demande des données brutes au niveau des rollouts.
- L'auteur reconnaît les limites de sa démonstration : un autre indice, comme le Vals Index, classe Claude plus favorablement. Les concurrents pourraient aussi être subventionnés, et le choix d'un modèle reste en partie affaire de goût et d'expérimentation.

## Analyse approfondie
Si vous payez les tarifs de l'API de Claude, êtes-vous certain qu'on ne vous escroque pas ? Peut-être développez-vous une application qui utilise les modèles d'Anthropic pour son intelligence. Peut-être utilisez-vous Opus 5.5 dans Pi. Peut-être, comme moi, développez-vous un petit benchmark et voulez-vous simplement voir comment les modèles d'Anthropic se positionnent.

Je pense qu'on pourrait bien vous escroquer. L'API d'Anthropic s'est révélée *si chère*, et ses résultats si peu compétitifs pour le prix, que j'ai fini par retirer Claude de mon analyse. Peut-être dépensez-vous l'argent de votre employeur et cela vous est-il indifférent ; moi, je dépense le mien. Aïe !

Tout conseil sur le choix d'un modèle est approximatif et sujet à changement. Les laboratoires publient sans cesse de nouveaux modèles, et les prix évoluent selon la stratégie commerciale. Peut-être ces API seront-elles bon marché demain, ou Dario laissera-t-il bientôt utiliser votre abonnement Claude avec d'autres harnais.<sup>1</sup> Mon objectif est de mettre en avant la frontière coût-intelligence, aussi mouvante soit-elle.

Les benchmarks sont par ailleurs une façon notoirement approximative de parler des capacités des modèles. Parfois ils sont truquables. Parfois ils sont pleins de déchets non relus. Soit ils sont ouverts (donc saturés), soit fermés (donc inscrutables). La plupart des gens avec qui j'ai travaillé *lisent* les benchmarks, mais les prennent avec des pincettes : plutôt que de suivre le marketing, nous suivons le marché. Choisir un modèle pour une tâche relève d'un mélange de hype, d'anecdotes, d'expérimentation maison et de goût personnel.<sup>2</sup>

De quel droit lancer des injonctions générales, alors ? Quand on s'aventure sur la frontière coût-intelligence, le choix n'est pas très compliqué. À capacité fixe, la différence de coût par tâche est si extrême qu'elle relève de l'erreur de catégorie : l'API d'Anthropic n'est pas tarifée pour être une plateforme.

Artificial Analysis publie un Intelligence Index agrégeant un très grand nombre de benchmarks plus étroits, centrés sur des tâches. Si vous voulez chicaner sur mon choix de méta-benchmark, chicanez sur cette note.<sup>3</sup>

Que dit l'Intelligence Index de la tarification de l'API d'Anthropic ? Il publie des nuages de points classiques : le coût d'exécution de l'ensemble du panel d'évaluation en abscisse, le score de l'Index en ordonnée.

Les modèles d'Anthropic sont chers. Seul Fable 5.2 se situe sur la frontière de Pareto en pointillés (et seulement parce qu'il décroche le score d'index le plus élevé). Tous les autres modèles Claude sont battus, en coût *et* en intelligence, par un autre modèle.

*À quel point* sont-ils plus chers ? Difficile à dire, car l'axe des coûts de ce graphique est logarithmique et non linéaire. C'est une pratique courante dans la visualisation des données de benchmarks, même si elle représente les écarts de coût de façon trompeuse pour un décideur, car elle permet de garder les modèles peu coûteux visuellement distincts sur le même axe que le très haut de gamme.

On peut faire mieux : exprimer les coûts par tâche (ce qui se rapproche davantage de la manière dont nous, utilisateurs finaux, choisissons un modèle pour un travail) et linéariser le graphique. J'ajouterais aussi des bandes de couleur indiquant quel *fournisseur* mène en intelligence à un prix donné, puisque nous choisissons des fournisseurs, et non des modèles précis, quand nous négocions des contrats et souscrivons des abonnements. Cliquez et faites glisser pour zoomer.

Une échelle linéaire éclaire l'écart de coût entre les modèles d'Anthropic et leurs concurrents les plus proches dans l'index. C'est aussi une meilleure aide à la décision : si vous voulez budgétiser entre 0,25 $ et 25,00 $ une tâche à la mesure de l'Intelligence Index, les modèles d'OpenAI offrent le plus d'intelligence pour votre argent. Au-delà de ce seuil, Claude Fable 5.2 apporte +0,74 point d'intelligence pour 4,3 fois (!!) le prix de GPT-6.3 Astra.

Notez qu'OpenAI et Anthropic facturent actuellement les mêmes prix par token (8 $/M en entrée, 40 $/M en sortie pour Fable et Astra). Ce sont les différences de tokens par tâche qui expliquent les coûts par tâche ci-dessus. Les modèles Claude utilisent énormément plus de tokens pour accomplir le même travail. Je ne m'intéresse guère aux comptes de tokens ni aux prix par token isolément ; si vous faites des tâches, regardez le coût par tâche.

Conclusions ? (Douteuses.)

Si vous payez les tarifs d'API pour les modèles d'Anthropic et que Dario ne tient pas votre chien sous la menace d'une arme, envisagez de changer.

Si vous travaillez chez Anthropic et tenez à construire une *plateforme* plutôt qu'une application, trouvez le ~~Product Manager~~ Membre de l'équipe technique à fibre produit le plus proche et secouez-le vigoureusement.

Si vous publiez des benchmarks, ne nous forcez pas à lire des axes logarithmiques. Ils sont un bon choix par défaut pour garder une séparation visuelle, mais vous écrivez probablement de toute façon une énorme SPA : laissez les utilisateurs passer à des graphiques linéaires explorables ou, mieux encore, fournissez les données brutes au niveau des rollouts pour que nous puissions les visualiser nous-mêmes.

« Attendez, attendez ! » direz-vous. « Que dois-je choisir à la place de `$CLAUDE_MDOEL` au niveau `$EFFORT_LEVEL` en ce 15 décembre 2026 ? » Pour le dernier modèle Anthropic de chaque lignée, à chaque niveau d'effort, voici les alternatives moins chères et plus performantes. La prochaine fois que vous songerez à Sonnet 5.5 (high) via l'API, vous pourrez consulter ce tableau et essayer GPT-6.2 Sol (max) à la place : +20 points d'intelligence, 38 % moins cher !

| Claude | Alternative strictement meilleure | int | Δ int | Coût | Δ coût |
|---|---|---|---|---|---|

*(Le contenu du tableau n'apparaît pas dans la source fournie.)*

**Notes**

1. Il est aussi possible que les concurrents de Claude évoqués ici soient artificiellement *rendus moins chers* par des subventions, et que la tarification d'Anthropic reflète plus fidèlement le vrai prix du calcul d'inférence sous-jacent. Quelqu'un l'a probablement déjà écrit. Envoyez-le-moi ? Dans tous les cas, je suppose que ce sont les abonnements qui sont les vrais produits d'appel à perte, partout.

2. Je m'attends à ce qu'à un moment la discussion générique sur « l'intelligence » des modèles passe au second plan, à mesure que les modèles (ou du moins leurs versions publiques) se spécialisent dans certains rôles. La délégation à des sous-agents semblait nouvelle il y a un an ; elle est désormais banale. Obtiendrait-on de meilleurs comportements de la part d'équipes d'agents si l'on spécialisait des implémenteurs, des solveurs et des chercheurs, plutôt que quatre versions du même modèle dont certaines sont moins bonnes ? Peut-être y parviendra-t-on par un apprentissage par renforcement (RL) spécialisé, c'est-à-dire en spécialisant les suites de RL pour *pénaliser* les modèles « contributeurs individuels », plus rapides et plus petits, qui mènent des investigations excessives, même si celles-ci amélioreraient leur performance sur un benchmark indifférent au rôle. On pourrait même affiner des modèles pour qu'ils abandonnent plus volontiers. C'est une différence d'architecture du modèle plutôt que de comportement, mais la délégation agressive à des modèles de décision en est un bon exemple précoce.

3. Bien sûr, un autre indice pourrait aboutir à d'autres conclusions. Il pourrait même placer les modèles d'Anthropic sur sa propre frontière de Pareto. Par exemple, le Vals Index classe Claude de façon plus compétitive. Si l'Intelligence Index confirme mes observations anecdotiques (mon point d'entrée dans tout cela a été de dépenser des sommes indécentes à benchmarker des modèles Claude, pour découvrir qu'ils faisaient moins bien que des concurrents un ordre de grandeur moins chers), je n'ai pas choisi Artificial Analysis pour cibler Anthropic. J'ai récemment rencontré l'un de leurs chercheurs, d'où le fait que cet index m'est venu en premier à l'esprit. Dans un monde de benchmarks hyperspécifiques (et en multiplication constante), pourquoi analyser des indices ?

## Pourquoi ça compte
Le coût par tâche, et non le prix par token, est la bonne métrique pour arbitrer entre fournisseurs d'API LLM. Ce billet rappelle que la consommation de tokens peut annuler une parité tarifaire apparente, ce qui compte pour tout budget IA en production. Il invite aussi à lire les benchmarks avec prudence, car le choix de l'indice et de l'échelle des graphiques influence les conclusions.
