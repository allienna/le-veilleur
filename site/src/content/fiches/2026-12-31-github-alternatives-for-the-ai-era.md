---
title: "GitHub alternatives for the \"AI era\""
date: 2026-12-31
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fblog.pragmaticengineer.com%2Fgithub-alternatives-for-the-ai-era%2F%3Futm_source=tldrnewsletter/1/010001a2c6ad7513-644996f9-b1ef-40b3-a658-3149183334a0-000000/KK2a1VMeWg-BGNkhQ6l1B90Q7oOJnDH0Fi4rz2iRSaE=452"
canonical_url: "https://blog.pragmaticengineer.com/github-alternatives-for-the-ai-era/"
authors: ["Gergely Orosz"]
keywords: ["GitHub", "forge logicielle", "développement agentique", "hébergement Git", "fiabilité", "Entire"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-31"]
---

## Résumé
En réponse à un lecteur, l'auteur passe en revue les solutions capables de remplacer GitHub, dont la fiabilité s'est fortement dégradée, selon lui parce que la plateforme n'était pas prête pour un volume de code produit par les agents multiplié par dix ou plus. Il juge les alternatives éprouvées encore rares et place en tête Entire, fondée par Thomas Dohmke, dernier CEO de GitHub. Anthropic et OpenAI ont construit leurs propres systèmes, fermés, tandis que les autres options ont des limites de maturité, de périmètre, de confidentialité ou de politique d'usage. L'auteur déclare être investisseur d'Entire.

## Points clés
- GitHub serait passé sous les 90 % de disponibilité sur l'année écoulée, soit environ trois jours par mois avec des pannes, et resterait sous les 95 %.
- Entire est compatible avec GitHub par mise en miroir, propose Trails à la place de la pull request et revendique plus de 400 pushes par seconde.
- Anthropic (Scion) et OpenAI (Pando) ont développé des solutions internes non ouvertes, OpenAI ayant toutefois publié les principes d'architecture de la sienne.
- Code Storage (Pierre, racheté par OpenAI), Cursor Origin, devenu Grok Build, et Cloudflare Artifacts présentent chacun des réserves importantes.
- Codeberg, GitLab et plusieurs très jeunes projets complètent le panorama.

## Analyse approfondie
### Un conseil d'achat rendu par un investisseur

La particularité de ce panorama tient à son palmarès. La solution désignée comme la plus sérieuse, Entire, est aussi celle dans laquelle l'auteur a investi. Il le signale en fin de texte, avec un ancien investissement dans Graphite, dont l'équipe a créé Cursor Origin, et un passé d'employé de Microsoft, propriétaire de GitHub, remontant à quatorze ans.

La question posée combine trois critères : fiabilité, débit et flux de travail adaptés aux agents. Sur le débit, Entire annonce plus de 400 pushes par seconde (un push étant l'envoi de commits vers le dépôt distant), environ dix fois plus que les autres offres du marché. Aucun protocole de mesure n'accompagne ce chiffre : taille du dépôt, nombre de branches, concurrence sur une même référence, latence en lecture. Il faut donc le traiter comme une donnée d'éditeur.

Sur les flux de travail, Trails remplace la pull request par un objet conçu pour des agents qui repoussent sans cesse des modifications après chaque retour. L'idée répond à un vrai décalage, puisque la pull request suppose un auteur qui soumet puis attend. Le fonctionnement de Trails n'est cependant pas détaillé.

L'argument le plus concret est un retour d'usage : l'auteur a mis son dépôt en miroir sur Entire, c'est-à-dire qu'une copie synchronisée y est maintenue, et peut continuer à travailler quand GitHub tombe. Cette voie permet d'essayer sans migrer. Le texte ne dit toutefois rien de ce qui entoure le code, comme l'intégration continue, les tickets, les droits d'accès ou le prix d'Entire. Or une forge, plateforme qui réunit hébergement et outils de collaboration, ne se résume pas à son serveur Git.

La liste des autres options est surtout utile par ses motifs d'exclusion. Cursor Origin, en bêta précoce, manque de journaux d'audit et d'authentification unique. L'auteur lui reproche surtout un antécédent : l'outil en ligne de commande Grok aurait envoyé en secret tous les fichiers locaux vers le cloud. Cloudflare Artifacts n'est qu'une brique de stockage sans interface, sans tarifs ni limites clairs. Code Storage a un avenir incertain depuis son rachat par OpenAI, encore soumis à l'approbation des régulateurs. Codeberg, service associatif reposant sur le logiciel Forgejo, interdit les projets majoritairement écrits par de l'IA générative, ce qui l'écarte précisément pour le public visé. Quant aux jeunes pousses, l'une d'elles a deux mois et 89 étoiles : ce sont des projets à surveiller plus que des remplaçants.

### GitHub n'est pas resté immobile

La fiabilité est le point de départ, avec un écart spectaculaire : moins d'un « neuf » signifie plus de 10 % du temps en incident. Le texte ne précise pas quels services sont comptés, alors qu'une panne d'une fonction annexe et un push impossible n'ont pas le même effet. L'absence de CEO depuis le départ de Dohmke, mi-2025, coïncide avec les difficultés, mais rien n'établit qu'elle les cause.

La hausse de charge, elle, est documentée. Le 9 octobre, [GitHub faisait état](https://allienne.fr/le-veilleur/fiches/2026-10-09-building-git-infrastructure-for-agent-scale-development/) de pushes multipliés par 4,9 en un an et d'une architecture où durabilité et capacité de lecture se gênaient mutuellement. C'est moins que le facteur dix avancé, sur un total qui mêle tous les usages, mais le mécanisme est confirmé par l'intéressé.

Surtout, l'auteur écrit qu'on ne voit pas clairement comment GitHub répond au développement agentique. Une réponse est pourtant publique : [une nouvelle architecture de stockage, Rubicon](https://allienne.fr/le-veilleur/fiches/2026-12-14-inside-githubs-new-git-storage-architecture/), présentée dans une fiche du 14 décembre, en préversion privée limitée avec un élargissement prévu début 2027. Elle ne répare pas les pannes actuelles et ses performances viennent de tests internes. Elle change néanmoins la décision : pour une équipe gênée surtout par le débit, un miroir et quelques mois d'observation peuvent valoir mieux qu'une migration.

### Les géants ne prouvent pas que tout le monde doit partir

Les cas d'Anthropic et d'OpenAI servent à montrer que GitHub ne tient pas la charge agentique. Leur portée est plus étroite. Le 15 octobre, [Anthropic expliquait avoir conçu Scion](https://allienne.fr/le-veilleur/fiches/2026-10-15-redesigning-source-control-at-anthropic/) parce que git lui-même ne convenait plus à son monorepo, passé d'environ 2 500 à plus de 30 000 changements fusionnés par jour. Le problème dépasse donc l'hébergeur : changer de forge en gardant git ne reproduit pas ce que Scion a fait, et peu d'organisations connaissent ce volume sur un seul dépôt.

Pour la plupart des équipes, la question posée recouvre ainsi deux besoins distincts. Le premier est la continuité de service, qu'un miroir peut traiter à peu de frais, à condition de vérifier que la chaîne de déploiement sait s'y brancher. Le second est le passage à l'échelle avec des flottes d'agents, qui ne justifie un changement qu'après avoir mesuré son propre rythme de pushes et de fusions. Le texte ne fournit aucun seuil pour situer ce basculement, ni de comparaison de disponibilité entre les alternatives, alors que la fiabilité figurait en tête de la demande.

## Pourquoi ça compte
La forge logicielle, longtemps un choix par défaut, redevient un sujet d'architecture et de continuité de service sous la pression des agents. Ce panorama aide à repérer les acteurs à suivre, à condition de lire son classement en tenant compte des intérêts déclarés de l'auteur.
