---
title: "Cloudflare Introduces Spending Limits for Workers and Durable Objects"
date: 2026-12-22
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.infoq.com%2Fnews%2F2026%2F12%2Fcloudflare-spending-limits%2F%3Futm_source=tldrit/1/010001a298c3b56e-3c69356e-96a5-47fc-8228-061d64741afe-000000/qDuCu0nGcvRk6V7YF7PIOnsswt-3v5PqK03bNAaTPFw=452"
authors: ["Celso Martinho", "Sid Chatterjee", "Brendan Irvine-Broque", "Zunayed Ali", "André Cruz"]
keywords: ["Cloudflare", "Spend Management", "limites de dépenses", "Workers", "Durable Objects", "coûts cloud"]
theme: "Software"
tone: "news"
used_in: ["2026-12-22"]
---

## Résumé
Cloudflare lance en bêta Spend Management. Cette fonctionnalité permet aux clients en paiement à l'usage de fixer des plafonds de dépenses et de recevoir des alertes à l'approche de seuils prédéfinis. Elle couvre pour l'instant Workers et Durable Objects, et peut suspendre automatiquement l'activité facturable une fois la limite atteinte. Techniquement, elle repose sur un pipeline de metering à deux étages qui agrège les mesures au plus près de la source, avec un délai d'application d'environ 10 minutes que Cloudflare veut ramener sous la minute. Les développeurs accueillent la nouveauté avec enthousiasme, mais rappellent ses limites : application asynchrone, périmètre par produit, et risque qu'un plafond se transforme en politique de panne.

## Points clés
- Spend Management (bêta) permet de définir des plafonds de dépenses et des alertes pour Workers et Durable Objects. Il est configurable via le dashboard, la CLI ou l'API REST.
- Quand le plafond est atteint, les nouvelles invocations facturables sont bloquées. Les services non facturables, comme la diffusion d'assets statiques, continuent de fonctionner.
- Un pipeline d'agrégation à deux étages (mesures d'environ une minute, puis agrégats de cinq minutes) alimente le Usage Engine. Les dépenses apparaissent avec un décalage allant jusqu'à environ 10 minutes, et l'application du plafond est asynchrone, donc une attaque rapide peut dépasser le seuil.
- Les réactions sont très positives sur Reddit, avec le conseil de garder une marge sous le budget réel. Un commentaire sur Substack rappelle qu'un plafond de dépenses peut aussi devenir une politique de panne.
- Cloudflare prévoit d'étendre ces contrôles à d'autres produits, puis à des applications entières et à des agents IA, avec des budgets au niveau applicatif. AWS propose de son côté des Spend Limits au niveau projet.

## Analyse approfondie
**Cloudflare introduit des limites de dépenses pour Workers et Durable Objects**

Cloudflare a récemment lancé en bêta Spend Management. La fonctionnalité permet aux clients en paiement à l'usage de définir des limites de dépenses et de recevoir des alertes lorsque la consommation approche de seuils prédéfinis. Disponible d'abord pour Workers et Durable Objects, elle peut mettre automatiquement en pause l'activité facturable une fois la limite atteinte, ce qui aide à éviter les coûts inattendus.

Lorsqu'un plafond de dépenses est atteint, Cloudflare bloque les nouvelles invocations facturables du produit concerné, tandis que les services non facturables, comme la diffusion d'assets statiques, continuent de fonctionner. Le service peut être rétabli en relevant la limite, en désactivant ou en supprimant la politique, ou en attendant le prochain cycle de facturation. Celso Martinho, Sid Chatterjee, Brendan Irvine-Broque, Zunayed Ali et André Cruz expliquent comment la fonctionnalité a été implémentée :

> Chaque invocation produit des mesures d'usage : requêtes, temps CPU, durée d'exécution ou opérations de stockage, selon le produit. Mais transporter et traiter ce volume de données brutes depuis les sources jusqu'au moteur de rating ne passerait pas à l'échelle et ne serait pas efficace. Nous collectons donc et agrégeons les mesures au plus près de la source, grâce à un pipeline de metering à deux étages qui combine les événements en agrégats d'usage, de sorte que le moteur voie un usage cumulé plutôt que de devoir traiter tous les événements un par un.

Cloudflare traite les données d'usage via un pipeline d'agrégation à deux étages. Le premier convertit les événements bruts en mesures d'usage généralement d'une minute, tandis que le second les fusionne en agrégats de cinq minutes et archive les résultats pour l'analyse et la réconciliation. Cela réduit le volume de données envoyé au Usage Engine pour le calcul des dépenses et leur application.

*Source : blog Cloudflare*

Dans un fil Reddit populaire, les réactions sont massivement positives : les développeurs saluent les plafonds de dépenses comme une réponse à une inquiétude de longue date, celle des factures inattendues causées par un usage incontrôlé ou des attaques de bots. L'utilisateur Reddit *Mallissin* commente :

> Merci de l'avoir fait. Je vais peut-être enfin pouvoir dormir la nuit.

L'utilisateur *DazzlingRecover5037* prévient :

> C'est par produit, et la bêta ne couvre que Workers et Durable Objects (...) Les dépenses apparaissent avec un décalage allant jusqu'à environ 10 minutes et l'application est asynchrone, donc une attaque rapide peut dépasser le chiffre avant que le blocage n'intervienne. Fixez le plafond avec une marge en dessous de ce que vous pouvez réellement vous permettre.

*Source : blog Cloudflare*

Martinho, Chatterjee, Irvine-Broque, Ali et Cruz ajoutent :

> Même si « quasi temps réel, sous 10 minutes » est un bon repère, nous n'en sommes pas satisfaits, et en ingénieurs obstinés que nous sommes, nous avons de bonnes idées pour réduire encore ce délai. Attendez-vous à ce que nous raccourcissions l'écart entre la mesure et l'application, idéalement à moins d'une minute.

Cloudflare n'est pas le seul fournisseur à travailler sur de meilleures limites de dépenses : AWS a récemment introduit des Spend Limits au niveau projet, qui mettent automatiquement les ressources en pause lorsque des seuils de dépenses prédéfinis sont atteints. Dans un article sur Substack, Jason Guo rappelle qu'un plafond de dépenses peut aussi devenir une politique de panne :

> Choisir une limite, c'est aussi choisir le moment où des services peuvent cesser de fonctionner. Cette décision mérite plus d'attention lorsque plusieurs petits produits partagent un même compte. L'expérimentation que vous pouvez mettre en pause sans regret peut dépendre du même produit d'infrastructure qu'une application dont vos clients ont besoin.

Selon la documentation de Cloudflare, les limites peuvent actuellement être configurées via le dashboard, la CLI ou l'API REST, mais uniquement pour Workers et Durable Objects. Cloudflare prévoit d'étendre ces contrôles à d'autres produits, sans avoir fourni d'échéances fermes ni davantage de détails.

À terme, Cloudflare prévoit d'étendre les contrôles de dépenses à des applications entières et à des agents IA. En taguant les requêtes des agents et en suivant leur consommation de ressources sur le calcul, le stockage, les bases de données et les services d'IA, l'entreprise vise à permettre des budgets au niveau applicatif et la mise en pause d'applications ou de tâches d'agents précises sans affecter les autres charges de travail.

## Pourquoi ça compte
Les factures cloud imprévues, qu'elles viennent d'attaques ou de bugs, sont un risque récurrent, et les garde-fous budgétaires natifs deviennent un enjeu de différenciation entre fournisseurs (Cloudflare, AWS). Le sujet gagnera en importance avec les agents IA, dont la consommation est difficile à prévoir, et il impose de bien penser le compromis entre maîtrise des coûts et disponibilité.
