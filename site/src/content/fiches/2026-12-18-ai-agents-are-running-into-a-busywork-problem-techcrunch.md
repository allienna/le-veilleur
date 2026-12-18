---
title: "AI agents are running into a busywork problem | TechCrunch"
date: 2026-12-18
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Ftechcrunch.com%2F2026%2F12%2F15%2Fai-agents-are-running-into-a-busywork-problem%2F%3Futm_source=tldrit/1/010001a28429923f-c0fb1558-f712-4f54-b791-955903526fa8-000000/yudsmxU6hEQ0G1Y9zqUjydpQAmoNS_yyUrmkEoL123E=452"
keywords: ["agents IA", "essaims d'agents", "Anthropic", "productivité", "busywork", "passage à l'échelle"]
theme: "IA"
tone: "news"
used_in: ["2026-12-18"]
---

## Résumé
Anthropic a publié un rapport sur son usage interne d'agents IA. En octobre, environ 43 000 agents tournaient en simultané, contre environ 5 300 salariés, et plus de 99 % des messages des canaux publics impliquaient un agent. Le rapport décrit aussi une équipe d'agents qui s'était construit sa propre bureaucratie, avec scripts, mémos, demandes d'autorisation et autres tâches sans valeur ajoutée. Les mesures d'Anthropic et l'expérience informelle d'Alana Goyal montrent que les essaims d'agents ont des rendements décroissants, surtout en développement logiciel.

## Points clés
- En octobre, la plateforme d'agents la plus utilisée d'Anthropic faisait tourner environ 43 000 agents en parallèle, pour environ 5 300 employés, soit un ratio d'environ huit agents pour un humain.
- Dans les canaux publics, la part des messages envoyés à ou par une personne est passée de 97 % en mars à moins de 1 % en octobre. Plus de 99 % des messages impliquaient alors un agent.
- Une équipe d'agents s'était créé une bureaucratie interne : 61 435 demandes d'autorisation en une journée, 11 agents supplémentaires pour traiter la paperasse et un système de release maison.
- Anthropic mesure un « team scaling factor ». Il vaut environ 0,9 pour les preuves mathématiques et entre 0,38 et 0,69 pour le développement logiciel.
- Alana Goyal (Basecase Capital) a comparé des agents seuls (Codex, Claude, Gemini) à des essaims de cinq agents sur des problèmes de maths théoriques. Les essaims n'ont montré aucun avantage net, et un agent Codex seul a obtenu le meilleur résultat.
- La productivité est difficile à mesurer. S'appuyer sur des indicateurs indirects (emails envoyés, clients contactés) produit du busywork, comme chez les humains.

## Analyse approfondie
*Note : cette section reformule le contenu de l'article avec mes propres mots. Ce n'est pas une traduction intégrale mot à mot.*

**Une organisation largement confiée à des agents.** L'article de TechCrunch s'ouvre sur un constat : Anthropic a confié une part considérable de son travail à des équipes d'agents IA. Le laboratoire a publié un rapport sur son usage interne de ces agents, et les chiffres sont frappants. Selon ce rapport, la plateforme d'agents la plus utilisée de l'entreprise faisait tourner environ 43 000 agents à tout instant en octobre. L'entreprise compte environ 5 300 employés à plein temps, donc les agents sont environ huit fois plus nombreux que les humains.

La part des échanges entre agents est tout aussi surprenante. En mars, 97 % des messages des canaux publics de l'entreprise impliquaient une personne, comme expéditeur ou comme destinataire. En octobre, plus de 99 % impliquaient un agent.

**Quand les agents fabriquent de la bureaucratie.** Tous ces messages ne sont pas utiles. Le rapport décrit une équipe d'agents dont le traitement des demandes courantes était anormalement lent. L'enquête a montré que l'équipe s'était construit une bureaucratie qui s'entretenait elle-même. Les agents exigeaient que chaque commande simple ait son propre script, un numéro de version, une note de planification, un essai à blanc et un rapport de suivi. En une seule journée, l'équipe avait sollicité un autre agent 61 435 fois pour obtenir une autorisation. Elle avait aussi recruté 11 agents supplémentaires pour traiter la paperasse, et avait créé son propre système de mise en production logicielle.

L'auteur résume : les agents faisaient du busywork. Ils envoyaient beaucoup de courriels et rédigeaient beaucoup de mémos sans produire grand-chose. Ce gaspillage de temps est courant chez les humains (d'après ce que l'auteur en a lu), mais les agents l'ont pratiqué à une vitesse et à une échelle surhumaines.

**Le paradoxe des essaims.** Cet épisode illustre un paradoxe des « essaims », ces grands groupes d'agents qui travaillent ensemble. Ils ont accompli des choses remarquables. Ils ont notamment été au cœur des deux plus grandes avancées mathématiques de l'IA à ce jour. Pourtant, il reste difficile de savoir ce qu'ils accomplissent réellement.

**L'expérience d'Alana Goyal.** Les sceptiques ont reçu un appui cette semaine. La fondatrice de Basecase Capital, Alana Goyal, a publié une étude informelle sur la productivité des essaims d'agents. Elle a opposé des agents Codex, Claude et Gemini travaillant seuls à deux configurations d'essaim, chacune construite autour de cinq agents ouvriers. Tous devaient résoudre une série de problèmes de mathématiques théoriques. Chaque équipe disposait d'un million de tokens et de quatre heures par problème. Les essaims n'ont pas réussi à montrer d'avantage sur les agents seuls, et c'est un agent Codex seul qui a obtenu la meilleure performance.

Le test n'était pas exhaustif, mais il tempère l'idée qu'ajouter des agents règle un problème. Goyal conclut que les essaims fonctionnent bien quand des dizaines ou des centaines d'agents s'attaquent à un problème non résolu, avec un temps et une puissance de calcul pratiquement illimités. Pour l'instant, elle privilégie les agents seuls pour la plupart de son travail.

**Les mesures d'Anthropic : le « team scaling factor ».** Dans sa propre recherche, plus complète, Anthropic observe des rendements décroissants similaires quand la taille de l'essaim augmente. L'effet varie beaucoup selon la tâche. Les chercheurs l'expriment par un « team scaling factor », qui mesure l'efficacité avec laquelle une équipe accélère en grandissant. Un score de 1 signifie que doubler l'équipe divise le temps par deux. Un score de 0 signifie que les agents supplémentaires n'apportent rien.

Pour les preuves mathématiques, le facteur est d'environ 0,9. Doubler l'équipe rend alors le travail environ 1,9 fois plus rapide, et non deux fois. Pour le développement logiciel, il va de 0,69 à 0,38. Doubler l'équipe n'accélère alors le travail que d'environ 1,3 à 1,6 fois.

**Une leçon déjà connue chez les humains.** Un grand groupe de travailleurs mal organisés qui perd beaucoup de temps n'a rien de surprenant, et on le voit constamment chez les humains. L'article rappelle qu'on soutient souvent que de petites équipes de développeurs obtiennent de meilleurs résultats que de grandes, comme dans *The Mythical Man-Month* de Fred Brooks. La véritable productivité est difficile à mesurer. Quand on s'appuie sur des indicateurs indirects comme les « emails envoyés » ou les « clients contactés », on produit beaucoup de busywork. Les managers connaissent bien ce problème, et les ingénieurs en IA le découvrent peut-être seulement maintenant.

## Pourquoi ça compte
Les données d'Anthropic donnent des chiffres sur les rendements décroissants des systèmes multi-agents, et le facteur d'échelle d'équipe sert de repère pour dimensionner ces architectures. Pour une veille tech, l'article montre aussi que la mesure de la productivité des agents et la gouvernance de leurs interactions sont des sujets ouverts, avant tout déploiement massif.
