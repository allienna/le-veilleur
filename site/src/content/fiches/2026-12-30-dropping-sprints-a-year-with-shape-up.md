---
title: "Dropping sprints: a year with Shape Up"
date: 2026-12-30
url: "https://elinkc09.newsletter.manager.dev/ss/c/u001.Yvuu5RUQFtbMIciNWvvH_G1XDPxePGlEXxQImIG71K487zVcNdOAfYcINKv_MYhsBb-FqXucY65F_C5wdwj-q8y8J2UbbEfegv2Yw_HpTo6cf4RZZCzEbH9mnDNJtL3S5sKSfyealHK1j99YzPzqszh5ZMOT2WSD2cXI6LtkLyOQHL9raBegwrURgg9hpM1QC6zzbl_Rns88Pqpl0Hk8ckn9NhVXcYsC3P1dbe7Y-nFEdhaM6fWy2Jzc4k4HZmM6sE5b3FoaeHf4eTJbRpkjzZpOsHGC6_Qhc9h0gT45COay0mDRJYDIv0xSbE4SXEGLqvuDIokHhXwbY2Xy7j84oHn70hSjkN1768rn_UsaYe5-Z4YMT0IYaogbmYfKyM3-/4wz/CRK5Aek3QxSY3-0ZLBb1FQ/h9/h001.XLORvqjB46_EfuA2iJiidfSiXjx3Uwy4Sc6-i3KMpJY"
canonical_url: "https://www.manager.dev/newsletter/dropping-sprints-a-year-with-shape-up?sid=sub_cf2173a5-2637-4be3-b36b-13aac6fa5ad9&_bhlid=e5f9cbc9b03f0e5a0484cd8ef4b2654a2a74578d"
authors: ["Matthew"]
keywords: ["Shape Up", "Scrum", "méthodes de développement", "temps de concentration", "dette technique", "cadrage de projet"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-30"]
---

## Résumé
Après une réorganisation qui a réduit ses effectifs fin 2024, une équipe d'environ 20 ingénieurs, dans une entreprise de plus de dix ans, a abandonné les sprints Scrum de deux semaines pour Shape Up : cycles de six semaines suivis de deux semaines de « cool-down ». Au huitième cycle, Matthew affirme que presque tous les projets engagés (environ 25) ont été livrés. Ce retour crédite la méthode d'un meilleur temps de concentration, d'une plus forte implication du métier et d'une livraison régulière. Des limites demeurent sur les gros projets, le cool-down grignoté et le passage à l'échelle.

## Points clés
- Les « pitches » décrivent un problème métier et non une solution. La direction fixe pour chacun un « appétit », c'est-à-dire le temps qu'elle accepte d'y investir.
- Chaque équipe réunit un PM, un tech lead, généralement 3 ou 4 ingénieurs produit et un ingénieur plateforme/SRE en appui. Elle choisit elle-même ses réunions et son niveau de ticketing.
- Un cycle commence par une à deux semaines d'exploration et de cadrage, avec une démo à mi-parcours et une autre à la fin.
- Le cool-down sert à la dette technique, à la documentation et aux petites demandes. Un cycle a aussi permis de supprimer plus de 100 000 lignes de code.
- Il a fallu deux à trois cycles pour que le métier perçoive la valeur de la démarche.

## Analyse approfondie

### Une promesse tenue parce que le périmètre peut bouger

Le changement central de Shape Up porte sur ce qui est fixé à l'avance. L'entreprise ne commande pas une liste de fonctionnalités à estimer : elle décide qu'un problème mérite au plus un certain temps. Le « shaping » définit ensuite ce problème et une piste de solution, assez précisément pour agir mais sans dicter les détails. Les projets retenus, appelés « paris », sont choisis pendant le cool-down, tandis que les pitches suivants se préparent en parallèle du cycle en cours. Les ingénieurs sont sollicités au besoin sur la faisabilité.

Cette mécanique éclaire le chiffre le plus mis en avant, la livraison de presque tous les projets. Quand le temps est fixe et que le périmètre se négocie pendant les premières semaines, tenir l'échéance mesure en partie la capacité à réduire la cible. Ce n'est pas un défaut : couper tôt, avant que l'implémentation presse, est précisément le but, et Matthew juge cette phase décisive pour la qualité. Mais le taux de réussite ne dit ni ce qui a été retiré, ni si le problème métier a été résolu. Il ne se compare pas non plus à un taux de tenue de sprint.

L'application n'est d'ailleurs pas stricte. Certains projets ont débordé sur le cool-down, et lorsqu'un thème se prolonge, quelques ingénieurs le suivent au cycle suivant. La méthode d'origine de Basecamp prévoit un « coupe-circuit » : un projet non livré à l'échéance n'est pas prolongé par défaut. Le témoignage n'en parle pas. Il reconnaît en revanche qu'un chantier de douze semaines ne se découpe pas toujours en deux paris indépendants.

### Le vrai levier est peut-être le filtre à interruptions

Avec Scrum, l'équipe se plaignait des interruptions, des réunions et des changements de contexte. La réponse décrite tient moins à la disparition des cérémonies qu'à une règle d'arbitrage. Toute demande hors pitch, bug compris, est triée avant d'atteindre un ingénieur et comparée aux projets déjà choisis. La question devient explicite : cette demande vaut-elle plus que ce qui a été décidé ? Comme la direction a elle-même fait les paris, elle doit assumer l'arbitrage. Matthew admet que d'autres méthodes peuvent faire de même, mais juge que Shape Up le rend plus net.

L'exemple le plus parlant est la fin de vie d'une version de Python. L'équipe plateforme/SRE a défendu la mise à niveau comme un pitch ordinaire, en expliquant son enjeu pour l'entreprise. Un travail technique obligatoire, qui entraînait aussi du développement produit à cause des dépendances, a ainsi obtenu une place visible dans les priorités. En bout de chaîne, la personne côté métier qui portait le projet en fait souvent la démonstration à toute l'entreprise. Ce geste, transposable hors de Shape Up, relie la priorité choisie au résultat livré.

L'attribution des gains à la méthode reste fragile. Le récit est celui d'une seule équipe, raconté par une personne qui l'encadre et semble avoir porté le changement. Aucune mesure avant et après n'est donnée : la productivité et la satisfaction reposent sur des propos d'ingénieurs rapportés. La réorganisation, le soutien nouveau de la direction et la protection contre les interruptions ont changé en même temps que la cadence. Une équipe Scrum dotée du même filtre aurait peut-être obtenu une partie du résultat.

### Un quart du calendrier hors projet, sur le papier

Deux semaines sur huit représentent 25 % du calendrier réservé à ce que l'ingénierie juge nécessaire. Cette marge explique vraisemblablement une bonne part des bénéfices sur la dette et la documentation : elle sert aussi d'amortisseur quand un projet déborde. C'est pourtant la partie la moins bien défendue. Le récit indique d'abord qu'elle est en général utilisée comme prévu, puis que le métier la récupère souvent pour de petits projets, au point que « Engineering's ownership of that time is limited ». Un projet censé durer deux semaines a même débordé et retardé le démarrage du cycle suivant.

Une note qui suit le témoignage, apparemment de l'éditeur de la newsletter, va dans le même sens : une adoption partielle, en cycles de trois semaines plus une de cool-down, sans vrai cadrage ni paris, avait déjà montré la force de ce temps réservé. C'est un indice, pas une preuve, que la marge peut s'adopter seule.

Deux autres frictions viennent de la rotation des équipes, voulue pour diffuser la connaissance du code. Le suivi des effets d'une fonctionnalité livrée devient difficile quand ses auteurs sont dispersés ; il est souvent budgété comme une interruption planifiée dans le cycle suivant. Enfin, à 20 ingénieurs, l'information circule vite. Matthew pense qu'une organisation plus grande devrait donner à chaque sous-ensemble son propre processus et sa propre cadence, sans l'avoir éprouvé.

## Pourquoi ça compte
Ce retour concret montre qu'un changement de méthode se joue surtout sur l'arbitrage des priorités et sur le temps réservé à l'ingénierie. Il offre des repères à tester (cadrage d'une à deux semaines, cool-down, tri des demandes), sans constituer une preuve mesurée de la supériorité de Shape Up sur Scrum.
