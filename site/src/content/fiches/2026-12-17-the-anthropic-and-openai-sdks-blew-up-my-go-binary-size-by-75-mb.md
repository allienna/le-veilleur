---
title: "The Anthropic and OpenAI SDKs blew up my Go binary size by 75 MB"
date: 2026-12-17
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fjo3-l.dev%2Fposts%2Fchonky-sdk%2F%3Futm_source=tldrdev/1/010001a27ec8c14b-56b9ed4c-e4f5-4e89-aa36-107a27b00cc1-000000/8nQ9q6fjfv5CflWaV_X3XyTAgzPrSrWT_EzTxO27zL0=452"
keywords: ["SDK Go", "taille du binaire", "dead-code elimination", "réflexion", "Anthropic", "OpenAI"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-17"]
---

## Résumé
L'auteur, qui développe un petit projet Go appelant des API de LLM, a constaté que son binaire dépassait 100 Mo, dont 75 Mo venaient des SDK Anthropic et OpenAI. Deux causes se combinent. L'usage de la réflexion à l'exécution (via `html/template`) désactive l'élimination de code mort du linker Go. Les SDK enregistrent aussi leurs types union dans des fonctions `init`, ce qui garde ce code référencé. L'auteur estime que les éditeurs ont un devoir de diligence pour contourner ces problèmes et qu'ils pourraient les corriger facilement avec des LLM. Lui-même a fini par remplacer les SDK par de simples appels HTTP directs.

## Points clés
- Sur un binaire Go de plus de 100 Mo, 75 Mo sont imputables aux SDK Anthropic (25 Mo) et OpenAI (51 Mo), alors que le projet n'utilise que des appels d'API très basiques.
- Le linker Go désactive globalement l'élimination de code mort pour toutes les méthodes exportées dès que `reflect.Value.MethodByName` est appelée avec un argument non statique. `html/template` s'appuie fortement sur la réflexion, donc il déclenche ce comportement. Environ 500 méthodes de service ont ainsi été liées au binaire, pour une seule réellement appelée.
- Sans `html/template`, les SDK passent à 8 Mo (Anthropic) et 25 Mo (OpenAI). C'est mieux, mais cela reste lourd.
- Le reste du problème vient des choix des SDK : les types union sont enregistrés à l'exécution dans des fonctions `init` (`apijson.RegisterUnion`), ce qui les rend toujours référencés même s'ils ne sont jamais utilisés.
- L'auteur estime qu'Anthropic et OpenAI doivent contourner ces limites connues, d'autant qu'ils disposent de LLM capables de corriger ce genre de défaut. Opus 5.5 a proposé un correctif raisonnable presque immédiatement.
- Solution pratique : remplacer les SDK par des appels HTTP directs a rendu les builds de nouveau rapides.

## Analyse approfondie
Je travaillais sur un petit projet Go qui utilise des API de LLM. À ma grande surprise, le binaire compilé dépassait 100 Mo ! Il s'est avéré que 75 Mo de cette taille étaient dus aux SDK d'Anthropic et d'OpenAI. Dans cet article, après avoir brièvement râlé sur l'état de l'ingénierie logicielle, j'explique pourquoi l'élimination de code mort (dead-code elimination, DCE) de Go n'a pas aidé dans cette situation.

D'abord, le coup de gueule. Une fois découvert que les SDK Anthropic et OpenAI étaient les coupables, j'ai regardé leurs codebases respectives. Saviez-vous que le SDK Anthropic nécessite 2 Go pour être compilé ? En fait, il y a tant de fichiers à la racine qu'il me faut une minute entière pour faire défiler la page GitHub jusqu'au README. Le constat est similaire pour le SDK OpenAI.

Soyons un peu plus juste. D'abord, mon projet n'utilise que des appels d'API LLM très basiques : je n'ai besoin ni de streaming, ni de « dreams », ni de rien de vraiment complexe. Si l'on a besoin de toute la puissance de ces API, je suis sûr que ces SDK sont plus justifiés. De plus, de larges parties de ces deux bibliothèques sont générées automatiquement à partir de spécifications d'API. Néanmoins, avec les ressources dont disposent Anthropic et OpenAI, ils peuvent *absolument* faire mieux. Les SDK Go d'autres API comparables, comme AWS, sont eux aussi assez volumineux, mais n'embarquent de loin pas autant de code qu'Anthropic ou OpenAI pour des fonctionnalités basiques.

Passons à la discussion technique. On peut se demander pourquoi l'élimination de code mort de Go n'aide pas. Après tout, même si les SDK Anthropic et OpenAI contiennent des centaines de milliers de lignes de code, la majeure partie ne devrait pas être atteignable quand on ne les utilise que pour un simple appel LLM. La cause racine est double : une limitation ancienne du linker Go aggrave considérablement les choses, mais je pense que les choix faits par les SDK eux-mêmes jouent aussi un rôle important.

La limitation clé de la DCE de Go, ici, est que l'utilisation de la *réflexion à l'exécution* (runtime reflection) n'importe où dans un projet inhibe l'analyse de DCE. Le package de réflexion de Go permet d'interroger une méthode par son nom sur une valeur à l'exécution via `reflect.Value.MethodByName`. Ainsi, si l'on appelle `rv.MethodByName("Foo")`, la méthode `Foo` du type de `rv` ne peut pas être éliminée sans risque. Lorsque l'argument de `MethodByName` n'est pas connu statiquement, le linker Go désactive donc par prudence la DCE pour toutes les méthodes exportées, globalement. Cette limitation est sans doute regrettable, mais elle est bien connue et documentée sur `MethodByName`.

Mon projet n'utilisait pas directement le package `reflect`. En revanche, il comprenait un composant de site web statique utilisant la bibliothèque standard de templates HTML de Go, `html/template`. Ce package permet d'écrire des templates qui accèdent à des champs et méthodes de données Go arbitraires passées en contexte, et pour cela son implémentation recourt massivement à la réflexion à l'exécution. Comme j'utilise ailleurs dans mon code des valeurs de type `openai.Client` et `anthropic.Client`, et que divers types de service sont accessibles depuis ces types Client, mon binaire final a fini par lier environ 500 méthodes de service OpenAI et Anthropic (alors qu'une seule est réellement appelée).

Après avoir temporairement retiré `html/template`, le SDK Anthropic contribue pour 8 Mo (contre 25) et le SDK OpenAI pour 25 Mo (contre 51). C'est une amélioration appréciable, mais 12 Mo et 29 Mo restent significatifs. Le problème restant est, je crois, entièrement dû aux choix faits dans les codebases d'Anthropic et d'OpenAI. Concentrons-nous sur le SDK OpenAI. Certains types de réponse d'API sont des types union, en ce sens que leur structure peut correspondre à l'une de plusieurs variantes selon une balise discriminante. Par exemple, voici le premier exemple que je vois dans la recherche :

```
type AudioVoiceNewParams struct {
	OfAudioSample *AudioVoiceNewParamsBodyAudioSample `json:",inline"`
	OfPrompt *AudioVoiceNewParamsBodyPrompt `json:",inline"`
	paramUnion
}
```

Pour permettre le marshaling et l'unmarshaling corrects de cette structure à l'exécution, le SDK choisit d'enregistrer le discriminant et les variantes à l'exécution dans une fonction d'initialisation. (Pour ceux qui ne connaissent pas Go, `func init` est une fonction magique toujours exécutée à l'initialisation du package.)

```
func init() {
	apijson.RegisterUnion[AudioVoiceNewParams]("type",
		apijson.Discriminator[AudioVoiceNewParamsBodyAudioSample]("audio_sample"),
		apijson.Discriminator[AudioVoiceNewParamsBodyPrompt]("prompt"),
	)
}
```

Ainsi, même si l'on n'utilise jamais `AudioVoiceNewParams`, par exemple, il reste référencé à l'exécution !

Une réaction peut-être naturelle après cette discussion est de rejeter la faute sur la limitation du linker Go et sur les générateurs d'API qu'utilisent les SDK Anthropic et OpenAI. Je ne suis pas d'accord, même si j'admets qu'Anthropic et OpenAI ne sont pas entièrement responsables, pour deux raisons principales.

Premièrement, en tant qu'utilisateur final de ces SDK, cette situation n'est pas acceptable, quelle qu'en soit la cause sous-jacente. Je ne m'attends pas à devoir embarquer tous les types de service des SDK Anthropic et OpenAI et compiler 300 000 lignes de code pour faire un simple appel LLM. Même si les limitations du linker Go et les générateurs de code d'API sont en fin de compte à blâmer, Anthropic et OpenAI ont un devoir de diligence : contourner les problèmes bien connus et s'assurer que leurs packages fonctionnent comme attendu.

Deuxièmement, OpenAI et Anthropic disposent d'une armée de codeurs extraterrestres immensément intelligents et infatigables, qui devraient pouvoir corriger facilement de tels problèmes évidents. (En fait, après avoir confié à Opus 5.5 le second problème, celui des fonctions `init`, il a proposé un correctif raisonnable presque immédiatement.) Les LLM peuvent servir non seulement à écrire *plus* de code, mais aussi à écrire du code de *meilleure qualité*, plus *performant* et plus *convivial*. Il est décevant de ne pas voir davantage de ce dernier type, surtout de la part des laboratoires de pointe.

Mise à jour : j'ai publié ceci sur HN, où l'article a reçu une certaine attention. Plusieurs commentateurs ont suggéré de faire directement des appels HTTP. De fait, une fois le problème découvert, j'ai remplacé l'utilisation des SDK dans le projet par des appels HTTP directs, et mon build est redevenu rapide. Je reste fermement convaincu qu'Anthropic et OpenAI doivent rendre leurs SDK moins « chonky » (obèses).

## Pourquoi ça compte
Cet exemple concret montre comment les SDK d'éditeurs de LLM peuvent alourdir des binaires et des temps de build, et comment une limitation du toolchain Go (réflexion et DCE) interagit avec des choix de conception comme les `init` d'enregistrement. Pour une veille tech, c'est un rappel utile d'évaluer le coût réel des dépendances, y compris celles des grands acteurs de l'IA, et de considérer les appels HTTP directs comme alternative.
