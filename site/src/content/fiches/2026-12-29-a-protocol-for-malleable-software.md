---
title: "A protocol for malleable software"
date: 2026-12-29
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fstevekrouse.com%2Ffabric%3Futm_source=tldrnewsletter/1/010001a2bc651cfc-59801284-246d-440f-81c0-b4f74ffb43d2-000000/VwIPRpR7pv7XVariur73r3gZgZVxsXHPaudguzp6DAU=452"
canonical_url: "https://stevekrouse.com/fabric"
authors: ["Steve Krouse"]
keywords: ["logiciel malléable", "agents de code", "fork et pull request", "protocole en langage naturel", "injection de prompt", "auto-hébergement"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-29"]
---

## Résumé
Steve Krouse présente Fabric, un prototype de système pour construire des applications modifiables depuis la page elle-même, sur lequel tournent son site et ses autres applications. Son idée centrale est un protocole « mou », rédigé en anglais courant : un inconnu fait copier l'application sur sa propre infrastructure par son agent IA, la modifie, puis renvoie une proposition que le propriétaire accepte ou non. Le noyau annoncé est réduit (79 lignes de protocole, environ 660 lignes de JavaScript pour le programme de démarrage) et le reste passe par des plugins. L'expérimentation est très récente, avec un premier contributeur extérieur, Paul Kinlan, arrivé la veille de la publication.

## Points clés
- Fabric vise dix propriétés, dont des droits gradués du lecteur à l'administrateur, le versionnement, l'isolation des applications, l'indépendance vis-à-vis de l'hébergeur et du modèle d'IA, et des déploiements en 100 ms.
- Deux adresses suffisent à la collaboration entre copies : l'une pour forker le site, l'autre pour envoyer une proposition, sans compte.
- Les fonctions communes (éditeur de type Notion, commentaires, historique, authentification, curseurs, boîte de réception pour agents) sont des plugins, recopiés dans chaque application à la publication.
- Krouse dit avoir migré toutes ses applications en une journée avec l'aide de Claude Projects.
- Paul Kinlan a envoyé deux pull requests via son agent, toutes deux reprises, a créé un vérificateur de conformité au protocole et a porté son blog et 13 démos sur Fabric.

## Analyse approfondie

### Une contribution qui tient autant de la lettre que du patch

Le plus singulier dans Fabric n'est pas l'éditeur intégré au site, mais la façon dont deux copies d'une application se parlent. Un protocole classique fixe des champs, des types et des codes d'erreur, parce que les deux extrémités sont des programmes qui ne tolèrent aucun écart. Krouse part de l'hypothèse inverse : avec un modèle de langage à chaque bout, le format peut rester flou. L'agent du visiteur interroge le site, reçoit un mode d'emploi en anglais et se débrouille.

Le parcours est le suivant. L'adresse `/_fabric/fork` permet de récupérer le code et les données que l'auteur accepte de partager : le texte de l'essai et les commentaires publics, mais pas les adresses des commentateurs. Le visiteur héberge sa copie, en devient administrateur, paie la facture et la garde même si l'original disparaît. Pour rendre une amélioration, son agent poste sur `/_fabric/pull-requests` un texte libre : ce qui doit changer, pourquoi, comment, et comment le vérifier. S'il dispose des modifications exactes, il peut y joindre un JSON indiquant la version de départ et, fichier par fichier, l'ancien et le nouveau contenu.

L'exemple donné est un mode sombre destiné à la version 42 : quelques règles CSS qui suivent le réglage du lecteur, plus un lien vers une copie de démonstration. Le propriétaire est notifié, essaie, puis demande à son agent d'intégrer le changement, éventuellement en le retouchant. La proposition vaut donc autant comme intention que comme code.

Cette forme rejoint un mouvement déjà visible dans l'open source. Le 5 décembre, [Video.js annonçait fermer ses pull requests externes](https://allienne.fr/le-veilleur/fiches/2026-12-05-why-we-re-closing-pull-requests-on-video-js-video-js-open-source-video-player/), presque toutes écrites par IA et de qualité très inégale, et invitait les agents à ouvrir plutôt une issue, pour que ses propres bots écrivent le code. Fabric autorise les deux, demande ou patch, et laisse au propriétaire la réécriture. La différence est que le demandeur peut d'abord faire tourner son idée chez lui.

### Exécuter chez l'autre ne protège que la moitié du chemin

L'argument de sécurité de Krouse est net : ayant exploité un service exécutant du code d'inconnus, l'auteur ne veut plus en porter l'astreinte. Le fork déplace ce risque vers l'infrastructure du contributeur, et le protocole précise que rien de ce qui est envoyé ne s'exécute avant examen par le propriétaire.

La déduction qui s'impose est que l'exécution n'est pas le seul danger. Le propriétaire peut faire lire la proposition par son agent, et un texte libre écrit par un inconnu est précisément le support d'une injection de prompt, c'est-à-dire d'instructions cachées dans des données et suivies par le modèle. En juillet, [la faille GitLost](https://allienne.fr/le-veilleur/fiches/2026-07-09-gitlost-tricking-githubs-ai-agent-into-leaking-repos/) montrait qu'une simple issue publique suffisait à faire republier par l'agent de GitHub le contenu d'un dépôt privé. L'essai parle d'isolation des applications, mais ne dit rien des droits dont dispose l'agent qui lit les propositions ou répond dans la boîte de réception. Qui adopterait ce schéma aurait intérêt à priver cet agent de secrets et de droit de déploiement tant qu'un humain n'a pas validé.

La question vaut aussi dans l'autre sens : pointer son agent sur un site inconnu pour qu'il suive ses instructions et installe son code demande une confiance que le protocole n'établit pas.

### La divergence des copies reste à traiter

Les appuis sont un retour d'expérience de première main et une démonstration vivante : le site qui porte l'essai tourne sur Fabric et a été rédigé dessus. L'épisode Kinlan montre qu'un tiers a pu forker, contribuer deux fois et porter ses propres contenus. C'est encourageant, mais il s'agit d'un seul contributeur, manifestement motivé et bienveillant, sur une journée. Rien ne renseigne sur le tri de cent propositions médiocres ou hostiles. Les dix propriétés sont d'ailleurs présentées comme un rêve, et le texte n'apporte ni mesure des 100 ms ni exemple explicite d'une copie tournant hors de Cloudflare.

Le fork a aussi un revers. Le protocole décrit la remontée d'un changement vers l'original, pas la descente des correctifs de l'original vers les copies. Les plugins aggravent la question, puisque chaque application en détient sa propre copie, une bizarrerie que Krouse reconnaît, en se demandant s'il faudrait des bibliothèques. On peut en déduire qu'une faille dans le plugin d'authentification devrait être corrigée application par application, et fork par fork. La licence sous laquelle le code forké peut être réutilisé n'est pas non plus précisée.

Pour une équipe, l'intérêt immédiat est moins Fabric lui-même, encore au stade du prototype, que le patron qu'il isole : publier, à côté d'un outil, un mode d'emploi lisible par les agents, accepter des demandes accompagnées d'un moyen de vérification et d'une démonstration, et garder la décision du côté du propriétaire. Ce patron se teste sur un outil interne, où les contributeurs sont connus et où le flou du format coûte peu.

## Pourquoi ça compte
Fabric esquisse une collaboration entre applications où des agents forkent, proposent et discutent sans plateforme ni compte communs. C'est une piste à suivre pour le logiciel malléable, à condition de surveiller comment elle traitera les propositions hostiles et la mise à jour des copies.
