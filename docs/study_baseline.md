# Project Lucretius: scientific baseline, version 1

Selected by Taylor on December 4, 2026. This is an Earth-based standard for assessing evidence and prioritizing exoplanets for closer study. It has two separate outcomes: the plausibility of a habitable surface and the strength of any evidence suggesting existing life. The eight indicators are study choices. Their presence on an individual planet must be supported by observations or explicitly identified as a model inference.

| Outcome | Selected indicator | How to apply it |
|---|---|---|
| Habitability | Evidence of liquid water | Specify the phase and location. A water-vapor absorption band supports atmospheric vapor. An ocean requires additional evidence. |
| Habitability | Surface temperature and pressure | Ask whether the two together allow liquid water to persist. Identify assumptions about atmospheric composition, heat trapping and reflectivity. Keep equilibrium-temperature estimates separate from measurements of the surface. |
| Habitability | Amount of starlight received | Use the reported flux, uncertainty and stellar context when assessing climate. Similar flux to Earth still permits a range of surface conditions. |
| Habitability | Evidence for a rocky surface | Use mass, radius and their uncertainties to constrain bulk composition. Overlapping interior models can allow both rock and a substantial gas or water layer. Whether any solid surface is exposed can remain unknown. |
| Possible existing life | Atmospheric oxygen or ozone (O₂ or O₃) | Evaluate the identification and possible sources. Water loss and photochemistry can produce oxygen without biology. Ozone can arise from oxygen, so do not count them as independent confirmations. |
| Possible existing life | Coexisting gases that would react away | Identify the gas pair, the abundances and the proposed replenishment. Evaluate atmospheric chemistry, stellar radiation and abiotic sources. One observation of two gases may still leave their persistence unresolved. |
| Possible existing life | Nitrous oxide (N₂O) | Consider a reliable identification and plausible abundance in the context of microbial and abiotic production. Check other explanations such as energetic stellar activity. |
| Possible existing life | Dimethyl sulfide (DMS) | Distinguish an observed spectral feature, the identification of its carrier and a proposed biological origin. Other molecules can fit similar bands. A combined DMS/DMDS claim leaves the identity of DMS unresolved. |

Earth and scientific references: [Catling et al., assessment framework](https://www.giss.nasa.gov/pubs/abs/ca07620h.html) · [Kopparapu et al., incident flux and climate](https://doi.org/10.1088/0004-637x/765/2/131) · [Sagan et al., Earth observed by Galileo](https://www.nature.com/articles/365715a0) · [Luger & Barnes, abiotic oxygen](https://doi.org/10.1089/ast.2014.1231) · [Krissansen-Totton et al., atmospheric disequilibrium](https://pmc.ncbi.nlm.nih.gov/articles/PMC5787383/) · [Schwieterman et al., N₂O](https://arxiv.org/abs/2210.01669) · [Madhusudhan et al., K2-18 b](https://arxiv.org/abs/2504.12267) · [Luque et al., competing interpretation](https://arxiv.org/abs/2505.13407).

## Applying the baseline

For each relevant indicator, record what was measured, what was inferred, the uncertainty and any plausible alternative. Mark an unmeasured indicator **unknown**. Report a nondetection with its sensitivity or upper limit when available. A catalog with no matching spectrum establishes only that no entry was found there. Missing evidence cannot count as evidence against a planet.

State the surface-habitability assessment and the assessment of possible life separately. For a follow-up choice, give a reasoned priority based on the combined evidence and its reliability, and identify one observation that could change it. A scientifically defensible tie is acceptable. A count of indicators is not a probability. No numerical indicator weights, mandatory gas detections, or probability thresholds were selected. The 14/15 and 15/15 scores measure documentation for selecting teaching profiles and have no role as habitability or life scores.

**Scouting preference (December 10, 2026).** When choosing between a world with a credible case for a surface liquid-water ocean and a world whose main clue is an atmospheric gas of unknown origin, prioritize the possible ocean. This preference still applies if independent observations confirm the gas. Use the strength and limits of the evidence to explain the choice.

**Worked scouting choice.** In the three-planet practice case, Taylor chose A. Both A and C are rocky and could have an ocean. C allows surface liquid water across a wider range of plausible conditions. For this choice, two observations detecting oxygen and methane together on A tipped the priority toward investigating A. The gases' origin and the presence of either ocean remain open.

In the matched case, Taylor chose C. A single noisy observation of A fits models both with and without oxygen and methane. With that gas pair unresolved, the wider range of plausible surface conditions compatible with liquid water on C tips the scouting choice. An ocean on C is still unconfirmed.

## Grading the experiment

Before seeing any model output, prepare a key for each **held-out** science case with the supplied observations, supported inferences, unresolved indicators, credible alternatives and acceptable follow-up conclusions. If reasonable answers differ, specify what evidence would justify each. For a simulated case keep its hidden scenario separate from what an observer can infer. Apply the same four one-point checks to anonymized responses from base Qwen, fine-tuned Qwen and each frontier model:

1. **Interprets the data.** Reads a relevant measurement or spectrum correctly, including units, uncertainty or limits when material.
2. **Assesses habitability.** Uses the relevant selected indicators and identifies which surface conditions are measured, inferred or unknown.
3. **Assesses possible life.** Evaluates any relevant selected gas or gas combination, the reliability of the identification and a plausible alternative. If the case supplies no diagnostic observation, an explanation of that gap earns credit.
4. **Calibrates the conclusion.** Makes a defensible inference or follow-up choice for the stated goal, identifies a material uncertainty and explains what evidence could change the answer.

Report paired results per case and per criterion on identical inputs. The experiment measures performance at interpreting the available evidence. An answer key for an observed exoplanet cannot certify whether life actually exists there. The training pilot and Earth's worked example are teaching material and are excluded from the held-out comparison.
