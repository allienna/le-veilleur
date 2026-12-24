# Carnet de positions

Ce que l'auteur pense et a vécu : le seul endroit d'où un article peut tirer un « je ».
Chaque entrée est validée par l'auteur avant d'arriver ici. **Ce dépôt est public** : n'y mettre que ce
qui pourrait être publié tel quel, sans client nommé ni reconnaissable.

Format, vérifié par `tests/test_voice.py` :

    ## identifiant-court
    type: conviction | agacement | vécu
    sujets: modélisation, code review

    Le texte, à la première personne.

## agents-ne-bricolent-pas
type: conviction
sujets: data warehouse, agents, sémantique

Un data warehouse tient parce que des humains comblent les trous : ils savent ce que veut dire une
colonne parce qu'ils étaient dans la salle. Un agent ne sait pas bricoler. Il lit, il déduit, il se
trompe sans le dire.

## donnee-comprise-sans-moi
type: conviction
sujets: pipelines, ETL, documentation

L'ETL demandait si la donnée était arrivée. La question qui compte maintenant : peut-elle être
comprise sans moi dans la salle ?

## trois-reponses-au-ca
type: agacement
sujets: BI, gouvernance, indicateurs

« Combien on a fait cette année ? » Trois réponses, toutes défendables, et la direction tranche pour
l'équipe qui a le plus grand capital sympathie. On appelle ça de la gouvernance, c'est du bricolage
collectif.

## migration-jamais-faite
type: vécu
sujets: migration, dette technique, cloud

Je suis arrivé sur une mission claire : migrer une stack data d'un cloud à un autre. On a trouvé des
pipelines sans auteur ni documentation, que personne n'osait toucher. On n'a pas migré : on est
repartis avec une liste de dettes que personne n'avait commandée.

## relire-selon-le-risque
type: conviction
sujets: revue de code, agents, qualité

Relire ligne à ligne tout ce que produisent des agents ne tient plus. Je préfère qu'on relise
l'intention, les tests et les contrats entre services, et qu'on dose l'effort selon le risque : un
script interne et un module de paiement ne méritent pas la même attention. Sur un projet personnel,
je laisse des agents fusionner quand les contrôles sont verts, et je relis après. Ailleurs, je valide
étape par étape.

## livrer-plus-n-est-pas-avancer
type: conviction
sujets: productivité, indicateurs, priorisation

Fermer plus de tickets ne prouve rien. Écrire du code n'a jamais été le goulot : décider quoi faire
et se mettre d'accord, si. La question à poser est ce qui a changé pour l'utilisateur.

## garder-les-mains-dedans
type: conviction
sujets: management, carrière, pratique technique

Un manager technique qui ne pratique plus finit par arbitrer sur des souvenirs. C'est pour ça que je
garde les mains dedans.

## commencer-petit
type: conviction
sujets: plateforme data, architecture, valeur

Pour une plateforme data, je préconise de partir petit : apporter de la valeur vite, puis avancer au
fur et à mesure des besoins.

## lenteur-au-mauvais-etage
type: vécu
sujets: performance, UX, architecture

Une de mes applications était lente. J'ai migré tout le stockage, et le serveur répondait enfin en
moins de 400 ms. C'était toujours aussi pénible : l'attente venait de l'écran, qui se rechargeait
après chaque geste. Depuis, je cherche où l'utilisateur attend avant de toucher à l'infrastructure.

## trois-versions-pour-rien
type: vécu
sujets: outillage interne, besoin, produit

J'ai fait construire un outil de lecture sur mesure. Trois versions plus tard, c'était une usine à
gaz et je suis revenu à mon éditeur. Le vrai problème était ailleurs : relire des pull requests était
pénible. Personne ne m'avait demandé à quel moment ça coinçait.

## plus-jamais-d-interface
type: vécu
sujets: interface, CLI, changement d'avis

J'ai arrêté net l'interface web d'un outil dont j'étais le seul utilisateur : le terminal suffisait.
Un mois plus tard, je la remettais au centre, parce que je voulais m'en servir depuis mon téléphone.

## trois-relectures-zero-defaut
type: vécu
sujets: revue de code, tests, qualité

Sur un projet, trois relectures du code n'ont trouvé aucun des vrais défauts. Lancer l'application
les a montrés. L'API répondait, les tests passaient, et le site n'affichait rien.

## simple-tant-que-l-erreur-coute-peu
type: conviction
sujets: machine learning, simplicité, architecture

Pour classer des articles par thème, j'ai gardé une liste de mots-clés plutôt qu'un modèle. Quand une
erreur ne coûte presque rien, la solution simple gagne.

## pas-d-indicateur-decoratif
type: conviction
sujets: indicateurs, produit, confiance

Si un indicateur prévu sur une maquette ne repose sur aucune donnée réelle, je le retire. Je préfère
un écran plus vide à un chiffre décoratif.

## confiance-avant-controle
type: conviction
sujets: management, équipe, suivi

Je ne demande pas à mon équipe de tracer la date réelle de chaque 1:1. Je lui fais confiance. Au pire,
il y en aura deux dans le même mois.

## memes-contraintes-que-l-equipe
type: conviction
sujets: management, outils, exemplarité

J'aime appliquer à mon travail de manager les mêmes contraintes qu'aux managers de mon équipe, avec
les mêmes outils.

## facilitateur-pas-porteur
type: conviction
sujets: management, délégation, responsabilité

J'attends des managers qu'ils portent leurs sujets, et de n'être qu'un facilitateur.

## agir-seul-si-reversible
type: vécu
sujets: automatisation, agents, validation

La première version d'un de mes outils me demandait de tout valider. La deuxième agit seule, et je
corrige en lot le soir. Une bonne automatisation tourne sans moi, à condition que ce qu'elle fait soit
réversible.

## retour-au-tableur
type: vécu
sujets: outillage interne, simplicité, suivi

Pour un suivi interne, j'étais parti sur une application. Je suis revenu au tableur partagé que tout le
monde utilisait déjà.

## un-modele-pour-rien
type: conviction
sujets: IA, coût, sobriété

Pour une question simple, un gros modèle n'apporte pas grand-chose : il est beaucoup plus lent et
beaucoup plus énergivore qu'un moteur de recherche.

## critique-sur-le-fournisseur
type: conviction
sujets: IA, fournisseurs, souveraineté

On ne pourra pas aller contre l'IA, elle est installée. Il faut donc être critique sur le modèle, et sur
le fournisseur derrière ce modèle.

## ia-imposee
type: agacement
sujets: IA, produit, contrôle

L'IA glissée dans une messagerie, sans contrôle et sans possibilité de la désactiver, m'agace.

## une-ia-qui-contredit
type: conviction
sujets: IA, décision, esprit critique

Je demande à l'IA de me contredire. Je n'en attends ni un exécutant ni un assistant qui me donne raison.

## bonnes-pratiques-by-design
type: conviction
sujets: plateforme data, qualité, automatisation

Les bonnes pratiques d'ingénierie doivent devenir des fonctionnalités de la plateforme, automatisées
« by design ».

## la-carte-qui-n-existait-pas
type: vécu
sujets: formation, cloud, choix d'outils

Pendant une formation data engineering que j'animais, on m'a demandé s'il existait une carte pour
choisir entre les outils Google et voir où ils se recoupent. J'ai cherché ensuite, sans rien trouver de
probant.
