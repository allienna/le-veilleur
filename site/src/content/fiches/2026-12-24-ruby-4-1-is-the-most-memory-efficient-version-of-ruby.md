---
title: "Ruby 4.1 Is the Most Memory Efficient Version of Ruby"
date: 2026-12-24
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Frailsatscale.com%2F2026-12-19-ruby-4-1-is-the-most-memory-efficient-version-of-ruby%2F%3Futm_source=tldrdev/1/010001a2a2d526ab-d3f41dde-24d2-4bfb-8128-228e98a574f9-000000/IOo98ugH1OANzwbEKeQWMeTmzoBekYJrcqESOhAgtB0=452"
keywords: ["Ruby 4.1", "efficacité mémoire", "ramasse-miettes", "instruction sequences", "Shopify", "YJIT/ZJIT"]
theme: "Software"
tone: "research"
used_in: ["2026-12-24"]
---

## Résumé
Ruby 4.1 (4.1.0-preview2) se présente comme la version de Ruby la plus économe en mémoire à ce jour, en réponse à la pénurie et à la flambée des prix de la RAM (la « RAMpocalypse ») provoquées par le boom de l'IA. Sur railsbench, la consommation tombe à 96 Mo, soit 18,4 Mo de moins que Ruby 4.0. L'essentiel du gain (13 Mo) vient de la réduction de la taille des instruction sequences. Le reste vient de slots GC plus fins, de hashes dimensionnés dynamiquement et de call caches évités pour les méthodes « froides ». Un correctif sur le compteur d'appels des JIT améliore aussi le partage copy-on-write des serveurs forkés.

## Points clés
- Ruby 4.1.0-preview2 consomme 96 Mo sur railsbench, soit 18,4 Mo de moins que Ruby 4.0. C'est la version la plus économe depuis Ruby 3.2, la plus ancienne que railsbench supporte.
- Les instruction sequences sont le premier poste mémoire des applications Rails. Leur réduction fait gagner 13 Mo, grâce à l'état des variables locales sur 2 bits, aux node IDs externalisés et à l'encodage delta + zigzag + LEB128.
- Le GC passe de 5 à 12 tailles de slots (de 32 à 1024 octets), ce qui fait gagner 1,5 Mo. Les petits hashes AR peuvent descendre à 64 octets au lieu de 160, mais un hash qui grossit après sa création peut coûter plus cher (256 octets au lieu de 160 pour 8 éléments insérés un à un).
- Ne plus créer de call caches pour les méthodes « froides » (`private`, `include`, `attr_accessor`…) supprime 22 000 objets dans le monolithe Shopify.
- Le compteur d'appels des JIT (YJIT/ZJIT) s'arrête désormais d'incrémenter. Cela préserve le copy-on-write des serveurs forkés comme Pitchfork et économise des centaines de Mo par worker chez Shopify.

## Analyse approfondie
L'une des forces de Ruby a toujours été sa capacité à s'adapter aux exigences de son époque. Ruby a été conçu pour permettre aux développeurs d'avoir une productivité hors du commun. Dans les années 2000 et 2010, cela a permis à de nombreuses entreprises d'accélérer et de construire pour l'ère du web. Dans les années 2020, ces entreprises ont prouvé que Ruby sait passer à l'échelle en améliorant les performances de l'interpréteur et du GC, et en introduisant des compilateurs just-in-time pour accélérer encore les performances. En 2026, nous faisons face à un nouveau problème singulier : la RAMpocalypse. Sous l'effet du boom de l'IA, depuis environ la fin 2025, la mémoire des ordinateurs connaît une pénurie et ses prix s'envolent. Nous sommes fiers de dire que Ruby s'adaptera une fois de plus à cette nouvelle ère, et que la version 4.1 sera la version de Ruby la plus économe en mémoire de tous les temps.

## La version de Ruby la plus économe en mémoire

Sur railsbench, avec 96 Mo, Ruby 4.1.0-preview2 est la version de Ruby la plus économe en mémoire depuis Ruby 3.2 (qui est la plus ancienne version de Ruby supportée par railsbench).

En fait, avec une application de type Rails générée par un LLM et capable de tourner sur des versions de Ruby remontant jusqu'à la 1.8, on constate que 4.1.0-preview2 est, là encore, la championne de la mémoire.

### Analyse

Nous pouvons analyser l'utilisation mémoire de Ruby 4.0 et de 4.1.0-preview2 pour déterminer d'où viennent les 18,4 Mo d'économies sur railsbench. Même si de nombreuses améliorations mémoire ont été apportées à Ruby, les plus significatives sont les suivantes :

- Des tailles de slots GC plus fines ont réduit l'utilisation mémoire de 1,5 Mo.
- Les améliorations des hashes ont réduit l'utilisation mémoire de 0,25 Mo.
- La réduction de la taille des instruction sequences a réduit l'utilisation mémoire de 13 Mo.
- Le fait d'éviter d'allouer des call caches pour les méthodes froides a réduit l'utilisation mémoire de 0,2 Mo.

Chacune de ces améliorations sera détaillée dans cet article.

## Des tailles de slots GC plus fines

Le ramasse-miettes (garbage collector) de Ruby est chargé de gérer le cycle de vie des objets, y compris leur allocation. Les objets sont alloués dans plusieurs tailles de slots fixes. Auparavant, il existait cinq tailles de slots : 40, 80, 160, 320 et 640 octets. Depuis la PR 16282 de Matt Valentine-House, il y a désormais 12 tailles de slots différentes, allant de 32 octets jusqu'à 1024 octets. Des tailles plus fines permettent aux objets de gaspiller moins de mémoire, car ils peuvent être alloués dans une taille plus proche de leur besoin réel.

Par exemple, considérons cette chaîne et sa taille en mémoire :

```
require "objspace"
str = "Hello, world!!!!"
puts ObjectSpace.memsize_of(str)
```
La chaîne, avec ses métadonnées, occupe 41 octets. Pourtant, sur Ruby 4.0, ce code affiche `80`, ce qui signifie qu'il gaspille 39 octets de mémoire ! Sur Ruby 4.1, il affiche `64`, ce qui est beaucoup plus proche de la taille souhaitée.

## Taille dynamique des hashes AR

Les hashes de Ruby utilisent deux manières différentes de stocker les données :

- **Table AR** : les tables AR (abréviation de array) sont utilisées lorsque le hash contient 8 éléments ou moins. Les tables AR stockent les paires clé-valeur dans un tableau et effectuent une recherche linéaire lors d'un accès.
- **Table ST** : les tables ST utilisent une table de hachage traditionnelle qui se sert des valeurs de hachage des clés pour affecter les entrées à des buckets. Cela permet un accès en O(1).

Dans les versions précédentes de Ruby (4.0 et antérieures), les tables AR étaient toujours allouées pour contenir 8 éléments. C'était très gaspilleur pour les hashes contenant très peu d'éléments. En fait, dans le monolithe de Shopify, nous avons constaté que plus de 50 % de tous les hashes contiennent 2 éléments ou moins. Cela signifie que nous gaspillions au moins 96 octets sur les 160 octets de ces hashes AR, soit 60 % de leur taille !

Dans la PR 18345, Jean Boussier implémente des hashes de taille dynamique. On voit qu'avant cette PR, les hashes de 8 éléments ou moins faisaient toujours 160 octets (en tant que tables AR) et ne grossissaient que lorsqu'ils dépassaient 8 éléments (en tant que tables ST) :

```
size: 0	memsize: 160
size: 1	memsize: 160
size: 2	memsize: 160
size: 3	memsize: 160
size: 4	memsize: 160
size: 5	memsize: 160
size: 6	memsize: 160
size: 7	memsize: 160
size: 8	memsize: 160
size: 9	memsize: 464
```
Après ce changement, les hashes AR peuvent descendre jusqu'à 64 octets lorsqu'ils contiennent 2 éléments ou moins, et leur taille augmente progressivement selon le nombre d'éléments avec lesquels ils ont été créés :

```
size: 0	memsize: 64
size: 1	memsize: 64
size: 2	memsize: 64
size: 3	memsize: 80
size: 4	memsize: 96
size: 5	memsize: 128
size: 6	memsize: 128
size: 7	memsize: 160
size: 8	memsize: 160
size: 9	memsize: 448
```
Cependant, ce changement suppose que la plupart des hashes ne grossissent pas de façon significative après leur allocation. Si cette hypothèse est généralement vraie, elle implique que le changement est moins performant dans des circonstances très précises. Par exemple, considérons le code suivant, qui crée un hash vide puis y insère 8 éléments :

```
require "objspace"
h = {}
(1..8).each { |i| h[i] = i }
puts ObjectSpace.memsize_of(h)
```
Avant ce changement, ce hash occupait 160 octets car tous les éléments tenaient dans la table AR ; dans Ruby 4.1, il occupe 256 octets car il est converti en table ST.

Jean a apporté de nombreuses améliorations à l'efficacité mémoire des hashes, que vous pouvez lire plus en détail sur son blog.

## Instruction sequences

Les instruction sequences de Ruby sont des objets internes qui représentent du code. Il peut s'agir d'une méthode, d'un bloc, d'un proc ou de code issu d'un `eval`. Dans la plupart des applications Rails, les instruction sequences sont de loin le type d'objet qui consomme le plus de mémoire ; toute économie de mémoire les concernant a donc un impact important. C'est pourquoi de nombreuses améliorations mémoire leur ont été apportées. Toutes ne sont pas traitées dans cet article, mais voici certaines des plus intéressantes.

### États des variables locales

Pour chaque variable locale d'une instruction sequence, celle-ci peut se trouver dans l'un de trois états :

- `lvar_uninitialized` : la variable locale n'a jamais reçu de valeur.
- `lvar_initialized` : la variable locale a été affectée exactement une fois.
- `lvar_reassigned` : la variable locale a été affectée plus d'une fois.

Ces états sont stockés dans un tableau indexé par un compteur attribué à chaque variable locale lors de la compilation de l'instruction sequence. Deux améliorations significatives ont été apportées aux états des variables locales, décrites ci-dessous.

#### Réduire la taille des états des variables locales

En C, un enum a par défaut la même taille qu'un entier, soit 4 octets, ce qui permet plus de 4 milliards de valeurs d'enum différentes. Les états des variables locales utilisent un enum, mais celui-ci n'a que trois états, qui peuvent être représentés avec seulement 2 *bits*. Cela signifiait que chaque état de variable locale gaspillait 3,75 octets, soit 93,75 % de gaspillage ! La PR 18397 corrige cela en compactant le tableau des états des variables locales pour n'utiliser que 2 bits par élément.

#### États des variables locales embarqués

Si le changement précédent a réduit la taille de chaque état de variable locale, il restait inefficace car les états étaient stockés dans un tableau séparé. La plupart des instruction sequences n'ont qu'une poignée de variables locales : le tableau des états peut donc ne faire qu'un ou deux octets (rappelons que chaque octet peut désormais contenir les états de 4 variables locales). Pourtant, il faut 8 octets pour stocker un pointeur vers ce tableau ! Autrement dit, dans la plupart des cas, la gestion administrative consomme plus de mémoire que le stockage des données utiles.

Ainsi, dans la PR 18576, les états des variables locales sont embarqués dans le pointeur de 8 octets lorsqu'il y a 32 variables locales ou moins, ce qui est le cas de la plupart des instruction sequences. Cela évite une allocation mémoire dans la plupart des cas, ce qui réduit l'utilisation mémoire et améliore (légèrement) les performances : un double gain !

### Instruction info

Les métadonnées de chaque instruction de l'instruction sequence sont stockées dans un tableau séparé, qui comprend le numéro de ligne, l'ID du nœud dans l'arbre syntaxique abstrait (AST) et les événements TracePoint associés à l'instruction. Ces informations sont stockées séparément de l'instruction pour des raisons de performance, car ces données sont rarement consultées.

#### Déplacer le node ID dans un buffer séparé

Comme l'instruction info est rarement consultée, elle utilise une astuce d'optimisation mémoire ingénieuse : fusionner les entrées d'instruction info adjacentes si leurs données sont identiques. En pratique, toutefois, cela fonctionne mal à cause d'un problème majeur. Considérons la ligne de code suivante :

```
a = "hello" + 1.to_s
```
Cette seule ligne de code contient six instructions et cinq node IDs différents. En effet, il y a une instruction pour créer la chaîne, une pour créer l'entier `1`, une pour l'appel à `to_s`, une pour l'appel à `+`, et deux pour affecter la valeur résultante à la variable locale `a`. Cela donne cinq node IDs différents, car chacun correspond à un nœud différent de l'AST, ce qui produit cinq entrées d'instruction info : on ne parvient donc à économiser qu'une seule entrée. Comme chaque entrée d'instruction info fait 24 octets (8 octets chacun pour le numéro de ligne, le node ID et les événements TracePoint), le tableau d'instruction info utiliserait 120 octets de mémoire.

Comme il est très probable que seuls les node IDs diffèrent entre instructions, la PR 19514 déplace les node IDs dans un tableau séparé, de sorte que l'instruction info ne contienne plus que le numéro de ligne et les événements TracePoint. Ainsi, le tableau d'instruction info passe de cinq entrées à une seule. L'utilisation mémoire de la ligne de code ci-dessus devient alors 48 octets pour les node IDs (six entrées de node ID à 8 octets chacune) plus 16 octets pour l'instruction info, soit un total de 64 octets. Ce changement a donc réduit de 56 octets la mémoire utilisée par cette ligne de code.

Dans le monolithe de Shopify, ce changement a réduit l'empreinte mémoire des instruction sequences d'un peu plus de 1 %.

#### Encoder le node ID avec LEB128

Le changement précédent était deux pas en avant et un pas en arrière. Il réduit généralement l'utilisation mémoire, mais il augmente certainement celle des node IDs puisqu'ils ne sont plus dédupliqués. On pourrait leur appliquer une déduplication, mais cela ne réduirait probablement pas beaucoup la mémoire, car la plupart des nœuds de l'AST ne produisent qu'une seule instruction. En revanche, les node IDs de l'AST sont attribués séquentiellement, ce sont donc probablement de petits nombres, mais nous utilisons des entiers de 64 bits (8 octets) parce qu'il faut supporter de gros fichiers source Ruby.

Comment stocker des nombres probablement petits tout en supportant les grands ? Avec l'encodage Little Endian Base 128 (LEB128 en abrégé). LEB128 est un encodage d'entiers à longueur variable. Pour chaque octet (8 bits), il utilise les 7 bits de poids faible pour stocker le nombre, et si le bit de poids fort (le 8e bit) vaut 1, cela signifie que l'octet suivant fait encore partie de cet entier. Ainsi, les node IDs de 0 à 127 tiennent sur un octet, de 128 à 16 383 sur deux octets, de 16 384 à 2 097 151 sur trois octets, et ainsi de suite.

La PR 19524 a implémenté l'encodage des node IDs en LEB128.

En fait, dans le monolithe de Shopify, le fichier source hors tests ayant le plus grand nombre de nœuds AST n'en compte que 70 000. Cela signifie que chaque node ID utilise au maximum trois octets. Le fichier moyen n'a que 264 nœuds AST, ce qui tient aisément sur deux octets. Globalement, dans le monolithe de Shopify, ce changement a réduit l'empreinte mémoire des instruction sequences d'un peu plus de 1 %.

```
a = "hello" + 1.to_s
```
Si l'on reprend cette ligne de code, puisque chaque node ID tient sur un seul octet, l'utilisation mémoire des node IDs passe de 48 octets à seulement 6 (un octet par node ID), soit une réduction de 42 octets.

#### Encodage delta zigzag des node IDs

Dans l'analyse ci-dessus, le fichier moyen compte encore plus de 127 nœuds AST, ce qui signifie que de nombreux node IDs étaient encore encodés sur deux octets ou plus. Pouvait-on faire mieux et en encoder la plupart, voire la totalité, sur un seul octet ? Oui, grâce à l'encodage delta zigzag. Voyons comment il fonctionne.

Stocker le delta signifie simplement que l'on stocke la variation de la valeur par rapport à la précédente.

L'encodage zigzag est une manière de stocker des entiers signés à l'aide d'entiers non signés. Les nombres non négatifs sont stockés sous la forme de leur valeur multipliée par deux. Les nombres négatifs sont stockés sous la forme de leur valeur absolue multipliée par deux, moins un.

En stockant les deltas, la plupart des node IDs peuvent être représentés par de petits entiers. En ajoutant l'encodage zigzag, les deltas deviennent des entiers non négatifs, ce qui facilite l'usage de l'encodage LEB128. En combinant donc deltas, encodage zigzag et encodage LEB128, on stocke les node IDs encore plus efficacement : le node ID ne fait plus qu'un seul octet dans presque tous les cas. Cela a été implémenté dans la PR 19528.

Dans le monolithe de Shopify, le graphique suivant montre qu'avec le LEB128 simple, moins de 30 % des node IDs tenaient sur un octet, alors qu'avec l'encodage delta zigzag, plus de 94 % y tiennent. La taille moyenne d'un node ID est ainsi passée de 1,71 octet avec LEB128 à 1,06 octet avec l'encodage delta zigzag. Cela a réduit l'empreinte mémoire des instruction sequences d'environ 0,5 % dans le monolithe de Shopify.

## Call caches

Ruby utilise des call caches pour accélérer les appels de méthodes en mettant en cache, à chaque site d'appel, la classe et l'entrée de méthode dans cette classe. Ainsi, les appels suivants de la méthode à ce site d'appel peuvent éviter une recherche de méthode si la classe stockée dans le call cache correspond à celle de l'objet récepteur, ce qui peut améliorer sensiblement les performances. Cependant, certaines méthodes ne sont très probablement appelées qu'une seule fois pendant la durée de vie du programme, comme `private`, `include` et `attr_accessor`. Créer des call caches pour ces méthodes est un gaspillage, car ils sont créés mais jamais utilisés (aucun appel ultérieur n'ayant lieu à ces sites d'appel).

Dans la PR 18632, Luke Gruber supprime la création de call caches pour ces « méthodes froides », ce qui retire 22 000 objets call cache du monolithe de Shopify.

## Limiter le compteur d'appels des JIT

Ruby dispose de deux compilateurs just-in-time : YJIT et ZJIT. Ces compilateurs JIT améliorent les performances en convertissant les instructions de la VM Ruby, présentes dans les instruction sequences, en code machine optimisé. Bien que les deux JIT diffèrent par leur conception, ils partagent certaines similitudes, notamment dans les données qu'ils stockent dans les instruction sequences. En particulier, ils y stockent un compteur qui s'incrémente chaque fois que l'instruction sequence est exécutée. L'instruction sequence n'est compilée par le JIT qu'une fois ce compteur arrivé à un seuil. On ne veut pas compiler par JIT du code rarement utilisé ou utilisé une seule fois, car la compilation JIT a un coût en performances et en mémoire.

Parlons maintenant d'autre chose : les serveurs web. Chez Shopify, nous utilisons le serveur web Pitchfork. Pitchfork est un serveur web à forks : il crée des processus enfants (fork) qui traitent les requêtes web. Les serveurs web à forks présentent de nombreux avantages, comme une vraie concurrence, des garanties d'isolation mémoire et une résilience face aux plantages. Il existe aussi beaucoup d'autres serveurs web à forks, comme Unicorn et Puma (en mode cluster). Une particularité notable d'un processus forké est qu'il utilise le copy-on-write (CoW). Le CoW permet d'économiser de la mémoire en partageant entre processus enfants la mémoire non modifiée, et en ne copiant la mémoire dans le processus enfant que lorsqu'elle est modifiée. Pour cette raison, réduire la quantité de mémoire modifiée dans le processus enfant aide à économiser de la mémoire.

Nous avons découvert que le compteur d'appels du JIT s'incrémentait indéfiniment sur les instruction sequences qui ne sont pas compilées par le JIT, même lorsque celui-ci avait cessé de compiler. Dans la PR 18548, le compteur d'appels du JIT cesse de s'incrémenter lorsque l'instruction sequence est compilée par le JIT ou lorsque le compilateur JIT arrête de compiler.

Dans le monolithe de Shopify, seulement environ 4 % des instruction sequences sont compilées par le JIT, et 96 % ne le sont pas. Auparavant, cela signifiait que 96 % des instruction sequences ne pouvaient pas profiter du CoW, et que leur mémoire était donc copiée dans les processus enfants. Comme les instruction sequences sont le type de données qui consomme le plus de mémoire dans le monolithe de Shopify, ce changement permet d'économiser des centaines de mégaoctets de mémoire par worker.

## Conclusion

Cet article a présenté quelques-unes des améliorations mémoire les plus intéressantes de Ruby 4.1, mais il en existe beaucoup d'autres qui n'ont pas été abordées ici. Ensemble, elles font de Ruby 4.1 la version de Ruby la plus économe en mémoire. Nous espérons que vous apprécierez Ruby 4.1, et joyeuses fêtes !

## Pourquoi ça compte
Avec la hausse des prix de la RAM et la généralisation des déploiements conteneurisés, l'empreinte mémoire d'un runtime pèse directement sur les coûts d'infrastructure. Ces optimisations, validées sur le monolithe de Shopify, montrent des gains concrets et gratuits pour les applications Rails au passage à Ruby 4.1.
