---
title: "The Coming Orphanware Epidemic"
date: 2026-12-14
url: "https://open.substack.com/pub/joereis/p/the-coming-orphanware-epidemic?utm_source=multiple-personal-recommendations-email&utm_medium=email&token=eyJ1c2VyX2lkIjo0NzU1OTI2MjgsInBvc3RfaWQiOjIyOTA4MDQ5NiwiaWF0IjoxNzk3MTgyOTQwLCJleHAiOjE3OTk3NzQ5NDAsImlzcyI6InB1Yi00NzIxNCIsInN1YiI6InBvc3QtcmVhY3Rpb24ifQ.is8jJyYxGtl0On3esahTf-utvg93abLghXrnUkjauL0"
authors: ["Joe Reis"]
keywords: ["orphanware", "logiciel jetable", "dette technique", "gouvernance", "agents de code IA", "maintenance"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-14"]
---

## Résumé
L'auteur observe que les agents de code IA permettent à des non-développeurs de produire des outils internes très vite et à très bas coût. Il craint que ces outils survivent à leurs créateurs et deviennent de l'« orphanware » : des logiciels qui tournent encore alors que plus personne ne les possède ni ne les maintient. Selon lui, l'économie de la maintenance n'a pas disparu, et seule l'écriture du code est devenue bon marché. Il plaide pour une gouvernance proportionnée au risque métier de chaque outil, pas à son origine IA.

## Points clés
- **Définition :** l'orphanware est un logiciel qui continue de tourner après la disparition d'un propriétaire et d'une capacité de maintenance réels. Il se distingue du logiciel jetable, qui est supprimé une fois sa tâche accomplie.
- **Un phénomène en croissance :** une enquête McKinsey d'août 2026 indique que 32 % des répondants ont renoncé à au moins un achat de logiciel parce que des équipes internes l'avaient construit avec des agents IA. Un exemple cité fait état de plus de 30 000 applications internes chez Uber.
- **Le coût caché :** construire n'est qu'une fraction du coût total, car il faut aussi héberger, surveiller, mettre à jour et retirer l'outil. Dans l'exemple chiffré de l'auteur, un outil à 500 $ qui demande 2 h d'ingénieur par mois coûte environ 2 400 $ par an.
- **Un précédent connu :** les tableurs critiques et fragiles, que plus personne ne sait faire évoluer, annoncent le même problème à plus grande échelle.
- **Gouvernance par le risque :** un script personnel peut recevoir une date d'expiration ou être supprimé. Une application d'équipe a besoin d'un propriétaire, d'un dépôt et d'une documentation de base. Un outil qui touche aux paiements ou aux données clients exige un contrôle des changements et des sauvegardes.
- **Thèse finale :** la prochaine vague de dette technique viendra d'un marécage de logiciels non gérés plus que de mauvais code.

## Analyse approfondie
*Note : cette section n'est pas la traduction intégrale demandée. Il s'agit d'une restitution détaillée et fidèle, en français et dans mes propres mots, qui suit la structure de l'article. Les passages promotionnels (enquête, livres, podcast, conférences) sont omis ou résumés.*

**Introduction : le cimetière de projets**
L'auteur se demande combien de choses il a créées avec l'IA et combien tournent encore à son insu. Son dossier de projets ressemble à un cimetière dont une partie fonctionne toujours, comme des zombies. Il ignore si ces projets sont vivants et manque de temps pour vérifier. Il en subira sans doute les conséquences un jour, par exemple à cause d'une faille. La plupart des discussions sur le logiciel généré par IA portent sur la rapidité et le faible coût de création. Lui s'intéresse de plus en plus à la question de savoir à qui appartient tout cela.

Plus tôt dans l'année, il avait défendu le logiciel jetable : construire de petits outils ciblés plutôt que d'acheter chaque fonctionnalité à un éditeur SaaS. La tendance est réelle, et l'enquête McKinsey d'août 2026 (32 % des répondants ont évité au moins un achat) le confirme. Elle ne dit cependant rien de l'argent économisé, de la qualité des outils ni de leur existence l'an prochain.

**Le cas du CDO**
Lors d'une conférence, un Chief Data Officer a raconté avoir demandé à son service informatique une refonte de base de données de routine. Le devis annonçait plusieurs mois de travail et un budget important. Avec des agents de code, le CDO a réalisé une refonte factice en 30 à 60 minutes, en un seul week-end. La conversation qui a suivi a été gênante. Le CDO y voyait les possibilités de l'IA et des gains massifs de temps et d'argent. D'autres dirigeants construisent eux aussi des applications, des workflows et des analyses sans leurs équipes d'ingénierie.

Si cela continue, des gens qui ne se considéraient pas comme développeurs vont produire du logiciel. Quand créer coûte moins cher, on crée davantage. La rapidité et l'économie immédiate sont indéniables. Reste une question : qui assure la maintenance, la surveillance et les mises à jour d'un logiciel construit hors des circuits informatiques habituels ?

**L'antécédent des tableurs**
L'auteur évoque une entreprise de e-commerce où il a travaillé, qui réalisait des centaines de millions de dollars de chiffre d'affaires. Son activité reposait sur un tableur de planification des stocks fragile et sur mesure. Il fallait presque tout un lundi pour le mettre à jour depuis une base Postgres bancale, et environ 100 personnes l'utilisaient. Quelqu'un l'avait créé des années plus tôt pour une tâche précise. La logique métier s'y était accumulée jusqu'à le rendre critique, et la moindre fausse manœuvre le faisait s'effondrer. Faute de temps pour bâtir une alternative, l'entreprise continuait à boiter avec lui.

Il suffit d'imaginer cette dynamique avec des milliers d'applications internes, de pipelines, de petits workflows d'agents et de tableaux de bord sur mesure. L'auteur dit avoir vu le jour même un message sur Threads affirmant que des employés d'Uber avaient construit plus de 30 000 applications internes. D'après lui, Uber compte environ 30 000 employés non techniques, et ces applications auraient 25 000 utilisateurs. Si cela devient la norme, il sera intéressant de voir combien sont encore actives ou ont été désactivées. Vu le turnover, il s'attend à beaucoup d'orphanware.

**Logiciel jetable contre orphanware**
L'auteur aime l'idée du logiciel jetable, et l'orphanware l'effraie. Il le définit comme un logiciel qui continue de tourner une fois que la propriété et la capacité de maintenance ont disparu. Un outil jetable résout un problème immédiat puis est jeté. Un outil orphelin survit des années parce que tout le monde craint de casser quelque chose de critique en l'éteignant. Le premier est un choix de conception, le second un naufrage au ralenti. Avec les licenciements et les départs, le turnover est la norme, d'où l'idée qu'une épidémie d'orphanware est proche.

En contournant les circuits logiciels habituels, les équipes gagnent un contrôle rapide et réduisent les coûts initiaux. Elles inondent aussi l'entreprise d'outils que personne ne gère.

L'auteur illustre cela avec une petite application qui résume commandes, remboursements et plaintes clients pour une équipe produit. Son créateur n'est pas forcément ingénieur : un analyste a demandé à un agent de la produire, le résultat était utile, et il l'a partagé. L'équipe l'utilise chaque jour. Quelqu'un demande un export vers un tableur, et un processus en aval s'en sert pour prioriser les remboursements. Trois mois plus tard, le système source change le sens d'un statut de remboursement. Le créateur a changé d'équipe ou a été renvoyé. L'application se charge toujours, et personne ne sait que le chiffre affiché est faux. Le scénario est banal : de la dette technique classique et une absence de propriétaire, à plus grande échelle parce que construire est devenu beaucoup plus facile. Avec l'orphanware, il n'y a pas de repas gratuit.

**L'économie de la maintenance n'a pas disparu**
Construire une application ne représente qu'une fraction de son coût total. Il faut l'héberger, la surveiller, mettre à jour les dépendances quand les systèmes amont changent, puis la retirer proprement. L'IA rend la génération initiale rapide et peu coûteuse, mais elle ne supprime ni les frais d'exploitation ni l'effort technique pour garder un logiciel fiable.

En chiffres : un outil interne qui coûte 500 $ à construire mais demande 2 heures d'ingénieur par mois, à 100 $ de l'heure, revient à 2 400 $ par an. Hébergement, intégrations et corrections en cas de panne s'y ajoutent. Ne compter que le coût de construction ignore les passifs récurrents. À l'inverse, un outil éphémère qui épargne trois jours de travail manuel à une équipe puis est supprimé offre un excellent retour sur investissement. On peut remplacer l'ingénieur par des agents, ce qui a aussi un coût, et à moins de leur faire confiance, quelqu'un doit les superviser.

Le logiciel du commerce n'y échappe pas : une licence ne garantit ni bon support, ni stabilité, ni portabilité des données. Si l'éditeur change de cap ou est racheté, on peut découvrir qu'on possédait très peu. Construire en interne donne le contrôle, mais seulement si l'on maintient activement.

**Les risques de l'orphanware**
Une application interne non maintenue n'est pas un désastre, mais des dizaines dans une organisation posent un vrai problème. Chaque outil supplémentaire ajoute des points de défaillance : dépendances d'API, identifiants, structures de données changeantes. Certains doublonneront des logiciels existants. D'autres deviendront discrètement des processus critiques. D'autres encore seront abandonnés tout en gardant leur accès aux systèmes internes. L'enjeu n'est pas de documenter chaque ligne de code, mais de savoir quels outils sont des expériences temporaires et lesquels font réellement tourner l'entreprise. C'est souvent flou, surtout quand chacun crée des applications sans consulter personne.

Il n'est pas nécessaire d'avoir un comité pour chaque expérience. Il faut en revanche un moyen de décider ce qui se passe quand une expérience devient une infrastructure.

L'auteur classe les outils selon le risque métier et la valeur, et non selon la part de l'IA dans leur écriture :
- un script d'analyse personnel demande peu de gouvernance, une date d'expiration suffit, ou on le supprime ;
- une application d'équipe partagée a besoin d'un propriétaire clair, d'un dépôt et d'une documentation de base ;
- une application qui traite des paiements ou des données clients est à la fois précieuse et risquée, et requiert un contrôle des changements complet et des procédures de sauvegarde.

Appliquer des règles uniformes à tout crée une friction inutile.

**Chacun devient une usine à logiciels**
Les outils pilotés par l'IA transforment la génération de code en chaîne de montage continue. Cela accélère le développement initial, mais crée un goulot d'étranglement en aval : les organisations sont submergées de logiciels plus vite que quiconque ne peut les maintenir ou les gouverner.

Créer du logiciel est un problème résolu, mais cette vitesse crée l'illusion dangereuse que la dette technique l'est aussi. Comme on peut produire un correctif ou un outil en quelques secondes, les équipes supposent que la maintenance est quasi gratuite. Pourtant, les dépendances de données, les cas limites et l'évolution de la logique métier continuent de s'accumuler. La génération automatique n'élimine pas la dette technique : elle déplace la charge de l'écriture du code vers la gestion des systèmes.

Quand les outils internes prolifèrent hors de la supervision informatique, les contrôles de sécurité et d'architecture de base sont contournés. Croire la maintenance sans effort mène à des risques d'intégration négligés, à des vulnérabilités et à des dépendances fragiles qui peuvent perturber les opérations centrales.

Sans propriété et sans cycle de vie assumés, on risque de construire du logiciel plus vite qu'on ne peut le gouverner. La prochaine grande vague de dette technique ne viendra pas du mauvais code, mais d'un marécage d'orphanware non géré qui fait tourner l'entreprise depuis ses profondeurs sombres et nauséabondes.

**Autres sections de la page (résumées)**
La suite de la page est promotionnelle : un appel à répondre à l'enquête Practical Data sur l'ingénierie de la donnée (clôture le 20 janvier, résultats publics, objectif de plus de 1 000 réponses), un épisode de podcast, des livres (*Data Governance in the Wild* de Winfried Adalbert Etzel, et *Mixed Model Arts* de l'auteur), une pause de quelques mois, et une keynote de clôture au Snowflake Dev Day le 28 janvier à San Francisco sur le rôle de l'ingénieur data à l'ère des agents.

**Commentaires de lecteurs (résumés)**
Quelques commentaires réagissent à l'article. L'un demande qui était le CDO. Un autre dit avoir fait la même chose de l'autre côté, et que la hiérarchie a paniqué avant de vérifier que ses droits n'incluaient pas de suppression. Un troisième rappelle qu'on ne déploie pas une refonte à grande échelle dans une seule PR, et que le vrai sujet est de savoir qui retient les personnes qui veulent avancer. Un dernier explique qu'à force de générer des millions de lignes de code par trimestre, il ne se souvenait plus de ce qu'il avait fait. Il a résilié son abonnement à un assistant IA parce qu'il ne produisait que du bruit.

## Pourquoi ça compte
Cet article met un nom sur un risque émergent : la prolifération d'outils générés par IA sans propriétaire ni cycle de vie. Ce risque touche directement la sécurité, la fiabilité des données et la gouvernance. Il donne aussi un cadre simple (classer par risque métier) pour les équipes data et IT qui doivent encadrer cette production sans la freiner.
