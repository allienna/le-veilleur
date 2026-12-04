---
title: "Analytics Agent Bench: Lessons from 150+ runs"
date: 2026-12-04
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fcontextandchaos.substack.com%2Fp%2Fanalytics-agent-bench-lessons-from%3Futm_source=tldrdata/1/010001a23b9c1440-8d015e1f-df81-42e3-9838-f95a6f37004c-000000/uyPu_cGX6nCdMhx_Jl2ZKAtCjjFNRK-O4kRQvP6RNNU=452"
authors: ["Himanshu Sikaria"]
keywords: ["agent analytics", "contexte LLM", "metrics layer", "text-to-SQL", "benchmark IA", "data warehouse"]
theme: "Data"
tone: "research"
used_in: ["2026-12-04"]
---

## Résumé
L'équipe de Himanshu Sikaria a testé un agent analytique sur 107 questions business réelles, posées plus de 150 fois en faisant varier à chaque run le type de contexte fourni à l'agent. Résultat central : décrire les données (schémas de tables, documentation, vues sémantiques, ontologie) n'améliore presque pas la précision, tandis que fournir des requêtes SQL passées (notamment via une « metrics layer » minée automatiquement depuis les logs de requêtes) fait bondir la précision de 32% à 83%. Le point faible systématique des descriptions de données concerne les questions nécessitant une jointure entre plusieurs tables, un phénomène que les auteurs appellent « join blindness ». Enfin, améliorer le contexte a eu plus d'impact que changer de modèle : avec du SQL passé, un modèle open-weight moins performant au départ a fini devant un modèle fermé plus puissant.

## Points clés
- Le schéma brut des tables donne 32% de bonnes réponses ; une « metrics layer » minée depuis l'historique des requêtes des analystes grimpe à 83%.
- Documentation, vues sémantiques écrites à la main et ontologie plafonnent à 44%, et chutent sous 18% sur les questions nécessitant une jointure entre tables (« join blindness »).
- Une même règle métier exprimée en SQL bat la même règle exprimée en anglais (84,1% contre 74,8%), tout l'écart provenant des questions à jointure.
- Les dispositifs construits manuellement (vues sémantiques ~60h, ontologie ~100h) sont à la fois les plus lents, les plus coûteux et les moins précis ; les deux configurations les plus précises sont aussi les deux plus rapides.
- Un meilleur contexte compte plus qu'un meilleur modèle : avec du SQL passé en contexte, un modèle open-weight parti 8 points derrière termine devant un modèle fermé plus avancé.
- La configuration retenue rate 18 questions sur 107 ; combler cet écart relève d'une boucle d'amélioration continue (relire les traces d'erreurs, écrire la règle manquante, re-tester) plutôt que d'ajouter encore de la documentation.

## Analyse approfondie

**Le problème non résolu**
Toutes les entreprises veulent du « self-serve analytics » : que n'importe qui pose une question et obtienne un chiffre fiable. En pratique, la plupart des réponses passent encore par un analyste humain. La solution habituelle consiste à donner à l'agent IA le même contexte qu'un analyste humain : descriptions de tables et de colonnes, documentation, définitions. Or cela ne change presque rien à la précision, et écrire ce contexte à la main ne tient pas à l'échelle.

L'exemple fondateur du benchmark illustre le problème : à la question « quel volume de pipeline commercial une conférence a-t-elle généré ? », l'agent, muni des seules définitions de tables, répond sans hésiter — avec un chiffre 4,4 fois supérieur à la bonne réponse. Il additionne tous les deals de toutes les personnes sur chaque ligne, y compris des deals ouverts avant la conférence et des personnes inscrites mais jamais venues. Trois règles non écrites dans les tables permettraient de corriger le tir : compter chaque compte client une seule fois (quel que soit le nombre de personnes venues), ne compter que les deals ouverts après l'événement, et ne compter que les personnes ayant réellement assisté. Rien de tout cela n'est inscrit dans le schéma des tables : c'est précisément ce qui manque à la plupart des agents analytiques — non pas la capacité à écrire du SQL, mais la connaissance des décisions métier jamais formalisées.

**Méthodologie**
Le benchmark repose sur 107 questions difficiles réellement posées par les équipes internes (tuiles de dashboard, questions de business reviews, demandes adressées à un analyste). Chaque question a une réponse unique scellée, généralement un nombre, un comptage ou une date, obtenue en exécutant le SQL correct sur une copie figée de l'entrepôt de données et en la confrontant au dashboard déjà validé par l'entreprise.

Chaque run utilise le même outil SQL en lecture seule, la même limite d'étapes et les mêmes questions ; seul le contexte présenté à l'agent varie. Un correcteur automatique évalue chaque réponse : les comptages doivent être exacts, les montants corrects à 0,5% près, et un refus de répondre compte comme une erreur.

À deux exceptions près, aucun contexte n'a été écrit par un humain : chaque métrique, requête passée et définition fournie à l'agent provient de systèmes automatiques exploitant ce que l'entrepôt contenait déjà, principalement le journal des requêtes exécutées par les analystes. Les deux exceptions sont les éléments de comparaison : les vues sémantiques, écrites à la main, et l'ontologie, construite par des humains avec l'aide d'un modèle, pour refléter les pratiques actuelles des équipes. Les dashboards, qui contiennent les définitions déjà validées par l'entreprise, ont constitué l'autre source majeure de minage de contexte, en complément du journal de requêtes.

**Retour sur la question de la conférence**
En rejouant la question initiale sur chaque dispositif, les auteurs ont observé lequel des trois règles métier chaque configuration appliquait. Décrire les données a permis d'appliquer une seule des trois règles, et trois façons différentes de décrire les données ont abouti exactement au même chiffre erroné. Les règles qui ont corrigé la réponse — la date de coupure et le filtre de présence — ne sont apparues que dans du SQL déjà écrit par quelqu'un. Ce même schéma se retrouve sur l'ensemble des 107 questions.

**Décrire les données n'a presque rien changé**
- **Documentation** (descriptions de tables et colonnes, README détaillés, filtres et jointures populaires minés dans le journal de requêtes) : 43,9%, soit 12 points au-dessus du schéma brut. Les descriptions textuelles seules atteignaient 39,3% ; les filtres et jointures ont apporté le reste.
- **Vues sémantiques** (40 fichiers écrits à la main) : 38,3%. Chaque vue déclare comment ses tables se joignent, mais pas quand une jointure doit être utilisée — l'agent avait du mal à relier une vue sémantique à une autre.
- **Ontologie** : 33,6%, avec plus de cinq minutes par question. C'était un graphe de connaissances virtuel ; la plupart des questions portant sur des agrégats (« que s'est-il passé »), faire passer ces agrégats par le graphe était lent et n'améliorait pas la précision.
- **Profilage des colonnes** : 34,6%. L'agent devenait beaucoup plus disposé à répondre (les refus tombaient de 33 à 9), mais seulement trois de ces nouvelles réponses étaient correctes — le reste était faux. Les auteurs nomment ce phénomène « confident drift » (dérive confiante).

Aucune de ces approches ne transmet une décision prise par l'entreprise ; elles décrivent seulement ce que sont les données.

**Ce qui a fonctionné : le SQL qui montre la décision**
Un analyste qui a déjà écrit la bonne requête pour la question de la conférence a déjà pris les décisions de compter chaque compte une fois, de couper à la date de l'événement et d'exclure les no-shows. La requête porte ces décisions, comme toute requête du journal qu'un analyste a écrite, exécutée et continue d'utiliser. Le défi est de séparer ce signal du bruit.

Fournir à l'agent les cinq requêtes passées les plus pertinentes a fait passer la précision de 31,8% à 70,1%. Classer les requêtes selon leur fréquence de réutilisation par les analystes (« faire confiance à ce que les gens réutilisent ») atteint 75,7%, pour 1,3 centime par bonne réponse — le dispositif le moins coûteux mesuré.

La « metrics layer » va plus loin : les systèmes minent le journal de requêtes pour en extraire des métriques, fusionnent les doublons, exécutent le SQL de chaque métrique contre l'entrepôt pour le vérifier, puis servent les quelques métriques pertinentes pour chaque question accompagnées de SQL passé validé. Résultat : 83,2%, sans rien casser — toute question réussie avec le schéma brut reste réussie.

**Pourquoi le SQL a fonctionné : les questions difficiles exigent des règles complexes**
L'essentiel de l'écart provient d'un seul type de question : celles qui nécessitent des données issues de plus d'une table. Avec le schéma brut, l'agent répond correctement à 31,8% des questions en moyenne — mais cette moyenne masque deux résultats très différents. Sur les 42 questions résolubles avec une seule table, il obtient 64% de bonnes réponses. Sur les 61 questions nécessitant plusieurs tables, il n'en obtient que 11%, et refuse de répondre à la moitié d'entre elles.

Décrire comment les tables se connectent n'a pas résolu le problème, car la jointure n'était jamais le vrai obstacle : ce sont les règles métier qui manquaient, et sur ces questions, elles sont plus complexes et traversent les tables (compter chaque compte une fois, ne compter que les deals après l'événement, ne compter que les personnes présentes). Vues sémantiques et ontologie, qui détaillent pourtant les jointures, restent toutes deux sous 20% sur ces questions. Cinq façons différentes de décrire les jointures ont été testées ; toutes se situent entre 15% et 18%. En lisant le SQL généré par l'agent, les auteurs constatent qu'il ne contient souvent aucune jointure : l'agent trouve une table large et y répond directement. Ce phénomène est baptisé « join blindness » (aveuglement aux jointures) ; seuls le SQL passé et la metrics layer, qui montrent des jointures qui ont déjà fonctionné, permettent de le dépasser.

**SQL ou anglais ?**
Pour savoir si c'est la connaissance portée par le SQL, ou le SQL lui-même, qui aide, l'équipe a servi chaque métrique de la metrics layer de deux façons : une fois sous forme de nom + SQL, une fois sous forme de nom + prose anglaise portant la même logique, toutes choses égales par ailleurs. Le SQL l'emporte, 84,1% contre 74,8%. Sur les questions à jointure, le SQL obtient 50 bonnes réponses sur 61 contre 40 pour l'anglais ; sur les questions à une seule table, les deux font jeu égal (40 sur 42). Quand la réponse se trouve dans une seule table, une phrase suffit ; quand il faut une jointure, l'agent doit lui-même traduire la phrase en SQL à chaque fois, et chaque traduction est une occasion de perdre une règle.

En décomposant chaque métrique, le même constat apparaît : retirer la description en anglais ne coûte rien, retirer le SQL coûte 8 points. Un test séparé sur 35 questions, portant sur une seule table, confirme ce résultat à l'échelle d'une seule table : le DDL (le SQL ayant créé la table) bat la description du catalogue existant de 20 points, avec deux fois moins de requêtes nécessaires. Les subtilités (« gotchas ») vivent dans le SQL ; les descriptions ne les portent pas.

**Les dispositifs les plus précis sont aussi les plus rapides**
La précision n'est qu'une partie du tableau : un agent utilisé quotidiennement doit aussi être rapide et peu coûteux. Chaque run a mesuré tokens, coût en dollars et temps par question. Les deux dispositifs les plus précis sont aussi les deux plus rapides : 29 et 22 secondes par question. Le classement des requêtes passées produit les bonnes réponses les moins chères, à 1,3 centime. La metrics layer coûte 3,9 centimes par bonne réponse — proche du schéma brut (3,4 centimes) — pour 2,6 fois plus de bonnes réponses.

Les dispositifs qui décrivent les données sont plus lents, l'ontologie étant la plus lente de toutes : plus de cinq minutes par question et 22,6 centimes par bonne réponse, environ six fois le coût de la metrics layer. Décrire les données donne à l'agent plus à lire et aucune requête déjà fonctionnelle, ce qui l'oblige à chercher davantage avant de répondre.

Il existe un coût qu'aucun compteur de tokens ne voit : le temps humain de rédaction du contexte. Personne n'a écrit la metrics layer — elle a été minée automatiquement. Les deux dispositifs construits par des humains, les vues sémantiques (environ 60 heures) et l'ontologie (environ 100 heures), se classent parmi les moins performants.

**Contexte ou intelligence : qu'est-ce qui compte le plus ?**
De nouveaux modèles sortent tous les quelques mois : un modèle plus intelligent rendrait-il tout ce travail de contexte superflu ? Changer de modèle a eu moins d'impact que changer de contexte. Avec le schéma brut, cinq modèles obtiennent entre 31,8% et 42,1%. Avec du SQL passé en contexte, un modèle open-weight passe de 31,8% à 70,1%, et un modèle fermé de référence de 40,2% à 66,4%. Le modèle parti en tête finit derrière.

**Comment atteindre 100%**
La configuration retenue pour la production rate 18 questions sur 107. La plupart des erreurs concernent des règles sur l'appartenance des lignes (une cohorte, une exclusion, une population) — aucune ne provient d'une valeur erronée comme un nom d'étape, car le SQL des métriques porte déjà ces valeurs correctement. 46% des erreurs restantes nécessitaient une définition que personne n'avait jamais écrite, et que seul un responsable métier (« owner ») peut trancher.

Le dernier effort vers 100% relève d'une boucle itérative plutôt que de documents supplémentaires : relire la trace de chaque erreur, repérer l'étape où l'agent a improvisé, et la classer en trois catégories. Une seule correction peut résoudre plusieurs erreurs à la fois : quatre erreurs du benchmark, toutes à moins de 1% de la bonne réponse, provenaient d'une même règle manquante excluant les contacts internes ; l'écrire une fois a corrigé les quatre réponses. Il suffit ensuite de relancer et d'arrêter quand le score cesse de progresser.

**Ce qui a été appris**

*Sur la construction du benchmark :*
- Les réponses peuvent fuiter dans le contexte : au début, l'agent retrouvait parfois directement la réponse dans du SQL écrit par l'équipe pour constituer les clés de réponse. En le retirant, un dispositif a chuté de 64,5% à 53,3%.
- Il faut figer l'entrepôt de données : sur des données vivantes, la bonne réponse change chaque jour ; chaque run interroge donc la même copie en lecture seule.
- Il faut évaluer la valeur, pas le texte : le correcteur compare chaque réponse à la clé scellée — comptages exacts, montants à 0,5% près, une fraction équivalant à son pourcentage (0,67 et 67% comptent comme la même réponse).
- Le meilleur résultat parmi plusieurs runs peut être trompeur : 105 questions sur 107 ont été résolues correctement dans au moins un run, mais le meilleur run unique n'en a résolu que 90. Les auteurs ne retiennent qu'un seul run et considèrent les écarts inférieurs à environ 7 points comme du bruit — un même dispositif rejoué a varié de six questions.

*Sur la construction de l'agent (sept règles, dans l'ordre d'application conseillé) :*
1. Commencer par un seul domaine métier, suffisamment restreint pour être traité entièrement et dont les questions ouvertes ont un responsable capable de les trancher.
2. Construire le jeu de réponses scellées (« golden set ») avant tout contexte, car sans lui on ne peut distinguer une amélioration réelle d'un coup de chance.
3. Corriger le contexte avant de changer de modèle, car changer de modèle a eu un impact bien moindre que l'ajout de contexte.
4. Inscrire chaque règle métier dans le SQL d'une métrique : les requêtes déjà exécutées par les analystes portent ces règles, alors qu'une phrase laisse à l'agent la charge de les traduire.
5. Régler les conflits de définitions avant que l'agent ne les voie, en appliquant la provenance d'abord, puis le responsable métier en dernier recours : la définition la plus récemment et la plus largement utilisée par les analystes, et conforme à l'entrepôt, l'emporte généralement ; une définition isolée dans un tableur, sans historique de requêtes, doit être tranchée par son responsable. Ne jamais laisser l'agent choisir lui-même.
6. Lire les traces brutes de chaque erreur et réinjecter les usages réels, car le résumé masque l'étape où l'agent a improvisé, et un contexte laissé sans entretien devient obsolète en un trimestre.
7. Rendre l'agent fiable sur « ce qui s'est passé » avant de lui demander « pourquoi » : une question comme « quel était le pipeline le trimestre dernier ? » ne nécessite que des métriques, tandis que « pourquoi a-t-il baissé ? » nécessite un modèle du fonctionnement de l'entreprise construit par-dessus — à ne bâtir qu'une fois les chiffres fiabilisés.

L'article se conclut par la promotion d'un sommet en ligne (Context in Practice Summit, jeudi 3 décembre, 11h-13h20 ET) où plusieurs intervenants (dont Zach Michel, ainsi que des équipes d'AD Ports Group, d'Alberta Health Services et d'Elastic) doivent partager des retours d'expérience sur la construction d'agents analytiques en production.

## Pourquoi ça compte
Ce travail apporte une preuve empirique rare et chiffrée que l'« ingénierie de contexte » (context engineering) — en particulier la réutilisation de requêtes SQL validées et vérifiées contre l'entrepôt — prime sur la simple documentation des données ou le choix du modèle pour fiabiliser les agents text-to-SQL en production, ce qui en fait une référence méthodologique directe pour toute équipe data/IA qui envisage de déployer du self-serve analytics.
