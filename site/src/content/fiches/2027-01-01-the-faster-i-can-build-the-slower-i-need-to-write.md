---
title: "The Faster I can Build, the Slower I need to Write"
date: 2027-01-01
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Folshansky.info%2Ftix%2F2026-12-23-we-are-entering-the-software-singularity%3Futm_source=tldrnewsletter/1/010001a2cbd28134-c9f253cf-67a0-4648-abe0-c7caf724a461-000000/iEhbaGvrs_iXl0ImXLyeqQv3dJ_Dpjgd6mQRwdFX72g=452"
canonical_url: "https://olshansky.info/tix/2026-12-23-we-are-entering-the-software-singularity"
authors: ["Olshansky"]
keywords: ["agents de code", "productivité des ingénieurs", "coût de transaction", "écriture manuscrite", "dette technique", "spécification"]
theme: "IA"
tone: "opinion"
used_in: ["2027-01-01"]
---

## Résumé
Réagissant au billet de Boris Cherny sur la « singularité logicielle », Olshansky soutient que plus il devient rapide de construire, plus il faut ralentir pour lire, écrire et clarifier sa pensée. L'auteur avance qu'Anthropic, valorisée à 1 000 milliards de dollars avec 5 000 à 10 000 salariés, équivaudrait avec un multiplicateur de 10 aux effectifs de Meta ou de Tesla au même cap. Selon ce billet, la difficulté se déplace vers la formulation de ce qu'il faut construire, tandis que la vérification et les garde-fous restent une responsabilité humaine.

## Points clés
- Le « coût de transaction » désigne ce qui sépare une intention de son exécution par la machine : effort, changements de contexte et abandon face à la friction.
- L'auteur annote à la main sur une tablette reMarkable, parce que l'on retient mieux ce que l'on produit que ce que l'on consomme.
- À la formule de Cherny, selon laquelle ce qui peut être imaginé peut être construit, l'auteur substitue « ce qui peut être articulé ».
- Un bug hors priorité critique peut parfois attendre le modèle suivant, au prix d'une dette assumée.
- Aux yeux de l'auteur, les erreurs de référence (mauvaise variable, mauvaise fonction) se raréfient, sans supprimer le besoin d'observer et de corriger.

## Analyse approfondie
### Quand produire ne coûte presque rien, retenir devient le travail

Le billet part d'un contraste vécu. Une infographie comparant les effectifs de grandes entreprises a été obtenue de ChatGPT en quelques minutes. Lire, annoter et commenter l'article qui l'avait inspirée a pris bien plus longtemps, et c'est un choix. L'auteur s'éloigne des écrans, écrit sur une tablette à encre électronique, dessine au tableau blanc ou dans Excalidraw, un outil de schémas.

La justification tient à la mémoire : ce que l'on a produit soi-même reste, ce que l'on a seulement consommé s'efface. Rédiger oblige à reformuler, donc à découvrir ce que l'on n'avait pas compris. Le billet n'apporte aucune mesure, seulement une pratique personnelle. L'idée rejoint toutefois ce que la psychologie appelle l'effet de génération : une information que l'on produit se mémorise généralement mieux qu'une information lue. Cela appuie l'intuition sur le rappel, sans montrer que l'écriture à la main améliore les décisions d'ingénierie.

Le lien avec le développement logiciel passe par le « coût de transaction », défini comme la distance entre ce qu'une personne veut et son exécution par une machine. Le sens diffère de celui des économistes, qui parlent des frais liés à un échange. L'auteur l'illustre par l'histoire du calcul : calcul mental, boulier, notation écrite, calculatrice, tableur. Chaque étape réduit l'effort et les interruptions, et rend tentables des problèmes que l'on aurait abandonnés. Ce dernier coût, invisible, est le plus intéressant : le gain ne se limite pas à faire plus vite les mêmes tâches, il change la liste de ce que l'on entreprend.

D'où la correction apportée à Cherny. Imaginer un produit ne suffit pas, il faut pouvoir l'articuler : dire ce qu'il doit faire, pour qui et dans quels cas. Reproduire un produit existant ou prolonger un acquis fournit cette description presque gratuitement. Partir de zéro ne la fournit pas. La nuance est utile pour juger une démonstration d'agent : une copie réussie dit peu de la capacité à mener un projet dont la cible reste floue.

### Le calcul du « 10x » retombe sur ses propres hypothèses

L'exercice chiffré est le passage le plus fragile. Il multiplie l'effectif estimé d'Anthropic, 5 000 à 10 000 personnes, par 10, obtient 50 000 à 100 000, puis constate que Meta (58 600 salariés) et Tesla (70 800) tombaient dans cet intervalle en atteignant 1 000 milliards. La coïncidence, jugée frappante, prouve peu. L'intervalle va du simple au double, et le multiplicateur retenu est le bas de la fourchette de 10 à 100 avancée par Cherny : avec 100, le rapprochement disparaît. Cherny parle en outre d'un ingénieur produit, alors que l'auteur, qui le signale, étend le facteur à tous les salariés. Surtout, une valorisation mesure les attentes d'investisseurs à une date donnée, pas la production d'une équipe.

Le facteur lui-même vient d'un salarié de l'entreprise qui vend le modèle. Le 5 juin 2026, [un rapport d'Anthropic](https://allienne.fr/le-veilleur/fiches/2026-06-05-when-ai-builds-itself/) faisait état de 8 fois plus de code livré par ingénieur et par trimestre qu'entre 2021 et 2025. Ce chiffre interne porte sur un volume de code, non sur la valeur produite, et reste sous le bas de la fourchette de 10 à 100. Les deux affirmations n'emploient pas forcément la même mesure, mais la plus spectaculaire ne peut pas être tenue pour un résultat établi.

### Parier sur le prochain modèle pour rembourser la dette

L'idée la plus opérationnelle vient d'une anecdote de Cherny. Un bug livré en mars a rendu Claude « oublieux » pendant deux semaines. Opus 4.6 ne l'a pas trouvé, Opus 4.7, sorti dix semaines plus tard, y est parvenu. L'auteur en tire une règle : hors incident de priorité maximale, certains problèmes peuvent rejoindre le backlog en attendant un modèle plus capable.

La dette technique change alors de nature. D'ordinaire, son remboursement coûte du temps humain, souvent davantage à mesure que le code s'empile. Ici, le pari est que ce prix baisse tout seul. Un cas réussi ne dit pourtant pas quels défauts le modèle suivant saura traiter, ni dans quel délai. Les dégâts courent aussi pendant l'attente : données corrompues ou utilisateurs perdus ne reviennent pas avec une nouvelle version. La règle se défend pour un défaut circonscrit, réversible et surveillé, conditions que le billet n'énumère pas au-delà de la priorité et de la nature du problème.

La même prudence vaut pour les bugs en général. L'auteur observe moins d'hallucinations et moins de références à la mauvaise variable, comme les langages de haut niveau avaient fait disparaître les erreurs de registre. C'est un ressenti, non un décompte, et il ne renseigne pas sur les erreurs de conception ou d'intention. La comparaison a aussi une limite : un compilateur traduit de façon prévisible, un modèle non. Le billet maintient d'ailleurs que les garde-fous, l'observation et la correction restent à la charge des équipes. Il compare enfin la période à un « brouillard de guerre » de jeu vidéo, plus exaltant qu'effrayant, où l'on avance par coups calculés quand l'horizon se mesure en semaines.

## Pourquoi ça compte
Ce billet d'humeur met en mots une tension à suivre : quand la production de code s'accélère, la formulation du besoin et la compréhension deviennent les ressources rares. Ses chiffres sont à prendre comme un exercice de coin de table, pas comme une mesure de productivité.
