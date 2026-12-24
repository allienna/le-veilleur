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
