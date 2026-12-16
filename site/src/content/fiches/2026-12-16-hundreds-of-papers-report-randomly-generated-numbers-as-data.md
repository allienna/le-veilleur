---
title: "Hundreds of papers report randomly generated numbers as data"
date: 2026-12-16
url: "https://click.dataelixir.com/e5urr8o5wdb7helqz0ps8h88kx2vmflh8n82g/kkhmh6h6gldvrzalh7/aHR0cHM6Ly9ibGFja2xpZ2h0LnNjaWVuY2UvcG9zdHMvcGFwZXJzLXJlcG9ydC1ybmctZGF0YS8_dXRtX2NhbXBhaWduPURhdGFfRWxpeGlyJnV0bV9zb3VyY2U9RGF0YV9FbGl4aXJfNjAx"
authors: ["Blacklight"]
keywords: ["intégrité scientifique", "générateurs de nombres aléatoires", "fabrication de données", "revues scientifiques", "IA"]
theme: "Data"
tone: "research"
used_in: ["2026-12-16"]
---

## Résumé
L'équipe de Blacklight a scanné les données sources de plus d'un million d'articles scientifiques. Elle y a cherché des séquences que produisent les générateurs de nombres aléatoires courants avec des graines (seeds) courantes. Elle a trouvé 500 articles publiés, dont certains dans Nature, où des nombres présentés comme des données mesurées correspondent à des sorties de générateurs aléatoires. Aucun de ces articles ne précise qu'il s'agit de simulations, et aucun ne fait l'objet d'une note éditoriale ni d'une rétractation. Selon Blacklight, il ne s'agit que de la partie émergée de l'iceberg : la proportion réelle dépasserait 1 % des articles empiriques et elle aurait doublé en un an, probablement à cause des outils d'IA.

## Points clés
- 500 articles présentent comme des données mesurées des valeurs qui correspondent à des sorties de générateurs aléatoires (NumPy, MATLAB), sans mention de simulation dans l'article ni dans ses annexes. Aucun n'a de notice éditoriale ou de rétractation sur Crossref.
- La méthode consiste à retrouver les séquences produites par les RNG courants avec des seeds courantes. Un exemple donne une correspondance exacte sur 78 angles dans un article de Nature de 2021, et un autre exemple a une probabilité de coïncidence d'environ 1 sur 10^200.
- Les revues les plus représentées, comme Nature Communications, sont celles qui imposent la publication des données sources dans un format exploitable en masse. Les autres revues sont probablement touchées, mais le scan ne les a pas atteintes.
- Blacklight estime que plus de 1 % des articles empiriques sont concernés. La proportion trouvée aurait doublé en un an, ce que Blacklight attribue probablement aux outils d'IA qui facilitent la fabrication de données.
- Blacklight plaide pour la transparence des données sources (les données « disponibles sur demande » ne suffisent pas) et propose des outils automatisés de vérification aux revues. Elle ne fait aucune affirmation sur les intentions des auteurs.

## Analyse approfondie
# Des centaines d'articles présentent des nombres générés aléatoirement comme des données

Dans 500 articles scientifiques publiés, des nombres présentés comme des données mesurées correspondent aux sorties de générateurs de nombres aléatoires.

Nous avons scanné les données sources de plus d'un million d'articles, à la recherche de séquences que des générateurs courants produisent à partir de seeds courantes. Dans chacun des 500 articles présentés ici, les valeurs sont tracées ou tabulées comme des données, et nous n'avons trouvé aucune mention, ni dans l'article ni dans les informations complémentaires, indiquant qu'elles étaient simulées. Aucun n'a de notice éditoriale ou de rétractation répertoriée sur Crossref.

Certains de ces articles ont été cités des centaines de fois, et beaucoup ont été publiés dans des revues à fort impact comme Nature.

## Comment nous les avons trouvés

Les ordinateurs ne peuvent pas produire de véritable aléatoire par eux-mêmes. Les générateurs de nombres aléatoires utilisent à la place des formules qui transforment une valeur initiale, appelée seed (graine), en un flux de nombres d'apparence imprévisible. La même seed donne toujours le même flux.

Voici le motif du générateur de loi normale de NumPy avec la seed 42 :

Après un appel à `np.random.seed(42)`, NumPy produira toujours les mêmes valeurs dans le même ordre.

Par exemple, les valeurs de cette figure censée montrer la consommation d'oxygène d'athlètes sont données par `VO2 = 3.58 + 0.25 * np.random.randn(15)`, à 14 décimales. La probabilité qu'une correspondance aussi forte survienne par hasard est d'environ 1 sur 10<sup>200</sup>.

Il est rare que le motif soit visible dans une figure. La plupart de nos découvertes proviennent plutôt de l'examen des dépôts de données sources.

Prenons ce panneau d'un article de Nature de 2021 sur la façon dont les embryons précoces éliminent les cellules mourantes :

En examinant le dépôt de données, nous constatons que le générateur de loi normale par défaut de MATLAB donne exactement les mêmes valeurs pour les 78 angles, arrondies à quatre décimales :

|  | F | G | 
|---|---|---|
| 2 | angles de direction | round(30 * z(k), 4) | 
| 3 | 11.8595 | 11.8595 | 
| 4 | −26.1169 | −26.1169 | 
| 5 | −14.9307 | −14.9307 | 
| 6 | −3.2002 | −3.2002 | 
| 7 | −20.6349 | −20.6349 | 
| 8 | 9.9564 | 9.9564 | 
| 9 | 70.9567 | 70.9567 | 
| 10 | −14.4669 | −14.4669 | 
| 11 | 19.4234 | 19.4234 | 
| 12 | −31.0327 | −31.0327 | 
| 13 | 40.1866 | 40.1866 | 
| 14 | −29.0742 | −29.0742 | 
| 15 | 6.2615 | 6.2615 | 
| 16 | −18.5578 | −18.5578 | 
| 17 | 15.3605 | 15.3605 | 
| 18 | 0.3406 | 0.3406 | 
| 19 | −1.3197 | −1.3197 | 
| 20 | 88.4728 | 88.4728 | 
| 21 | −18.9014 | −18.9014 | 
| 22 | −1.4064 | −1.4064 | 
| 23 | 80.4908 | 80.4908 | 
| 24 | −34.4007 | −34.4007 | 
| 25 | 16.5900 | 16.5900 | 
| 26 | −32.2938 | −32.2938 | 
| 27 | 30.9192 | 30.9192 | 
| 28 | 9.8259 | 9.8259 | 
| 29 | 19.5637 | 19.5637 | 
| 30 | −8.3658 | −8.3658 | 
| 31 | 7.3557 | 7.3557 | 
| 32 | 44.1754 | 44.1754 | 
| 33 | −68.2530 | −68.2530 | 
| 34 | −48.9987 | −48.9987 | 
| 35 | 12.4641 | 12.4641 | 
| 36 | −19.6431 | −19.6431 | 
| 37 | −8.8904 | −8.8904 | 
| 38 | −44.9076 | −44.9076 | 
| 39 | −27.1450 | −27.1450 | 
| 40 | −12.1254 | −12.1254 | 
| 41 | −21.7739 | −21.7739 | 
| 42 | −25.9946 | −25.9946 | 
| 43 | −12.6554 | −12.6554 | 
| 44 | −28.2800 | −28.2800 | 
| 45 | 40.2565 | 40.2565 | 
| 46 | −29.6530 | −29.6530 | 
| 47 | 54.5383 | 54.5383 | 
| 48 | −11.2331 | −11.2331 | 
| 49 | −43.5522 | −43.5522 | 
| 50 | −18.5605 | −18.5605 | 
| 51 | 28.0350 | 28.0350 | 
| 52 | 31.6779 | 31.6779 | 
| 53 | 4.8068 | 4.8068 | 
| 54 | 8.6220 | 8.6220 | 
| 55 | 18.9872 | 18.9872 | 
| 56 | −43.7713 | −43.7713 | 
| 57 | −17.4513 | −17.4513 | 
| 58 | −54.9045 | −54.9045 | 
| 59 | −13.4731 | −13.4731 | 
| 60 | 28.4782 | 28.4782 | 
| 61 | 21.5232 | 21.5232 | 
| 62 | 68.6349 | 68.6349 | 
| 63 | 5.0018 | 5.0018 | 
| 64 | −64.6947 | −64.6947 | 
| 65 | 50.6820 | 50.6820 | 
| 66 | 38.4684 | 38.4684 | 
| 67 | −17.4789 | −17.4789 | 
| 68 | 6.6784 | 6.6784 | 
| 69 | 23.3835 | 23.3835 | 
| 70 | 11.5412 | 11.5412 | 
| 71 | 20.8910 | 20.8910 | 
| 72 | −3.3815 | −3.3815 | 
| 73 | −1.1647 | −1.1647 | 
| 74 | 2.6427 | 2.6427 | 
| 75 | −23.6897 | −23.6897 | 
| 76 | 42.6888 | 42.6888 | 
| 77 | 0.1900 | 0.1900 | 
| 78 | 20.5944 | 20.5944 | 
| 79 | −25.6480 | −25.6480 | 
| 80 | −32.2571 | −32.2571 | 

Nous avons scanné plus d'un million d'articles à la recherche de nombres produits avec les algorithmes de RNG et les seeds les plus courants. La plupart des correspondances étaient légitimes : des simulations décrites dans l'article, du jitter ajouté par les logiciels de tracé, de l'imputation en protéomique. Une fois ces cas écartés, nous avons trouvé des milliers d'exemples de nombres générés aléatoirement présentés comme des données réelles.

## Ce n'est que la partie émergée de l'iceberg

Les revues qui apparaissent le plus souvent dans notre liste, comme Nature Communications, sont celles qui exigent des auteurs qu'ils publient les données sources derrière les figures dans un format se prêtant à un accès en masse. Nous sommes convaincus qu'il existe des milliers d'autres articles présentant des problèmes similaires dans d'autres revues que nos scans n'ont pas pu atteindre.

Le scan ne détecte en outre qu'une sélection de RNG courants et de seeds fixes. Nous estimons que la part réelle des articles empiriques présentant des nombres aléatoires comme des données dépasse 1 %, et nous travaillons à combler cet écart de détection.

## Et maintenant ?

Avec autant d'articles mis en cause, on se demande naturellement ce que cela implique pour la fiabilité de la science dans son ensemble. Notamment, la proportion d'articles dont nous avons trouvé des données issues d'un RNG a doublé au cours de la dernière année, vraisemblablement du fait d'outils d'IA qui facilitent la fabrication de données.

Nous croyons que la transparence est la clé d'une science digne de confiance. Plus on fournit de détails sur les données et la méthodologie d'un article, plus les scientifiques peuvent être confiants dans sa justesse. Sans données sources publiques, beaucoup de ces constats auraient échappé à la détection. Des données « disponibles sur demande » ou verrouillées derrière des paywalls ne suffisent pas.

La mission de Blacklight est de passer au crible la littérature scientifique pour y détecter erreurs et incohérences. Nos outils reposant sur l'IA permettent d'automatiser et de faire passer à très grande échelle un travail que des science sleuths (détectives de la science) effectuaient jusqu'ici sur leur temps libre. Nous améliorons constamment nos méthodes d'analyse et prévoyons de partager davantage de résultats dans les semaines à venir.

Nous espérons nouer des partenariats avec des revues afin que les problèmes soient détectés avant publication et que la science gagne en fiabilité pour tous. Si vous souhaitez travailler avec nous, n'hésitez pas à nous contacter.

Nous ne savons pas comment ces nombres se sont retrouvés dans chaque article, et nous ne faisons aucune affirmation quant aux intentions. Certains peuvent être des valeurs provisoires (placeholders) jamais remplacées, ou des simulations dont la description a été omise. Mais lorsque l'analyse d'un article a été réalisée sur des données qui n'ont jamais été mesurées, ses conclusions doivent être réexaminées.

Si nous avons commis une erreur, merci de nous écrire à hello@blacklight.science.

## Pourquoi ça compte
Cette étude montre qu'on peut détecter à grande échelle et automatiquement la fabrication de données, et que les données sources ouvertes sont la condition de cette détection. Pour une veille tech, elle illustre aussi un risque lié à l'IA générative : une baisse du coût de la falsification, avec des conséquences pour les équipes data et ML qui s'appuient sur la littérature publiée.
