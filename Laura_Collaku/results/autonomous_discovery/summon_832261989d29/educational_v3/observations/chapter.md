The first clue to 2 Hydrae’s close companion was a change in its apparent motion across the sky. That was evidence that something might be pulling on the bright star, but it did not show where the companion was or how much light it contributed. The decisive observation came in December 2022: a near-infrared interferometer recorded a fringe pattern that a two-star model reproduced and a single-star model did not. The distinction is central to observational astronomy: **astrometry detected unusual motion; interferometry resolved the light of the companion.** [P1] (“Introduction”; “Observations”; “Results and Discussion”)

### How an interferometer separates two stars

A single telescope forms an image. An interferometer can instead combine light from two telescopes and measure the resulting **fringes**: alternating reinforcement and cancellation as the waves are brought together. The projected separation of the telescopes, as seen from the target, is called the **baseline**. A longer baseline makes the fringe pattern sensitive to smaller angular differences.

To see why, let \(\boldsymbol b\) be the projected baseline and \(\boldsymbol\rho\) the small angular offset of the companion from the primary, in radians. The companion’s light travels an extra distance of approximately \(\boldsymbol b\cdot\boldsymbol\rho\) between the two telescopes compared with the primary’s light. Dividing by the wavelength \(\lambda\) gives the number of wave cycles in that path difference; multiplying by \(2\pi\) gives the phase difference:
\[
\phi=\frac{2\pi\,\boldsymbol b\cdot\boldsymbol\rho}{\lambda}.
\]
Only the component of the separation along the projected baseline enters this measurement. Baselines pointing in different directions therefore help recover the separation in two dimensions.

For two stars whose individual disks are effectively unresolved, let \(f=F_{\rm Ab}/F_{\rm Aa}\) be the companion-to-primary flux ratio in the wavelength channel being measured. Put the primary at zero phase and normalize the combined fringe signal by the total flux. The resulting **complex visibility** \(V\) and its squared amplitude are
\[
V=\frac{1+f e^{-i\phi}}{1+f},
\qquad
|V|^2=\frac{1+f^2+2f\cos\phi}{(1+f)^2}.
\]
The cross term \(2f\cos\phi\) is the companion’s signature. Changing baseline or wavelength changes \(\phi\), so the squared visibility rises and falls. The pattern constrains the angular offset, while the strength of the modulation depends on the flux ratio. As \(f\) approaches zero, the modulation vanishes: fine angular resolution does not guarantee that a faint companion will be detected.

A second observable, the **closure phase**, adds the fringe phases around a triangle of telescopes. An atmospheric delay at one telescope enters one baseline phase with a plus sign and another with a minus sign, so it cancels in the sum. Closure phase retains information about asymmetry in the source and helps distinguish configurations that give the same squared visibility. In particular, reversing \(\boldsymbol\rho\) leaves \(\cos\phi\) unchanged; closure phase can help break that ambiguity.

### Applying the science to this discovery

On **2022 December 29**, VLTI/GRAVITY combined light from four \(1.8\,\mathrm{m}\) Auxiliary Telescopes pointed at 2 Hydrae. The longest projected baseline was \(103.6\,\mathrm{m}\). At a representative \(K\)-band wavelength of \(2.2\,\mu\mathrm m\), the fringe spacing \(\lambda/|\boldsymbol b|\) is about \(4.4\) milliarcseconds (mas), matching the angular resolution quoted by the authors. GRAVITY sent part of the light to a fringe tracker to stabilize the interference while the science channel integrated. The observers also measured a separate calibrator star, HD 71296, to characterize the instrument’s response. [P1] (“Observations”)

Figure 1 of the discovery paper compares the measured interferometric observables with the predictions for one star and for two. The binary fit places **Ab \(167.9\,\mathrm{mas}\) from Aa in projection** at that epoch. It also fits a \(K\)-band flux ratio. The component diameters, by contrast, were fixed from stellar models; the authors report that these choices had negligible effect on the fit. Thus the observation resolves **the separation between the stars**, not the surface of either star. And the nominal \(4.4\,\mathrm{mas}\) resolution is not an error bar on the fitted separation. [P1] (“Results and Discussion,” Figure 1)

#### What the observations actually provide

| Observation | Data product and what it tells us |
|---|---|
| **VLTI/GRAVITY \(K\)-band interferometry** | The observing setup and exposure sequence are documented, and Figure 1 shows the interferometric data for one file alongside the model predictions. The fitted separation and contrast describe Aa–Ab at one epoch, not a traced orbit. [P1] (“Observations”; “Results and Discussion,” Figure 1) |
| **Hipparcos and Gaia astrometry** | The catalogues summarize positions, parallaxes and proper motions. The discovery study reports a Hipparcos–Gaia DR3 proper-motion difference expressed as a transverse-velocity difference of \(4.5\pm0.3\,\mathrm{km\,s^{-1}}\). It also reports a Gaia DR3 renormalized unit weight error (RUWE) of \(10.5\) for the bright source, indicating a poor fit to the standard astrometric model. Neither quantity alone gives the companion’s position or orbit. [P1] (“Introduction”) |
| **Optical spectroscopy of HD 71297** | The Telescopio Nazionale Galileo study shows observed absorption-line profiles and synthetic fits. These constrain atmospheric parameters and abundances under a spectral model. Ab was not separately identified in that analysis; a spectrum dominated by Aa is not necessarily a spectrum of Aa alone. [P2] (PDF pp. 1, 6–7) [P1] (“Results and Discussion”) |
| **Broad-band photometry** | The discovery study used 2MASS \(K\) and Tycho \(B_T,V_T\) photometry together with the interferometric \(K\)-band contrast. The component masses and age came from fitting MIST isochrones assuming solar metallicity and zero rotation. They are model estimates, not direct readings from the interferometer. [P1] (“Results and Discussion”) |

The SIMBAD entry carries an `EB*` label. That is not equivalent to a verified, component-identified eclipse light curve. Time-series photometry measures brightness versus time, and repeated dips can be evidence of eclipses, but pulsation, blending and gaps in cadence can complicate the interpretation. The Gaia eclipsing-binary catalogue is a catalogue of *candidates* selected by fitting light curves; its survey paper alone does not establish which pair in 2 Hydrae, if any, eclipses. [A0] [P5] (abstract) [P1] (“Introduction”)

#### Why different methods find different companions

An unresolved astrometric measurement follows the **photocentre**, the light-weighted position of the pair, rather than its centre of mass. If the two stars contribute light in proportion to their masses, those two centres coincide and the orbit can leave little photocentre motion. Even when the photocentre does move, an observing window covering many short cycles can average much of that motion away. Selecting targets with strong proper-motion anomalies is therefore an effective discovery strategy, but it does not yield an unbiased census of companions. [P4] (PDF p. 2, §2)

Interferometry has a different selection effect: a pair can escape detection because the companion is too faint, the projected separation is outside the usable range, or the available baselines sample the pair poorly. A useful non-detection therefore specifies **what contrast could have been detected at what separation**. The SOAR speckle survey illustrates this distinction by publishing separate tables for resolved pairs and unresolved observations, with contrast limits for the latter. Those limits describe that survey’s observations; they are not limits on 2 Hydrae. [P3] (PDF pp. 2–3, §§2.2, 3.1)

### Worked example

#### How much does the distance uncertainty contribute to the Aa–Ab separation?

The discovery paper gives the **fitted** angular separation \(\rho=167.9\,\mathrm{mas}=0.1679\,\mathrm{arcsec}\) for the December 2022 observation. It **adopts** \(d=49.85\pm0.15\,\mathrm{pc}\) from the wide companion B as the distance to the system. The paper quotes \(46.6\pm1.7\,\mathrm{pc}\) for the bright source itself and prefers B’s astrometry because B shows no sign of binarity. [P1] (“Introduction”; “Observations”; “Results and Discussion”)

As in the orientation chapter, the small-angle conversion is \(s_\perp/\mathrm{au}=(\rho/\mathrm{arcsec})(d/\mathrm{pc})\), giving \(s_\perp=8.370\,\mathrm{au}\). The new question is how uncertainty in each input changes that result. Expressing the quantities in arcseconds, parsecs and astronomical units, a small change in the product is
\[
\delta s_\perp \simeq d\,\delta\rho+\rho\,\delta d.
\]
If the angular and distance errors are independent, the variance is therefore
\[
\sigma_{s_\perp}^2 \simeq d^2\sigma_\rho^2+\rho^2\sigma_d^2.
\]
If they are correlated, a covariance term must also be included. Here the two inputs come from different measurements: interferometry of Aa–Ab and astrometry of B.

Holding the angle fixed, the **distance contribution alone** is
\[
\sigma_{s_\perp,d}=0.1679\times0.15\,\mathrm{au}\simeq0.025\,\mathrm{au}.
\]
An angular uncertainty of about \(0.50\,\mathrm{mas}\) would contribute just as much. That is a crossover value, **not** a measured angular uncertainty. Without a usable uncertainty for the angular fit, \(0.025\,\mathrm{au}\) cannot be quoted as the total error bar.

Using the bright source’s quoted distance instead gives \(0.1679\times46.6\simeq7.82\,\mathrm{au}\). This is not a second measurement of the angle; it shows how the adopted distance changes the physical scale. And neither distance turns the snapshot into an orbital semimajor axis: the measurement is a sky-plane separation at one epoch. [P1] (“Introduction”; “Results and Discussion”)

### Key ideas

- Astrometry can flag a companion through photocentre motion; interferometric fringes can separate the companion’s light from the primary’s.
- A calibrated observable, a fitted parameter and a stellar-model estimate are different levels of inference.
- Propagate each input uncertainty separately, and interpret a non-detection in light of the observation’s sensitivity to contrast, separation and cadence.

### Scientific uncertainties

The December 2022 measurement does not determine the Aa–Ab orbit. Repeated relative positions would trace its curvature, and component radial velocities, if measurable, would add line-of-sight motion and help constrain dynamical masses. The eclipse classification remains unresolved here: it requires time-series evidence that distinguishes eclipses from pulsation or blending and identifies the source of the dips.