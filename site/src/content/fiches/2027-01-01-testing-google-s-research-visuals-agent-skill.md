---
title: "Testing Google's research-visuals agent skill"
date: 2027-01-01
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fflaviocopes.com%2Fresearch-visuals%3Futm_source=tldrai/1/010001a2cc777b4d-4c507a96-9e28-4a5a-aec9-cdc7b64bfb1f-000000/Ycv843N9YyBR7yywOwvbBHcyDwR264Z45NqF3_-sd_A=452"
canonical_url: "https://flaviocopes.com/research-visuals/"
authors: ["Flavio Copes"]
keywords: ["agent skills", "visualisation de données", "génération d'images", "SVG", "Nano Banana", "Google DeepMind"]
theme: "IA"
tone: "tutorial"
used_in: ["2027-01-01"]
---

## Résumé
Flavio Copes teste `research-visuals`, une petite compétence d'agent (un dossier d'instructions et de scripts) publiée en open source par Google DeepMind pour produire des visuels de rapport plus fiables et plus sobres. Son principe est de choisir le mode de rendu selon le type de visuel : tableaux en texte, données chiffrées en HTML et SVG, schémas matériels et cartes avec le modèle d'image Nano Banana 3. Google annonce 97,5 % de préférence en évaluation à l'aveugle sur 40 sujets. Trois essais sur les câbles sous-marins donnent des résultats jugés satisfaisants, avec quelques accrocs sur macOS.

## Points clés
- La compétence tient en trois fichiers : un `SKILL.md` de 30 lignes, une référence sur l'API d'image et un script Python de 161 lignes sans dépendance.
- Chaque visuel part vers le rendu adapté à son risque d'erreur ; le HTML/SVG sert aussi de repli sans clé `GEMINI_API_KEY`.
- Les règles de style imposent un fond blanc et une seule couleur d'accent, et bannissent cartes, ombres et dégradés.
- Les deux images générées en 2K ont demandé 39 et 60 secondes.
- Sur macOS, la commande Chrome prévue ne convient pas et la capture d'écran ne rend pas la main.
- Les sorties sont des PNG statiques sur fond blanc, peu adaptés au mode sombre ou aux données changeantes.

## Analyse approfondie

### Confier au modèle d'image seulement ce que le code dessine mal
L'intérêt de `research-visuals` tient moins à la génération d'images qu'aux cas où elle s'en prive. La compétence pose pour chaque visuel une question implicite : qu'est-ce qui peut mal tourner ? Un tableau transformé en image devient flou, il reste donc en Markdown ou en HTML. Un graphique demandé à un modèle d'image risque des barres approximatives et des chiffres inventés. Il est donc écrit en HTML avec du SVG (un format où chaque forme est décrite par ses coordonnées), puis photographié par Chrome sans interface, en doublant la résolution, de 960×640 à 1920×1280.

Le cas hybride est le plus instructif. Pour l'écorché d'un câble à fibre optique, le modèle génère uniquement l'objet, sans aucun texte, sur fond transparent. Les cinq légendes et leurs traits de repère sont ensuite posés en HTML et SVG par-dessus. L'orthographe des termes techniques ne dépend plus du générateur, et une retouche ne coûte plus une nouvelle image. Lors du premier rendu, deux descriptions se touchaient presque : cinq secondes dans la feuille de style ont suffi, sans perdre l'angle de vue obtenu en 60 secondes.

La troisième voie, la génération directe, est réservée aux cartes et aux sujets naturels, pénibles à tracer en SVG. La carte transatlantique obtenue en 39 secondes, avec cinq routes et cinq villes, est jugée juste et lisible.

S'y ajoutent des règles soustractives : encre sombre, filets gris, un seul accent, aucune décoration, et aucun visuel quand le texte suffit. Les rapports très visuels sont plafonnés à deux à quatre familles de visuels distinctes. Cette cohérence explique que trois images produites par trois procédés paraissent issues de la même publication.

### Des barres fidèles à des chiffres que rien ne vérifie
Flavio Copes conclut que le graphique SVG ne contient aucun chiffre halluciné. La garantie est en réalité plus étroite : le code assure que le dessin correspond aux valeurs écrites, pas que ces valeurs sont vraies. Si l'agent inscrit un mauvais débit dans le fichier, la barre le représentera avec une parfaite précision. L'article ne dit pas d'où viennent les 65 ms de la fibre, les 600 ms du satellite géostationnaire ou les 400 Tbps du câble Amitié.

L'exemple choisi montre aussi qu'un graphique propre peut comparer des objets inégaux. Le panneau de capacité oppose un câble entier à des systèmes satellitaires, dont « Starlink V2 Mini » à 0,1 Tbps. Ce nom désigne un modèle de satellite, pas la constellation : la lecture qui s'en dégage risque donc d'exagérer l'écart entre les deux technologies. L'échelle logarithmique demande en outre de lire les valeurs, car la longueur des barres n'y est pas proportionnelle aux quantités.

La même réserve vaut pour les deux autres essais. Des légendes nettes en HTML ne garantissent pas que l'écorché généré montre les bonnes couches dans le bon ordre. Quant à la carte, le tracé des routes est laissé au modèle d'image, et l'article affirme son exactitude géographique sans décrire de contrôle. La relecture doit donc porter sur le fond, et pas seulement sur les chevauchements et les pointeurs mal placés que l'article signale.

### Une préférence élevée, une portabilité fragile
Le chiffre de 97,5 % vient de Google, éditeur de la compétence, et n'est que relayé. L'article ne précise ni le point de comparaison, ni les juges, ni les critères. Une préférence à l'aveugle peut récompenser une présentation plus soignée sans rien dire de l'exactitude. L'essai personnel a une autre portée : un sujet, un visuel par voie, aucune comparaison avec un agent privé de la compétence. Il montre que la chaîne fonctionne, pas de combien elle améliore les rapports. Flavio Copes précise d'ailleurs ne pas l'avoir encore intégrée à sa propre chaîne de publication.

Le retour le plus solide concerne les accrocs. `SKILL.md` code en dur le nom Linux de Chrome, et sur macOS le PNG s'écrit en 1,5 seconde environ, puis le processus reste bloqué. Le contournement est un script Node qui surveille le fichier et tue Chrome dès qu'il n'est plus vide ; ce critère pourrait en principe interrompre une écriture encore incomplète. Ce genre de décalage n'est pas forcément anodin : le 3 juillet 2026, [250 évaluations menées chez Wix](https://allienne.fr/le-veilleur/fiches/2026-07-03-we-ran-250-ai-agent-evals-skills-vs-docs/) montraient qu'une erreur modeste dans un skill pouvait effacer son avantage, avec jusqu'à 94 % de tokens en plus. Une équipe sur Mac a donc intérêt à corriger la commande avant de laisser un agent l'exécuter seul.

Restent le délai, deux à trois minutes d'appels pour trois images sans compter les reprises, et le format. Des PNG à fond blanc conviennent à un rapport ou à un PDF, mal à un site avec thème sombre ou à des chiffres actualisés chaque semaine. Le coût des appels à l'API n'est pas abordé. L'idée la plus transposable ne dépend pourtant pas de Gemini : garder en texte et en code tout ce qui doit être exact et modifiable, et réserver l'image générée à l'illustration. La compétence applique d'elle-même cette logique quand la clé d'API manque, en se repliant sur le HTML/SVG.

## Pourquoi ça compte
Ce cas montre comment quelques lignes d'instructions peuvent encadrer les sorties visuelles d'un agent en répartissant le travail entre code et modèle d'image. Il rappelle aussi qu'un rendu propre ne dispense pas de vérifier les données et les comparaisons qu'il met en scène.
