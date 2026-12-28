---
title: "Harness : ce qui tient l’agent quand le modèle se trompe"
date: 2027-01-05
description: "Autour du modèle, il y a tout le reste : la boucle, les droits, la reprise après panne. Six mécanismes en schémas, et ce que mon propre agent en fait."
themes: [IA, Architecture, Tech]
image: harness.png
---

Le dimanche 11 octobre, Le Veilleur n’a rien publié. Dans sa boîte mail, une seule newsletter, plutôt lifestyle, avec des liens sur la fashion week. Le modèle a refusé d’en tirer un article tech. Il avait raison.

Mon programme, lui, a enregistré un échec. Il n’avait pas prévu qu’un jour sans matière puisse être normal. La correction tient en une règle : en dessous de deux newsletters, on passe son tour.

Je n’ai pas changé de modèle. J’ai changé ce qu’il y a autour. Cet « autour » a un nom, le harness, et Birgitta Böckeler le résume bien : [tout ce qui compose un agent, sauf le modèle](https://martinfowler.com/articles/harness-engineering.html).

Il compte parce que les petites erreurs s’additionnent.

![Courbes de réussite selon le nombre d’étapes : à 95 % par étape, il reste 36 % de chances de finir 20 étapes sans erreur, contre 82 % à 99 % par étape et 12 % à 90 %](/le-veilleur/images/harness-erreurs.png)

*Calcul théorique : taux de réussite par étape à la puissance du nombre d’étapes, erreurs supposées indépendantes et jamais rattrapées.*

Cette courbe suppose que personne ne rattrape rien. Le harness sert justement à rattraper.

## Six mécanismes, trois rôles

Un modèle seul lit du texte et en produit. Il n’ouvre pas de fichier, n’envoie pas de mail, ne se souvient pas d’hier. Tout cela, c’est le harness qui le fait pour lui.

On y retrouve en général six mécanismes. Je les range par rôle : agir, durer, limiter.

![Le modèle entouré de six mécanismes. Agir : la boucle et l’appel d’outil. Durer : le contexte et les points de reprise. Limiter : le bac à sable et les garde-fous](/le-veilleur/images/harness-mecanismes.png)

## Agir : la boucle et l’outil

Un agent est une boucle. Le modèle propose une action, le harness l’exécute, le résultat revient au modèle, et on recommence jusqu’à la réponse.

![Un tour de boucle : le modèle demande un outil, le harness vérifie que la demande est bien formée puis autorisée, l’exécute, et décide s’il y a encore un tour](/le-veilleur/images/harness-boucle.png)

*Un tour de boucle : seul le bloc bleu est le modèle, le reste est du code.*

Deux endroits méritent l’attention.

**La sortie.** Sans limite d’essais, de temps ou de budget, un agent bloqué peut refaire la même erreur en boucle, et chaque tour se paie.

**L’autorisation.** Le modèle n’exécute rien, il remplit un formulaire. Vérifier que le formulaire est bien rempli ne dit pas si la demande est permise. La [documentation de Pydantic AI](https://pydantic.dev/docs/ai/tools-toolsets/tools/) fait la distinction : la validation porte sur la forme des arguments, et c’est à l’outil de contrôler les droits. « Supprimer le dossier client 42 » peut être une demande parfaitement formée.

## Est-ce que ça change vraiment le résultat ?

Des chercheurs ont gardé les mêmes modèles et changé seulement le harness. Le plus simple n’a ni nouvel essai, ni vérification. Le plus complet se relit, détecte les anomalies et sait revenir en arrière.

![Tâches de code réussies, du harness minimal au harness complet : GLM-5.1 passe de 52,5 à 65,5 %, GPT-5.4 de 55 à 63,5 %, Kimi K2.6 de 52 à 60,5 %](/le-veilleur/images/harness-etude.png)

*Zhang et al., mai 2026. 100 tâches de SWE-bench Verified, moyenne de deux passages. L’axe commence à 50 %.*

Avec le harness complet, l’écart entre le meilleur et le moins bon des trois modèles n’est que de 5 points.

Il faut pourtant nuancer. [Une autre étude](https://arxiv.org/pdf/2610.04433), sur sept modèles et trois harness connus, ne trouve aucun gagnant régulier. Ce qui bouge surtout, c’est la facture : jusqu’à trois ou quatre fois plus chère pour un même modèle.

Ma lecture : passer de rien à un harness sérieux change beaucoup. Passer d’un bon harness à un autre, beaucoup moins. Les deux études portent surtout sur du code et sont des prépublications, donc prudence.

## Durer : se souvenir et repartir

**Le contexte.** Plus on donne de texte à un modèle, moins il retrouve bien ce qu’il contient. Anthropic parle de [context rot](https://anthropic.com/engineering/effective-context-engineering-for-ai-agents). Quand la conversation déborde, le harness la résume, et un résumé trop sévère peut perdre un détail qui comptera plus tard.

La parade est connue de toutes les équipes : écrire ses décisions ailleurs que dans la conversation. L’objectif, les contraintes, ce qu’on a choisi, et surtout pourquoi.

**Les points de reprise.** Une tâche longue finit par tomber en panne. Si l’état est sauvegardé après chaque étape, on ne repart pas de zéro. Mais l’étape interrompue, elle, est rejouée en entier.

![Une panne survient à l’étape 3, juste après l’envoi d’un mail. À la reprise, l’étape 3 est rejouée : sans clé, le mail part deux fois ; avec une clé unique, l’envoi est ignoré](/le-veilleur/images/harness-reprise.png)

[LangGraph le dit clairement](https://docs.langchain.com/oss/javascript/langgraph/fault-tolerance.md) : une nouvelle tentative ne garantit pas qu’un paiement ou un mail ne partira qu’une fois. C’est à nous de rendre l’opération rejouable sans dégât. Une clé unique par envoi suffit souvent. Le problème est bien plus vieux que les agents.

## Limiter : le bac à sable et les garde-fous

On confond souvent les deux.

**Le bac à sable** définit ce que l’agent peut atteindre : quels dossiers, quels sites, quelles commandes système. [OpenShell, de NVIDIA](https://nvidia.com/en-us/ai/openshell), applique ces règles hors du processus de l’agent. Il ne peut donc pas les contourner en se persuadant qu’il a une bonne raison.

**Les garde-fous** jugent l’action elle-même : ce mail peut-il partir, faut-il l’accord d’un humain, ce texte respecte-t-il nos règles ?

Dans les deux cas, le principe est le même. Une consigne dans le prompt est une demande. Une règle dans le code est une limite.

## Et Le Veilleur, dans tout ça ?

J’ai repris la grille sur mon propre agent, qui publie chaque matin sans moi.

| Mécanisme | Ce qui est en place |
|---|---|
| La boucle | Onze étapes fixes, en Python. Huit minutes maximum par appel pour écrire l’article, une seule nouvelle tentative si le texte est refusé. |
| L’appel d’outil | Le modèle rend un document structuré. C’est le programme qui publie. |
| Le contexte | Les sources sont triées et plafonnées. Chaque coupe est notée dans les journaux. |
| Les points de reprise | Aucun en cours de route. On relance la journée entière, et la nouvelle version remplace l’ancienne. |
| Le bac à sable | Un conteneur neuf à chaque passage, sans droits d’administrateur. |
| Les garde-fous | Contrôle des citations, des sources et de la longueur avant publication. Si le budget est atteint, les lancements s’arrêtent. |

Il n’y a pas de point de reprise, et cela me va. Le travail dure moins d’une demi-heure : tout refaire coûte moins cher que de gérer des reprises. Un harness se dimensionne, il ne se collectionne pas.

## Ce que j’en retiens

Limites de temps, nouvelles tentatives, opérations rejouables, droits minimaux, journaux : rien de tout cela n’est né avec l’IA. C’est de l’ingénierie logicielle, appliquée à un composant qui se trompe parfois avec assurance.

Avant de changer de modèle, je vous propose donc trois questions sur votre agent :

1. Qu’est-ce qui l’arrête ?
2. Que se passe-t-il s’il refait deux fois la même action ?
3. Quelles règles sont dans le code, et lesquelles sont seulement dans le prompt ?

## Sources

- Birgitta Böckeler, [Harness engineering](https://martinfowler.com/articles/harness-engineering.html), avril 2026
- Zhang et al., [Stop Comparing LLM Agents Without Disclosing the Harness](https://arxiv.org/pdf/2605.23950), mai 2026
- Liu et Han, [What Does a Harness Buy? Tokens, Mostly](https://arxiv.org/pdf/2610.04433), octobre 2026
- Anthropic, [Effective context engineering for AI agents](https://anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- LangChain, [LangGraph : fault tolerance](https://docs.langchain.com/oss/javascript/langgraph/fault-tolerance.md)
- Pydantic AI, [Tools](https://pydantic.dev/docs/ai/tools-toolsets/tools/)
- NVIDIA, [OpenShell](https://nvidia.com/en-us/ai/openshell)
- Aurélien Allienne, [Le code du Veilleur](https://github.com/allienna/le-veilleur)
