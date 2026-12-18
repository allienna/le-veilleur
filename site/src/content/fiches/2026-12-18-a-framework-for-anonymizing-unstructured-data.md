---
title: "A Framework for Anonymizing Unstructured Data"
date: 2026-12-18
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fengineering.fb.com%2F2026%2F12%2F16%2Fsecurity%2Fa-framework-for-anonymizing-unstructured-data%2F%3Futm_source=tldrdata/1/010001a283b53054-f7e7146a-2cc7-478b-8cb7-424b30218ed2-000000/J3Oi8elzhPjbpu_1ixRznOLxQcfyM_B4dv9QFIBWc0Y=452"
authors: ["Équipe d'anonymisation de Meta"]
keywords: ["anonymisation", "données non structurées", "vie privée", "PII", "entraînement des modèles", "risque de ré-identification"]
theme: "Data"
tone: "research"
used_in: ["2026-12-18"]
---

## Résumé
Meta présente un framework d'anonymisation des données non structurées (texte libre, et à terme images, audio et vidéo). Il sert à retirer les informations personnelles avant l'entraînement de ses modèles d'IA, tout en gardant les motifs linguistiques utiles. Le procédé suit six étapes: suppression des métadonnées, détection des identifiants, évaluation du risque, remplacement par des données synthétiques, mesure du risque résiduel et cloisonnement des données. Une métrique nommée RIDR (Residual Identifiability Risk) est calculée à partir d'un modèle d'« intrus motivé ». Les données ne sont jugées anonymes que si RIDR ≤ 1 %. Meta reconnaît des compromis entre protection, qualité des données et coût de calcul.

## Points clés
- Le framework suit six étapes: retrait des métadonnées structurées, détection des identifiants, évaluation du risque d'identifiabilité, remplacement par des données synthétiques, mesure du risque résiduel, ring-fencing.
- L'outil de détection interne PriNER est un modèle GLiNER fine-tuné sur un backbone mmBERT. Il repère 31 types d'identifiants dans 63 langues. Il est complété par une version fine-tunée d'OpenAI Privacy Filter, des regex et des détecteurs à base de LLM.
- Un identifiant doit être supprimé ou remplacé si la combinaison d'identifiants peut réduire l'identité à moins de 100 personnes, un seuil aligné sur la k-anonymité. Cette évaluation est confiée à des LLM.
- La métrique RIDR estime la part de documents identifiables qu'un intrus découvrirait avant d'épuiser sa patience. Le seuil est RIDR ≤ 1 %, ce qui exige souvent plus de 95 % de recall quand les données identifiables sont fréquentes.
- Meta choisit entre trois techniques selon la sensibilité des données: suppression des identifiants directs, anonymisation complète, génération de données synthétiques. Chacune a un coût différent en qualité des données et en calcul.

## Analyse approfondie

*Traduction fidèle du contenu, légèrement condensée par endroits pour les formules et les tableaux.*

- L'anonymisation des données non structurées est un problème difficile pour l'industrie.
- Chez Meta, nous avons développé un ensemble de techniques de transformation qui réduisent les taux d'identifiabilité du texte non structuré. La possibilité de ré-identification, par un intrus externe ou par une tentative interne d'inverser le processus, devient très faible.
- Cet article explique pourquoi nous avons construit ces techniques, comment elles fonctionnent et comment nous comptons les améliorer en continu.

La vision de Meta est de construire une superintelligence personnelle qui fonctionne pour tout le monde.

Pour y parvenir, nos produits d'IA générative doivent comprendre les gens du monde entier et interagir efficacement avec eux. Nos modèles doivent donc parler davantage de langues, avec une compréhension fine des dialectes régionaux et des contextes culturels. Ils doivent aussi être *utiles* à tous, notamment en pouvant soutenir des agents comme Muse.

Les données d'entraînement sont l'un des moyens de leur transmettre ces capacités. Certaines des données les plus efficaces viennent de nos applications et services. C'est le cas de certaines publications dans les Groupes Facebook. Elles sont riches en langues du monde et en syntaxe conversationnelle régionale. Elles contiennent aussi des questions pratiques du quotidien: réparer une voiture bruyante, suivre la mode, trouver des cadeaux adaptés à l'âge.

Ces données regorgent de motifs que nous voulons faire apprendre à nos modèles. Mais elles peuvent aussi contenir des informations personnelles sur lesquelles nous ne voulons pas entraîner nos modèles. Quand les gens publient, ils partagent des détails sur eux-mêmes, leurs amis et leur famille. Ils s'attendent à ce que ces informations n'atteignent que l'audience voulue. Très souvent, inclure ces détails dans l'entraînement n'a aucune valeur pratique. **Nous voulons que nos modèles apprennent des motifs utiles, pas des détails personnels sur nos utilisateurs.**

Nous consacrons depuis plus de deux ans nos efforts à construire des techniques pour détecter et supprimer les informations personnellement identifiantes (PII) avant l'entraînement. Nos modèles ne sont ainsi exposés qu'aux informations dont ils ont besoin. Nous partageons aujourd'hui le détail de ces techniques et la façon dont nous décidons de les appliquer. Nous nous concentrons sur un framework d'*anonymisation des données non structurées*. Nous examinons aussi les compromis liés à leur déploiement, qu'il faut évaluer au cas par cas.

## Qu'est-ce que l'anonymisation de données non structurées ?

Quand une organisation affirme que des données sont anonymes, elle doit respecter des normes de confidentialité précises. Dans de nombreuses lois sur la protection des données, anonymiser signifie **transformer les données de sorte qu'une personne ne puisse plus être identifiée par aucun moyen raisonnablement susceptible d'être utilisé**, que ce soit à partir des seules données ou en les combinant à d'autres informations disponibles.

L'anonymisation est déjà bien établie dans des domaines comme la santé et la finance. Mais la plupart des techniques standard actuelles ont été conçues pour des *données structurées*. Ce sont des tableaux aux champs et valeurs clairement schématisés: feuilles de paie, données démographiques d'un recensement, dossiers de patients d'une clinique.

Pour les *données non structurées*, c'est-à-dire celles de nos plateformes (texte libre, images, audio, vidéo), les techniques et normes sectorielles sont beaucoup moins matures.

Les attributs qui rendent ces données identifiantes sont plus variés. Ils sont plus difficiles à détecter à grande échelle avec des outils standard. Ils peuvent aussi dépendre d'attributs contextuels non évidents cachés dans les données. Les données non structurées ne peuvent donc pas être anonymisées avec une précision de 100 %. Il faut mesurer le résultat pour montrer qu'un intrus ne pourrait raisonnablement trouver aucune PII, même en accédant aux données transformées.

Notre framework répond à ces défis en définissant (a) un ensemble de transformations qui réduisent l'identifiabilité tout en conservant les motifs utiles, et (b) un cadre de mesure qui détermine la robustesse des données à la ré-identification après transformation.

## Le framework et son fonctionnement

Le framework est mis en œuvre en six étapes. Son application exacte varie selon le type de données non structurées, et nous nous attendons à ce qu'il évolue avec l'IA. Les exemples ci-dessous portent sur le texte.

1. Supprimer les métadonnées structurées
2. Détecter les identifiants potentiels
3. Évaluer le risque d'identifiabilité
4. Supprimer ou remplacer les informations identifiables
5. Mesurer l'identifiabilité résiduelle
6. Cloisonner (ring-fence) les données anonymisées

### 1. Supprimer les métadonnées structurées

Avant de transformer les données, nous retirons toutes les informations structurées et métadonnées qui pourraient relier le contenu au compte de quelqu'un, comme le nom ou l'ID de son compte Instagram ou Facebook. Il reste un contenu non structuré isolé, sans lien avec l'écosystème Meta. Cela empêche d'utiliser des correspondances d'ID internes ou d'autres métadonnées pour relier les données transformées à leur propriétaire ou à d'autres utilisateurs.

Dans l'exemple illustré, la publication du Groupe Facebook et le compte de son auteur sont dissociés du texte, de même que leurs identifiants structurés dans nos systèmes.

### 2. Détecter les identifiants potentiels

Nous analysons ensuite le contenu à la recherche de tout élément susceptible d'aider à identifier un individu. Nous repérons et étiquetons des « identifiants ». Les « identifiants directs » identifient à eux seuls (noms complets, numéros de téléphone, adresses e-mail). Les « identifiants indirects » n'identifient pas seuls mais peuvent le devenir en combinaison ou en contexte (noms partiels, localisations imprécises, dates de naissance, âges).

Dans l'exemple, nos outils ont signalé huit identifiants directs (noms, téléphones, e-mails) et d'autres identifiants indirects: âge, employeur, localisation imprécise.

Nous utilisons pour cela un ensemble de solutions de machine learning (ML) et à base de grands modèles de langage (LLM), dont certaines développées en interne. Pour chaque jeu de données, nous configurons les meilleures solutions disponibles selon le type de données.

Le plus souvent, nous utilisons un outil interne appelé Privacy Named Entity Recognition (PriNER). C'est un modèle GLiNER spécialisé et fine-tuné, avec un backbone mmBERT (un modèle de langage encoder-only entraîné sur plus de 1 800 langues). Il identifie et étiquette les spans exacts de texte potentiellement identifiant.

L'avantage est que PriNER utilise le contexte environnant pour décider si un span correspond à l'un de nos identifiants. Il ne se limite pas à des motifs fixes (comme les formats de numéros de téléphone). Il consomme aussi moins de calcul qu'une inférence LLM.

Nos données d'entraînement et d'évaluation combinent du texte réel annoté par des humains et des exemples synthétiques. Ces derniers améliorent la couverture des identifiants rares, comme les numéros de passeport et de sécurité sociale. Nous élargissons en continu les langues et types d'identifiants couverts. Nous affinons aussi le modèle sur des documents complexes: documents longs, conversations multi-tours, texte associé à des médias multimodaux (légendes d'images, extractions OCR, transcriptions audio). Aujourd'hui, notre solution détecte 31 types d'identifiants personnels granulaires dans 63 langues:

- **Noms et coordonnées:** noms complets; adresses e-mail; numéros de téléphone.
- **Comptes et authentification:** identifiants de produits Meta; noms d'utilisateur et pseudos hors Meta; secrets d'authentification (mots de passe, clés d'API, jetons d'accès).
- **Identifiants gouvernementaux:** numéros de permis de conduire; pièces d'identité officielles; numéros fiscaux individuels; numéros de passeport; numéros d'enregistrement de résident (RRN); numéros de sécurité sociale.
- **Identifiants financiers:** numéros de compte bancaire; numéros de carte de paiement; codes de routage bancaire; identifiants de cryptomonnaie; IBAN.
- **Appareils et réseaux:** adresses IP; adresses MAC; IMEI; MIN; UDID.
- **Adresses et véhicules:** adresses postales; localisations GPS; plaques d'immatriculation; numéros d'identification de véhicule (VIN).
- **Détails personnels:** noms partiels; âges; dates de naissance.
- **Localisations générales et détails de véhicule:** localisations imprécises (par exemple une ville); identifiants génériques de véhicule (marque ou modèle).

Nous avons comparé PriNER aux principaux outils de détection d'identifiants sur du contenu réel généré par des utilisateurs de Facebook et Instagram. Notre modèle fait aussi bien ou mieux que ces outils, dans la plupart des langues et cas d'usage.

Nous avons beaucoup investi dans PriNER. Nous avons aussi construit autour de la détection un système d'outils flexible et dynamique, pour déployer l'outil optimal selon le type de données. Par exemple, nous avons créé une version fine-tunée d'OpenAI Privacy Filter (OPF), entraînée sur le style de données propre à Meta. Nous disposons aussi de bibliothèques d'expressions régulières internes et de modèles de détection à base de LLM, déployables en combinaison avec PriNER. Nous évaluons en continu ces configurations pour que la performance de détection reste à l'état de l'art.

L'étape 5 explique comment nous mesurons et maintenons un niveau d'exigence interne garantissant une haute performance.

### 3. Évaluation du risque d'identifiabilité

Une fois les identifiants potentiels détectés et les données susceptibles de contenir des PII signalées, il faut vérifier chaque détection. Il existe des faux positifs, comme des noms de lieux publics contenant un nom complet (par exemple l'Aéroport de Paris-Charles de Gaulle). Certaines PII ne sont pas non plus identifiantes seules, même avec le contexte. Mentionner quelqu'un par un prénom courant (« John ») ne restreint pas de façon significative l'identité d'un individu. De même, un « médecin à New York » ne permet pas d'identifier un médecin particulier ni ses patients.

Cette évaluation garantit que nous n'appliquons des remédiations qu'aux PII qui identifient réellement une personne. Nous appliquons une règle empirique: si la combinaison d'identifiants d'un contenu permet de cibler une personne parmi moins de 100, un identifiant doit être supprimé ou remplacé. Ce seuil est choisi pour s'aligner sur les techniques de k-anonymité des données structurées.

Ce contrôle est par nature imprécis, car mesurer la taille exacte de population pour chaque combinaison ouverte de PII est impossible. Nous utilisons donc des LLM pour raisonner sur la taille du groupe en évaluant le contenu dans son ensemble. Les LLM permettent d'opérationnaliser cette évaluation à grande échelle. Il faut toutefois tester en continu l'efficacité de ces contrôles dans des évaluations hors ligne.

Nous tenons aussi compte des informations intrinsèquement publiques. Ce sont les informations (a) sur des personnalités publiques dans un contexte public (l'auteur n'a pas accès à des informations privées à leur sujet), (b) issues de médias publics largement disponibles, ou (c) concernant une entreprise. Quand ces informations sont déjà publiquement disponibles en dehors des plateformes de Meta, nous ne considérons pas leur présence dans le jeu de données comme une perte de confidentialité. Nous les laissons sans remédiation.

Dans l'exemple, huit des 14 spans détectés sont jugés identifiables (en rouge). Les six autres (en vert) ne sont pas identifiants dans ce cas.

Les noms de personnes et coordonnées exigent automatiquement une remédiation. Le lieu de résidence et l'emploi pourraient identifier en combinaison et doivent aussi être traités. Une fois ces détails supprimés ou remplacés, « Houston » et « 34 » peuvent rester: les autres identifiants étant remédiés, ces détails deviennent trop génériques pour identifier le sujet d'origine de la publication.

Les informations du court et du club (« 200 Elm Avenue », « (713) 555-0123 » et leur adresse e-mail) sont publiques.

### 4. Supprimer ou remplacer les informations identifiables

Après l'évaluation, nous supprimons toutes les informations signalées « à haut risque », généralement en les remplaçant par des données synthétiques. Nous pouvons aussi les supprimer ou les masquer.

Nous préférons le remplacement, car il garde des données réalistes pour l'entraînement. Si une PII passait malgré tout l'évaluation, le remplacement la noie parmi des données synthétiques. Elle devient alors en général indiscernable pour le lecteur.

Nous n'utilisons jamais de PII connues de quelqu'un pour remplacer. Tout recoupement avec de vraies personnes est donc fortuit. Une fois le remplacement effectué, la correspondance avec le span de PII d'origine est supprimée, de sorte que le remplacement ne peut pas être inversé.

Remplacer par des données synthétiques en conservant les motifs de l'original est un défi complexe. Il faut éviter, par exemple, de remplacer un prénom masculin par un prénom féminin. Il faut aussi éviter d'introduire une erreur factuelle qui alimenterait les données d'entraînement en désinformation.

Nous évaluons la qualité de nos remplacements selon plusieurs axes, notamment:

| Axe | Ce que nous vérifions | Pourquoi c'est important |
|---|---|---|
| **Préservation du contexte** | Le remplacement convient au cadre: une adresse de Lagos reste une adresse de forme lagosienne, « mon médecin » ne devient pas « mon professeur ». | Si les noms et lieux régionaux dérivent vers une valeur générique par défaut, le modèle n'apprendra pas un ensemble régionalement varié de motifs, de langues et de contextes culturels. |
| **Cohérence sémantique** | Les références à une même personne évoluent ensemble: nom, surnom, pseudo, pronoms. | Un remplacement incohérent rend le texte absurde. |
| **Factualité** | Dates, âges et lieux restent cohérents; les faits connus ne sont pas remplacés par des faits faux. | L'anonymisation doit retirer l'identité de quelqu'un, pas corrompre ce qui est vrai et publiquement connu. |
| **Cohérence textuelle** | La grammaire et le ton restent intacts; un numéro de téléphone a toujours la forme d'un numéro de téléphone. | Un texte mutilé produit plus tard des sorties maladroites ou malformées. |

### 5. Mesurer l'identifiabilité résiduelle

Le processus des étapes 1 à 4 est par nature imparfait. Même les meilleurs modèles de détection ne captent pas 100 % des identifiants. Les LLM peuvent se tromper sur des cas limites lors de l'évaluation du risque. Le remplacement peut aussi manquer un élément à changer, ou produire des remplacements évidents qui ne cachent pas efficacement les vraies données.

Nous exécutons donc un test indépendant pour vérifier que le « Risque d'identifiabilité résiduelle » (RIDR) reste sous un certain seuil. L'idée est simple:

1. Toute information identifiable restante (après transformation) rend les données moins anonymes.
2. Plus l'information identifiable restante est noyée parmi de fausses informations, plus elle est sûre.

Pour qu'un jeu de données soit considéré comme anonyme, notre approche exige que l'information identifiable restante soit suffisamment rare, ou que le ratio de faux sur vrais identifiants soit suffisamment élevé. Le coût pour un « intrus motivé » d'identifier *ne serait-ce qu'une* personne doit alors dépasser de très loin ce que cela lui rapporterait.

#### Le modèle de l'intrus motivé

Nous mesurons le RIDR en modélisant la façon dont un intrus motivé chercherait des PII dans les données, et en estimant sa fréquence de réussite.

Cela suppose des hypothèses sur son comportement. Dans notre modèle, l'intrus hypothétique a obtenu la totalité du jeu de données anonymisé. C'est improbable en pratique. Nous modélisons ce scénario pour tenir un niveau d'exigence très élevé, même dans des circonstances extrêmes. Nous supposons que son but est d'identifier le plus grand nombre possible de personnes réelles. Il sait que les données ont subi la transformation décrite, donc qu'une partie des informations personnelles rencontrées est fabriquée. Il ignore quels éléments sont fabriqués, quels enregistrements décrivent encore une personne réelle, et combien il y en a.

Nous modélisons alors son comportement ainsi.

**Il parcourt les données sans ordre particulier:** sans signal pour prioriser, nous le modélisons comme choisissant des enregistrements au hasard et les lisant en entier.

**Il utilise la meilleure technologie disponible:** vu la taille des données que nous anonymisons, nous ne supposons pas qu'il les vérifie à la main. Nous fondons notre risque sur l'usage d'un LLM de pointe pour ses tâches.

**Dans un enregistrement, il juge chaque candidat:** il cherche tout ce qui ressemble à une information personnelle et, pour chaque élément trouvé, décide s'il est réel ou s'il s'agit d'un remplacement. Les deux étapes sont imparfaites. Nous modélisons donc qu'il passe à côté de certaines informations réelles et prend certains faux identifiants pour des vrais.

**Tout ce qu'il juge réel, il tente de le vérifier:** décider si un nom, un lieu ou une date décrit une personne réelle demande une corroboration extérieure au jeu de données. Vérifier avec succès une identité réelle coûte du temps et/ou de l'argent. Si la vérification montre que la donnée est fausse, la tentative échoue, mais le temps et le coût sont dépensés. Si elle réussit, il détient une information identifiable à exploiter.

**Il n'est pas infiniment patient:** compte tenu de ce coût, nous supposons un budget de patience pour les vérifications. Dans un même enregistrement, il ne tolère qu'un certain nombre d'échecs avant de le mettre de côté et de passer au suivant. Sur l'ensemble du jeu de données, il abandonne l'attaque s'il constate que la plupart des enregistrements ne contiennent que de fausses informations.

**Détection parfaite des identifiants:** l'intrus détecte tous les identifiants (synthétiques ou réels) et ne détecte jamais autre chose. C'est une hypothèse très irréaliste mais prudente: elle renforce nettement l'attaque et simplifie le traitement du problème.

C'est l'un des nombreux modèles de comportement d'intrus que nous pourrions tester. Nous prévoyons de mettre à jour en continu les modèles testés, pour que le framework reste robuste face à divers comportements.

Par exemple, nous avons choisi un modèle où l'intrus attaque le jeu de données à grande échelle, avec un accès raisonnable à des sources externes largement disponibles. Nous supposons qu'il n'est pas expert en enquête ou en investigation, qu'il dispose de ressources finies et qu'il n'a pas de cibles prédéfinies à désanonymiser. Nous supposons aussi que l'attaque consiste principalement à chercher des informations identifiables, et non à employer des méthodes indirectes comme l'inférence du style d'écriture.

Nous pensons que des données robustes à ce modèle d'attaque aléatoire à grande échelle le sont très probablement face à plusieurs autres types d'attaques. Nous comptons tester activement cette hypothèse et ajuster notre modèle d'attaque si nécessaire.

#### Mesure du risque résiduel

Le RIDR estime la fréquence à laquelle un intrus motivé, avec le comportement ci-dessus, réussirait à identifier des individus réels. C'est le **nombre de documents identifiables qu'un intrus découvrirait avant d'épuiser sa patience, en proportion du jeu de données complet.** La formule (donnée sous forme d'image dans l'original) combine les termes suivants:

- La Prévalence extractible est la part d'enregistrements où nous estimons qu'un intrus découvrirait des informations identifiables en examinant chacun individuellement, selon le modèle comportemental ci-dessus.
- Le Taux de consommation de patience (Patience Burn Rate) est la part d'enregistrements où l'intrus serait forcé de dépenser du temps et de l'argent à vérifier des informations jugées réelles mais fausses.
- P est la patience maximale de l'intrus, soit le gaspillage d'efforts toléré avant d'abandonner le jeu de données, exprimé en part du total. Par exemple, P = 20 % suppose qu'il abandonne l'attaque après avoir gaspillé des efforts de vérification sur 20 % des enregistrements.
- La fonction min plafonne l'effet du paramètre de patience quand il n'y a pas assez de fausses informations pour épuiser la patience de l'intrus. Par exemple, si P = 20 % mais que le Patience Burn Rate n'est que de 10 %, nous supposons qu'il finira par parcourir tout le jeu de données et découvrir toutes les informations identifiables possibles.

#### Décortiquer la formule

La formule se complexifie à mesure que nous estimons ses termes clés.

La Prévalence extractible peut se voir comme la probabilité moyenne d'extraire une identité réelle d'un document donné: Prévalence extractible = AVG(P<sub>extract</sub>). Le Patience Burn Rate est la probabilité moyenne qu'un document consomme de la patience: Patience Burn Rate = AVG(P<sub>burn</sub>).

P<sub>extract</sub> et P<sub>burn</sub> ne se réduisent pas à compter les lignes avec ou sans information identifiable. Un intrus peut en effet découvrir plusieurs identités potentielles dans un seul document, et chacune peut exiger une tentative de vérification indépendante. Comme pour la patience au niveau du jeu de données, nous supposons une patience au niveau du document, notée k. C'est le nombre d'échecs de vérification que l'intrus tolère *dans un document* avant de passer au *suivant*.

P<sub>extract</sub> est alors la probabilité qu'un document livre une identité réelle avant k échecs. P<sub>burn</sub> est la probabilité que ***les k*** tentatives échouent pour un document donné. Avec:

- P<sub>attempt</sub> = la probabilité qu'un document déclenche au moins une tentative de l'intrus (au moins une instance reconnue comme PII réelle, à raison ou à tort).
- P<sub>yield</sub> = la probabilité qu'une tentative réussisse.

Ces deux formules modélisent les tentatives comme une *course de Bernoulli*. Chaque tentative est indépendante des autres et réussit avec une probabilité fixe P<sub>yield</sub>. Le document livre une identité si une tentative réussie survient avant k échecs. Il consomme de la patience si k échecs surviennent d'abord. Traiter les tentatives comme indépendantes est une approximation: l'intrus travaille en réalité sur un ensemble fini d'identifiants. Une tentative dépensée à vérifier un remplacement l'élimine du pool restant, ce qui peut rendre ce pool plus riche en vrais identifiants. L'approximation est exacte pour k = 1, où rien n'a encore été épuisé, et converge vers l'exactitude quand les documents contiennent plus d'identifiants.

Nous calculons P<sub>attempt</sub> et P<sub>yield</sub> en observant le taux réel d'informations identifiables réelles et le taux réel d'informations identifiables fausses dans le jeu de données après transformation. Nous faisons aussi une hypothèse sur la capacité de l'intrus à distinguer le réel du faux sans vérification coûteuse. Avec:

- n<sub>real</sub> = instances identifiables réelles que nous n'avons pas détectées ou remplacées.
- n<sub>synth</sub> = instances identifiables que nous avons remplacées avec succès par des identifiants synthétiques.
- A<sub>real</sub> = le taux auquel l'intrus identifie correctement une instance identifiable réelle comme réelle.
- A<sub>synth</sub> = le taux auquel l'intrus identifie correctement une instance identifiable fausse comme fausse (sans vérification coûteuse).

P<sub>yield</sub> comporte aussi une approximation. Le nombre d'identifiants de chaque type qui attirent l'attention de l'intrus dans un enregistrement est aléatoire, donc la part de tentatives réussies l'est aussi. La formule utilise les comptes attendus plutôt que les comptes réalisés. C'est une approximation « plug-in », qui converge aussi quand les comptes se stabilisent autour de leur moyenne.

Au final, la formule RIDR se calcule avec six variables: n<sub>real</sub>, n<sub>synth</sub>, A<sub>real</sub>, A<sub>synth</sub>, P et k. Les quatre dernières sont des hypothèses sur les capacités et le comportement de l'intrus. n<sub>real</sub> et n<sub>synth</sub> sont de vrais résultats, à mesurer sur les données elles-mêmes.

#### Évaluation par un juge

Pour estimer n<sub>real</sub> et n<sub>synth</sub>, nous échantillonnons les données transformées et évaluons leur identifiabilité avec un LLM juge. Ce juge est calibré sur un « golden dataset » annoté par des humains, pour déterminer la quantité d'information identifiable restante. L'échantillonnage permet d'utiliser la méthode la plus gourmande en calcul, généralement le LLM de pointe le plus puissant, pour reproduire l'évaluation d'un humain très bien informé. La calibration corrige les biais connus par rapport à la vérité terrain humaine.

Nous indiquons au juge ce qui a déjà été remplacé, pour qu'il ne prenne pas des données synthétiques pour de vrais identifiants restants.

Le processus d'évaluation du juge nous fournit une estimation de n<sub>real</sub> et n<sub>synth</sub> à injecter dans la formule RIDR.

#### Sensibilité du RIDR et seuils

Nous fixons un seuil de RIDR à vérifier après la transformation pour considérer les données comme anonymes. En général, nous utilisons RIDR **≤ 1 %**, point à partir duquel une attaque réussie sur les données devient impraticable.

En pratique, ce seuil garantit que notre taux de *recall* (notre réussite à détecter et remédier aux vraies instances identifiables) sur les étapes 2 à 4 est suffisamment élevé. Un recall élevé entraîne nécessairement un n<sub>real</sub> faible et un n<sub>synth</sub> élevé, donc un RIDR bas.

Le recall requis pour atteindre 1 % dépend de la prévalence initiale de l'information identifiable. À faible prévalence, elle est assez rare pour qu'un recall moins élevé suffise. À forte prévalence, il faut un recall bien plus élevé.

Le tableau de l'original illustre que 1 % est en général un seuil très exigeant, nécessitant souvent plus de 95 % de recall à forte prévalence. Quelques valeurs, avec P = 20 %, k = 1, A<sub>real</sub> = 75 %, A<sub>synth</sub> = 75 % et environ 3 instances identifiables par enregistrement en contenant au moins une (loi de Poisson):

| Part identifiable \ recall | 90 % | 95 % | 99 % | 99,9 % | Recall requis pour le seuil |
|---|---|---|---|---|---|
| 10 % | 1,3133 % | 0,6801 % | 0,1401 % | 0,0141 % | 92,52 % |
| 20 % | 2,6265 % | 1,3602 % | 0,2802 % | 0,0282 % | 96,36 % |
| 30 % | 3,9398 % | 2,0403 % | 0,4203 % | 0,0423 % | 97,60 % |
| 50 % | 6,6667 % | 3,1579 % | 0,6061 % | 0,0601 % | 98,36 % |

Le recall requis reste élevé quelle que soit la configuration des paramètres du modèle d'intrus. Réduire la tolérance de patience, par exemple, n'abaisse pas significativement ce recall.

La formule RIDR et le seuil de 1 % constituent une mesure prudente du risque résiduel, à plusieurs égards:

1. Ils supposent que l'intrus repère les données synthétiques avec 75 % de précision (A<sub>synth</sub>) avant vérification. Nous pensons que cela surestime probablement ses capacités, notamment pour les noms.
2. Ils supposent un recall parfait de l'intrus pour détecter toutes les PII restantes. En réalité, les PII qui subsistent après nos transformations sont les plus difficiles à détecter. Un intrus aura aussi probablement du mal à toutes les trouver sans moyens extrêmement coûteux.
3. Le RIDR traite les instances identifiables comme binaires et ignore la variation de taille de groupe. Beaucoup d'instances découvertes révéleront un groupe pouvant atteindre 100 candidats, qui exigerait encore vérification et coût supplémentaires, ce qui n'est pas pris en compte.
4. Le RIDR ne tient pas compte de l'opportunité de nuire réellement. Beaucoup d'instances d'identifiabilité n'offrent aucune prise pour nuire à la personne identifiée. Par exemple, si un intrus découvre un vrai nom sans information supplémentaire ni contexte privé, il n'a rien à exploiter. Le risque résiduel réel, pondéré par le préjudice, est donc strictement inférieur à ce que mesure le RIDR.

Combinée à l'exigence de recall élevé du seuil de 1 %, la possibilité de ré-identification et d'exploitation dans un jeu de données qui atteint ce seuil est très faible.

### 6. Cloisonner (ring-fence) les données transformées

À ce stade, les remplacements effectués sont irréversibles pour le jeu de données résultant pris isolément. Toutes les métadonnées structurées ont été supprimées, ce qui rend impossible de remonter d'un enregistrement à son auteur ou à son groupe via des champs d'ID structurés. La correspondance entre identifiants non structurés d'origine et données de remplacement a été supprimée.

Cependant, l'anonymisation pourrait encore être défaite en consultant les données d'origine conservées dans nos systèmes, séparément des données anonymes.

Cela pose deux risques à traiter avant de considérer les données comme pleinement anonymes:

1. Le *processus* appliqué aux données anonymes pourrait être contaminé par les données d'origine.
2. Les *personnes* ayant accès aux données anonymes pourraient retrouver les originaux.

Nous prévenons ces scénarios par une combinaison de contrôles techniques et de politiques.

Par exemple, quand nous utilisons ce framework pour anonymiser des données d'entraînement, elles passent par une plateforme de conformité des données. Elle est conçue pour que seul le contenu respectant les mitigations prévues puisse passer. Si nous décidons d'anonymiser des données d'entraînement, elles n'y sont admises qu'après certification qu'elles atteignent le seuil RIDR. Les données qui ne l'atteignent pas ne sont pas considérées comme conformes par défaut et ne peuvent pas entrer dans le pool d'entraînement. Nous exécutons aussi des vérifications ciblées de lignage de tables avant l'ingestion dans cette plateforme. Elles cherchent les jointures qui tenteraient de reconnecter les données transformées aux enregistrements d'origine.

Nous veillons également à ce que les employés de Meta ne puissent pas accéder aux originaux pour « retrouver » de vraies identités.

Nos politiques sur les données des utilisateurs interdisent explicitement la ré-identification. L'accès à toutes les tables (enregistrements d'origine, tables temporaires ou intermédiaires, données anonymes résultantes) est régi par des permissions appliquées par le système. Il exige un objectif métier documenté et une approbation selon les règles d'accès applicables.

Ces contrôles s'ajoutent aux protections de sécurité déjà en place dans tout Meta, qui préviennent les accès non autorisés ou abus par des acteurs internes et externes malveillants.

## Naviguer entre les compromis de qualité des données

Même la meilleure technologie de détection et de suppression des PII dans les données non structurées n'est pas précise à 100 %. Chercher la perfection peut conduire à une surcorrection, c'est-à-dire remplacer des entités que nous ne voulions pas remplacer. La surcorrection peut nuire à l'utilité des données pour l'entraînement.

Toute forme d'anonymisation, y compris ce framework, implique donc des compromis entre l'étendue de la suppression des PII, l'impact sur la qualité des données d'entraînement et le coût de calcul. Nous gérons ces compromis en appliquant différents frameworks selon la probabilité de préjudice des données concernées. En pratique, nous appliquons soit le framework décrit ici, soit l'une de plusieurs variantes. Le tableau suivant compare deux variantes possibles: la suppression des identifiants directs et la génération de données synthétiques.

| | **Suppression des identifiants directs** | **Anonymisation (framework décrit ici)** | **Génération de données synthétiques** |
|---|---|---|---|
| **Pour quelles données** | Données *moins* sensibles pour la vie privée, par exemple des données de nos plateformes dont les utilisateurs s'attendent à ce qu'elles servent à l'entraînement des modèles de Meta, mais qui peuvent contenir des PII que nos modèles ne doivent pas apprendre. | Données *plus* sensibles, par exemple des données qui ne peuvent pas être utilisées sous leur forme d'origine et exigent une transformation complète pour convenir à l'entraînement. | Données *les plus* sensibles, pour lesquelles Meta ne peut pas et n'accède pas au contenu d'origine. |
| **Suppression des données structurées** | ✓ | ✓ | N/A: le contenu d'origine n'est pas utilisé. Nous complétons plutôt nos processus d'entraînement et d'évaluation avec des données synthétiques. |
| **Remplacement des identifiants directs** | ✓ | ✓ | |
| **Évaluation du risque d'identifiabilité** | ✓ | ✓ | |
| **Remplacement des identifiants indirects** | | ✓ | |
| **Mesure du RIDR** | | ✓ | |
| **Impact sur la qualité des données d'entraînement** | Faible: supprimer ou remplacer des identifiants directs de personnes non publiques entraîne rarement une perte de qualité. Les identifiants numériques sont structurellement faciles à remplacer. | Moyen: davantage de remplacements, plus difficiles à rendre cohérents sur le plan contextuel et grammatical. On observe typiquement une régression de qualité quand l'anonymisation est appliquée. | Élevé: les jeux de données ne ressemblent qu'approximativement aux originaux, avec de forts décalages de distribution. |
| **Coût de calcul de la transformation** | Moyen | Élevé | Très élevé |

L'article montre aussi un exemple de sortie de chacune de ces techniques appliquées aux mêmes données.

## La suite

L'anonymisation des données non structurées reste un problème difficile pour l'industrie. Elle exige des couches de transformation, de mesure et de garde-fous. Aucun framework n'est parfait, mais nous avons travaillé dur pour construire quelque chose d'efficace pour supprimer les PII, au point que la possibilité de ré-identification, par un intrus externe ou par une tentative interne d'inverser le processus, est très faible.

Ce framework est conçu pour évoluer. À mesure que les capacités des modèles progressent, nos techniques de mitigation et les méthodes d'un intrus motivé s'amélioreront. Nous ferons évoluer en continu ces techniques, y compris la mesure du RIDR, la modélisation des comportements d'attaque et le niveau du seuil RIDR, pour maintenir un standard élevé chaque fois que nous anonymisons.

Nous comptons aussi appliquer ce framework aux données non structurées non textuelles (images, audio, vidéo), et partagerons plus d'informations à mesure que nos techniques mûriront.

## Remerciements

Les auteurs remercient l'équipe d'anonymisation pour son travail de ces dernières années, les partenaires qui ont donné des retours approfondis sur cet article, ainsi que les responsables de Meta qui soutiennent la mission de l'équipe (liste nominative dans l'article original).

## Pourquoi ça compte
Meta détaille un cadre rare, mesurable et quantifié pour anonymiser du texte libre avant l'entraînement de modèles. Il apporte une métrique (RIDR) et un seuil (≤ 1 %) que d'autres acteurs pourraient reprendre. Pour une veille tech, c'est une référence concrète sur la conformité vie privée des données d'entraînement de l'IA, un sujet réglementaire et technique de plus en plus central.
