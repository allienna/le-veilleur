---
title: "How we moved from AWS to Hetzner in three weeks"
date: 2026-12-25
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Featernity.org%2Fblog%2Faws-to-hetzner-in-three-weeks%2F%3Futm_source=tldrnewsletter/1/010001a2a7d0f512-7d69632e-3012-4b15-b30a-70b4a0b436f5-000000/lj8jG2HPtnWS1wp9yK3Er0auB5zbCw0JI3nwXgbZVLY=452"
canonical_url: "https://eaternity.org/blog/aws-to-hetzner-in-three-weeks/"
keywords: ["migration cloud", "AWS", "Hetzner", "PostgreSQL", "Kubernetes", "réduction des coûts"]
theme: "Software"
tone: "tutorial"
used_in: ["2026-12-25"]
---

## Résumé

Eaternity, qui calcule l'empreinte climatique des aliments pour des cantines et des traiteurs, a migré sa plateforme EOS d'AWS vers des serveurs loués chez Hetzner : décision le 12 novembre 2026, bascule le 4 décembre, avec environ onze minutes d'interruption. La facture passerait de 15 427 $ (compte de production AWS en octobre) à environ 2 540 $ par mois, soit 84 % de moins, le montant Hetzner restant une estimation. En contrepartie, l'équipe gère désormais elle-même la base de données, les disques, le chiffrement, les mises à jour et les pannes. Elle accepte aussi moins de capacité en pointe et l'absence de second site capable de prendre le relais.

## Points clés

- **Motivation** : malgré les optimisations (79 % de capacité excédentaire à prix réduit, environ 4 000 $ par mois économisés grâce à une version plus récente de Python), la base de données coûtait presque autant que tout le calcul. L'impact environnemental a aussi compté.
- **Méthode** : Kubernetes conservé, trafic réel rejoué et réponses comparées à celles d'AWS, et recours important à des agents de codage IA, dont un agent de diagnostic en lecture seule.
- **Bascule** : copie de PostgreSQL en environ 90 parties à partir d'un repère (46 minutes contre 5,9 heures en test), puis rattrapage par réplication et changement de cible dans Cloudflare.
- **Incidents** : réseau des bases de données coupé par un module d'infrastructure, connexions rompues par le load balancer, carte réseau renommée, contrôle des disques jamais exécuté, latence liée à l'économie d'énergie et surconsommation CPU d'une nouvelle version du cache.
- **Compromis** : réplication devenue asynchrone, pointe réduite d'environ 1 600 à 640 calculs simultanés, recalcul nocturne plus long, aucun second site de reprise.
- **Coût humain** : estimé à 1 à 1,5 jour d'ingénieur par semaine. La rentabilité réelle ne pourra être jugée que dans un an.

## Analyse approfondie

# Comment nous sommes passés d'AWS à Hetzner en trois semaines

Nous avons décidé le 12 novembre 2026 de quitter AWS et avons basculé sur des serveurs loués chez Hetzner le 4 décembre. En octobre, notre compte de production chez AWS s'élevait à 15 427 $. Chez Hetzner, nous estimons la dépense à environ 2 540 $ par mois. En contrepartie, nous nous occupons désormais nous-mêmes de la base de données et des disques, et c'est à nous de faire en sorte que tout continue de fonctionner quand un serveur tombe en panne.

## Ce que nous faisons tourner

Eaternity calcule l'empreinte climatique des aliments pour des cantines et des traiteurs. La plateforme qui s'en charge s'appelle EOS. Ses programmes reçoivent les requêtes et effectuent les calculs. Ils ont besoin de trois choses pour fonctionner : une base de données (PostgreSQL), une file d'attente qui distribue le travail (RabbitMQ) et un cache qui conserve les résultats terminés (ClickHouse). Kubernetes décide quel programme tourne sur quel serveur. Le 17 novembre, EOS a exécuté 5,1 millions de calculs.

## Pourquoi nous sommes partis

Nous avions déjà fait ce qu'on fait habituellement pour économiser. 79 % de notre puissance de calcul provenait de capacité excédentaire, qu'AWS vend moins cher et peut reprendre à tout moment. Une version plus récente de Python, qui utilise plusieurs cœurs de processeur à la fois, nous a fait économiser environ 4 000 $ par mois. Un engagement plus long auprès d'AWS et un peu de ménage auraient permis de retrancher encore 18 %.

La base de données coûtait presque autant que l'ensemble de notre calcul. Nous payions 6 000 Go de stockage et une copie de secours dans un second data center. 2 800 Go étaient déclarés comme utilisés. Lorsque nous avons ensuite exporté les données, elles pesaient environ 308 Go. L'essentiel du reste était de l'espace laissé par d'anciennes versions de nos données. Ce gaspillage était de notre fait, et nous aurions aussi pu le nettoyer sur AWS.

Une seule tâche détermine notre pic. Chaque soir, elle recalcule les résultats stockés pour tous les clients. Sur 30 jours, nous avons utilisé en moyenne environ 320 cœurs de processeur. Pour cette tâche, AWS ajoutait automatiquement des serveurs, jusqu'à 1 720 cœurs sur 109 serveurs. C'est nous qui choisissons l'heure à laquelle elle s'exécute.

## Le plan

Nous avons gardé Kubernetes. EOS tournait déjà dessus chez AWS, et c'est aussi lui qui démarre et arrête nos programmes de calcul au gré de la charge.

L'impact environnemental comptait également, car nos clients nous paient pour mesurer le leur. Hetzner alimente ses data centers allemands en électricité renouvelable depuis 2008, avec à l'appui des certificats d'hydroélectricité.

## Comment nous nous sommes préparés

Nous avons repris la méthode qui avait fonctionné lors de notre précédente migration en 2024. Nous avons envoyé des copies de requêtes réelles au nouveau système, comparé ses réponses à celles d'AWS et consigné chaque constat dans un journal. Les programmes étant identiques des deux côtés, toute différence devait venir des nouveaux serveurs.

Nous comptions aussi sur des agents de codage IA. Ils ont écrit une grande partie du code qui configure les serveurs et déplace les données. Un ingénieur a effectué 534 des 560 modifications apportées à ce code entre le 1er novembre et le 4 décembre. Un second ingénieur a relu la configuration des nouveaux serveurs.

Un agent capable de lire les logs, le système en fonctionnement et la base de données, mais sans pouvoir les modifier, répondait aussi aux questions à mesure qu'elles se posaient. Cela nous a permis de construire bien moins de tableaux de bord au préalable.

## Trois semaines

Le serveur que nous louons le plus est l'EX44 de Hetzner, avec 64 Go de mémoire et deux disques de 512 Go. Il coûte environ 68 $ par mois et est souvent en rupture de stock. Un petit script surveillait la disponibilité et a commandé 11 serveurs en une semaine, au fil des réapprovisionnements.

Le 30 novembre, nous avons rejoué 4 heures et 20 minutes de trafic réel. Les 199 964 requêtes ont toutes reçu une réponse sans erreur, et 97 % des résultats de CO2 étaient identiques.

Le test suivant, le 2 décembre, a échoué sur la vitesse. 99,95 % des résultats étaient identiques, mais un type de requête prenait jusqu'à deux fois plus de temps que sur AWS. Nous l'avons corrigé le 3 décembre et avons rejoué cinq heures de trafic l'après-midi même, puis une série plus longue pendant la nuit, en parallèle de la tâche de recalcul. Au total, cela représentait 534 043 requêtes sans erreur. Elles ont pris 48 % du temps qu'AWS avait nécessité l'après-midi, et 71 % pendant la nuit.

Le vendredi 4 décembre à midi, avec une semaine d'avance sur le calendrier, l'ingénieur qui dirigeait la migration a décidé de se lancer. À ce moment-là, nous avions aussi coupé trois fois l'alimentation d'un serveur de base de données et forcé la file d'attente à se déplacer vers un autre serveur, les deux pendant que du trafic rejoué était en cours.

## La bascule

EOS a été indisponible pendant environ onze minutes. Tout ce qui était lent s'est passé avant, pendant qu'AWS continuait de servir les clients. Nous avions répété le déplacement de la base de données deux fois avec des données de production et une fois pour de vrai, sur notre système de test.

| Heure (UTC) | Ce que nous avons fait | Pourquoi |
|---|---|---|
| Avant | **1. Geler.** Personne ne publie de nouvelle version ni ne modifie la structure de la base de données. | La copie suit les changements des données, pas ceux de la structure. |
| Avant | **2. Copier la base de données.** Nous avons posé un repère (bookmark) et tout copié tel que c'était à cet instant. Cela a pris trois heures. | La partie lente est faite avant que les clients ne remarquent quoi que ce soit. |
| Avant | **3. Rattraper le retard.** Hetzner a appliqué chaque changement effectué sur AWS depuis le repère. | Les clients ont continué à travailler pendant la copie. |
| Avant | **4. Copier le cache.** Il a été transféré morceau par morceau. Les passes suivantes n'ont copié que ce qui avait changé. | Un résultat manquant est simplement recalculé, nous n'avions donc pas à attendre la dernière passe. |
| 16:16 | **5. Arrêter tout ce qui écrit.** D'abord les tâches planifiées, puis le tableau de bord, puis le point d'entrée des requêtes, puis les calculs. | Plus rien ne doit changer sur AWS. À partir de là, EOS est indisponible. |
| 16:16 à 16:21 | **6. Vérifier trois choses.** Hetzner a-t-il reçu le dernier changement venant d'AWS ? Rien n'a-t-il changé depuis 15 secondes ? Plus aucun programme n'est-il connecté à l'ancienne base ? | Sinon, les derniers changements pourraient être perdus sans que personne ne le remarque. |
| 16:21 | **7. Séparer les bases de données.** Nous avons mis fin à la copie et réglé les compteurs qui numérotent les nouvelles entrées. La copie ne les emporte pas avec elle. | À partir de là, la nouvelle base fonctionne seule. Une seconde tentative aurait obligé à tout recopier. |
| 16:21 à 16:27 | **8. Tester d'abord.** Nous avons envoyé nos propres requêtes aux nouveaux serveurs alors que les clients étaient encore dirigés vers AWS. | Nous voulions trouver les erreurs avant les clients. |
| 16:27 | **9. Basculer.** Nos clients nous joignent via Cloudflare. Nous y avons changé la cible d'AWS vers Hetzner. | Nos adresses sont restées les mêmes, les clients n'avaient donc rien à modifier ni à attendre. |

Pendant une à deux heures après la bascule, nous aurions encore pu revenir en arrière. AWS était resté exactement tel que nous l'avions laissé. Nous aurions perdu ce que les clients avaient écrit sur Hetzner durant ce laps de temps.

### Comment nous avons copié la base de données

Une copie qui prend des heures est périmée avant d'être terminée. Les étapes 2 et 3 résolvent ce problème au moyen d'un repère.

PostgreSQL sait copier et rattraper le retard tout seul. Notre premier test fonctionnait ainsi et a pris 5,9 heures pour la base de test, dont environ une parce que la connexion entre les deux côtés était trop lente. PostgreSQL copie chaque table en un seul flux et met à jour son index après chaque ligne.

Nous avons donc réalisé la copie nous-mêmes, en environ 90 parties, et construit les index à la fin. La même base a alors pris 46 minutes. Seul le rattrapage a été laissé à PostgreSQL.

La difficulté réside dans le passage de relais entre les deux. PostgreSQL doit commencer le rattrapage exactement au repère. S'il commence trop tôt, d'anciens changements arrivent deux fois. S'il commence trop tard, des changements sont perdus sans aucun message d'erreur. C'est pourquoi nous avons d'abord posé le repère, puis copié exactement cet état.

## Ce qui a cassé, et comment nous l'avons réparé

- **Le système de test est resté sans base de données pendant 5 minutes et 20 secondes.** Nous voulions seulement ajouter un serveur. Mais le module prêt à l'emploi qui configure nos serveurs a aussi retiré les deux serveurs de base de données du réseau privé, car il supprime tout serveur qu'il ne connaît pas. La prévisualisation du changement n'affiche pas cette étape. Nous utilisons désormais une version corrigée et avons envoyé le correctif à ses auteurs.
- **Toutes les connexions ouvertes étaient coupées cinq minutes après l'ajout d'un serveur.** Le load balancer de Hetzner répartit les requêtes entre nos serveurs. Quand sa liste de serveurs change, il coupe les connexions ouvertes. Désormais, seuls quatre serveurs permanents figurent sur cette liste. Les serveurs qui effectuent les calculs, que nous ajoutons plus souvent, n'y figurent pas.
- **Un serveur de base de données a démarré sans réseau.** Sa carte réseau avait reçu un nouveau nom entre l'installation et le premier démarrage, si bien que la configuration ne correspondait plus. L'installateur identifie maintenant la carte par son adresse matérielle, qui ne change pas.
- **Un contrôle des disques sur les serveurs de base de données n'avait jamais été exécuté.** Il cherchait un type de disque plus ancien, que ces serveurs n'ont pas. Nous lisons désormais directement les données de santé des disques.

Deux problèmes ont demandé davantage de travail.

**La requête lente.** La requête qui avait fait échouer le test du 2 décembre posait environ 800 questions à la base de données, l'une après l'autre. La base elle-même n'avait besoin que de 0,025 milliseconde par question, mais chaque aller-retour en prenait 0,5. La moitié des trajets ne servait qu'à réinitialiser la connexion. L'économie d'énergie aggravait les choses : après une courte pause, un processeur doit d'abord se réveiller. Nous l'avons désactivée, ce qui a réglé l'essentiel du problème, et avons réduit le nombre de trajets. Cette requête est maintenant 15 fois plus rapide que sur AWS.

**La première nuit.** Le recalcul nocturne a poussé le cache jusqu'à sa limite de 8 cœurs de processeur. Nous avons porté la limite à 14 cœurs la nuit même. Quatre jours plus tard, nous avons trouvé la cause. Avec le déménagement, nous avions aussi installé une version plus récente du logiciel de cache. Elle tient des statistiques sur toutes les données stockées, et chaque requête les charge d'abord pendant que les autres doivent attendre. La version utilisée sur AWS ne le faisait pas. Sur Hetzner, nous effectuions 1,56 fois plus de calculs mais consommions 4,4 fois plus de temps processeur. Le 8 décembre, nous avons désactivé les statistiques pour les requêtes.

## Est-ce plus sûr ?

À certains endroits, oui. À d'autres, nous faisons maintenant nous-mêmes ce qu'AWS faisait pour nous.

**Moins de portes ouvertes.** Sur AWS, l'interface de contrôle de notre plateforme était accessible depuis Internet, derrière l'authentification AWS. Le compte qui installe les nouvelles versions avait le droit de tout modifier. Désormais, les interfaces de contrôle de la plateforme et des serveurs de base de données ne sont plus accessibles depuis Internet. On y accède par un petit serveur passerelle qui relaie la connexion et ne peut rien faire d'autre. Le compte qui installe une nouvelle version ne peut modifier que sa propre application.

**Le chiffrement est maintenant notre affaire.** La base de données n'accepte que des connexions chiffrées. Ses disques sont chiffrés, de sorte qu'un disque remplacé par Hetzner ne révèle rien. Les sauvegardes de la base sont chiffrées avant leur envoi. Il en va de même du fichier dans lequel notre outil de configuration garde la trace des serveurs, car il contient des mots de passe et des clés. Rien de tout cela ne protège contre quelqu'un qui se trouve déjà sur un serveur en fonctionnement.

**Davantage de choses à suivre.** AWS installait les mises à jour de sécurité de la base de données et du cœur de Kubernetes. Nous devons maintenant repérer les nouvelles versions, les tester sur notre système de test et les installer nous-mêmes.

## Ce à quoi nous nous sommes engagés

**Les disques s'usent.** Sur AWS, ce n'était pas notre problème. Maintenant, c'en est un, et le système d'exploitation ne nous prévient pas de lui-même quand un disque est en train de mourir. Chaque serveur mesure donc la santé, la température et l'usure de ses disques. Si quelque chose ne va pas, nous recevons un message dans Slack, où quelqu'un regarde tous les jours.

Le 26 novembre, nous avons demandé pour la première fois à Hetzner de remplacer un disque. Il avait dépassé 100 % de sa durée de vie prévue et signalait un avertissement critique. Le support a refusé : un disque usé est hors garantie, mais il n'est pas défectueux. Les disques d'occasion arrivent aussi avec les erreurs comptabilisées chez le client précédent. Notre alarme ne compte que les nouvelles.

**La seconde base de données a un instant de retard.** La base tourne sur deux serveurs situés dans des bâtiments différents d'un même site. Si le premier tombe en panne, le second prend le relais. Sur AWS, chaque changement était enregistré aux deux endroits avant d'être considéré comme effectué. Désormais, le second serveur suit un instant plus tard, si bien qu'une panne peut faire perdre les tout derniers changements. Pour attendre les deux en toute sécurité, il nous faudrait un troisième serveur, pour environ 580 $ par mois. Nous ne l'avons pas acheté. Lors d'un test, le second serveur a pris le relais au bout de 27 secondes, et aucun changement confirmé n'a été perdu. Nous n'avons pas testé cela sous une charge de production.

**Moins de marge au pic.** Sur AWS, nous pouvions exécuter environ 1 600 calculs en même temps. Sur Hetzner, c'est 640. La tâche nocturne prend plus de temps : lors du test du 2 décembre, environ 12 heures au lieu de 8,5.

**Pas de second site.** Sur AWS, les données étaient stockées séparément des serveurs. Si un serveur mourait, un autre récupérait ses données en quelques minutes. Chez Hetzner, les données résident sur les disques à l'intérieur d'un seul serveur. Deux disques au contenu identique aident quand un disque meurt, mais pas quand c'est le serveur entier. Le cache tourne donc désormais sur deux serveurs. Les sauvegardes de la base sont envoyées vers le stockage Hetzner dans une autre région, et une copie mensuelle part chez Cloudflare. Sur notre système de test, nous avons restauré les deux serveurs de base de données à partir d'une sauvegarde en 41 minutes. Il n'existe pas de second site capable de prendre le relais. Si le data center brûle, nous restaurerons sur des serveurs qu'il nous faudra d'abord commander.

**Notre propre temps.** Nous estimons que faire tourner tout cela nous-mêmes demande un ingénieur pendant un jour à un jour et demi par semaine. Nous nous attendons à ce que ce temps diminue progressivement, car des agents IA écrivent déjà une bonne partie du code et lisent les logs pour nous. Nous en saurons plus après les premières grosses mises à jour de la base de données et de Kubernetes.

Nous pensons que l'échange en vaudra la peine pour nous. Nous pouvons supporter d'être indisponibles 0,1 % du temps, soit environ 45 minutes par mois. Notre pic correspond à une seule tâche, et nous choisissons quand elle s'exécute. Une entreprise dont le pic vient de ses clients devrait acheter des serveurs pour absorber ce pic.

## La facture

Cela représente 84 % de moins. Le montant côté Hetzner est une estimation. Les factures de décembre arrivent en janvier, mais elles contiennent aussi des frais de mise en service et d'autres systèmes que nous faisons tourner chez Hetzner.

Il faudra un an pour savoir si le travail supplémentaire absorbe l'économie. Nous écrirons de nouveau quand nous aurons la réponse.

Nous aimerions savoir ce que vous en pensez. Auriez-vous fait le même choix ? Et à votre avis, quelle sera notre prochaine grande décision ?

## Pourquoi ça compte

Ce retour d'expérience chiffré illustre le mouvement de sortie des hyperscalers et détaille autant les gains que les renoncements (résilience, capacité en pointe, charge d'exploitation). Il montre aussi que les agents IA peuvent réduire le coût d'une migration et de l'auto-hébergement, même si l'économie nette reste à confirmer sur un an.
