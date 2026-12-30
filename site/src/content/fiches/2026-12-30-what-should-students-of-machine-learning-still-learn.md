---
title: "What Should Students of Machine Learning Still Learn?"
date: 2026-12-30
url: "https://click.dataelixir.com/27umm97dgzuohggvvplc3hggk0go0tgh434qk/m2h7h5hmkdv9kobmhq/aHR0cHM6Ly9hcnhpdi5vcmcvaHRtbC8yNjEyLjI4NzQzdjE_dXRtX2NhbXBhaWduPURhdGFfRWxpeGlyJnV0bV9zb3VyY2U9RGF0YV9FbGl4aXJfNjAy"
canonical_url: "https://arxiv.org/html/2612.28743v1"
keywords: ["enseignement du machine learning", "agents IA", "fuite de données", "évaluation des étudiants", "compétences", "jugement critique"]
theme: "IA"
tone: "research"
used_in: ["2026-12-30"]
---

## Résumé
Cette prise de position soutient qu'avec des agents IA capables de mener une tâche de machine learning (ML), un cours d'introduction doit maintenir la compréhension des méthodes, réduire la place de la production et développer le jugement : fixer le but d'une analyse, vérifier son résultat et en répondre. Un recensement de 224 modules d'introduction dans 134 établissements publics allemands, tels que décrits avant l'arrivée des agents, montre que 59 % de ceux qui visent un produit ne demandent ni de l'évaluer ni de l'interpréter. La comparaison à une référence naïve n'est un objectif nulle part, et un quart des modules n'impose aucun travail pratique à valider. Les auteurs proposent des travaux pratiques avec un même agent fourni à tous les étudiants, puis une discussion sans lui.

## Points clés
- Le jugement recouvre trois tâches qui restent humaines : fixer le but, vérifier que le résultat est plausible et en répondre devant ceux qui s'en servent.
- « Appliquer » une méthode figure dans 73 % des modules, alors qu'une douzaine environ sur 224 demandent de mettre en doute un résultat ou des données.
- Déduire le but d'une analyse d'un besoin concret n'apparaît que dans 15 % des 157 programmes examinés, contre 89 % pour l'ingénierie des exigences logicielles.
- Les auteurs avancent cinq principes, dont un agent identique pour tous, une validation liée à une discussion sans agent et des devoirs placés juste au-delà de ce que l'agent réussit seul.
- Le recensement porte sur les intentions écrites dans les descriptifs d'un seul pays, et non sur les cours réellement donnés.

## Analyse approfondie
### Quand l'erreur fait monter le score
L'argument le plus fort du papier tient à un mécanisme précis. Un modèle est noté sur des données de test mises de côté pendant l'entraînement. Si de l'information sur ces données filtre vers l'entraînement (la « fuite », ou *leakage*), le modèle est évalué sur ce qu'il a en partie déjà vu, et son score s'améliore. Beaucoup d'erreurs dégradent un résultat et se signalent d'elles-mêmes ; celle-ci l'embellit. Tant que l'étudiant écrivait chaque étape, il voyait passer les données et une partie du contrôle venait avec le travail. Un agent livre un résultat fini, et ce contrôle implicite disparaît.

Les auteurs en tirent une distinction utile. Vérifier ne consiste pas à calculer une précision ou une erreur moyenne, ce que l'agent fait très bien, et ce chiffre est justement celui que la fuite gonfle. Il s'agit de se demander si l'erreur annoncée est plausible face à une référence naïve (par exemple toujours prédire la moyenne), si un score trop beau a une cause, quelle erreur attendre sur des données nouvelles et si le rapport décrit bien ce que le code a fait. La même logique vaut pour une équipe data : une revue qui se contente de lire les métriques d'un agent ne contrôle pas grand-chose.

Le but de l'analyse pose un second problème. S'il reste ouvert, l'agent le tranche en silence, et deux exécutions peuvent le trancher différemment. Des agents meilleurs ne résoudraient pas ce point, selon les auteurs : choisir un compromis acceptable est une décision dont une organisation charge une personne qui peut en répondre, ce qui suppose qu'elle sache de quoi elle parle. L'argument est convaincant sur la responsabilité. Il l'est moins sur la frontière du travail humain, puisque les auteurs admettent qu'un second agent pourra assurer une partie de la vérification, sans dire laquelle.

### Des cours qui font produire sans faire douter
Chaque descriptif allemand énonce des acquis visés. Les auteurs en ont extrait 1 890 énoncés, classés selon la taxonomie de Bloom (une échelle qui va de la mémorisation à l'évaluation et à la création) et selon trois types de travail : savoir (35 %), produire (29 %) et apprécier (19 %), le reste relevant d'autres compétences. Sur 203 modules visant un produit, 120 ne demandent aucune évaluation, même au sens large du calcul des métriques usuelles. Le surapprentissage (un modèle qui mémorise ses exemples au lieu de généraliser) figure au contenu de 16 modules mais dans les objectifs d'un seul. Les données de test et la validation croisée figurent au contenu de 12 modules et dans aucun objectif.

Les écarts sont nets, mais leur portée a des limites. Un descriptif est un texte administratif, révisé tous les quelques années : il montre ce qu'un établissement s'engage à faire, pas ce que l'enseignant exige en séance, ce que les auteurs reconnaissent. L'absence de « comparer à une référence naïve » tient sans doute en partie à la généralité de ces formulations ; c'est une déduction, mais le décalage entre contenus et objectifs va dans ce sens. Le texte ne rapporte par ailleurs aucune mesure d'accord entre codeurs, alors que la séparation entre interpréter et douter demande du discernement. Enfin, le recensement établit un point de départ. Il ne teste pas la thèse sur les compétences à enseigner.

### Écrire le code devient un moyen parmi d'autres
À l'objection selon laquelle on comprend en faisant, la réponse sépare la production comme objectif et la production comme activité. Savoir écrire du code vectorisé rapide peut cesser d'être un but. En revanche, pour contester la méthode choisie par un agent, il faut connaître des alternatives et leurs conditions d'échec, ce qui s'acquiert en manipulant. L'étudiant peut le faire en expliquant un code qu'il n'a pas écrit, en prédisant son comportement ou en cherchant à le faire échouer. Accepter chaque proposition de l'agent sans la lire est au contraire aussi passif qu'écouter un cours.

C'est ici que la thèse est la plus fragile, et le texte le dit : que juger exige de comprendre est une hypothèse non démontrée et non testée en ML, et rien n'établit que ces activités suffisent à construire cette compréhension. Les appuis sont indirects : une méta-étude sur l'apprentissage actif, antérieure aux agents, et des travaux où l'usage passif d'un agent va avec une moindre compréhension du code. L'analogie de la calculatrice (le calcul mental perd de sa valeur, l'ordre de grandeur en gagne) illustre l'idée sans la prouver. Les auteurs notent eux-mêmes sa limite : une calculatrice ne choisit pas la démarche à suivre.

### Calibrer le devoir sur l'agent
Les propositions évitent deux impasses : le TP fermé sans agent, qui prépare à un travail devenu rare, et le TP ouvert, où chacun utilise ce qu'il peut payer et où l'on ignore qui a fait quoi. L'université fournirait donc un même agent à tous. La validation, ou une partie de la note, dépendrait d'un échange sans lui : pourquoi cette référence, quelle erreur attendre, que se passerait-il sans telle variable. Les énoncés laisseraient à l'étudiant les questions que l'agent règle en silence, puis lui confieraient progressivement le but, jusqu'à partir de la demande d'un client dans ses propres mots.

L'idée la plus originale est de mesurer la difficulté en faisant passer le devoir à l'agent seul et en notant sa copie. La cible est pourtant mouvante. Les auteurs signalent que deux exécutions d'un même agent divergent ; on peut en déduire qu'un seul essai ne suffit pas et qu'il faudra recalibrer à chaque changement de modèle. Le coût en temps d'encadrement des discussions orales est reconnu, mais pas chiffré. Aucun de ces principes n'est présenté avec un essai en classe. Pour les modules sans pratique obligatoire, qui devront en créer une à volume horaire constant, la piste est de n'approfondir que quelques-unes des méthodes (leur médiane est de cinq familles) et de traiter les autres assez pour savoir quand elles échouent.

## Pourquoi ça compte
Le papier donne une définition opérationnelle du contrôle humain sur une analyse produite par agent, transposable à la revue de travaux et à la montée en compétence des juniors : but explicite, référence naïve, recherche de fuite, défense orale des choix. Le recensement et les principes pédagogiques restent un point de départ à éprouver.
