---
title: "Michael's Python and Tech Predictions for 2027"
date: 2027-01-01
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fmkennedy.codes%2Fposts%2Fmichaels-python-and-tech-predictions-for-2027%2F%3Futm_source=tldrnewsletter/1/010001a2cbd28134-c9f253cf-67a0-4648-abe0-c7caf724a461-000000/6cMR0UAi558329cQWAJGtFL0j8q5gCTKLCJ3D0JjUFM=452"
canonical_url: "https://mkennedy.codes/posts/michaels-python-and-tech-predictions-for-2027/"
authors: ["Michael Kennedy"]
keywords: ["Python", "agents de code", "vulnérabilités CVE", "Python free-threaded", "hébergement cloud", "prédictions 2027"]
theme: "Tech"
tone: "opinion"
used_in: ["2027-01-01"]
---

## Résumé
Michael Kennedy publie six prédictions chiffrées pour fin 2027 : Python gagnera en popularité, les agents de code se généraliseront et les découvertes de bugs et de failles reculeront nettement dans les grands logiciels établis. La version « free-threaded » de Python resterait en revanche peu adoptée, et 100 $ par mois achèteraient toujours à peu près autant de travail d'agent. Enfin, les trois grands clouds perdraient du terrain relatif face à des hébergeurs plus simples. Chaque pari s'accompagne d'un point de départ mesuré, à revérifier en décembre 2027.

## Points clés
- Python pèse 14,32 % dans les données de langages de GitHub fin 2026 ; l'auteur prévoit une hausse, malgré l'attrait de Rust ou Go pour le code écrit par des agents.
- Au moins 80 % des développeurs professionnels sondés par JetBrains utiliseraient quotidiennement un agent de code au travail, contre 68 % en 2026.
- Les bugs et CVE trouvés dans Linux, Chrome et Windows seraient en forte baisse mois après mois à la fin de 2027.
- Au plus 20 % des répondants à l'enquête Python auraient une version free-threaded comme version principale, contre 17 % en 2026.
- Les hébergeurs indépendants atteindraient au moins 9,5 % des sites web et les trois grands clouds 7 % au plus, contre 7,3 % et 7,1 % aujourd'hui.

## Analyse approfondie
### La flambée des failles annoncerait leur reflux

Le pari le plus audacieux part d'une courbe qui monte en flèche. Entre janvier et novembre, les commits de correction étiquetés du noyau Linux sont passés de 13 558 en 2025 à 30 375 en 2026 (+124 %), ceux de Chromium de 8 210 à 15 019 (+83 %). Les CVE (failles de sécurité répertoriées) corrigées par Microsoft lors de ses livraisons mensuelles, le « Patch Tuesday », ont bondi de 791 à 3 691 (+367 %).

Michael Kennedy y voit une bonne nouvelle : des agents lâchés sur du code ancien y déterrent des défauts accumulés. Comme ils écriraient aussi, selon lui, un code bien plus sûr que le développeur moyen dès qu'on leur signale que la sécurité compte, le stock à découvrir se viderait sans se remplir au même rythme.

La première moitié du raisonnement est plausible, la seconde est une conviction sans mesure à l'appui. Le 16 juin 2026, [une étude New Relic mesurait plutôt l'inverse en production](https://allienne.fr/le-veilleur/fiches/2026-06-16-senior-engineers-cleaning-up-ai-generated-code/) : près de deux fois plus de problèmes critiques à l'exécution pour le code généré par IA que pour le code humain relu par des pairs. Un pic de correctifs prouve que les outils trouvent des défauts, pas qu'il en reste peu, ni que le code neuf en contient moins.

Le reflux suppose aussi que la génération suivante de modèles ne découvre pas une nouvelle couche de failles invisibles à la précédente. Le critère retenu est fragile : une forte baisse d'un mois sur l'autre, observée sur le dernier trimestre 2027, porterait sur trois points d'une série qui peut varier avec les calendriers de publication. Une baisse pourrait même venir d'un moindre effort de recherche. Pour une équipe, rien ici ne justifie de desserrer le rythme d'application des correctifs en comptant sur une accalmie.

### Cent dollars par mois : un pari sur une quantité non publiée

L'auteur précise que l'éclatement éventuel de la bulle qui l'intéresse n'est pas boursier : un abonnement à 100 $ doit continuer à fournir à peu près le même travail utile, au niveau d'Opus ou de Sol ou mieux. Il relève les repères de décembre 2026 : Claude Opus 5.6 à 4 $ et 20 $ par million de tokens en entrée et en sortie, GPT-6.2 Sol à 2 $ et 10 $, pour un coût par tâche tentée (et non réussie) de 3,11 $ contre 0,90 $, avec des scores de code de 60 et 50.

Or ces chiffres décrivent l'API, pas l'abonnement. La formule de Claude s'exprime en multiple de l'offre Pro, complétée de 100 $ de crédits d'API, et celle de ChatGPT n'affiche aucun volume fixe de tokens, comme l'article le note lui-même. Le point de départ est donc difficile à comparer dans un an. L'enjeu est pourtant réel : le 1er juin 2026, [Simon Willison chiffrait à environ 2 180 $ au tarif API un mois d'usage personnel payé 200 $](https://allienne.fr/le-veilleur/fiches/2026-06-01-anthropic-openai-product-market-fit/). Parier sur la stabilité du forfait, c'est parier que les fournisseurs maintiendront un tel écart, ou que leurs coûts baisseront assez vite pour le résorber. Un budget d'équipe gagne à se calculer aussi au prix de l'API.

Sur l'adoption, le pari est plus prudent. L'argument le plus concret est commercial : une agence qui facture une semaine de travail humain pour ce qu'un agent ferait en trois heures coûterait treize fois plus cher au client. Ce calcul est une illustration hypothétique, qui ne compte ni relecture ni reprise. Les trois mesures citées pour la part de code écrit par l'IA (69,7 %, 65 %, 63 %) portent sur des objets différents (code fusionné, code commité estimé, réponse médiane déclarée) et ne se confirment pas mutuellement.

### Free-threading et clouds : des constats plus solides que leurs thermomètres

La prédiction sur Python est la moins argumentée : l'auteur renvoie l'explication, liée à son expérience récente de Rust, à un billet ultérieur.

Celle sur le free-threading repose au contraire sur la pratique. Cette variante de CPython supprime le GIL, le verrou qui empêche plusieurs threads d'exécuter du Python en même temps, et pourrait selon lui apporter un facteur 10 à bien des problèmes sur une machine à 18 cœurs. En construisant des bibliothèques Rust et Python conçues pour elle, il a rencontré deux bugs d'exécution, dont un est déjà corrigé. Il en déduit que ce chemin est très peu éprouvé et que les bibliothèques web et utilitaires suivent mal. C'est un retour d'expérience crédible, mais individuel. Le seuil choisi surprend : 17 % de répondants déclareraient déjà une version free-threaded comme version principale, ce qui cadre mal avec un écosystème à peine rodé. L'article n'explique pas cet écart, et l'indicateur déclaratif mérite prudence.

Pour l'hébergement, la thèse est que l'agent choisit à la place du débutant et préfère la simplicité : serveur virtuel, Cloudflare Workers, Vercel ou Hetzner plutôt qu'AWS et ses rôles de sécurité complexes. L'appui principal est l'enquête Python, où AWS tombe de 37 % en 2024 à 24 % en 2026 et Azure de 19 % à 11 %. Mais la part des répondants sans aucun cloud monte aussi de 32 % à 45 % : ces chiffres ne montrent pas à eux seuls un transfert vers les indépendants.

Le test retenu compte des sites web chez W3Techs, alors que la prédiction parle d'applications web. Il est aussi très inégal : les trois grands n'ont qu'à perdre 0,1 point, tandis que les indépendants doivent en gagner 2,2. Cloudflare, cité comme destination probable, ne figure pas parmi les hébergeurs additionnés. Le résultat dira donc peu de chose des charges de travail d'entreprise, ce que l'auteur assume en partie en voulant compter les amateurs plutôt que les budgets.

## Pourquoi ça compte
Ces six paris fournissent des points de repère datés sur les langages, la sécurité, le coût des agents et l'hébergement, que l'on pourra confronter aux faits dans un an. Le plus lourd de conséquences est celui du reflux des failles, qui est aussi l'un des moins démontrés.
