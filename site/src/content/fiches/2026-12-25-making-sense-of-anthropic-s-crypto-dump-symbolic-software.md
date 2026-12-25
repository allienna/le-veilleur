---
title: "Making sense of Anthropic's crypto dump — Symbolic Software"
date: 2026-12-25
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fsymbolic.software%2Fblog%2F2026-12-23-anthropic-crypto-dump%2F%3Futm_source=tldrai/1/010001a2a8896d05-ddea4fa2-553f-49c5-8393-186f4e282220-000000/C4yY525chE3bp42VaVpHgReRDFo5ZvnF844Np9O7ovE=452"
canonical_url: "https://symbolic.software/blog/2026-12-23-anthropic-crypto-dump/"
authors: ["Symbolic Software"]
keywords: ["cryptographie post-quantique", "vérification formelle", "Lean 4", "Anthropic", "canaux auxiliaires", "preuves de sécurité"]
theme: "Sécurité"
tone: "opinion"
used_in: ["2026-12-25"]
---

## Résumé
Symbolic Software critique la publication par Anthropic, en décembre 2026, de 222 notes de cryptographie et de mathématiques rédigées par Claude, presque toutes accompagnées d'une formalisation en Lean 4. Après avoir passé en revue l'ensemble, l'entreprise présente les dix cas qu'elle juge les pires : bornes de sécurité vides ou très faibles, preuves de temps constant contredites par des mesures sur du matériel réel, spécifications incomplètes et constructions inexécutables. Elle soutient que les titres et la mention « prouvé en Lean » promettent davantage que ce que les preuves établissent, tout en reconnaissant que certaines notes de mathématiques pures et de complexité sont solides.

## Points clés
- Selon l'analyse, les réductions quantiques prouvées pour ML-DSA (note 000007) coûtent parfois plus cher qu'une attaque directe, et la borne quantique de durcissement de mots de passe de Sylvanite (note 000005) devient vide après environ 80 700 connexions.
- Du code prouvé « à temps constant » sur un modèle de processeur idéalisé (notes 000003 et 000015) présente des fuites observées sur Apple M2 et des variations de temps sur AMD Zen 5.
- La bibliothèque de 88 standards transcrits en Lean (note 000014), importée par treize autres notes, comporterait encore 80 à 170 exigences manquantes non documentées, selon l'estimation de ses propres auteurs.
- Plusieurs preuves reposent sur des hypothèses très fortes ou des modèles modifiés, par exemple en supposant l'inforgeabilité de FAEST′ au lieu de la démontrer (note 000006).
- Certains résultats théoriques aux titres accrocheurs correspondent à des schémas inexécutables, avec des clés de plus de $2^{2^{2^{2^{42\,000}}}}$ bits.

## Analyse approfondie
**Comprendre le déversement crypto d'Anthropic — Symbolic Software**

En décembre 2026, Anthropic a publié d'un coup, dans un seul dépôt, 222 notes de cryptographie et de mathématiques écrites par Claude. Presque chaque note est accompagnée d'une formalisation en Lean 4, et les titres se lisent comme une carrière de recherche entière compressée en un seul commit : du chiffrement à clé publique à partir de la fonction à sens unique de Goldreich, des preuves de sécurité sur le code machine pour le standard ML-DSA du NIST, un OPRF vérifiable post-quantique en Rust, 88 standards cryptographiques formalisés clause par clause, et une étude empirique sur les cryptosystèmes qui finissent par être cassés.

Personne n'a le temps d'auditer 222 articles en une semaine. C'est une partie du problème. Quand une organisation publie d'un seul coup une telle quantité de matériel technique dense et appose le tampon « prouvé en Lean » sur tout l'index, les lecteurs survolent naturellement les titres et supposent que les résultats correspondent à l'emballage.

Chez Symbolic Software, nous avons passé une grande partie de 2026 à étudier comment le marketing de la vérification formelle se détache des garanties de sécurité réelles, depuis libcrux de CE Labs jusqu'au pipeline de vérification hax de Cryspen, ce que nous avons documenté dans Verification Theatre et Verification Facade. Nous avons donc passé en revue les 222 notes d'Anthropic : les articles, les preuves LaTeX, les rapports de validité (soundness), les tableurs bruts, les tests matériels, ainsi que les énoncés et la documentation Lean 4.

Voici les dix pires cas du dépôt, expliqués simplement.

### 1. Note 000007 : une preuve quantique de ML-DSA plus lente que de simplement casser ML-DSA

La note 000007 implémente ML-DSA (FIPS 204), le principal standard de signature post-quantique du NIST, et promet une preuve de sécurité Lean « énoncée pour les octets des binaires x86-64 et AArch64 » face aux attaquants classiques comme quantiques. Détail amusant : l'introduction de l'article (`writeup/1-intro.tex`) cite notre propre article Verification Theatre pour son examen des « limites des bibliothèques vérifiées », puis tombe tout droit dans le même piège.

Pour comprendre pourquoi, rappelons comment fonctionne une preuve de sécurité cryptographique. On ne prouve presque jamais qu'un schéma de signature est incassable dans l'absolu. On construit plutôt un convertisseur appelé réduction. On montre que si un attaquant peut forger des signatures, on peut brancher cet attaquant dans la réduction pour résoudre un problème difficile sur les réseaux euclidiens. Cet argument ne tient que si la réduction elle-même est bien moins coûteuse que la résolution directe de ce problème. Si votre réduction effectue déjà plus de travail que la résolution du problème à partir de zéro, sans aucun attaquant, la preuve ne vous apporte aucune sécurité.

Dans la note 000007, aucun théorème Lean ne borne le temps d'exécution total des réductions. Son propre fichier `SOUNDNESS.md` le dit directement : un solveur sans borne de temps résout toujours les problèmes de réseaux, et aucun théorème ne borne le temps d'exécution total. Plus grave encore, lorsque les auteurs calculent dans `SOUNDNESS.md` le coût réel de leurs réductions quantiques, celles-ci s'avèrent plus lentes que de casser directement ML-DSA :

- La réduction quantique à oracle polynomial prend jusqu'à $2^{165}$ multiplications dans le corps ($2^{167}$ pour ML-DSA-87). C'est plus lent que de casser MLWE pour ML-DSA-44 ($2^{112}$), équivalent à le casser pour ML-DSA-65 ($2^{165}$), et plus lent que de casser MSIS pour ML-DSA-44 ($2^{107,6}$) comme pour ML-DSA-65 ($2^{159,8}$).
- Sans une mémoire quantique à accès aléatoire imaginaire, le parcours des points de hachage programmés demande $2^{130}$ à $2^{138}$ comparaisons (au-dessus de toutes les estimations de sécurité de ML-DSA-44), et le mélange quantique coûte $2^{119,5}$ portes, contre une estimation quantique de $2^{112}$ pour ML-DSA-44.
- Même la borne par exécutions effacées (erased-run) pousse la borne quantique sur 1 024 clés en ML-DSA-44 au-dessus de 1 (100 %), ce qui est mathématiquement vide de sens.

Quelques autres détails échappent aussi à l'annonce. L'inforgeabilité forte pour ML-DSA-44 relâche discrètement la borne de norme MSIS de 17 % (de 380 930 à 445 441), le code C généré ne porte aucune garantie d'inforgeabilité ni d'effacement des secrets, et aucun théorème ne relie le modèle d'appel binaire de la note aux spécifications Sail officielles des processeurs.

C'est exactement le problème que nous avons appelé une Verification Facade : des milliers de lignes de véritables preuves formelles, qui passent, mais n'établissent pas la propriété de sécurité concrète annoncée par le titre.

### 2. Note 000005 : un OPRF post-quantique en Rust dont la preuve quantique expire après 80 700 connexions

La note 000005 présente Sylvanite, une bibliothèque Rust vendue comme un PRF oblivious post-quantique déployable (pour les jetons Privacy Pass et le durcissement de mots de passe de type Pythia), avec des « preuves Lean qui établissent des bornes de sécurité concrètes pour le code source ». Elle vise la catégorie 3 du NIST (sécurité post-quantique de 192 bits) et indique aux déployeurs de retirer une clé après $2^{55}$ à $2^{63}$ requêtes.

En cryptographie concrète, une borne de sécurité devient vide dès que le plafond prouvé du taux de succès d'un attaquant atteint 1 (ou, pour les mots de passe, le double des chances d'une devinette à l'aveugle). Au-delà de cette ligne, le théorème ne dit plus rien. Regardez le tableau quantique enfoui dans le README et le `SOUNDNESS.md` de Sylvanite :

- Face à un attaquant effectuant $2^{128}$ opérations de son côté, la borne quantique prouvée en Lean pour le durcissement de mots de passe devient totalement vide après $2^{16,3}$ sessions (environ 80 700 connexions) ou $2^{18,6}$ requêtes de hachage (moins de 400 000 hachages). Même sans aucun calcul de la part de l'attaquant, la borne sur les mots de passe meurt à $2^{27,6}$ sessions.
- La borne quantique de pseudo-aléa atteint une probabilité de 1 à $2^{26,5}$ sessions avec du travail de l'attaquant, ou $2^{32,8}$ sans.

Un service web ordinaire pourrait dépasser toute la preuve de sécurité quantique avant le dîner, des milliers de milliards de fois plus tôt que le retrait prévu de la clé. Le README finit par admettre que seules deux attaques étroites atteignent la catégorie 3 et que « les bornes prouvées seules ne l'établissent pas ».

Une attaque réelle se cache aussi derrière ces preuves lâches. Les OPRF standards de la RFC 9497 obligent le serveur à joindre une preuve cryptographique qu'il a évalué la fonction honnêtement. Sylvanite se passe de cette preuve et dissimule à la place des vérifications leurres dans chaque requête client de 62,5 kilo-octets. Un serveur tricheur peut faire passer une mauvaise réponse à travers ces vérifications avec une probabilité de $2^{-39}$ à chaque tentative, et ce risque s'additionne sur tous les clients qui parlent au serveur. Comme l'admet `SOUNDNESS.md`, un serveur qui devine les emplacements de vérification atteint effectivement cette borne.

Sous le capot, Sylvanite repose sur un PRF à résidus de puissance relativement obscur, sans réduction à un problème standard (cassé en temps polynomial quantique s'il est un jour interrogé en superposition). Et `USE.md` porte un avertissement opérationnel sévère : dériver deux clés publiques à partir d'une même graine maîtresse peut révéler la clé secrète.

Lorsque nous avons audité la bibliothèque de chiffrement post-quantique de Massa Labs, la faiblesse critique s'est révélée être un oracle opérationnel qui permettait de retrouver les clés secrètes à partir du comportement d'acceptation ou de rejet. Sylvanite rappelle que 119 kilo-octets de documentation de validité Lean ne peuvent pas masquer une conception de protocole fragile.

### 3. Note 000006 : modifier FAEST du NIST tout en supposant acquise sa propre sécurité

La note 000006 propose de modifier FAEST version 3, un finaliste du troisième tour des signatures post-quantiques du NIST, pour en faire une variante maison appelée FAEST′. Le changement déplace le hachage du message vers le défi final afin que les signataires à seuil puissent précalculer des « présignatures » dans un protocole appelé Potluck. Le paquet met en avant « une preuve de sécurité pour FAEST » et 519 énoncés vérifiés en Lean.

Les ennuis commencent dès que l'on vérifie ce que ces 519 énoncés prouvent réellement sur FAEST′. Ils ne prouvent jamais qu'il est inforgeable. `SOUNDNESS.md` le dit sans détour : « FAEST′ est supposé inforgeable avec sept hachages fixes. Aucun théorème ne décharge cette hypothèse ni ne lui donne une valeur. » Pour la variante Even–Mansour, le README ajoute : « notre preuve écarte de telles attaques par hypothèse. Savoir si l'IV a besoin du message à cet endroit est une question ouverte. »

La modification affaiblit aussi la sûreté matérielle. Le README note que FAEST′ est « plus vulnérable aux fautes que FAEST », car un seul glitch qui répète une graine et un sel réutilise un arbre pour deux messages et expose la clé de signature.

Les bornes quantiques ne s'en sortent pas mieux. La version déterministe de FAEST′ ne tient que jusqu'à $2^{26}$ requêtes (environ 67 millions). Même si vous signez via des présignatures, produire une seule signature déterministe sous la même clé fait chuter la borne des présignatures à $2^{25}$ requêtes (33,5 millions).

Les lignes randomisées, plus élevées, à $2^{50}$, ne tiennent que parce que la preuve offre gratuitement à ses réductions une mémoire quantique à accès aléatoire, des oracles aléatoires privés et des exécutions du prouveur. Comme le concède le README : « Aucune borne ne survit à $2^{64}$ signatures si la mémoire est facturée, si les oracles le sont (à moins de supposer un PRF quantique), ou si le travail du signataire compte comme quantique. » Pour Potluck lui-même, « compter le travail classique comme quantique ne laisse aucune borne ».

Même les bornes classiques et adaptatives cèdent. Face à la recherche classique de clés AES, la perte de $112N$ de la preuve laisse un terme de forge de $2^{-9,2}$ (environ 1 sur 588) à $2^{80}$ de travail et $2^{32}$ signatures. Sous corruptions adaptatives, la somme des probabilités dépasse 1 (vacuité totale) à seulement 7 signataires quantiques sur 32, ou 12 sur 23.

La signature à seuil ne laisse presque aucune marge aux réutilisations cachées ou aux hypothèses sur les fautes, ce que nous avons constaté à maintes reprises dans notre audit 2PC-MPC pour dWallet Labs et dans nos travaux de modélisation à seuil avec Verifpal. Modifier un finaliste du NIST d'une manière qui nuit à la résistance aux fautes, puis afficher 519 énoncés Lean tout en supposant l'inforgeabilité du schéma modifié, c'est du pur théâtre de vérification.

### 4. Notes 000003 et 000015 : du code « vérifié à temps constant » qui fuit sur Apple M2 et AMD Zen 5

La note 000003 fournit des implémentations rapides en C et en assembleur de ML-KEM, ML-DSA et SHA-3 du NIST, dont il est prouvé en Lean, par rapport au modèle de processeur de la note 000015, qu'elles « ne divulguent aucune valeur autre que celles listées ».

On ouvre ensuite le dossier de tests matériels de la note 000003 elle-même (`bench/dmp/README.md`) et l'on voit le silicium réel ignorer la preuve.

Sur le matériel Apple M2, le préchargeur mémoire dépendant des données GoFetch agit directement sur le message ML-KEM-768 déchiffré. Lorsqu'un attaquant cache une adresse de cache choisie à l'intérieur du message déchiffré, la sonde constate que cette ligne de cache a été chargée dans le cache 25 à 26 % du temps (contre 0,2 à 0,9 % pour le témoin), même avec le mode Data-Independent Timing d'Apple activé. La colonne des mesures d'atténuation du README indique simplement : « aucune dans ce code ». Sur AMD Zen 5, des tests statistiques de temps ont également montré que la signature ML-DSA s'exécute jusqu'à 4 cycles plus vite avec des clés secrètes constantes ou creuses sous une horloge à fréquence constante, ce qui indique une variation de fréquence dépendante des données (le mécanisme physique à l'origine de Hertzbleed).

Comment des « preuves de temps constant au niveau du code machine » ont-elles pu manquer des fuites actives par canaux auxiliaires sur des puces Apple et AMD ? Parce que la note 000015 prouve le temps constant sur un processeur abstrait idéalisé qui écarte par hypothèse l'exécution spéculative, les préchargeurs dépendants des données, les fuites par contournement d'écriture (store bypass) et le bridage de fréquence, et qui omet les transferts en virgule flottante de son observateur standard. Le code machine compilé à partir de la couche C est par ailleurs seulement testé, jamais prouvé en Lean.

C'est exactement l'écart entre modèles abstraits et matériel physique que nous avons décrit dans notre analyse de CE Labs et dans Verification Facade, et c'est pourquoi nous traitons d'abord les canaux auxiliaires comme un problème matériel empirique, comme dans notre avis sur le timing de Kyber-K2SO. Une preuve de temps constant pour un processeur imaginaire ne protège pas les clés sur un processeur réel.

### 5. Note 000014 : 88 standards en Lean avec 80 à 170 exigences manquantes

La note 000014 commence par une phrase qui mériterait d'être encadrée au mur : « Une preuve sur du code cryptographique ne vaut pas plus que la spécification par rapport à laquelle elle est énoncée. » Elle transcrit ensuite « clause par clause » en Lean 88 standards cryptographiques (31 publications du NIST, 55 RFC, SEC 1 et X.690). Treize autres notes du dépôt (000001 à 000008, 000010 à 000013, et 000016) importent cette bibliothèque comme leur définition de confiance de FIPS 202, 203, 204, AES, SHA-2 et des protocoles des RFC.

Son propre auto-audit (`SOUNDNESS.md` et `results/clauses.tsv`) montre à quel point cette fondation est poreuse. Deux relectures complètes, clause par clause, ont mis au jour 1 711 conditions, cas optionnels, constantes et préconditions précédemment manqués (737 nouvellement ajoutés à Lean et 974 nouvellement documentés comme des écarts), dont 139 dans la RFC 9846, 86 dans Messaging Layer Security (RFC 9420), 64 dans SEC 1, 46 dans FIPS 186-5 et 38 dans ML-DSA (FIPS 204). Ces relectures ont aussi détecté deux valeurs carrément fausses qui avaient échappé aux vérifications précédentes, l'une dans ChaCha20-Poly1305 (RFC 8439) et l'autre dans le hachage parent racine de MLS (RFC 9420).

Même après la correction de ces 1 711 éléments, les propres statistiques de capture-recapture des auteurs estiment qu'il reste encore 80 à 170 exigences manquantes non documentées dans les 88 standards. Lorsqu'ils ont délibérément supprimé 84 conditions réelles pour tester l'efficacité de leur revue ligne par ligne à repérer les omissions, la revue en a manqué 41 sur 84 (49 %).

Dans nos découvertes sur ML-DSA chez CE Labs et dans notre suite de conformité Crucible (129 tests FIPS 203 et 204 construits à partir de vrais bugs d'audit), nous avons vu à maintes reprises que les bugs cryptographiques dangereux se cachent dans des conditions de cas limites sautées, que les vecteurs de test standards ne déclenchent jamais. Comparez la transcription en masse de 88 standards à la manière dont nos stagiaires d'été ont délimité `soundcalc-lean`, ou à la façon dont `leansphincs` suit, octet par octet, une unique spécification Lean 4 compacte. Les spécifications formelles fonctionnent quand elles restent assez petites pour que des humains puissent les auditer complètement, pas quand on en produit 88 en série en espérant que les omissions s'annulent.

### 6. Note 000090 : un raisonnement circulaire d'IA a posteriori, enveloppé dans une preuve Lean d'une division

La note 000090 est le seul article empirique du dépôt. Son titre phare affirme que « 57 % des conceptions de chiffrement spéciales sont cassées, contre 7 % des génériques », et elle inclut 1 664 lignes de code Lean 4 pour « recompter » les résultats.

Ouvrez `code/designs.csv` et `code/grades.csv`, et l'expérience s'effondre à vue d'œil. Pour classer les schémas en « spéciaux » et « génériques », une IA qui savait déjà quels schémas avaient été cassés a rédigé de courtes descriptions « anonymisées », que deux autres IA ont notées. Le déguisement n'a trompé personne. Les deux IA juges ont correctement nommé les 125 soumissions de concours sur 125, ont nommé 419 des 478 propositions académiques, et se sont souvenues du sort de 70 des 82 propositions cassées. Même pour des cassages de 2026 survenus après la date limite de leurs données d'entraînement, une IA juge affirmait encore « se souvenir » de l'issue de 5 des 7 propositions cassées, dont 2 des 4 tout nouveaux schémas de 2024–2025 dont elle ne pouvait en aucun cas connaître le cassage.

Comme les juges reconnaissaient les schémas, la réputation a écrasé la grille d'évaluation. L'article définit comme « spéciale » toute conception dont la clé publique cache une trappe implantée ou laisse fuiter des indices supplémentaires. Pourtant, pour 18 candidatures de concours célèbres et non cassées (dont Falcon, NTRUEncrypt, NTRU Prime, pqNTRUSign, BIKE et le KEM QC-MDPC), les IA juges ont explicitement coché oui pour les trappes implantées ou les indices supplémentaires et les ont tout de même classées « génériques », tout en plaçant Classic McEliece parmi les « spéciales ».

D'autres classifications étaient tout aussi étranges. SPHINCS+, fondé sur le hachage, s'est retrouvé au niveau 2 (« théorie des nombres sur anneaux ou classique »), le RSA post-quantique a été compté comme générique non cassé en ignorant l'algorithme de Shor (le prendre en compte réduit l'écart entre propositions à 32 % contre 24 %), et trois schémas (AIMer, Enhanced pqsigRM, HAETAE) ont été comptés deux fois d'un concours à l'autre.

Et que fait la preuve Lean 4 de 1 664 lignes ? Comme l'admet `lean/README.md`, Lean ne vérifie jamais si un seul schéma a réellement été cassé ou équitablement noté. Il vérifie seulement que 37 divisé par 65 fait 57 % et que 4 divisé par 60 fait 7 % sur le tableur contaminé. Faire passer un sondage circulaire de LLM dans un assistant de preuve n'en fait pas de la science. Un choix honnête de primitives, comme celui que nous exposons dans notre Post-Quantum Migration Playbook et dans nos recommandations de transition de décembre 2026, vient de la lecture de la cryptanalyse réelle, et non du fait de demander à des modèles de langage de renoter des schémas dont ils ont déjà mémorisé le sort.

### 7. Note 000018 : un chiffrement à clé publique à partir de la fonction de Goldreich qui n'exécute jamais la fonction

La note 000018 (« Trois XOR et une porte AND ») est la pièce maîtresse virale de ce déversement. Son titre promet un chiffrement à clé publique à partir de la fonction à sens unique de Goldreich, une minuscule fonction qui calcule chaque bit de sortie à partir de cinq bits d'un secret, à l'aide de trois XOR et d'une porte AND. Elle fournit aussi le modèle recopié dans des dizaines de notes suivantes du dépôt.

Trois faits simples remettent l'annonce en perspective.

Premièrement, le schéma de chiffrement n'exécute jamais la fonction de Goldreich. La génération de clés, le chiffrement et le déchiffrement exécutent une construction à base de codes complètement distincte et compliquée. La fonction de Goldreich n'apparaît qu'au sein d'une preuve de 200 pages, comme un tremplin logique : si quelqu'un pouvait casser ce schéma distinct, on pourrait théoriquement le réutiliser pour inverser aussi la fonction de Goldreich.

Deuxièmement, on ne peut toujours pas construire de chiffrement à clé publique à partir d'une fonction de hachage comme SHA-256. En 1989, Impagliazzo et Rudich ont prouvé qu'on ne peut pas obtenir de chiffrement à clé publique à partir d'une fonction à sens unique traitée comme une boîte noire ; il faut exploiter son câblage interne. La note 000018 ne renverse pas ce théorème. Elle ne fonctionne que parce que la fonction de Goldreich a un câblage extraordinairement creux (chaque bit de sortie ne lit que cinq bits d'entrée, tandis que la fonction produit bien plus de bits qu'elle n'en reçoit). Les vrais hachages comme SHA-256 brouillent chaque bit en profondeur, si bien que cette astuce ne s'applique jamais à eux.

Troisièmement, personne ne pourrait jamais exécuter ce schéma, même en principe. Aux plus petits paramètres couverts par la preuve, une seule clé occupe plus de $2^{2^{2^{2^{42\,000}}}}$ bits. L'univers observable contient environ $2^{266}$ atomes, ce qui, par comparaison, fait paraître cette taille de clé comme l'infini.

La théorie de la complexité purement asymptotique est tout à fait légitime lorsqu'elle est présentée comme telle. La glisser dans un déversement massif de cryptographie sous un titre qui sonne comme du chiffrement à clé publique à partir de simples portes symétriques, voilà comment on fabrique du battage.

### 8. Notes 000040 et 000041 : des MAC cassés et des chiffrements jouets à l'échelle de l'univers

Les notes 000040 (« Chiffrement à clé publique à partir de CBC-MAC avec une S-box secrète ») et 000041 (« Chiffrement à clé publique à partir de n'importe quel nombre de tours de S-box secrètes ») appliquent exactement la recette de la note 000018 à des noms familiers de la cryptographie symétrique. Toutes deux réutilisent le même schéma à base de codes inexécutable de la note 000018, aucun des deux schémas n'exécute jamais CBC-MAC ni un chiffrement à S-box, et tous deux reposent sur des substitutions trompeuses dans leurs hypothèses.

Dans la note 000040, le « CBC-MAC » échoue complètement en tant que véritable code d'authentification de message. La sécurité classique de CBC-MAC cède à $\sqrt{N}$ requêtes pour une table de taille $N$, et un attaquant qui peut choisir seulement $2N$ messages retrouve l'intégralité de la table S-box secrète. Comme la construction est cassée en tant que MAC, l'article invente à la place une énigme artificielle : traiter une énorme table de correspondance à $N$ entrées comme clé secrète, fixer une longueur de message constante $r$ supérieure à $2^{2^{2^{2^{42\,000}}}}$ mots, donner à l'attaquant $N^{r^{0,51}}$ paires message-tag aléatoires, et supposer qu'aucun circuit ne peut ajuster une table cohérente (à $N^{r/2}$ paires, même cette énigme s'effondre).

Dans la note 000041, le README demande si une structure à clé publique survit à « un chiffrement de mille tours » et déclare qu'« aucun nombre de tours n'est excessif ». Voici l'astuce : une fois choisi le nombre de tours $r$, la preuve étire la grille de blocs du chiffrement à plus de $2^{Cr^2}$ colonnes, où $C$ dépasse lui-même $2^{2^{2^{2^{42\,000}}}}$. Chaque S-box de chaque tour est sa propre table secrète géante à $N$ entrées, et l'attaquant obtient $2^{n/4}$ textes clairs connus.

Même ainsi, quatre tours sont déjà cassés par l'algèbre linéaire, les attaques à clairs choisis atteignent sept tours, et l'article admet que des matrices de mélange adverses peuvent casser même mille tours. Dans les deux notes, les énoncés Lean ne fixent jamais de borne concrète sur $r$ ou sur la largeur de bloc $D$, de sorte que leur propre documentation Lean admet qu'ils ne prouvent rien pour un chiffrement ou une longueur de message fixés, quels qu'ils soient.

### 9. Notes 000025 et 000028 : des KEM « exécutables » dont les preuves Lean changent discrètement les règles

L'index du dépôt (`000017/encryption.md`) range les notes 000025 et 000028 parmi les « schémas qui ont été exécutés ». Toutes deux affichent bien en vue des mentions « prouvé en Lean », mais dans les deux cas `lean/README.md` admet discrètement que la preuve formelle change le modèle de coût et ignore le code Rust livré.

La note 000028 (eKEM) pèse 37 mégaoctets par échange et ne peut pas utiliser l'équivalence de codes simple. Elle suppose à la place que l'équivalence de codes demande toujours $2^{350}$ étapes quantiques même lorsqu'environ 20 à 21 % des colonnes du code ne sont pas mélangées. Regardez la propre courbe d'attaque de l'article : laisser 25 % non mélangés casse déjà l'hypothèse des $2^{350}$, et en laisser un peu plus de 31 % fait tomber le coût à zéro (temps polynomial). Si le temps de déchiffrement laisse fuiter un seul indice indiquant si suffisamment de correspondances ont été trouvées, environ 10 000 chiffrés choisis exposent la clé secrète d'Alice.

Consultez maintenant `lean/README.md` : « Le théorème 4.2 a les exposants donnés dans l'article, mais une unité différente, de sorte qu'aucun des deux théorèmes n'implique formellement l'autre. » Comme Lean mesure la longueur des programmes en lignes (où une ligne peut nommer 1 000 qubits) plutôt qu'en bits, son solveur déroulé équivaut à environ $2^{363}$ des étapes de l'article (ce qui renforce l'hypothèse de jusqu'à 19 bits, à $2^{369}$), tandis que la double facturation par requête des attaquants en ligne droite (straight-line) fait passer la sécurité prouvée de 128 à 127 bits. Lean ne vérifie jamais non plus le code Rust.

La note 000025 propose un KEM de 18,2 mégaoctets et de 41 secondes utilisant le LPN classique à bruit constant (une équation sur seize fausse). Puis sa propre sous-section intitulée « Le faible bruit s'est déplacé dans la clé » admet que la clé secrète n'utilise que 27 lignes actives sur 1,4 million, ce qui reporte le risque sur une seconde hypothèse de décodage à faible marge ($2^{183}$ supposé contre $2^{210}$ pour la meilleure attaque estimée).

De son côté, `lean/README.md` admet que les solveurs Lean déroulent les boucles en tables codées en dur comptant jusqu'à $2^{167}$ lignes, ce qui porte la taille des solveurs prouvés à $2^{177}$ et $2^{210}$ lignes, sans les compter dans la mémoire ni les facturer au bit. Cela échoue explicitement à couvrir la borne textuelle de $2^{144}$ de l'article lui-même ou son modèle de coût au niveau du bit et, là encore, le code Rust n'est jamais vérifié.

### 10. Note 000088 : 253 gigaoctets pour un écart de 7 % que de la RAM ordinaire bat en 512 fois moins d'opérations

La note 000088 promet un « accord de clés inconditionnel à une taille concrète » : une sécurité sans aucune hypothèse mathématique non prouvée, à une échelle qu'un ordinateur peut réellement exécuter.

Ce que l'on obtient en réalité est comique. Alice et Bob dépensent $2^{43}$ portes logiques et bits aléatoires et transmettent une chaîne aléatoire de 253 gigaoctets, simplement pour prouver qu'un espion a besoin de 7 % de portes logiques en plus (4,65 portes par bit contre 4,34). Comme l'écrit le README lui-même : « Sept pour cent ne valent rien comme protection. »

Même ces 7 % ne survivent que dans un modèle jouet où l'espion est un circuit booléen rigide et câblé, sans mémoire à accès aléatoire, contraint de parcourir les 253 gigaoctets à plusieurs reprises. Comme l'admet `tex/attacks.tex`, n'importe quel ordinateur normal doté de RAM enregistre la transcription de 253 gigaoctets, relit 185 mégaoctets et termine la récupération de la clé en $2^{34}$ opérations sur bits (512 fois moins d'opérations qu'Alice et Bob n'en ont dépensé), effaçant complètement l'écart de sécurité.

Même à l'intérieur du modèle de circuit sans RAM, la comptabilité considère l'envoi de 253 gigaoctets sur un réseau comme totalement gratuit. Si Alice et Bob paient une seule unité de coût par bit transmis tandis que l'espion écoute gratuitement, leur coût augmente de 23 % et l'écart de 7 % à $2^{43}$ disparaît entièrement.

Notre position chez Symbolic Software est la même depuis 2017 : les modèles de menace et les hypothèses décident de tout. Lorsque nous avons publié Verifpal 1.0 avec son article d'accompagnement, nous avons imprimé ses limites de sessions bornées directement dans la sortie du verdict de l'outil, pour que personne ne puisse confondre une vérification bornée avec une preuve inconditionnelle. Appeler « accord de clés inconditionnel à une taille concrète » un tour de force de 253 gigaoctets qui perd face à de la RAM ordinaire va dans la direction opposée.

### Conclusion

La démonstration de théorèmes assistée par IA est réellement utile pour formaliser des mathématiques bien délimitées, et certaines des notes de mathématiques pures et de complexité de ce dépôt tiennent parfaitement à la vérification.

Ce qui casse ici, c'est le décalage entre des titres produits en volume et la réalité de l'ingénierie. Dans les notes théoriques, le « chiffrement à clé publique à partir de la cryptographie symétrique » s'avère à plusieurs reprises désigner des constructions inexécutables avec des clés de $2^{2^{2^{2^{42\,000}}}}$ bits, bâties sur des MAC cassés ou des chiffrements jouets à l'échelle de l'univers. Dans les notes appliquées qui touchent aux standards du NIST et à du code Rust livré, les mêmes badges Lean coiffent des réductions quantiques plus lentes que la force brute (000007), des preuves quantiques sur les mots de passe qui s'effondrent après 80 700 connexions (000005), des finalistes du NIST modifiés qui supposent acquise leur propre inforgeabilité (000006), des preuves de temps constant qui laissent fuiter des secrets ML-KEM déchiffrés sur le silicium Apple M2 (000003), et une bibliothèque de spécifications de 88 standards comportant, selon les estimations, 80 à 170 omissions non documentées (000014).

Déverser 222 notes denses en une seule publication garantit que les titres et les badges « prouvé en Lean » circulent bien plus vite que quiconque ne peut vérifier les petits caractères. Une preuve formelle garantit seulement qu'une conclusion découle de ses définitions et de ses hypothèses. Décider si ces définitions correspondent au matériel réel, si les hypothèses tiennent et si les bornes ont un sens à des tailles réelles relève toujours d'un jugement cryptographique au niveau de la conception.

## Pourquoi ça compte
La source met en évidence un risque central de la recherche produite par IA à grande échelle : une preuve formelle valide peut reposer sur des hypothèses, des modèles ou des bornes qui la privent de portée pratique. Pour la veille, cela invite à lire la documentation de validité avant de se fier à un badge « prouvé en Lean », tout en gardant à l'esprit que cette critique émane d'un acteur du secteur qui s'appuie aussi sur ses propres travaux.
