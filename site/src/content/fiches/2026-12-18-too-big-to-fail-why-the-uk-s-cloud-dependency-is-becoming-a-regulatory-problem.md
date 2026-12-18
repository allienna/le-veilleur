---
title: "Too big to fail? Why the UK's cloud dependency is becoming a regulatory problem"
date: 2026-12-18
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.itpro.com%2Fit-infrastructure%2Fcloud-services%2Ftoo-big-to-fail-why-the-uks-cloud-dependency-is-becoming-a-regulatory-problem%3Futm_source=tldrit/1/010001a28429923f-c0fb1558-f712-4f54-b791-955903526fa8-000000/zfMKAqFCPzSkC_L2HrRBY9pgOACSBwhlDnUnvTxDxuQ=452"
keywords: ["cloud", "hyperscalers", "régulation", "résilience", "Royaume-Uni", "concentration"]
theme: "Tech"
tone: "news"
used_in: ["2026-12-18"]
---

## Résumé
L'article d'ITPro soutient que la dépendance du Royaume-Uni à un petit nombre d'hyperscalers américains est devenue un problème de régulation. Les pannes de Google Cloud en octobre et de Microsoft en novembre l'ont rappelé. Les régulateurs ont renforcé la supervision des fournisseurs critiques et la CMA agit sur les obstacles au changement de fournisseur. Les experts cités estiment que cela atténue les risques sans traiter la concentration elle-même. Ils recommandent aux entreprises un niveau de résilience proportionné, testé régulièrement.

## Points clés
- AWS et Microsoft représentaient ensemble 60 à 80 % du chiffre d'affaires britannique de l'IaaS/PaaS en 2024, contre 50 à 70 % en 2020 (CMA).
- Google Cloud a été désigné Critical Third Party (CTP) aux côtés d'AWS, Microsoft et Oracle. La Bank of England, la FCA et la PRA peuvent désormais superviser directement leurs services systémiques pour le secteur financier.
- Selon l'article, en mars 2026, AWS et Microsoft ont annoncé des changements volontaires sur les frais d'egress et l'interopérabilité. En octobre, la CMA a reconnu des progrès mais a relevé d'autres freins au changement de fournisseur et au multi-cloud.
- Le gouvernement britannique mobilise sa commande publique (environ 1 Md£ par an) avec le National Cloud Infrastructure Program, lancé début décembre. Le premier volet est attendu fin 2027.
- Des obstacles techniques persistent : data gravity, services propriétaires, complexité du multi-cloud, et points de défaillance uniques comme le DNS ou GitHub.
- La résilience doit être proportionnée au besoin. Pour les petites structures, une seule stack avec une copie des données critiques chez un autre fournisseur est souvent préférable. Il faut tester régulièrement les sauvegardes et la reprise.

## Analyse approfondie
*Note : cette section est une version détaillée et condensée de la source. Ce n'est pas une traduction intégrale.*

**Introduction.** L'auteur rappelle que « le cloud » est un terme marketing qui masque une réalité physique de serveurs et de matériel. L'impact d'une panne, même localisée, peut être massif. La panne de Google Cloud d'octobre a perturbé des services bancaires britanniques comme Revolut, des livraisons et des audiences judiciaires à distance. Trois mois plus tôt, le Royaume-Uni avait désigné Google Cloud comme Critical Third Party. En 2026, la défaillance d'un seul fournisseur peut toucher des organisations sans lien apparent, dans de nombreux secteurs. Pendant ce temps, la CMA enquête sur la domination de ces entreprises américaines. Les hyperscalers simplifient des fonctions IT qui mobilisaient autrefois des équipes entières, mais leur domination collective crée des risques pour toute l'économie.

**Une monoculture du cloud.**
- Selon la CMA, AWS et Microsoft pesaient 60 à 80 % du marché britannique de l'infrastructure et des plateformes cloud en 2024, contre 50 à 70 % en 2020.
- Filippo Gualtiero Blancato (Belfer Center, Harvard) explique que les entreprises se tournent vers les hyperscalers parce qu'ils sont perçus comme les plus fiables et bien intégrés à d'autres services, comme la bureautique. Il y voit une forme de « monoculture » technique.
- Il juge les risques « systémiques » : quand ces infrastructures tombent, une partie de l'économie mondiale tombe avec elles. Il reconnaît les bénéfices d'échelle, mais estime que les hyperscalers sont désormais trop gros.
- Matt Johnson (CTO du groupe UBDS Digital) nuance : ces acteurs investissent massivement dans la sécurité et la résilience, mais leur taille fait que chaque incident fait la une.
- Il souligne un angle mort : les dépendances des fournisseurs SaaS, qui s'appuient eux-mêmes sur les hyperscalers. Les entreprises connaissent parfois le cloud utilisé par leur fournisseur sans savoir quelles régions ou quels services précis il utilise. Multiplier les éditeurs peut donner l'illusion de diversifier l'infrastructure, alors que tous reposent sur les mêmes hyperscalers.

**Mettre le cloud sous surveillance.**
- Avec le régime CTP, la Bank of England, la FCA et la PRA peuvent superviser directement les services systémiques de ces fournisseurs pour le secteur financier britannique. Les exigences incluent la gestion des risques de chaîne d'approvisionnement et des tests de résilience réguliers. Les institutions financières restent responsables de leurs propres risques tiers.
- Les régulateurs ont activé leurs mécanismes conjoints de réponse aux incidents après les pannes de Google (octobre) et de Microsoft (novembre). Aucune n'a gravement touché le système financier. Comme le note la Bank of England dans son rapport de novembre, les dépendances systémiques peuvent n'apparaître que lorsque les dispositifs défaillent.
- Pour Blancato, cette supervision accroît la transparence mais ne traite pas la concentration elle-même : elle ne fait que mitiger les risques.
- L'enquête de la CMA de 2025 a identifié trois freins à la concurrence : les frais d'egress, les barrières d'interopérabilité technique et les pratiques de licence logicielle de Microsoft. En mars 2026, AWS et Microsoft ont annoncé des changements volontaires sur l'egress et l'interopérabilité. En octobre, la CMA a reconnu ces progrès mais a identifié d'autres obstacles au changement de fournisseur et au multi-cloud.
- Blancato estime que la politique de concurrence peut aider, surtout si elle facilite le changement de fournisseur. Il ajoute que la régulation seule ne fera pas reculer la domination des hyperscalers américains. Faciliter la migration entre hyperscalers n'aide d'ailleurs pas nécessairement les petits fournisseurs à les concurrencer.
- Autre levier : la dépense publique. L'État britannique dépense environ 1 Md£ par an en calcul et stockage pour les services publics numériques. Début décembre, il a lancé le National Cloud Infrastructure Program, qui vise à consolider le pouvoir d'achat public, diversifier les fournisseurs et réduire la dépendance à un seul d'entre eux. L'objectif est de créer des opportunités pour des acteurs nationaux, avec une première étape attendue à partir de fin 2027. Blancato recommande d'utiliser la commande publique pour faire émerger des alternatives locales.

**Se séparer est difficile.**
- Même si les barrières commerciales tombent, d'autres obstacles résistent. Johnson cite la *data gravity* : déplacer de gros volumes de données entre fournisseurs coûte cher et se heurte à des limites physiques.
- Les applications bâties sur des services propriétaires de haut niveau peuvent exiger un refactoring important.
- Le multi-cloud a ses propres compromis. Les différences d'API, de fonctionnalités et même de conventions de nommage demandent une expertise approfondie de plusieurs stacks. Il fait aussi perdre certains avantages d'échelle : tarification par paliers, supervision centralisée, simplicité opérationnelle.
- Même en multi-cloud, des points de défaillance uniques subsistent via des services centralisés comme le DNS ou les dépôts de code. Johnson cite GitHub : si l'infrastructure est codifiée mais que tout, pipelines CI/CD compris, est hébergé sur GitHub, une panne de ce service devient un point de défaillance unique.

**Quelle résilience est suffisante ?**
- Tous les services critiques n'exigent pas le même niveau de résilience. Concevoir chaque application pour survivre à une défaillance totale d'un fournisseur peut être une dépense inutile.
- Johnson affirme qu'une indisponibilité de quelques heures est acceptable pour certains services. Dans ce cas, le multi-cloud n'est presque certainement pas nécessaire, à condition de suivre les bonnes pratiques du fournisseur.
- Pour les petites organisations, diversifier la reprise ne signifie pas dupliquer toute l'infrastructure. Il leur conseille de se concentrer sur une seule stack, éventuellement avec une copie de sauvegarde des données critiques chez un autre fournisseur.
- Il recommande d'évaluer les déploiements au regard des frameworks Well-Architected des fournisseurs (ou équivalents), en étant honnête sur les compromis acceptés. Accepter un risque en connaissance de cause diffère de le découvrir pendant une panne.
- Même avec des plans de reprise détaillés, il faut vérifier qu'ils fonctionnent. Selon Johnson, la stratégie de sauvegarde ne vaut que ce que vaut le dernier test réussi, d'où la nécessité de tester régulièrement résilience et reprise.

## Pourquoi ça compte
L'article montre que la concentration du cloud devient un sujet de régulation et de souveraineté, avec des conséquences directes sur les choix d'architecture et de gestion des risques tiers. Il aide les décideurs IT à arbitrer entre multi-cloud, dépendances SaaS cachées et tests de reprise.
