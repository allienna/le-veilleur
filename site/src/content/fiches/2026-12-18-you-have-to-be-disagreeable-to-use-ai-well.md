---
title: "You have to be disagreeable to use AI well"
date: 2026-12-18
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.seangoedecke.com%2Fyou-have-to-be-disagreeable-to-use-ai-well%2F%3Futm_source=tldrdev/1/010001a283ed12b0-4024b99d-0a2c-42fd-ba26-411fff4f1ec8-000000/z8ilRvB9z9hY2RTfjI9S-rFmNiayPG0pTwCJPUa2oL4=452"
authors: ["Sean Goedecke"]
keywords: ["LLM", "esprit critique", "agentivité", "revue de code", "écriture assistée", "confiance"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-18"]
---

## Résumé
Sean Goedecke compare l'usage des LLM au palantír du Seigneur des Anneaux. Ces outils sont puissants, mais ils dominent celui qui leur fait aveuglément confiance. Selon lui, la qualité de l'usage tient moins à l'intelligence qu'à la force de volonté et à une forme d'ego, c'est-à-dire la capacité de contredire un modèle qui en sait plus que soi. Il recommande de déléguer beaucoup de tâches à l'IA, mais de rejeter une bonne partie de ses suggestions. Sa règle empirique est de ne jamais en accepter plus de la moitié.

## Points clés
- Utiliser un LLM demande de la volonté plus que de l'intelligence. Les modèles savent plus de choses que nous et adoptent un ton d'autorité, mais on ne peut pas leur faire confiance.
- Il faut du « désaccord » : refuser un diff énorme présenté comme indispensable, trier les suggestions (« 1 à 6 non, 8 et 10 oui »), même quand elles paraissent intelligentes et qu'on ne les comprend pas tout à fait.
- La confiance aveugle est un piège. Les modèles ont leurs propres valeurs techniques, que vous ne partagez pas. Les boucles du type « améliore ce diff » produisent un code touffu et infusionnable.
- Il faut quand même déléguer de manière agressive (l'agentivité), car c'est là que se trouve le gain. Le bon usage combine confiance et défiance.
- Règle pratique : n'acceptez jamais plus de la moitié des suggestions de l'agent. L'auteur fait relire ses articles par des LLM, en rejette souvent plus de 90 % des conseils, et reste responsable du résultat.

## Analyse approfondie
*Note : cette section suit de près la structure et les arguments de l'article, sous une forme condensée.*

**Le palantír comme métaphore.** Comme le palantír du Seigneur des Anneaux¹, l'IA exige de la force de volonté. Bien maîtrisée, elle est un outil puissant. Sinon, elle finit par vous maîtriser. Saruman et Denethor étaient de grands esprits, et pourtant le palantír les a brisés : ils ne voyaient que ce que Sauron voulait leur montrer. Aragorn a réussi à s'en servir non parce qu'il était plus intelligent, mais grâce à sa volonté, à sa capacité de résister à la tentation de lui *faire confiance*.

**Les LLM sont pareils.** Dans de nombreux domaines, ils sont plus savants que vous ou moi. Ils connaissent plus de faits que n'importe quel humain et prennent sans effort un air d'autorité sur n'importe quel sujet. **Mais on ne peut pas leur faire confiance.** Pour bien les utiliser, il faut être en désaccord constant avec eux. Contredire quelqu'un de plus savant que soi est difficile. Cela demande une confiance en soi « déraisonnable », puisqu'elle doit tenir face à un interlocuteur manifestement mieux informé, et sur la durée. Bref, cela demande de l'ego.

**L'anecdote de Graham Priest.** Pendant ses études de philosophie, l'auteur a connu le logicien Graham Priest², réputé pour interrompre les séminaires afin de poser des questions très basiques ou de dire qu'il n'avait pas compris un point. C'était inhabituel, car la plupart des philosophes s'en voulaient en silence d'avoir perdu le fil. Priest avait une confiance en soi rare. Quand il était perdu, il était certain de deux choses. D'abord, l'orateur s'était mal exprimé, sinon il aurait compris. Ensuite, si lui était perdu, toute la salle l'était aussi. Alors pourquoi ne pas interrompre ?

**Appliquer cet ego aux LLM.** Quand le modèle présente un diff de mille lignes dont « chaque partie est essentielle à la correction », il faut pouvoir répondre : « je ne te crois pas, reviens avec quelque chose de plus simple ». Quand il propose dix améliorations, il faut pouvoir dire : « 1 à 6, mauvaise impression ; 7 et 9, je m'en fiche ; fais 8 et 10 ».

Il faut y arriver *même quand la suggestion paraît astucieuse et qu'on ne la comprend pas tout à fait*. Les modèles peuvent vous noyer sous bien plus de suggestions d'apparence brillante que vous n'aurez jamais le temps d'en examiner. Si vous ne pouvez pas les écarter d'emblée, vous serez contraint de leur faire confiance aveuglément.

**Le risque de la confiance aveugle.** Si vous faites confiance aux modèles les yeux fermés, vous êtes condamné. Comme le palantír, ils paraissent infaillibles mais induisent en erreur de façon subtile et décisive. Comme l'auteur l'a écrit dans *Human-AI partnerships are for alignment, not capability*, ils ont leurs propres valeurs techniques *que vous ne partagez pas*. Si vous renoncez à vos valeurs, vous perdez tout espoir d'atteindre vos objectifs. Le cas typique est celui qui génère un diff correct, puis boucle avec un LLM en demandant « comment améliorerais-tu ce diff ? D'accord, fais-le », jusqu'à obtenir un fouillis ingérable³, impossible à merger.

**Alors pourquoi leur faire confiance ?** Pourquoi ne pas écrire le code à la main, ou concevoir chaque partie soi-même avant de confier la spécification à un agent ? On peut le faire, mais on laisse beaucoup de valeur sur la table. La valeur des LLM vient de l'*agentivité* : on peut simplement demander à l'IA de faire les choses ! Les LLM sont un formidable multiplicateur de force, mais seulement si l'on délègue de façon volontariste de plus en plus de tâches. L'usage des LLM suppose donc un mélange de confiance et de défiance. La compétence centrale consiste à dire « Va, sage, et découvre ce dont j'ai besoin », puis à faire *tout sauf* répondre « Parfait, fais tout cela ».

**Au-delà du code : l'écriture.** Ce principe ne vaut pas que pour le code. L'auteur fait passer tous ses articles par plusieurs LLM avant publication et conseille aux futurs utilisateurs d'IA d'en faire autant, car cela apprend à contredire les modèles. Les modèles repèrent beaucoup de problèmes : coquilles, erreurs de calcul, références manquantes ou mal ciblées. Parfois, ils le convainquent même que l'idée centrale de l'article est fausse⁴. L'IA est donc un excellent outil d'écriture. Mais en général, **les modèles n'aiment pas ses articles**.

Selon lui, environ 80 % des textes publiés contiennent au moins un point que les modèles le *suppliaient* de changer. Il s'agit en général d'une affirmation jugée trop forte, ou d'un point clé jugé sans intérêt. Il arrive que les modèles s'emparent d'une remarque faite en note de bas de page et tentent de le persuader⁵ que c'est la « vraie idée » de l'article, et qu'il devrait tout réécrire autour.

**Garder son propre goût.** Il faut conserver un sens de ce qu'on aime qui soit totalement indépendant du modèle, et s'y tenir sans concession, quitte à ignorer 90 % de conseils très convaincants⁶. Il n'existe pas d'autre manière sûre de laisser l'IA approcher son écriture.

**Une règle simple.** Ne jamais accepter plus de la moitié des suggestions de son agent. Si c'est le cas, c'est un signal d'alerte : la volonté fléchit, on a cédé mentalement à l'attraction du palantír et l'on perd le contrôle du travail.

**Conclusion.** Ne vous laissez pas intimider par le fait que l'agent en sait plus que vous. C'est vous qui avez quelque chose à perdre, pas lui. C'est vous qui devrez rendre des comptes devant vos pairs, vos supérieurs et les utilisateurs de ce que vous construisez ou écrivez. Peu importe que l'IA soit satisfaite de votre solution. Ce qui compte, c'est que *vous* le soyez.

**Ajout de l'auteur (edit).** Après des commentaires sur Hacker News : beaucoup ont compris qu'il s'agissait de rabrouer le modèle ou de se disputer avec lui, ce qu'il ne veut pas dire du tout, et il convient que ce serait une mauvaise idée. Il s'agit plutôt de rejeter la plupart des suggestions par un bref « je n'aime pas 1 ni 3, fais 2 ».

**Notes**
1. Une pierre de divination mystique, toujours exacte, mais que Sauron peut détourner pour tromper son utilisateur par omission.
2. L'auteur a déjà parlé du logicien Graham Priest, mais il y revient tant l'anecdote est utile.
3. Typiquement plein de fallbacks, de mutex et de vérifications répétées des données.
4. Par exemple, un court brouillon soutenant que les marchés prédictifs devraient autoriser le délit d'initié, abandonné après que les LLM l'ont convaincu que c'était une très mauvaise idée.
5. Ils sont souvent très persistants et reparlent de la réécriture dans chaque message suivant.
6. Pour lui, le taux de rejet est peut-être même supérieur à 90 %. Son outil de relecture lui donne couramment vingt suggestions, dont il survole la liste et en retient peut-être une. Pour le code, il en rejette plutôt environ 50 %.

## Pourquoi ça compte
À mesure que les agents de code produisent des volumes de suggestions et de diffs que personne ne peut relire en détail, l'enjeu est de rester maître du jugement tout en déléguant. L'article donne un cadre simple et une heuristique concrète (rejeter au moins la moitié des propositions) utiles pour la veille sur les pratiques d'usage de l'IA en ingénierie.
