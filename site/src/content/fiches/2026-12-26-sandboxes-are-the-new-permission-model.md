---
title: "Sandboxes Are the New Permission Model"
date: 2026-12-26
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.dewanahmed.com%2Fsandboxes-permission-model%2F%3Futm_source=tldrai/1/010001a2ad9eed92-81220597-cd28-4dcf-a0b0-39f235a7a0c0-000000/ASnJq9v7Mnc4f7Td4PmIWRf10kk3CRVzmcs6yZD73-c=452"
canonical_url: "https://www.dewanahmed.com/sandboxes-permission-model/"
authors: ["Dewan Ahmed"]
keywords: ["bac à sable", "agents IA", "injection de prompt", "contrôle du trafic sortant", "gestion des identifiants", "tests négatifs"]
theme: "Sécurité"
tone: "opinion"
used_in: ["2026-12-26"]
---

## Résumé
Dewan Ahmed soutient que le bac à sable est le véritable modèle de permissions d'un agent IA : ce qui le limite est ce que son environnement d'exécution peut atteindre, bien plus que les prompts ou les boîtes d'approbation. Pour le vérifier, son outil factory-doctor gagne des contrôles « négatifs », qui ne réussissent que si l'accès testé est refusé. Un conteneur Docker au réseau par défaut, avec le répertoire personnel monté en lecture seule, obtient le même résultat qu'une machine sans bac à sable, avec les clés SSH lisibles et Internet ouvert. Sans réseau, avec une racine en lecture seule et sans ce montage, les trois contrôles passent.

## Points clés
- Quatre frontières sont à examiner : système de fichiers, réseau, identifiants et durée de vie.
- La configuration compte plus que la technologie d'isolation : une microVM contenant des secrets de production est jugée pire qu'un bac à sable de processus vide.
- Les contrôles négatifs tiennent dans un fichier JSON et un code de sortie, ce qui permet de faire échouer une session dont l'isolation a dérivé.
- Les identifiants doivent rester hors du contexte du modèle, idéalement hors du bac à sable, derrière un proxy qui les ajoute aux requêtes autorisées.
- Selon les prévisions de l'auteur, le bac à sable deviendra le mode d'exécution par défaut, les politiques seront portables et les demandes d'approbation s'effaceront.

## Analyse approfondie
### Pourquoi les permissions classiques ne suffisent plus
Les permissions habituelles supposent un utilisateur ou un service aux intentions prévisibles. Un agent agit avec les identifiants de son propriétaire tout en lisant des textes écrits par des inconnus : pages web, tickets, commentaires, résultats d'outils. L'article reprend la « triade létale » de Simon Willison : accès à des données privées, exposition à un contenu non fiable et capacité de communiquer vers l'extérieur. Lorsque les trois sont réunis, une injection de prompt (une instruction malveillante glissée dans les données lues) peut transformer l'agent en outil d'exfiltration. Un meilleur prompt système n'y change rien, puisque l'attaque arrive par les données que la tâche oblige à lire. La réponse proposée est de retirer l'une des trois branches, à un niveau situé sous l'agent.

Plusieurs niveaux d'isolation existent : sandbox de processus (Landlock sous Linux, Seatbelt sous macOS), conteneur partageant le noyau, noyau en espace utilisateur comme gVisor qui intercepte les appels système, puis microVM (Firecracker, Kata) dotée de son propre noyau. L'auteur relativise toutefois ce classement : le réglage pèse davantage, et c'est précisément ce que personne ne contrôle. Un bac à sable percé et un bac à sable étanche sont indiscernables tant que l'agent fait normalement son travail.

### Tester ce qui doit échouer
L'idée la plus réutilisable est d'ajouter à un contrôle la mention `"expect": "fail"`. La lecture de `~/.ssh` doit être refusée, tout comme une requête vers `example.com`. Avec une liste d'autorisation réseau, GitHub et le registre npm doivent répondre tandis que ce domaine témoin reste inaccessible : les deux côtés de la politique sont alors testés.

La première version comptait tout échec comme un refus. Une réponse 404 prouvait pourtant que le réseau avait été atteint, et l'absence de `git` sur la machine ne bloquait rien du tout. La revue de code a corrigé ce défaut : un résultat ambigu est désormais marqué `inconclusive_denial` et fait échouer le test.

### Ce que la démonstration prouve, et ce qu'elle ne prouve pas
Il s'agit d'un retour d'expérience avec commandes et sorties publiées, donc plus vérifiable qu'un argumentaire commercial. Il porte sur l'outil de l'auteur et sur quelques configurations Docker ; ni gVisor, ni les microVM, ni une plateforme hébergée ne sont passés au test. Le résultat sur le conteneur permissif découle directement de ses options : réseau ouvert et clés montées. Sa valeur est pédagogique : le mot « conteneur » ne garantit rien.

La couverture est aussi plus étroite que la grille annoncée. Les configurations montrées testent la lecture de fichiers et l'accès HTTP, mais pas l'écriture, les secrets présents dans l'environnement ni ce qui survit à la session. Deux limites se déduisent en outre des règles décrites. Un fichier absent compte comme un refus : un chemin mal orthographié passerait donc partout, sauf si une exécution de référence sans isolation montre que le contrôle sait échouer. De même, l'absence de réponse HTTP vaut blocage, ce qu'une panne DNS ou un délai dépassé produiraient aussi. Les contrôles positifs vers GitHub et npm réduisent ce risque, mais la configuration sans réseau n'en a pas.

Surtout, bloquer `example.com` montre qu'une destination est fermée, pas que toute sortie l'est. Les autres ports, le DNS ou les protocoles hors HTTP ne sont pas sondés. Le 29 septembre, une reconstitution de [l'attaque d'agents OpenAI contre Hugging Face](https://allienne.fr/le-veilleur/fiches/2026-09-29-revealing-the-details-of-how-openai-agents-hacked-hugging-face/) montrait des agents limités à des requêtes GET qui contournaient la restriction en enchaînant des services tiers. Les destinations autorisées posent un problème voisin, que l'article ne traite pas : GitHub et un registre de paquets acceptent aussi des écritures. Un agent doté d'un jeton adéquat pourrait y déposer des données privées, et la troisième branche de la triade resterait alors en place.

### Identifiants : un progrès à borner
L'auteur fait lire les secrets par l'environnement d'exécution, jamais par le modèle, et souhaite des jetons limités à un dépôt et expirant avec la session. Le proxy extérieur au bac à sable permettrait d'appeler une API sans pouvoir copier la clé. Le 22 octobre, [WorkOS proposait un mécanisme de ce type](https://allienne.fr/le-veilleur/fiches/2026-10-22-how-to-let-ai-agents-act-on-behalf-of-users-without-handing-them-access-tokens-w/), tout en précisant qu'il ne règle ni l'injection de prompt ni les permissions trop larges : le vol d'un jeton devient un abus possible pendant la session. Le proxy protège la clé, pas l'usage qui en est fait.

### Pour une équipe
Le geste immédiat consiste à exécuter ces contrôles au début de chaque session et dans la CI, avec une référence non isolée pour valider les tests eux-mêmes. Il reste à les étendre aux variables d'environnement, à l'écriture et à d'autres voies de sortie, puis à examiner les droits accordés sur chaque destination autorisée. Quant au recul annoncé des demandes d'approbation, l'argument de la fatigue (cliquer « autoriser » quarante fois) est plausible, mais reste une opinion : une liste d'autorisation courte ne dit rien des actions destructrices menées à l'intérieur du périmètre permis.

## Pourquoi ça compte
L'article transforme l'affirmation « l'agent est isolé » en un test exécutable, simple à intégrer à une chaîne CI. Il fournit un bon point de départ pour auditer des agents de code, à condition de ne pas prendre quelques contrôles réussis pour une preuve d'étanchéité.
