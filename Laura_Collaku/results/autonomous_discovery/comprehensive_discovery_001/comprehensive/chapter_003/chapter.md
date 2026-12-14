### Two measurements, two different jobs

RU Ursae Minoris is close enough for its distance to be estimated from the annual shift of its image on the sky, but the catalogue position describes a single unresolved source, not a position for each star. Its light poses the corresponding problem: a detector ordinarily receives the sum of the two stars’ light, with the proportions changing during eclipses. **Parallax sets the distance scale; the combined light sets the luminosity scale; neither tells us by itself how large each star is.**

The supplied SIMBAD extract records a parallax of \(3.5336\) with a formal uncertainty of \(0.0144\), both attributable at the archive level to Gaia Early Data Release 3 (EDR3). In the catalogue’s milliarcsecond units, these values give a nominal, uncorrected distance of **\(283.00\pm1.15\) pc, formal random error only**. The extract does not contain the native Gaia source row, the astrometric quality diagnostics, or calibrated optical and infrared fluxes. Thus the distance arithmetic can be carried out, but the full astrometric error budget and a numerical luminosity for RU UMi cannot be established from this record alone. [A0]

### What the archived astrometry actually says

The most reliable way to determine where a catalogue number came from is to follow the reference attached to the number itself. In the supplied record, the position reference `coo_bibcode` and the parallax reference `plx_bibcode` are both `2020yCat.1350....0G`. That is the catalogue identifier for **Gaia EDR3, VizieR catalogue I/350**. The alias `Gaia DR3 1686621699950649344` identifies a source to look up; it does not make the archived measurement a new DR3 determination. The supplied alias list also gives the same numerical identifier under DR1 and DR2. Repeated identifiers are not repeated measurements. The Gaia eclipsing-binary catalogue described in [P6] is a later DR3 data product and is not the provenance of the parallax in [A0].

| Quantity | Value recorded for RU UMi | Interpretation |
|---|---:|---|
| Right ascension \(\alpha\) | \(204.73673050352^\circ\) | ICRS coordinate in the SIMBAD extract; approximately \(13^{\rm h}38^{\rm m}56.8153^{\rm s}\) |
| Declination \(\delta\) | \(+69.80310282126^\circ\) | ICRS coordinate in the SIMBAD extract; approximately \(+69^\circ48'11.170''\) |
| Positional error ellipse | \(0.0125\) mas by \(0.0124\) mas, position angle \(90^\circ\) | Major and minor error semiaxes in the SIMBAD convention; approximately \(12.5\) and \(12.4\) microarcseconds |
| Coordinate wavelength code | `O` | Optical; not the name of an observing filter |
| Parallax \(\hat\varpi\) | \(3.5336\) mas | Archived fitted parallax, with no additional zero-point correction applied here |
| Parallax standard error \(\sigma_\varpi\) | \(0.0144\) mas | Formal uncertainty of the catalogue fit, not an estimate of all possible biases |

The values and attached references come from [A0]. The extra decimal places in the raw error fields are numerical storage artifacts, not extra precision. The coordinate digits likewise specify the stored position more finely than the uncertainty warrants.

#### Reference frame, reference epoch, and the error ellipse

**ICRS is a reference frame, not an epoch.** Gaia EDR3 native astrometric positions have reference epoch **J2016.0**. The year in the catalogue bibcode is not the reference epoch. Nor does attaching that bibcode to a SIMBAD position prove that the displayed coordinates are the unpropagated J2016.0 values. SIMBAD commonly presents ICRS positions at epoch J2000.0; the supplied extract does not give an explicit coordinate epoch or show whether the position and its covariance were propagated. One should therefore distinguish the *known native catalogue epoch* from the *not independently checked epoch of this archived numerical position*. [A0]

This distinction matters when comparing the displayed position with a native Gaia row or matching it to an infrared detection from a different observing date. On a small tangent plane to the sky, write the east and north offsets as \(x=\Delta\alpha\cos\delta\) and \(y=\Delta\delta\), with the angular quantities in consistent units. The cosine appears because lines of constant right ascension converge toward the pole. Under the usual linear proper-motion model, the catalogue reference position moves on this plane as

\[
\boldsymbol{x}(t)=\boldsymbol{x}(t_0)+\boldsymbol{\mu}(t-t_0),
\]

where \(\boldsymbol{\mu}=(\mu_{\alpha *},\mu_\delta)\) can be expressed in mas per year. A position propagated in time has a propagated uncertainty as well. With \(\Delta t=t-t_0\), the position covariance becomes

\[
C_{xx}(t)=C_{xx}(t_0)
+\Delta t\bigl(C_{x\mu}+C_{\mu x}\bigr)
+(\Delta t)^2C_{\mu\mu}.
\]

This follows by taking the covariance of the sum of the original position and \(\Delta t\) times the proper motion. Propagating the central coordinates while leaving their ellipse untouched need not give the correct uncertainty at the new epoch. Proper motion is also distinct from the annual parallax displacement, which must be handled separately if comparing apparent positions at particular observing times rather than catalogue reference positions. [T3008] [T3015]

In the positional ellipse convention, the position angle is measured from north through east. Let \(\theta\) be that angle, and let \(s_{\rm maj}\) and \(s_{\rm min}\) be the two error semiaxes. In the east–north plane the ellipse corresponds to a covariance of the form

\[
C=s_{\rm maj}^{2}\,\boldsymbol{u}\boldsymbol{u}^{\mathsf T}
  +s_{\rm min}^{2}\,\boldsymbol{v}\boldsymbol{v}^{\mathsf T},
\qquad
\boldsymbol{u}=(\sin\theta,\cos\theta),\quad
\boldsymbol{v}=(\cos\theta,-\sin\theta).
\]

At the recorded \(90^\circ\), the major axis is east–west. But the two semiaxes differ by less than one percent, so the ellipse is almost circular and the direction of its major axis carries little practical weight. This is an ellipse of *fitted positional uncertainty*, not a picture of either star, a measurement of their separation, or a limit on the size of their photocentre orbit. [A0]

A source-level audit would retrieve EDR3 source `1686621699950649344` in I/350, compare the native parallax and its error at their published precision, and obtain the reference position, proper motion, and covariance. The coordinates could then be compared at a common epoch, including a check of whether the reconstructed ellipse agrees with SIMBAD’s summary. The supplied material establishes the archive attribution and allows the units to be interpreted; it does not supply that native row-by-row comparison. [A0]

### From \(3.5336\) milliarcseconds to \(283\) parsecs

Parallax is the apparent change in direction caused by a change in the observer’s location. As Earth goes around the Sun, a nearby star traces a small annual path relative to distant reference sources. The shape projected onto the sky depends on the star’s direction. The fitted **parallax** is the angular scale associated with a baseline of one astronomical unit, not the full displacement between opposite sides of Earth’s orbit. For a small angle \(\varpi\) in radians, the geometry gives \(\varpi\simeq 1\,{\rm au}/d\). The parsec is defined so that the same relation is particularly simple when \(\varpi\) is in arcseconds. [T3005]

\[
\frac{d}{\rm pc}
=\frac{1}{\varpi/ {\rm arcsec}}
=\frac{1000}{\varpi/{\rm mas}}.
\]

Using the archived value without a zero-point or orbital correction gives

\[
d_{\rm nom}=\frac{1000}{3.5336}\ {\rm pc}=282.9975\ {\rm pc}.
\]

Because the formal fractional parallax error is small, linear propagation is adequate for computing its contribution to the distance error. With parallax inserted numerically in mas and distance returned in pc,

\[
\frac{\partial d}{\partial\varpi}=-\frac{1000}{\varpi^2},
\qquad
\sigma_{d,{\rm formal}}
=\frac{1000\,\sigma_\varpi}{\hat\varpi^2}
=1.153\ {\rm pc}.
\]

The formal fractional error is \(0.408\%\), or a parallax signal-to-noise ratio of about \(245\). At that ratio, the curvature of the inverse-parallax transformation is not a practical concern for quoting the nominal result. The more important question is whether the fitted parallax is centred on the true value. A precise fit is not necessarily an accurate one. [A0]

Two useful scales follow. First, the nominal extinction-free distance modulus is

\[
\mu_0=5\log_{10}\!\left(\frac{d}{10\ {\rm pc}}\right)
=7.259\ {\rm mag},
\qquad
\sigma_{\mu_0,{\rm formal}}=
\frac{5}{\ln 10}\frac{\sigma_d}{d}
\simeq0.009\ {\rm mag}.
\]

For an apparent magnitude \(m_b\) in band \(b\), the corresponding combined-light absolute magnitude would be \(M_b=m_b-\mu_0-A_b\), where \(A_b\) is the extinction in that band. The result is meaningful only for the phase and light contributors represented by \(m_b\). Second, at \(283\) pc, **one milliarcsecond subtends \(0.283\) au**. That conversion is useful for estimating an orbital displacement on the sky, but does not tell us the orbit’s size without an angular or dynamical orbit measurement. [T3001] [T3005]

#### Three different error terms

A useful bookkeeping model is

\[
\hat\varpi=\varpi_{\rm true}+Z+b_{\rm ph}+\epsilon.
\]

Here \(Z\) is the catalogue zero point, defined as an additive offset in the reported parallax; \(b_{\rm ph}\) is a possible shift from unmodelled photocentre motion; and \(\epsilon\) denotes the random error described by the formal fit. The tabulated \(0.0144\) mas is not a measurement of \(Z\) or \(b_{\rm ph}\). An appropriate EDR3 zero-point prescription uses the source’s magnitude, applicable colour estimator, ecliptic latitude, and astrometric solution type. Neither the sign nor the size of the appropriate source-specific correction is established here. Residual calibration uncertainty after a correction is another matter and does not vanish merely because the catalogue reports a small formal error. [A0]

For scale only, if a source with RU UMi’s reported parallax had \(Z=-0.020\) mas, then subtracting that offset would give \(3.5536\) mas and a distance of \(281.4\) pc, a shift of about \(1.6\) pc. **This is a sensitivity example, not a correction for RU UMi.** It illustrates why a calibration offset small compared with the parallax itself can still matter at the precision implied by the catalogue.

### When Gaia sees the centre of light instead of the centre of mass

The centre of mass divides a binary according to its component masses. The *photocentre* divides its unresolved image according to the light reaching the detector. To see the difference, let \(\boldsymbol{r}=\boldsymbol{r}_2-\boldsymbol{r}_1\) be the vector from star 1 to star 2, and define

\[
B=\frac{M_2}{M_1+M_2},
\qquad
\beta=\frac{f_2}{f_1+f_2},
\]

where \(M_i\) are masses and \(f_i\) are fluxes in the band relevant to the centroid. With the centre of mass as origin, \(M_1\boldsymbol{r}_1+M_2\boldsymbol{r}_2=0\), so \(\boldsymbol{r}_1=-B\boldsymbol{r}\) and \(\boldsymbol{r}_2=(1-B)\boldsymbol{r}\). In the approximation that each star contributes light centred on its own position,

\[
\boldsymbol{r}_{\rm ph}
=(1-\beta)\boldsymbol{r}_1+\beta\boldsymbol{r}_2
=(\beta-B)\boldsymbol{r}.
\]

The photocentre therefore tracks neither star in general. For constant \(\beta\), its orbit is a scaled version of the relative orbit. If the light fraction equals the mass fraction, that part of the shift vanishes despite the stars’ motion. During an eclipse, \(\beta\) changes; partial occultation can also move the centre of light *within* the disk of the eclipsed star. Spots and tidal distortion can further change the brightness distribution. Single-star astrometry need not describe those effects, even if the system contains exactly two stars. The binary orbital geometry underlying this argument is discussed in [T3006] and [T3011]; changing light-curve asymmetry and spot models have been reported for RU UMi in [P1] and [P3].

To illustrate the angular scale, take a hypothetical relative semimajor axis of \(0.015\) au and \(|\beta-B|=0.20\) at \(283\) pc. The relative angular semimajor axis would be \(0.015/0.283\simeq0.053\) mas and the constant-light photocentre semimajor axis about \(0.011\) mas. Neither input is a measurement of RU UMi. More importantly, a photocentre displacement of \(0.011\) mas would **not** imply a parallax bias of \(0.011\) mas. The bias depends on when Gaia sampled the displacement, in which scan directions, and how much the sampled motion resembles the annual parallax pattern.

That dependence can be made explicit. In a linearized along-scan fit, let \(\boldsymbol{p}_\perp\) be the vector of dimensionless parallax factors after removing the part fit by position and proper motion; let \(\boldsymbol{s}_\perp\) be the similarly residualized, unmodelled photocentre displacements in mas. With measurement weights \(W\), minimizing the weighted squared residual of \(\boldsymbol{s}_\perp-b_{\rm ph}\boldsymbol{p}_\perp\) gives

\[
b_{\rm ph}=
\frac{\boldsymbol{p}_\perp^{\mathsf T}W\boldsymbol{s}_\perp}
{\boldsymbol{p}_\perp^{\mathsf T}W\boldsymbol{p}_\perp}.
\]

If the numerator is close to zero, the inner orbit may add scatter but shift the parallax very little. If scan sampling makes the two vectors align in part, some orbital signal is absorbed into the fitted parallax. The recorded parallax and its formal uncertainty do not determine this projection. [A0]

#### What the Gaia diagnostics could establish

For this audit, the first diagnostics to retrieve for source `1686621699950649344` are those from the solution that supplied the parallax. Related DR3 products can be checked separately, with care not to count republished astrometry as an independent measurement. [A0] [P6]

| Diagnostic to retrieve | What it would help assess | What it cannot decide by itself |
|---|---|---|
| `astrometric_params_solved`, parameter errors, and correlations | Whether a five- or six-parameter fit was used, which zero-point prescription applies, and how parallax is coupled to the other fitted parameters | Whether all relevant source motion was modelled |
| `ruwe`, along-scan goodness of fit, and astrometric excess noise with its significance | Whether the single-source residuals are large relative to expectations | Whether the cause is the inner binary, a wider companion, blending, or calibration |
| `visibility_periods_used` and good along-scan observations | How many separated groups of observations and usable scans support the solution | How those scans sampled the binary’s orbital phase |
| `ipd_frac_multi_peak`, `ipd_gof_harmonic_amplitude`, and a neighbour search | Whether image shape, scan angle, or a nearby source points to blending or partial resolution | Whether a nearby source is gravitationally bound |
| A DR3 non-single-star product, if present | Whether a more complex model was published and what motion it fits | Which physical orbit is responsible without checking its period, uncertainties, and consistency with other data |

No values for those diagnostics are included in [A0]. A low residual statistic would be reassuring but would not rule out a perturbation absorbed by the fit. A high statistic would flag a problem, not identify a third star. To argue for a tertiary, the strongest test would be a coherent signal beyond the known inner orbital period: for example, a longer astrometric orbit consistent with changes in the binary’s systemic radial velocity and with a light-travel-time signal in eclipse timings. Resolved imaging, accompanied by evidence of common motion or a bound orbit, offers a different test. A fitted third-light term, a nearby image, or timing curvature in isolation does not establish such a companion.

### Building a combined spectral energy distribution

A spectral energy distribution, or SED, describes the received energy flux as a function of wavelength. A broadband measurement is not a point sample of an SED: it averages a spectrum through the wavelength-dependent response of a filter, optics, and detector. Combining several bands can constrain the unabsorbed area under the SED, but only if the measurements refer to a consistent source and their calibration, orbital phase, and aperture are understood. For RU UMi, taking a blue magnitude during eclipse and an infrared measurement outside eclipse could manufacture a red SED even if neither measurement is wrong.

#### What can be entered in a flux inventory now

The available evidence supports the following provenance inventory. **It does not provide a numerical flux table.** In particular, the 2MASS designation identifies the infrared catalogue entry to retrieve; it contains no photometric values. [A0]

| Source | Bands or quantity | Supplied evidence and what is still needed |
|---|---|---|
| RU UMi photometry described in [P3] | Johnson \(U,B,V\) | The abstract reports observations in 1998–1999. Retrieve the calibrated magnitudes or light curves, uncertainties, times, and comparison-star calibration before using them as absolute optical fluxes. A differential light curve alone fixes relative brightness, not an absolute zero point. |
| Long-term CCD study [P1] | Optical light curves | The abstract reports observations in 1999–2000 and 2003, and asymmetries in historical secondary minima. The supplied material helps establish the phase and variability problem, but contains no calibrated flux series. |
| Gaia source `1686621699950649344` [A0] | \(G,G_{\rm BP},G_{\rm RP}\) | Retrieve magnitudes or calibrated fluxes, errors, and flags from a stated release. Catalogue means must not be treated as measurements at maximum light. Check the BP/RP flux-excess diagnostic with its colour dependence and examine possible blending. |
| TYC 4402-504-1 [A0] | Candidate \(B_T,V_T\) optical photometry | The alias is a lookup key. Values, uncertainties, observing conventions, and quality have not been supplied. Tycho bands should be modelled in their own passbands rather than assumed identical to Johnson bands. |
| **2MASS J13385680+6948111** [A0] | \(J,H,K_s\) near-infrared | Retrieve the point-source photometry, uncertainties, scan date, and per-band photometric-quality, blend, and contamination flags. Verify the positional match at the relevant epoch. The three bands provide a near-simultaneous infrared colour measurement, not an orbital mean. |
| TIC 153991851 [A0] | TESS time-series lookup | The alias is a lead for phase and crowding checks. A TESS light curve can constrain relative variation in its own band if retrieved and vetted; its normalization is not automatically an absolute SED flux. [P7] describes the survey catalogue, not a source-level verification of this entry. |

The coordinate string in the 2MASS identifier encodes a position near \(13^{\rm h}38^{\rm m}56.80^{\rm s}, +69^\circ48'11.1''\), consistent at the level of the designation with the position in [A0]. The string is not a substitute for the infrared catalogue’s measured coordinates, observation date, and uncertainties. Checking the images or a neighbour catalogue matters because two surveys can correctly identify RU UMi while admitting different amounts of light from neighbouring sources.

A usable flux ledger would store each value and error, magnitude system or flux unit, passband, catalogue release or publication, observation time or averaging window, quality flags, and aperture or blending notes. Keeping the original magnitudes alongside derived fluxes makes the calibration traceable. In a band with magnitude zero point \(f_{b,0}\), the flux proxy consistent with that zero point satisfies

\[
f_b=f_{b,0}10^{-0.4m_b},\qquad
\frac{\sigma_{f_b}}{f_b}\simeq
\frac{\ln 10}{2.5}\,\sigma_{m_b}
\]

for small magnitude errors, before adding zero-point uncertainty. A flux density and a band-integrated flux are different quantities. An SED fit should predict the actual band observable using the appropriate response and zero point, rather than treating every converted number as an exact \(f_\lambda\) at a nominal central wavelength. [T3001]

#### Put every band on a defensible phase and extinction scale

For a constant-period ephemeris, the orbital phase of an exposure at time \(t\) is

\[
\phi=\operatorname{frac}\!\left(\frac{t-T_0}{P}\right),
\]

where \(T_0\) is a reference eclipse time, \(P\) is the period, and all times are expressed in consistent units and time standards. A small period error accumulates cycle by cycle. Period evolution has been reported in the published analyses of RU UMi, so extrapolating an old linear ephemeris to a distant survey epoch without testing its phase uncertainty is particularly risky. A long-term analysis also reports changing asymmetries in the secondary minima, so even a correctly phased historical light curve may not reproduce the exact brightness pattern of a different observing season. [P1] [P2] [P3]

The cleanest SED would use calibrated, nearly contemporaneous fluxes taken at known phases outside eclipse, with a light-curve model to account for any remaining aspect dependence. For archival observations, one can instead predict every band at the actual phase of its measurement. A catalogue mean should be compared with a model averaged over the relevant sampling and in the appropriate observable; the mean of magnitudes is not the magnitude of the mean flux. If a phase is unknown, it can be treated as an uncertain parameter, or the band can be given an uncertainty that reflects its plausible range of brightness. It should not silently be treated as an out-of-eclipse point. As a scale example, a dimming of \(0.20\) mag means \(10^{-0.4(0.20)}=0.832\) times the reference flux. Mixing two bands at such different brightness states can introduce a \(17\%\) flux discrepancy before any reddening is considered.

Extinction is the loss of direct starlight through absorption and scattering along the line of sight. For extinction \(A_\lambda\) in magnitudes,

\[
f_\lambda^{\rm obs}=f_\lambda^{0}\,10^{-0.4A_\lambda},
\]

where \(f_\lambda^{0}\) is the unreddened flux density. The colour excess \(E(B-V)=A_B-A_V\) measures the differential attenuation between two optical bands, and \(R_V=A_V/E(B-V)\) is one parameter commonly used to describe the extinction law. A cooler mixture of stellar light and a more heavily reddened hotter mixture can both have redder colours. Optical and near-infrared data help distinguish them, but independent temperature constraints or a distance-resolved dust prior can be much more informative than adding another loosely calibrated band. The full Galactic dust column is not necessarily the column in front of a star at \(283\) pc, and the supplied material gives no extinction measurement that justifies setting \(A_V\) either to zero or to any particular nonzero value. [A0] [T3001]

Contaminating light must be handled **in flux**, separately by survey or aperture when necessary. A red field star included in an infrared aperture could mimic stronger emission from the cool component; a blue contaminant could make the optical SED appear too hot. A physically bound tertiary and an unrelated foreground or background star can both dilute an eclipse. Their light may have different extinction, and their flux need not be included in every catalogue entry. An SED fit that prefers additional light is a reason to inspect the images and the eclipse depths, not a determination of the contaminant’s identity.

#### Fit both stars through the actual passbands

To connect the photometry to stellar sizes, begin with a spherical, uniformly emitting photosphere. Let \(\mathcal F_{\lambda,i}\) be the emergent surface flux density of star \(i\), in \({\rm W\,m^{-2}}\) per unit wavelength, computed from an atmosphere model with effective temperature \(T_i\), surface gravity \(g_i\), and composition. Multiplication by surface area \(4\pi R_i^2\) gives spectral luminosity; dilution over \(4\pi d^2\) gives received flux density. The resulting scale factor is \((R_i/d)^2\), not \(R_i/d\). A useful forward model is

\[
f_\lambda^{\rm pred}(\phi)
=10^{-0.4A_\lambda}
  \sum_{i=1}^{2}
  \left(\frac{R_i}{d}\right)^2
  \mathcal F_{\lambda,i}\,V_i(\lambda,\phi)
+f_{\lambda,{\rm cont}}^{\rm obs}.
\]

Here \(V_i\) is the ratio of the phase-dependent projected flux from star \(i\) to the flux in the model’s spherical reference state. It is unity for the uneclipsed spherical approximation, and can be replaced by a surface calculation with limb darkening, gravity darkening, distortion, spots, and irradiation. The contaminating term is written in *observed* units: it is already attenuated along its own line of sight. The full predicted spectrum is then integrated through each instrument’s response. This is preferable to combining single-band bolometric corrections, each of which would have to be appropriate to a different mixture of the two stars. The need for a phase-dependent model is grounded in the observed light curves; the detailed geometry in the published studies remains model-dependent. [P1] [P2] [P3] [T3007]

The two stellar temperatures should not be fixed from the unreferenced `A2` entry in [A0]. The \(U,B,V\) study describes an F0 primary and a K5 secondary, and another photometric study describes F0 and K-type components; these are literature descriptions, not two independently verified spectroscopic temperatures in the supplied material. They motivate fitting a hot and a cool photosphere rather than a single atmosphere. They do not remove the degeneracies among temperature, reddening, radius ratio, and contamination. Calibrated spectroscopy and multi-band eclipse light ratios can constrain those parameters jointly. [P2] [P3]

After fitting, integrate the *unreddened binary model* with contaminating light removed. The model supplies the ultraviolet and infrared tails outside the observed bands; uncertainty in those tails must be included rather than treating the integral as directly measured at every wavelength. For spherical stars the desired flux is simply that of the sum of their uneclipsed spectra. For a tidally distorted and irradiated system, the observed flux changes with viewing aspect even outside eclipse. One should then either report \(4\pi d^2 F_{\rm bol}\) as an **isotropic-equivalent** luminosity at a specified phase or use a surface model to recover the angle-integrated luminosity. An orbital average as viewed from Earth does not automatically equal the average over all viewing directions. [T3007]

### From the combined light to stellar luminosities and radii

#### What distance and bolometric flux fix

Let \(F_{\rm bol}\) be the de-reddened, deblended bolometric flux of the binary in \({\rm W\,m^{-2}}\), corrected for eclipse and viewing geometry as needed to represent its combined luminosity. Energy conservation gives the inverse-square relation: the power \(L_{\rm tot}\), in watts, passes through an area \(4\pi d^2\) at distance \(d\). Hence

\[
F_{\rm bol}=\frac{L_{\rm tot}}{4\pi d^2},
\qquad
L_{\rm tot}=4\pi d^2F_{\rm bol}.
\]

The distance used with SI flux must be in metres. At the nominal RU UMi distance, \(4\pi d^2\simeq9.58\times10^{38}\ {\rm m^2}\), so a convenient conversion is

\[
\frac{L_{\rm tot}}{L_\odot}
\simeq 2.50
\left(\frac{d}{283.0\ {\rm pc}}\right)^2
\left(\frac{F_{\rm bol}}{10^{-12}\ {\rm W\,m^{-2}}}\right),
\]

using \(L_\odot=3.828\times10^{26}\ {\rm W}\). This is a conversion factor based on the archived parallax, **not a luminosity measurement**. No \(F_{\rm bol}\) for RU UMi has been established in the supplied data. [A0] [T3001]

Taking logarithmic differentials gives \(\mathrm d\ln L_{\rm tot}=2\,\mathrm d\ln d+\mathrm d\ln F_{\rm bol}\). Thus the formal distance error contributes \(0.82\%\) to the luminosity uncertainty if the flux is held fixed. If the random errors in distance and flux are independent, their fractional contributions add in quadrature:

\[
\left(\frac{\sigma_L}{L_{\rm tot}}\right)^2
\simeq
4\left(\frac{\sigma_d}{d}\right)^2+
\left(\frac{\sigma_F}{F_{\rm bol}}\right)^2.
\]

A fit that couples a distance-dependent dust prior to the parallax would need to retain their covariance. Neither this random-error formula nor the quoted \(0.82\%\) includes the unknown astrometric biases, errors in the absolute flux scale, phase mismatch, or the effect of an incorrect extinction law.

#### Why the total does not determine either star

The total luminosity constrains \(L_1+L_2\), not the split between \(L_1\) and \(L_2\). A bolometric light ratio \(\ell_{\rm bol}=L_2/L_1\) would give

\[
L_1=\frac{L_{\rm tot}}{1+\ell_{\rm bol}},
\qquad
L_2=\frac{\ell_{\rm bol}L_{\rm tot}}{1+\ell_{\rm bol}}.
\]

An optical eclipse model typically yields a ratio in a *particular band*, not \(\ell_{\rm bol}\). A cooler star can contribute a larger fraction in \(K_s\) than in \(U\), so inserting an optical ratio straight into these equations can assign too little bolometric luminosity to the cool star. In the spherical approximation, a ratio \(\ell_b\) in band \(b\) constrains

\[
\ell_b=\left(\frac{R_2}{R_1}\right)^2
       \frac{\mathcal S_{b,2}}{\mathcal S_{b,1}},
\]

where \(\mathcal S_{b,i}\) is the model surface flux integrated with the appropriate band response and, for an observed ratio, the common extinction weighting. By contrast, the unreddened surface flux integrated over *all* wavelengths is \(\sigma_{\rm SB}T_i^4\), by the definition of effective temperature. Consequently,

\[
\ell_{\rm bol}
=\left(\frac{R_2}{R_1}\right)^2
 \left(\frac{T_2}{T_1}\right)^4.
\]

In a joint fit, the temperatures connect the measured band ratios to a bolometric ratio, while several ratios at different wavelengths test whether the same pair of atmosphere models explains all of them. Spectral decomposition can provide another constraint, although line strengths in a composite spectrum must be interpreted using the component spectra rather than treated as direct broadband light fractions. [P3] [T3007] [T3014]

For a spherical star, the Stefan–Boltzmann law then gives

\[
L_i=4\pi R_i^2\sigma_{\rm SB}T_i^4,
\qquad
R_i=\left(\frac{L_i}{4\pi\sigma_{\rm SB}T_i^4}\right)^{1/2},
\]

where \(T_i\) is in kelvin and \(\sigma_{\rm SB}\simeq5.6704\times10^{-8}\ {\rm W\,m^{-2}\,K^{-4}}\). Equivalently, if \(F_{{\rm bol},i}\) is the inferred component flux at Earth, the SED constrains the angular radius through \(R_i/d=\sqrt{F_{{\rm bol},i}/(\sigma_{\rm SB}T_i^4)}\); the parallax converts it to a physical radius. Because \(R_i\propto L_i^{1/2}T_i^{-2}\), a \(2\%\) error in temperature alone gives about a \(4\%\) radius error at fixed luminosity. For the fainter component, uncertainty in its share of the light can also outweigh the formal distance error.

As an illustration with **invented photometric inputs**, take \(F_{\rm bol}=2.0\times10^{-12}\ {\rm W\,m^{-2}}\), \(\ell_{\rm bol}=0.08\), and temperatures of \(7200\) K and \(4500\) K. Using RU UMi’s nominal distance gives \(L_{\rm tot}\simeq5.0\,L_\odot\), divided into \(L_1\simeq4.64\,L_\odot\) and \(L_2\simeq0.37\,L_\odot\). With the solar effective temperature \(5772\) K as a reference,

\[
\frac{R_i}{R_\odot}=\sqrt{\frac{L_i}{L_\odot}}
\left(\frac{5772\ {\rm K}}{T_i}\right)^2,
\]

giving about \(1.38\,R_\odot\) and \(1.00\,R_\odot\), respectively. Those are not RU UMi radius estimates. They show why the fainter star need not be much smaller: at the assumed temperatures it emits substantially less power per unit surface area.

#### A geometric check on the inferred scale

For a distorted star the intrinsic luminosity is more generally an integral of \(\sigma_{\rm SB}T_{\rm eff}^4\) over its surface. If the fourth power of the effective temperature is averaged over that surface, the Stefan–Boltzmann relation gives the radius of a sphere with the same *area*. The volume-equivalent radius used in many binary models is instead the radius of a sphere with the same *volume*. These two radii need not coincide. The distinction matters for RU UMi because light-curve analyses have favoured a semidetached geometry with the cooler component filling its limiting lobe and the hotter component near its own; that is a model result, not something deduced from the parallax. [P1] [P2] [P3]

A double-lined radial-velocity orbit combined with an eclipse solution provides a separate physical scale. For a circular orbit, the radial-velocity semiamplitude of component \(i\) is its orbital speed \(2\pi a_i/P\) projected by \(\sin i_{\rm orb}\), where \(a_i\) is its orbital radius about the centre of mass and \(i_{\rm orb}\) is the inclination. Adding the two amplitudes and generalizing to eccentricity \(e\) gives the relative semimajor axis

\[
a=\frac{P(K_1+K_2)\sqrt{1-e^2}}{2\pi\sin i_{\rm orb}},
\]

with \(P\) in seconds and \(K_1,K_2\) in \({\rm m\,s^{-1}}\) if \(a\) is to be obtained in metres. An eclipse model that yields a fractional radius \(r_i=R_i/a\) then gives a geometric radius \(R_i=r_i a\), using the same radius convention when comparing against the SED model. The two approaches can be cross-checked: geometric radii and temperatures predict a luminosity and thus a flux at the parallax distance, while the calibrated flux and temperatures predict radii without using the velocity amplitudes. A mismatch directs attention to extinction, third light, temperature, surface geometry, or the distance solution; it does not automatically identify which input is wrong. [T3006] [T3007]

### Evidence gaps and scientific uncertainties

- **Native astrometry and epoch handling.** Both astrometric references in [A0] point to Gaia EDR3, whose native reference epoch is J2016.0. The supplied data do not contain the native source row, the proper motion and covariance, or the coordinate propagation history. The exact equality of the catalogue and SIMBAD numbers and the epoch of the displayed error ellipse remain to be checked.
- **Distance accuracy beyond the formal fit.** The nominal inverse-parallax distance is \(283.00\) pc and the propagated formal error is \(1.15\) pc. A source-specific zero-point correction, residual calibration uncertainty, and any photocentre bias are not established. Source diagnostics are missing, so neither clean single-source astrometry nor evidence for a tertiary can be inferred from this extract. [A0]
- **Absolute flux, phase, and extinction.** The supplied literature identifies optical observing programs, and [A0] identifies the infrared counterpart 2MASS J13385680+6948111. There are no supplied numerical fluxes with the necessary calibration, epochs, and quality information, no established reddening, and no quantitative deblending assessment. A numerical \(F_{\rm bol}\) and hence \(L_{\rm tot}\) would go beyond the evidence. [A0] [P1] [P3]
- **The division of light between the stars.** Published hot-primary and cool-secondary descriptions motivate a two-component SED but do not supply the verified temperatures, phase-dependent light ratios, or surface model needed for this calculation. A calibrated optical-to-infrared SED can determine the combined luminosity once the preceding gaps are addressed; multi-band light ratios, spectroscopy, and a dynamical scale are what turn that total into a test of the two stellar radii. [P1] [P2] [P3]