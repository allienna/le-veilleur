---
title: "When non-devs open PRs"
date: 2026-12-30
url: "https://elinkc09.newsletter.manager.dev/ss/c/u001.Yvuu5RUQFtbMIciNWvvH_G1XDPxePGlEXxQImIG71K7VF1Y-zlDK9oKYC5A9xLeIRavf4lR82_Rb-omHBTxseNH8jEP8D2KEaD65CmYdeZtxW9PRug3oCD-YgaLXsTv4AGv2JCqB2SsYC09hO457yC48xK7P_3Iahs361UxfB0P1K_QYRyF1iv8xOq5CNZ_PJqqn0FUw_RCqxp75GhE2VuIAshuVTzkknhFoXcOxEeYhyUNTgdDsF1t0aJN_Aiu7i0lo7331OezNqbUcueIijDYhoGX0husIiZgmQT5k2f_hPq4UEmKR3c6Ess4gYxBIDFgZ6DmgcfWkYcPpJbEWS0thDoAl8PAKXYdolr6_s3Y/4wz/CRK5Aek3QxSY3-0ZLBb1FQ/h14/h001.2DzftdDDUvGNn_vUd05EFW2uSH4h2np6XWbA4K-GKLs"
canonical_url: "https://www.manager.dev/newsletter/when-non-devs-open-prs?sid=sub_cf2173a5-2637-4be3-b36b-13aac6fa5ad9&_bhlid=3d19cb9bd1088ebbfc91b3a69dcb7d6c0af61828"
keywords: ["contributions des non-développeurs", "pull requests", "revue de code", "management d'ingénierie", "agents de code", "responsabilité en production"]
theme: "Leadership"
tone: "opinion"
used_in: ["2026-12-30"]
---

## Résumé
Un engineering manager raconte les difficultés rencontrées depuis avril 2026, quand des non-développeurs de son équipe ont commencé à ouvrir des pull requests (PR) avec l'aide de l'IA. Selon des données fournies par Linear, sponsor de l'article, la part des PM et designers ayant rattaché une PR à un ticket qui leur était assigné est passée de 1-3 % à 8-10 % en juin 2026. L'article reconnaît des gains réels d'autonomie et de communication, mais juge que la revue, la formation, le périmètre, l'astreinte et la priorisation restent sans solution éprouvée à grande échelle. Il propose des pistes provisoires, dont un binôme entre chaque non-développeur et un développeur.

## Points clés
- La part des CPO et CEO ayant utilisé une fonction IA de Linear, écriture de code ou session d'agent en lecture seule, est passée de moins de 10 % à plus de 30 % en six mois.
- Les bénéfices cités sont des allers-retours plus courts, des retouches d'interface prises en charge par les designers et une plus grande autonomie des métiers.
- Une PR de 10 000 lignes d'un designer mêlait retouches de texte, CSS et une fonctionnalité dont le backend était entièrement simulé.
- Les pistes envisagées sont un binôme développeur/non-développeur, une formation de base et un périmètre limité aux changements simples.
- Le travail d'accompagnement est lourd et risque de rester invisible, le crédit allant au contributeur non technique.

## Analyse approfondie
### Une preview qui marche peut cacher un backend inexistant
L'épisode le plus instructif est celui d'un designer à qui l'on avait, en substance, donné l'URL du dépôt et un accès à Claude avant de le laisser faire. Le résultat : une PR de 10 000 lignes où de petites retouches voulues côtoyaient une grosse fonctionnalité nécessitant du travail côté serveur. L'agent a contourné la difficulté avec des *mocks*, c'est-à-dire des réponses factices qui imitent un backend absent. Le designer n'a pas compris que cela posait problème.

On peut en déduire que la preview, l'environnement temporaire où l'on essaie une PR avant sa fusion, ne suffit pas comme contrôle. Elle montre un comportement apparent, pas la façon dont il est obtenu. Or l'article la place au centre de deux dispositifs. C'est d'abord un outil de communication : au lieu d'un document de spécification ou d'un prototype, un PM montre dans le produit réel ce qui est attendu. C'est ensuite une étape du parcours de formation prévu, avec la lecture des *diffs* (les lignes ajoutées et retirées) pour vérifier qu'on a obtenu ce qu'on voulait et rien d'autre.

La première fonction reste intacte même avec un code médiocre, puisqu'une PR peut servir de spécification exécutable sans être fusionnée telle quelle. La seconde suppose une compétence que le débutant n'a pas encore. La formation prévue est d'ailleurs modeste et concrète : livrer un changement trivial de bout en bout, comprendre chaque étape, garder les PR petites, tester en production et savoir comment annuler. L'auteur doit la donner pour la première fois le lendemain de la rédaction et dit ignorer si ce programme est le bon.

Le contre-exemple positif est parlant aussi. Une personne chargée de la recherche utilisateur, sans expérience du code, a monté presque seule une page de test d'un nouvel angle commercial, branchée sur le vrai parcours d'inscription et le design existant, piloté les campagnes payantes, puis décidé d'abandonner l'idée. L'ingénieur a seulement aidé au raccordement à la connexion et survolé les PR. Il s'agit d'une expérience jetable et bien circonscrite, ce qui explique sans doute en partie sa réussite.

### La barrière repose sur des ingénieurs, un par un
Pour la revue, deux formules ont été écartées ou jugées fragiles. Laisser relire « qui veut » a donné des PR oubliées dans un canal Slack. Les confier à l'ingénieur chargé des correctifs urgents paraît intenable : ces PR passeraient toujours en dernier, et l'attente multiplie les conflits de fusion. Le pari actuel est le binôme : l'auteur avec le PM, un autre ingénieur avec le designer.

Le binôme règle la question de l'attribution, pas celle de la charge. Il mobilise un développeur par contributeur, ce qui s'accorde mal avec une diffusion large. L'article reconnaît n'avoir vu aucun système tenir à grande échelle, et son expérience porte sur un faible volume : un designer depuis avril, un PM depuis quelques semaines.

Le périmètre, lui, est contrôlé à la main. La recommandation est de commencer par des zones très simples, avant toute logique plus complexe. Le seul incident rapporté montre la faiblesse de ce filet : une PR a touché ce qu'elle ne devait pas, la revue ne l'a pas vu, et la surveillance en production a permis à l'auteur de le corriger. Pour l'astreinte, la réponse provisoire est que l'équipe entière porte le problème.

Une partie de ce contrôle pourrait être automatisée, ce que l'article n'explore pas. Le 25 décembre, [une démonstration de logiciel modifiable par les métiers](https://allienne.fr/le-veilleur/fiches/2026-12-25-the-future-of-frontend-will-be-malleable-software-alexop-dev/) imposait à chaque proposition des vérifications de types, de design tokens et des tests de bout en bout, avant une PR en brouillon que seul un développeur pouvait fusionner. Elle montrait aussi la limite : un prix au litre calculé à partir du mauvais prix passait le contrôle de types. L'automatisation peut donc filtrer une partie des erreurs, sans remplacer le jugement du relecteur sur le fond.

### Le gain est visible chez l'un, le coût chez l'autre
L'argument le plus managérial concerne la reconnaissance. Le contributeur est salué pour sa maîtrise de l'IA, tandis que l'ingénieur qui a expliqué, relu et réparé n'est pas mentionné. L'EM estime que son rôle est de rendre ce coût explicite, sous peine d'une pente que l'équipe subira.

Cette tension pèse sur le bilan annoncé. Les retouches CSS confiées aux designers sont censées libérer les ingénieurs, mais aucune mesure ne permet de savoir si le temps économisé dépasse le temps d'accompagnement. Le cas de deux PM de l'entreprise va plus loin : en lisant les commentaires, leur code, frontend comme backend, était devenu acceptable. Tous deux ont pourtant conclu que cet apprentissage n'était pas le meilleur usage de leur temps face au travail de produit. Savoir si un non-développeur peut produire du code correct compte donc moins que savoir s'il doit y consacrer ses heures.

Quant à l'ampleur du phénomène, les chiffres demandent de la prudence. Ils viennent de Linear, qui sponsorise la publication, et l'auteur dit aussi migrer sa propre équipe vers cet outil. La hausse de 1-3 % à 8-10 % est nette, mais elle compte des personnes ayant rattaché une PR, sans dire combien de PR, de quelle taille, ni combien ont été fusionnées. La statistique sur les dirigeants inclut des usages en lecture seule et ne prouve donc pas qu'ils codent. L'article présente le premier chiffre comme un plancher, car beaucoup de PR ne sont rattachées à aucun ticket ; rien n'indique en revanche que les clients de Linear représentent l'ensemble des entreprises.

Le reste est un retour d'expérience d'une seule équipe, présenté honnêtement comme une série d'essais et d'échecs. Il ne permet pas de valider le binôme ou la formation, mais fournit les questions à trancher avant d'ouvrir le dépôt : qui relit, qui répond d'une panne et quel temps est réservé à ce travail.

## Pourquoi ça compte
Les agents de code font de la contribution des non-développeurs un sujet d'organisation, de responsabilité et de charge pour les équipes d'ingénierie, et plus seulement d'outillage. Ce témoignage en donne des exemples concrets d'échec, utiles avant de fixer des règles, même s'il ne propose pas encore de méthode éprouvée.
