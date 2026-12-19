---
title: "5 years and 100Gb of offline web browsing"
date: 2026-12-19
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fploum.net%2F2026-12-17-5years-offpunk.html%3Futm_source=tldrdev/1/010001a28915b5c2-f2dae1cd-c54f-4309-9161-50cfb33b3b69-000000/czROA3ZHPv7Gq39Wa8c3um2mfkTh01DA-2bXEm2Jzf0=452"
authors: ["Ploum"]
keywords: ["offpunk", "navigation hors ligne", "cache web", "Gemini", "RSS", "web léger"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-19"]
---

## Résumé
Ploum fait le bilan de cinq ans d'usage d'offpunk, un navigateur en ligne de commande qui fonctionne hors ligne. Il l'utilise pour tout son quotidien web, Gemini, Gopher et RSS. Son cache atteint environ 97 Go, dont près de 90 % viennent de pages https. Une grande partie de cet espace est occupée par deux sites de presse régionale qu'il ne fait que parcourir. L'auteur y voit un révélateur du poids du web moderne. Il constate aussi que l'outil marche presque trop bien: il lui arrive de s'ennuyer, ce qu'il cherchait.

## Points clés
- Offpunk est né d'un support hors ligne ajouté à AV-98, le navigateur Gemini d'origine. Il a ensuite gagné le http et le parsing du HTML. Il remplace désormais un navigateur classique pour l'auteur, sauf pour les applications web.
- Le cache pèse 97 Go en cinq ans, soit environ 53 Mo par jour en moyenne. Par défaut, offpunk met en cache chaque lien rencontré avec une profondeur de 1.
- L'https représente 88 Go, Gemini 4,4 Go, http 3,7 Go et Gopher 1,2 Go. Les deux plus gros sites, rtbf.be et lavenir.net, pèsent plus de 30 Go cumulés avec les 18,2 Go déjà supprimés. Cela fait environ 20 à 30 % du cache pour des sites que l'auteur ne fait que survoler.
- Le cache de github.com compte 4663 projets, et i0.wp.com héberge les fichiers de 486 blogs. Les 2,5 Go de GitHub viennent donc du nombre de projets, pas d'un projet géant.
- Depuis l'ajout des fonctions sociales (share, reply), l'auteur a répondu à 75 personnes. Ses lectures hors ligne, son Inbox 0 et son téléphone sans distraction l'ont parfois laissé réellement ennuyé, ce qu'il recherchait.

## Analyse approfondie
*Note: cette section est une traduction condensée, pas intégrale. Les sorties de commandes et les listes de chiffres sont résumées.*

# 5 ans et 100 Go de navigation web hors ligne

par Ploum, le 17 décembre 2026

Il y a exactement 5 ans, j'ai ajouté le support hors ligne à AV-98, le navigateur Gemini d'origine.

Quelques semaines plus tard, le projet a été rebaptisé « offpunk ». J'ai alors expérimenté l'ajout du http et du parsing de HTML. Je n'en attendais pas grand-chose mais, contre toute attente, ça a fonctionné, et même si bien que j'ai vite utilisé offpunk pour toute ma lecture du web et mes abonnements RSS.

En réalité, je n'utilise un « vrai » navigateur (Librewolf pour moi) que lorsque j'ai besoin d'une application web. Il m'arrive d'utiliser « open url » pour ouvrir la page courante d'offpunk dans Librewolf quand le contenu s'affiche mal, mais le plus souvent je passe mon chemin.

## La puissance du cache

Cela signifie que, depuis 5 ans, toute ma navigation web/gemini/gopher est conservée dans mon cache, que j'ai gardé presque intact (j'ai supprimé 18,2 Go à un moment, j'y reviens).

Si je ne rafraîchis pas une page, je la consulte telle qu'elle était la dernière fois.

Le contenu ci-dessous est probablement l'une des premières capsules Gemini que j'ai mises en cache et que je visite encore. Regardez la date!

Le comportement d'offpunk a pas mal changé depuis la migration vers curl. Au lieu d'enregistrer la date de téléchargement d'une ressource, on enregistre la date « last-modified » publiée par le serveur. Cela supprime l'aspect « historique personnel » du cache mais présente d'autres avantages. Je reste partagé sur ce choix.

## Quelle taille fait le cache?

La commande `du -sh ~/.cache/offpunk` renvoie 97 Go.

Cent Go en 5 ans, soit en moyenne 53 Mo par jour. C'est une sous-estimation, car le cache d'offpunk ne gère pas les versions: les fichiers téléchargés plusieurs fois (comme les flux RSS) ne comptent qu'une fois. Comme je synchronise offpunk une fois par jour, je peux raisonnablement supposer que c'est moins de 100 Mo par jour. C'est énorme quand je pense que mon premier disque dur faisait 85 Mo.

Il faut aussi rappeler que, par défaut, offpunk met en cache chaque lien rencontré avec une profondeur de 1. Tous les liens de chaque page publiée par les flux RSS que je suis sont donc téléchargés, même s'ils ne m'intéressent pas.

## Que contiennent ces 100 Go?

Les petits dossiers (cookies, fb-messenger, git, irc, ssh, whatsapp, etc.) ne contiennent que des messages d'erreur, car offpunk ne supporte pas ces protocoles. Ce qui compte, c'est la liste suivante:

- https: 88 Go
- gemini: 4,4 Go
- http: 3,7 Go
- gopher: 1,2 Go
- ftp: 20 Mo
- spartan: 11 Mo
- finger: 84 Ko

Sans surprise, l'écrasante majorité du cache est du https. Par souci d'exhaustivité, je dois avouer qu'à un moment j'ai retiré 1 Go du cache gopher car il contenait un film entier (tombé dans le domaine public). Je ne savais pas qu'il était là, mais ce fut agréable de le découvrir.

## Les pages web sont lourdes

Ce qui est vraiment intéressant, c'est évidemment l'https, qui représente près de 90 % du cache. Le classement des plus gros domaines est: www.rtbf.be (environ 8,8 Go), www.lavenir.net (4,1 Go), github.com (2,6 Go), i0.wp.com (2,2 Go), en.wikipedia.org (1,8 Go), tcrouzet.com (1,7 Go), www.babelio.com (1,2 Go), upload.wikimedia.org (1 Go), fr.wikipedia.org (0,8 Go) et www.wired.com (0,76 Go).

C'est fascinant, car les deux plus gros contrevenants sont rtbf.be et lavenir.net, deux médias traditionnels. Ils apparaissent parce que je suis les flux RSS de l'actualité locale de ma région sur les deux. On y trouve des nouvelles très locales qui peuvent avoir un impact sur ma vie: un nouveau musée, une route fermée plusieurs semaines, une maison en feu à proximité. Je les parcours et je lis très rarement un article en entier. Cela me prend quelques secondes par jour. La RTBF me permet aussi de suivre l'actualité cycliste.

L'année dernière, pour la deuxième fois après le film gopher, j'ai supprimé quelque chose de mon cache: l'intégralité de www.lavenir.net, qui pesait alors 18,2 Go. Il est déjà revenu à 4 Go.

En comptant ces 18,2 Go, rtbf.be et lavenir.net totalisent plus de 30 Go. 20 % de mon cache est occupé par deux sites que je ne fais que survoler, et qui ont très peu de valeur historique. La probabilité que je consulte un jour un vieil article de ces sites est très faible. Je peux donc les supprimer sans risque.

Le troisième contrevenant est github.com. Son plus gros sous-dossier (medialab) ne fait que 43 Mo, suivi de signalapp, systemd, trailofbits, etc. Le dossier fait 2,5 Go parce qu'il contient 4663 projets, ce qui n'a rien d'étonnant. Je m'attends au même constat pour le quatrième, i0.wp.com, utilisé pour héberger des fichiers de blogs WordPress: 486 blogs l'utilisent. Y a-t-il un gros contrevenant dans le lot?

Oui: craphound.com (environ 1 Go) et pluralistic.net, qui sont tous deux le blog de Cory Doctorow, que je suis religieusement depuis ses débuts. En tout, j'ai environ 1,5 Go de son blog dans mon cache (y compris ce qui est hors de i0.wp.com). C'est quand même moins que les 1,8 Go de mon ami Thierry (tcrouzet.com).

On voit aussi fr.wikipedia.org et en.wikipedia.org dans le top 10. Rien de surprenant: offpunk précharge tous les liens d'une page que l'on veut consulter, et les pages Wikipédia contiennent des centaines de liens internes.

Babelio.com me surprend aussi. J'ai essayé plusieurs fois de m'abonner aux critiques de mes propres livres, sans grand succès (Babelio exige désormais du JS pour la plupart des fonctions). Je vois aussi wired.com, un site que je ne suis pas, mais que les personnes que je suis citent sans doute souvent.

J'ai donc décidé de supprimer de mon cache tout ce qui concerne rtbf, lavenir et babelio (y compris d'autres sous-domaines). Je suis déjà passé de 97 Go à 81 Go. Avec les 18 Go de lavenir.net supprimés précédemment, 30 % de mon cache était en fait occupé par deux sites: rtbf et lavenir.

## Quelques statistiques sociales

Il y a 9 mois, j'ai introduit des « fonctions sociales » dans offpunk, dont « share » et « reply ».

La commande reply fonctionne un peu trop bien pour moi. Je me suis surpris à répondre sans trop réfléchir à des billets de blog et à des capsules Gemini. Combien? Le dossier des réponses contient 76 entrées, ce qui signifie que j'ai répondu à 75 personnes. Certaines ont reçu plus d'une réponse de ma part. La réaction la plus fréquente était « OMG, je ne savais pas que quelqu'un lisait ce blog/cette capsule Gemini ».

Souvent, je n'ai reçu aucune réponse. Ce n'est pas grave: je ne réponds pas moi-même à tous les messages que je reçois. Mais je suis presque certain que, dans la plupart des cas, un humain a lu le message.

J'ai moi-même eu la surprise de recevoir des réponses à mes billets de la part d'utilisateurs d'offpunk.

## 5 ans d'« offpunking »

5 ans. 100 Go. C'est beaucoup d'information, plus que ce que je pourrais lire dans toute ma vie. Le fait que ces 100 Go soient surtout occupés par deux sites web « normaux » en dit long sur l'industrie du web moderne.

Mais la principale conclusion est à quel point offpunk fonctionne bien pour moi. Un peu trop bien, même.

Maintenant que je maîtrise l'Inbox 0, que j'ai un téléphone sans distractions et que je navigue hors ligne dans mes flux RSS, il m'arrive de m'ennuyer. Vraiment. C'est exactement ce que je voulais, ce que je cherchais depuis toutes ces années.

Ça a marché.

Mais, comme l'a dit Sandra, c'est difficile.

### À propos de l'auteur

Je suis Ploum, écrivain et ingénieur. J'aime explorer l'impact de la technologie sur la société. On peut s'abonner par e-mail ou par RSS. Je tiens à la vie privée et ne partage jamais votre adresse.

J'écris des romans de science-fiction en français. Pour Bikepunk, mon nouveau livre cycliste post-apocalyptique, mon éditeur cherche des contacts dans d'autres pays pour le distribuer dans d'autres langues que le français. Si vous pouvez aider, contactez-moi!

## Pourquoi ça compte
Ce retour d'expérience chiffré montre le poids réel du web moderne: deux sites d'actualité locale ont rempli à eux seuls 20 à 30 % d'un cache de 100 Go. Il illustre aussi une approche hors ligne et asynchrone du web, utile pour une veille tech qui cherche à réduire la dispersion.
