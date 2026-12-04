---
title: "Post-quantum cryptography is still safe"
date: 2026-12-04
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fblog.cloudflare.com%2Fpq-is-still-safe%2F%3Futm_source=tldrit/1/010001a23c113ecd-1f2d02a0-774c-4a45-994f-f959d2addd64-000000/8pF2IY3-VxgaUv37uBMulT-wXMc-z4z3HW_HWnUNPQA=452"
keywords: ["cryptographie post-quantique", "réseaux de treillis", "Anthropic", "ML-KEM", "ML-DSA", "cryptanalyse assistée par IA"]
theme: "Sécurité"
tone: "news"
used_in: ["2026-12-04"]
---

## Résumé
Cloudflare réagit à la publication par Anthropic, le 30 novembre 2026, de quatre articles de recherche mathématique (accompagnés d'une formalisation en Lean) sur la cryptographie fondée sur les réseaux de treillis (« lattices »). Ces travaux décrivent de nouvelles pistes théoriques pour attaquer, via des algorithmes quantiques, les problèmes mathématiques (Module-LWE et Module-SIS) qui fondent la sécurité des standards post-quantiques ML-KEM et ML-DSA. Cloudflare insiste sur le fait que cette recherche reste purement théorique et ne menace en rien les données chiffrées ni les infrastructures actuelles, notamment celles protégées par Cloudflare, dont 73 % du trafic humain est déjà chiffré en post-quantique. En conséquence directe de son analyse de risque et d'une déclaration conjointe de la NSA, Cloudflare annonce avoir avancé son objectif de migration totale vers le post-quantique de 2029 à 2027.

## Points clés
- Anthropic a publié des travaux théoriques proposant de nouvelles approches pour attaquer, par voie quantique, les problèmes de treillis (Module-LWE, Module-SIS) sous-jacents à ML-KEM et ML-DSA.
- Ces attaques restent irréalisables en pratique pour deux raisons : l'absence de matériel quantique suffisant (il faudrait des milliards de qubits logiques contre quelques milliers aujourd'hui) et un temps d'exécution si colossal qu'il s'agit d'un « algorithme galactique », nécessitant plus de ressources qu'il n'en existe dans la galaxie pour des paramètres réalistes.
- La complexité estimée pour casser ML-DSA via cette méthode dépasserait de très loin les 2^128 opérations visées comme niveau de sécurité cible, rendant l'attaque bien moins efficace que les meilleures attaques classiques connues.
- Cloudflare y voit un exemple de recherche assistée par IA qui, en reliant des domaines scientifiques disjoints, accélère la cryptanalyse responsable et renforce in fine la confiance dans les systèmes cryptographiques plutôt que de la fragiliser.
- Par prudence et en cohérence avec une déclaration conjointe de la NSA, Cloudflare accélère son calendrier de migration complète vers le post-quantique, de 2029 à 2027.
- L'entreprise rappelle avoir démarré sa propre transition post-quantique en 2019 et avoir généralisé le chiffrement post-quantique à l'ensemble de ses sites et API dès 2022.

## Analyse approfondie
*Note du 3 décembre 2026 : à la suite de notre propre analyse de risque et de la déclaration conjointe de la NSA, nous avons avancé notre calendrier de passage intégral au post-quantique, initialement prévu pour 2029, à 2027. Les résultats présentés ci-dessous restent valides.*

Le 30 novembre, Anthropic a publié quatre articles de mathématiques consacrés à la cryptographie fondée sur les réseaux de treillis, accompagnés de leur formalisation dans le langage de preuve Lean. L'article principal met au jour de nouvelles stratégies susceptibles d'aider à s'attaquer aux problèmes mathématiques de treillis qui constituent le socle des algorithmes post-quantiques les plus utilisés, ML-DSA et ML-KEM. Cette recherche demeure purement théorique et n'a aucune incidence sur la sécurité des systèmes cryptographiques actuellement déployés. Les données chiffrées et les connexions Internet restent protégées, tout comme l'infrastructure sécurisée par Cloudflare.

Cloudflare réaffirme son engagement à accélérer la transition d'Internet vers la cryptographie post-quantique : la migration a débuté en 2019, le chiffrement post-quantique a été activé pour l'ensemble des sites web et API en 2022, et à la date de publication de cet article, 73 % du trafic humain transitant par Cloudflare est déjà chiffré en post-quantique.

Cette recherche d'Anthropic survient dans un contexte où circulent de nombreuses rumeurs sur la robustesse de pratiquement toutes les cryptographies utilisées aujourd'hui, du RSA aux courbes elliptiques en passant par les treillis. Pourtant, rien n'indique à ce stade une menace concrète. Le travail de cryptanalyse d'Anthropic s'inscrit dans une longue tradition de recherches qui, loin d'affaiblir la confiance dans les systèmes cryptographiques, contribuent au contraire à la renforcer.

La recherche assistée par IA accélère le rythme de découverte des attaques. Ces nouvelles méthodes, lorsqu'elles s'accompagnent d'une divulgation responsable, aident l'industrie à identifier et corriger les risques potentiels plus rapidement que ne pourraient le faire des acteurs malveillants.

L'article détaille ce que l'on sait aujourd'hui de ces résultats et explique pourquoi la confiance dans la robustesse des techniques mathématiques centrales des standards post-quantiques fondés sur les treillis demeure justifiée.

### Le résultat principal : des solveurs quantiques théoriques pour les problèmes de treillis

Les travaux d'Anthropic décrivent des algorithmes quantiques visant à résoudre les problèmes mathématiques sur lesquels repose la sécurité du chiffrement ML-KEM et du schéma de signature ML-DSA, à savoir Module-LWE (« learning with errors », apprentissage avec erreurs) et Module-SIS (« short integer solutions », solutions entières courtes). Il s'agit de problèmes de calcul portant sur des structures mathématiques appelées réseaux de treillis. Un solveur efficace pour Module-LWE ou Module-SIS compromettrait la sécurité de ML-DSA, alors que ML-KEM ne repose que sur Module-LWE.

Ces recherches s'attaquent donc aux problèmes de treillis fondamentaux que mathématiciens et cryptographes étudient depuis des décennies. Mais deux éléments rendent ces attaques quantiques impraticables, et donc peu pertinentes du point de vue du risque réel.

Premièrement, le **matériel** nécessaire n'existe pas. Les algorithmes exigent un ordinateur quantique d'une taille colossale, avec au moins plusieurs milliards de qubits logiques pour une mise en œuvre directe. À titre de comparaison, les ordinateurs quantiques actuels comptent de l'ordre de quelques milliers de qubits, et un facteur d'échelle de 10 à 100 serait déjà nécessaire pour menacer la cryptographie classique. Autrement dit, les ordinateurs quantiques sont bien plus susceptibles de casser les courbes elliptiques et le RSA avant les treillis.

Deuxièmement, le **temps de calcul** requis dépasse l'entendement. Si l'algorithme paraît relativement efficace d'un point de vue théorique, le gain de vitesse ne se matérialise réellement qu'à très grande échelle, de façon asymptotique, ce qui le rend impraticable pour des instances réalistes. On parle alors d'« algorithme galactique » : dans le cas présent, exécuter l'algorithme sur les paramètres effectivement utilisés en pratique nécessiterait davantage de ressources qu'il n'en existe dans toute notre galaxie. Il ne s'agit même pas d'une complexité quasi-polynomiale, mais bien exponentielle, lorsqu'on augmente le niveau de sécurité de ML-KEM et de ML-DSA.

Concrètement, attaquer ML-DSA ou ML-KEM avec cette nouvelle méthode serait plusieurs ordres de grandeur plus lent que les meilleures attaques classiques (non quantiques) connues à ce jour. Selon les estimations de l'article, la complexité réelle pour attaquer ML-DSA serait de l'ordre de 2^x, avec des valeurs de x supérieures au millier, alors que le niveau de sécurité visé pour la plus petite instance de ML-DSA est de 2^128.

Plus largement, ces résultats sont intéressants pour les techniques mathématiques inédites qu'ils mobilisent, en appliquant des approches issues de champs différents à un nouveau contexte. Ils pourraient marquer le début d'une vague de recherches assistées par IA appliquant des algorithmes quantiques aux problèmes de treillis, et pourraient, à terme, inspirer des optimisations au niveau de l'implémentation, à l'image des avancées semi-autonomes observées sur les circuits de logarithme discret (le problème difficile qui sous-tend la cryptographie sur courbes elliptiques).

### Comprendre l'impact de l'IA sur la cryptographie

On peut voir les systèmes d'IA modernes comme des agrégateurs de connaissance humaine. De Navier-Stokes à l'hypothèse de Riemann, ce que l'IA fait le mieux, c'est relier des points entre différentes communautés de recherche. Aucun humain ne peut lire l'ensemble des articles de mathématiques ou de cryptographie publiés, mais l'IA le peut ; cela permettra de mettre au jour des idées dont on ignorait l'existence.

La recherche assistée par IA va faire progresser l'état de l'art en cryptanalyse, en améliorant les attaques connues et en en découvrant de nouvelles. Avec le temps, l'accumulation de recherches renforce la confiance dans nos systèmes cryptographiques. Mais contrairement à ce qui se passe en sécurité logicielle, l'adage « ça va s'aggraver avant de s'améliorer » ne s'applique peut-être pas ici.

Cloudflare affirme croire qu'il existe bel et bien des problèmes dont la difficulté de calcul permet de construire une cryptographie hors de portée de tout attaquant, quantique ou non. En particulier, les résultats d'Anthropic ne révèlent aucune faille fondamentale dans ML-KEM ou ML-DSA. La cryptanalyse assistée par IA pourrait légèrement réduire les marges de sécurité, mais les standards sont délibérément conçus avec des marges de sécurité suffisantes pour résister à l'épreuve du temps et à l'amélioration des attaques. Si un système cryptographique est fondamentalement sûr, aucune IA ni aucun ordinateur quantique ne pourra jamais le casser.

L'IA ne change pas le fait qu'un système cryptographique soit sûr ou non. Elle change la vitesse à laquelle on comprend son niveau de sécurité exact, face aux attaques classiques comme face aux attaques quantiques.

## Pourquoi ça compte
Cet article illustre un cas concret où la recherche assistée par IA touche directement aux fondations mathématiques de la cryptographie post-quantique déjà standardisée (ML-KEM, ML-DSA), tout en montrant comment un acteur majeur de l'infrastructure Internet réagit avec pédagogie face à l'incertitude et accélère malgré tout sa feuille de route de migration par prudence.
