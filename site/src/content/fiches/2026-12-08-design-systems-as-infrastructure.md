---
title: "Design systems as infrastructure"
date: 2026-12-08
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwriting.mariusz.cc%2Fdesign-systems-as-infrastructure%3Futm_source=tldrdev/1/010001a2506f35cf-06f7888e-8bda-42c9-af77-fcae9303c9f2-000000/9YNf20vQIpE10tLqnXsvM16n5sXKTClDbapj1htoWJE=452"
authors: ["Mariusz"]
keywords: ["design systems", "agents IA", "infrastructure", "gouvernance produit", "qualité logicielle"]
theme: "Leadership"
tone: "opinion"
used_in: ["2026-12-08"]
---

## Résumé
L'auteur soutient que l'essor des agents de codage IA et des « software factories » transforme le design system : d'un simple produit interne géré par une équipe dédiée, il devient une véritable infrastructure garante de la qualité de l'interface et de la vitesse de mise sur le marché. Là où un système bien construit permettait déjà de factoriser les décisions de design (tokens, layout, composants) pour toutes les équipes, il doit désormais aussi encadrer et valider le travail des agents IA, qui comblent sans discernement les zones mal définies avec leurs propres données d'entraînement, créant une dérive de l'expérience utilisateur. L'auteur appelle à rendre explicites, cherchables et exploitables par des agents les règles implicites du système, via des outils (skills, evals, CLI, MCP) et des boucles de validation déterministes et non déterministes. Il anticipe que les métriques des équipes design system vont se recentrer sur la qualité plutôt que sur la seule vitesse de production.

## Points clés
- Le design system n'est plus seulement un produit interne : il devient une infrastructure responsable à la fois de la qualité de l'interface et du time-to-market.
- Les agents de codage IA, contrairement aux humains, n'absorbent pas les décisions implicites échangées sur Slack ou en revue de code : face à un flou, ils improvisent avec assurance, souvent à tort.
- Le travail des équipes design system évolue vers l'itération continue à partir des problèmes détectés par les agents, l'élargissement ou l'élagage du système, et la mesure de son impact sur la qualité des résultats produits.
- Des outils adaptés aux agents doivent émerger : skills, evals, CLI ou MCP permettant de retrouver par cas d'usage les bons composants, arbres de décision et gabarits.
- Certaines connaissances doivent être converties de la prose vers des données structurées, afin de garder les agents dans leur « zone utile » et d'éviter la dégradation du contexte ; certains systèmes peuvent même devenir « headless », générant à la fois le code et le design à partir d'une couche de données neutre (l'auteur cite l'exemple de l'outil Spectacular de Nathan Curtis).
- Toute sortie produite avec le système, qu'elle soit design ou code, devrait passer par une boucle de notation et de validation combinant contrôles déterministes (linters, vérificateurs statiques) et non déterministes (skills de vérification), avant même la revue humaine.

## Analyse approfondie
L'auteur se positionne depuis longtemps en faveur d'une approche produit du design system : une équipe dédiée, une feuille de route, des objectifs et des indicateurs propres, au même titre que n'importe quel produit destiné à construire d'autres produits. L'arrivée des agents de codage IA et des « software factories » ajoute une couche de complexité à cette vision : le design system doit maintenant aussi endosser le rôle d'infrastructure garantissant la qualité de l'interface et la rapidité de mise sur le marché.

Cette dynamique était déjà perceptible il y a quelques années : la maturité d'un design system se lisait presque directement dans la qualité et la cohérence de l'interface produite, car disposer d'un système solide permettait de régler une fois pour toutes les problèmes fondamentaux (tokens, mise en page, composants) en amont du processus. Une équipe qui définit et corrige ces éléments dans le système en fait bénéficier gratuitement toutes les équipes qui construisent par-dessus ; à l'inverse, l'absence de système oblige chaque équipe à résoudre les mêmes problèmes, chacune un peu différemment.

Aujourd'hui, alors que des milliers de lignes de code peuvent être générées en quelques secondes, ce phénomène ne peut que s'accélérer. Le design system doit donc assumer une responsabilité supplémentaire : non seulement guider, mais aussi valider et encadrer les outils de codage agentique, qui remplaceront tout ce qui n'est pas clairement défini par ce qu'ils trouvent dans leurs données d'entraînement — ce qui entraîne une dérive de l'expérience pour les utilisateurs finaux.

### Un nouveau type de lecteur
Les design systems d'autrefois étaient conçus pour des humains. Ces personnes les parcouraient, clarifiaient sur Slack les points d'incertitude, et assimilaient le reste au fil des revues de design ou de code. De nombreuses décisions et pratiques restaient implicites, car des mois de boucles de retour permettaient aux équipes d'internaliser l'expérience et d'anticiper intuitivement les décisions à partir des retours précédents.

Un agent de codage, en revanche, ne fonctionne pas ainsi. Il saisit à l'aveugle l'approche la plus plausible suggérée par les lignes directrices, ou se rabat sur ses propres données d'entraînement, et poursuit sa tâche — généralement avec une confiance mal placée. En tant que designers et responsables de systèmes, il devient nécessaire de recréer, pour les agents que nos équipes utilisent désormais, les boucles de retour vertueuses que nous avions bâties avec les humains.

Dans l'expérience de l'auteur, cela redéfinit le rôle des équipes design system vers une itération permanente fondée sur les problèmes constatés, l'extension ou l'élagage du système, et l'observation de son effet sur la qualité des productions. Concrètement, cela peut passer par la construction de skills, d'evals, d'outils CLI ou MCP permettant à un agent de rechercher, par cas d'usage, le bon ensemble de composants, accompagné d'arbres de décision et de gabarits approximatifs correspondant à ce qu'il doit construire. Cela peut aussi signifier convertir certains éléments de la prose vers des données structurées, et élaguer le système pour maintenir les agents dans leur « zone utile » (Smart Zone) et éviter la dégradation du contexte (context rot) ; ou encore rendre certains systèmes « headless » : une couche de données neutre capable de générer à la fois le code et le design — une approche que l'auteur expérimente depuis longtemps, et qu'il retrouve concrètement dans des outils comme Spectacular de Nathan Curtis.

Quel que soit l'outillage retenu, la production de l'agent à partir du système — qu'il s'agisse de design, de code, ou des deux — devra passer par une boucle de notation et de validation combinant des contrôles déterministes (linters, vérificateurs statiques) et non déterministes (skills de vérification), capables de repérer et corriger un design ou un code hors système avant même qu'il n'atteigne un relecteur humain.

Rendre explicites, cherchables et disponibles comme contexte machine les décisions jusqu'ici implicites, tout en construisant à la fois des boucles de génération et de validation, constitue désormais le cœur du travail de design system — si l'objectif est de passer d'un résultat qui « a l'air à peu près bon mais reste faux » à quelque chose que l'équipe peut réellement exploiter.

Pour les équipes design system, la priorité du moment est de construire cette infrastructure et de déterminer comment transformer la vitesse que les équipes peuvent atteindre en véritable qualité, afin d'éviter le gaspillage. L'auteur estime fortement que les métriques et indicateurs des design systems vont, de ce fait, se réorienter massivement vers la qualité, jusqu'à ce que ce problème soit résolu.

## Pourquoi ça compte
Ce texte éclaire un angle mort fréquent dans les discussions sur l'adoption des agents de codage IA : leur efficacité dépend directement de la qualité et de la lisibilité machine des référentiels de design existants, ce qui repositionne le design system comme un enjeu stratégique de gouvernance produit et non plus seulement d'ergonomie.
