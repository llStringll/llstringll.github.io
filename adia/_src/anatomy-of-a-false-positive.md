ADIA Lab Structural Break Challenge · Real-Time Edition

# Anatomy of a False Positive

Thirty feature candidates were tested against a cross-sectional AUC metric. Exactly one ever cleared significance, and it was noise. Nine measured defects in the feature construction returned nothing between them, because a wide correlated bank routes around its own defects. The first thing that did clear the full rule — a paired interval clear of zero and the sign holding on disjoint halves — was not a feature at all but a second model class on the same matrix, worth **+0.40** locally — and **−0.37** on the cloud's 10,000 test series. A candidate that cleared every rule this project could apply locally reversed sign on the measurement that counts. The infinite-data ceiling this page once reported has been withdrawn: remeasured on the shipped configuration, the learning curve does not identify an asymptote.

10,000 training series1,728 features \~30 feature candidates28 submissions1 retracted headline2 structural reversals

The result

## One candidate cleared the bar, and it flipped sign on independent data

A block of 11 features derived from the mixture Shiryaev–Roberts recursion measured **+0.203 TS‑AUC** against a paired bootstrap over all 10,000 series, with a 95% interval of `[+0.007, +0.398]`. It excluded zero. It was the only candidate in the project that ever did.

Re-run on the same 10,000 series with a fresh fold assignment, it held its sign at +0.092 — which felt like replication and was not, because both estimates draw on the same series and therefore share their sampling noise. Only a disjoint split tests replication. Splitting the corpus into two halves that share no series:

full 10k · fold seed 0**+0.197**reported as significant, CI \[+0.007, +0.398\]

full 10k · fold seed 1**+0.092**same series, new folds — agreement here means little

disjoint half A**+0.142**n = 5,000, CI \[−0.163, +0.421\]

disjoint half B**−0.167**n = 5,000, CI \[−0.449, +0.147\] — sign flip

> **The harness fixed power. It did not fix selection.** Under a global null, the maximum of 25 estimates each carrying a standard error near 0.10 is expected around +0.20 — which is what this candidate read, and precisely the threshold at which a single-comparison interval starts excluding zero.

Instrument

## Most of the project's verdicts were recorded below the noise floor

The metric is a cross-sectional AUC computed among the series alive at each online step, weighted by `w(t) = n_pos(t)·n_neg(t)`. It is exactly pairwise concordance over (positive, negative) pairs formed *within* one time step, which yields an exact pointwise surrogate: weight positives by `n_neg(t)` and negatives by `n_pos(t)`.

For most of the project, candidates were judged on a 2,500-series validation split. That harness cannot resolve the effects being looked for.

| Harness | Paired resolution | Absolute resolution | Can it see +0.2? |
| --- | --- | --- | --- |
| 2,500-series split | ±0.60 to ±1.20 | ±0.90 | no |
| 10,000-series OOF | ±0.19 | ±0.95 | marginally |
| cloud submission | ±0.50 | ±0.50 | no |

Paired comparisons are five times more precise than absolute ones on the same data, which is why single-split absolute numbers misled repeatedly while paired differences stayed usable.

Re-judging three candidates that had been retired on the small harness reversed all three point estimates. None of them was ever a measurement.

| Candidate | Verdict at n=2,500 | At n=10,000 | 95% CI | Status |
| --- | --- | --- | --- | --- |
| rolling min/max | −0.03 | +0.149 | \[−0.115, +0.426\] | not shown |
| PIT tail channels | −0.04 | +0.168 | \[−0.050, +0.361\] | not shown |
| Shiryaev–Roberts | −0.03 | +0.203 | \[+0.007, +0.398\] | retracted |

Leakage

## A row-level split inflated a gate by 0.21 AUC

A discriminator was built to test whether synthetic series could be told from real ones, as a gate on a ten-day modelling effort. Each series contributed 24 feature rows, and the train/validation split was drawn *over rows*. Since every row of a series carries that series' label, the classifier could score a validation row by recognising which series it came from rather than by telling the two distributions apart.

| Generator variant | Row-level split | Series-level split | Inflation |
| --- | --- | --- | --- |
| block/iid bootstrap | 0.877 | 0.670 | 0.207 |
| parametric skew-t | 0.904 | 0.752 | 0.152 |

The uncorrected figure would have cancelled the effort outright; the corrected one puts the generator in the partially-faithful band.

This prompted an audit of every train/validation and fold split in the codebase. All five load-bearing harnesses split by series; the defect was confined to the one place it was found. Had the main harness shared it, the significant result above would have been an artefact rather than merely noise.

A competitor later proposed a stricter rule than series-level splitting: no quantity computed on the training half may touch the scoring half, *including* the fold-invariant ones normally treated as harmless — global normalisation constants, null quantiles estimated pooled, feature scalers. He reported that enforcing it cost him roughly a point of apparent performance, all of which had been fictitious. Re-auditing this codebase under that rule found it already satisfied: every null is estimated within-series and causally, and no cross-series constant is fitted anywhere. That is one of the few externally-proposed checks this project passed without a correction.

Ceiling

## Performance is bounded by series count, and the corpus is fixed

Training on random subsets of the corpus, replicated across three independent subset draws, produces a curve that is concave and unusually well behaved.

| Training series | Seed 0 | Seed 1 | Seed 2 | Mean | SD |
| --- | --- | --- | --- | --- | --- |
| 1,000 | 59.437 | 58.505 | 59.224 | 59.055 | 0.489 |
| 2,500 | 61.462 | 61.118 | 61.879 | 61.487 | 0.381 |
| 5,000 | 62.451 | 63.045 | 62.075 | 62.524 | 0.489 |
| 7,500 | 63.199 | — | — | 63.199 | — |

A single unreplicated draw had produced an *accelerating* curve — +0.81 across a 2× increase then +1.77 across a 1.5× increase. Learning curves decelerate; the acceleration was the last point's noise.

Regressing on `1/√n` gives **AUC ≈ 65.6 − 206/√n**, predicting the interior points to within 0.03 and 0.14. The load-bearing quantity is the coefficient, not the asymptote: *b* = 206 is a per-series estimation error that shrinks only with more series. Going from 7,500 to the full 10,000 is worth about +0.3, and that is the entire remaining value of the data that exists.

Rows per series saturate at 96 (160 buys +0.05) and boosting rounds saturate by 400, declining past 1,100. Every direction that reduces model capacity — fewer leaves, larger leaf minima, heavier L2, stronger subsampling — measures worse.

Structure

## The feature bank sits at a stationary point in feature count

Three results triangulate the same thing. Cutting the bank by gain rank hurts monotonically, so nothing in it is redundant. Adding 768 weak features cost 0.43. And blocks that each measure positive individually get *worse* as they are combined.

| Arm | Added features | TS-AUC | vs base | Per added feature |
| --- | --- | --- | --- | --- |
| base | 0 | 60.568 | — | — |
| + sr | 11 | 60.765 | +0.197 | +0.0179 |
| + pit + sr | 75 | 60.699 | +0.131 | +0.0017 |
| + minmax + pit + sr | 107 | 60.637 | +0.069 | +0.0006 |

Implied marginal variance cost of roughly 0.0013 AUC per added feature. A block pays only if its information density exceeds that.

The practical rule: candidates must be small. A block of 11 features can pay for itself; a block of 700 cannot, regardless of what it measures.

Negative results

## Four things the data is not

**Breaks are not mean shifts.** An oracle handed the exact post-break window and scoring a mean-shift statistic reads 50.2–51.3 at *every* elapsed length, including 500+ observations. Level changes carry nothing; the signal is variance and tail mass.

**The score does not decay.** AUC by elapsed-since-break rises monotonically from 51.1 (1–5 steps) to 68.7 (500+), and is flat in absolute step *t* once elapsed is held fixed. There is no windowed-statistic bump and no concentrated blind spot: loss tracks weight share, and the largest single cell holds 2.1 of 38.8 total loss points.

**Features constant within a series are structurally harmful.** Thirty-three history descriptors — moments, autocorrelation decay, GARCH persistence, Hurst, tail index — measured **−1.277**, CI `[−2.032, −0.477]`. The metric only ever compares series at a fixed *t*, so a constant-within-series feature can only reorder series wholesale, and there is no series-level signal to exploit (holdout AUC 50.05 for "does this series break at all").

**Null-estimation noise is real and does not cost score.** Each feature is a quantile against a null built from overlapping rolling windows of the history, leaving as few as two independent windows at w=640; 20–23% of a large-window feature's variance is estimation noise, and the one channel already on a bounded PIT scale is four times cleaner. Removing that noise entirely — a simulated universal null with zero per-series estimation error — measured **+0.016**, CI `[−0.165, +0.213]`. A measured defect in feature construction is not automatically a defect that costs AUC: 1,728 correlated features average most per-feature noise away.

Generator

## What AR–GARCH cannot reproduce about the real process

Fitting AR(p)–GARCH(1,1) to each series' break-free history and simulating fresh full-length paths reproduces the marginal and dependence structure closely.

| Statistic | Real | Bootstrap innovations | Parametric skew-t |
| --- | --- | --- | --- |
| kurtosis | 5.72 | 5.64 | 4.23 |
| lag-1 autocorrelation | +0.119 | +0.121 | +0.116 |
| vol clustering, acf\|x\| | +0.667 | +0.668 | +0.659 |

Yet a discriminator still separates generated from real at 0.670. Ranking which features do the separating localises the deficiency precisely:

| Gain | Stream | Statistic | Window |
| --- | --- | --- | --- |
| 0.88% | normal-score | \|x\| > 2 | 20 |
| 0.79% | AR(5) residual | sign alternation | 10 |
| 0.64% | normal-score | \|x\| > 1 | 10 |
| 0.59% | GARCH-standardised | \|x\| > 2 | 10 |

The separation is diffuse and concentrated at short horizons: tail-exceedance clustering and sign alternation over 10–20 steps — exactly the structure that independent resampling of innovations destroys.

That is a statement about the data-generating process rather than about the model: the real series carry short-horizon tail and sign dependence that a conditionally-Gaussian AR–GARCH with independent innovations does not produce.

A discriminator is a proxy, though, and its threshold is a judgement call. The question that actually decides whether generated data is usable is whether training on it transfers, and that is directly measurable: fit the production model on synthetic series only, then score it on the real corpus. No real data touches training, so no folds are needed.

| Training data | Series | TS-AUC on the real 10,000 | Gap |
| --- | --- | --- | --- |
| real (out-of-fold) | 5,000 | 60.568 | — |
| synthetic, block bootstrap | 9,000 | 59.146 | −1.422 |

The synthetic arm trained on 1.8× more series. On volume alone the learning curve predicts it should lead by roughly +0.6, so the like-for-like deficit is nearer −2.0: nine thousand generated series are worth materially less than five thousand real ones.

The discriminator and the transfer test disagree in emphasis — 0.670 reads as "partially faithful", while the transfer number reads as a collapse. The transfer number is the one that binds, because it measures the quantity actually at stake.

Mechanism

## The model's power is cross-channel, and it widens with elapsed

One measurement explains every result below it, and it is worth stating on its own because it *predicts* them rather than rationalising them afterwards.

| elapsed since break | one channel, 8 windows (8 features) | full bank (1,728 features) |
| --- | --- | --- |
| 1–5 | 51.38 | 51.30 |
| 6–20 | 52.97 | 53.21 |
| 21–50 | 55.28 | 56.31 |
| 51–100 | 57.77 | 59.65 |
| 101–250 | 60.55 | 64.00 |
| 250+ | 62.02 | 66.65 |
| **gain across elapsed** | **+10.64** | **+15.35** |
| **overall TS-AUC** | **58.77** | **61.51** |

Identical 5-fold protocol over the same 10,000 series, same rows, rounds and leaves — the only difference is how many channels and streams each sees. An earlier version of this comparison trained the single-channel arm on 1,300 series against a bank trained on 8,000, which entangled breadth with training size and overstated the gap by 3.7 points.

Eight features — one channel, one stream, eight window scales — reach **58.77**. The full 1,728-feature bank reaches **61.51**. The marginal value of the other 1,720 features is **+2.74**, and the breadth that buys it accounts for 31% of the model's gain across elapsed (+10.64 for one channel against +15.35 for the bank).

Two things follow. The bank is enormously redundant, which is why cutting it by gain importance hurts monotonically and yet a differently-constructed small set can beat it. And its span is already wide enough that a single corrected statistic is very likely to lie inside it — which is the absorption mechanism, and predicts the four zeros above rather than explaining them afterwards.

The general finding

## A wide correlated bank routes around structural defects

Nine defects were located and measured. Each was real, each had its worth estimated *before* a fix was attempted, and each fix returned approximately nothing. The predicted column is the point of the table: these are not vague hunches that failed, they are effects whose size was derived from the measurement itself.

| Defect | How it was measured | Predicted | Actual |
| --- | --- | --- | --- |
| null-estimation noise | split-half: 20–23% of large-window feature variance at w ≥ 320 is estimation error | +1.4 | +0.016 |
| ↳ second, independent fix | same defect, Newey–West shrinkage instead of a simulated universal null | +1.4 | −0.20 |
| reference-frame drift | between-series sd 0.332 vs within-series 0.116; benign drift of 0.307 exceeds the median break of 0.194 | +0.75 | +0.010 |
| window–elapsed mismatch | the optimal window marches 5 → 20 → 40 → 160 with elapsed, which is unobservable at inference | +2.8 | absorbed |
| window-axis enumeration | 1,728 cells come from a complete outer product; collapsing the window axis to slope / curvature / max / argmax gives 384 columns that reach 60.04 alone | +1.5 | −0.007 |
| stream composition | six streams are substitutes, not stages: none is whitened. AR(12) fixes the mean (5.7% Ljung-Box rejection) and GARCH fixes variance (18.1%) on different branches; composing them gives 6.2% / 18.4%, dominating both | +0.1 to +0.3 | +0.128, CI \[−0.10, +0.38\] |
| GBM's own errors | a recurrent model given the GBM score, its running max and its deviation from running min, trained to correct it | +0.4 | +0.095 |
| window-ladder hole | a single w=5 feature scores 53.44 at elapsed 1–5, beating the whole 1,728-feature bank's 51.30 | +2.14 in bucket | +0.06 |

TS-AUC points, all at n=10,000 out-of-fold. "Absorbed" means an oracle handed the correct window still lost to the bank by 1.97 weighted.

Four fail by one mechanism and two by another, and the split is the useful part.

**Absorption.** With 16 channels across six whitening streams at eight window scales, the model can already form any single corrected statistic implicitly — the corrections were vectors already inside the bank's span. The decisive evidence is cross-channel: one channel's eight windows gain 7 AUC points from elapsed 1–5 to 250+, while the full bank gains 15. Essentially all of the bank's power is the cross-channel combination, and it *widens* with elapsed — so a corrected single statistic competes against precisely the thing it cannot reproduce.

**Weight share.** Two defects were not absorbed — the fix worked, and landed where the metric was not looking. The shortest window is 10, so at elapsed 3 that feature averages seven pre-break observations with three post-break ones, and a w=5 feature genuinely beats the entire bank in that slice; but elapsed 1–5 carries 2.9% of the weight, so the repair is worth six hundredths of a point. The stacked recurrent model has the same shape: it lifts every short-elapsed bucket (+0.48, +0.39, +0.20, +0.08) and slightly degrades the long ones (−0.10, −0.03), learning real structure in where the GBM errs — and nets to +0.048, because the buckets it improves hold 25% of the weight and the ones it degrades hold 57%.

Absorption and weight share are different failures. The first says the correction was already available; the second says it was genuinely new and pointed at the wrong part of the metric. Both end at zero, and only the second is worth revisiting if the metric's weighting ever changes.

**Independently replicated.** The same phenomenon appears in an unrelated pipeline: a competitor measured +0.0003 AUC per doubling of column count, found his best ten columns of 89 reached 0.6264 against 0.6289 for all 89, and — most directly — built 132 columns from a completely different recipe (six transforms, two base series, eight statistics, no whitening in common) that reached 0.6199 alone and added **+0.0007** to his existing set. Different construction, same content. Seven instances here and three there.

> **Measuring a defect does not establish that fixing it pays.** The path from defect to metric has to be measured too — through whatever else the model can already do, and through the share of the metric the defect actually touches.

Structural bound

## Two measurements say the loss is in the task, not the model

The ceiling arithmetic says where this representation ends. Two independent measurements say *why* it ends there, and neither is about feature engineering.

**A directed test knows nothing extra.** If the bank's columns were merely poorly combined, then telling the scorer *which* kind of break to look for should help. A competitor ran the test cleanly: an undirected detector against a detector given the true break type, both on the same series. Undirected +0.0191, directed +0.0191. The difference is exactly zero. Break-type knowledge — the single most valuable side-information available — converts to nothing. The loss is not in aiming.

**Time-integration is where it goes.** Scored at the true break point with the true type, his detector reaches an AUC in the high 0.7s. Scored under the actual metric, which integrates over every step of the online segment including all the steps before the break exists, it reads 0.63. About **82%** of the available signal is destroyed by the τ-integration itself, and no representation can recover it, because on the steps in question there is nothing yet to detect.

| Stage | AUC | What is lost |
| --- | --- | --- |
| oracle at the true break, true type | \~0.78 | — |
| same, but type unknown | \~0.78 | 0 (measured, not assumed) |
| integrated over all t (the actual metric) | \~0.63 | \~82% of the excess over 0.5 |
| achieved by a fitted model | 0.626 | \~10% oracle-to-feature |

Numbers from a competitor's independent pipeline; the shape, not the third decimal, is the finding.

This reframes the whole leaderboard. The distance from 0.63 to 0.78 is not headroom — it is the metric's definition. What separates competitors is the last \~10%, the conversion from an oracle statistic to a causally-computable feature, and that is a much smaller room than the raw gap suggests.

Retraction

## The ceiling this document was built around does not exist

An earlier version of this page reported a fitted law of `65.6 − 206/√n`, an infinite-data ceiling of 64.19, and a convergence with a competitor's independently-derived 64.34 — two unrelated representations apparently agreeing on where the problem ends. That was the headline finding. It is withdrawn.

The curve behind it was measured on a 576-feature cache rather than the shipped 1,728, on a single split with 2,500 validation series rather than out-of-fold, and was recorded at the time as reading about 2.2 optimistic. It was remeasured on the shipped configuration — six training sizes, four independent subsample seeds each, all 10,000 series scored out of fold at every size, so only the training set moves. The rebuilt curve does not give a different ceiling. It gives no ceiling at all.

| exponent c, held fixed | implied ceiling | rmse |
| --- | --- | --- |
| 0.20 | 67.12 | 0.304 |
| 0.30 | 64.50 | 0.360 |
| 0.50 — the √n assumption | 62.42 | 0.470 |
| 0.575 — the competitor's fitted value | 62.02 | 0.510 |
| 0.70 | 61.55 | 0.573 |

For fixed c the model is linear in the other two parameters, so each row is an exact least-squares solution rather than an optimiser's stopping point.

Fitting all three parameters freely returns `c = 0.000` and `A = 16431` — the degenerate direction in which the curve flattens to a constant and the asymptote runs to infinity. That is not an exponent estimate; it is the optimiser reporting that the data does not constrain one. Profiling properly, the 95% region for c is **\[0.05, 0.40\]** and the implied ceiling spans **\[63.2, 90.9\]**. A ceiling of 90.9 is impossible on a problem whose oracle — scored at the true break with the true break type — sits near 78.

> **Six points over a 16× range cannot locate an asymptote.** The original 64.19 was not a measurement that later proved wrong. It was a number produced by a procedure that could not have produced a reliable one, from a curve that was independently defective. Its agreement with a competitor's 64.34 was coincidence dressed as replication, and it was published as this project's central result.

What the rebuilt curve does support is interpolation near the measured points, where no asymptote is involved. Going from 8,000 training series to 10,000 is worth **+0.11 to +0.27** across every plausible exponent; 10,000 to 20,000 is worth **+0.24 to +0.75**. Those are stable because they are local.

One further caution for anyone fitting this. The leave-one-out check — fit the first k points, predict the next — **undershoots at every k and every exponent**, by +0.19 to +0.97. Curves in this family systematically underpredict the next point within the measured range, which means their extrapolations beyond it are not merely uncertain but biased in a direction the fit does not disclose.

The practical position is unchanged and never depended on the ceiling: candM scores 61.95 against a harness reading 61.508 at n = 8,000, and every defect in this document returned nothing. What is gone is the claim to know where the problem ends.

Ledger

## Every candidate, and how it ended

| Candidate | Effect | Interval / note | Basis | Verdict |
| --- | --- | --- | --- | --- |
| Shiryaev–Roberts features | +0.203 | flips to −0.167 on disjoint half | measured | retracted |
| PIT tail channels | +0.168 | \[−0.050, +0.361\] | measured | not shown |
| rolling min/max | +0.149 | \[−0.115, +0.426\] | measured | not shown |
| omnibus PIT (AD/CvM/KS/energy) | +0.016 | \[−0.165, +0.213\] | measured | flat |
| within-step ranking objective | −0.04 | lambdarank, t-groups | non-measurement | dead |
| shrunk (Newey–West) null | −0.20 | cloud, below its own noise | non-measurement | undetermined |
| per-series calibration | −0.86 to −4.5 | four independent constructions | diagnostic | dead |
| history conditioning | −1.277 | \[−2.032, −0.477\] | measured | dead |
| augmentation by re-partitioning | −1.98 | \[−3.44, −0.50\] | measured | dead |
| feature-bank reduction | −0.09 to −1.84 | monotone in cut depth | measured | dead |
| capacity reduction (6 axes) | all negative | leaves, min-leaf, L2, sampling | non-measurement | dead |
| change-point localisation | −1.33 | oracle window vs fixed grid | diagnostic | confounded |
| training on generated series | −1.42 | −2.0 adjusted for training volume | measured | dead |
| within-online contrast | +0.010 | read +0.641 until a lookahead leak was removed | measured | dead |
| GRU, independent model class | +0.069 | 57.5 standalone, within-t corr 0.501 | measured | not shown |
| GRU stacked on the GBM score | +0.095 | \[−0.028, +0.213\]; both disjoint halves positive | measured | not shown |
| diagonal state-space model (LRU) | +0.143 | +0.215 before the blend weight was fitted out-of-sample | measured | not shown |
| within-t pairwise logistic objective | −0.006 | CI \[−0.212, +0.208\], paired on identical folds/rows; pointwise loss already the metric's surrogate | measured | flat |
| ExtraTrees on rank-gauss inputs | +0.010 | CI \[−0.111, +0.142\] over the raw-input forest; locally identical | measured | not shown |
| second-stage GBM on the narrow substrate's score | −0.900 | CI \[−1.354, −0.439\]; \~0.3 of it is the harness (ties, double-blend), the rest a learned t-offset the metric already balances | measured | dead |
| random-projection control, 140 cols (SR increment) | +0.526 | CI \[+0.268, +0.771\]; equals the HOSVD projection's +0.58 — width alone governs absorption | measured | diagnostic |
| 140-col projection + SR (candSUB, #28) | +0.455 local / **−0.21 cloud** | run as a measurement outside the ship rule; second structural reversal | measured · cloud pair | dead |
| 140-col projection + SR + four repairs vs candM (the substrate endpoint) | +0.098 | CI \[−0.486, +0.654\]; halves split; repairs alone −0.357; ship bar fixed in advance not met | measured | not shown |
| 404-column stack (aggregate + calibrated SR) vs the bank | +0.48 at 5k / **-0.076** at 8k | learning-curve crossover; deployment size favours the bank; no read spent | measured | not shown |
| ExtraTrees leaf 20 (candT2, #27) | +0.574 | never run on the cloud after candT read −0.37 | measured | dead |
| ExtraTrees blend, second model class (candT, #26) | +0.399 local / **−0.37 cloud** | cleared the full local rule; 61.58 vs 61.95 on 10,000 test series | measured · cloud pair | dead |
| 16-model ensemble (cloud) | +0.01 | predicted +0.03 locally before submission; 61.95 → 61.96 | measured · cloud pair | dead |
| calibrated two-channel SR | +0.087 | CI \[−0.155, +0.302\] at n=10,000; sign holds on both halves, B excludes zero | measured | not shown |
| composed whitening stream (AR12 + GARCH, in place) | +0.128 | CI \[−0.102, +0.384\]; predicted +0.1 to +0.3 before building | measured | not shown |
| window-axis aggregation | −0.007 | 384 aggregates score 60.04 alone, add nothing | measured | dead |

Effects in TS-AUC points. **Basis** separates what this project actually measured from what it once recorded as an answer: *measured* = paired bootstrap interval at n = 10,000 out of fold (or a cloud read called in advance); *non-measurement* = judged on the single 2,500-series split of the early phase, whose paired standard error was about 0.3 and which later proved a 2.55 SD outlier, or read on the cloud below its ±0.19 resolution, or never given an interval — these rows carry a sign, not a result; *diagnostic* = an oracle or confounded construction that was never a candidate. "Not shown" marks a measured positive whose interval includes zero, distinct from a measured negative.

Method

## What would have been done differently

**Fix the instrument before generating candidates.** Roughly twenty candidates were judged on a harness that could not resolve them. That is not a series of wrong answers; it is a series of non-answers that were recorded as answers.

**Require disjoint-sample replication, not a re-run.** Re-running with fresh folds over the same series varies only fold noise and produces false reassurance. It did here.

**Budget for multiplicity from the first candidate.** With \~30 candidates and a per-estimate standard error near 0.10, a +0.20 winner is the null's expected maximum. Any single-comparison interval is the wrong yardstick once a search is under way.

**Distinguish a defect from a cost.** Feature-construction noise was measured precisely and correctly, and removing it bought nothing. A defect is worth fixing only when the path from defect to metric has itself been measured.

Post-mortem

## The false positive had a diagnosable cause, and fixing it was worth a tenth of a point

A competitor reading the sign flip above proposed a specific cause rather than dismissing it as noise: the alternative family was probably placed above the bulk of real breaks, so the likelihood ratio would be driven entirely by whichever half of the corpus held the few large-amplitude ones — which is precisely a half-to-half sign flip. He had the same bug and named the fix. The alternative grid had never been calibrated against anything; it was chosen as a plausible range.

Measuring the break-amplitude distribution on all 10,000 training series — 3,922 breaks with at least 60 usable points either side — confirmed it, and independently reproduced his three channels to within about 15%:

| channel | his median | here | his p90 | here |
| --- | --- | --- | --- | --- |
| scale \|log σpost/σpre\| | 0.109 | 0.094 | 0.404 | 0.345 |
| mean shift | 0.064 | 0.044 | 0.211 | 0.163 |
| dependence Δautocorrelation | 0.075 | 0.057 | 0.208 | 0.168 |

Two pipelines, different residualisation, same corpus. The offset is uniform across all three channels, which is what a residualisation difference looks like.

Fitting a Beta by maximum likelihood to the PIT of post-break residuals against the pre-break residual ECDF located two defects:

- The nearest of the nine alternatives sat **0.212** from uniform in (a, b) while the median real break sits at **0.133** — above **55%** of real breaks.
- **corr(á, b́) at true breaks is 0.997** and median |a−b| is 0.006, against 0.40–0.50 for the four asymmetric members. **0.1%** of breaks carry that much asymmetry: nearly half the mixture was aimed at a phenomenon this data does not contain, diluting the rest by log(9/5).

That is a third independent line on the absent mean shift — his mean channel reads 0.507 standalone, the matched-window oracle found nothing, and the fitted Beta is symmetric to three decimals.

The rebuild dropped the four dead members, placed eight symmetric members at the measured per-side quantiles, and added the channel the construction had never had: a Beta density on the PIT of a residual is a *marginal* alternative and can see a dependence change only through what it does to the marginal, so a conditional AR(1) channel was added and emitted separately rather than summed. The result inverts the original's failure mode:

|  | n | base | + calibrated SR | Δ | 95% paired CI |
| --- | --- | --- | --- | --- | --- |
| full corpus | 10,000 | 61.508 | 61.595 | +0.087 | \[−0.155, +0.302\] |
| disjoint half A | 5,000 | 60.645 | 60.858 | +0.213 | \[−0.128, +0.552\] |
| disjoint half B | 5,000 | 61.031 | 61.366 | +0.335 | \[+0.087, +0.664\] |

The original block flipped sign across these same two halves. The rebuild holds its sign on both, and half B excludes zero.

**The failure mode changed, and that is the result.** The original was unstable — it reversed sign on independent data, which is what an alternative family placed above the bulk of real breaks does when the likelihood ratio is carried by whichever half holds the few large-amplitude ones. The rebuild is stable and merely small: both halves positive, one excluding zero, and a full-corpus estimate too fine for the instrument to resolve. Those are different diagnoses, and the second one confirms the first was correctly identified. The prior-placement explanation predicted exactly this change before the rebuild was measured.

It still does not ship, because the standing rule requires the interval to be clear of zero *at the full corpus*, and there it is not. The half estimates are larger than the full one for a reason that is visible in the table: both halves train on 4,000 series per fold against 8,000, and their bases are correspondingly weaker at 60.6 and 61.0 against 61.5. A block adds more to a bank that is less well fit. At the full corpus more of it is absorbed, and the full corpus is what the leaderboard trains on — so the halves overstate what shipping it would return. All three intervals overlap heavily and are consistent with a true effect near +0.1, which is below this instrument's resolution of ±0.19 and below the cloud's, meaning a submission spent reading it could not confirm it either.

Two premises were checked rather than copied, and neither transferred. His τ-weighting correction, `log(m − mprev)`, fixes a geometric grid of suffix lengths; the recursion `Rt = (1 + Rt−1)Λt` expands to a unit-weight sum over every changepoint location and is already the exact uniform-over-τ mixture, so the fix is a no-op here. His rule against summing channels was already satisfied — but only on the amplitude axis, which is not what he meant.

> **A candidate that fails for an identified reason is a better result than one that merely fails to replicate.** The defect was real, the fix was correct, and the effect at this corpus size is a tenth of a point. His calibrated block is worth +0.51 on a 119-column representation with no absorption capacity; the same correction on a 1,728-column bank returns +0.087. That is the eighth instance.

Selection

## The public sample's own noise, measured directly

A public score is a model's true expected score plus a deviation specific to the fixed 10,000-series public sample. For a deterministic model that deviation is constant across re-runs, but it varies across models — so the way to measure it is to score several models of *identical expected quality* and take their spread. Four builds of candM differing only in the seed of the column-subset draw were made for that purpose; all four are read:

seed 11 · candM**61.95**the read on the leaderboard

seed 101 · #22**61.86**

seed 303 · #24**61.86**

seed 202 · #23**61.89**

Standard deviation **0.042**, 95% interval \[0.024, 0.158\]. The implied inflation from picking the best of N submissions on this sample: **+0.09 at N = 30, +0.11 at N = 100, +0.12 at N = 200**; even at the interval's top, max-of-100 is +0.40. No one reaches the 64.6–65.8 band on that, and several competitors reach it in eleven to fifty submissions. **That band is method.** A smaller consequence: candM's 61.95 is the maximum of four equal-quality draws and carries about +0.06 of luck; the family's expected public score is 61.89.

Model class

## The first candidate to clear the bar was not a feature. It was a second learner — and it did not transfer.

Every candidate above changed what the model was shown. This one changed what looked at it. Twelve LightGBM configurations had already been measured as twelve readings of the same thing — sixteen models against twelve bought +0.01 on the cloud. A competitor at 62.63 runs three model classes, and his +0.0007 for further capacity was measured on top of those three, so it says a fourth adds nothing to three, not that three equal one.

ExtraTrees on the identical 1,728-column matrix, same folds, same row draw, trained on a third of each fold's rows in twelve minutes:

|  | TS-AUC | within-t corr. with the GBM |
| --- | --- | --- |
| GBM, 12-config ensemble | 61.508 | — |
| ExtraTrees, raw | 61.595 | 0.813 Pearson · 0.767 Spearman |
| ExtraTrees, temporally blended | 61.492 | 0.826 Pearson · 0.786 Spearman |

Correlation is measured within each step t across alive series, the frame the metric scores in, and weighted by npos·nneg as the metric is.

A correlation of 0.83 at equal strength is where the blend arithmetic turns over: above 0.85 nothing is recoverable regardless of standalone score. The rule fixed in advance was to report the correlation first and stop there if it was high — not to fit weights and see whether it looked good anyway. It was not high. So the weights were fitted on the half they do not score, in both directions:

| scheme | fit A → score B | fit B → score A | cross-fitted, n = 10,000 | 95% paired CI | selection effect |
| --- | --- | --- | --- | --- | --- |
| probability mix, w ≈ 0.6 | +0.526 | +0.259 | **+0.399** | \[+0.156, +0.658\] | +0.007 |
| global-rank mix, w ≈ 0.5 | +0.493 | +0.280 | **+0.380** | \[+0.124, +0.654\] | +0.018 |

No in-sample weight anywhere in the scored numbers. Falsified by either half at or below zero, or by the interval including zero. Neither happened.

> **This is the KEEP that thirty feature candidates never produced.** It is consistent with everything measured about the bank rather than in tension with it: the information was there and redundant, and a second inductive bias extracts a different projection of it than any amount of the first. The cloud will return less — every prior local→cloud offset says so — but this is the first candidate whose local number was earned under the full rule, so the cloud read is a measurement of the offset rather than of the candidate.

Forest size is already saturated: 400 trees on the same rows and folds moves the cross-fitted gain from +0.399 to +0.422, CI \[+0.184, +0.683\] — two hundredths for twice the trees. The increment came from the second inductive bias, not from capacity.

**Leaf size is the lever that moves.** Holding trees at 200, the minimum leaf was swept after the fact and the sweep was pre-registered: three levels, a promotion bar of +0.55 set before the first ran, and any pick-the-best treated as the selection it is.

| min leaf | ET standalone | corr. with GBM | cross-fitted blend | 95% CI |
| --- | --- | --- | --- | --- |
| 800 | 61.19 | 0.785 | +0.313 | \[+0.066, +0.562\] |
| 200 — shipped in candT | 61.49 | 0.826 | +0.399 | \[+0.156, +0.658\] |
| 50 | 61.81 | 0.847 | +0.532 | \[+0.235, +0.826\] |
| 20 — shipped in candT2 | 61.89 | 0.847 | +0.574 | \[+0.289, +0.874\] |
| 200, max_features 0.15 | 61.80 | 0.864 | +0.496 | \[+0.217, +0.798\] |

Monotone across four levels of leaf size; from leaf 50 down the ExtraTrees alone outscores the 12-config GBM on a third of the rows. Correlation rose with shrinking leaves and then stopped at 0.847; widening the per-split feature draw instead pushed it past 0.85 for a smaller gain.

Leaf 50 landed under the +0.55 bar and was not promoted on that number. What promoted it was the stricter test: the *increment over candT's own cross-fitted blend*, paired series by series, **+0.133, CI \[+0.051, +0.226\]**, both disjoint halves positive. That is the same rule every other verdict in this document was held to, applied to a difference between two keeps rather than between a keep and the baseline. Leaf 20 then promoted over candT by the same test (+0.175, CI \[+0.042, +0.305\]); its increment over leaf 50 is +0.042 with a CI spanning zero and both halves positive, and the tie-breaker written down before that test ran said to ship it. The two are indistinguishable; the rule, not the point estimate, chose. It shipped as candT2: the same twelve GBM configurations, a 4.4-million-node flattened forest, and a 0.6 weight, with the training path executed end to end and the determinism check passed before the push. The remaining axis, rows, closed the same day: training the forest on half the rows instead of a third leaves the standalone score unchanged to two decimals (61.889 vs 61.887), pushes the correlation to 0.851, and adds +0.018 with the halves splitting in sign. The forest is not data-limited; leaf size was the one lever, and it is spent where the correlation reaches the ceiling.

**A third class did not add a second increment.** An MLP on the same matrix — logit or rank-gauss inputs, two hidden layers, early-stopped on an inner split drawn by series — reaches 59.4–59.5, two points below either tree model, at a within-t correlation of 0.63 with ExtraTrees and 0.72 with the GBM. Low correlation is only worth something a model is strong enough to cash. Its cross-fitted marginal on top of the two-way blend is **+0.011, CI \[−0.080, +0.108\]**, with the two halves splitting in sign. The model-class axis paid once and closed, which is the same shape the competitor reported: three classes on his stack, a fourth adding +0.0007.

**The one local window onto the test distribution disagreed, and was checked rather than believed or dismissed.** The competition ships 100 test-kind series for local smoke tests. Scored there through the same streaming path, paired on identical series: candM 57.20, candT2 55.30 — the GBM component alone 57.26, the forest alone **53.33**, the blend degrading monotonically with its weight. Paired difference −1.90, CI \[−4.00, +0.28\]. Three explanations were tested. Series-length shift: falsified — training histories span the reduced set's range and the forest's edge is flat across length. Feature-range shift, the mechanism a random-threshold forest is exposed to and a quantile-binned GBM is not: falsified — the reduced set's rows fall in the training distribution's tails at 0.0073 against 0.0071 for a matched training sample. Noise: on 400 random 100-series subsets of the training corpus the same paired difference has sd 1.52, and a value at or below −1.90 occurs **6.5%** of the time under a true +0.5. So the reduced set is a fifth-percentile event with no mechanism behind it — unusual, not decisive — and its resolution for a paired increment is ±1.5, three times the effect being asked about. It is a smoke test for breakage. The 10,000-series cloud read is the measurement of transfer.

> **It read 61.58 against candM's 61.95: −0.37 at n = 10,000, outside the ±0.19 paired resolution.** The blend was trained on the cloud with training forced and scored on its test series. Local +0.40 became cloud −0.37 — the most extreme entry in this project's local→cloud table and the first sign reversal on a candidate that had cleared the full local rule. The reduced set had been right. Two shift mechanisms were tested and falsified; the cause is not identified. What is established is narrower and more useful than a mechanism: a random-threshold forest fitted on these training series beats a quantile-binned GBM out of fold and loses to it on test-kind series, and nothing in the marginal feature distributions shows why. candM — the GBM alone — is the final form. The leaf-20 variant, which leans harder on the forest, was never run.

Shipping it required one engineering step worth recording. Inference in this competition is streaming — one point at a time — so a scikit-learn `predict_proba` on single rows would cost about two milliseconds of interpreter overhead per step, three hours over the test set. The forest is instead flattened into the same node arrays the LightGBM trees already use and scored per step by the same compiled tree walk, with a mean-of-leaves reduction in place of the sigmoid-of-sum. It agrees with scikit-learn to 3×10−16, the streaming and batch paths agree exactly, and the released weights contain only arrays — no library object to version-match.

Structure

## The largest signal in the data is one the harness correctly hides

Series-level context — history length, raw scale, skew, kurtosis, autocorrelation — carries nothing: every covariate scores 50.1–50.9 on its own and correlates with break presence and timing below 0.015. The per-series whitening discarded no cross-sectional signal. But the break time is drawn as a fraction of the online length: corr(τ, T | broken) = 0.64, with τ/T quantiles 0.10 / 0.48 / 0.89. Among series alive at step t, P(broken by t) ≈ t/T.

| score | TS-AUC, training OOF |
| --- | --- |
| candM | 61.51 |
| 1/T alone | 63.12 |
| candM + T prior, weight fitted on the opposite half | **67.79** (+6.29, cross-fitted) |

Above the public leaderboard's top. Usable only if T is observable at inference.

It is not. The competition's scoring runner streams each online value as a single packet over a socket; the user-side iterator yields the next value only after the previous prediction has been returned and raises on any read-ahead; there is no length message. The online length is invisible to the model by construction. That is why the leaderboard's top sits near 66 rather than 68, and it is the correct design — a harness that exposed the online segment as a sized array would be measuring the generator's timing rule instead of detection. Recorded here because it is the largest structural fact about this data found in the project, and because knowing what the protocol protects is part of knowing what the scores mean.

Three checks

## A survival prior, a shift, and a stale cache — each checked, none survived

**The survival prior.** Because τ scales with T, surviving to step t is evidence about T, and a hazard P(τ ≤ t | T ≥ t) rises from 0.003 to 0.50 across the online segment. The proposal was that this prior, unusable directly, *interacts* with the evidence. It does not: it is a function of t alone, the metric ranks within t, and the temporal blend is linear, so at inference it is rank-neutral to four decimals (Δ = +0.0000, also at three times the logit). Used as a training offset it **hurts**: −0.461, CI \[−0.819, −0.101\] — the pair weights already balance every step, and forcing the offset distorts the fit. Closed on both channels.

**A train/test shift.** The largest local→cloud disagreement in the project (+0.40 to −0.37) invited the reading that the public set differs from training in a way only a second model class was sensitive to. A discriminator between training rows and the 100 public-test series' rows, split by series, scored **0.975** — with every top feature in one block. That was an artefact, and a precise one: the training rows came from a float16 cache and the test rows from a live computation; that block's values sit in the tens, where float16 spacing is 0.03–0.06, and a tree separates lattice-rounded from unrounded values trivially. With training rows computed live the discriminator reads **0.523**. No shift is detectable in the feature space.

**A stale cache.** For about two hours the quantisation was misread as the cache being out of date with the shipped code, which would have meant every local number since the cache was built had been scored on features the cloud never sees. Rebuilding that block live for all five million rows and re-running the model: identical in every column, and the out-of-fold predictions **bit-identical**. The instrument is intact. The misreading is kept here because it was published to the working record before it was checked, and the check is the point.

**Two cheap recoveries, both informative as negatives.** ExtraTrees refitted on rank-gauss inputs — the test of whether raw-threshold geometry was what failed to transfer — is locally indistinguishable from the raw-input forest: 61.887 standalone in both cases, increment **+0.010, CI \[−0.111, +0.142\]**. Whatever reversed on the cloud is not visible to a local instrument as a threshold effect. And the objective axis, closed earlier on a lambdarank attempt that carried position discounts the task does not want, was re-opened with the loss that matches the metric exactly — within-t pairwise logistic over (positive, negative) pairs at the same step: **−0.006, CI \[−0.212, +0.208\]** against the pointwise pair-weighted logloss on identical folds and rows. The pointwise loss already is the metric's surrogate; the axis is now closed on a measurement rather than a mismatch.

> **The ExtraTrees reversal remains unexplained.** What is now established is what it is not: not a feature-space shift, not a cache artefact, not series length, not feature range. The honest residual is that a random-threshold forest fitted on these training series beats a quantile-binned GBM out of fold and loses to it on test-kind series, for a reason nothing in the marginal or joint feature distributions shows.

Open question

## Bank width may be costing us, not merely failing to help

The sharpest quantitative statement of absorption in this document is not any of the eight defects. It is a single paired comparison across two pipelines: a competitor's calibrated Bayes/SR block is worth **+0.51** on his 119-column representation; the identical correction — same measured defect, same calibrated fix, same conditional AR(1) channel — returns **+0.087** on this 1,728-column bank. Same defect, same fix, **six times smaller on the wider bank.**

Read one way, that is absorption doing what it has done seven times before. Read the other way, it says a narrow representation retains the capacity to be *repaired*, and a wide one has spent that capacity on redundancy. If so, width is not neutral: it forecloses the class of improvement that has been reachable for him and unreachable here.

It was then measured directly. The same calibrated 20-column block was added to three bases cut from the same cache and scored on the same folds:

| base | columns | base alone | + calibrated SR | increment | 95% CI |
| --- | --- | --- | --- | --- | --- |
| one channel, eight windows | 8 | 51.46 | 60.08 | **+8.62** | \[+7.64, +9.61\] |
| one stream, 16 channels × 8 windows | 128 | 59.09 | 60.84 | **+1.75** | \[+1.34, +2.22\] |
| the full bank | 1,728 | 61.51 | 61.60 | +0.09 | \[−0.16, +0.29\] |

Monotone, with non-overlapping intervals; the sign of the pre-registered prediction held. The 8-column row mostly measures the block's own standalone strength on a base that is nearly useless; the 128-column row is the meaningful one. Note the level after repair: 60.84 on 128 columns is still below the bank alone. Width forecloses repair — and width also earns its 61.5 before any repair is offered.

This is recorded as an open question rather than a candidate because it is not actionable in the time remaining — testing it means rebuilding the representation narrow and re-deriving every block. It is the finding that would decide the design if this project were started over.

Unresolved

## One disagreement that did not dissolve

Two pipelines measured which break types carry the signal and did not agree. His decomposition: dependence 54%, volatility 24%, tails 11%, mean 8%, variance 3%. This project's channel ablations put variance-family channels first and find mean shifts absent entirely.

Only the mean-shift row agrees, and it agrees strongly — both find it near-worthless. The dependence/variance inversion is the live disagreement. The obvious dissolution is that the two are labelling the same phenomenon differently: a change in AR coefficients rewrites the unconditional variance, so a variance-sensitive channel would fire on a dependence break and be credited to variance. That was simulated directly — AR coefficient shifts at fixed innovation scale, then measuring what each channel picks up. **It did not reproduce the inversion.** The channels separate the two cases cleanly enough that relabelling cannot account for a 54-vs-3 split.

So it stands unresolved, and it is the most interesting open item left. Either the attributions are measuring different things (his over break-type strata of a synthetic generator, these over feature-channel ablations on real series), or one pipeline sees something the other genuinely does not. It is stated here unreconciled rather than papered over, because a resolution would point at exactly the kind of representational difference the ceiling analysis says is the only thing left that matters.

The swing

## Nine repairs as inventory: the theory held, and the bank still won

If absorption is a property of width, then the repairs that returned nothing on 1,728 columns were not failures — they were corrections applied to a substrate that could not hold them, and on a narrow representation they are inventory. That is the one path in the project with a number attached above +1, and it was run as a gated program with the stopping rule written first: one pre-registered gate on the 384-column window-axis aggregate, and if it returned ≤ +0.15 the theory was dead and nothing else would be tried.

| step | stack | TS-AUC | increment | 95% CI | halves | rule |
| --- | --- | --- | --- | --- | --- | --- |
| gate (NFOLD=5) | agg + SR | 61.43 | **+1.39** | \[+1.00, +1.74\] | +1.29 / +1.49 | clears |
| replicate (NFOLD=2) | agg + SR | 61.05 | **+1.56** | \[+1.18, +1.95\] | +1.39 / +1.73 | clears |
| repair 2 | + reference-frame drift | 61.03 | −0.03 | \[−0.49, +0.35\] | −0.35 / +0.30 | drop |
| repair 3 | + PIT tail channels | 61.17 | +0.12 | \[−0.10, +0.29\] | +0.10 / +0.14 | drop — stop |

The gate cleared by nearly three times its prediction, replicated on a second fold assignment, and the two remaining deployable repairs added nothing even on a base with no absorption to blame. Two consecutive drops ended the program by rule.

The final stack, 404 columns, then faced the bank it was meant to replace, paired on identical folds — and the answer depended on how much data each model was trained on:

| training series per model | wide bank | 404-column stack | stack − bank | 95% CI |
| --- | --- | --- | --- | --- |
| 5,000 (NFOLD=2) | 60.57 | 61.05 | **+0.48** | \[+0.03, +1.01\] |
| 8,000 (NFOLD=5) | 61.51 | 61.43 | **-0.076** | \[-0.546, +0.451\] |

A learning-curve crossover. From 5,000 to 8,000 training series the stack gains +0.38 and the bank gains +0.94. The deployed model trains on 10,000.

> **The theory held and the bank still won.** Absorption is a property of width — the same twenty columns are worth +1.56 on 384 and +0.09 on 1,728 — and a narrow model with two repairs reaches the bank's level. But width's advantage grows with training size, which is precisely the regime the competition is scored in, and under the rule fixed before the program ran — beat the bank by more than a cloud read can miss, at deployment-like training size — the swing does not clear. No read was spent. What remains is a cleaner statement of the open question than the one it started from: width forecloses repair, and width earns its score by being data-hungry in a corpus large enough to feed it.

The substrate

## A 140-column projection keeps the bank's level and loses its absorption

The swing above used a hand-designed 384-column collapse. The principled version is a mode-wise projection of the 6×16×8×2 windowed tensor — two stream components, seven channel components, four window components, both emissions — plus truncated projections of the two recursive blocks: **140 columns**, every factor and scaler fitted on the training folds only, with the leak assertion in code. Two stream components carry 92% of the stream-mode variance, which is what "six streams are substitutes" looks like in a covariance matrix.

| comparison, 8,000 training series per model | Δ | 95% CI | halves |
| --- | --- | --- | --- |
| 140-column substrate alone vs the 1,728-column bank | −0.125 | \[−0.641, +0.377\] | −0.23 / −0.02 |
| calibrated SR appended to the substrate (the gate) | **+0.580** | \[+0.322, +0.864\] | +0.68 / +0.48 |
| substrate + SR vs the bank | **+0.455** | \[−0.010, +1.002\] | +0.45 / +0.46 |

The substrate scores within 0.13 of the bank on 8% of its columns — and accepts the same repair that the bank absorbs: +0.58 here, +0.09 there.

A second, narrower projection — one stream component, eight channel, three window, both emissions, with the recursive blocks cut to twelve and four: **64 columns** — scores 61.00 alone and takes the same block at **+0.70, CI \[+0.40, +1.00\]**, halves +0.84 / +0.56. That puts four points on one curve:

| representation | columns | alone | + calibrated SR | increment | 95% CI |
| --- | --- | --- | --- | --- | --- |
| the full bank | 1,728 | 61.51 | 61.60 | +0.09 | \[−0.16, +0.29\] |
| hand-built window-axis aggregate | 384 | 60.04 | 61.43 | +1.39 | \[+1.00, +1.74\] |
| mode-wise projection, 2·7·4·2 | 140 | 61.38 | 61.96 | +0.58 | \[+0.32, +0.86\] |
| mode-wise projection, 1·8·3·2 | 64 | 61.00 | 61.70 | +0.70 | \[+0.40, +1.00\] |
| composed AR(12)+GARCH stream, no projection | 448 | 61.04 | 61.33 | +0.30 | \[+0.09, +0.52\] |
| **random Gaussian projection — the control** | 140 | 61.18 | 61.71 | **+0.53** | \[+0.27, +0.77\] |

All at 8,000 training series per model on identical folds. Six representations, one of them a structureless control at the principled projection's width. The increment is monotone in column count; the control matches the projection.

The control was pre-registered with its reading written first: if a random projection to 140 columns accepted the repair as well as the mode-wise one, then the tensor structure added nothing and width alone was the story. It did — +0.53 against +0.58, the same number. **Absorption capacity is a function of how many columns a model has, not of what they mean.** What the principled projection buys is level, not repairability: 61.38 against 61.18 alone, +0.46 against +0.20 over the bank once repaired. That is a cleaner statement than the project's general finding started with, and it was reached by running the experiment that could have overturned it.

One more thing was tried on the substrate because absorption was absent there: a second-stage model on its own out-of-fold score and that score's running summaries. It lost **−0.90, CI \[−1.35, −0.44\]**. Part of that is the instrument — a tree's piecewise-constant output creates ties the metric scores at half credit, worth about 0.3 on a pass-through — and the rest is a step-index column that let the second stage learn a time-only offset the metric's pair weights already balance, the same mechanism that made a survival prior read −0.46 as a training offset. Stacking closes on a measurement.

The prediction written before the first gate ran was that a projection this close to the bank's level would also retain its absorption, and read about +0.09. That was wrong, and it is recorded as wrong: level and absorption come apart. A representation can carry the bank's score without carrying its redundancy. The final endpoint — the substrate with every deployable repair, in one comparison against the shipped model, under a bar fixed in advance — then ran:

| comparison, 8,000 training series per model | Δ | 95% CI | halves |
| --- | --- | --- | --- |
| 140-col substrate + SR vs the shipped model | +0.455 | \[−0.010, +1.002\] | +0.45 / +0.46 |
| + the four remaining deployable repairs (336 cols) — **the endpoint** | **+0.098** | \[−0.486, +0.654\] | −0.28 / +0.48 |
| the four repairs' own contribution | **−0.357** | \[−0.823, +0.163\] | −0.73 / +0.02 |

Ship condition: point ≥ +0.40, interval lower bound above zero, both halves positive. Failed on all three. Nothing was built and nothing was pushed.

> **The repairs were not inventory. One of them was.** The calibrated block transfers to every narrow substrate tried; the four uncalibrated blocks, stacked on a 140-column core, subtract a third of a point — they reintroduce width without the bank's data-hungry compensation, and the endpoint lands back where the bank already is. On the 384-column aggregate the same blocks had added nothing; on a projection they hurt. Absorption is a property of width, established four ways; so, it turns out, is the cost of width on a substrate that lacks the data to pay for it. The substrate with the one good repair, at +0.455 with its interval touching zero, is recorded as what a different pre-registration would have shipped — and was not promoted, because the bar was set to survive a local→cloud shrinkage that had already reversed one structural change in this project. It was then run anyway, as a measurement rather than a submission, once the quota had nothing else to do: trained on the cloud with training forced, it read **61.74 against candM's 61.95**. The second structural change to reverse. Local +0.455 became cloud −0.21, on a 100-series smoke test that had shown −0.4 — the right sign, again, at a resolution too coarse to act on.

Two structural changes that cleared or nearly cleared every local rule have now reversed on the 10,000 test-kind series, for mechanisms that four separate tests could not find in the feature marginals. That converts a suspicion into a measured property of the instrument: out-of-fold evaluation on the training corpus rewards structural changes the public test set does not. It is also the sharpest explanation available for why the leaders' method is invisible from here — anything this pipeline can measure locally is, on the evidence, the kind of thing that does not carry.

Why they reverse

## The instrument is three times less precise for structural changes than it reports

Two structural changes cleared or nearly cleared the local rule and reversed on the public set: +0.40 to −0.37, +0.455 to −0.21. Before trying anything else, the reversal itself was investigated with what was on disk.

**It is not a shift in the features.** A series-level discriminator between training rows and the 100 labelled public series reads 0.523 on the bank; the repair block's twenty columns differ between the two by a Kolmogorov–Smirnov statistic of at most 0.057; the reversed models weight the same feature blocks as the shipped one, split for split.

**It is not a shift in the breaks.** On those 100 labelled public series the break rate is 0.53 against 0.50; the median scale amplitude is 0.088 against 0.094, inside what fifty-break subsamples of training produce, \[0.061, 0.139\]; mean shift, dependence change, break position τ/T, online and history lengths all sit inside the training ranges. The public series come from the same generator.

**What is left is variance the instrument cannot see.** Every interval in this document is a paired bootstrap over series *within one corpus*; it conditions on that corpus. A structural change — a different learner, a different representation — carries an additional component of variance *across* corpora that resampling within one cannot estimate. Two changes near +0.4 locally reading −0.2 to −0.4 on a second 10,000-series draw put that component's standard deviation near 0.4. For structural changes the paired resolution is therefore about ±0.6, not the ±0.19 quoted throughout, and a local gain would need to be near +0.8 to +1.0, interval clear, before it deserved a read. Nothing this project produced exceeded +0.6, and the width curve says nothing on this representation can.

> **The instrument's stated resolution was correct for feature changes and wrong by a factor of three for structural ones.** That is the mechanism behind both reversals, it is why "another substrate" is not an experiment but another draw from the same process, and it is the third bound stated in the verdict below, now with its size measured.

Verdict

## Bounded before it started, three independent ways

This project set out to move a leaderboard score and produced, instead, a measurement of why it could not. Three bounds, each established separately, each sufficient on its own.

**The instrument cannot resolve the effects available.** Paired resolution is ±0.19 at n = 10,000 out of fold and roughly ±0.19 on a cloud read; the early 2,500-series split was ±0.6 to ±1.2 and later proved a 2.55 SD outlier. Every effect this representation still has on offer is between +0.05 and +0.3. Thirty feature candidates produced one significant result, and it was the null's expected maximum.

**The representation absorbs every repair.** Nine measured defects, each with a fix built and validated, returned approximately nothing on 1,728 columns — and the same fix returned +1.75 on 128 columns and +0.51 on a competitor's 119. Absorption is not a failure of any one correction; it is a property of width, and width also earns the score the narrow bases cannot reach.

**The task destroys most of the signal by construction.** Integrating over every online step, including the ones before a break can be seen, costs 31% of this model's excess over chance and about 82% of a stronger oracle's. Break-type knowledge converts to exactly zero. The largest structural signal in the data — the break time's dependence on the online length, worth six points — is correctly invisible to any causal detector.

The submission that stands is the GBM alone, retrained end to end on the organisers' hardware with training forced and scoring **61.95** — the same number its pushed weights had read, which is the reproducibility requirement met by construction rather than by argument. Its training took 1h45m and its inference 4h31m; the same inference step had earlier taken 2h13m on a different machine, a two-fold spread that cost two runs to learn.

> **None of these three is a property of the effort, and any one of them would have bounded the outcome alone.** What the project could produce was a clean account of the bounds, held to a standard under which its own headline result was withdrawn and its only keep reversed on the measurement that counts. That account is the deliverable.

Handover

## For whoever continues this

The submission that stands is #25: twelve LightGBM configurations on the 1,728-column bank, 61.95 on the public set, retrained end to end on the organisers' hardware. Its weights, code and every experimental path (all switched off by default) are in `sub/`; the archived candidates and every out-of-fold score used in this document are in `ref/cache/`; the dated operational record is `STATUS.md`, and `HANDOVER.md` maps each result to the script and artefact behind it.

**What not to repeat.** Features on this bank are absorbed; nine measured defects and four repairs say so. A narrower substrate takes repairs and cannot be repaired past the bank at the corpus size that exists. A second learner, a survival prior, a pairwise objective, an explicit change-point posterior, a second-stage model, rank-transformed inputs, more trees or leaves or rows — each has a measured zero or a measured negative behind it, listed in the ledger with its basis.

**What to carry.** Breaks here are variance, tail and dependence changes; mean shifts are absent. The public series are the same generator as training on every axis that can be checked. The paired instrument resolves a feature change to ±0.19 and a structural change to about ±0.6, so a structural candidate needs roughly +0.8, interval clear, before a cloud read is worth spending; check it first on the 100 labelled test-kind series, which cannot measure a gain but have twice shown the sign of a loss.

**What is open.** Several competitors reach 64.6–65.8 in eleven to fifty runs, on a method none of these measurements touches. The one concrete lead is a competitor's 119-column recipe, requested and not yet shared. TabPFN as a meta-feature is the one untried axis with a plausible claim to being theirs; it was not started because it could not be built and validated inside the time that remained. Whatever the method is, it lives on an axis this project did not find — and the measurements above say where not to look for it.

Appendix

## Where the external numbers came from

Every competitor figure quoted above — the +0.0003 per column doubling, the 132-column recipe adding +0.0007, the 0.6334 − 1.477/√n learning curve, the directed-test null, the τ-integration factor, the break-type decomposition and the contamination rule — comes from a public forum exchange during the competition, in which two independent pipelines compared ceiling estimates in the open.

That exchange is why three of this document's conclusions are replications rather than single-pipeline results, and it is the reason the ceiling section can claim convergence at all. It cost something to have: publishing measured ceilings hands a direct competitor a map of where not to spend effort. The trade was made deliberately, on the view that a number confirmed from outside is worth more than a number held privately. Nothing in the exchange was taken on trust — each borrowed figure was checked for consistency against this project's own measurements before being quoted, and the one that could not be reconciled is the section immediately above.

**Units.** Every figure is in points of TS‑AUC × 100, confirmed from the scorer: it returns AUC on \[0,1\] and the reporting layer multiplies by 100. So +0.203 here is +0.00203 in AUC, and a competitor's +0.0051 in AUC is +0.51 of these points.

Every figure above is a paired comparison on the same series, computed out-of-fold over the full 10,000-series corpus unless stated otherwise. Intervals are 95% percentile bootstrap over series.