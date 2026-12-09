---
title: "Cohere Transcribe 2: Open-Weight Speech Recognition | Cohere"
date: 2026-12-09
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fcohere.com%2Fblog%2Ftranscribe-2%3Futm_source=tldrai/1/010001a2560f7234-635a61c3-7ac7-4421-bb4e-6ba20c623922-000000/arN3ADUYey0g_rrgEdtX5fuEPz12wm9UUC26Az0fQ1U=452"
authors: ["Julian Mack", "Ekagra Ranjan", "Shaun Cassini", "Bharat Venkitesh", "Dhruti Joshi", "Lawrence Rogers", "Timothy Ang", "Pierre Richemond", "Acyr Locatelli"]
keywords: ["reconnaissance vocale", "modèles open-weight", "transcription audio", "Cohere", "benchmarks multilingues", "inférence vLLM"]
theme: "IA"
tone: "news"
used_in: ["2026-12-09"]
---

## Résumé

Cohere annonce Transcribe 2 et Transcribe 2 Nano, deux nouveaux modèles de reconnaissance vocale (ASR) open-weight sous licence Apache 2.0. Transcribe 2 revendique le taux d'erreur de mots (WER) le plus bas de tous les modèles ouverts sur les benchmarks anglais et multilingues, tandis que Transcribe 2 Nano égale la précision du modèle original avec seulement un quart de sa taille (450M de paramètres). Les deux modèles ajoutent des timestamps au mot près, la détection automatique de la langue et des modes de transcription verbatim/clean, tout en offrant des gains de débit importants via une intégration optimisée dans vLLM. Ils sont disponibles en local, en cloud privé via Model Vault, ou via OpenRouter à l'heure.

## Points clés

- Transcribe 2 (2B de paramètres) atteint un WER de 4,39 % sur les sept benchmarks anglais publics, devançant Whisper large-v3 d'OpenAI et la génération précédente de Cohere Transcribe.
- Transcribe 2 Nano (450M de paramètres) surpasse des API commerciales comme ElevenLabs Scribe v3 et Mistral Voxtral Mini Transcribe 3 en anglais, tout en étant le modèle ouvert le plus précis sous 1 milliard de paramètres.
- Les deux modèles sont particulièrement robustes sur l'audio bruité, en champ lointain, les longs enregistrements, les accents et le code-switching (changement de langue en cours de phrase).
- Nouveauté : timestamps au niveau du mot (meilleurs résultats sur les leaderboards FA-Bench), détection automatique de la langue (impact quasi nul sur la précision) et modes verbatim/clean configurables.
- Grâce à l'optimisation dans vLLM, le débit de service a été multiplié par 2,5 sur l'audio long, avec Transcribe 2 Nano à 8 120x temps réel et Transcribe 2 à 4 310x temps réel sur un seul GPU H100.
- Licence Apache 2.0, poids téléchargeables sur Hugging Face, API disponible via Cohere ou OpenRouter (0,000025 $/seconde pour Transcribe 2, 0,00000833 $/seconde pour Nano).

## Analyse approfondie

La prochaine frontière de la reconnaissance vocale automatique (ASR) est la précision en conditions réelles — là où les personnes parlent dans plusieurs langues, avec des accents et dans des environnements acoustiques variables.

Aujourd'hui, nous publions **Cohere Transcribe 2 et Transcribe 2 Nano**, deux modèles open-weight qui établissent un nouveau standard de précision et d'efficacité en transcription.

- **Transcribe 2** atteint le taux d'erreur de mots (WER) le plus bas de tous les modèles ouverts sur les benchmarks anglais et multilingues, y compris les évaluations en audio à champ lointain, en transcription longue, en anglais accentué et en code-switching. Il offre également une précision de pointe pour les timestamps au niveau du mot.
- **Transcribe 2 Nano** égale la précision du Transcribe original avec seulement un quart de sa taille, atteignant ou dépassant fréquemment les API propriétaires les plus avancées.

Les deux modèles apportent des améliorations de débit significatives et introduisent plusieurs fonctionnalités demandées par notre communauté et nos partenaires entreprise : des timestamps au mot près de pointe, la détection automatique de la langue et des modes de transcription verbatim et clean configurables.

Les deux modèles sont publiés sous licence Apache 2.0, avec la flexibilité de les exécuter sur l'appareil, dans votre propre environnement cloud ou via Model Vault, ou encore via OpenRouter pour 0,000025 $ (Transcribe 2) et 0,00000833 $ (Transcribe 2 Nano) par seconde d'audio.

Essayez Transcribe 2 sur votre propre audio dans notre Space Hugging Face, ou téléchargez les poids pour l'exécuter vous-même.

### Snapshot

| Modèle | **cohere-transcribe-2.0** / **cohere-transcribe-2.0-nano** |
|---|---|
| Taille du modèle | 2B (Transcribe 2), 450M (Transcribe 2 Nano) |
| Architecture | encodeur-décodeur conformer. Nouvelle variante FastConformer (+RoPE, RMSNorm, SwiGLU) avec décodeur GQA |
| Entrée | forme d'onde audio → spectrogramme log-Mel |
| Sortie | texte transcrit ; timestamps |
| Objectif d'entraînement | cross-entropy supervisée sur les tokens de sortie ; Bayes Risk CTC pour la prédiction des timestamps ; entraîné depuis zéro |
| Langues | entraîné sur 14 langues |
| Détection automatique de la langue | Prise en charge |
| Mode Verbatim / Clean | Pris en charge |
| Licence | Apache 2.0 |

### Performance

Transcribe 2 est désormais le modèle open-weight le mieux classé sur le Hugging Face Open ASR Leaderboard, sur les deux volets d'évaluation anglais et multilingue. Sur les sept jeux de données publics en anglais, Transcribe 2 atteint un WER de 4,39 % — une réduction de 1,87 point de pourcentage par rapport au Cohere Transcribe original (03-2026) et de 3,45 points par rapport aux poids lourds open source comme OpenAI Whisper large-v3. Sur six langues européennes, il atteint un WER de 2,55 %, dépassant même MAI-Transcribe-2.

Transcribe 2 Nano parvient également à surpasser des API commerciales dont ElevenLabs Scribe v3 et Mistral Voxtral Mini Transcribe 3 en anglais, avec un WER de 5,22 %.

> « Transcribe 2 est un énorme bond en avant en matière de transcription. Le saut en capacité, en précision et en vitesse en fait l'une des sorties de modèle les plus impressionnantes que j'aie vues. »
> — Neil Chudleigh, fondateur, Superwhisper

**Figure 2 — Précision de transcription multilingue** (WER %, plus bas = meilleur) :

| Modèle | Moy. | PT | IT | NL | ES | DE | FR |
|---|---|---|---|---|---|---|---|
| ElevenLabs Scribe v3 | 2,45 | 2,96 | 2,38 | 2,56 | 1,81 | 1,99 | 3,00 |
| Cohere Transcribe 2 | 2,55 | 2,57 | 2,56 | 2,97 | 1,86 | 2,07 | 3,28 |
| Mistral Voxtral Mini Transcribe 3 | 2,61 | 2,71 | 2,99 | 3,16 | 1,83 | 1,88 | 3,10 |
| Microsoft MAI-Transcribe-2 | 2,79 | 2,92 | 2,59 | 3,14 | 2,22 | 2,42 | 3,42 |
| Cohere Transcribe (03-2026) | 3,62 | 3,91 | 3,20 | 4,67 | 2,59 | 3,18 | 4,18 |
| NVIDIA Nemotron 3.5 Transcribe | 3,65 | 4,22 | 3,89 | 4,29 | 2,45 | 3,07 | 3,97 |
| Cohere Transcribe 2 Nano | 3,77 | 3,83 | 3,69 | 4,09 | 2,66 | 3,42 | 4,92 |
| OpenAI Whisper large-v3 | 4,50 | 4,21 | 4,68 | 5,03 | 2,92 | 4,02 | 6,15 |
| Alibaba Qwen3-ASR-1.7B | 4,98 | 4,67 | 5,77 | 6,88 | 3,21 | 4,04 | 5,34 |

Sur FLEURS, Transcribe 2 atteint une moyenne de 2,99 % de WER sur 14 langues — plus de 40 % inférieur à OpenAI Whisper large-v3 et NVIDIA Nemotron 3.5 Transcribe, et à moins de 0,3 point de Microsoft MAI-Transcribe-2 et ElevenLabs Scribe v3.

Pour l'arabe — l'une des langues les plus difficiles à transcrire en raison de ses nombreux dialectes régionaux — Transcribe 2 et Nano obtiennent respectivement 19,96 % et 22,29 % sur l'Open Universal Arabic ASR Leaderboard, dépassant chacun Cohere Transcribe Arabic, qui dominait le classement à son lancement en juillet. Pour les utilisateurs arabophones, cela signifie qu'il n'est plus nécessaire d'avoir un modèle dédié pour obtenir des performances premium.

> « Transcribe 2 offre une précision impressionnante sur la diversité de la langue arabe, des dialectes saoudiens à l'arabe standard moderne... Sa robustesse en fait une base solide pour les applications vocales en arabe. Nous sommes impatients de construire notre prochain modèle de diacritisation sur cette base. »
> — Omar Najar, fondateur, NAMAA (Network for Advancing Modern Arabic NLP & AI)

> « Aucun autre modèle open-weight de notre benchmark ne transcrit l'allemand, le français, l'espagnol, l'italien, le portugais et le néerlandais avec autant de précision que Transcribe 2. C'est pourquoi TypeWhisper le recommande désormais pour la dictée locale dans ces langues. »
> — Marco Hillger, fondateur, TypeWhisper

> « Cohere Transcribe 2 est le modèle ouvert le plus précis que nous ayons jamais testé. Sur des mémos vocaux réels en 10 langues, il a fait environ un tiers des erreurs des autres modèles ouverts, et s'approche très près des meilleurs modèles fermés. »
> — Vojtech Rinik, fondateur, Whisper Memos

> « Dans nos tests, Transcribe 2 a été de loin le meilleur modèle dans les catégories de langues autres que l'anglais. En anglais, c'était le meilleur modèle open-weight, et il s'est montré très compétitif face aux grands modèles audio propriétaires. »
> — Harras Mansoor, ingénieur IA, Lemon

#### Préféré par les évaluateurs humains

Au-delà des mesures de WER, nous avons mené des évaluations humaines en comparaison directe face à des modèles open-weight et commerciaux de premier plan. Les évaluateurs ont préféré Transcribe 2 dans chaque comparaison avec un modèle ouvert, ainsi que face à plusieurs modèles propriétaires, dont Voxtral Mini Transcribe 3 et Gemini 3.5 Transcribe.

### Robustesse à la diversité acoustique et linguistique

La parole en conditions réelles ressemble rarement à un audio de benchmark propre. Transcribe 2 est conçu pour rester précis face à des conditions acoustiques difficiles, des enregistrements longs, des accents variés et des conversations qui changent de langue en cours de route.

#### Audio bruité et en champ lointain

Sur CHiME-6, des conversations naturelles multi-locuteurs enregistrées avec des microphones distants, Transcribe 2 surpasse tous les modèles évalués, y compris les API commerciales. Son WER de 13,26 % est inférieur de 38 % à celui d'ElevenLabs Scribe v3 et de 35 % à celui d'OpenAI Whisper large-v3. Sur Voices-in-the-Wild-Bench, Transcribe 2 et Transcribe 2 Nano surpassent tous deux NVIDIA Nemotron 3.5 Transcribe et OpenAI Whisper large-v3.

**Figure 6 — Robustesse en transcription bruitée et en champ lointain** (WER %, plus bas = meilleur) :

| Modèle | CHiME-6 | URGENT 2024 | Voices-in-the-Wild-Bench |
|---|---|---|---|
| Cohere Transcribe 2 | 13,26 | 6,76 | 4,86 |
| Mistral Voxtral Mini Transcribe 3 | 14,21 | 10,59 | 5,49 |
| Alibaba Qwen3-ASR-1.7B | 14,67 | 9,93 | 7,58 |
| Cohere Transcribe 2 Nano | 14,92 | 8,70 | 5,57 |
| Microsoft MAI-Transcribe-2 | 15,47 | 6,64 | 3,44 |
| Cohere Transcribe (03-2026) | 15,67 | 9,50 | 7,61 |
| NVIDIA Nemotron 3.5 Transcribe | 17,43 | 10,94 | 7,27 |
| OpenAI Whisper large-v3 | 20,29 | 13,73 | 8,99 |
| ElevenLabs Scribe v3 | 21,50 | 9,18 | 4,73 |

*URGENT 2024 évalue la parole dégradée par du bruit, de la réverbération, de l'écrêtage et des limitations de bande passante. CHiME-6 évalue des conversations naturelles multi-locuteurs enregistrées dans des environnements domestiques avec des microphones distants. Voices-in-the-Wild-Bench évalue la transcription anglaise dans huit conditions acoustiques, incluant bruit de fond, parole en champ lointain, distorsion, écho et coupures audio.*

Transcribe 2 occupe la première place du Far-Field ASR Leaderboard, qui évalue la reconnaissance vocale sur de l'audio capté à distance du locuteur. Transcribe 2 affiche une avance de 2,21 points de pourcentage sur le concurrent suivant, Ishiki-ASR-1.0 d'Ishiki Labs, et une amélioration de près de 7 points par rapport à Cohere Transcribe (03-2026), qui dominait le classement à ses débuts plus tôt cette année.

#### Transcription de longue durée

Transcribe 2 et Transcribe 2 Nano arrivent en tête des modèles open-weight évalués sur six jeux de données anglais de longue durée, avec respectivement 7,77 % et 8,20 % de WER. Les deux surpassent NVIDIA Nemotron 3.5 Transcribe, avec 9 % et 4 % d'erreurs en moins, ce qui montre que la précision se maintient sur des enregistrements prolongés, courants en contexte professionnel et service client.

#### Accents et code-switching

Transcribe 2 reste précis face à la parole accentuée ou lorsqu'elle change de langue en cours de phrase (code-switching). Il affiche le taux d'erreur le plus bas des modèles comparés sur EdAcc (anglais conversationnel avec des dizaines d'accents) et surpasse toutes les API commerciales évaluées sur Monsoon en-IN (anglais indien conversationnel). Transcribe 2 Nano devance ElevenLabs Scribe v3 sur les deux benchmarks, et Microsoft MAI-Transcribe-2 sur Monsoon en-IN. En code-switching, courant dans les contextes d'affaires multinationaux, Transcribe 2 est, de loin, le modèle open-weight le plus performant : il commet 64 % d'erreurs en moins que NVIDIA Nemotron 3.5 Transcribe sur SwitchLingua, et n'est devancé que par Microsoft MAI-Transcribe-2 sur CS-FLEURS.

**Figure 9 — Robustesse aux accents et au code-switching** (WER %, plus bas = meilleur) :

| Modèle | EdAcc | Monsoon en-IN | CS-FLEURS | SwitchLingua |
|---|---|---|---|---|
| Cohere Transcribe 2 | 11,99 | 2,81 | 21,16 | 7,05 |
| Microsoft MAI-Transcribe-2 | 12,17 | 3,00 | 18,96 | 5,31 |
| Cohere Transcribe 2 Nano | 12,84 | 2,95 | 23,91 | 14,91 |
| ElevenLabs Scribe v3 | 12,99 | 3,25 | 21,31 | 5,50 |
| Alibaba Qwen3-ASR-1.7B | 13,22 | 3,50 | 34,86 | 18,57 |
| NVIDIA Nemotron 3.5 Transcribe | 13,39 | 3,63 | 29,75 | 19,77 |
| Cohere Transcribe (03-2026) | 14,15 | 3,44 | 24,35 | 17,17 |
| Mistral Voxtral Mini Transcribe 3 | 14,70 | 3,31 | 28,68 | 8,94 |
| OpenAI Whisper large-v3 | 18,03 | 3,95 | 28,28 | 36,63 |

*EdAcc (anglais conversationnel avec accents régionaux) et Monsoon en-IN (anglais indien conversationnel, plus de 1 400 locuteurs). CS-FLEURS (phrases en code-switching sur neuf langues, lues par des humains et synthétisées) et SwitchLingua (parole enregistrée par des humains mélangeant l'anglais à huit langues).*

#### Débit et efficacité

Transcribe 2 Nano apporte une précision de pointe aux appareils à ressources limitées et aux déploiements sensibles au calcul. C'est le modèle open-weight le plus précis sous un milliard de paramètres que nous ayons évalué sur cinq des six benchmarks, et il surpasse les plus gros NVIDIA Parakeet TDT 0.6B v3 et Alibaba Qwen3-ASR-0.6B sur les six, de la transcription anglaise et des accents jusqu'à l'audio long et bruité. Avec seulement 450M de paramètres, il devance aussi deux API commerciales en anglais : ElevenLabs Scribe v3 et Mistral Voxtral Mini Transcribe 3.

**Figure 10 — Transcribe 2 Nano comparé aux modèles open-weight de moins de 1B de paramètres :**

| Modèle | Open ASR Leaderboard (anglais) | EdAcc | Monsoon en-IN | Longue durée | CHiME-6 | Voices-in-the-Wild-Bench |
|---|---|---|---|---|---|---|
| Cohere Transcribe 2 Nano (0,45B) | 5,22 | 12,84 | 2,95 | 8,20 | 14,92 | 5,57 |
| Reson8 Rumble-2-Flash (0,5B) | 6,08 | 14,03 | 3,56 | 8,90 | 14,52 | 7,53 |
| NVIDIA Parakeet TDT 0.6B v3 | 6,38 | 14,13 | 3,96 | 10,13 | 16,37 | 8,77 |
| Alibaba Qwen3-ASR-0.6B | 6,60 | 14,37 | 4,23 | 9,69 | 15,37 | 9,67 |
| IBM Granite Speech 5.0 470M TurboCTC | 6,84 | 17,19 | 4,75 | 9,76 | 17,38 | 9,56 |

*Transcribe 2 Nano fonctionne en mode verbatim avec détection automatique de la langue (language=auto) ; Reson8 Rumble-2-Flash a été exécuté par blocs de 5 minutes.*

> « J'utilise la variante Nano dans Handy depuis quelques jours et je suis très impressionné. Elle est instantanée sur mon Mac et, pour la dictée quotidienne, je la trouve pratiquement parfaite. »
> — CJ Pais, fondateur, Handy

> « Cohere Transcribe 2 corrige exactement les points réclamés pour la dictée en conditions réelles — une forte précision multilingue, la détection automatique de la langue, et des sorties clean vs. verbatim intégrées, tout cela sous Apache 2.0. Ce qui nous a le plus surpris dans nos tests, c'est Transcribe 2 Nano : atteindre ce niveau de précision avec 450M de paramètres ouvre la voie à une transcription rapide et précise sur de simples ordinateurs portables, sans configuration lourde. »
> — Gabriel Stein, co-fondateur, OpenWhispr

#### Débit en traitement par lots (hors ligne)

Transcribe 2 et Transcribe 2 Nano établissent une nouvelle frontière de Pareto pour la reconnaissance vocale open-weight : aucun modèle ouvert testé n'est à la fois plus rapide et plus précis que l'un ou l'autre. Transcribe 2 conserve le WER anglais le plus bas tout en fonctionnant à plus de 8 700x le temps réel, soit plus de 30x plus rapide que le modèle suivant le plus précis, Ishiki-ASR-1.0 d'Ishiki Labs. Nano dépasse 20 000x le temps réel, devançant NVIDIA Parakeet TDT 0.6B v3 de plus de 40 % tout en faisant 20 % moins d'erreurs. Cela signifie traiter de vastes archives audio sur moins de GPU sans sacrifier la précision.

#### Débit en service en ligne

Pour le service en ligne, où les modèles doivent gérer plusieurs requêtes simultanées, nous avons implémenté et optimisé l'architecture `cohere-transcribe-2.0` dans vLLM, le serveur d'inférence open source le plus utilisé.

Nous avons ainsi réussi à multiplier par 2,5 le débit de vLLM sur l'audio long par rapport à notre point de départ, sans perte de précision. Transcribe 2 Nano sert à 8 120x le temps réel sur un seul GPU H100, et Transcribe 2 à 4 310x, devançant tous les autres modèles testés. Transcribe 2 est plus rapide qu'OpenAI Whisper large-v3-turbo (3 479x), presque cinq fois plus rapide que NVIDIA Nemotron 3.5 Transcribe (880x en FP8), et 1,56x plus rapide que le précédent Cohere Transcribe (03-2026) pour un nombre de paramètres à peu près équivalent. Pour les clients, cela signifie servir davantage d'utilisateurs sur moins de GPU, à un coût par heure d'audio plus bas.

Nous avons également porté les timestamps au mot près par alignement forcé dans vLLM (voir plus bas), qui n'avait auparavant aucun support natif pour cela. Activer les timestamps réduit le débit de seulement 8 % pour Transcribe 2 et de 20 % pour Nano, restant plusieurs fois plus efficace que les meilleurs modèles ouverts suivants sans timestamps.

### Nouvelles fonctionnalités

#### Timestamps

Les timestamps au niveau du mot, l'une de nos fonctionnalités les plus demandées, sont désormais intégrés à Transcribe 2 et Transcribe 2 Nano. Les deux modèles surpassent tous les autres systèmes sur les leaderboards publics FA-Bench, qu'ils soient open-weight ou commerciaux, aussi bien pour l'alignement forcé que pour l'ASR avec timestamps.

Les timestamps rendent l'audio et la vidéo consultables. Video Intelligence, dans Cohere Compass, permet désormais aux équipes d'indexer leurs archives vidéo et d'accéder directement aux moments qui comptent.

**Figure 15 — Video Intelligence.** Compass utilise Transcribe pour transformer des réunions enregistrées en un historique consultable des décisions, en renvoyant précisément la minute où un accord a été conclu, afin que quiconque puisse le vérifier par rapport à la source.

#### Détection automatique de la langue

Transcribe 2 identifie automatiquement la langue parlée, sans que l'utilisateur ait besoin de la préciser au préalable. Activer la détection de la langue ne modifie le WER que de 0,37 point de pourcentage maximum sur n'importe quel benchmark multilingue testé, ce qui simplifie le déploiement du modèle sans sacrifier la précision.

| Benchmark | Langue spécifiée | Langue non spécifiée | % Δ |
|---|---|---|---|
| Hugging Face Open ASR Leaderboard (anglais) | 4,40 | 4,38 | +0,02 % |
| FLEURS (moyenne) | 2,99 | 2,99 | 0,00 % |
| Espagnol | 2,06 | 2,06 | 0,00 % |
| Français | 2,72 | 2,73 | +0,01 % |
| Chinois | 6,83 | 6,84 | +0,01 % |
| SwitchLingua | 7,42 | 7,05 | -0,37 % |
| Longue durée | 7,75 | 7,77 | +0,02 % |
| Open Universal Arabic ASR Leaderboard | 20,93 | 20,80 | -0,13 % |

*Figure 16 — Précision de transcription avec et sans détection automatique de la langue. FLEURS reflète la moyenne sur les 14 langues prises en charge par Cohere Transcribe 2. SwitchLingua est la moyenne de huit langues associées à l'anglais. Longue durée est la moyenne sur les six mêmes jeux de données que la Figure 7.*

> « Le mode clean est l'une des grandes raisons pour lesquelles Cohere Transcribe 2 apparaît comme le meilleur modèle local pour la dictée en anglais aujourd'hui. Ce sera le choix hors ligne par défaut de Spokenly. »
> — Vadim Ahmerov, fondateur, Spokenly

### Pour commencer

Transcribe 2 et Transcribe 2 Nano sont disponibles dès aujourd'hui pour un usage local sur l'appareil et pour des déploiements cloud à l'échelle entreprise, ainsi que pour les clients North et Compass.

- **Essayer les modèles.** Testez gratuitement les deux modèles dans notre Space Hugging Face interactif.
- **Déployer sur votre propre infrastructure.** Téléchargez les poids ouverts depuis Hugging Face et suivez notre guide de démarrage rapide Transformers.
- **Développer avec notre API.** Démarrez avec une clé API d'essai gratuite et à débit limité, ou provisionnez un Model Vault dédié pour des charges de production sécurisées. Générez votre première transcription avec le bloc de code fourni.

Vous pouvez également accéder aux modèles via OpenRouter, au tarif de 0,000025 $ (Transcribe 2) ou 0,00000833 $ (Transcribe 2 Nano) par seconde d'audio.

**Utilisez Transcribe dans vos applications préférées.** Transcribe 2 est également intégré dans des applications de dictée vocale populaires. Consultez la liste complète des applications prises en charge.

#### En savoir plus et développer avec nous

Vous pouvez télécharger le rapport technique pour les résultats détaillés des benchmarks et la méthodologie, ou consulter notre documentation pour les guides d'implémentation et de déploiement.

Nous organiserons un Q&A en direct sur Twitch le 14 décembre 2026 avec notre équipe multimodale, portant sur l'entraînement des modèles, le déploiement et les perspectives pour l'audio chez Cohere. Inscrivez-vous pour être notifié.

#### Contributeurs

*Julian Mack, Ekagra Ranjan, Shaun Cassini, Bharat Venkitesh, Dhruti Joshi, Lawrence Rogers, Timothy Ang, Pierre Richemond, et Acyr Locatelli.*

## Pourquoi ça compte

Cette sortie illustre l'intensification de la concurrence open-weight face aux API propriétaires en reconnaissance vocale : Cohere revendique désormais une précision supérieure à celle d'ElevenLabs ou de Mistral tout en restant librement déployable et nettement moins coûteux à l'usage. Pour une veille tech, c'est un signal clair que l'ASR open source devient une alternative crédible en production, y compris pour des cas d'usage exigeants (multilingue, bruit, accents, débit massif via vLLM).
