---
title: "Forecasting: A Critical Retrospective"
date: 2026-12-02
url: "https://click.dataelixir.com/zlu77zpr2whnh74qe8zfphwwqn23wh6hn0nx2/6qheh8hlqm37w5iohk/aHR0cHM6Ly93d3cuYXJnbWluLm5ldC9wL2ZvcmVjYXN0aW5nLWEtY3JpdGljYWwtcmV0cm9zcGVjdGl2ZT91dG1fY2FtcGFpZ249RGF0YV9FbGl4aXImdXRtX3NvdXJjZT1EYXRhX0VsaXhpcl81OTk="
authors: ["Ben Recht"]
keywords: ["prévision", "incertitude statistique", "modélisation", "sciences sociales", "intelligence artificielle"]
theme: "Data"
used_in: ["2026-12-02"]
---

## Résumé
Cette fiche présente le plan de cours « Forecasting: A Critical Retrospective », conçu par le chercheur Ben Recht (auteur du blog argmin), qui interroge pourquoi l'on recourt à des prévisions quantitatives pour domestiquer des avenirs incertains. Le cours alterne, unité par unité, une séance d'histoire et de sociologie des sciences (HSC) et une séance de mathématiques et de calcul (MC), en couvrant la météo, la sismologie, les politiques publiques, la macroéconomie, l'épidémiologie, les sondages, les marchés de prédiction et les scénarios de risque existentiel liés à l'IA (p(doom)). Il s'appuie sur une bibliographie dense mêlant textes historiques classiques (Halley), articles scientifiques de référence (Breiman, Tetlock, Arrow) et travaux récents en apprentissage automatique et en prévision défensive. L'ambition affichée est de montrer comment les prévisions acquièrent une autorité sociale et finissent par façonner les réalités qu'elles cherchent à anticiper.

## Points clés
- Le cours structure chaque thème en deux séances complémentaires : une historique/sociologique (HSC) et une mathématique/computationnelle (MC).
- Il couvre neuf domaines d'application — extrapolation historique, météo, sismologie, politiques publiques, macroéconomie, épidémiologie, sondages d'opinion, simulation du comportement humain, marchés de prédiction — plus une unité finale sur le risque existentiel (p(doom)).
- Les outils mathématiques abordés incluent les règles de scoring, la maximisation de l'utilité espérée, les processus stochastiques, la quantification d'incertitude, la prédiction conforme et le « silicon sampling » (simulation d'agents par LLM).
- La bibliographie mêle sources historiques (Halley, 1693), critiques méthodologiques classiques (Breiman, Lucas, Keynes) et travaux contemporains (Recht & Perdomo sur la prévision défensive, AI 2027).
- Le cours se conclut par une réflexion sur la réticence des grandes institutions (GIEC) à quantifier certains risques, et par des présentations de projets début décembre 2026.

## Analyse approfondie
Ce cours examine pourquoi l'on se tourne vers les prévisions quantitatives pour créer de la certitude à propos d'avenirs intrinsèquement incertains. En mettant l'accent sur la façon dont les prévisions sont façonnées par leur finalité et leur usage, nous étudierons comment les experts prévoient la météo, les tremblements de terre, les impacts des politiques publiques, la macroéconomie, les élections, et la fin de la civilisation humaine. Nous examinerons comment les prévisions sont construites et évaluées, en passant en revue des sujets tels que l'apprentissage automatique, la maximisation de l'utilité, les règles de scoring (scoring rules), les modèles de récurrence stochastique, la simulation, l'échantillonnage silicium (silicon sampling), la prédiction conforme et le superforecasting. En associant des lectures historiques et sociologiques à des fondements mathématiques et computationnels, le cours interroge la manière dont les prévisions acquièrent une autorité et façonnent le monde qu'elles prédisent.

Le cours est découpé en unités thématiques de deux séances. La première séance aborde des lectures issues de l'histoire des techniques et des science studies afin de fournir un contexte historique et sociologique (HSC). La seconde se concentre sur les mathématiques et le calcul des techniques de prévision (MC).

#### 27/08/26 — Séance 0 : Aperçu général du cours

### Unité 1 : Les performances passées prédisent les performances futures

#### 01/09/26 (HSC) — L'extrapolation historique de Halley
- Lecture obligatoire
  - Chapman, A. (1994). Edmond Halley's use of historical evidence in the advancement of science. *Notes and Records of the Royal Society of London*, 48(2), 167-191. https://doi.org/10.1098/rsnr.1994.0022
  - Edmond Halley, « An Estimate of the Degrees of the Mortality of Mankind », *Philosophical Transactions of the Royal Society* 17 (1693): 596–610. Lire les p. 596–603 et consulter la table de mortalité. https://jhanley.biostat.mcgill.ca/c609/material/Halley1693.pdf
- Lecture complémentaire
  - Hughes, D. W., Fowler, P. H., Lovell, B., Lynden-Bell, D., Message, P. J., & Wilkinson, J. E. (1987). The history of Halley's Comet. Philosophical Transactions of the Royal Society of London. Series A, Mathematical and Physical Sciences, 349-367. https://doi.org/10.1098/rsta.1987.0091
  - David R. Bellhouse, « A New Look at Halley's Life Table », *Journal of the Royal Statistical Society: Series A* 174, no. 3 (2011): 823–832. https://doi.org/10.1111/j.1467-985X.2010.00684.x
  - Moritz Hardt et Benjamin Recht. *Patterns, Predictions, and Actions*. Princeton University Press, 2023. Lire les deux extraits de l'introduction et de la conclusion consacrés à Halley, ses tables de mortalité et Isaac Newton.
- Notes

#### 03/09/26 (MC) — Prévoir l'avenir en minimisant les erreurs du passé
- Notes
- Lecture complémentaire
  - Stochastic Coherence
  - Recht, B. (2025). The Actuary's Final Word on Algorithmic Decision Making. arXiv:2509.04546.

### Unité 2 : La prévision météorologique

#### 08/09/26 (HSC) — Dois-je prendre un parapluie ?
- Lecture obligatoire
  - Lynch, P. (2008). The origins of computer weather prediction and climate modeling. *Journal of Computational Physics*, 227(7), 3431–3444. https://doi.org/10.1016/j.jcp.2007.02.034
  - Bauer, P., Thorpe, A., & Brunet, G. (2015). The quiet revolution of numerical weather prediction. Nature, 525(7567), 47–55. https://doi.org/10.1038/nature14956
- Lecture complémentaire
  - Edwards, P. N. (2006). Meteorology as infrastructural globalism. Osiris, 21(1), 229–250. https://doi.org/10.1086/507143
  - Janković, V. (2015). Working with weather: Atmospheric resources, climate variability and the rise of industrial meteorology, 1950–2010. *History of Meteorology*, 7, 98-111. https://meteohistory.org/ojs/index.php/hom/article/view/54
- Notes

#### 10/09/26 (MC) — Probabilité, règles de scoring propres (proper scoring rules) et calibration
- Notes
- Lectures complémentaires
  - Glenn, W. B. (1950). Verification of forecasts expressed in terms of probability. *Monthly Weather Review*, 78(1), 1-3. doi:10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2

### Unité 3 : La sismologie

#### 15/09/26 (HSC) — Quelle est la probabilité d'un tremblement de terre ?
- Lecture obligatoire
  - David A. Freedman et Philip B. Stark (2003) What Is the Chance of an Earthquake? In *Earthquake Science and Seismic Risk Reduction*. 201–213. https://www.stat.berkeley.edu/~stark/Preprints/611.pdf
  - Kathryn Schulz (20 juillet 2015) « The Really Big One », *The New Yorker*. https://www.newyorker.com/magazine/2015/07/20/the-really-big-one
  - Robert J. Geller, David D. Jackson, Yan Y. Kagan et Francesco Mulargi (1997) Earthquakes Cannot Be Predicted. *Science* 275, p. 1616–1617. https://doi.org/10.1126/science.275.5306.1616
- Notes

#### 17/09/26 (MC) — Analyse de survie, processus stochastiques et prévision d'événements
- Notes
  - Votre temps d'attente estimé actuel est...
  - D'excellentes notes de cours sur l'analyse de survie par Germán Rodríguez, issues de son cours sur les modèles linéaires généralisés (GLM).

### Unité 4 : Le gouvernement

#### 29/09/26 (HSC) — Gouverner par l'analyse coûts-bénéfices
- Lecture obligatoire :
  - Theodore M. Porter (2007) The Rise of Cost–Benefit Rationality as Solution to a Political Problem of Distrust. In *Research in Law and Economics*, Volume 23. Richard O. Zerbe éditeur. Emerald Group Publishing. https://doi.org/10.1016/S0193-5895(07)23014-3
  - Charles F. Manski (2019) « Communicating Uncertainty in Policy Analysis », *Proceedings of the National Academy of Sciences* 116, no. 16, p. 7634–7641. https://www.pnas.org/doi/10.1073/pnas.1722389115
  - Larry Lohmann (1997) « Cost-Benefit Analysis: Whose Interest, Whose Rationality? »
- Lectures complémentaires
  - Philip Rocco (2021) Keeping Score: The Congressional Budget Office and the Politics of Institutional Durability. *Polity* 53, no. 4. https://doi.org/10.1086/715779
- Notes

#### 01/10/26 (MC) — La maximisation de l'utilité espérée
- Lectures complémentaires
  - John Maynard Keynes (1937) The General Theory of Employment. *Quarterly Journal of Economics*, vol. 51, No. 2, p. 209-223. https://www.hetwebsite.net/het/texts/keynes/keynes1937qje.htm
  - Savage, L. J. (1971). Elicitation of Personal Probabilities and Expectations. *Journal of the American Statistical Association*, 66(336), 783–801. https://doi.org/10.1080/01621459.1971.10482346
  - Ben Recht (2025). Appraising Tea Leaves. argmin blog.
  - Ben Recht (2025). Gambling on the Richter Scale. argmin blog.
- Notes

### Unité 5 : L'économie

#### 06/10/26 (HSC) — Prévoir l'économie
- Lecture obligatoire :
  - Francis X. Diebold (1998) « The Past, Present, and Future of Macroeconomic Forecasting », *Journal of Economic Perspectives* 12(2), p. 175–192. https://www.jstor.org/stable/2646969
  - Robert Evans (1997) « Soothsaying or Science? Falsification, Uncertainty and Social Change in Macroeconomic Modelling », *Social Studies of Science* 27, no. 3, p. 395–438. Lire les p. 395–410 et 425–434 ; survoler le matériel de cas intermédiaire. https://journals.sagepub.com/doi/10.1177/030631297027003002
  - Beatrice Cherrier (2017) The ordinary business of macroeconometric modeling: working on the MIT-Fed-Penn model (1964-1974) https://beatricecherrier.wordpress.com/2017/03/15/the-ordinary-business-of-macroeconometric-modeling-working-on-the-mit-fed-penn-model-1964-1974/
- Lecture complémentaire :
  - John M. Keynes (1939) « Professor Tinbergen's Method », *Economic Journal* 49, no. 195, p. 558–577. https://academic.oup.com/ej/article/49/195/558/5268457
  - Robert E. Lucas Jr. (1976) Econometric Policy Evaluation: A Critique. In *Carnegie-Rochester conference series on public policy* (Vol. 1, p. 19-46). North-Holland. https://doi.org/10.1016/S0167-2231(76)80003-6
  - Paul Romer (2016) The Trouble with Macroeconomics. https://paulromer.net/trouble-with-macroeconomics-update/WP-Trouble.pdf
- Notes

#### 08/10/26 (MC) — Quantification de l'incertitude et intervalles de prédiction
- Notes

### Unité 6 : L'épidémiologie

#### 15/10/26 (MC) — Modélisation paramétrique et discrimination entre modèles
- Notes
- Lectures complémentaires
  - Breiman, L. (2001). Statistical Modeling: The Two Cultures. *Statistical Science*, 16(3), 199–215. http://www.jstor.org/stable/2676681

#### 20/10/26 (HSC) — Le paradoxe de la préparation
- Lecture obligatoire
  - Ferguson, N. M. et al. (2020) *Report 9: Impact of non-pharmaceutical interventions (NPIs) to reduce COVID19 mortality and healthcare demand* (Vol. 16). Londres : Imperial College London. Rapport technique.
  - Reich NG et al. (2022) Collaborative Hubs: Making the Most of Predictive Epidemic Modeling. *Am J Public Health*. Jun;112(6):839-842. doi: 10.2105/AJPH.2022.306831
  - White, L. A., & León, T. M. (2026). Forecastability of infectious disease time series: are some seasons and pathogens intrinsically more difficult to forecast?. *PLOS Computational Biology*, 22(4), e1014175. https://doi.org/10.1371/journal.pcbi.1014175
  - Rhodes, T., & Lancaster, K. (2020). Mathematical models as public troubles in COVID-19 infection control: following the numbers. *Health Sociology Review*, 29(2), 177-194. https://doi.org/10.1080/14461242.2020.1764376
- Lectures complémentaires
  - Winsberg, E., & Harvard, S. (2024). *Scientific models and decision making*. Cambridge University Press.
- Notes

### Unité 7 : L'opinion publique

#### 22/10/26 (MC) — Ajustement statistique fondé sur des modèles et informé par les enquêtes
- Notes
- Lecture complémentaire
  - Breidt, F. J., & Opsomer, J. D. (2017). Model-assisted survey estimation with modern prediction techniques. *Statistical Science*, 190-205. https://www.jstor.org/stable/26408225
  - Ben-Michael, E., Feller, A., & Hartman, E. (2024). Multilevel calibration weighting for survey data. *Political Analysis*, 32(1), 65-83. arXiv:2102.09052 (les sections 1 et 2 offrent une bonne introduction à la post-stratification et au raking.)

#### 27/10/26 (HSC) — Les sondages d'opinion : des enquêtes aux prédictions
- Lectures
  - Hillygus, D. S. (2011). The evolution of election polling in the United States. *Public Opinion Quarterly*, 75(5), 962-981. https://doi.org/10.1093/poq/nfr054
  - Gelman, A., & King, G. (1993). Why Are American Presidential Election Campaign Polls So Variable When Votes Are So Predictable? *British Journal of Political Science*, 23(4), 409–451. doi:10.1017/S0007123400006682
  - G. Elliott Morris (2026). All Polls Are Models Now. Strength In Numbers blog.
- Notes

### Unité 8 : Le comportement humain

#### 29/10/26 (MC) — Le silicon sampling
- Lectures
  - Frontiers in Making up People (ce billet propose une bibliographie de travail de 12 références sur le sujet)

#### 03/11/26 (HSC) — Simuler des individus pour prévoir les effets des politiques publiques
- Lectures
  - Jay W. Forrester (1971) Counterintuitive Behavior of Social Systems. *Technology Review* 73, no. 3 : 52–68. https://ocw.mit.edu/courses/15-988-system-dynamics-self-study-fall-1998-spring-1999/65cdf0faf132dec7ec75e91f9651b31f_behavior.pdf
  - Paul Starr (1994) Seductions of Sim: Policy as a Simulation Game, *The American Prospect*. https://www.princeton.edu/~starr/articles/articles93-96/Starr_SeductionsSim94.pdf
  - Kevin T. Baker (2017). Simulation and 'Seduction' at the Policy Interface. *IEEE Annals of the History of Computing*, 39(3), 6-7. https://ieeexplore.ieee.org/document/8047360
  - Kevin T. Baker (2019) Model Metropolis. *Logic(s)*, 6. https://logicmag.io/play/model-metropolis/
- Notes

### Unité 9 : Les marchés de prédiction

#### 05/11/26 (MC) — La prévision défensive (Defensive Forecasting)
- Lecture
  - Perdomo, J. C., & Recht, B. (2025). In defense of defensive forecasting. *arXiv preprint* arXiv:2506.11848.
- Notes

#### 10/11/26 (HSC) — La promesse des marchés de prédiction
- Lectures
  - Arrow, K. J. et al. (2008). The promise of prediction markets. *Science*, 320(5878), 877-878. https://www.science.org/doi/10.1126/science.1157679
  - Manski, C. F. (2006). Interpreting the predictions of prediction markets. *Economics Letters*, 91(3), 425-429. https://www.sciencedirect.com/science/article/abs/pii/S016517650600022X
  - Tetlock, P. E., Mellers, B. A., & Scoblic, J. P. (2017). Bringing probability judgments into policy debates via forecasting tournaments. *Science*, 355(6324), 481-483. https://www.science.org/doi/10.1126/science.aal3147
  - Matt Levine (2025) Statute of Anne. *Money Stuff Newsletter*. https://newsletterhunt.com/emails/191551
  - Jay Cohen et Cora Lewis (2026). Prediction markets say they're different from sportsbooks. Gambling addicts say it's all the same. AP News. https://apnews.com/article/0883ee08cf351d42bc99355fd2eb314d
  - John Cassidy (2026). This Is What Trumpian Self-Dealing Looks Like. *The New Yorker*. https://www.newyorker.com/news/the-financial-page/this-is-what-trumpian-self-dealing-looks-like
- Notes

### Unité 10 : p(doom)

#### 17/11/26 — Je me sens bien
- Lectures
  - AI Futures Project, *AI 2027* (2025).
  - GIEC, *Climate Change 2021: The Physical Science Basis*, ch. 1, « Framing, Context and Methods ». Lire uniquement l'encadré 1.1 ainsi que les §§1.4.3–1.4.4 et 1.6.1.4. L'objectif est de comprendre pourquoi les grandes institutions mondiales restent réticentes à assigner des probabilités à des scénarios ou à produire des prédictions trop quantitatives.
  - Ripple, W. J., Wolf, C., Newsome, T. M., Barnard, P., & Moomaw, W. R. (2020). World scientists' warning of a climate emergency. *BioScience*, 70(1), 8-100. https://academic.oup.com/bioscience/article/70/1/8/5610806 (mise à jour 2022 : https://academic.oup.com/bioscience/article/72/12/1149/6764747)
  - Sarewitz, D. (2004) How Science Makes Environmental Controversies Worse. *Environmental Science & Policy* 7, no. 5, p. 385–403. https://doi.org/10.1016/j.envsci.2004.06.001
  - Jasanoff, S. (2003). Technologies of humility: Citizen participation in governing science. *Minerva*, 41(3), 223-244. https://link.springer.com/article/10.1023/A:1025557512320
- Notes

#### 19/11/26 — Le cours et au-delà

Présentations des projets les 01/12/26 et 03/12/26.

## Pourquoi ça compte
Pour une veille tech, ce syllabus offre une bibliographie structurée et critique sur les fondements de la prévision — utile pour qui s'interroge sur la fiabilité des modèles prédictifs (IA générative, simulation d'agents, marchés de prédiction) et sur la manière dont ces outils acquièrent une autorité sociale parfois disproportionnée par rapport à leur validité scientifique.
