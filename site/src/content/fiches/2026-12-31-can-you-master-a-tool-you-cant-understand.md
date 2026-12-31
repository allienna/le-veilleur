---
title: "Can You Master a Tool You Can’t Understand?"
date: 2026-12-31
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.dbreunig.com%2F2026%2F12%2F29%2Fcan-you-master-a-tool-you-can-t-understand.html%3Futm_source=tldrai/1/010001a2c75137d2-13613cd9-ca82-4a2b-8f6c-41a732318bcb-000000/NFt0N5RZZ2Shxdys62jx0qRgYsn8SAO1B35oeCL6da4=452"
canonical_url: "https://www.dbreunig.com/2026/12/29/can-you-master-a-tool-you-can-t-understand.html"
authors: ["Drew Breunig"]
keywords: ["Claude Code", "compaction du contexte", "Opus 5.6", "agents de code", "opacité des modèles", "traces d'agents"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-31"]
---

## Résumé
Drew Breunig soutient que les agents de code sont des outils opaques, qui ne s'apprennent que par l'usage et changent trop vite pour être vraiment maîtrisés. Pour vérifier son impression d'une compaction dégradée dans Claude Code, il a fouillé ses traces et le code source public de l'outil. Il constate un prompt de compaction modifié le 9 décembre, des résumés devenus des index de pointeurs et un Opus 5.6 qui relit beaucoup de fichiers après coup, sans pouvoir prouver que cela cause les dérives observées. Il conclut qu'il vaut mieux façonner son environnement de travail selon ses intentions que d'apprendre les manies d'un modèle.

## Points clés
- Depuis le 9 décembre, Claude Code ne demande plus de brouillon d'analyse avant le résumé de compaction, et le temps médian de compaction de l'auteur a été divisé par deux.
- Avec Opus 5.6, la section consacrée aux fichiers et au code est deux fois plus courte qu'à l'habitude.
- Au premier tour après compaction, Opus 5.6 lit dans les fichiers plus de deux fois le volume contenu dans le résumé.
- L'auteur ne peut pas exclure d'autres causes : ses dépôts, ses prompts, ses skills, ses fichiers `AGENTS.md` ou les garde-fous d'Anthropic.
- Suivre les réglages par défaut du modèle ne suffit pas pour un travail inhabituel, et ces réglages changent d'une version à l'autre.

## Analyse approfondie
### Le résumé garde l'adresse, le dépôt dicte la suite

La compaction est le moment où un agent, à court de place dans sa fenêtre de contexte, résume la conversation pour repartir de ce résumé. Tout ce qui n'y figure pas sort de sa mémoire immédiate. Jusqu'à début décembre, Claude Code demandait au modèle deux blocs : une analyse, sorte de brouillon, puis le résumé proprement dit. Après deux mois d'essais et sept prompts candidats, le brouillon a disparu.

L'effet le plus frappant porte sur les fichiers. Les anciens résumés pouvaient détailler une méthode avec ses cas limites, ses formules de seuil, ses bornes et la liste des tests passés. Les nouveaux tiennent en une ligne par fichier : son chemin, quelques noms de fonctions, un décompte de tests. C'est une carte pour aller relire, pas une mémoire. Ce comportement n'est pas demandé par le prompt, dont le gabarit sur les fichiers reste affiché mais n'est pas suivi par Opus 5.6. Une version d'essai d'octobre autorisait à remplacer par un pointeur tout détail récupérable, mais cette consigne n'a pas été retenue.

Parallèlement, Opus 5.6 lit presque deux fois plus de fichiers par appel que les modèles précédents, et une plus grande part de chacun. Après compaction, avant même le message suivant de l'utilisateur, il a donc déjà absorbé une masse de code bien supérieure au résumé. Le résumé cite certes davantage les messages de l'utilisateur, mais en liste, coupés de leur contexte : « Oui, tente ton expérience » ne dit plus de quelle expérience il s'agit.

Le mécanisme proposé est le suivant : l'intention exprimée pendant la session pèse moins que les indices trouvés sur le disque. Dans un dépôt ordonné et bien commenté, l'échange reste sans conséquence. Dans un chantier exploratoire, jonché de fichiers jetables et d'essais abandonnés, le modèle peut prendre une piste morte pour un objectif. Cela concorde avec les griefs de l'auteur sur son projet SideQuestions : plusieurs variables modifiées à la fois, de meilleurs résultats sans savoir pourquoi, un objectif imaginé à la place du but réel, qui était d'apprendre.

Une déduction s'ajoute : tous les détails perdus ne se valent pas. Une formule se retrouve en relisant le code. L'hypothèse en cours de test, la variable à ne pas toucher ou la raison d'un abandon ne s'y trouvent que si quelqu'un les y a écrites.

### Deux changements en même temps, une cause non isolée

L'enquête repose sur les traces d'un seul utilisateur, complétées par la lecture du code de l'outil. C'est plus solide qu'une impression, et la modification du prompt est un fait vérifiable. La suite demande plus de prudence. Le retrait du brouillon et l'arrivée d'Opus 5.6 se produisent à la même période, et le raccourcissement des résumés est observé avec les deux à la fois. Rien ne dit quelle part revient au prompt et quelle part au modèle. Rejouer les mêmes sessions compactées avec l'ancien et le nouveau prompt, à modèle constant, permettrait de trancher ; la démarche de l'article ne va pas jusque-là.

Surtout, les mesures décrivent la forme du contexte, pas la qualité du travail qui suit. Aucune comparaison n'établit que les erreurs sont plus fréquentes après compaction, ni qu'un résumé long les éviterait. La moitié du temps gagnée est un bénéfice chiffré ; le coût reste une hypothèse plausible, que l'auteur présente d'ailleurs comme telle. Son rituel consistant à vider la session avec `/clear` et à rédiger son propre récapitulatif n'est donc ni validé ni réfuté.

L'épisode nuance aussi l'idée de départ d'un outil sans documentation ni code à inspecter. Le modèle reste une boîte noire, mais son enveloppe logicielle a livré ici un changement daté. Une équipe qui conserve ses traces peut repérer ce type de rupture ; l'auteur recommande pour cela l'outil AgentsView, qui centralise celles de plusieurs agents. Sans historique, il ne lui reste que le ressenti.

### Des réflexes périssables aux dépôts entretenus

L'auteur prend au sérieux l'objection la plus forte : pourquoi étudier des manies qu'un meilleur modèle rendra caduques ? Des ingénieurs d'Anthropic avec qui il échange conseillent de suivre la pente naturelle du modèle, et son fils de 10 ans obtient des jeux ambitieux en disant simplement ce qu'il veut.

Deux limites sont opposées à cette voie. D'abord, elle suppose un travail proche de ce que le modèle connaît : un système hérité, des contraintes métier ou une recherche inédite n'en font pas partie. Ensuite, les choix par défaut d'aujourd'hui ne seront pas ceux de demain, et ils laissent des dépôts marqués. La prose ampoulée d'Opus 5 s'était répandue dans la documentation, les commentaires et les skills ; les modèles suivants, Opus 5.5 compris, l'ont reprise en la lisant, et il a fallu l'extraire du code.

Cet exemple rejoint l'enquête sur la compaction : si le résumé renvoie aux fichiers et que le modèle en lit beaucoup, le dépôt devient une instruction permanente. Le ménage des essais abandonnés et la consignation écrite du but d'une expérience cessent d'être de la simple hygiène. La conclusion de l'auteur, soigner un environnement qui reflète ce que l'on veut plutôt que les tics d'un modèle, est toutefois moins nette qu'elle n'en a l'air. Savoir ce qu'un agent va lire, et ce qu'il en tirera, relève encore de cette connaissance intuitive et périssable. Le texte défend une direction raisonnable, tirée d'une expérience personnelle, sans montrer qu'elle résiste mieux au changement de modèle que les réflexes qu'elle remplace.

## Pourquoi ça compte
Une mise à jour d'un agent de code peut modifier ce qu'il retient d'une longue session, donc son comportement, indépendamment de ce que l'utilisateur lui a demandé. Cela plaide pour conserver les traces et pour écrire dans le dépôt les intentions qui doivent survivre à une compaction.
