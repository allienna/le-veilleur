---
title: "Blood’s everything-included standard library, tested"
date: 2027-01-02
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fnews.sulat.com%2F2027%2F01%2F01%2Fblood-standard-library%2F%3Futm_source=tldrai/1/010001a2d19efb2c-a2bc33a0-2077-4cc9-b62a-4daba3c43f6e-000000/TuwhMljWH2JRDKpECTpGw2upu9yKKa0o8EySWzacyZM=452"
canonical_url: "https://news.sulat.com/2027/01/01/blood-standard-library/"
keywords: ["Blood", "bibliothèque standard", "gestion des dépendances", "rétrocompatibilité", "agents de code", "chaîne d'approvisionnement logicielle"]
theme: "Software"
tone: "research"
used_in: ["2027-01-02"]
---

## Résumé
Blood, jeune langage d'Anomaly créé par Kit Langton, veut livrer avec son compilateur presque toutes les bibliothèques dont un développeur a besoin, pour en finir avec le code qui se périme et les conflits de versions. Un essai sur la version 0.0.28 montre qu'un agent peut produire avec ce seul outillage un petit jeu multijoueur, ses sons, son serveur, son site et sa bande-annonce, au prix de quelques contournements. En revanche, sur 91 projets communautaires qui compilaient avec les toutes premières versions, seuls 34 passent encore la vérification sans modification. Les conflits entre bibliothèques disparaissent pour les paquets maison, pas pour les paquets externes.

## Points clés
- Les paquets officiels ne se choisissent pas par version : chacun suit celle du compilateur, et tout se met à jour d'un bloc.
- Codex (GPT-6.3 Astra) a livré le jeu en un peu plus de neuf minutes, avec pour manques principaux l'écriture vidéo courante, le test en navigateur et l'accès direct aux fonctions du navigateur.
- Après passage en 0.0.28, 23 projets sur 32 limités au cœur `std` compilent encore, contre 11 sur 59 parmi ceux qui utilisent aussi les autres paquets officiels.
- L'outil de migration `blood rewrite` a modifié neuf projets en échec, sans qu'aucun ne passe grâce à ses seules retouches.
- Le projet se dit en « early pre-alpha », ne promet aucune rétrocompatibilité avant la 1.0 et signale que sa cryptographie n'est pas auditée.

## Analyse approfondie

### La mise à jour atomique aligne les bibliothèques, pas le code des utilisateurs
Le principe de Blood tient en une règle. Un cœur, `std`, est toujours présent, et des paquets officiels (web, audio, images, bases de données, PDF) vivent dans le même dépôt. On les ajoute par leur nom, et l'outil prend la copie qui correspond au compilateur. Comme la même équipe maintient l'ensemble, une montée de version garantit que ces briques restent cohérentes entre elles.

Le « bit rot » désigne un code qui cesse de fonctionner sans avoir été touché, parce que le langage ou une bibliothèque a bougé sous lui. Pour le mesurer, l'auteur du test a pris 102 projets publics, les a ramenés à leur état des premiers jours (versions 0.0.19 à 0.0.22), a retenu les 91 qui passaient alors le contrôle du compilateur, puis l'a relancé en 0.0.28. Le résultat inverse l'intuition : les projets qui profitent le plus du « tout inclus » sont ceux qui cassent le plus, avec environ 19 % de réussite contre 72 % pour ceux qui se limitent au cœur.

Cet écart ne prouve pas à lui seul que les paquets officiels sont plus instables. Les projets qui les utilisent sont peut-être aussi plus gros ou plus ambitieux, donc plus exposés, et le test ne les départage pas. Une partie des échecs vient aussi d'un choix de sécurité : les paquets doivent demander l'accès aux fichiers ou au réseau. La version 0.0.27 a changé l'écriture de ces permissions, et cette seule correction sauve quatre projets. Huit autres bloquent parce que le paquet SQLite réclame désormais l'accès à l'aléatoire, que Blood refuse d'accorder à la place de l'utilisateur.

La mesure reste un simple contrôle de compilation : les tests des projets n'ont pas été exécutés, et le taux de projets réellement fonctionnels est au mieux égal à celui observé. Elle porte aussi sur un langage passé de 0.0.19 à 0.0.28 en moins de huit jours, ce qui en fait un instantané d'une phase très agitée. Le 1er janvier, [un plaidoyer contre la rétrocompatibilité](https://allienne.fr/le-veilleur/fiches/2027-01-01-break-or-die/) faisait de cette liberté de casser l'atout de Blood, les utilisateurs devant s'adapter avec l'IA et l'automatisation. L'essai chiffre la facture et montre que l'outil de migration automatique ne la règle pas encore. Il ne dit pas en revanche ce qu'un agent de code aurait réussi à réparer, même si certains messages d'erreur, qui indiquent le nouvel emplacement d'un type et la commande à lancer, s'y prêtent bien.

### Le losange de dépendances s'arrête à la frontière du dépôt officiel
Le conflit « en losange » survient quand deux bibliothèques d'une application exigent chacune une version différente d'une troisième. L'essai l'a reproduit avec quatre petits paquets. Avec le paquet officiel `csv` comme base commune, le problème n'existe pas, puisqu'une seule version est possible. Avec une petite bibliothèque externe en deux versions incompatibles, Blood refuse de construire : l'erreur arrive tôt, mais l'une des bibliothèques doit changer.

Les écosystèmes établis ont fait d'autres compromis. npm installe les deux copies, Cargo compile les deux au risque d'erreurs à leur point de rencontre, Go impose des noms distincts aux versions incompatibles. Le modèle le plus proche est la règle interne de Google, qui ne garde qu'une copie de chaque bibliothèque externe. La promesse de Blood vaut donc en proportion de ce qui entre dans son dépôt, ce qui explique l'ambition de tout y mettre. Langton n'interdit pas les paquets externes, mais préfère un seul bon lecteur JSON à quatre concurrents.

Cette concentration a une conséquence que le texte effleure : le correctif d'un bogue du paquet audio n'arrive qu'avec la version suivante de Blood, accompagné de tous ses autres changements. On peut en déduire qu'un correctif de sécurité urgent obligerait à absorber en même temps les ruptures d'interface, sauf rétroportage, dont il n'est pas question. En contrepartie, moins de paquets d'inconnus signifie moins de portes d'entrée pour du code malveillant.

### Les agents écrivent la bibliothèque, mais l'entretien reste dû
Langton avance que l'argument historique contre les grosses bibliothèques ne tient plus, les agents pouvant en écrire les parties ennuyeuses. Les précédents cités invitent à la prudence. Python a retiré 19 modules devenus des « piles mortes » dans sa version 3.13, faute de moyens pour les entretenir. Go ajoute rarement, car il s'engage à ne pas casser ce qui est entré. Blood échappe aujourd'hui à cette tension parce qu'il ne promet rien. Une version 1.0 stable la ferait réapparaître sur une surface bien plus large. Que des agents réduisent le coût de maintenance autant que celui d'écriture reste une affirmation, que rien ici ne démontre.

L'essai du jeu prouve surtout l'étendue du catalogue. Les sons et la bande-annonce de 240 images se reconstruisent à l'octet près, et une partie de 24 tours aboutit au même plateau dans deux navigateurs. Mais Codex a dû écrire son propre encodeur AVI (14 Mo pour 12 secondes), tester avec un script Python et garder HTML, CSS et JavaScript côté navigateur. Il s'agit d'une seule réalisation, petite et sans exploitation dans la durée. L'auteur déclare être ambassadeur d'OpenAI, éditeur de Codex, ainsi que de Firecrawl et de Devin.

Sa conclusion est proportionnée : Blood convient à un projet de week-end, pas encore à un service à maintenir. Pour qui l'essaie, les précautions découlent directement des mesures : épingler la version, préférer les paquets officiels, monter par petits pas et rejouer ses propres tests, que la seule compilation ne remplace pas. Même l'argument de la boîte unique garde une réserve : la cryptographie repose sur AWS-LC, bibliothèque externe d'Amazon, et l'ensemble, liaison comprise, n'est pas audité.

## Pourquoi ça compte
Blood met à l'épreuve une idée que les agents de code remettent sur la table : internaliser l'écosystème dans le langage pour réduire les conflits et l'exposition aux paquets tiers. Les premières mesures invitent à suivre le coût des montées de version et la capacité de l'équipe à maintenir ce périmètre à l'approche d'une 1.0.
