---
title: "DuckDB Goes Distributed: Meet DuckDB Scales"
date: 2026-12-21
url: "https://open.substack.com/pub/dataengineeringcentral/p/duckdb-goes-distributed-meet-duckdb"
keywords: ["DuckDB", "calcul distribué", "AWS Athena", "Apache Spark", "Apache Arrow", "lakehouse"]
theme: "Data"
tone: "opinion"
used_in: ["2026-12-21"]
---

## Résumé
L'auteur commente l'annonce de DuckDB Scales, une version distribuée de DuckDB en preview dans AWS Athena, développée par DuckDB Labs (racheté par AWS). Il s'agit d'une couche d'orchestration et d'exécution qui fait coopérer plusieurs instances DuckDB mononœud sur une même requête. Pour l'auteur, l'intérêt tient moins à l'architecture qu'à l'écosystème : l'extension Athena pour DuckDB, l'intégration d'Apache Arrow et la facilité d'usage de DuckDB arrivent dans le calcul distribué, face à Spark, Trino, Databricks et Snowflake. Il tempère l'enthousiasme : le produit est en preview, pas encore open source, et toutes les fonctionnalités ne sont pas disponibles.

## Points clés
- DuckDB Scales est une couche d'orchestration et d'exécution distribuée au-dessus du moteur DuckDB mononœud. Elle ne réinvente pas DuckDB comme base distribuée : plusieurs instances indépendantes coopèrent sur une requête.
- Le produit est en preview dans Athena. DuckDB Labs, racheté par AWS, aurait commencé à le développer avant le rachat et prévoit de l'ouvrir en open source.
- La motivation avancée est que certains jeux de données dépassent 1 pétaoctet. Les requêtes de la « longue traîne » (99ᵉ percentile), qui touchent de gros volumes, génèrent souvent le plus de valeur.
- Pour l'auteur, l'atout principal est l'écosystème : intégration au concept de workgroup d'Athena sans cluster à provisionner, extension Athena pour DuckDB local, résultats renvoyés en Apache Arrow, driver ADBC existant pour Athena.
- L'auteur reste réaliste : preview, pas encore open source, support partiel des fonctionnalités DuckDB. Il pense que l'enthousiasme retombera dans quelques semaines.

## Analyse approfondie
Bon, on le voyait tous venir, mais personne ne l'a vu venir. Je me suis souvent demandé quand le « tueur d'Apache Spark » finirait par surgir dans la ruelle, guettant au coin du mur, cherchant où planter sa hachette. Je ne suis pas sûr que j'aurais deviné que ce serait DuckDB. Ce n'est peut-être pas si dramatique pour les amoureux de Spark parmi nous, mais difficile de ne pas s'asseoir et de ne pas prendre note.

*Pour être honnête, j'avais à peine remarqué que AWS re:Invent avait lieu. J'étais trop occupé à être en colère qu'Amazon me demande de laisser un pourboire à ses livreurs, parce qu'ils gagneraient trop d'argent pour se soucier de payer leurs employés correctement. Ils ont aussi discrètement décidé de licencier un tas de gens pendant re:Invent.*

Mais je m'égare… DuckDB.

Ou plutôt DuckDB Scales. Annoncée récemment, cette nouvelle version distribuée de DuckDB est en preview et tourne actuellement dans Athena. DuckDB est enfin devenu distribué au sens plein du terme. Apparemment, selon DuckDB Labs (racheté par AWS), ils y travaillaient avant le rachat par AWS, et ils ont bien l'intention de mettre cette nouvelle technologie en open source.

### DuckDB Scales entre en scène côté cour.

Alors, que sait-on, ou que peut-on dire, de ce nouveau DuckDB sous stéroïdes ?

Eh bien, il est clair que DuckDB a accaparé le marché des charges analytiques sur un seul nœud/une seule machine. Avec sa capacité de spill-to-disk, DuckDB sait depuis longtemps traiter de gros jeux de données sans problème. Mais nous vivons dans un monde où les volumes et la vélocité des données augmentent… et DuckDB, et désormais AWS par extension, avait besoin d'une réponse aux Databricks et Snowflake de ce monde.

Jusqu'ici, ils ont été très clairs sur le fait que la plupart des gens n'ont pas besoin d'un système distribué coûteux pour leurs jeux de données. Beaucoup ont grandi à une époque où l'on avait deux choix : Spark ou Pandas. Des outils comme DuckDB se sont glissés au milieu de cette liste et ont même cannibalisé certaines charges Spark qui n'avaient pas lieu d'être là.

Mais tous ces clusters Spark brillants et scintillants ont dû s'infiltrer dans les rêves (ou les cauchemars) de l'équipe DuckDB. Et elle a répondu.

« … il n'est pas toujours pratique de confiner les requêtes à la capacité d'une seule machine. Les organisations mondiales et les grandes expériences scientifiques ont souvent des jeux de données de plus de 1 pétaoctet. Et si seule une petite fraction des requêtes touche réellement de grandes portions de ces données, ces requêtes du 99ᵉ percentile, situées dans la « longue traîne » de la distribution des requêtes, génèrent souvent le plus de valeur. » — DuckDB Labs

Nous voici donc dans un nouveau monde : DuckDB arrive sur le cluster. Je ne suis pas sûr qu'à ce stade quelqu'un s'intéresse au fonctionnement interne de l'architecture de DuckDB Scales ; vous pouvez en lire une bonne part sur le site de DuckDB Labs si cela vous intéresse.

**DuckDB Scales est essentiellement une couche d'orchestration et d'exécution distribuée construite au-dessus du moteur DuckDB mononœud existant.** Plutôt que de réinventer DuckDB comme une base de données distribuée, elle permet à plusieurs instances DuckDB indépendantes de coopérer sur une seule requête. L'architecture comporte des choix de conception particulièrement intéressants, notamment autour du stockage objet, du distributed shuffle, de la tolérance aux pannes et de la speculative execution.

L'un des aspects les plus enthousiasmants de DuckDB Scales n'est probablement pas l'architecture sous-jacente elle-même ; je suis sûr qu'on aura droit à plein de matière pour LinkedIn vantant ses mérites. **Le mieux dans tout cela, c'est que nous avons la chance de vivre et de travailler dans un environnement où des changements fondamentaux sont en train de se produire dans le traitement des données.**

Les temps changent sous nos yeux.

Nous avons vécu bien trop longtemps dans un monde où nous avions peu d'options fiables pour les données à grande échelle. L'arrivée de DuckDB mononœud était déjà en soi un game changer qui s'attaquait à la racine de nombreux problèmes de données :

- fiabilité
- vitesse
- larges intégrations
- support de première classe pour tous les types de données
- facilité d'utilisation

Maintenant, ces mêmes qualités que DuckDB a conquises arrivent dans le calcul distribué. Comment ne pas être certain que le cluster tel que nous le connaissons a commencé à subir des changements fondamentaux ? Lisez le récent post de Matt Martin sur son test rapide de DuckDB avec AWS Athena… effectivement, c'est rapide. Bien sûr que oui.

Le fait qu'AWS soutienne DuckDB et que DuckDB Scales existe désormais est le signe qu'un nouveau calcul distribué est livré aux masses. Beaucoup de gens utilisent Athena ; avec DuckDB Scales, ne passez pas à côté de la raison pour laquelle c'est un gros enjeu pour le calcul.

### Tout est dans l'écosystème, mon vieux.

Oui, le fait que DuckDB Scales existe change la donne pour les environnements de calcul distribué. Cela ajoute un outil de plus, éprouvé et digne de confiance, à la ceinture des bâtisseurs de données. DuckDB est bien connu et personne ne remettrait en question la migration de charges vers lui sur AWS. On sait que ce sera rapide et peu cher. Mais, comme pour la plupart des technologies nouvelles et excitantes… il ne s'agit pas seulement de « ça ira plus vite » et « ça coûtera moins cher » … il s'agit de l'écosystème plus large que DuckDB a déjà conquis !

Par exemple…

- Connectez-vous depuis un client DuckDB, exécutez des requêtes sur Athena et joignez-les avec vos données locales, grâce à l'extension Athena pour DuckDB.

La clé ici, ce sont les intégrations et les écosystèmes. Tout le monde utilise AWS. N'importe qui peut utiliser DuckDB. DuckDB a bâti un écosystème d'intégrations plus large qui est sans égal. DuckDB Scales, marié à AWS et à Athena, apporte maintenant TOUS ces bénéfices aux données de toute taille et de toute échelle.

Certes, AWS a intégré DuckDB dans l'abstraction de workgroup existante d'Athena, et vous n'avez pas besoin de provisionner ni de gérer un cluster DuckDB séparé. Oui, c'est plutôt cool. Vous savez ce qui est cool aussi ??

La facilité avec laquelle on peut travailler avec les données et l'écosystème de données au sens large dans DuckDB… devient soudain disponible dans un environnement de calcul distribué… connectez-vous à votre énorme !@#$ lakehouse et lâchez-vous ! C'est ça le game changer pour moi : ce n'est pas que DuckDB Scales puisse avaler plusieurs centaines de téraoctets et des pétaoctets de données (bien sûr, c'est dingue) ; c'est que **le DuckDB que je connais, que j'aime et que j'utilise en production parce qu'il peut tout faire et PARLER à tout** … peut désormais prétendre se placer dans la même catégorie que Trino ou Apache Spark.

### Bon, soyons réalistes.

Bien sûr, comme pour toute annonce grandiose, il faut aussi rester réaliste. On veut monter dans le train, saluer ce que l'avenir réserve et dire que « ça change tout ». C'est vrai que cela change beaucoup d'hypothèses, et une fois DuckDB Scales en open source… Dieu sait ce qui se passera ensuite. Mais il ne faut pas supposer que tout cela est disponible aujourd'hui. Ce n'est pas le cas.

*DuckDB Scales est en preview dans Athena, n'a pas encore été mis en open source, et ce que nous voudrions faire n'est probablement que partiellement disponible.*

Bien sûr, il faudra du temps pour que TOUT ce qui touche à DuckDB soit supporté dans DuckDB Scales et Athena, ce n'est pas une surprise. Je suis sûr qu'ils y travaillent dur et continueront à livrer le support du traitement distribué aussi vite que possible.

Cela n'empêche pas qu'il y ait déjà de quoi s'amuser et explorer !

L'extension Athena pour DuckDB local est peut-être la fonctionnalité la plus séduisante et la plus dangereuse pour les data engineers ! *Quelqu'un est sur le point de dépenser de l'argent et d'avoir des ennuis !!!!*

Franchement, c'est super cool ! La puissance des résultats locaux et de DuckDB combinée à Athena et DuckDB Scales. Qui sait quand il décidera d'utiliser DuckDB Scales plutôt qu'un seul nœud, mais peu importe, encore une fois c'est la puissance de ce qui se passe ! Le plaisir de DuckDB avec la puissance d'Athena exécutant DuckDB à grande échelle !

Vous savez ce qui est aussi vraiment cool ? Le fait qu'Apache Arrow fasse partie de cette intégration, c'est génial !

« Lorsqu'une requête référence des tables attachées depuis Athena, elle s'exécute sur Athena et les résultats sont renvoyés en streaming vers votre session locale au format Apache Arrow, où vous pouvez les joindre avec des fichiers locaux. » — documentation AWS

Savez-vous à quel point les Apache Arrow Record Batches sont puissants, et quelles intégrations offre le fait de se renvoyer ces enregistrements en streaming ? Tous les outils qui comptent aujourd'hui savent consommer des résultats Apache Arrow.

Et les drivers ADBC et les autres travaux de l'équipe Columnar sont incroyables et puissants. Il existe déjà un driver ADBC pour Athena, ce qui rend les choses encore plus intéressantes : l'étendue de l'interopérabilité et des intégrations qui existent déjà aujourd'hui, maintenant qu'Athena supporte DuckDB et dispose de DuckDB Scales, est presque vertigineuse. Les possibilités sont infinies.

Au fait, si vous voulez me voir interviewer le créateur d'Apache Arrow, découvrir sa puissance et ce qu'il signifie pour l'avenir, regardez le podcast ci-dessous !

### L'avenir est passionnant !

Quel plaisir d'être en vie quand on risque d'être viré d'un instant à l'autre, ou de se voir dire de migrer toutes ses charges Snowflake vers Athena avec DuckDB en une journée en utilisant Claude ! hahahah ! Wow, je suis sûr que l'excitation autour de DuckDB Scales va durer quelques semaines avant de retomber avec le temps.

*Mais nous y voilà.*

DuckDB a grandi et a rejoint les grands systèmes distribués ; il faudra attendre qu'il passe en open source. Je suppose qu'une fois que ce sera fait, il y aura une ruée d'agents dans de nombreuses organisations pour intégrer le DuckDB Scales open source dans leurs propres produits. Ça devrait être amusant à regarder !

Dites-moi ce que vous en pensez dans les commentaires !

Quand vous intégrez un post de @Matt Martin publié CE MATIN, cela en fait immédiatement le premier et le meilleur article sur le sujet.

Au fait, je n'avais aucune idée qu'AWS avait publié sa propre extension Athena pour DuckDB. Cela rend le développement local encore plus facile qu'avant. Merci !

## Pourquoi ça compte
L'arrivée d'un DuckDB distribué, adossé à AWS et à Athena, pourrait redistribuer les cartes entre Spark, Trino et les entrepôts cloud, en apportant l'écosystème et la simplicité de DuckDB aux données à l'échelle du pétaoctet. À suivre de près : le passage en open source et la maturité réelle de la preview, qui conditionneront son adoption.
