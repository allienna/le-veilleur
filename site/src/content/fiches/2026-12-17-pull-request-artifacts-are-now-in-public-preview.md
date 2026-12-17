---
title: "Pull request artifacts are now in public preview"
date: 2026-12-17
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fblog.github.com%2Fchangelog%2F2026-12-15-pull-request-artifacts-public-preview%2F%3Futm_source=tldrnewsletter/1/010001a27ea13cee-9ad94131-2992-4597-81ab-a84049341637-000000/jxkWLf1V0fa7HjJ-FfxLYAKGAQOyTp38DPXizFgfWvE=452"
keywords: ["GitHub", "pull request", "artifacts", "agents IA", "revue de code", "aperçu public"]
theme: "Software"
tone: "news"
used_in: ["2026-12-17"]
---

## Résumé
GitHub lance en préversion publique un onglet **Artifacts** sur les pull requests. Cet onglet permet aux personnes, aux applications et aux agents d'y attacher des analyses, des démos et d'autres preuves interactives concernant une modification. Les artefacts sont des fichiers Markdown ou HTML, éventuellement liés à un commit précis. Ils sont publiables via l'API REST, la CLI GitHub ou le serveur MCP de GitHub. L'objectif est d'accélérer les revues et de renforcer la confiance dans le code écrit par des agents.

## Points clés
- Les pull requests disposent d'un onglet **Artifacts**, où l'on attache des fichiers Markdown (avec images et vidéos) ou HTML (interactifs), chacun pouvant être rattaché à un commit précis.
- Cas d'usage cités : comparaisons visuelles avant/après, analyses de performance, diagrammes d'architecture, « code tours » et synthèses de revue de code (Copilot code review publie désormais son résumé sous forme d'artefact).
- Publication possible via l'API REST (`PUT /repos/{owner}/{repo}/pulls/{pr_number}/artifacts/{name}`), l'extension CLI `gh-pr-artifact`, ou le serveur GitHub MCP v2.3.0+ avec la fonctionnalité `pull_request_artifacts`.
- Les agents peuvent aussi lire les artefacts, par exemple pour enquêter sur des régressions ou confirmer des correctifs.
- Bénéfices annoncés : revues plus rapides, un seul endroit pour les preuves, plus de confiance dans le code généré par des agents, et de nouvelles formes d'interactivité.
- Disponible pour tous sur github.com ; à activer dans l'onglet Feature Preview (« Pull Request Artifacts »).

## Analyse approfondie
# Les artefacts de pull request sont désormais en préversion publique

Les pull requests disposent désormais d'un onglet **Artifacts**, un espace dédié où les personnes, les applications et les agents peuvent attacher des analyses, des démos et d'autres types de preuves interactives à propos d'une modification. Les artefacts de pull request sont désormais disponibles en préversion publique (public preview).

Les artefacts sont des pièces jointes Markdown ou HTML qui vivent sur une pull request. Les artefacts Markdown peuvent inclure des images et des vidéos. Les artefacts HTML peuvent en outre être très interactifs. Chaque artefact peut être lié à un commit précis, de sorte que l'on sache quelle version il décrit.

Les artefacts aident les développeurs à comprendre une modification et ne sont pas limités à un ensemble figé de rapports. Vous pouvez construire l'analyse et les interactions dont vous avez besoin, des courts résumés en Markdown jusqu'aux rapports HTML riches et autonomes. Les agents peuvent également lire les artefacts pour enquêter sur des régressions, suggérer des améliorations ou confirmer des correctifs.

Utilisez des agents et des workflows pour créer des artefacts tels que :

1. **Comparaisons visuelles :** générer des captures d'écran avant/après montrant comment des changements de code modifient l'interface d'un site web, avec des comparaisons côte à côte des mises en page desktop et mobile.
2. **Analyse de performance :** analyser l'impact des changements de code sur des métriques de performance comme les temps de chargement des pages et présenter les résultats visuellement.
3. **Diagrammes d'architecture :** visualiser la façon dont les changements de code modifient la conception du système, évitant aux reviewers de reconstituer ces détails à partir de diffs ligne par ligne.
4. **Code tours :** rédiger un résumé de haut niveau d'une pull request, incluant ce que fait la modification, les points clés à examiner pour les reviewers, et des visuels montrant comment les nouveaux champs circulent dans le système.
5. **Synthèses de revue de code :** Copilot code review publie son aperçu sous forme d'artefact résumant ses constats.

À mesure que les agents écrivent et relisent davantage de code, les reviewers peuvent consacrer plus de temps à comprendre ce que fait une modification et comment elle affecte un produit, et moins de temps à lire des diffs. Aujourd'hui, ces éléments de preuve se trouvent souvent dans des conversations détaillées sur la pull request, mêlés aux commentaires et aux relances. Les artefacts offrent un lieu cohérent, riche et interactif pour ce contexte.

Cela signifie :

- **Des revues plus rapides :** les reviewers peuvent se concentrer sur des éléments de preuve tels que images, vidéos et visualisations, ainsi que sur les problèmes les plus importants des pull requests.
- **Un seul endroit pour les preuves :** les personnes et les agents gèrent tous les assets d'une modification au même endroit, sans perdre d'informations importantes dans une longue timeline.
- **Plus de confiance dans le code écrit par des agents :** lorsqu'un agent joint la preuve de ce qu'il a vérifié, les reviewers peuvent contrôler son travail et se concentrer sur les problèmes qui comptent le plus.
- **De nouveaux types d'interactivité :** combiner artefacts et agents permet de nouvelles formes d'interactivité et d'analyses sur les pull requests.

Les artefacts de pull request sont disponibles pour tous en préversion publique sur github.com. Activez-les en ouvrant l'onglet **Feature Preview** et en activant « Pull Request Artifacts ».

Après avoir activé les artefacts de pull request pour votre compte, ouvrez une pull request et sélectionnez l'onglet **Artifacts** pour voir ce qui a été partagé. Vous pouvez publier des artefacts de plusieurs façons :

- **API REST :** utilisez `PUT /repos/{owner}/{repo}/pulls/{pr_number}/artifacts/{name}` pour créer ou mettre à jour un artefact.
- **GitHub CLI :** utilisez l'extension `gh-pr-artifact` (`gh pr-artifact`) pour publier depuis votre terminal ou pour qu'un agent publie à votre place.
- **GitHub MCP Server :** activez la fonctionnalité `pull_request_artifacts` dans GitHub MCP Server v2.3.0 ou ultérieur afin que les agents puissent lire et écrire des artefacts.

Vous pouvez créer des automatisations pour publier des artefacts à l'aide de GitHub Actions, d'Agentic Workflows et des automatisations Copilot.

Explorez le dépôt d'exemple et les artefacts d'une pull request pour voir des exemples de comparaisons visuelles, de rapports de performance et de code tours. Utilisez-les comme point de départ pour construire vos propres artefacts Markdown ou HTML autonomes avec des agents et des workflows.

Pour en savoir plus, consultez notre documentation sur l'ajout d'artefacts à une pull request.

Rejoignez la GitHub Community pour nous dire ce que vous en pensez et contribuer à façonner la préversion publique.

## Pourquoi ça compte
Avec la multiplication du code produit par des agents, le goulot d'étranglement se déplace vers la revue ; GitHub y répond en faisant de la preuve (visuelle, interactive, lisible par machine) un objet de premier rang sur la pull request. Cela préfigure une évolution des workflows de revue et de l'outillage agentique (API, CLI, MCP) à suivre de près.
