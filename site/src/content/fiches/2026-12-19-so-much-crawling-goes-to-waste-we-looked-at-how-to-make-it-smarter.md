---
title: "So much crawling goes to waste. We looked at how to make it smarter."
date: 2026-12-19
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fblog.cloudflare.com%2Fcrawler-waste-freshness%2F%3Futm_source=tldrdev/1/010001a28915b5c2-f2dae1cd-c54f-4309-9161-50cfb33b3b69-000000/pX7vW3hCPtBMND3dUq58OdhMLZ6WAD_sJx72acdeGTA=452"
keywords: ["crawlers", "requêtes redondantes", "Cloudflare", "fraîcheur du contenu", "requêtes conditionnelles", "recherche IA"]
theme: "Tech"
tone: "research"
used_in: ["2026-12-19"]
---

## Résumé
Cloudflare a mesuré, requête par requête, la part de trafic redondant générée par les crawlers identifiés sur son réseau. En novembre 2026, 32 % des requêtes obtenaient une réponse que le crawler possédait déjà. Les crawlers de recherche sont environ deux fois plus concernés que ceux d'entraînement, et les pages web sont le cas le plus difficile, car elles sont rarement mises en cache. Cloudflare estime que la solution passe par des « insights » sur chaque page (existence, accessibilité, changement, intérêt), qu'il est bien placé pour fournir.

## Points clés
- 32 % des requêtes des crawlers nommés sont redondantes (22 % des octets). Elles se répartissent en boucles (14 points), contenus inchangés (11), adresses déjà signalées comme disparues, bloquées ou déplacées (6) et relectures trop fréquentes de robots.txt.
- Les crawlers de recherche, IA ou non, font environ un tiers de requêtes redondantes, contre 17 % pour les crawlers d'entraînement.
- Les boucles sont très concentrées. Sur les quelque 714 000 paires crawler/site qui bouclent, les 100 premières produisent 51 % des répétitions.
- Les crawlers ne peuvent pas prévoir si une page a changé. Trois visites de retour sur dix trouvent une page inchangée, et la fréquence est la même que pour deux récupérations quelconques espacées d'un temps similaire.
- Les pages web sont le cas difficile. 79 % des requêtes redondantes sur des pages inchangées atteignent le serveur d'origine. Seules 16 % des pages portent un Last-Modified, et les requêtes conditionnelles n'obtiennent un 304 que dans environ 10 % des cas.

## Analyse approfondie
*Traduction condensée : la structure et les chiffres de l'article sont conservés, la formulation est resserrée.*

**So much crawling goes to waste. We looked at how to make it smarter. (Beaucoup de crawling est gaspillé. Voici comment le rendre plus intelligent.)**

En ce moment même, quelque part, un crawler demande à un site une page qu'il a récupérée il y a une heure. Rien n'a changé, mais le crawler ne peut pas le savoir sans demander. Le serveur du site reconstruit la page et la renvoie, et le crawler reçoit une copie identique à celle qu'il avait déjà. Demain, il recommencera peut-être.

Personne n'y gagne. Quand la réponse n'est pas en cache, l'origine du site paie pour la servir. Le crawler dépense une partie de son budget et risque d'être bloqué s'il demande trop souvent. Et la personne qui interroge un assistant IA n'obtient pas de réponse plus fraîche.

Le crawling peut mieux fonctionner. Toute page utile devrait être découverte. Un crawler devrait revenir quand quelque chose change (une info de dernière minute, un nouveau prix, une mise à jour rare d'une page habituellement stable). Et quand rien n'a changé, il ne devrait pas avoir à se déplacer.

En juillet, Cloudflare a lancé un programme de recherche pour rendre la recherche IA plus intelligente et réduire les crawls inutiles. L'équipe pensait commencer par ces crawls inutiles, mais a découvert un problème plus important : les crawlers passaient à côté d'un très grand nombre de pages utiles. En octobre, les premiers résultats du pilote (environ 1 % du réseau Cloudflare) ont montré que des centaines de millions de nouvelles pages avaient été découvertes et indexées. Plus tôt ce mois-ci, le même bénéfice a été annoncé pour tous les sites utilisant Cloudflare.

Cet article revient sur le point de départ initialement prévu : les trajets inutiles. Une question restait sans réponse précise : à quelle fréquence un crawler récupère-t-il ce qu'il a déjà ? Cloudflare l'a mesuré, requête par requête, pour chaque crawler nommé passant par son réseau. Les résultats décrivent le crawling dans son ensemble, pas un crawler ou une entreprise en particulier.

### Principaux enseignements
- **Une requête sur trois émanant de crawlers nommés est redondante.** En novembre 2026, 32 requêtes sur 100 recevaient une réponse que le crawler avait déjà. Sur ces 32, 14 étaient des boucles (même adresse redemandée en moins d'une minute), 11 récupéraient des pages et fichiers inchangés, et 6 redemandaient une adresse que le site avait déjà déclarée disparue, bloquée ou déplacée. Le reste correspond à des relectures de robots.txt.
- **Les crawlers de recherche ont environ deux fois plus de chances de faire une requête redondante que les crawlers d'entraînement.** Un tiers de leurs requêtes sont redondantes, que la recherche soit IA ou non, contre 17 % pour l'entraînement. Les crawlers d'entraînement collectent surtout une page une seule fois. Les crawlers de recherche doivent revenir pour rester à jour et ne peuvent pas savoir à l'avance si la page a changé.
- **Les pages web sont le cas difficile.** La plupart des requêtes redondantes n'atteignent jamais le serveur du site, car Cloudflare y répond lui-même : seules 29 % passent. Pour les pages web, c'est 79 %. Elles sont souvent générées pour chaque visiteur et ne sont donc pas mises en cache, sauf si le site l'active.
- **Certaines répétitions ont une solution dès aujourd'hui, les autres nécessitent une information que les crawlers n'ont pas.** Une boucle bloquée peut être arrêtée par le crawler ou par une limitation de débit côté site, et les fichiers inchangés sont déjà gérés par les requêtes conditionnelles et les caches. Les pages inchangées et les adresses disparues, bloquées ou déplacées sont différentes : le crawler ne peut pas savoir si quelque chose a changé sans redemander, à moins que quelqu'un qui le sait ne le lui dise.

### Méthode de mesure
L'étude porte sur l'ensemble du réseau Cloudflare. Les chiffres couvrent les crawlers nommés sur tous les sites Cloudflare, d'après les journaux de requêtes du 16 au 29 novembre 2026, avec un historique remontant au 5 novembre. La même mesure a été faite pour le 12-25 octobre.

Les **crawlers nommés** sont des bots qui s'identifient et que l'on peut rattacher à leur opérateur, par exemple via des plages d'IP publiées ou des signatures Web Bot Auth. Une requête qui utilise le nom d'un crawler sans provenir de son opérateur n'est pas comptée.

La plupart des mesures n'exigent que ces journaux. L'exception concerne les pages inchangées : ce qui compte pour un crawler, c'est que le contenu ait changé, pas que le HTML diffère octet par octet. Cloudflare a donc utilisé des empreintes de contenu (content fingerprints), enregistrées à l'époque pour un sous-ensemble de sites. La fréquence des pages inchangées a été mesurée sur ces sites, puis appliquée aux autres selon le temps écoulé depuis la dernière visite. Aucun site n'a été interrogé pour l'étude.

Les sites ont été échantillonnés et les parts redondantes extrapolées aux totaux du réseau, avec des intervalles de confiance à 95 %. Les chiffres sur les boucles, le timing et la partie qui répond à la requête décrivent l'échantillon lui-même.

### Ce qui est considéré comme redondant
Imaginez un client qui revient sans cesse au comptoir demander si sa commande est prête. Il ne voit pas la cuisine, donc demander est le seul moyen de savoir. Parfois cela vaut la peine, parfois cela ne change rien, mais quelqu'un derrière le comptoir doit à chaque fois s'arrêter pour vérifier.

Cloudflare a suivi chaque crawler de la même façon, en ordonnant dans le temps ses requêtes vers chaque adresse. Une requête n'est redondante que si une requête antérieure du même crawler vers la même adresse a reçu la même réponse et que rien n'a changé. La première requête d'un crawler vers une adresse dans les données n'est jamais comptée, même si elle répète une requête invisible. Rien n'est deviné : une page est « inchangée » seulement si son empreinte correspond, pas parce que son adresse ou sa date la fait paraître ancienne.

Quatre groupes de requêtes redondantes :
- **Boucles :** même adresse redemandée en moins d'une minute.
- **Contenu inchangé :** fichier récupéré à nouveau avec la même taille, ou page dont l'empreinte de contenu n'a pas changé.
- **Disparu, bloqué ou déplacé :** adresse redemandée après que le site a répondu « forbidden » (403), « gone » (404 ou 410) ou « moved permanently » (301 ou 308).
- **Règles relues trop souvent :** robots.txt récupéré à nouveau en moins d'un jour, alors que le standard permet de le conserver jusqu'à 24 heures.

Sont exclus les répétitions normales : contenu modifié, réponse « 304 Not Modified » (la bonne façon, peu coûteuse, de vérifier un changement), redirection temporaire, nouvel essai après « slow down » (429) ou erreur serveur. Chaque règle a été testée : après un « forbidden » ou un « not found », la requête suivante du même crawler dans la semaine obtenait une page normale dans 1 % des cas ou moins.

### Une requête de crawler sur trois est redondante
Dans la seconde moitié de novembre, 32 % des requêtes des crawlers nommés étaient redondantes, ainsi que 22 % des octets envoyés en réponse. Un mois plus tôt, le constat était le même.

La part dépend de la finalité déclarée par l'opérateur. Environ un tiers des requêtes des crawlers de recherche étaient redondantes, que la recherche soit IA ou non. Pour les crawlers d'entraînement IA, c'était environ moitié moins, 17 %. Les crawlers d'entraînement collectent surtout une page une fois. Les crawlers de recherche reviennent pour garder leurs index à jour, et c'est là que les répétitions s'accumulent.

Cloudflare avait déjà publié des estimations situant les re-récupérations de pages inchangées à plus de la moitié du crawling des bons bots. La mesure actuelle est plus stricte : c'est une part de toutes les requêtes, et elle ne compte que les répétitions prouvables une à une. C'est donc un plancher.

### La plupart des boucles viennent de quelques crawlers sur quelques sites
La plus grande catégorie est aussi la plus simple, et elle est concentrée. Sur les quelque 714 000 paires crawler/site de l'échantillon qui bouclent, les 100 premières envoient 51 % de ces répétitions et les 1 000 premières 85 %. Corriger ces 100 paires supprimerait la moitié des boucles observées.

Les pires cas ressemblent à des boucles bloquées. Sur un site, un crawler qui vérifie des pages de destination publicitaires a demandé les mêmes 2 273 adresses près de 15 millions de fois en une journée, soit chaque adresse environ toutes les 13 secondes. Le cache de Cloudflare a répondu à presque toutes, et le serveur du site ne l'a quasiment pas remarqué.

Toutes les boucles ne sont pas des défauts. Un crawler qui doit réagir en temps réel (score en direct, prix) ne peut que redemander, car rien ne lui indique quand la réponse change.

### Les crawlers ne voient pas quand une page change
La deuxième source de redondance est la récupération de contenu inchangé. Un crawler peut avoir de bonnes raisons pour son calendrier, par exemple visiter plus souvent les pages très fréquentées. Mais s'il voyait quand une page change, ses visites de retour la trouveraient inchangée moins souvent que les autres visites. Cloudflare l'a vérifié.

Les empreintes rendent le test possible. Cloudflare en enregistre une quand une page transite depuis le serveur d'un site : c'est un court hash à sens unique du texte nettoyé de la page, jamais le texte lui-même. Environ 600 000 visites de retour de crawlers avaient une empreinte enregistrée aux deux visites. La fréquence à laquelle le crawler trouvait la page inchangée a été comparée à celle où la même page était inchangée entre deux récupérations quelconques, par n'importe quel visiteur, à intervalle similaire.

À tous les intervalles, de moins d'une heure à plus de deux semaines, les deux valeurs étaient à moins d'environ un point et demi l'une de l'autre. Dans l'heure, 64 % des visites de retour ne trouvaient rien de nouveau. Entre trois jours et une semaine plus tard, c'était encore 22 %. Au total, trois visites de retour sur dix trouvaient la page inchangée. Cela ne prouve pas que les calendriers des crawlers manquent de logique : un crawler qui visite plus souvent les pages changeant vite donnerait le même résultat. Cela montre qu'au moment de revenir, un crawler ne peut pas savoir si la page a changé.

### Les pages web sont le cas difficile
La plupart des requêtes redondantes n'atteignent jamais le serveur du site : Cloudflare répond à 71 % d'entre elles depuis son cache ou ses règles, et seules 29 % passent. Les pages web font exception. Souvent dynamiques ou personnalisées, elles ne sont mises en cache que si le site l'active, et 79 % des pages inchangées atteignent le serveur.

HTTP propose une parade : le crawler envoie une requête conditionnelle et le serveur répond « 304 Not Modified » au lieu de renvoyer la page. Pour les fichiers statiques, cela marche : un 304 dans neuf cas sur dix. Pour les pages web, presque jamais. Seules 16 % des pages envoyées par les serveurs aux crawlers portent une date Last-Modified, et environ 60 % de ces dates sont horodatées dans les cinq secondes suivant la requête : elles indiquent la génération de la page, pas le dernier changement de contenu. Quand un crawler interroge une page, il obtient un 304 environ une fois sur dix.

### Ce que l'on peut faire
Chaque type de redondance appelle une solution différente, et certaines exigent du nouveau.

Certaines ont une solution disponible aujourd'hui :
- **Boucles bloquées :** le crawler peut les arrêter, ou le site via une limitation de débit ou une mise en cache des pages pour que Cloudflare réponde.
- **Fichiers inchangés :** les requêtes conditionnelles fonctionnent neuf fois sur dix, et le cache de Cloudflare répond à la plupart du reste.
- **Règles relues trop souvent :** le crawler n'a qu'à garder sa copie de robots.txt pendant un jour.

D'autres exigent une information que le crawler n'a pas :
- **Boucles légitimes :** un crawler qui surveille un score ou un prix doit être prévenu quand cela change.
- **Pages inchangées :** il faut un moyen de savoir qu'une page n'a pas changé sans la récupérer.
- **Disparu, bloqué ou déplacé :** un crawler peut mémoriser ce qu'on lui a dit, mais savoir à l'avance si une adresse se charge lui éviterait de revérifier.

Ces derniers cas ont le même problème : le crawler n'a aucune indication du site sur un éventuel changement depuis sa dernière visite. Aujourd'hui, la seule façon de vérifier est de redemander. Les pages inchangées et les adresses disparues, bloquées ou déplacées représentent à elles seules environ 9 % des requêtes de crawlers, et c'est un plancher. Une page n'est comptée inchangée que si une empreinte le prouve, et les empreintes penchent vers « modifié ». Le résultat sur le timing est plus parlant : trois visites de retour sur dix ne trouvent rien de nouveau.

Ce sont des faits sur le site web, et Cloudflare est bien placé pour les fournir. Les requêtes vers ces pages transitent déjà par son réseau : il voit ce qu'une adresse a renvoyé et si son contenu diffère de la fois précédente, sans requête supplémentaire. C'est la boutique qui vous envoie un SMS quand la commande est prête.

C'est l'idée des insights de l'annonce du début du mois. Pour chaque page, ils indiquent qu'elle existe, si elle se charge, si elle a changé et quel intérêt elle suscite. Cet article d'annonce détaille ce qui est partagé, ce qui ne l'est pas et comment un site peut le désactiver.

Le pilote a montré que les insights aident un crawler à trouver des pages inconnues. Ils fonctionnent aussi dans l'autre sens : quand une page change (nouveau prix, mise à jour rare d'une page habituellement stable), un crawler qui le sait peut venir plus tôt. Cloudflare n'a pas encore mesuré combien de visites répétées ils évitent. Les chiffres de cet article servent de référence pour cela.

### Ce que les données disent, et ce qu'elles ne disent pas
Cloudflare est confiant sur l'ordre de grandeur et la direction, mais les valeurs exactes sont des estimations. Principales limites :
- **Les chiffres sont un plancher.** Une répétition ne compte que si la requête antérieure est visible, et l'historique commence onze jours avant la fenêtre. Un test en écartant la moitié des journaux des sites les plus actifs a fait baisser la part mesurée : des journaux complets montreraient plus de redondance, pas moins.
- **Les empreintes de contenu sont prudentes.** Empreindre le texte nettoyé ignore les variations du HTML brut (balisage, scripts publicitaires), mais un texte dynamique comme un compteur peut encore changer le hash. Dans les données, deux empreintes de la même page à moins d'une minute d'intervalle différaient environ trois fois sur dix. Certaines pages inchangées paraissent donc modifiées, ce qui garde le décompte bas.
- **« Redondant » décrit des requêtes, pas une intention.** Un crawler peut revérifier une page volontairement. Il a quand même reçu une réponse qu'il avait déjà.

### Que faire dès aujourd'hui
Si vous exploitez un crawler, la première liste ci-dessus montre les répétitions que vous pouvez traiter vous-même. Deux autres mesures aident :
- **Envoyer des requêtes conditionnelles**, pour qu'un fichier inchangé coûte un « 304 Not Modified » et non un téléchargement complet (neuf fois sur dix pour les fichiers).
- **Rendre son crawler vérifiable** avec Web Bot Auth, pour que les sites le distinguent d'un imposteur.

Si vous exploitez un site, AI Crawl Control montre quels crawlers passent et ce qu'ils récupèrent, et les règles de rate limiting stoppent une boucle. Vous pouvez aussi mettre le HTML en cache quand c'est sûr, et envoyer des validateurs véridiques : un ETag, ou une date Last-Modified qui signifie ce qu'elle dit.

### Moins de trajets, des réponses plus fraîches
Une requête de crawler sur trois demande quelque chose que le crawler a déjà. Souvent, la réponse est un fait que quelqu'un connaît déjà, et le partager profite à tous : les sites servent moins de requêtes inutiles, les crawlers dépensent leur budget sur ce qui est nouveau, et les humains obtiennent des réponses plus fraîches.

Prochaine étape : mesurer combien de crawling redondant ces insights éliminent quand les crawlers les utilisent, et partager les enseignements.

## Pourquoi ça compte
Ces chiffres quantifient le gaspillage du crawling, un coût réel pour les éditeurs de sites comme pour les moteurs de recherche IA. Ils montrent aussi que le prochain levier est de signaler les changements aux crawlers, plutôt que de les laisser interroger à l'aveugle, ce qui concerne directement l'architecture des sites, du cache et des pipelines d'indexation.
