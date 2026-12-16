---
title: "Analytics Agent Bench: Lessons from 150+ runs"
date: 2026-12-16
url: "https://click.dataelixir.com/e5urr8o5wdb7helqz0ps8h88kx2vmflh8n82g/08hwh9hg0dore0ulh5/aHR0cHM6Ly9jb250ZXh0YW5kY2hhb3Muc3Vic3RhY2suY29tL3AvYW5hbHl0aWNzLWFnZW50LWJlbmNoLWxlc3NvbnMtZnJvbT91dG1fY2FtcGFpZ249RGF0YV9FbGl4aXImdXRtX3NvdXJjZT1EYXRhX0VsaXhpcl82MDA="
authors: ["Himanshu Sikaria"]
keywords: ["agents analytiques", "text-to-SQL", "couche de métriques", "contexte", "benchmark", "requêtes passées"]
theme: "Data"
tone: "research"
used_in: ["2026-12-16"]
---

## Résumé
Une équipe a soumis 107 vraies questions métier à un agent d'analytique, plus de 150 fois, en ne changeant à chaque run qu'un seul type de contexte. Le contexte qui montre les décisions passées (du SQL déjà écrit et réutilisé par les analystes) bat nettement celui qui décrit les données. Avec le schéma seul, l'agent a 32 % de bonnes réponses. La documentation, les vues sémantiques et l'ontologie plafonnent à 44 %, alors qu'une couche de métriques minée dans les requêtes des analystes atteint 83 %. Le changement de modèle compte moins que la qualité du contexte.

## Points clés
- Schéma seul : 32 % de réussite. Documentation, vues sémantiques écrites à la main et ontologie : au mieux 44 %. Couche de métriques (métriques extraites des requêtes passées et vérifiées sur l'entrepôt) : 83 %.
- Sur les 61 questions qui exigent une jointure, aucune approche descriptive ne dépasse 18 %. Les auteurs parlent de « join blindness ». Seuls le SQL passé et la couche de métriques la surmontent.
- La même métrique exprimée en SQL bat sa version en anglais (84 % contre 75 %). L'écart vient entièrement des questions à jointure.
- Les configurations construites à la main (environ 60 h pour les vues sémantiques, environ 100 h pour l'ontologie) sont parmi les moins précises. Les deux plus précises sont aussi les plus rapides (22 à 29 s par question).
- Avec du SQL passé, un modèle open-weight qui partait 8 points derrière finit devant un modèle fermé de pointe. Le contexte pèse plus que le modèle.
- Pour atteindre 100 %, il faut une boucle : lire la trace de chaque échec, trouver où l'agent a deviné, puis écrire la règle manquante.

## Analyse approfondie
*Note : cette section est une restitution française détaillée et fidèle à la structure de l'article, mais condensée. Ce n'est pas une traduction mot à mot intégrale d'un texte protégé.*

### Le problème : un exemple concret
L'équipe a testé son agent sur ses propres données go-to-market, désordonnées comme celles de n'importe quel client. Elle a construit un banc d'essai : de vraies questions, chacune avec une réponse de référence scellée, posées à l'agent en ne changeant qu'un paramètre à la fois.

Une question demande : « Quel volume de pipeline commercial une conférence a-t-elle influencé ? » Chaque compte client doit être compté une seule fois. Avec les seules définitions de tables, l'agent écrit une requête propre et répond avec assurance. Son chiffre est 4,4 fois trop élevé : il additionne tous les deals de toutes les personnes sur chaque ligne. Il compte des deals antérieurs à l'événement et des inscrits qui ne sont jamais venus.

L'équipe marketing connaît trois règles, qu'aucune table ne contient :
1. compter chaque compte une seule fois, quel que soit le nombre de ses participants ;
2. ne compter que les deals ouverts après l'événement ;
3. ne compter que les personnes réellement présentes.

Le modèle sait écrire du SQL. Ce qui lui manque, ce sont les décisions prises par l'entreprise et jamais formalisées.

### Méthode
- Le banc compte 107 questions difficiles venant des équipes : tuiles de dashboards, revues d'activité, demandes arrivées chez les analystes.
- Chaque question a une réponse unique (nombre, comptage, date). Elle est validée en exécutant le SQL correct sur une copie figée de l'entrepôt, puis recoupée avec le dashboard auquel le métier fait confiance.
- Tous les runs utilisent le même outil SQL en lecture seule, la même limite d'étapes et les mêmes questions. Seul le contexte change.
- Un code corrige les réponses : les comptages doivent être exacts, les montants à 0,5 % près, et un refus compte comme un échec.
- À deux exceptions près, personne n'a écrit le contexte. Tout (métriques, requêtes passées, définitions) a été produit automatiquement à partir de l'entrepôt, surtout du journal des requêtes des analystes. Les exceptions servent de comparaison : les vues sémantiques écrites à la main et l'ontologie construite avec l'aide d'un modèle.
- Les dashboards sont l'autre source utile : ils contiennent les définitions que le métier a déjà validées.

### La question de la conférence, run par run
Décrire les données a fait appliquer à l'agent une règle sur trois. Trois manières très différentes de les décrire ont donné exactement le même mauvais chiffre. Les règles décisives (date limite et filtre de présence) ne sont apparues que dans du SQL déjà écrit par quelqu'un.

### Décrire les données aide peu
- **Documentation** (descriptions de tables et colonnes, READMEs, filtres et jointures fréquents extraits du journal) : 43,9 %, soit 12 points au-dessus du schéma seul. Les descriptions seules donnent 39,3 % ; les filtres et jointures apportent le reste.
- **Vues sémantiques** (40 fichiers écrits à la main) : 38,3 %. Chaque vue déclare ses jointures, mais pas quand les utiliser, et l'agent peine à relier une vue à une autre.
- **Ontologie** (graphe de connaissances virtuel) : 33,6 %, avec plus de cinq minutes par question. La plupart des questions portent sur ce qui s'est passé, donc sur des agrégats, que le graphe traite lentement et sans gain de précision.
- **Profilage des colonnes** : 34,6 %. L'agent refuse moins (33 refus tombent à 9), mais seules trois de ces réponses deviennent justes. Les autres deviennent fausses : c'est la « confident drift ».

Ces approches disent ce que sont les données. Aucune ne transmet une décision métier.

### Ce qui marche : du SQL qui montre la décision
L'analyste qui a déjà écrit la bonne requête a déjà décidé de compter les comptes une fois, de couper à la date de l'événement et d'exclure les absents. Le difficile est de séparer ce signal du bruit dans le journal.
- Fournir les cinq requêtes passées les plus pertinentes fait passer l'agent de 31,8 % à 70,1 %.
- **Faire confiance à ce que les gens réutilisent** : classer les requêtes par nombre d'analystes qui les ont exécutées donne 75,7 %, pour 1,3 ¢ par bonne réponse, le coût le plus bas mesuré.
- La **couche de métriques** va plus loin. Le système mine le journal, fusionne les doublons, exécute le SQL de chaque métrique sur l'entrepôt pour la vérifier, puis sert les quelques métriques adaptées à la question avec du SQL passé fiable. Résultat : **83,2 %**, sans régression sur les questions que le schéma seul réussissait.

### Pourquoi le SQL fonctionne : les questions difficiles ont des règles complexes
La différence vient surtout des questions qui nécessitent plusieurs tables. Avec le schéma seul, l'agent réussit 64 % des 42 questions à table unique, mais seulement 11 % des 61 questions multi-tables, dont la moitié sont refusées.

Décrire les liens entre tables ne règle pas le problème, car la jointure n'était pas tout : il manquait les règles (compter chaque compte une fois, deals postérieurs à l'événement, personnes présentes). Les vues sémantiques et l'ontologie explicitent les jointures et restent sous 20 %. Cinq façons différentes de décrire les jointures ont été testées : toutes ont donné entre 15 % et 18 %. Le SQL de l'agent ne contenait souvent aucune jointure : il avait trouvé une table large et répondait depuis celle-ci. Les auteurs nomment cela la *join blindness*. Seuls le SQL passé et la couche de métriques, qui montrent des jointures ayant déjà fonctionné, la surmontent.

### SQL ou anglais ?
Les mêmes métriques ont été servies de deux façons : nom + SQL, ou nom + prose anglaise portant exactement la même logique. Le SQL gagne, 84,1 % contre 74,8 %. Sur les questions à jointure, il obtient 50 réussites sur 61 contre 40 pour l'anglais. Sur les questions à table unique, les deux font 40 sur 42. Quand il faut une jointure, l'agent doit retraduire la phrase en SQL à chaque fois, et chaque traduction risque de perdre une règle.

En retirant des éléments de chaque métrique, on voit que supprimer la description anglaise ne coûte rien, alors que supprimer le SQL coûte 8 points. Au niveau d'une table, un test séparé sur 35 questions montre que remplacer la description du catalogue par le DDL de la table (le SQL qui l'a créée) fait gagner 20 points avec deux fois moins de requêtes. Les pièges sont dans le SQL, pas dans les descriptions.

### Coût et vitesse
Les deux configurations les plus précises sont aussi les plus rapides (29 et 22 s par question). Le SQL passé classé produit les bonnes réponses les moins chères (1,3 ¢). La couche de métriques coûte 3,9 ¢ par bonne réponse, proche des 3,4 ¢ du schéma seul, pour 2,6 fois plus de bonnes réponses. L'ontologie est de loin la plus lente (plus de cinq minutes) et la plus chère (22,6 ¢ par bonne réponse, environ six fois la couche de métriques). Décrire les données donne plus à lire sans requête qui fonctionne, donc l'agent cherche davantage.

Il y a aussi le coût humain : personne n'a écrit la couche de métriques, elle a été minée. Les deux configurations construites par des personnes (vues sémantiques, environ 60 h ; ontologie, environ 100 h) sont parmi les moins précises.

### Contexte ou intelligence ?
Changer de modèle compte moins que changer de contexte. Avec le schéma seul, cinq modèles obtiennent entre 31,8 % et 42,1 %. Avec du SQL passé, un modèle open-weight passe de 31,8 % à 70,1 % et un modèle fermé de pointe de 40,2 % à 66,4 % : celui qui partait devant finit derrière.

### Comment atteindre 100 %
La configuration livrée rate 18 questions sur 107. La plupart des échecs portent sur des règles d'appartenance des lignes (cohorte, exclusion, population), jamais sur une mauvaise valeur comme un nom d'étape, car le SQL des métriques les porte. 46 % des échecs restants exigent une définition que personne n'a jamais écrite, et seul son propriétaire peut trancher.

La dernière étape passe par une boucle, pas par plus de documents : lire la trace de chaque échec, repérer l'étape où l'agent a deviné, le classer dans l'une de trois catégories. Une correction peut résoudre plusieurs échecs : quatre réponses, à moins de 1 % de l'exact, venaient d'une seule règle manquante (exclure les contacts internes). On relance ensuite, et on s'arrête quand le score ne bouge plus.

### Leçons
**Sur la construction du banc d'essai**
- Les réponses peuvent fuiter dans le contexte : l'agent consultait en partie du SQL écrit pour les corrigés. Le retirer a fait passer une configuration de 64,5 % à 53,3 %.
- Il faut figer l'entrepôt, car sur des données vivantes la bonne réponse change chaque jour.
- On note la valeur, pas le texte : 0,67 et 67 % sont la même réponse.
- Le meilleur de plusieurs runs peut tout justifier : 105 questions sur 107 ont été réussies au moins une fois, mais le meilleur run unique n'en réussit que 90. On score un seul run et on traite les écarts inférieurs à environ 7 points comme du bruit (la même configuration relancée a varié de six questions).

**Sur la construction de l'agent (sept règles du playbook)**
1. Commencer par un seul domaine, assez petit pour être terminé et avec quelqu'un qui peut trancher les questions ouvertes.
2. Construire le golden set avant tout contexte, sinon on ne distingue pas une correction d'un coup de chance.
3. Corriger le contexte avant de changer de modèle.
4. Écrire chaque règle métier dans le SQL d'une métrique : les requêtes passées des analystes portent les règles, une phrase laisse l'agent les retraduire.
5. Régler les conflits avant que l'agent les voie : d'abord la provenance, puis le propriétaire. La définition la plus exécutée récemment par les analystes et qui correspond à l'entrepôt l'emporte généralement. Une définition conservée uniquement dans un tableur ne laisse aucun historique de requêtes : c'est son propriétaire qui tranche. Ne jamais laisser l'agent choisir.
6. Lire la trace brute de chaque échec et réinjecter l'usage réel, car un contexte laissé seul périme en un trimestre.
7. Fiabiliser « ce qui s'est passé » avant de demander « pourquoi ». « Quel était le pipeline le trimestre dernier ? » demande des métriques ; « pourquoi a-t-il baissé ? » demande en plus un modèle du fonctionnement de l'entreprise, qui ne vaut la peine qu'une fois les chiffres fiables.

### Tableau question par question
L'article se termine par une grille (une colonne par question, une ligne par configuration) qui montre quelles questions progressent. Le bleu s'étend quand le contexte s'améliore ; le gris restant, en bas, correspond à ce qui reste raté.

### Divers
L'article est adapté d'un essai publié sur Frontier, où les figures sont interactives. Le Context in Practice Summit, en ligne le jeudi 3 décembre de 11 h à 13 h 20 ET, présente le playbook (Zach Michel) et des retours d'AD Ports Group, d'Alberta Health Services et d'Elastic.

Un commentaire de lecteur ajoute un risque : le journal de requêtes contient les décisions passées. Si le marketing change sa façon de compter la présence, l'ancien SQL reste réutilisé et l'agent applique l'ancienne règle. Il faut donc aussi retirer des requêtes, et pas seulement les classer. Cette tâche revient au responsable métier qui répond du chiffre.

## Pourquoi ça compte
Cette étude chiffrée, avec des runs répétés, montre que pour les agents text-to-SQL le levier principal est le contexte hérité des usages réels (SQL réutilisé, métriques vérifiées), pas la documentation ni le choix du modèle. C'est directement utile pour arbitrer entre couches sémantiques, ontologies et mining de requêtes dans un projet d'analytics self-serve.
