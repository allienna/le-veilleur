---
title: "Go Contributions in the LLM Era"
date: 2026-12-17
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fgo.dev%2Fblog%2Fllm-era%3Futm_source=tldrdev/1/010001a27ec8c14b-56b9ed4c-e4f5-4e89-aa36-107a27b00cc1-000000/j5Pu_nWsZna9JAe6bq16yO1xyrKzOfG43xMzlg-sMiE=452"
keywords: ["Go", "LLM", "open source", "revue de code", "contributions", "maintainers"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-17"]
---

## Résumé
Le projet Go constate que les LLM ont fait exploser le volume de contributions : le nombre de CL a plus que doublé en trois mois, et les contributions « occasionnelles » ont triplé avec un taux d'acceptation tombé à 30 %. Contribuer ne coûtant presque plus rien, la valeur d'une contribution se déplace du « quoi » vers le « pourquoi », donc vers le jugement humain. Le projet pose une politique claire : les contributeurs doivent avoir relu et compris leur travail avant de solliciter une revue, et la responsabilité incombe aux humains, pas aux outils. Les contributions qui ne respectent pas ces règles pourront être fermées sans revue, et les récidivistes bannis.

## Points clés
- Le nombre de CL (équivalent des pull requests chez Go) a plus que doublé en trois mois sur un an, et le rythme s'accélère. Les contributions « casual » ont triplé, avec seulement 30 % d'intégration.
- La revue humaine reste indispensable pour les logiciels fondamentaux (sécurité, finance, santé, OS, compilateurs) : simplicité, lisibilité et maintenabilité à long terme sont des valeurs de Go que les LLM ne savent pas arbitrer seuls.
- Déverser du code non relu sur les mainteneurs rompt le contrat social de l'open source, car l'effort de revue dépasse désormais celui de l'écriture.
- Règles imposées : auto-relecture, respect du style du projet, capacité à expliquer chaque ligne modifiée, interdiction de lister une IA comme co-auteur, justification de l'importance de chaque bug ou correctif, et résumé de CL rédigé de préférence à la main.
- Sanctions et outils envisagés : fermeture sans revue, bannissement en cas de récidive, fichier `AGENTS.md`, auto-attestation des nouveaux contributeurs. La politique est présentée comme provisoire.

## Analyse approfondie
*Note : cette section reformule et traduit fidèlement le contenu de l'article dans ses grandes lignes et sa structure, sans en reproduire le texte intégral.*

### Go Contributions in the LLM Era (Les contributions à Go à l'ère des LLM)

**Contexte.** Début 2026, les systèmes d'IA générative accessibles au public sont devenus nettement plus aptes à produire du code fonctionnel, et ils ont continué à progresser sur l'année. Les LLM dotés de capacités de raisonnement et de harnais agentiques sophistiqués analysent, déboguent et génèrent du code à un niveau d'expert. Entre les mains de développeurs responsables et expérimentés, ce sont des outils puissants. (Dans l'article, « LLM » désigne au sens large les systèmes et agents d'IA générative basés sur des LLM.)

Mais ils peuvent aussi engendrer une charge considérable. Leur production n'est limitée que par l'imagination de leurs utilisateurs et le coût des tokens. Les projets open source voient grandir le déséquilibre entre contributeurs et mainteneurs : la masse de contributions générées par LLM alourdit la charge de ceux qui doivent garantir la cohérence de l'architecture et de la vision, et maintenir le code dans la durée.

Go n'y échappe pas. Sur les trois derniers mois, le total des CL a plus que doublé par rapport à la même période de l'an dernier, et la tendance s'accélère. Les contributions « casual »¹ ont triplé, tandis que leur taux d'intégration a été divisé par deux, à 30 %. Les LLM ont supprimé la barrière à l'entrée : toute personne connectée peut produire une contribution plausible sans rien connaître du projet. Contribuer étant devenu bon marché, la valeur d'une contribution passe du *quoi* (n'importe qui peut solliciter un LLM) au *pourquoi* (la contribution mérite-t-elle d'exister ?). Le jugement est plus crucial que jamais.

### Pourquoi la revue humaine compte

Pour certains logiciels, on peut soutenir que le code généré n'a besoin ni de revue humaine ni d'une compréhension détaillée. Le vibe-coding permet de créer vite des applications, prototypes, pages web élaborées, jeux, etc. Des tests en boîte noire y suffisent peut-être à juger si cela « fonctionne ». Un bug occasionnel est tolérable car facilement repéré et sans danger pour une pile de dépendances ou des machines physiques ; les risques sont jugés négligeables et la vélocité prime sur la maintenabilité.

À l'inverse, les logiciels de sécurité, de banque, de santé, de contrôle industriel et, par extension, les fondations sur lesquelles ils reposent (systèmes d'exploitation, bibliothèques, compilateurs, bases de données) doivent satisfaire des critères bien plus stricts. Leurs bugs peuvent poser de graves risques et doivent être évités autant que possible. Les tests en boîte noire ne suffisent pas, la maintenabilité exige des choix de conception délibérés et la vélocité n'est pas la priorité. Go pouvant servir à construire de tels logiciels, le projet doit s'astreindre aux meilleures pratiques d'ingénierie, ce qui inclut la revue humaine.

Plusieurs raisons la justifient :
- Simplicité, lisibilité et maintenabilité sont des valeurs centrales de Go. Les LLM n'ont pas le jugement pour les défendre ou les équilibrer seuls, et une fois qu'elles s'érodent dans une grande base de code, la pente est quasi irréversible.
- Les LLM sont des outils puissants pour écrire et raisonner sur du code, et il est tentant de les laisser remplacer la compréhension humaine. Mais humains et LLM ont des forces et faiblesses différentes. Plutôt que d'échanger des modes de défaillance humains contre des modes de défaillance de LLM, mieux vaut combiner le jugement humain avec la puissance de génération et d'analyse des LLM.
- Écrire du code, et dans une moindre mesure le relire, apporte des enseignements qui dépassent la production d'un artefact : comprendre en profondeur le logiciel aide à mieux organiser le code, simplifier le système ou repérer où l'API doit évoluer. Sans cela, les ingénieurs perdent de l'expérience et les juniors risquent de ne jamais acquérir celle qui permet de trancher. La base de code de Go a aussi une vocation pédagogique, en montrant ce que sont du Go de qualité et des API canoniques, ce dont humains et LLM ont profité.
- Parallèle avec les mathématiques : le chemin vers une preuve compte autant que le résultat, sinon plus. La perte de compréhension causée par l'automatisation y est profonde (l'article renvoie à « Mathematics in the age of AI ») et trouve de nombreux échos en logiciel.

### Le contrat social de l'open source

Les LLM contribuent à rompre le contrat social dans l'industrie logicielle, en particulier l'open source, comme en témoigne l'envolée de la charge de revue et de tri. Avant eux, l'effort d'implémentation dépassait généralement celui de la revue, ce qui régulait naturellement le cycle. Les rapports de bugs reposaient presque toujours sur un comportement réellement observé, donc avec un impact réel, et les contributeurs avaient un intérêt personnel dans leur contribution. Aujourd'hui, les incitations des mainteneurs, contributeurs et utilisateurs sont gravement désalignées. Reporter sur les mainteneurs une production machine non relue brise le respect mutuel dont l'open source dépend. Si l'auteur n'a pas pris le temps de relire sa contribution et de l'assumer, il est inacceptable et peu professionnel d'attendre d'un mainteneur qu'il y consacre son temps rare.

### Attentes envers les contributeurs de Go

**Désormais, le projet Go attend des contributeurs qu'ils aient relu eux-mêmes et parfaitement compris leurs contributions avant de demander une revue ou de soumettre un rapport de bug.** La responsabilité des contributions revient aux personnes, non à l'IA ou à d'autres outils. Les contributeurs doivent assumer et défendre leur travail, quelle que soit la manière dont il a été écrit.

Concrètement, la politique attend que :
- Le contributeur ait relu toute contribution (code, messages de commit, documentation, rapports de bugs) avant de demander une revue ou de l'envoyer. Cela inclut de curer le contenu généré par LLM si nécessaire.
- Le code et la documentation respectent les standards de Go, y compris un style de code et de documentation cohérent avec l'existant.
- Le contributeur puisse expliquer *chaque ligne modifiée* ou discuter en détail d'un ticket commenté.
- Les outils d'IA ne soient pas listés comme co-auteurs : seuls les humains peuvent endosser cette responsabilité et signer la CLA.
- Les rapports de bugs et correctifs indiquent clairement leur importance : quel est le rayon d'impact, affecte-t-il de vrais utilisateurs et projets ou seulement hypothétiquement ? Tout ticket ne mérite pas d'être corrigé.
- Les descriptions de CL comportent un résumé concis en tête, de préférence écrit à la main.

Cette dernière exigence sert de *garde-fou* : il est difficile de rédiger une description cohérente sans comprendre le changement. Dans l'historique, les descriptions de CL sont la documentation principale de ce qui a changé et pourquoi. Les LLM savent les écrire, mais elles sont souvent trop verbeuses et pleines de détails sans importance. Les rédiger soi-même, ou au moins curer soigneusement le texte généré, demande un peu plus d'effort ; si c'est trop, la CL n'est peut-être pas si importante et il est inutile de faire perdre du temps au relecteur.

Si une contribution ne respecte pas ces attentes, les mainteneurs peuvent la fermer sans revue. En cas de violations répétées, l'utilisateur peut être banni.

Le projet explore aussi des approches techniques : un fichier `AGENTS.md` expliquant directement les attentes aux LLM, et une auto-attestation des nouveaux contributeurs lors de la soumission des CL. D'autres projets ont des règles similaires : politiques IA de Flutter, politique d'usage des outils IA de LLVM, et celle de la Bytecode Alliance.

L'idée générale : chaque contributeur doit faire de son mieux avant de demander une revue ou de poster sur un ticket. Envoyer un changement brut est acceptable s'il est clairement signalé (« WIP », « brouillon LLM non relu ») ou intégré à une question (« je bloque ici, comment procéder ? »). Votre réputation est en jeu.

Aujourd'hui, les relecteurs sont humains et l'on attend des contributeurs humains en face. Il reste de la responsabilité de l'auteur de convaincre le relecteur qu'il comprend ce que fait son code et d'être honnête sur les limites de sa compréhension. L'espoir est qu'expliciter ces attentes réduise le travail inutile et élève la qualité des contributions qui utilisent des LLM.

Enfin, ces attentes ne sont que la réponse actuelle du projet aux défis posés par les LLM. Vu la rapidité des progrès, il est probable que la position devra être révisée bientôt, et le projet l'abordera le moment venu.

¹ Contributions via des PR GitHub ou venant de personnes n'ayant aucune CL intégrée sur les six derniers mois.

## Pourquoi ça compte
Le projet Go, pilier de l'infrastructure logicielle, formalise une réponse concrète au déluge de contributions assistées par IA : responsabilité humaine, compréhension exigée et refus du « slop ». C'est un précédent utile pour toute équipe ou projet open source qui doit encadrer l'usage des LLM dans ses processus de revue.
