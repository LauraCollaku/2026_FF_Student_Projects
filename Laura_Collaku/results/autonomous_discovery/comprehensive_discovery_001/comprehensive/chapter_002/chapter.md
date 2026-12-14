### Two eclipses, one orbit

An eclipse in an unresolved binary is a loss of **combined light**. The telescope does not have to distinguish two points of light. It has to measure a repeatable dimming as one star crosses in front of the other, and then measure what happens at the opposite conjunction, when the stars exchange foreground and background roles. The two eclipses need not have the same depth, duration, or shape. Nor does the combined light have to be constant between them: distorted stars change their projected area as they orbit, one star can heat the facing side of the other, and surface-brightness structure can break the symmetry of the light curve. [T2009, T2017, T2018]

For RU Ursae Minoris, the supplied record establishes considerably more than the existence of a periodic dip. One campaign obtained \(U\), \(B\), and \(V\) light curves and reported six new times of minimum; a later study reports CCD observations and finds that the **secondary minimum showed different degrees or forms of asymmetry in historical light curves spanning 32 years**. Those are distinct results: the first concerns passband coverage and eclipse timing, the second the reproducibility of an eclipse’s shape. Neither result supplies, in the available abstracts, a numerical depth or duration for either eclipse. [P1, P3]

The system is listed in the SIMBAD archive profile as an eclipsing binary (`EB*`), although the accompanying classification-review record remains unresolved. The archive gives the position as right ascension \(204.7367305^\circ\), declination \(+69.8031028^\circ\), and lists **TIC 153991851** and **Gaia DR3 1686621699950649344** as aliases. These are the identifiers to use when testing survey membership. A TIC identifier does not establish which TESS data products exist, and a Gaia DR3 source identifier does not establish membership in Gaia’s eclipsing-binary catalogue. [A0]

### What the ground-based light-curve record establishes

The three dedicated studies overlap in subject and, potentially, in observing season. They should not be counted as three independent measurements of everything they discuss. The table separates newly reported observations from retrospective analysis and records only the observing details available in the supplied abstracts. [P1–P3]

| Study | New observing coverage documented in the abstract | Detector and passbands documented there | What the study reports |
|---|---|---|---|
| 2001 study [P3] | May and July 1998; March, May, and July 1999 | \(U\), \(B\), and \(V\) passbands; detector not specified in the supplied abstract | Six new observed times of minimum and a proposed ephemeris; multiband light curves used for a model with one relatively small cool spot on the secondary |
| 2006 study [P2] | Observations in 2003; no finer calendar coverage given in the supplied abstract | Detector and passbands not specified | A Wilson–Devinney light-curve solution and a separate analysis of changes in eclipse timing |
| 2008 study [P1] | December 1999 through April 2000, and again in March 2003 | CCD photometry; passbands not specified in the supplied abstract | New photometry and minimum timings, a study of historical light curves over a 32-year interval, and variable asymmetry at secondary minimum |

The supplied abstracts do not name the observing sites, telescopes or photometers, detector models, comparison or check stars, exposure lengths, or point-to-point cadences. An observing month is not an observing log: it does not show how many nights were usable or which parts of the orbit were sampled on each night. The 32-year interval in [P1] is the span of the historical light curves examined, not a claim of continuous coverage. The March 2003 CCD observations in [P1] fall within the year cited by [P2], but the available material does not tell us whether any exposures or timings are shared. Likewise, the search phrase “photoelectric light curves” is not evidence for a particular detector in [P3]. [P1–P3]

#### What is known about each minimum

By convention, the **primary minimum** is the deeper eclipse in the reference light curve used to define the ephemeris; it is usually assigned phase zero. “Primary minimum” names a photometric event. It does not, by itself, tell us which star is more massive or which fills its Roche lobe. The **secondary minimum** is the other eclipse. In an ideal circular orbit it occurs half a cycle later, but a measured flux minimum can shift if the eclipse profile is asymmetric. For RU UMi, [P3] reports six minima but the supplied abstract does not enumerate their times or identify them individually as primary or secondary. [P1] explicitly identifies a changing asymmetry at **secondary** minimum. None of the three supplied abstracts tabulates passband-specific depths, widths, contact times, a measured secondary phase, or whether either eclipse has a resolved interval of totality. [P1–P3, T2009, T2017]

The spot is an **interpretation of the light curves**, not an image of a stellar surface. The 2001 study modeled the curves with a relatively small cool spot on the secondary. The 2008 study found that a variable cool spot on the secondary’s inner, companion-facing hemisphere best represented the light variations in its analyses. A spot can change the light available to be eclipsed and can change the slope on one side of minimum more than the other. That makes the model relevant to both eclipse shape and timing. It does not uniquely establish the spot’s area, temperature, or location, nor does a changing secondary minimum by itself establish unequal maxima outside eclipse. [P1, P3]

### From detector counts to an eclipse profile

#### Differential photometry and the reference level

A ground-based detector records target light, sky background, and instrumental offsets. A CCD exposure can capture the target and nearby reference stars at the same time. A single-channel photoelectric photometer, by contrast, typically measures target, sky, and reference stars in succession; transparency changes between those readings then matter. This is a general distinction between observing methods, not an identification of the detector used in any campaign except the CCD observations explicitly reported in [P1].

Let \(F_{\rm RU}(t)\) and \(F_{\rm c}(t)\) be the background-subtracted count rates, in electrons per second, for RU UMi and a nonvariable comparison star. An instrumental magnitude is \(-2.5\log_{10}F\) plus a zero point, so subtracting the two magnitudes gives

\[
\Delta m(t)=m_{\rm RU}(t)-m_{\rm c}(t)
          =-2.5\log_{10}\!\left[\frac{F_{\rm RU}(t)}{F_{\rm c}(t)}\right].
\]

If a thin cloud multiplies both count rates by the same transmission factor, the factor cancels. It does not cancel if the transmission changes between sequential measurements, or if extinction affects two different stellar spectra differently as their airmass changes. A **check star** tests the stability of the comparison: the check-minus-comparison curve ought to be flat within its errors. In CCD reductions, a weighted ensemble of stable comparison stars can reduce dependence on any single reference. None of these procedures can be assigned to a particular RU UMi campaign without its observing and reduction details. [P1–P3]

An eclipse depth also needs a reference level. Write \(F_{\rm base}(\phi)\) for an estimate of the uneclipsed flux at orbital phase \(\phi\), and \(F_{\min}\) for the flux at the fitted minimum. The fractional depth \(d\) and its equivalent magnitude drop \(\Delta m_{\rm ecl}\) are

\[
d=1-\frac{F_{\min}}{F_{\rm base}},\qquad
\Delta m_{\rm ecl}=-2.5\log_{10}(1-d).
\]

For example, a **hypothetical** 20% flux loss corresponds to \(0.242\) mag. In a strongly modulated binary, measuring down from the brighter of the two orbital maxima is not the same as measuring down from a local model of the uneclipsed light. A useful record states which convention was used and reports, for each eclipse and passband, the depth, mid-eclipse time and time standard, duration or phase width, ingress and egress coverage, and uncertainty. If the shoulders or bottom are missing, a fitted contact time is a model estimate, not a directly observed one. [T2009, T2017]

#### Why the passband matters

A passband determines how much light each star contributes and how much light disappears when part of its disk is hidden. For a photon-counting detector, the count rate can be written, up to a constant collecting-area factor, as

\[
F_{\rm det}\ \propto\
\int S(\lambda)\,\frac{\lambda}{hc}\,
                 f_\lambda(\lambda)\,d\lambda .
\]

Here \(S(\lambda)\) is the dimensionless throughput of the filter, optics, and detector (and atmosphere, when included); \(f_\lambda\) is the incident energy flux per unit wavelength; \(h\) is Planck’s constant; and \(c\) is the speed of light. The factor \(\lambda/(hc)\) converts energy flux to photon flux. To predict an eclipse depth, one evaluates this integral for the combined light outside eclipse and again with the occulted surface contribution removed. [T2004, T2018]

The hotter and cooler components described in the dedicated studies need not contribute in the same ratio in \(U\), \(B\), and \(V\), much less in the broad TESS passband or Gaia \(G\). Limb darkening and spot contrast can also differ by wavelength. A depth difference between a historical \(U\) curve and a modern TESS curve would therefore not, on its own, show that the eclipse evolved; conversely, averaging the passbands together could hide real color information in the [P3] observations. A comparison across epochs needs passband-specific models or like-for-like photometry, with separate allowances for contamination and instrumental normalization. The expected color dependence is physics, not a measurement of RU UMi’s color-dependent eclipse depths from the supplied record. [P1–P3, T2004, T2018]

#### What widths and contact times can tell us

Ingress begins when the projected stellar limbs first touch, and egress ends when they last touch. If one projected disk fits entirely within the other, there are also two interior contacts. Their presence can help break geometric degeneracies. A grazing or poorly sampled eclipse may not reveal them. A flat or rounded bottom alone is not a secure diagnostic: the surface-brightness profile, stellar distortion, exposure integration, and photometric precision all affect its appearance. [T2009, T2017]

The simplest geometry shows why eclipse width cannot be read as a radius. Assume spherical stars in a circular orbit, with radii \(R_1\) and \(R_2\), separation \(a\), and inclination \(i\), where \(i=90^\circ\) is edge-on. Let \(\theta=2\pi(t-t_{\rm conj})/P\) be the orbital angle from conjunction, with \(t\) and the orbital period \(P\) in the same units. The two projected coordinates of the separation can be taken as \(a\sin\theta\) and \(a\cos i\cos\theta\). Squaring and adding gives the projected separation \(s\):

\[
\frac{s^2}{a^2}
   =\sin^2\theta+\cos^2 i\cos^2\theta
   =\cos^2 i+\sin^2 i\sin^2\theta .
\]

Set \(s=R_1+R_2\) at the exterior contacts and define \(r_j=R_j/a\). In this symmetric model the first-to-fourth-contact duration is \(2|\theta|P/(2\pi)\), so

\[
t_{14}=\frac{P}{\pi}\arcsin
  \left(\frac{\sqrt{(r_1+r_2)^2-\cos^2 i}}{\sin i}\right)
\]

when an eclipse with distinct exterior contacts occurs. A corresponding interior-contact duration uses \(|r_1-r_2|\) in place of \(r_1+r_2\), provided the disks reach that separation. Thus a measured width constrains a combination of radii and inclination; it is not a unique solution for either. For a near-contact model such as those proposed for RU UMi, the stars can depart significantly from spheres, so one fits the projected, brightness-weighted shapes rather than applying the spherical formula as a measurement. [P1–P3, T2009, T2017, T2018]

### Finding the orbital clock

#### Folding, period searches, and the window imposed by the observations

A linear ephemeris specifies a reference primary minimum at time \(T_0\) and predicts subsequent primary minima at \(T_0+PE\), where \(E\) is an integer cycle count. The corresponding phase is

\[
\phi(t)=\operatorname{frac}\!\left(\frac{t-T_0}{P}\right),
\qquad 0\leq\phi<1 .
\]

Folding replaces observing date with position in the orbit. It can assemble a complete eclipse from different nights, but it can also turn real changes in eclipse shape into scatter or an apparently smooth average. For RU UMi, the documented variation at secondary minimum is a specific reason to inspect individual seasons before pooling them. Dates also need a common time standard. A published heliocentric Julian date, for example, must not simply be relabeled as a barycentric Julian date on the TDB time scale. The metadata determine what correction can be applied and whether it is justified. [P1, P3]

A period search asks which trial period brings repeatable structure into alignment. A sinusoidal periodogram is good at finding smooth modulation, but narrow eclipses are poorly represented by one sinusoid. A harmonic fit can represent sharper features; a box search can detect brief dimmings; a phase-dispersion test looks for a coherent folded curve without demanding a sinusoid. The strongest numerical peak is a candidate, not a verdict. One should compare folds and residuals at competing periods, keep the original timestamps, and ask whether the same solution predicts eclipse arrivals in a season left out of the fit. [P6, P7]

One reason for competing peaks is the **sampling window**. If a light curve \(x(t)\) is sampled at times \(t_k\) with weights \(w_k\), the weighted Fourier sum is

\[
X_{\rm samp}(f)=\sum_k w_k x(t_k)e^{-2\pi i f t_k}.
\]

For a complex sinusoidal component \(x(t)=A e^{2\pi i f_0t}\), substitution gives \(X_{\rm samp}(f)=A W(f-f_0)\), where \(W(\nu)=\sum_k w_k e^{-2\pi i\nu t_k}\) is the spectral window. Thus a peak in \(W\) away from zero can produce a displaced copy of a true signal peak. With \(t_k\) measured in days, frequencies are in cycles per day. Nightly sampling can produce peaks near integer multiples of one cycle per day, and seasonal gaps can add a finer pattern. In a **hypothetical** nightly data set with \(f_0=1.80\,{\rm d}^{-1}\), the true period is about \(0.556\) d, but first-order daily aliases can appear near \(0.80\) and \(2.80\,{\rm d}^{-1}\), corresponding to \(1.25\) and \(0.357\) d. Those are examples, not candidate periods measured for RU UMi. Its actual window cannot be reconstructed from observing months alone. [P1–P3]

#### How a period search can recover half the orbit

Half-period recovery is a different ambiguity. Even with perfect sampling, if the secondary eclipse is separated from the primary by exactly \(P/2\) and the entire light curve repeats after that interval, photometry alone repeats at \(P/2\). To see how this affects a periodogram, write the true orbital waveform as a Fourier series with terms \(c_n e^{2\pi i n t/P}\). Advancing by half an orbit multiplies the \(n\)-th term by \(e^{\pi i n}=(-1)^n\). Exact half-cycle symmetry therefore removes the odd harmonics, including the component at \(1/P\); a strong peak at \(2/P\) is then physically intelligible. Approximate symmetry merely weakens the odd harmonics, which may be hard to recover in noisy or sparse observations.

A practical test is to take a one-dip candidate period \(p\), refold at \(2p\), and compare alternating minima. Test depth, width, ingress and egress shape, and the neighboring out-of-eclipse flux, preferably within one passband and one season before pooling. An eclipse displaced from half phase also breaks the symmetry. If the photometry is inconclusive, a radial-velocity sequence can show that the stars exchange approaching and receding roles after half an orbit and return to the same configuration only after a full orbit. The changing secondary-eclipse shape in [P1] is a clue that folding RU UMi onto a single repeated minimum could discard information; it is not evidence that any particular survey actually returned \(P/2\). [P1, P3, P6, P7]

#### A period fit is not the same as a clock that never drifts

For eclipse timings, one compares an observed minimum with the time calculated from a chosen ephemeris. If \(P\) changes slowly, \(dT/dE=P(T)\). To first order, \(P(T)\simeq P_0+\dot P(T-T_0)\); substituting the zeroth-order approximation \(T-T_0\simeq P_0 E\) on the right and integrating gives

\[
T(E)\simeq T_0+P_0E+\tfrac12P_0\dot P E^2 .
\]

Here \(T\) and \(P_0\) can both be in days, with \(\dot P\) then expressed in days per day. [P2] reports a period-decrease fit of \(-1.72\times10^{-8}\ {\rm d\,yr^{-1}}\), about \(1.49\) milliseconds less orbital period per year under that fit. [P1] also reports a decreasing period, although the numerical rate is absent from the supplied version of its abstract. The small change per year can accumulate into a measurable displacement of minima across many cycles. It does not provide a catalog-ready ephemeris without \(T_0\), the period at that epoch, the timing convention, and an assessment of how well the model extrapolates. There is also a distinction between the time of conjunction and a minimum estimated by sliding a symmetric template over an asymmetric profile. For RU UMi, primary and secondary timing residuals should be inspected separately before attributing a discrepancy to the orbital clock. [P1–P3]

### Survey membership: four checks, none settled by an abstract

The supplied bibliography links all four survey papers to the object through SIMBAD. It does not include a catalogue row, light curve, or table excerpt showing the exact identifier in any of the four samples. A bibliographic link is a reason to check the table; it is neither a positive match nor a negative result. [A0, P4–P7]

| Study | What the survey actually did | Status for RU UMi in the supplied evidence |
|---|---|---|
| TESS semidetached catalogue [P4] | Used 2-minute observations drawn from the first 67 sectors and fitted two model families, one for each possible Roche-lobe-filling component. The study reports 327 systems assigned to the family with the less massive component filling and three to the other. | **Unverified.** No row keyed to TIC 153991851 is supplied; no fitted geometry, sector, or parameter value from this paper can be attributed to RU UMi here. |
| TESS contact-candidate study [P5] | Trained an autoencoder on synthetic contact-binary curves and used global and local reconstruction scores, period, and magnitude range to select 1,322 candidates. | **Unverified.** No exact candidate row or reconstruction score is supplied. |
| Gaia DR3 eclipsing-binary catalogue [P6] | Searched trial periods and fitted geometric models to cleaned Gaia \(G\)-band light curves, publishing a period and a model ranking for selected sources. | **Unverified.** The Gaia identifier in [A0] is not evidence of a row in the eclipsing-binary table. |
| TESS short-cadence eclipsing-binary catalogue [P7] | Published 4,584 eclipsing binaries from sectors 1–26, with ephemerides and a continuous morphology description based on dimensionality reduction. | **Unverified.** No released entry for TIC 153991851 is supplied, so neither an ephemeris nor a morphology value is established by this record. |

A reproducible check would search the machine-readable tables accompanying [P4] and [P5] and the version associated with [P7] for the exact TIC identifier, then confirm the position or cross-identification where available. Version matters: a record in an expanded catalogue would not necessarily establish membership in the original sectors 1–26 release. For Gaia, the exact-key check is `SELECT * FROM gaiadr3.vari_eclipsing_binary WHERE source_id = 1686621699950649344`. A match in `gaiadr3.gaia_source` alone would answer an astrometric identity question, not the variability-catalogue question. Similarly, an inventory of TESS archive products by TIC identifier and coordinate is a separate check from membership in any of the three TESS studies. None of these lookups is represented here as having returned a result. [A0, P4–P7]

### TESS: how to decide whether a measured eclipse belongs to RU UMi

No sector inventory, calibrated pixel series, or aperture light curve for this target is supplied. The following comparisons describe how to analyze products **if retrieved**, not results for particular RU UMi sectors. The survey time spans in [P4] and [P7] specify their search samples; neither time span specifies this source’s observing sectors or exposure lengths. [A0, P4, P7]

#### Apertures, difference images, and dilution

Begin sector by sector with the calibrated pixels, whether from a target pixel file or a cutout of full-frame images. Compare a pipeline aperture, if available, with a compact aperture centered on the target and a wider aperture that admits more target light but may also admit neighbors. Inspect the sky background and data-quality flags and place catalogued sources on the pixel grid. An aperture that minimizes scatter need not be the aperture that measures the most accurate eclipse depth: a smooth contribution from a bright neighbor can reduce fractional scatter and dilute the eclipse at the same time. A fit to the pixel response of the target and its neighbors can be useful where simple apertures do not separate their contributions.

For a constant contaminant, let \(F_s\) be the target’s locally uneclipsed flux admitted by the aperture, \(F_c\) the admitted contaminating flux, and \(d_s\) the intrinsic fractional eclipse depth. The missing light is \(d_sF_s\), but the flux used for normalization is \(F_s+F_c\). Hence

\[
d_{\rm obs}=d_s\,\frac{F_s}{F_s+F_c}.
\]

For a **hypothetical** aperture in which the target supplies 80% of the admitted light, an intrinsic 20% eclipse is measured as a 16% eclipse. Constant dilution also suppresses fractional orbital modulation. It does not by itself generate an alternating sequence of eclipses; a neighboring *variable* source, however, can contribute its own phase-dependent signal. A useful localization test is to subtract an average in-eclipse image from a matched out-of-eclipse image, after accounting for background and pointing changes. Where is the missing light centered? Repeating the test for primary and secondary eclipse helps distinguish two events on the same target from a blend. Close or unresolved sources and noisy difference images can leave the result inconclusive.

#### Detrending without subtracting the binary

Compare simple aperture flux, the pipeline-corrected product when available, and a reduction that fits the binary signal along with instrumental trends. Pointing changes, scattered light, and discontinuities can create or distort broad variations. Conversely, an aggressive running filter or spline can absorb the genuine curvature between eclipses. Masking eclipses when estimating an instrumental trend protects the sharp dips, but does not automatically protect ellipsoidal variation or unequal maxima. A better test is to fit the instrumental and orbital terms jointly or to demonstrate recovery of an injected orbital waveform through the same reduction. When comparing sectors, retain separate normalizations and contamination estimates. A change in eclipse depth or asymmetry is credible only if it survives reasonable changes of aperture, baseline model, and quality cuts.

#### Cadence is not exposure duration

Cadence is the spacing of samples; exposure duration describes the interval over which one sample averages the signal. Gaps change the sampling window, while averaging changes the waveform even in perfectly regular data. For a contiguous exposure of duration \(\Delta t\) centered at \(t_k\), the model prediction is

\[
\overline{F}_k=\frac{1}{\Delta t}
   \int_{t_k-\Delta t/2}^{t_k+\Delta t/2}F(t)\,dt .
\]

For a sinusoidal term of frequency \(f\), integration multiplies its amplitude by \(\sin(\pi f\Delta t)/(\pi f\Delta t)\), obtained by integrating the sinusoid over a symmetric interval. In the regime \(f\Delta t\ll1\), the effect is small. High harmonics that encode sharp contacts are usually affected sooner than smooth orbital modulation. In a **hypothetical** example, a rectangular dip lasting 12 minutes and removing 20% of the light would appear as an 8% dip in a centered 30-minute exposure: only \(12/30\) of the exposure is spent in the dip. A centered 2-minute exposure wholly inside the dip would recover the full depth. The numbers do not describe RU UMi. They show why a fit to its actual TESS data would need to integrate a model over the documented exposure or coadd intervals, rather than treating every flux value as instantaneous. [P4, P7]

### Gaia: a long time baseline does not guarantee both eclipses were sampled

Gaia’s eclipsing-binary catalogue uses cleaned \(G\)-band light curves. It generates trial periods by three search methods, tests geometric models with up to two Gaussian eclipse terms and a cosine term, and selects among trials with a criterion based on the Bayesian information criterion (BIC). In its usual form, \({\rm BIC}=k\ln N-2\ln\widehat L\), where \(k\) is the number of fitted parameters, \(N\) the number of data points, and \(\widehat L\) the maximum likelihood. For comparable fits to the same observations, the penalty discourages adding parameters simply to fit noise. A selected one-eclipse model can nevertheless mean that the second eclipse was missed or too poorly measured to warrant another component. A pair of fitted Gaussians describes a sampled shape; it is not a solution for the stellar surfaces. The global ranking helps compare fitted catalogue models and is not a probability that a particular Roche lobe is full. [P6]

Gaia visits are sparse and clustered in time. A useful illustration assumes \(N\) visits at independent, uniformly distributed orbital phases, with two disjoint eclipse intervals occupying fractions \(w_1\) and \(w_2\) of an orbit. The probability of missing the secondary eclipse is \((1-w_2)^N\). Inclusion–exclusion gives the probability of hitting both at least once:

\[
1-(1-w_1)^N-(1-w_2)^N+(1-w_1-w_2)^N .
\]

For \(N=40\), \(w_1=0.08\), and \(w_2=0.04\), the shallower or narrower event’s phase interval, here taken to be the secondary’s narrower one, is missed about 20% of the time, and both intervals are hit at least once in about 78% of realizations. A hit need not land near the bottom, and one point does not measure ingress or egress. The example does not use RU UMi’s visit times or widths. Real clustered visits can do better or worse than this simple model, depending on how the visit spacings line up with the orbit.

An object-specific test would obtain the Gaia epoch \(G\) photometry if available, fold its valid observations at both the ground-based ephemeris and any catalogue period, and show the **individual** points and their errors. Count distinct visits on both shoulders and near the bottom of each eclipse. Compare the longest gaps in phase, not just the number of data points. A particularly revealing control is to sample a dense, passband-appropriate reference curve at the actual Gaia timestamps, add noise consistent with the epoch uncertainties, and ask whether a period search still distinguishes the two minima and the full period from a harmonic or alias. This requires both an epoch series and a usable ephemeris, neither of which is supplied here. [P2, P3, P6]

The Gaia catalogue also has a **selection function**: the probability that a system enters depends on variable-source classification, subsequent eclipse-specific filtering, the available \(G\)-band measurements, and the requirement of a catalogue period above \(0.2\) d. [P6] reports estimated completeness of 25%–50% in comparisons to OGLE samples in certain sky regions. That is not a completeness estimate at RU UMi’s position or for its particular morphology. A missing row, if an exact search established one, would therefore not negate ground-based evidence for eclipses. An existing row would still need its period and phase coverage checked. [P1–P3, P6]

### What survey morphology can and cannot say about Roche geometry

A morphology statistic answers a question about the **shape of a light curve**. A Roche-lobe claim answers a question about the **surface of a star**. The Roche lobe is bounded by the critical effective-potential surface through the inner Lagrange point, between the stars. A near-filling star can be appreciably distorted even if it does not reach that surface. As the viewing angle changes, distortion can produce two broad waves per orbit, and shallow or rounded eclipses can blend into that modulation. A contact binary and a semidetached binary can therefore produce similar normalized single-band curves. A morphology coordinate, contact reconstruction score, and Roche-geometry fit are not interchangeable measurements. [P1–P5, P7, T2017]

The distinction matters in interpreting all three TESS methods. The continuous morphology coordinate in [P7] summarizes resemblance within a population of phased light curves. The autoencoder in [P5] asks how well a network trained on synthetic contact curves can reconstruct an input. In the ordinary unweighted definition, \(R^2=1-\sum_k(y_k-\hat y_k)^2/\sum_k(y_k-\bar y)^2\), where \(y_k\) are the input values and \(\hat y_k\) the reconstructed values. A high global score can coexist with a poor fit at a narrow secondary minimum if most samples lie outside eclipse; local scores test finer parts of the curve. Neither score establishes a common stellar envelope. The two model families in [P4] ask a more physical question about which component fills its lobe, but the result remains conditional on the permitted geometries, spot prescription, sampling, and adopted light-curve parameters. An exact catalogue match would make those outputs available for comparison, not make them independent spectroscopic determinations. [P4, P5, P7]

For RU UMi, a useful comparison would begin at the **full orbital period** and preserve both eclipses. In each available sector or ground passband, measure the two depths and widths, the phase spacing, ingress–egress asymmetry, and how the flux behaves around the two quadratures, near phases \(0.25\) and \(0.75\) for a circular orbit. Compare the survey reconstruction with the data in each of those regions, not only in aggregate. For example, a convenient out-of-eclipse description is

\[
\frac{F(\phi)}{F_0}\simeq 1+
 a_1\cos(2\pi\phi)+b_1\sin(2\pi\phi)+a_2\cos(4\pi\phi)+\cdots ,
\]

where \(F_0\) is a flux scale and the coefficients are dimensionless. The \(a_2\) term represents two waves per orbit, as expected from a leading contribution of tidal distortion. It gives the same value at both quadratures. If higher terms are negligible, the model fluxes there differ by \(2b_1F_0\); that inequality is one way to quantify the **O’Connell effect**, the inequality of the two out-of-eclipse maxima. Neither a nonzero \(b_1\) nor a strong \(a_2\) uniquely identifies a spot or a lobe-filling component. Also, unequal maxima and an asymmetric secondary eclipse are different diagnostics. The latter is documented for RU UMi in [P1]; no survey measurement of the former is established here. [P1, P3–P5, P7]

The dedicated studies favor a semidetached interpretation with the secondary filling its lobe and the primary close to its own. [P1] reports a primary at 95% of its inner Roche lobe in its solution; the available abstract does not define the filling metric well enough to restate that number as a particular radius or volume ratio. These are **light-curve synthesis results**, not direct observations of the critical surface. The geometry depends on mass ratio, inclination, relative stellar sizes, and the brightness distribution. A double-lined radial-velocity orbit, where obtainable, supplies a separate mass-ratio constraint: if the two velocity semiamplitudes are \(K_1\) and \(K_2\), in the same velocity units, orbital momentum balance gives \(M_2/M_1=K_1/K_2\). Multiband eclipse profiles then help constrain which surfaces and brightness distributions fit that orbit. A survey curve that looks “contact-like” would not by itself contradict the dedicated semidetached solutions; the actual test is whether the eclipse profiles and independent dynamical constraints require both surfaces to reach a shared envelope rather than only one component to fill its lobe. [P1–P5, P7, T2017, T2018]

### Evidence gaps and scientific uncertainties

- **Historical observing details.** The documented record contains the \(U,B,V\) observing months and count of six new minima in [P3], the observing year in [P2], and the CCD observing windows and historical comparison in [P1]. Sites, telescope and detector specifications beyond “CCD” in [P1], comparison and check stars, cadence, complete night logs, and possible overlap of the 2003 observations require the full papers or observation tables. [P1–P3]
- **Individual eclipses and ephemeris.** The strongest supplied constraint on eclipse *shape* is the reported variable asymmetry at secondary minimum. The numerical depths, contact times, widths, secondary phase, evidence for or against totality, and numerical reference epoch and period are not given in the supplied abstracts. The period-decrease fit in [P2] does not supply these missing quantities. Historical spot fits and geometric solutions should be tested against observations with known passbands, times, and processing. [P1–P3]
- **Survey entries versus data availability.** The exact cross-identifiers are supplied, but catalogue entries in [P4], [P5], [P6], and [P7] remain unverified. No TESS sector, aperture contamination fraction, Gaia phase coverage, or survey score can be reported for the object from this evidence. An exact match, if established later, should be documented separately from any pixel-level or epoch-photometry assessment. [A0, P4–P7]
- **Physical classification.** The dedicated studies support a secondary-filling, near-contact interpretation, but the inferred degree of filling is model-dependent. A clean measurement of both eclipse profiles and the modulation between them would sharpen that comparison; a morphology label or machine-learning score cannot decide which star fills its Roche lobe. [P1–P5, P7]