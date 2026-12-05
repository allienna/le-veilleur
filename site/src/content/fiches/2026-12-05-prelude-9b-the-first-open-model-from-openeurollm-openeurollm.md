---
title: "Prelude 9B: the first open model from OpenEuroLLM 🎶 | OpenEuroLLM"
date: 2026-12-05
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fopeneurollm.eu%2Fblog%2Fprelude-announcement%3Futm_source=tldrai/1/010001a241795750-fd1b9929-7296-4372-9a97-c9dead2f0eb9-000000/n9emUs20fZmCsaUpMklZTrmWBzdTeQ-ruyg_wpyyvl0=452"
keywords: ["modèle open source", "LLM européen", "OpenEuroLLM", "Prelude 9B", "supercalculateur Leonardo", "multilingue"]
theme: "IA"
tone: "news"
used_in: ["2026-12-05"]
---

## Résumé
OpenEuroLLM annonce Prelude 9B, son premier modèle officiel : un modèle de base dense, texte seul, entraîné sur le supercalculateur européen Leonardo avec environ 10 billions de tokens. Le modèle est entièrement ouvert (poids, données, code et logs sous licence Apache 2.0) et couvre 35 langues avec une forte orientation européenne. Il affiche des résultats multilingues compétitifs face aux autres modèles ouverts, mais reste un modèle de base non aligné, sans capacité conversationnelle, destiné à servir de fondation pour du fine-tuning ultérieur.

## Points clés
- Architecture proche de Qwen 3 (36 couches, décodeur dense, RoPE, WSD), entraînée sur 1024 GPU du supercalculateur Leonardo (CINECA).
- Contexte étendu de 4K à 256K tokens, avec un tokenizer BPE SentencePiece de 256k (variante 128k disponible) conçu pour les langues européennes.
- Mix de données à 80% anglais/maths/code et 20% réparti sur les autres langues, issu de sources comme DCLM, Nemotron-CC, FinePDFs, HPLT 3.0 et FineMath.
- Résultats solides sur les benchmarks multilingues (Belebele, Global MMLU, INCLUDE, MultiBLiMP, xHellaSwag) et compétitifs en anglais face aux modèles ouverts comparables.
- C'est un modèle de base brut : pas d'instruction tuning, pas de garde-fous de sécurité, pas d'usage en chatbot sans fine-tuning supplémentaire.
- Une version post-entraînée (instruct) est prévue dans les prochaines semaines ; le projet est cofinancé par l'Union européenne.

## Analyse approfondie
# Prelude 9B : le premier modèle ouvert d'OpenEuroLLM 🎶

**Nous sommes fiers d'annoncer Prelude 9B**, le premier modèle officiel du consortium OpenEuroLLM : un modèle de base dense, texte seul, et **la note d'ouverture d'une nouvelle famille de modèles**.

**Entièrement ouvert, de bout en bout**

Cette publication inclut le modèle de base, les checkpoints pré-anneal et post-anneal (la version instruct est en attente), les checkpoints intermédiaires, les données d'entraînement, la configuration et le code d'entraînement, les logs d'entraînement W&B, ainsi que les résultats d'évaluation — tout sous licence Apache 2.0.

**Construit sur Leonardo**

Prelude suit de près l'architecture de Qwen 3 (36 couches, décodeur dense, embeddings non liés, RoPE, WSD). Il a été entraîné sur le supercalculateur européen Leonardo (CINECA) avec 1024 GPU sur environ 10 billions de tokens, avec un tokenizer BPE SentencePiece de 256k que nous avons nous-mêmes entraîné pour les langues européennes (une variante à 128k est également disponible). Il a été entraîné avec une longueur de contexte de 4K, ensuite étendue pour supporter 256k tokens.

**Un mix de données européen**

Les données d'entraînement couvrent 35 langues avec une forte couleur européenne, puisées dans DCLM, Nemotron-CC, FinePDFs, HPLT 3.0, MultiSynt/MT, Starcoder, Olmo-mix, MegaMath et FineMath. Le mix de haut niveau est composé à 80% d'anglais, de maths et de code, les 20% restants étant répartis sur les autres langues.

**Des résultats compétitifs**

Sur les benchmarks multilingues, notamment Belebele, Global MMLU, INCLUDE, MultiBLiMP, xHellaSwag et d'autres, Prelude se classe de manière constante parmi les plus solides des modèles ouverts évalués. Sur les benchmarks anglais décontaminés, Prelude est globalement compétitif avec les autres modèles pleinement ouverts de taille similaire. Nous publions également des évaluations approfondies pour l'allemand, le norvégien et le finnois.

**Un modèle de base, pas un assistant**

Prelude n'a pas été instruction-tuné, aligné, ni filtré pour la sécurité. Il effectue de la prédiction du prochain token, n'a aucun comportement de refus ni capacité conversationnelle, et ne doit pas être déployé comme chatbot sans fine-tuning et mesures de sécurité supplémentaires. Les performances sont les plus fortes dans les langues à ressources élevées ; la fluidité ne doit pas être confondue avec l'exactitude. Il a une date de coupure des connaissances fin 2025 et aucun accès en temps réel ni usage d'outils. Il est conçu comme une fondation de recherche pour du fine-tuning en aval, et non pour des décisions à fort enjeu. Nous publierons une version post-entraînée dans les prochaines semaines.

**Pour commencer**

Prelude fonctionne immédiatement avec transformers, vLLM et SGLang. La fiche modèle, les checkpoints, les données, le code, les logs et les scores sont liés ci-dessous.

🔗 Modèles : prelude-base · prelude-pre-anneal · prelude-post-anneal · prelude-instruct (en cours, à venir)

🔗 Code & logs : oellm-autoexp · projet W&B (run 9B)

🔗 Données : training-data-catalogue · training-data-collection* · training-data-packer · visualisations de données

🔗 Évaluation : dashboards · scores · framework oellm-eval · JudgeArena · visualisation des évaluations

*Données disponibles pour la phase de pré-annealing, encore en cours de packaging pour la phase d'annealing (à venir).

*Le consortium OpenEuroLLM est fièrement cofinancé par l'Union européenne (Digital Europe Programme, convention de subvention n° 101195233).*

## Pourquoi ça compte
Prelude 9B illustre l'effort européen pour construire une alternative souveraine et pleinement ouverte aux grands modèles américains et chinois, avec une transparence rare sur les données et le processus d'entraînement — un signal à surveiller pour la souveraineté technologique européenne en IA.
