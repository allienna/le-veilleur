---
title: "Copilot Fusion: #1 among coding agents, at one-third the cost"
date: 2026-12-14
url: "https://leadershipintech.com/links/23939/3d78f33c-7ca0-4e03-9c70-68e56918a4cd/email"
authors: ["Aashna Garg", "Shengyu Fu", "Carlos Castro", "Siddharth Singha Roy", "Andy Salerno"]
keywords: ["Copilot Fusion", "agents de code", "routage de modèles", "coût par tâche", "prompt cache", "benchmarks"]
theme: "IA"
tone: "news"
used_in: ["2026-12-14"]
---

## Résumé
GitHub présente Copilot Fusion, désormais disponible sur tous les plans Copilot. Il choisit à chaque tour d'une tâche de codage agentique les modèles, le workflow et l'effort de raisonnement. Fusion Max se classe premier de l'Artificial Analysis Coding Agent Index (score de 60), pour environ un tiers du coût par tâche de Claude Code avec Opus 5.5 (max). Il atteint aussi 71,2 % sur Terminal-Bench 4.1. L'article détaille l'architecture (plans Single, Cascade et Critique, stabilité du prompt cache, politiques versionnées) et les leçons tirées de mesures à grande échelle.

## Points clés
- Copilot Fusion choisit pour chaque tour un « plan » : un pattern de workflow (Single, Cascade, Critique) plus un modèle et un effort de raisonnement pour chaque rôle. Trois niveaux d'effort sont proposés : Standard, High et Max.
- Fusion Max est 1er sur 17 agents de l'Artificial Analysis Coding Agent Index v2.1, avec un score de 60 et 4,13 $ par tâche. Cela représente 67 % de moins que Claude Code avec Opus 5.5 (max), environ moitié moins de tokens et moins de la moitié du temps.
- Sur Terminal-Bench 4.1, Fusion Max obtient 71,2 %, soit 5,4 points devant Opus 5.5 et Fable 5.2, pour 2,0 k$ de coût total d'évaluation contre 4,7 k$ et 16,5 k$.
- Le prompt cache est une contrainte de conception : un seul modèle racine possède la conversation, le plan est conservé par défaut et on ne change que si cela rapporte. Le taux de cache hit atteint 95 % sur l'index.
- Les politiques de routage sont des données versionnées, avec des plans tenant compte de la santé des modèles, un contrôle administrateur et des fallbacks observables.
- Les workflows multi-modèles gagnent sur les tâches longues et vérifiables, mais aucun ne bat le meilleur modèle seul sur les tâches conversationnelles multi-tours.

## Analyse approfondie
# Copilot Fusion : n° 1 parmi les agents de codage, pour un tiers du coût

Copilot Fusion choisit les modèles, le workflow et l'effort de raisonnement pour chaque tour d'une tâche de codage agentique. Voici comment nous l'avons construit, et comment il s'est classé premier de l'Artificial Analysis Coding Agent Index.

Une tâche de codage d'une heure peut nécessiter des centaines d'appels de modèle. La plupart sont routiniers : lire un fichier, lancer un test, corriger un import. Quelques-uns décident du succès de la tâche. Si vous envoyez tous les appels au modèle le plus capable, vous payez trop cher les appels routiniers. Si vous les envoyez tous à un modèle efficient, les appels difficiles risquent d'échouer. Le problème d'ingénierie consiste à les distinguer, tour par tour, sans que la décision ne coûte plus qu'elle ne rapporte.

C'est le problème que GitHub Copilot Fusion est conçu pour résoudre. Sur l'Artificial Analysis Coding Agent Index, indépendant, **Copilot Fusion Max se classe premier, pour environ un tiers du coût par tâche** de Claude Code avec Claude Opus 5.5 (max). Sur Terminal-Bench 4.1, Copilot Fusion Max a atteint un taux de résolution de 71,2 %, soit 5,4 points de pourcentage devant les modèles de pointe Opus 5.5 et Fable 5.2, tout en coûtant 88 % de moins que Fable 5.2 et 57 % de moins qu'Opus 5.5.

Copilot Fusion est issu de Project HydraFusion, notre aperçu de recherche, et est désormais disponible en disponibilité générale sur tous les plans Copilot. Vous choisissez un niveau d'effort (Standard, High ou Max). À chaque tour, Copilot Fusion décide quels modèles utiliser, comment ils collaborent et à quel point chacun doit réfléchir.

Quel niveau choisir ? Utilisez Fusion Standard pour les modifications courantes, les questions et les corrections rapides. Utilisez Fusion High pour la plupart des développements de fonctionnalités et du débogage. Réservez Fusion Max aux travaux longs et multi-étapes, comme les gros refactorings, les migrations ou les tâches terminal difficiles, où la justesse du résultat compte plus que le coût. Quel que soit le niveau choisi, Copilot Fusion continue de s'adapter tour par tour, de sorte que les étapes faciles restent peu coûteuses.

En codage agentique, la meilleure réponse à votre problème peut impliquer plus d'un modèle. Au lieu de choisir un seul modèle par prompt, Copilot Fusion choisit un plan : un pattern de workflow, plus un modèle et un effort de raisonnement pour chaque rôle qui le compose.

- **Single :** un seul modèle traite le tour. La plupart des tours s'arrêtent là.
- **Cascade :** un modèle efficient tente la tâche, puis un juge en lecture seule note le résultat de 1 à 5. Un score de 3 ou plus fait accepter le brouillon. Un score inférieur envoie le travail à un modèle plus fort pour réparation.
- **Critique :** un modèle rédige un brouillon, jusqu'à trois critiques issus d'une autre famille de modèles le relisent, puis le modèle d'origine le révise.

En comptant les modèles et les efforts de raisonnement par rôle, il existe des dizaines de milliers de plans possibles. Les niveaux d'effort rendent cet espace praticable. Chaque niveau est un poids de coût plus un ensemble de plans autorisés : Fusion Standard autorise une poignée de plans efficients, Fusion High offre un bon compromis, tandis que Fusion Max ouvre plus de 150 plans, y compris les modèles les plus forts à leur effort de raisonnement maximal. Au sein d'un niveau, Copilot Fusion évalue les exigences du tour puis parcourt une table de décision ordonnée pour choisir le plan.

*Figure 1. Fonctionnement de Copilot Fusion : le routage évalue ce dont le tour a besoin, et la table de décision du niveau d'effort choisit le workflow, les modèles et l'effort de raisonnement pour chaque rôle.*

Les fournisseurs mettent en cache la conversation déjà traitée par chaque modèle et facturent les lectures en cache à environ un dixième du prix normal. Faire passer une longue session à un autre modèle refacture tout son historique.

Le coût caché des systèmes multi-modèles, c'est le prompt cache. Notre télémétrie initiale montrait qu'environ un tour sur 10 avec le même modèle, pour une famille de modèles donnée, démarrait avec un cache hit complet, contre près de neuf sur 10 quand ce modèle fonctionnait seul. La cause : le préfixe de la conversation changeait à mesure que le travail passait d'un rôle à l'autre. La stabilité du cache est donc devenue une contrainte de conception :

- **Un seul modèle racine possède la conversation.** Les juges et les critiques lisent le travail et renvoient des retours. Ils ne prennent pas la main sur le contexte principal.
- **Conserver par défaut.** Pour un tour de suivi, Copilot Fusion privilégie le plan le plus proche qui conserve le modèle racine et la forme de workflow actuels. Dans une expérience en ligne, conserver la racine par défaut a fait passer les changements de modèle racine de 52 % à 37 % des tours.
- **Changer seulement quand c'est rentable.** Le coût d'un changement croît avec la longueur de l'historique et la « chaleur » du cache du modèle actuel. Copilot Fusion ne réachemine que lorsque la tâche a réellement changé, par exemple d'un correctif rapide à un refactoring transversal, et reste sinon en place.

Router sur la conversation, et pas seulement sur le dernier message, fait une différence. Dans une expérience de routage en ligne dans Copilot CLI, revérifier la tâche en cours de session à partir des messages récents de l'utilisateur a réduit le churn utilisateur de 10,5 % par rapport à un routage unique par session, pour un coût supérieur de 7 %.

Le taux de cache hit de 95 % de Copilot Fusion Max sur l'index Artificial Analysis égale le meilleur parmi les cinq premiers agents, alors même qu'il déplace le travail entre modèles.

Une politique de routage doit tenir sur du travail réel, à grande échelle. Quelques choix rendent Copilot Fusion fiable :

- **Les politiques sont des données.** La table de décision de chaque niveau d'effort est un fichier versionné, validé au démarrage par rapport aux dimensions de capacité, seuils, patterns et modèles connus. Nous déployons et annulons des changements de politique sans modification de code, et chaque décision de routage est étiquetée, ce qui permet de voir quelle règle s'est déclenchée.
- **Plans conscients de la santé des modèles.** Avant qu'un plan soit émis, chaque modèle qu'il contient est vérifié par rapport à l'accès de l'utilisateur, à la disponibilité de l'endpoint et à des signaux de santé en direct comme le taux d'erreur et la capacité. Si un modèle d'un plan Cascade ou Critique est défaillant, la requête bascule vers un seul modèle sain, choisi par un ranker fine-tuné qui pondère ce dont la tâche a besoin par rapport aux forces et au coût de chaque modèle, au lieu d'échouer.
- **Contrôle administrateur.** Les administrateurs décident quels modèles Copilot Fusion peut utiliser, et chaque plan respecte cette liste.
- **Fallbacks observables.** Chaque modèle ignoré et chaque fallback est journalisé et comptabilisé, de sorte que les dégradations nous sont visibles même quand les utilisateurs ne les remarquent pas.

Chaque décision de conception s'appuie sur des mesures. Nous nous sommes basés sur des dizaines de milliers d'exécutions d'agents sur des tâches de codage avec différents plans. Chaque exécution enregistrait si la tâche était résolue et ce qu'elle avait coûté. Nous avons aussi utilisé des rejeux de trafic Copilot réel pour comprendre le coût à grande échelle. Chaque niveau d'effort devait améliorer la politique précédente, à la fois en qualité et en coût. Trois leçons ressortent :

- **Les workflows gagnent là où les tâches sont longues et vérifiables.** Sur les tâches terminal longues et multi-étapes, chaque configuration optimale en coût-qualité que nous avons mesurée était un workflow multi-modèle. Sur les tâches conversationnelles multi-tours, aucun workflow n'a battu le meilleur modèle seul. Copilot Fusion exécute donc la plupart des tours en Single, et réserve Cascade et Critique au travail où une vérification change le résultat.
- **L'apprentissage aide surtout là où les règles sous-dimensionnent.** Les planificateurs appris ont battu nos règles écrites à la main principalement sur les tâches que les règles envoyaient à des modèles trop faibles. Cela nous a montré où corriger les règles, et où l'apprentissage rapportera ensuite.
- **Optimiser pour ce que vivent les utilisateurs.** Un routeur appris, très bon hors ligne, a perdu en engagement en ligne parce que sa récompense ignorait les effets de quota. Chaque politique candidate doit désormais tenir sur du trafic réel.

Artificial Analysis évalue des agents de codage complets (modèle plus harness) sur sa propre infrastructure, en utilisant le client public de chaque agent. Son Coding Agent Index v2.1 pondère à égalité Terminal-Bench 4.1, FrontierCode-AA 2.0 et SWE-Atlas-QnA-AA, et rapporte le coût par tâche (aux prix API catalogue, cache compris), les tokens et le temps à côté du score. Cela compte pour un orchestrateur : un système qui appelle plusieurs modèles pourrait facilement acheter de la qualité à coup de dépenses supplémentaires.

Copilot Fusion Max se classe premier sur 17 agents avec un score de 60, au coût par tâche le plus bas des cinq premiers.

| Agent | Index | Coût par tâche | Tokens par tâche | Temps par tâche |
|---|---|---|---|---|
| GitHub Copilot Fusion Max | 60 | 4,13 $ | 7,7 M | 30 min |
| Antigravity CLI, Gemini 4 Neon (xhigh) | 59 | 6,86 $ | 13,8 M | 31 min |
| Claude Code, Claude Fable 5.2 (xhigh) | 58 | 15,47 $ | 9,8 M | 53 min |
| Devin Fusion, Claude Opus 5.5 (max) + GPT-6 Luna (high) | 58 | 8,75 $ | 12,4 M | 55 min |
| Claude Code, Claude Opus 5.5 (max) | 58 | 12,61 $ | 15,9 M | 66 min |

*Tableau 1. Les cinq meilleurs agents de l'Artificial Analysis Coding Agent Index v2.1. Source : Artificial Analysis, 4 décembre 2026.*

*Figure 2. Coding Agent Index vs coût par tâche. Copilot Fusion Max est l'agent au meilleur score et se situe sur la frontière de Pareto. Source : Artificial Analysis, 4 décembre 2026.*

Par rapport à Claude Code avec Claude Opus 5.5 (max), Copilot Fusion Max coûte 67 % de moins par tâche, utilise environ la moitié des tokens et termine en moins de la moitié du temps. Son avantage vient du travail en terminal, c'est-à-dire des tâches longues, multi-étapes et vérifiables que la conception cible.

Sur le classement officiel Terminal-Bench 4.1, il se place premier avec 71,2 %, 5,4 points devant Claude Code avec Claude Opus 5.5 (max) ou Claude Fable 5.2 (max), pour 2,0 k$ de coût total d'évaluation contre 4,7 k$ et 16,5 k$.

Cette efficacité se retrouve en production :

> « GitHub Copilot Fusion Standard a amélioré l'efficacité en tokens chez AT&T en sélectionnant automatiquement le bon modèle pour la tâche, ce qui réduit les dépenses inutiles et préserve de la capacité pour le travail à plus forte valeur. »
>
> – Hari Pokhrel, Principal Software Engineer, AT&T

Copilot Fusion est disponible sur tous les plans Copilot. Mettez à jour votre client Copilot, sélectionnez **Copilot Fusion** dans le sélecteur de modèle, puis choisissez un niveau d'effort. Pour vos tâches les plus difficiles, essayez **Fusion Max.**

Vous êtes facturé pour chaque modèle utilisé par Copilot Fusion, au tarif standard de ce modèle. Jusqu'au 31 décembre 2026, les plans Copilot payants bénéficient de 30 % de réduction sur ces coûts de modèles.

Les administrateurs contrôlent les modèles que Copilot Fusion peut utiliser et peuvent en faire le choix par défaut. Consultez la documentation de Copilot Fusion pour plus de détails.

Partagez votre expérience avec Copilot Fusion dans la discussion de la GitHub Community.

*Les résultats d'Artificial Analysis reflètent le Coding Agent Index v2.1 au 4 décembre 2026, évalué sur Copilot Fusion Max dans GitHub Copilot CLI. Les résultats Terminal-Bench 4.1 reflètent le classement tbench.ai au 4 décembre 2026. Les coûts utilisent les prix API catalogue et excluent les remises promotionnelles et les abonnements. Les résultats d'expériences en ligne proviennent d'expériences contrôlées sur GitHub Copilot. Les résultats, les modèles et le comportement du produit peuvent évoluer à mesure que nous continuons d'améliorer Copilot Fusion.*

Merci à Artificial Analysis pour son évaluation indépendante, à l'équipe Terminal-Bench pour la maintenance d'un classement ouvert, ainsi qu'aux chercheurs, ingénieurs, product managers et designers de GitHub et Microsoft qui ont mené Copilot Fusion de l'aperçu de recherche à la disponibilité générale.

Aashna Garg, Principal Applied Scientist, Code AI

Shengyu Fu, Partner Applied Science Manager, Code AI

Carlos Castro, Partner Architect, GitHub Copilot

Siddharth Singha Roy, Research Scientist II, Code AI

Andy Salerno, Principal Software Engineer, GitHub Copilot

## Pourquoi ça compte
L'orchestration de plusieurs modèles, avec un routage tour par tour qui tient compte du coût et du prompt cache, devient un levier majeur de compétitivité face au simple choix du « meilleur modèle ». Les chiffres sont à lire avec prudence : ils viennent de GitHub lui-même, même si le classement s'appuie sur un benchmark indépendant. Ils montrent néanmoins que le rapport qualité-coût des agents de codage est désormais le critère à suivre.
