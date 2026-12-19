---
title: "Whiteboard — Code review for the 10,000-line PR"
date: 2026-12-19
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwhiteboard.build%2F%3Futm_source=tldrdev/1/010001a28915b5c2-f2dae1cd-c54f-4309-9161-50cfb33b3b69-000000/-BwL6i1BB5y0YXTx_LMFgkg-fD4258qFUmyAXO1SnT4=452"
keywords: ["revue de code", "pull request", "agents IA", "documentation vivante", "Whiteboard", "traces d'agent"]
theme: "Software"
tone: "news"
used_in: ["2026-12-19"]
---

## Résumé
Whiteboard est un outil de revue de code pensé pour les pull requests volumineuses, souvent produites par des agents IA. Il présente d'abord des vidéos et des diagrammes d'architecture, puis donne accès au code sous-jacent. Les traces d'agent, les exigences et les décisions de conception y sont reliées à leurs sources. L'outil est gratuit pour l'open source et les petites organisations, puis facturé 20 $ par utilisateur et par mois pour les équipes à partir du 31 janvier.

## Points clés
- Whiteboard propose de relire une PR en partant de vidéos et de diagrammes d'architecture, puis de descendre jusqu'au code.
- Les traces des agents, les exigences et les décisions de conception sont liées à leurs preuves, par exemple le prompt initial.
- Les agents poussent leurs traces et leurs preuves avec le code via la CLI `wb` ou MCP. L'équipe peut aussi laisser l'agent hébergé construire le walkthrough.
- Les commentaires peuvent porter sur un diagramme, une page ou une ligne de code. Ils se synchronisent avec la pull request via la GitHub App, et @devbot répond aux questions.
- L'outil est gratuit pour l'open source et pour les organisations de moins de 5 personnes. L'offre Team est gratuite jusqu'au 31 janvier, puis coûte 20 $ par utilisateur et par mois.
- Le code source doit être ouvert après un renforcement de la sécurité. L'auto-hébergement est en alpha, et Whiteboard Desktop est déjà open source.

## Analyse approfondie

### FONCTIONNALITÉS

Survolez pour prévisualiser.

- Commencez par les vidéos et les diagrammes d'architecture. Cliquez pour afficher le code qui se trouve dessous.
- Lisez les traces d'agent derrière une pull request. Les exigences et les décisions de conception renvoient vers leurs preuves, comme le prompt que vous avez donné.
- Commentez un diagramme, une page ou une ligne de code, puis approuvez. Mentionnez @devbot pour obtenir une réponse. Installez la GitHub App pour synchroniser les fils de discussion avec la pull request.
- Le code inchangé est replié. Filtrez le diff sur une partie de la modification et naviguez vers les définitions.

### COMMENT ÇA FONCTIONNE

Votre agent pousse ses traces et ses preuves en même temps que le code, avec la CLI `wb` ou MCP. Ensuite, regardez-le esquisser le walkthrough, ou faites-le construire par notre agent hébergé.

Chaque diagramme doit renvoyer vers le code qui se trouve dessous. Chaque affirmation sur une exigence ou une décision doit renvoyer vers sa source.

### À UTILISER POUR

- **Relier l'impact utilisateur au code** : parcourez une vidéo de votre application et suivez les chemins de code, du frontend au backend.
- **Relire le travail de n'importe qui** : voyez ce que fait une modification d'un FDE ou d'un PM avant de lire son diff.
- **Rester au fait de votre codebase** : utilisez les boards comme documentation vivante, ou comme digest de tout ce qui a changé depuis votre dernière visite.

### POUR COMMENCER

Connectez-vous avec GitHub. Connectez la GitHub App, ou utilisez votre propre token si votre équipe n'utilise pas encore Whiteboard.

### TARIFS

Toujours gratuit pour l'open source et pour les organisations de moins de 5 personnes. L'offre Team est gratuite jusqu'au 31 janvier, puis coûte 20 $ par utilisateur et par mois. Voir les tarifs.

### BIENTÔT

Nous ouvrirons le code source de Whiteboard après son renforcement en matière de sécurité. L'auto-hébergement est en alpha.

Intéressé ? Contactez-nous.

### VOIR AUSSI

- docs.whiteboard.build : lire la documentation.
- github.com/devdotfast/whiteboard : Whiteboard Desktop, open source.
- discord.gg/wYvd2cpMQg : discuter avec l'équipe.

## Pourquoi ça compte
Quand des agents IA produisent des PR de plusieurs milliers de lignes, la relecture ligne à ligne ne suffit plus. Whiteboard illustre une tendance de fond: relier le code à ses intentions, à ses traces et à ses preuves pour que la revue reste faisable.
