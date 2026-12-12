---
title: "Software factories should have a low output volume"
date: 2026-12-12
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.seangoedecke.com%2Fsoftware-factories-should-have-a-low-output-volume%2F%3Futm_source=tldrnewsletter/1/010001a264dfe528-d3c966d4-4036-4e46-bd29-4e8bb1dc5acd-000000/ZK_otLeUkgpHPsxA4AQmMOltZFWNgZTOxSijUEXE1F8=452"
authors: ["Sean Goedecke"]
keywords: ["software factory", "agents IA", "génie logiciel", "qualité du code", "revue de code", "produit"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-12"]
---

## Résumé
L'auteur remet en cause l'idée répandue que les « software factories » (systèmes agentiques qui automatisent toute la boucle d'ingénierie logicielle) doivent produire un volume massif de code. Selon lui, les meilleures fonctionnalités et corrections demandent peu de code, et la qualité d'un produit dépend du goût, du design et du jugement, pas du volume. Il défend une usine logicielle qui génère beaucoup de code en interne, puis itère jusqu'à ne livrer qu'un petit nombre de diffs ciblés, idéalement une petite PR bien pensée par jour. Viser le volume avec des millions de dollars de tokens serait, à ses yeux, une erreur majeure.

## Points clés
- Une software factory automatise le cycle complet : recueil des besoins, rédaction des changements, revue, tests et mise en production.
- Le débat dominant porte sur la façon d'absorber 100x ou 1000x plus de PRs. L'auteur doute de l'intérêt de produire un tel volume.
- D'après son expérience, les fonctionnalités à fort impact tiennent en environ 2 000 lignes, et beaucoup de corrections de bugs se résument à quelques lignes, voire à des suppressions.
- Les bons produits ont un petit ensemble de fonctionnalités très soignées. Les goulots d'étranglement sont le goût, le design et le jugement, que plus de code ne résout pas.
- Sa position, « utiliser l'IA pour écrire du meilleur code, plus lentement » : beaucoup de code en interne, peu de diffs en sortie. Les mégaprojets (réécritures, certains projets greenfield) font exception.

## Analyse approfondie
*Note : cette section reformule de façon détaillée le texte source, dont elle suit la structure. Ce n'est pas une traduction mot à mot.*

**Définition et débat ambiant.** Une « software factory » est un système agentique qui automatise l'ensemble de la boucle d'ingénierie logicielle : il reçoit des exigences, rédige des changements, relit et teste le code, puis le livre en production. Par exemple, on pourrait demander à une instance de Copilot de scruter Reddit à la recherche de plaintes sur son application et de les corriger automatiquement. Les partisans de cette idée pensent que le métier d'ingénieur consistera à entretenir l'usine, plutôt qu'à écrire du code ou corriger des bugs.

L'auteur a beaucoup d'avis sur le sujet. Il se demande par exemple pourquoi chaque ingénieur aurait besoin de sa propre usine, si une base de code entièrement pilotée par l'IA est soutenable, et si ces usines sont des outils pour développeurs ou des remplaçants de développeurs. Ce qui le déroute surtout, c'est que tout le monde semble considérer que ces usines doivent livrer un torrent de code. La discussion se concentre sur la façon dont les équipes peuvent s'adapter à cette explosion : comment outiller le traitement de 100x ou 1000x plus de PRs, faut-il renoncer à lire le code puisqu'aucun humain ne peut relire un tel volume, et comment automatiser le « jardinage de la base de code ».

**Première objection : pourquoi ce volume ?** L'auteur ne voit pas pourquoi on voudrait qu'une software factory produise un milliard de lignes de code par mois. Il admet une hausse temporaire quand des entreprises profitent de l'IA pour des mégaprojets, comme réécrire le moteur de rendu de Shopify en Rust. Mais fera-t-on un mégaprojet chaque mois ? Une fois toutes les migrations souhaitées terminées, reste-t-il vraiment l'équivalent de trente millions de lignes de travail utile par jour ?

**Ce que montre l'expérience.** Beaucoup des fonctionnalités à plus fort impact qu'il a vues dans sa carrière ont nécessité étonnamment peu de code, par exemple environ deux mille lignes au total. La plupart de ses corrections de bugs en demandaient bien moins : une ligne ici ou là, voire la suppression de gros blocs. Il reste optimiste sur l'apport de l'IA à l'ingénierie logicielle. Selon lui, cet apport ne consiste pas à produire enfin le volume de changements qu'on a toujours voulu. Il consiste à atteindre plus vite et avec plus de confiance les changements *corrects*.

**Ce qui fait un bon produit.** Les bons produits ne sont généralement pas ceux qui ont le plus de fonctionnalités. Ce sont ceux qui ont un petit ensemble de fonctionnalités soigneusement choisies, chacune très polie. Pour chaque bon produit sur lequel il a travaillé, l'auteur aurait pu écrire bien d'autres fonctionnalités s'il l'avait voulu. S'il ne l'a pas fait, ce n'est pas par incapacité à coder assez vite. L'objectif était de livrer un bon produit, et les goulots d'étranglement (le goût, le design, le sentiment de ce qui compte pour l'utilisateur, le bon jugement) ne se résolvent pas avec plus de code.

**Sa position.** Pour les software factories, il se place dans le camp « utiliser l'IA pour écrire du meilleur code, plus lentement ». Une telle usine devrait écrire énormément de code *en interne*, puis itérer jusqu'à obtenir un petit ensemble de diffs ciblés qui résolvent élégamment le bon problème. Son usine idéale produirait, dans la plupart des cas, une seule petite PR par jour, mais une PR réellement bonne.

**Exceptions et conclusion.** Les mégaprojets de réécriture et *certains* travaux greenfield justifient un gros volume de code, au moins au départ. Mais l'essentiel du travail dans les grandes entreprises tech est l'intendance attentive de projets qui marchent. Pour ce travail, avoir davantage de logiciel est parfois utile, mais avoir le *bon* logiciel est d'une valeur fantastique. Si l'on dépense des millions de dollars de tokens dans des software factories, viser le *volume* serait une erreur catastrophique.

## Pourquoi ça compte
Alors que le discours sur les agents de code se focalise sur le débit et la capacité de revue, ce billet propose une autre métrique de succès : la qualité et la pertinence des changements livrés. C'est un contrepoint utile pour qui évalue des outils ou des stratégies d'ingénierie pilotés par l'IA.
