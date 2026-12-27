---
title: "Dark factory : avant d’éteindre la lumière"
date: 2026-12-29
description: "Des agents qui écrivent le code, et plus personne pour le relire. Qui le fait vraiment, ce qui coince, et ce qu’il nous restera à transmettre."
themes: [Leadership, Tech, IA]
image: dark-factory.png
---

Le 6 février 2026, une équipe de trois ingénieurs chez StrongDM a publié [son manifeste](https://factory.strongdm.ai/). Il tient en deux interdits : aucun humain n’écrit le code, aucun humain ne le relit. Détail savoureux, l’entreprise vend de la gestion d’accès, donc de la sécurité.

Cette façon de produire avait reçu un nom quelques jours plus tôt. Dans [son échelle de l’autonomie](https://simonwillison.net/2026/Jan/28/the-five-levels/), Dan Shapiro appelle « dark factory » le dernier niveau : une boîte noire où entrent des specs et d’où sort du logiciel. L’image vient d’une usine de Fanuc peuplée de robots. Personne n’y travaille, alors on n’allume pas.

J’ai un aveu à faire : Le Veilleur fonctionne déjà un peu comme ça. Il a sa propre boîte mail, où arrivent ses newsletters. Chaque matin à 6 h, [un job dans le cloud](https://github.com/allienna/le-veilleur) les lit, va chercher les articles de fond, rédige le sien et le publie. Tout seul. Il fabrique des articles, pas du logiciel, et une erreur s’y corrige facilement. Pour le code d’une équipe, la question est plus sérieuse : que faut-il avant d’éteindre la lumière ?

## Beaucoup d’usines, très peu dans le noir

On mélange souvent deux choses : l’usine où les agents écrivent tout, et celle où plus personne ne lit. La première se répand. La seconde reste rare, et Shapiro lui-même ne parlait en janvier que d’une poignée de gens, dans des équipes de moins de cinq personnes.

| Cas | Qui écrit le code | Qui le lit | Ce qu’on en sait |
| --- | --- | --- | --- |
| [StrongDM](https://factory.strongdm.ai/) | Les agents | Personne | Une petite équipe lancée en juillet 2025 |
| [Stripe, « minions »](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2) | Les agents | Un humain | Plus de 1 300 pull requests fusionnées par semaine |
| [Warp Factories](https://techcrunch.com/2026/08/18/warps-new-system-is-an-out-of-the-box-software-factory-for-ai-development/) | Les agents, étape par étape | Au choix de l’équipe | Une usine sur étagère ; Warp dit automatiser 30 à 35 % de ses propres tâches |

Ces chiffres viennent des entreprises elles-mêmes. Le cas de Stripe est le plus impressionnant en volume, et c’est justement une usine éclairée.

## Ce qui se passe entre le besoin et la production

![La chaîne d’une usine logicielle : besoin, spec et scénarios, agent, contrôles, puis relecture humaine ou livraison directe en production](/le-veilleur/images/dark-factory-schema.png)

Le modèle n’est qu’une pièce de la chaîne. Chez Stripe, chaque agent travaille sur [une machine cloud jetable](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2), prête en une dizaine de secondes, sans accès à la production ni aux vraies données. S’il casse quelque chose, il casse son bac à sable. Les étapes prévisibles, comme le linter ou le push, restent du code ordinaire. Et après deux passages en intégration continue, un humain reprend la main.

StrongDM a dû aller plus loin, puisque personne ne relit. L’équipe a cloné le comportement d’Okta, de Slack ou de Jira pour dérouler [des milliers de scénarios par heure](https://factory.strongdm.ai/). Ces scénarios décrivent ce qu’un utilisateur doit réussir à faire. Ils sont souvent rangés hors du dépôt de code, pour que l’agent ne puisse pas ajuster l’examen à sa copie.

Les gens de data reconnaîtront l’idée : c’est le jeu de test qu’on cache au modèle pendant l’entraînement.

## Là où ça coince

**On écrit beaucoup plus qu’on ne livre.** Une [étude du NBER](https://econpapers.repec.org/RePEc:nbr:nberwo:35275) a suivi plus de 100 000 développeurs sur GitHub. Avec les trois générations d’outils cumulées, l’activité de code grimpe de 180 %. Les versions réellement publiées, de 30 %.

**La file d’attente se déplace vers la relecture.** À Harvard, [deux chercheurs](https://fion.ac/jellyfish.pdf) ont observé 655 entreprises. Un an après l’arrivée des agents, le délai entre relecture et fusion a augmenté de 56 %. Ces deux travaux n’ont pas encore été relus par des pairs, et le second prévient que ses estimations sont bruitées.

Voilà le meilleur argument en faveur du noir : si la relecture bloque, supprimons-la. Je comprends la tentation. Mais trois problèmes restent ouverts.

1. **Qui contrôle le contrôleur ?** Quand la même famille de modèles code et juge, elle peut rater deux fois la même chose. Un [juriste de Stanford](https://law.stanford.edu/2026/02/08/built-by-agents-tested-by-agents-trusted-by-whom/) rapporte que des agents de StrongDM avaient écrit `return true` : le test passe, le logiciel ne fait rien.
2. **Qui comprend encore le système ?** Addy Osmani raconte [l’expérience de Dex Horthy](https://addyosmani.com/blog/software-factories/), qui a fait tourner une usine automatique pendant environ quatre mois sans lire le code. Le jour de la grosse panne, il a fallu chercher à la main dans un code que personne ne connaissait.
3. **Qui paie ?** StrongDM fixe un repère d’au moins 1 000 dollars de tokens par ingénieur et par jour. Simon Willison en déduit [environ 20 000 dollars par mois](https://simonwillison.net/2026/Feb/7/software-factory/), et trouve l’idée nettement moins séduisante à ce prix.

Je me suis posé la première question pour Le Veilleur. A-t-il déjà publié une erreur ? Pas que je sache. Il s’appuie beaucoup sur les sources qu’il lit, et des contrôles valident la qualité des articles. Mais « pas que je sache », c’est la réponse de quelqu’un qui a éteint la lumière. La prochaine version croisera plusieurs sources, et pourra donc mal attribuer une information ou se tromper de sujet. Ses contrôles devront progresser en même temps qu’elle.

Il y a aussi la question que personne n’aime poser en comité : en cas d’incident, qui est responsable d’un code que nul n’a lu ?

## Mon avis : un variateur plutôt qu’un interrupteur

Les dark factories me font envie et un peu peur, les deux à la fois.

Envie, parce que notre capacité de développement peut être décuplée. Et parce que regarder une IA développer sur mon Mac n’apporte pas beaucoup de valeur. Autant que ça se passe de manière transparente, sur des instances cloud ou ailleurs. Les études citées plus haut me rappellent quand même qu’écrire dix fois plus ne veut pas dire livrer dix fois plus.

J’aime les automatisations qui tournent seules et qui livrent un résultat. La première version de mon second brain, l’assistant qui m’aide à m’organiser, me demandait beaucoup trop de validations. Je l’ai reconstruit. Aujourd’hui il tourne en local sur mon Mac, avec des agents qui requalifient les besoins et vérifient l’avancement des tâches. J’y applique une règle simple : l’automatique est permis par défaut, tant que je peux revenir en arrière.

Cette règle marche bien pour décider où éteindre. Une montée de version, un test instable, une page interne : si l’agent se trompe, on annule et on n’en parle plus. L’authentification, la facturation ou une migration de données ne s’annulent pas aussi facilement. Là, je laisse allumé.

La data demande une prudence de plus. Un pipeline peut finir au vert et livrer un chiffre faux. Si le référentiel n’est pas clair pour nous, il ne le sera pas davantage pour un agent, qui se trompera seulement plus vite.

**Pour les développeurs**, le travail remonte vers la conception des contrôles. Il faut savoir dire ce qui prouverait que ça marche, avant que le code existe.

**Pour les équipes produit**, l’usine a un effet moins confortable : une spec floue ne sera plus rattrapée par un développeur qui passe une tête pour demander « tu voulais dire quoi, là ? ». L’agent, lui, livrera ce qui est écrit.

**Pour les juniors**, et c’est là que j’ai un peu peur pour mon métier, le risque est de se perdre dans un écosystème complètement automatisé. Beaucoup arrivent sur le marché en ce moment. Certains ne sauront peut-être pas faire les étapes qui restent humaines : relire, tester, qualifier un besoin, auditer la sécurité. Or ce sont exactement les compétences qu’il faut pour surveiller une usine.

**Pour les managers**, compter les pull requests n’a plus grand sens. Je regarderais plutôt ce qui arrive chez l’utilisateur, ce qu’on a dû annuler, et le nombre de personnes capables d’expliquer le système un jour de panne.

## Remplacés ? Je crois plutôt qu’on va se réinventer

Que faire faire à un junior qui arrive dans une équipe où les agents écrivent déjà tout le code ? Je n’ai pas de réponse, et je suis assez tiraillé.

J’en parlais la semaine dernière avec un collègue. Beaucoup de gens annoncent que le métier de développeur sera complètement remplacé. Mon point de vue est un peu différent. Oui, les tâches d’aujourd’hui seront automatisées, par des agents ou par une factory. Mais tout un nouveau pan du métier d’ingénieur logiciel reste à inventer.

On a déjà vécu ça. Des développeurs qui faisaient de l’on-premise dans les années 90 sont passés à Internet. Ils ont appris le HTML et tout le reste, et certains ont pris le pas très vite. C’est ce qu’on essaie de faire chez SFEIR, en se formant et en utilisant l’IA au quotidien, pour répondre demain à des besoins qu’on ne maîtrise pas encore.

Je serais bien incapable de vous dire ce que sera le métier de data engineer dans cinq ans. Il n’existera peut-être plus. Il sera peut-être méconnaissable, porté par des architectures que personne n’a encore dessinées. Mais je sais ce que je tiens à transmettre à un junior : la compréhension globale d’un système.

Au fil de ma carrière, je suis passé de Java à JavaScript, puis à Python et à Go. J’ai même testé un peu de Rust. Au bout d’un certain temps, les langages se ressemblent, et on finit par leur faire faire ce qu’on veut. Le plus important est de savoir ce qu’on veut faire, et de tirer pleinement parti du langage pour y arriver.

Pour moi, un bon développeur se reconnaît à tout ce qu’il met autour du code : l’observabilité, la sécurité, l’architecture, la redondance, le respect de règles comme le RGPD. Ce n’est pas forcément celui qui livre la solution le plus vite. Ces pratiques, le mouvement craft les défend depuis longtemps. Et si les agents écrivent le code, c’est bien ce « tout autour » qu’il nous restera à tenir.

## Par où commencer en janvier

1. Choisissez une corvée répétitive et facile à annuler.
2. Écrivez les scénarios de réussite avant de lancer l’agent, et rangez-les hors de sa portée.
3. Faites-le tourner dans un environnement isolé, sans données réelles.
4. Relisez tout pendant quelques semaines, en notant ce que la relecture attrape vraiment.
5. Si elle n’attrape plus rien, baissez la lumière sur cette tâche. Sur celle-là seulement.

Le quatrième point est le plus ingrat, et c’est lui qui donne le droit de passer au cinquième.

Bonne fin d’année à tous. Et vous, quelle est la première tâche que vous laisseriez tourner dans le noir ?

## Sources

- StrongDM, [Software Factory](https://factory.strongdm.ai/), février 2026
- Simon Willison, [The Five Levels](https://simonwillison.net/2026/Jan/28/the-five-levels/), janvier 2026, et [sa visite chez StrongDM](https://simonwillison.net/2026/Feb/7/software-factory/), février 2026
- Stripe, [Minions, partie 2](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2)
- TechCrunch, [Warp Factories](https://techcrunch.com/2026/08/18/warps-new-system-is-an-out-of-the-box-software-factory-for-ai-development/), août 2026
- Addy Osmani, [Software Factories, Light and Dark](https://addyosmani.com/blog/software-factories/), juillet 2026
- Demirer, Musolff et Yang, [Writing Code vs. Shipping Code](https://econpapers.repec.org/RePEc:nbr:nberwo:35275), NBER, mai 2026
- Chen et Stratton, [Artificial Intelligence in the Firm](https://fion.ac/jellyfish.pdf), Harvard, version de décembre 2026
- Stanford Law School, [Built by Agents, Tested by Agents, Trusted by Whom?](https://law.stanford.edu/2026/02/08/built-by-agents-tested-by-agents-trusted-by-whom/), février 2026
