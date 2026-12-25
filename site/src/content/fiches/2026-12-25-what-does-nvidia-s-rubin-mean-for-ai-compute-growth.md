---
title: "What does Nvidia's Rubin mean for AI compute growth?"
date: 2026-12-25
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fepoch.ai%2Flatest%2Fnvidia-rubin-ai-compute-buildout%3Futm_source=tldrai/1/010001a2a8896d05-ddea4fa2-553f-49c5-8393-186f4e282220-000000/R2PhalEJsInkmRm3PsZPtxjvrZE1YD_BJWKtfmIqfMw=452"
canonical_url: "https://epoch.ai/latest/nvidia-rubin-ai-compute-buildout"
authors: ["Epoch AI"]
keywords: ["Nvidia Rubin", "puces d'IA", "capacité de calcul", "performance par dollar", "efficacité énergétique", "benchmarks d'inférence"]
theme: "IA"
tone: "research"
used_in: ["2026-12-25"]
---

## Résumé
Epoch AI estime que Nvidia a vendu environ 200 000 GPU Rubin au trimestre fiscal clos le 25 octobre 2026, soit près de 1,8 million d'équivalents H100 (H100e) sur un total d'environ 5,7 millions de H100e livrés. Sur le papier, en FP8, un Rubin vaut 3,5 GB300 et 8,8 H100, mais son avantage est plus modeste en mémoire, en bande passante et dans certains benchmarks réels. Selon que cette promesse se concrétise ou non, les livraisons de calcul de Nvidia pourraient croître d'environ 3,5× ou seulement 2× sur l'année à venir.

## Points clés
- Rubin a généré près de 20 milliards de dollars de revenus au niveau système, soit moins de 20 % des revenus data center de Nvidia, et ses volumes devraient au moins quintupler dans les prochains trimestres.
- D'après les spécifications FP8, Rubin double à peu près le rapport performance/prix et l'efficacité énergétique de Blackwell, dans la lignée des générations précédentes.
- Les gains en mémoire sont plus limités : même capacité de 288 Go que le GB300, et 2,4× sa bande passante.
- En pratique, les résultats varient : de 1,4× à 2× le GB300 en entraînement (MLPerf), de 2,2× à 4,8× en inférence agentique (InferenceX, DeepSeek-V4 Pro à 75-100 tokens par seconde et par utilisateur).
- L'Inference Performance Index d'Epoch ne donne à Rubin qu'environ 20 % de performance en plus par dollar par rapport au GB300.

## Analyse approfondie
**Que signifie le Rubin de Nvidia pour la croissance du calcul dédié à l'IA ?**

Nvidia a commencé à vendre en août sa dernière génération de puces d'IA phares, le GPU Rubin.<sup>1</sup>
Rubin succède aux générations Blackwell et Hopper de Nvidia, lancées respectivement fin 2024 et en 2022.<sup>2</sup>
La nouvelle puce pourrait accélérer la croissance de la capacité de calcul pour l'IA, mais l'ampleur de cette hausse dépend de la part de sa performance théorique qui se traduira par des gains concrets.

Les puces d'IA se sont rapidement améliorées au fil du temps, doublant à peu près leur rentabilité et leur efficacité énergétique tous les deux ans, à mesure que les fabricants lancent de nouvelles générations.<sup>3</sup>
Nvidia est le premier vendeur mondial de puces d'IA, avec une part majoritaire des revenus du marché mondial et de la puissance de calcul totale.
Chaque nouvelle génération de Nvidia constitue donc un jalon pour l'industrie de l'IA, avec des répercussions en aval sur sa capacité à entraîner et à faire fonctionner les modèles d'IA de prochaine génération.

Évalués selon notre métrique par défaut de puissance de calcul (performance théorique en 8 bits), les gains de performance et d'efficacité de Rubin égalent ceux des générations précédentes de Nvidia et prolongent les tendances de croissance historiques. En opérations en virgule flottante FP8, un Rubin équivaut à 3,5 GB300 et à 8,8 GPU H100. Le premier trimestre de montée en cadence de Rubin a déjà nettement augmenté la capacité de calcul livrée par Nvidia chaque trimestre, en équivalents H100 (H100e) FP8, et Rubin devrait entraîner une forte croissance (par exemple, plus de 3×) de cette métrique au cours de l'année à venir.

Cependant, l'avantage de Rubin sur les puces précédentes est plus grand en performance de calcul brute qu'en mémoire et en bande passante. Notre Inference Performance Index, qui prend en compte à la fois le calcul et la mémoire, suggère un avantage plus modeste de Rubin sur Blackwell (environ 20 % de performance en plus par dollar). Jusqu'ici, Rubin reste en deçà de ses spécifications théoriques par rapport à Blackwell dans au moins certains résultats de benchmarks en conditions réelles, et il reste à voir s'il sera à la hauteur de ses spécifications à mesure que la plateforme gagnera en maturité. S'il n'y parvient pas, la croissance des livraisons de calcul pourrait en réalité être plus proche de 2×, comme l'année précédente.

Dans cette mise à jour, nous expliquons comment nous estimons le nombre de GPU Rubin vendus à ce jour par Nvidia, comparons leur performance à celle des générations précédentes et examinons les implications pour la croissance de la capacité de calcul pour l'IA.

### Estimation des ventes de Rubin

*Pour trouver davantage de données et d'informations méthodologiques, consultez notre **AI Chip Sales explorer**.
La section méthodologique consacrée à Rubin se trouve **ici**.*

Nous estimons que Nvidia a vendu environ 200 000 GPU Rubin (médiane : 210 000 ; IC : 170 000 à 240 000) au cours de son trimestre fiscal clos le 25 octobre 2026.<sup>4</sup>
Mesurés en puissance de calcul en opérations en virgule flottante 8 bits (FP8), 200 000 Rubin équivalent à près de 1,8 million de GPU Hopper H100 (H100e en abrégé), les GPU phares de Nvidia en 2022-2023.
Au total, nous pensons que Nvidia a livré environ 5,7 millions de H100e au dernier trimestre, soit une hausse de près de 40 % par rapport au trimestre précédent.

Nvidia vend principalement à des intermédiaires, et non directement à l'entreprise d'IA ou de cloud qui déploiera ses produits.
Le nombre de Rubin entre les mains des propriétaires finaux au 25 octobre était donc nettement inférieur aux 200 000 vendus pendant le trimestre.<sup>5</sup>

Comme Nvidia n'a pas divulgué le nombre de GPU Rubin vendus, nous estimons le nombre d'unités à partir des revenus publiés par l'entreprise et d'estimations du prix de Rubin.

Nvidia a indiqué que la plateforme Vera Rubin représentait près de 20 milliards de dollars de revenus au cours de son dernier trimestre fiscal.<sup>6</sup><sup>,</sup><sup>7</sup>
Ces 20 milliards correspondent à des revenus au niveau système ; on ne peut donc pas estimer le nombre d'unités en divisant simplement 20 milliards de dollars par le prix de la puce.
Pour estimer le nombre réel de puces, nous partons de l'hypothèse que 20 % des revenus de Rubin proviennent du réseau, d'après la répartition des revenus de l'ensemble du segment data center de Nvidia.
Il reste donc 16 milliards de dollars de revenus Rubin hors réseau, ou revenus « compute » dans le jargon de Nvidia.

La plupart des GPU Rubin sont probablement livrés dans des racks NVL72 comptant 72 GPU chacun.<sup>8</sup>
Les analystes estiment que les racks Rubin NVL72 coûtent aux clients environ 7,5 à 7,8 millions de dollars, soit plus de 100 000 dollars par GPU (ce qui surestime toutefois les coûts pour la plupart des acheteurs), tandis que le GPU lui-même coûte 55 000 dollars.
Après prise en compte des coûts de réseau, d'éventuelles remises pour les gros acheteurs (c'est-à-dire la plupart des clients de Nvidia en volume) et des composants qui ne sont peut-être pas vendus par Nvidia, nous pensons que cela se traduit par environ 75 000 dollars de revenus compute pour Nvidia par GPU Rubin (probablement entre 65 000 et 86 500 dollars).<sup>9</sup>

En divisant les 16 milliards de dollars de revenus compute liés à Rubin par 75 000 dollars, on obtient 210 000 GPU Rubin livrés.

L'ampleur de la capacité de calcul Rubin vendue au dernier trimestre, proche de deux millions de H100e, est remarquable étant donné que Rubin n'en est encore qu'au début de sa montée en cadence : la plateforme Vera Rubin représentait 20 milliards de dollars de revenus, soit moins de 20 % des revenus data center totaux de l'entreprise. Les volumes de vente de Rubin devraient être multipliés par au moins cinq dans les prochains trimestres, à mesure que Rubin remplace Blackwell comme plateforme principale de Nvidia et que les revenus globaux de Nvidia continuent de croître. Cela signifie que Nvidia pourrait bientôt livrer plus de 10 millions de H100e par trimestre.

### Comment Rubin se compare-t-il aux autres puces d'IA de Nvidia ?

Rubin représente une avancée importante par rapport aux puces précédentes de Nvidia ; sur plusieurs métriques clés, sa performance équivaut à celle de plusieurs GPU Blackwell. Mais au bout du compte, la mesure essentielle n'est pas la capacité de chaque puce prise individuellement, mais sa performance rapportée à son coût et à sa consommation électrique.

Pour comparer Rubin aux anciennes puces Nvidia, nous examinons deux questions :

- Combien de GPU Blackwell ou Hopper faudrait-il pour égaler les capacités de Rubin sur les principales métriques de calcul et de mémoire ?
- Combien de calcul et de mémoire en plus Rubin fournit-il par dollar ou par watt par rapport à ces anciennes puces ?

#### Calcul

D'après ses spécifications, un GPU Rubin peut effectuer beaucoup plus de calculs par seconde que les puces Nvidia précédentes.
Cependant, le nombre maximal d'opérations par seconde de la puce dépend du *format numérique* utilisé, qui détermine avec quelle précision le GPU représente les nombres pendant les calculs.
Les formats utilisant moins de bits permettent généralement des calculs plus rapides, mais avec une précision moindre.
En précision FP8, peut-être aujourd'hui le format numérique le plus répandu pour l'entraînement des modèles d'IA de pointe,<sup>10</sup> Rubin affiche une spécification de crête allant jusqu'à 17,5 pétaFLOP par seconde, soit 3,5× celle du Blackwell GB300 et environ 8,8× celle du H100.<sup>11</sup>
Dans notre estimation ci-dessus, nous utilisons les spécifications FP8 pour normaliser chaque Rubin à 8,8 équivalents H100.

L'avantage de Rubin se réduit toutefois dans d'autres formats numériques : il surpasse le GB300 de 2,3× en précision 4 bits (FP4), courante en inférence et de plus en plus viable pour l'entraînement, et de seulement 1,6× en précision 16 bits.<sup>12</sup>

Une façon de synthétiser la performance sur l'ensemble des formats numériques est la total processing performance (TPP), la mesure utilisée dans les contrôles à l'exportation américains.
La TPP multiplie les opérations par seconde d'une puce par la précision en bits du format numérique, puis retient la valeur la plus élevée tous formats confondus.
Selon cette mesure, Rubin a sur le GB300 un avantage de 2,3×, plus faible que ne le suggèrent les opérations brutes par seconde, mais il fournit tout de même l'équivalent de 8,8 H100.<sup>13</sup>

#### Mémoire et bande passante

Les opérations par seconde constituent une métrique importante, car la fonction première d'une puce est d'effectuer des calculs.
Mais la mémoire et la bande passante des puces d'IA sont elles aussi cruciales pour stocker et déplacer les données, notamment les paramètres des modèles.<sup>14</sup>
En pratique, de nombreuses charges de travail d'IA sont *memory-bound* (limitées par la mémoire) plutôt que compute-bound (limitées par le calcul) : leur performance est davantage bridée par la vitesse d'accès aux données que par la vitesse à laquelle la puce pourrait effectuer les calculs.

L'avantage de Rubin en mémoire est plus modeste. Il dispose des mêmes 288 Go de mémoire à large bande passante (high-bandwidth memory) que le GB300, et de 3,6× la capacité mémoire du H100. En revanche, Rubin offre 2,4× la bande passante mémoire du GB300, et près de 6× celle du H100.

#### Efficacité et rapport performance/prix

Compte tenu des comparaisons ci-dessus, comment la transition vers Rubin affecte-t-elle le rapport performance/prix et l'efficacité énergétique ?
Pour ces comparaisons, nous utilisons le coût et la consommation électrique des systèmes courants à l'échelle du rack pour chaque puce, plutôt que de considérer les GPU individuellement, car cela reflète mieux le coût global de déploiement de ces puces.<sup>15</sup>

En matière de performance de calcul par dollar, le Rubin NVL72 est environ 1,7× à 1,9× plus rentable que les Blackwell GB200 et GB300 respectivement.<sup>16</sup>

De plus, les Rubin sont plus de deux fois plus efficaces sur le plan énergétique que les GB300 en calcul FP8 par watt.

Sur la base des spécifications FP8, Rubin semble à peu près doubler le rapport performance/prix et l'efficacité énergétique de Blackwell. Cela concorde avec les progrès observés d'une génération Nvidia à l'autre, ce qui suggère que l'amélioration des performances des puces d'IA ne ralentit pas.

Toutefois, comme les gains de Rubin en capacité mémoire et en bande passante sont plus faibles que ses gains en calcul, son rapport performance/prix et son efficacité énergétique paraissent moins impressionnants face aux anciennes puces Nvidia sur ces critères. Sa capacité par dollar et par watt est inférieure, et son avantage en bande passante est plus modeste que son avantage en calcul.

### Que vaut réellement Rubin en pratique ?

Selon notre métrique par défaut de puissance de calcul (performance théorique en 8 bits), un Rubin équivaut à 3,5 GB300 et à 8,8 GPU H100. Mais ces ratios varient selon le format numérique et selon que l'on compare le calcul ou la mémoire. Un Rubin équivaut-il vraiment en pratique à autant d'anciens GPU ? Nous examinons ici des benchmarks en conditions réelles et des modèles plus élaborés de la performance de Rubin en entraînement et en inférence.

En entraînement, les propres runs du benchmark MLPerf de Nvidia ont montré que Rubin ne surpassait le GB300 que de 2× par GPU lors du pré-entraînement de DeepSeek-V3 en précision FP8.<sup>17</sup>
Sur d'autres modèles et types de charges de travail, l'avantage de Rubin sur le GB300 tombait jusqu'à 1,4×.<sup>18</sup>

Bien que ces résultats soient très inférieurs à l'avantage théorique de 3,5× de Rubin sur le GB300, les premiers benchmarks sous-estiment probablement sa performance à terme. La performance d'entraînement d'une nouvelle génération de puces tend à s'améliorer avec le temps, à mesure que sa pile logicielle mûrit. Par exemple, SemiAnalysis a constaté que la performance d'entraînement du H100 s'était améliorée de 34 % à 57 % au cours de 2024. Le chiffre théorique de 3,5× est peut-être légèrement optimiste, mais il pourrait raisonnablement approcher l'avantage de Rubin une fois la plateforme mature.

Dans les benchmarks d'inférence agentique (InferenceX) de SemiAnalysis, Rubin surpasse largement le GB300, produisant de 2,2× à 4,8× plus de tokens par GPU lorsqu'il sert DeepSeek-V4 Pro à 75 à 100 tokens par seconde et par utilisateur, son avantage s'accroissant encore à des vitesses plus élevées.<sup>19</sup>

L'avantage de Rubin en débit sur Blackwell varie avec l'interactivité en tokens,<sup>20</sup> ce qui rend ces résultats plus difficiles à interpréter.
Le multiplicateur approprié dépend en partie de la valeur que les utilisateurs accordent à des tokens plus rapides.
Une unique vitesse de tokens « standard » par utilisateur n'est peut-être pas une base de comparaison équitable, puisque Blackwell et Rubin peuvent avoir des vitesses de service économiquement optimales différentes.<sup>21</sup>

Parallèlement, l'Inference Performance Index (IPI) d'Epoch, qui modélise la performance des puces d'IA en inférence agentique à partir des spécifications de FLOP/s et de mémoire, fait équivaloir un Rubin à environ 2,2 GB300, un avantage plus modeste que celui observé dans les résultats d'InferenceX.<sup>22</sup><sup>,</sup><sup>23</sup>
D'après les estimations de coût au niveau système ci-dessus, Rubin ne fournit qu'environ 20 % d'IPI en plus par dollar.<sup>24</sup>

Pris ensemble, ces résultats suggèrent qu'un Rubin vaut grosso modo plus de deux GB300 pour la plupart des usages pratiques, et qu'il est plausible, quoique un peu optimiste, de le faire équivaloir à 3,5 GB300. Les benchmarks d'entraînement ne montrent pour l'instant qu'une amélioration d'environ 2× par rapport au GB300, mais les résultats de Rubin devraient s'améliorer avec le temps. Notre modèle IPI montre une amélioration relativement modeste de 2,2× pour Rubin en inférence, mais InferenceX affiche généralement des gains plus importants. Même si Rubin finit par être moins performant en inférence qu'en entraînement, un avantage plus grand en entraînement contribuerait tout de même à sa valeur globale.

### Qu'est-ce que cela signifie pour les livraisons globales de Nvidia ?

La puissance de calcul *effective* attribuée à Rubin a des implications importantes pour la vitesse à laquelle les livraisons de calcul effectif de Nvidia croîtront au cours de l'année à venir.

Nous illustrons ci-dessous des scénarios de croissance possible des livraisons de calcul de Nvidia au trimestre fiscal clos en juillet 2027, par rapport au même trimestre un an plus tôt (quand Nvidia vendait principalement des GPU Blackwell).<sup>25</sup>

Les deux scénarios supposent que Nvidia augmente ses revenus de 75 % en 2027 (comme l'entreprise l'a récemment prévu) et que toutes ses ventes de puces d'IA portent sur le modèle Rubin actuel, et non sur la mise à niveau de milieu de cycle Rubin Ultra, dont les livraisons pourraient commencer en 2027.<sup>26</sup>
Dans le scénario pessimiste, un Rubin ne compte que pour 2 GB300 (5 H100e), au lieu des 3,5 GB300 (8,8 H100e) par défaut.<sup>27</sup>
Ce multiplicateur de 2× est choisi à titre illustratif et s'inspire des benchmarks et estimations plus pessimistes évoqués ci-dessus (par exemple, MLPerf en entraînement et l'IPI), mais il ne correspond à aucune métrique précise.

La croissance des revenus prévue par Nvidia compense presque exactement la hausse de prix de Rubin par rapport à Blackwell, ce qui implique que l'entreprise livrera un nombre similaire de puces d'IA. Le fait qu'un Rubin équivaille à 2 ou à 3,5 Blackwell détermine donc si les livraisons de calcul de Nvidia croîtront de 2× ou de 3,5× dans l'année à venir.

À titre de comparaison, nous avons modélisé une croissance d'environ 2,1× sur un an des livraisons de calcul 8 bits de Nvidia (et d'environ 2,2× des livraisons de calcul globales) au T2 2026. Avec la spécification FP8 nominale, Rubin apportera une forte accélération de la croissance des livraisons de calcul de Nvidia l'an prochain. Selon la comparaison plus pessimiste, la croissance resterait conforme à la tendance récente.

Étant donné la grande part de marché de Nvidia dans les puces d'IA, la croissance de ses livraisons de calcul est un indicateur utile de la croissance de la capacité de calcul totale dont dispose l'industrie de l'IA.<sup>28</sup>

### Notes

1. À tout le moins, Nvidia a commencé à vendre des Rubin à une échelle significative en août ou fin juillet, les « livraisons de production » de Rubin ayant débuté au troisième trimestre de son exercice fiscal 2027, lequel a commencé le 27 juillet 2026, selon son document réglementaire déposé le 26 août. Certains systèmes de validation ou de démonstration ont été livrés auparavant.
2. Nvidia appelle ces puces « GPU Rubin » sans leur attribuer de numéro de modèle précis, mais de nombreux tiers les nomment « R200 » ou « VR200 ».
3. Nvidia tend à lancer une grande génération de GPU d'IA tous les deux ans, avec une mise à niveau de milieu de cycle plus modeste entre les deux. Hopper a d'abord été lancé fin 2022 avec le H100, suivi du H200, livré avec 76 % de mémoire en plus que le H100 mais la même capacité en FLOP/s. Blackwell a été lancé avec le B200/GB200, suivi en 2025 du B300/GB300 de milieu de cycle, avec 50 % de mémoire en plus et une meilleure performance en 4 bits. La mise à niveau de milieu de cycle prévue pour Rubin s'appelle Rubin Ultra, mais ses spécifications restent à confirmer.
4. Nous utilisons les trimestres fiscaux de Nvidia tout au long de cet article afin d'examiner les tendances propres à Nvidia avec les données les plus récentes. Notre AI Chip Sales explorer affiche des trimestres civils plutôt que les trimestres fiscaux de Nvidia ; ce nombre de puces y est donc réparti entre les T3 et T4 civils 2026.
5. Notre estimation des ventes de puces repose sur les revenus de Nvidia ; Nvidia comptabilise un revenu lorsque ses produits sont physiquement livrés au client, et non lorsqu'elle reçoit le paiement. Toutefois, le « client » est l'acheteur direct, généralement un distributeur ou un intermédiaire tel qu'un assembleur de serveurs, qui vend ensuite les systèmes au propriétaire final, typiquement un hyperscaler ou une entreprise de cloud comme Microsoft. Certains systèmes Rubin ont cependant été livrés et mis en service avant octobre : CoreWeave avait des racks Rubin NVL72 en ligne pour ses clients dès septembre.
6. Pour clarifier la terminologie : Nvidia Vera Rubin (d'après l'astronome) désigne la plateforme technologique dans son ensemble, qui englobe les GPU Rubin, les CPU Vera, ainsi que les conceptions et composants au niveau serveur et système (notamment le serveur Vera Rubin NVL72).
7. Pour certaines combinaisons trimestre-puce, Nvidia est moins précise que cela, ce qui nécessite une part d'estimation.
8. Par exemple, Jensen Huang a prédit, lors de la conférence sur les résultats de Nvidia en août, que la « grande majorité des data centers du monde » reposeraient sur le Rubin NVL72.
9. Le revenu que Nvidia tire de chaque rack est un peu inférieur à ce que paient ses clients (par exemple les entreprises de cloud et d'IA), puisque le client achète le rack auprès d'un fabricant de serveurs qui prélève une petite marge, et que certains composants peuvent être achetés hors de Nvidia par le fabricant de serveurs ou par le client.
10. Thinking Machines a toutefois démontré un entraînement (partiel) en 4 bits.
11. Pour Blackwell et Rubin, ces spécifications par GPU sont obtenues en divisant la spécification NVL72 par les 72 GPU du rack.
12. Selon SemiAnalysis, Nvidia a délibérément privilégié la performance FP4 et FP8 plutôt que 16 bits avec Rubin, anticipant que l'essentiel de l'entraînement et de l'inférence migrerait vers ces formats plus petits (conformément à la tendance historique).
13. Le H100 peut effectuer 0,989 PFLOP/s en 16 bits ou 1,979 PFLOP/s en 8 bits, soit une TPP de 15,8 PFLOP/s × bits. Le GB300 peut effectuer 15 PFLOP/s en 4 bits, soit 60 PFLOP/s × bits. Ses chiffres en 8 bits et 16 bits donnent tous deux une TPP inférieure, de 40 PFLOP/s × bits. Le GB200, GPU moins avancé de la génération Blackwell, a une TPP de 40 PFLOP/s × bits dans les formats 4 bits, 8 bits et 16 bits ; Rubin a donc sur le GB200 en TPP le même avantage de 3,5× qu'il a en FLOP/s 8 bits sur le GB200 comme sur le GB300.
14. La capacité et la bande passante mémoire dépendent toutes deux de la mémoire à large bande passante (HBM) d'une puce d'IA. La capacité est nécessaire pour stocker des données comme les poids du modèle et les activations (l'entraînement et l'inférence sont plus efficaces quand le modèle entier tient dans un seul serveur) ainsi que le KV cache pendant l'inférence. La bande passante détermine la vitesse de transfert de ces données. Le ratio optimal entre capacité et bande passante dépend de la charge de travail et évolue peut-être avec le temps, la bande passante augmentant par rapport à la capacité. Cette tendance s'explique en partie par des facteurs techniques, mais aussi par la hausse des prix et la rareté de l'offre de wafers mémoire, qui rendent la capacité coûteuse.
15. Pour les prix, nous utilisons des estimations au lancement pour un système complet :
    - 270 000 $ pour un serveur DGX 8×H100 en 2023 (34 000 $ par GPU).
    - 3,35 M$ pour un rack GB200 NVL72 de 72 GPU, d'après la fourchette de 3,2 à 3,5 M$ de SemiAnalysis (46 500 $ par GPU).
    - 3,85 M$ pour un GB300 NVL72, d'après un prix rapporté de 3,7 à 4 M$ (53 500 $ par GPU).
    - 7 M$ pour un Rubin NVL72, d'après des estimations d'analystes, ajustées approximativement à la baisse pour tenir compte des remises aux gros acheteurs (97 000 $ par GPU).

    Pour la puissance, nous retenons 10,2 kW pour 8×H100 (1 275 W par GPU), 132 kW pour le GB200 NVL72 (1 830 W par GPU), 140 kW pour le GB300 NVL72 (1 940 W par GPU) et 187 kW pour le Rubin NVL72 (2 597 W par GPU). Il s'agit uniquement de la puissance du rack, sans certains surcoûts au niveau du data center, tant pour les équipements informatiques que pour les infrastructures.
16. Le GB300 a les mêmes FLOP/s FP8 que le GB200, mais il est vendu plus cher parce qu'il a davantage de mémoire, ce qui rend ici une métrique purement fondée sur les FLOP quelque peu trompeuse.
17. Les comparaisons directes entre Rubin et Hopper ne sont pas facilement disponibles, mais Blackwell semble avoir été à la hauteur de sa propre cote H100e en FLOP/s. Le Blackwell GB200 a atteint 2,2× la performance par GPU du H100 en pré-entraînement de Llama 3.1 405B, juste en dessous de son avantage théorique de 2,5× en 8 bits. Plusieurs mois plus tard, le GB200 atteignait 3,2× et le GB300 4,2× le H100 sur le même benchmark, mais cela a nécessité de descendre à une précision de 4 bits.
18. Le pré-entraînement a plus de chances que l'inférence d'être limité par le calcul plutôt que par la mémoire. Cependant, l'apprentissage par renforcement, qui implique la génération de longs rollouts, peut avoir des exigences matérielles plus proches de l'inférence agentique.
19. Chiffres tirés de ce graphique des résultats InferenceX, qui montre que, par dollar de coût total de possession, Rubin a un avantage de 1,4× sur Blackwell à 75 tps/utilisateur et de 3,1× à 100 tps/utilisateur, multipliés par le ratio des estimations de TCO de SemiAnalysis : 3,61 $ par GPU-heure pour Rubin et 2,31 $ par GPU-heure pour le GB300. À 170 tps/utilisateur, Rubin est plus de 60 fois meilleur, ce qu'il faut comprendre comme « Rubin rend viable un niveau d'interactivité plus élevé ».
20. En général, il existe un compromis entre le débit total par GPU et l'interactivité en tokens (tokens par seconde) par instance de modèle. Passer de Blackwell à Rubin repousse la courbe vers l'extérieur autant que vers le haut, avec des gains plus importants aux vitesses de tokens par utilisateur plus élevées.
21. Idéalement, on comparerait les revenus d'inférence de Rubin à sa vitesse de tokens maximisant les revenus avec ceux de Blackwell à sa propre vitesse maximisant les revenus. Il s'agit d'une question économique empirique, qui dépend de la demande de tokens à différentes vitesses, et non d'une question technique ; elle ne peut être tranchée ici.
22. L'équivalent d'environ 18 H200 et 50 H100 ; l'IPI modélise les Hopper comme bien moins adaptés à l'inférence *agentique*.
23. Comme avec InferenceX, l'avantage varie avec l'interactivité. L'IPI traite ce problème en calculant une moyenne pondérée qui accorde un poids égal à chaque doublement de la vitesse de tokens. L'IPI modélise un avantage d'inférence de Rubin sur le GB300 compris entre 1,8× et 6,9× entre 50 et 400 tokens/seconde/utilisateur, ce qui donne en moyenne un multiplicateur de 2,2×.
24. En divisant 2,2 par 7 millions de dollars pour le Rubin NVL72 et 1 par 3,85 millions pour le GB300 NVL72, puis en comparant les deux (la source indique : « 2,2 divisé par 7 M$ et 3,85 M$ pour les NVL72 Rubin et GB300, respectivement »).
25. L'estimation de juillet 2026 provient du modèle AI Chip Sales. L'estimation pour le trimestre fiscal clos en juillet 2027 suppose que les revenus compute de Nvidia croissent de 75 %, divisés par 75 000 $ de revenus compute hors réseau par GPU Rubin, sans tenir compte d'éventuelles hausses de prix liées à l'augmentation du coût de la mémoire.
26. Les prévisions de Nvidia indiquaient une croissance des revenus de 75 % pour l'exercice fiscal 2028, qui courra de janvier 2027 à janvier 2028. Appliquer cette prévision de 75 % à ces trimestres précis est une simplification. Elle semble par ailleurs porter sur les revenus totaux, et non sur les seuls revenus data center/IA (actuellement environ 93 % du total).
27. Pessimiste du point de vue de l'obtention d'une performance supérieure.
28. La part de marché de Nvidia n'est cependant pas nécessairement stable ; son taux de croissance pourrait donc diverger de celui de l'ensemble de l'industrie. En particulier, son principal concurrent, Broadcom, semble croître plus vite.

## Pourquoi ça compte
Cette analyse chiffre le rythme probable d'expansion du calcul disponible pour l'IA, un déterminant majeur des capacités et des coûts des prochains modèles. Elle rappelle aussi que les spécifications théoriques (FP8) peuvent surestimer les gains réels, surtout lorsque la mémoire est le facteur limitant.
