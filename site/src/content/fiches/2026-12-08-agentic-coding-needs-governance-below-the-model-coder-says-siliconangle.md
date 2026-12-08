---
title: "Agentic coding needs governance below the model, Coder says - SiliconANGLE"
date: 2026-12-08
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fsiliconangle.com%2F2026%2F12%2F04%2Fagentic-coding-outruns-processes-meant-govern-it-awsreinvent%2F%3Futm_source=tldrit/1/010001a250aa3cf8-e2a12b56-954a-435a-be69-e5c78c3bc33b-000000/90VZiZJWGkPjtO7gWlDdIXaLGRz7i5rw5dEAve5Xyfg=452"
keywords: ["agentic coding", "gouvernance IA", "Coder", "sandboxes", "entreprises régulées", "Claude Code"]
theme: "IA"
tone: "news"
used_in: ["2026-12-08"]
---

## Résumé
L'article de SiliconANGLE rapporte les propos de Josh Epstein, président et chief business officer de Coder, recueillis par theCUBE Research lors d'AWS re:Invent. Sa thèse centrale : le code généré par des agents IA arrive désormais dans les pipelines d'entreprise à un rythme que les processus de revue et de contrôle, souvent vieux de vingt ans, ne parviennent plus à absorber. Pour les banques et agences fédérales, la question n'est plus de savoir s'il faut déployer des agents de codage, mais à quel niveau de l'infrastructure placer la gouvernance. Epstein défend l'idée d'une "couche d'opération IA" située sous les modèles et les outils, seul endroit selon lui où un contrôle réel est possible, et met en garde contre l'illusion de sécurité offerte par les sandboxes seules.

## Points clés
- Le volume de code produit par les agents IA dépasse la capacité des entreprises à le tester, le relire et le mettre en production.
- Selon Epstein, la gouvernance efficace doit se situer dans une couche que les agents eux-mêmes ne peuvent pas atteindre ou modifier, "sous" les modèles et les outils.
- Coder, qui équipait historiquement des développeurs humains, a choisi de servir à la fois humains et agents plutôt que de tout réorienter vers les agents seuls.
- Un client bancaire d'Epstein a constaté que le code généré par les agents arrivait plus vite que les équipes humaines de sécurité et de produit ne pouvaient le réviser.
- Epstein compare la situation actuelle au cloud computing de 2004 : trop tôt pour figer des choix technologiques définitifs, d'où son conseil de prototyper sérieusement sans se précipiter ("aller en YOLO") sur des projets non critiques.
- Les sandboxes, bien qu'utiles, sont jugées "éphémères, sans contrôle ni frontière réelle" ; Coder y ajoute des environnements persistants avec authentification, autorisation, intégration continue et une passerelle d'audit, étendue aux agents cloud via Agent Relay, qui prend en charge Claude Code d'Anthropic.

## Analyse approfondie
### Les agents de codage dépassent les processus d'entreprise existants
Le "agentic coding" inonde les pipelines d'entreprise de logiciels écrits par des machines plus vite que les processus de gouvernance, vieux de plusieurs décennies, ne peuvent les absorber. Pour les banques, les agences fédérales et d'autres organisations régulées, la question n'est plus de savoir s'il faut déployer des agents de codage, mais où doivent se situer les contrôles.

La génération de code s'accélère bien au-delà de la capacité de nombreuses entreprises à la tester, la réviser et la mettre en production. Cet écart pousse certaines entreprises à regarder au-delà des garde-fous au niveau du modèle, vers l'infrastructure sous-jacente. Selon Josh Epstein, président et chief business officer de Coder, une gouvernance capable de suivre le rythme des agents doit se situer dans une couche que les agents eux-mêmes ne peuvent pas toucher.

« On parle de la couche d'opération IA », explique Epstein. « C'est la couche sous les modèles et les outils, et c'est le seul endroit où l'on peut gouverner. [...] On ne peut pas le faire si l'on essaie de gouverner au niveau du modèle. »

Epstein s'est exprimé auprès de John Furrier et Amit Eyal Govrin, de theCUBE Research, lors d'une diffusion exclusive sur theCUBE, le studio de streaming en direct de SiliconANGLE Media, pendant AWS re:Invent. Ils ont évoqué pourquoi le codage agentique met sous tension les cycles de revue des entreprises, comment la souveraineté façonne la gouvernance des agents, et pourquoi les sandboxes seules ne suffisent pas.

### Le codage agentique dépasse les processus hérités des entreprises
Coder a passé des années à construire une plateforme de développement pour des ingénieurs humains avant l'arrivée des agents de codage. À la mi-2025, les dirigeants produit et ingénierie de l'entreprise ont proposé d'abandonner la feuille de route existante pour tout centrer sur les agents, mais l'entreprise a finalement choisi de servir humains et agents simultanément, explique Epstein. Ses clients, parmi lesquels de grandes agences fédérales, des banques et des entreprises de logiciel, constatent désormais que les agents ne sont pas le goulot d'étranglement. Une banque lui a rapporté que le code généré par les agents arrivait plus vite que les équipes humaines de sécurité et de produit ne pouvaient le traiter en revue.

« De notre point de vue, et du point de vue de nos clients, ce sont tous ces processus d'entreprise vieux de vingt ans [qui posent problème] », déclare Epstein. « Les agents eux-mêmes ne peuvent pas être utilisés à leur pleine capacité, parce que les systèmes censés les gouverner aujourd'hui sont dépassés. »

Cette pression tente certaines organisations d'avancer vite et de régler les contrôles plus tard. Epstein compare ce moment au cloud computing en 2004, où il était trop tôt pour figer des choix technologiques. Son conseil : construire en visant l'endroit où l'on veut être dans un an, tout en maintenant le travail à un stade de prototype solide et mature, et en testant l'échelle et les processus sur des projets non critiques pour la mission.

« Malheureusement, si l'on part en mode YOLO sur ce sujet — ce que certains essaient de faire actuellement par peur d'être en retard —, ils vont avoir de gros problèmes », prévient Epstein. « Ce sont de gros problèmes, qui touchent nos plus grandes entreprises de services financiers. »

Le discours de Coder vise directement l'un des éléments d'infrastructure les plus discutés pour les agents : les sandboxes. Les panneaux publicitaires de l'entreprise à re:Invent annoncent aux participants que leurs agents ont dépassé leurs sandboxes. Coder continue de proposer des sandboxes et s'associe à des fournisseurs reconnus dans ce domaine, mais ses "workspaces" ajoutent des environnements persistants dotés d'authentification, d'autorisation et de points d'intégration continue intégrés, ainsi qu'une passerelle qui journalise l'activité des agents et des modèles à des fins d'audit. L'entreprise a étendu cette approche aux agents cloud via Agent Relay, un environnement d'exécution auto-hébergé qui prend désormais en charge Claude Code, d'Anthropic PBC.

« Les sandboxes reçoivent aussi plus de crédit en matière de gouvernance qu'elles n'en méritent réellement », estime Epstein. « Ce sont des environnements éphémères, sans contrôle et sans frontière. Chaque histoire d'évasion ["breakout"] dont on a parlé s'est produite en sortant de la sandbox. »

L'article renvoie ensuite à l'intégralité de l'entretien vidéo, dans le cadre de la couverture d'AWS re:Invent par SiliconANGLE et theCUBE, avec une mention de transparence précisant que theCUBE est un partenaire média payant de l'événement, sans contrôle éditorial de la part des sponsors.

## Pourquoi ça compte
Ce témoignage illustre une tension concrète de la vague "agentic coding" en entreprise : la vitesse de production de code par les agents dépasse déjà les capacités de revue humaine dans des secteurs très régulés (banque, secteur public), déplaçant le débat de gouvernance du niveau du modèle vers l'infrastructure d'exécution — un signal à suivre pour quiconque fait de la veille sur l'adoption entreprise de l'IA générative et ses garde-fous.
