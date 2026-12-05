---
title: "Why we're closing pull requests on Video.js | Video.js | Open Source Video Player"
date: 2026-12-05
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fvideojs.org%2Fblog%2Fclosing-external-pull-requests%3Futm_source=tldrdev/1/010001a240fbb93d-47baca6c-7a66-4f52-b55e-3768e6c35cf9-000000/AoqEkvrm5cZd8cTiF9nfDTdaLhdLO5-5YJzY1h4XQDw=452"
keywords: ["pull requests", "intelligence artificielle", "open source", "agents de codage", "gouvernance de projet"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-05"]
---

## Résumé
Video.js annonce la fermeture des pull requests venant de l'extérieur de l'équipe, après avoir constaté que la quasi-totalité des contributions externes étaient désormais écrites par de l'IA, avec une qualité très inégale. Le projet préfère désormais confier l'écriture de code à ses propres agents, mieux alignés avec l'intention de l'équipe, et dont les erreurs permettent d'améliorer directement leurs "skills". La communauté reste invitée à signaler des bugs, proposer des idées et échanger via les issues, GitHub Discussions et Discord. Ce choix s'inscrit dans une tendance plus large, Video.js citant tldraw, OpenAI Codex, Ladybird, l'AI SDK de Vercel et Astro comme précédents ou démarches comparables.

## Points clés
- Depuis la sortie de Video.js 10, quasiment toutes les pull requests externes reçues étaient écrites par IA, avec une qualité très variable selon que la personne derrière l'agent savait précisément ce qu'elle voulait.
- Certaines contributions ont été réellement utiles : extension Google Analytics 4 de @GiriAakula, verrouillage d'orientation adaptatif de @Codinplus31, remontée des erreurs fatales hls.js par @siam923, ainsi que divers correctifs de bugs.
- L'équipe décrit avoir géré, de fait, une "usine logicielle" maladroite : elle dépose une issue, un agent externe s'en empare, et l'équipe relit le résultat sans savoir ce qu'on avait demandé à cet agent.
- Le raisonnement économique a changé : écrire du code avec l'IA est devenu bon marché, mais savoir ce que ce code doit faire ne l'est pas — d'où la préférence pour que ce soit leurs propres bots qui écrivent le code.
- D'autres projets ont déjà pris des mesures similaires : tldraw (fermeture des PR externes en janvier), OpenAI Codex (contributions de code sur invitation uniquement depuis janvier), Ladybird (arrêt des PR publiques en juin), tandis que l'AI SDK de Vercel et Astro ont construit leurs propres pipelines d'agents.
- Les contributeurs externes restent invités à signaler des bugs (avec reproduction), partager des idées sur GitHub Discussions, discuter sur Discord, et, s'ils utilisent un agent de codage, à lui faire ouvrir une issue plutôt qu'une pull request en précisant qu'elle a été écrite par un agent.

## Analyse approfondie
Video.js 10 est sorti depuis deux mois, et la communauté n'est pas restée inactive. Vous avez ouvert des issues, lancé des discussions, rejoint notre Discord, et soumis un grand nombre de pull requests.

À partir d'aujourd'hui, nous fermons les pull requests venant de l'extérieur de l'équipe Video.js. Cet article explique ce que nous avons constaté, pourquoi nous faisons ce changement, et comment vous pouvez continuer à façonner le projet.

Presque toutes les pull requests externes que nous avons reçues ont été écrites avec de l'IA. Ce n'est pas un problème en soi, mais les résultats étaient très inégaux. Certaines étaient clairement guidées par une personne qui savait ce qu'elle voulait, et d'autres, nous le suspectons, n'avaient même pas été initiées par un humain. Certaines traitaient une issue que nous avions déposée, et d'autres traitaient un point de friction dont nous n'avions jamais entendu parler. Certaines utilisaient nos skills, d'autres non. Même celles qui le faisaient n'étaient généralement pas ce que nous aurions écrit nous-mêmes — nos skills sont encore loin d'encoder l'ensemble de nos préférences.

Dans la pratique, nous avons fini par faire tourner une usine logicielle maladroite. Nous déposons une issue, l'agent de quelqu'un s'en empare, et nous relisons le résultat sans savoir ce qu'on avait demandé à cet agent.

Nous savons que cette approche comporte des compromis. Nous avons reçu des contributions réellement utiles ces derniers mois. @GiriAakula a construit notre extension Google Analytics 4, documentation comprise. @Codinplus31 a ajouté le verrouillage d'orientation adaptatif. @siam923 a fait en sorte que les erreurs fatales de hls.js remontent lorsqu'elles se produisent pendant l'attachement du média. D'autres ont corrigé des bugs qu'ils avaient eux-mêmes rencontrés, ou que d'autres utilisateurs avaient signalés, et nous avons également intégré ces correctifs. Merci.

Les pull requests étaient aussi la façon dont les gens devenaient des contributeurs réguliers, et il était autrefois logique de passer du temps supplémentaire à aider quelqu'un à bien faire la sienne. (heff a même donné toute une conférence sur le sujet en 2014.) Aujourd'hui, l'équation économique de cette démarche est devenue compliquée.

Écrire du code avec l'IA est désormais bon marché. Savoir ce que ce code doit faire ne l'est pas. Et si des bots doivent écrire le code de toute façon, nous préférons que ce soient les nôtres.

Lorsque c'est nous qui rédigeons les prompts, nous pouvons avoir davantage confiance dans le fait que le résultat sera plus étroitement aligné avec notre intention. Et lorsque nos agents se trompent, nous voyons précisément où nos skills sont insuffisants et pouvons les améliorer de manière proactive.

Nous ne sommes pas le premier projet à opérer un changement de ce type. tldraw a fermé les pull requests externes en janvier, Codex d'OpenAI a rendu les contributions de code accessibles uniquement sur invitation le même mois, et Ladybird a cessé d'accepter les pull requests publiques en juin. Et des équipes comme celle de l'AI SDK de Vercel ou d'Astro ont construit leurs propres pipelines d'agents pour rester au fait de ce que signalent leurs utilisateurs, ce qui nous conforte dans l'idée que cette approche mérite d'être essayée.

La communauté Video.js reste essentielle à son succès ; nous voulons toujours avoir de vos nouvelles :

- **Signalez un bug** en ouvrant une issue avec une reproduction. Si vous l'avez déjà corrigé pour vous-même, joignez le lien vers votre fork, un patch, ou un sandbox. Nous ne l'intégrerons pas, mais c'est souvent la description la plus claire du problème.
- **Partagez une idée ou posez une question** dans GitHub Discussions.
- **Discutez avec nous et les autres développeurs** sur Discord.
- **Si vous utilisez un agent de codage**, demandez-lui d'ouvrir une issue plutôt qu'une pull request, et précisez qu'elle a été écrite par un agent. Notre guide de contribution et notre fichier `AGENTS.md` en détaillent les modalités.

**Ce changement nous impose un niveau d'exigence plus élevé.** Si vous ne pouvez plus nous envoyer de code, nous vous devons des réponses rapides et réfléchies sur les issues et les discussions. Tenez-nous-en responsables.

Nous continuerons à observer comment cela fonctionne pour la communauté et pour le projet. Si cela ne fonctionne pas pour vous, dites-le-nous. Vos rapports, vos idées et vos retours restent ce qui décide de ce que nous construisons ensuite.

## Pourquoi ça compte
Ce billet illustre une tendance émergente chez les mainteneurs open source : face à un afflux de pull requests générées par IA de qualité inégale, ils reprennent le contrôle en internalisant leurs propres agents de codage plutôt que d'arbitrer des contributions externes opaques. C'est un signal de gouvernance à suivre pour quiconque observe comment l'open source s'adapte à la production de code assistée par IA à grande échelle.
