---
title: "Managers, here's why you should still hire human engineers"
date: 2026-12-29
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.seangoedecke.com%2Fmanagers-heres-why-you-should-still-hire-human-engineers%2F%3Futm_source=tldrnewsletter/1/010001a2bc651cfc-59801284-246d-440f-81c0-b4f74ffb43d2-000000/eRnH-OMKGRcvZzbPYe0jkcQY9Wu0iCMtdm7DgAwIVlk=452"
canonical_url: "https://www.seangoedecke.com/managers-heres-why-you-should-still-hire-human-engineers/"
authors: ["Sean Goedecke"]
keywords: ["agents de code", "recrutement d'ingénieurs", "maintenance logicielle", "supervision humaine", "usines logicielles", "management"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-29"]
---

## Résumé
Sean Goedecke, ingénieur, répond aux managers tentés de remplacer leurs équipes par des « usines logicielles » : le moment n'est pas venu. Les LLM restent selon l'auteur dépendants d'un pilotage expert, et personne ne sait s'ils peuvent maintenir un produit pendant des années. L'article s'appuie sur l'expérience quotidienne des agents de code et sur le fait qu'Anthropic et OpenAI continuent de recruter activement des ingénieurs. La conclusion est que le duo humain-LLM, dit « centaure », surpasse nettement chacun des deux pris séparément.

## Points clés
- Un même modèle donne des résultats très différents selon l'expertise logicielle de la personne qui le pilote.
- Les LLM commettent des erreurs qu'un humain ne ferait pas, et qui s'amplifieraient sans personne pour les arrêter.
- La maintenance d'un produit sur plusieurs années par des LLM reste un pari non vérifié.
- Les démonstrations spectaculaires évitent les données persistantes, les clients, la réglementation et la durée.
- L'article ne se prononce pas sur la taille des équipes : il est possible qu'il faille moins d'ingénieurs.

## Analyse approfondie
Le trait le plus singulier du billet est son aveu : l'argumentaire revient en grande partie à demander au lecteur de faire confiance à l'auteur. Le manager visé ne voit pas les erreurs que ses ingénieurs rattrapent, précisément parce qu'ils les rattrapent. Goedecke dit passer ses journées à remettre sur les rails des agents de code, les siens comme ceux des autres. C'est un retour d'expérience, sans mesure ni incident détaillé, livré par une personne qui reconnaît avoir un intérêt dans la réponse.

### Le modèle ne vaut que ce que vaut son pilote

La mécanique décrite est la suivante : un LLM amplifie la compétence de qui le guide. L'ingénieur repère les fautes d'architecture évidentes, réaligne le modèle sur la direction de l'entreprise et le pousse fermement vers un résultat qui fonctionne. L'exemple le plus parlant concerne les idées de produit. Interrogé sur les fonctionnalités à construire, un modèle puissant mêlerait propositions évidentes et mauvaises propositions, s'attacherait à certaines des mauvaises et résisterait à la contradiction. Une personne incapable de les identifier les laisserait donc passer. L'auteur invite chacun à refaire l'essai dans son propre domaine d'expertise, ce qui est la partie la plus vérifiable du raisonnement.

Vient ensuite l'étrangeté des LLM. Ils font parfois des choses qu'aucun humain ne ferait, comme approximer un système d'IA avec du code classique, sans apprentissage automatique. Aujourd'hui, quelqu'un demande régulièrement pourquoi l'agent a fait cela. Retirer cette personne ne supprime pas le comportement : il persiste et se compose avec les suivants. Le point est plausible, mais la vitesse de cette dérive n'est pas quantifiée. Elle décide pourtant de tout : une équipe réduite qui relit chaque semaine suffit peut-être, ou peut-être pas.

Les démonstrations ne permettent pas de trancher. Réécrire ffmpeg pour l'accélérer impressionne, mais sans données persistantes une erreur se corrige facilement. Une démonstration n'a pas non plus de clients aux demandes contradictoires, d'urgences, d'obligations légales ni de lendemain. L'auteur ajoute en note que la conformité relève d'arbitrages de jugement, pour lesquels les LLM, trop averses au risque, seraient très mauvais. Cette grille reste utile même pour qui rejette la conclusion : elle indique ce qu'un pilote interne doit inclure avant de prouver quoi que ce soit, à savoir des données à migrer, des utilisateurs réels et plusieurs cycles d'évolution.

### Maintenir pendant des années, un risque que personne ne sait chiffrer

L'argument le plus solide est une asymétrie. Des équipes humaines savent entretenir un logiciel très rentable pendant des décennies, alors que rien ne montre qu'un produit « vibecodé » (généré par IA sans réelle maîtrise du code) atteindra la longévité de Chrome ou de JIRA. Des modèles futurs pourraient réécrire entièrement un système devenu inextricable et migrer ses données, mais c'est une hypothèse. L'absence de preuve ne démontre pas l'échec, et Goedecke ne le prétend pas : il s'agit d'un pari dont l'enjeu est le produit lui-même.

Une mesure partielle existait sur ce terrain. Le 9 mars, [le benchmark SWE-CI](https://allienne.fr/le-veilleur/fiches/2026-03-09-swe-ci-coding-agent-benchmark/) évaluait des agents sur des historiques de 233 jours et 71 commits en moyenne : la plupart des modèles d'alors introduisaient des régressions dans plus de 75 % des tâches, et seule la série Claude Opus passait la barre des 50 % de tâches sans régression. Cela donne du corps à l'inquiétude, sur quelques mois de vie d'un code et non sur des années.

Une note de bas de page concède par ailleurs un point gênant : même si le risque ne se réalise jamais, ou pas tout de suite, les économies immédiates peuvent rendre le remplacement rationnel pour le manager. L'auteur répond que la limite pourrait surgir à tout moment, que la manœuvre est assez détestable et qu'elle nuirait durablement à la réputation. Il est conseillé d'attendre qu'une première licorne entièrement vibecodée prouve la viabilité du modèle.

### Recruter des ingénieurs ne dit ni combien, ni lesquels

L'argument censé dispenser de croire l'auteur sur parole est celui des laboratoires : avec des modèles disponibles des mois avant le public et des essaims massifs d'agents, Anthropic et OpenAI recrutent toujours agressivement. Le signal compte, car ces entreprises auraient tout intérêt à automatiser. Il reste indirect : une société en forte croissance peut embaucher tout en ayant besoin de moins de monde par produit. Il ne vaut pas non plus pour tous les profils. Le 3 novembre, [un billet sur le recrutement des juniors](https://allienne.fr/le-veilleur/fiches/2026-11-03-a-proposal-how-to-hire-junior-engineers-in-the-age-of-ai/) rapportait que la part de juniors dans les embauches d'Anthropic serait passée de 27 % à 9 % depuis 2025.

L'ajout publié après les commentaires de Hacker News resserre d'ailleurs la thèse : avoir besoin de moins d'ingénieurs est « probablement vrai », et le billet ne tranche pas. Il réfute donc le remplacement total, pas la réduction d'effectifs, qui est sans doute la décision la plus fréquente à prendre. La position est aussi explicitement datée. Le 9 mars, [le même auteur doutait que son métier existe encore dans dix ans](https://allienne.fr/le-veilleur/fiches/2026-03-09-will-my-job-still-exist/), jugeant les juniors et profils intermédiaires exposés en premier. Le « pas encore » d'aujourd'hui ne contredit pas ce pronostic : il décrit une étape, sans dire combien de temps elle durera.

Reste la pique sur les managers, que certains commentateurs jugeaient plus faciles à licencier. Goedecke répond que leur fonction, peut-être la seule, est de rendre des comptes, ce qu'un LLM ne peut pas faire, et qu'ils ne partiront qu'une fois leurs équipes disparues. L'affirmation est posée sans démonstration.

## Pourquoi ça compte
Le billet offre un test simple pour les annonces d'usines logicielles : y a-t-il des données persistantes, des clients, des règles à respecter et une maintenance dans la durée ? Il rappelle aussi que le refus du remplacement total ne règle pas la question de la taille et de la composition des équipes.
