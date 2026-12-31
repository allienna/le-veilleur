---
title: "From Requests to Programs: Agent-Aware Scheduling in vLLM-Router"
date: 2026-12-31
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fvllm.ai%2Fblog%2F2026-12-28-vllm-router-agent-aware-scheduling%3Futm_source=tldrai/1/010001a2c75137d2-13613cd9-ca82-4a2b-8f6c-41a732318bcb-000000/JV_I8YawRHY-ShewJMPSTFeDQEEMnAvBjcyWHRmj_KA=452"
canonical_url: "https://vllm.ai/blog/2026-12-28-vllm-router-agent-aware-scheduling"
authors: ["Communauté vLLM-Router"]
keywords: ["inférence LLM", "ordonnancement d'agents", "cache KV", "vLLM-Router", "latence", "service désagrégé"]
theme: "IA"
tone: "research"
used_in: ["2026-12-31"]
---

## Résumé
Le billet soutient que, pour des agents qui enchaînent de nombreux appels au modèle, il faut ordonnancer le programme entier et pas seulement chaque requête, afin de réutiliser le cache sans entasser les sessions sur les mêmes répliques. vLLM-Router y combine cache de tokenisation, contrôle d'admission par programme, routage tenant compte du cache et de la charge, et affinité de session. Sur un rejeu de la charge AgentX, les gains vont de l'égalité pratique à +25 % de débit face à l'ancienne version 0.1.15, selon le matériel et la concurrence. Au point mis en avant, à 128 sessions sur GPU H20, le premier token arrive 5,58 s plus tôt, mais la requête complète ne gagne que 1,71 %.

## Points clés
- Un taux de succès du cache de préfixe d'environ 95 % n'empêche pas une attente moyenne de 19,58 s dans la file du moteur avec la version 0.1.15.
- L'admission se décide au niveau du « programme » (un agent identifié sur plusieurs tours), qui peut conserver sa place pendant un appel d'outil.
- Le routage met en balance le préfixe réutilisable sur chaque réplique et le travail qui lui reste à traiter.
- Sur Ascend 910C à 64 sessions, le débit dépasse de 25,47 % celui de la 0.1.15 et la latence moyenne de bout en bout baisse de 26,45 %.
- Les mesures viennent des auteurs de l'outil, avec un seul rejeu par configuration, et ne permettent pas d'isoler l'effet d'un mécanisme.

## Analyse approfondie
### Un cache qui répond presque toujours, et des requêtes qui attendent quand même

Un agent de code appelle le modèle, exécute un outil, ajoute le résultat à la conversation, puis renvoie le tout. Sur une session AgentX, au tour 40, 98,6 % des quelque 131 000 tokens d'entrée reprennent ceux du tour précédent. Le moteur garde en mémoire les calculs déjà faits sur ce préfixe (le cache clé-valeur, ou KV), ce qui pousse à renvoyer chaque session vers la même réplique.

Le piège vient de là. Le premier placement engage des dizaines de tours. Si plusieurs sessions collées à la même machine sortent ensemble de leurs appels d'outil, elles s'y disputent le calcul, même avec un cache parfait, pendant que d'autres répliques sont disponibles. La version 0.1.15 répartit les sessions par hachage cohérent : une règle fixe associe chaque identifiant de session à une réplique, sans regarder sa charge.

Les intervalles entre tours compliquent l'affaire. 79,3 % durent au plus 10 secondes, mais ceux qui dépassent une minute, 12,3 % du total, représentent 89,2 % du temps passé entre les tours. Réserver la place d'un agent aide dans le premier cas et gaspille de la capacité dans le second.

### Retenir la place d'un agent, mais pas trop longtemps

La réponse proposée ressemble à un ordonnanceur de tâches longues. Un nouveau programme attend dans une file commune de la passerelle, sans être rattaché à une machine, tant qu'aucune réplique n'a assez de capacité. L'ordonnanceur estime la mémoire KV du tour en cours et garde une marge pour la croissance du contexte, calculée à partir des tours récents.

Après chaque réponse, il choisit combien de temps conserver la place (10 secondes au plus par défaut). Il modélise les intervalles récents pour estimer la probabilité que le tour suivant arrive à temps, puis compare le recalcul ainsi évité au coût d'occuper un emplacement. Passé le délai, le programme est mis en pause et devra être réadmis. La réservation est logique : les blocs de cache restent gérés par le moteur, qui peut les évincer.

Le routage ajoute deux informations. Les moteurs signalent les blocs stockés et supprimés, ce qui donne au routeur un index des préfixes par réplique. En mode désagrégé, où des machines distinctes lisent l'entrée (prefill) et génèrent la réponse (decode), la machine de génération reste fixe pour la session, tandis que celle de lecture est rechoisie à chaque tour selon le travail restant. L'écart moyen entre les files de lecture passe ainsi de 29,22 à 9,33 requêtes à 128 sessions.

Un troisième levier vise le processeur : ne retokeniser que le texte ajouté. Avec de faux moteurs renvoyant 8 tokens, le temps passé dans la frontale tombe de 58-70 ms à environ 3,3 ms. La mesure isole bien l'effet, mais quelques dizaines de millisecondes pèsent peu face à un premier token qui met 15 secondes à arriver. Le risque de saturation du processeur à forte concurrence, avancé pour justifier ce cache, n'est pas chiffré sur de vrais moteurs.

### Le premier token avance, la fin de la réponse beaucoup moins

L'exemple d'ouverture est aussi le plus instructif sur les limites. En mode colocalisé, à 128 sessions sur H20, le délai avant le premier token passe de 21,23 à 15,65 s. Mais la suite de la génération prend 4,37 s de plus, et il reste 1,21 s de gain sur la requête entière, à débit égal (+0,14 %). Les répliques font tourner en moyenne 118,73 séquences au lieu de 107,03. On peut en déduire qu'une partie de l'attente a été échangée contre des lots plus chargés, donc plus lents par token. Ce compromis intéresse une interface où l'utilisateur guette le début de la réponse, bien moins un agent qui attend la sortie complète avant d'agir.

La file n'a pas non plus disparu : elle s'est en partie déplacée vers la passerelle. En colocalisé, l'attente totale estimée passe de 19,58 à 14,14 s. En désagrégé, la passerelle retient les requêtes 16,87 s en moyenne, et le total ne baisse que de 36,25 à 33,33 s. Les auteurs précisent que ces sommes restent des estimations. Pour l'exploitation, la conséquence est nette : surveiller la seule file du moteur ferait croire à un progrès bien plus grand que celui ressenti par le client.

Le résultat le plus fort est ailleurs. Sur Ascend à 64 sessions, la latence moyenne tombe de 52,09 à 38,31 s, dont 12,71 s gagnées après le premier token. Le billet le mesure sans expliquer pourquoi la génération accélère là, alors qu'elle ralentit sur H20 à 128 sessions. De même, les quatre systèmes comparés s'effondrent à 96 sessions sur Ascend, sans que la cause soit établie.

### Des comparaisons de configurations, pas de politiques

Les concurrents sont Dynamo, SMG et la 0.1.15. La publication émane du projet évalué, qui a réglé toutes les configurations. Elle affiche aussi ses revers : en désagrégé, de 8 à 64 sessions, la latence au 99e centile est pire que chez les trois références, et SMG fait parfois mieux en débit, en latence moyenne ou au premier token. Les auteurs reconnaissent eux-mêmes que protocole, tokenisation et politiques varient ensemble.

Trois réserves s'ajoutent. Avec un seul rejeu d'une heure et une seule graine, les écarts de 1 à 2 % ne départagent personne. En désagrégé, seule la version expérimentale de vLLM-Router recevait des correctifs côté moteurs pour suivre l'avancement du prefill et contourner la machine de lecture. Enfin, aucun essai ne retire un mécanisme à la fois : rien ne dit si le gain vient de l'admission par programme, du routage ou de leur combinaison. L'écart de 23 s avec Dynamo sur les premiers tours désigne plutôt le placement initial, tandis qu'après des intervalles courts Dynamo garde un meilleur délai moyen (15,56 contre 17,72 s).

L'adoption a un prix concret. L'ordonnancement par programme est sur la branche principale du projet, l'agent doit envoyer le même identifiant de programme à chaque tour, et les moteurs doivent exposer leurs événements de cache en gRPC. Une équipe qui auto-héberge des agents a surtout intérêt à rejouer ses propres traces à sa concurrence réelle, puisque le classement change d'un palier et d'un matériel à l'autre.

## Pourquoi ça compte
Avec les agents, un bon taux de cache ne suffit plus à juger une plateforme d'inférence : le placement des sessions et le temps passé à attendre deviennent des variables à part entière. L'ordonnancement par programme est une piste à suivre, dont les gains restent à confirmer par des mesures indépendantes.
