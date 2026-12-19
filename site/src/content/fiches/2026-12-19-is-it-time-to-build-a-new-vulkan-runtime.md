---
title: "Is it time to build a new Vulkan runtime?"
date: 2026-12-19
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.collabora.com%2Fnews-and-blog%2Fblog%2F2026%2F12%2F16%2Fis-it-time-to-build-a-new-vulkan-runtime%2F%3Futm_source=tldrdev/1/010001a28915b5c2-f2dae1cd-c54f-4309-9161-50cfb33b3b69-000000/7kY-iUNVMEESerXw-GIVkw-OaK2VEbjXXZEb77xPFCo=452"
authors: ["Faith Ekstrand"]
keywords: ["Vulkan", "Mesa", "runtime", "pilotes graphiques", "Gallium", "architecture logicielle"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-19"]
---

## Résumé
Faith Ekstrand (Collabora) soutient qu'après dix ans de développement de pilotes Vulkan dans Mesa, il est temps de bâtir un véritable runtime Vulkan partagé, un « Gallium pour Vulkan ». Le runtime actuel est un empilement de couches mal séparées, en grande partie optionnelles pour les pilotes. Il empêche de modifier les objets et l'état entre l'API et le pilote. La solution proposée est de retourner l'architecture : chaque point d'entrée et chaque objet passerait par le runtime, qui s'appuierait sur des objets propres au pilote. L'auteure a déjà commencé ce chantier, en public et d'abord seule. Elle prévoit une transition longue, de 5 à 10 ans.

## Points clés
- En 2015, Vulkan n'avait pas été conçu comme un state tracker Gallium. L'API était mal alignée avec Gallium, et l'on pensait qu'une API proche du matériel n'aurait guère besoin d'abstraction.
- Cette seconde hypothèse ne tient plus. Vulkan a grossi, des parties anciennes sont dépréciées, et Mesa embarque déjà un runtime conséquent (pipelines et render passes au-dessus de shader objects et dynamic rendering).
- Le runtime actuel mélange trois formes d'abstraction : du code externe au pilote (WSI, points d'entrée hérités), des structs de base héritées (`vk_object_base`) et des helpers optionnels embarqués. Tout, hormis `vk_object_base` et les dispatch tables, reste facultatif.
- Comme les pilotes implémentent eux-mêmes la plupart des points d'entrée, le runtime ne peut pas modifier objets ni état en chemin. Il ne peut donc pas, par exemple, émuler YCbCr de façon centralisée.
- La proposition est d'inverser la structure. Le runtime se place entre l'API et les pilotes, avec chaque objet adossé à un objet pilote. Une première version peut se contenter de relayer les données.
- La migration sera lente, comme pour Gallium (Iris est arrivé près de 12 ans après Gallium). Des pilotes « classiques » subsisteront 5 à 10 ans. Le travail se fera en public, avec des billets de blog réguliers.

## Analyse approfondie
*Note : ce qui suit est une traduction condensée, fidèle à la structure et aux arguments de l'article, et non une reproduction mot à mot.*

### Contexte : pourquoi Vulkan n'est pas devenu un state tracker Gallium
Quand l'équipe a commencé à écrire des pilotes Vulkan dans Mesa en 2015, on lui demandait souvent si Vulkan devait devenir un nouveau state tracker Gallium. Elle avait répondu non, pour deux raisons. D'abord, Gallium et Vulkan étaient très mal alignés. Il ne fallait pas bloquer le support de Vulkan en attendant de refondre Gallium autour des command buffers et des pipelines. Ensuite, Vulkan se présentait comme une API bas niveau, proche du matériel, donc avec peu de choses à abstraire.

### Ce qui a changé en dix ans
Depuis Vulkan 1.0, l'API a mûri, et Mesa et ses pilotes aussi. L'équipe a appris que des sujets comme la soumission en queue et la synchronisation ne doivent pas être réinventés par chaque pilote. Vulkan a aussi accumulé du cruft, car d'anciennes parties de l'API sont dépréciées au profit de nouvelles approches. L'idée d'une API proche du matériel, sans besoin d'abstraction, n'est donc plus vraie. Mesa contient aujourd'hui un runtime significatif, avec des implémentations complètes des pipelines et render passes au-dessus de shader objects et dynamic rendering. Les descriptor sets pourraient suivre un jour.

Gallium reste inutilisable ici, car les décalages d'alors existent toujours et se sont probablement aggravés. L'auteure propose en revanche de construire un « Gallium pour Vulkan » : un vrai runtime Vulkan dans Mesa. Elle a présenté ces arguments au XDC cette année, et les discussions sur sa forme ont commencé.

### Qu'est-ce qui cloche dans le runtime actuel ?
Le runtime existe déjà, mais il est un enchevêtrement de violations de couches, et ces problèmes deviennent limitants.

**Des pièces proprement extérieures au pilote.** Le code de window system integration (WSI) est si bien isolé qu'on a envisagé d'en faire une vraie couche (layer) Vulkan. On ne l'a pas fait parce qu'il faut parfois traverser l'API Vulkan pour implémenter des chemins hérités (legacy). Ces chemins doivent rester supportés un temps, mais l'équipe ne voulait pas les graver dans de vraies extensions.

Le runtime fournit aussi la plupart des points d'entrée hérités en fonction de leurs versions plus récentes. Si `vkFoo2()` existe, `vkFoo()` est implémenté via `vkFoo2()`, et ainsi de suite en chaîne (`vkFoo()` → `vkFoo2()` → `vkFoo3()`). Un pilote peut implémenter n'importe quel maillon et obtenir automatiquement les versions antérieures. Cela facilite les mises à niveau progressives : on n'active de nouvelles extensions ou versions de Vulkan qu'une fois tous les points d'entrée migrés. Ces éléments restent hors du pilote. Ils ne sont pas une layer uniquement parce que chaque pilote doit exposer les versions Vulkan 1.0 comme points d'entrée réels, ce qui impose de les lier au binaire final.

**Des pièces embarquées dans le pilote.** Mesa fournit des structs de base `vk_foo` que chaque pilote embarque dans son implémentation de `VkFoo`. C'était d'abord pour implémenter `VK_EXT_private_data` en code commun. Elles offrent aussi une certaine introspection, par exemple pour qu'un helper commun connaisse les dimensions d'une image. C'est très invasif, mais c'est un patron courant en C : de l'héritage d'objets, où les structs du pilote héritent de celles du runtime.

**Là où cela se complique.** Les composants plus complexes, comme les helpers communs d'état graphique, ont été ajoutés avec `VK_EXT_graphics_pipeline_library`. Ils servent à gérer la séparation en quatre volets : vertex input, geometry shading, fragment shading et état du framebuffer. Ce découpage ne correspond pas à l'organisation de l'état de pipeline de Vulkan 1.0, et le démêler est complexe. Plutôt que d'attendre de chaque pilote qu'il le fasse (et se trompe probablement), on a ajouté une struct d'état commune, constructible partiellement avec n'importe quel sous-ensemble de ces quatre catégories. Elle est censée être embarquée dans le `VkPipeline` du pilote, pour collecter l'état partiel et le combiner à l'édition de liens. Il existe aussi des structs de suivi de l'état dynamique et des implémentations communes de tous les `vkCmdSetFoo()` qui les remplissent.

### Le problème de fond : des abstractions de natures différentes
On est passé de composants entièrement extérieurs au pilote (presque des layers Vulkan), à un paradigme d'héritage d'objets, puis à des helpers optionnellement embarqués. Aucun n'est mauvais en soi, mais ce sont des formes d'abstraction fondamentalement différentes. Les pilotes Vulkan de Mesa ne tournent ni dans le runtime ni par-dessus : l'image est plutôt celle d'un club sandwich dont le runtime serait le pain. À chaque niveau, on fait des hypothèses sur les autres niveaux et sur leur usage par les pilotes. Le code des render passes suppose en partie l'usage du suivi d'état dynamique, selon les fonctionnalités attendues. Le code d'état graphique touche aux détails des render passes, tout en laissant les pilotes fournir directement ces informations s'ils n'utilisent pas l'implémentation commune.

L'un des pires aspects est que tout, sauf `vk_object_base` et les dispatch tables, est optionnel. Les pilotes choisissent ce qu'ils utilisent. C'était en partie voulu, par prudence face à l'évolution incertaine de Vulkan. Mais c'est surtout un artefact historique : le runtime s'est construit au fil de l'eau, chaque mainteneur de pilote adoptant les composants quand il avait le temps. Cela posait peu de problèmes avec quelques helpers, mais personne ne peut désormais supposer qu'un morceau donné du runtime est présent.

L'autre grand problème est qu'on ne peut quasiment pas modifier objets ou état entre l'API et le pilote, puisque les pilotes implémentent eux-mêmes la plupart des points d'entrée. Peu de cas imposent l'usage des points d'entrée du runtime. Par exemple, tous les pilotes Vulkan de Mesa implémentent `vkCreateImage()` directement. L'auteure aimerait émuler YCbCr entièrement dans le runtime, et laisser les pilotes desktop (qui n'ont qu'un support matériel des images mono-plan) l'ignorer. C'est impossible aujourd'hui : `vk_image` n'est qu'un helper optionnel, et une image du runtime ne peut pas contenir plusieurs images du pilote. Plusieurs parties de l'état de pipeline graphique pourraient aussi être simplifiées pour les pilotes si l'on pouvait modifier l'état en chemin.

### La solution : retourner le runtime
Il faut que le runtime s'insère proprement entre l'API et les pilotes. Chaque point d'entrée exposé viendrait du runtime, et chaque objet serait un objet du runtime adossé à un objet du pilote. L'implémentation initiale d'une fonctionnalité peut être triviale et simplement relayer les données. Mais cette couche d'interposition doit exister pour pouvoir modifier l'état au passage.

### « Mais n'est-ce pas un énorme chantier ? Cela revient à réécrire tous les pilotes ? »
Oui, en un sens, et cela vaut le coup. Comme pour Gallium, la transition ne sera ni rapide ni facile. Des pilotes Vulkan « classiques » resteront dans Mesa au moins 5 à 10 ans. Certains migreront vite, d'autres en plusieurs années. Gallium est arrivé dans Mesa en mai 2007, et Iris, son pilote pour Intel, seulement en février 2019, près de 12 ans plus tard. L'auteure n'a aucune illusion sur une transition bien plus fluide.

Elle pense que cela en vaudra la peine. Vulkan devient de plus en plus complexe à implémenter correctement et efficacement. Avec dynamic rendering, shader objects et descriptor heaps, c'est une API très différente de Vulkan 1.0 (2016). Pouvoir continuer à implémenter les anciennes fonctionnalités à partir des nouvelles ne fera que gagner en importance. Malgré les débats sur Gallium dans la communauté Mesa, il est devenu l'un de ses plus grands atouts pour OpenGL. Bien construit, un nouveau runtime pourrait jouer ce rôle pour Vulkan.

### « Pourquoi ne pas l'avoir fait dès le début ? A-t-on mal écrit les pilotes pendant 10 ans ? »
Si l'on avait tenté de construire dès le départ un runtime générique multi-fournisseurs, on l'aurait probablement mal construit. En dix ans, on a beaucoup appris sur ce qu'est Vulkan, à quoi il sert et comment écrire un pilote. Laisser aux auteurs de pilotes une liberté totale de conception était le bon choix à l'époque. Avec une décennie d'expérience, on peut désormais construire le runtime Vulkan qu'on a toujours voulu.

### Suite du projet
Faith a déjà commencé à travailler sérieusement sur ce projet, auquel elle réfléchit depuis quelques années. Comme pour NVK, elle compte tout faire en public, mais ce sera probablement un projet solo pendant un temps. Elle prévoit de bloguer régulièrement, pour rendre le développement aussi transparent que possible. Certains billets pourraient devenir de la documentation. Le prochain portera sur les principes de conception d'ensemble du nouveau runtime.

## Pourquoi ça compte
Ce chantier pourrait redéfinir l'architecture des pilotes graphiques open source (Mesa, Linux), en réduisant la duplication entre pilotes et en facilitant le support des nouvelles fonctionnalités Vulkan. Pour une veille tech, c'est un bon exemple de dette d'architecture accumulée sur dix ans, et d'un choix de refonte étalé sur le long terme.
