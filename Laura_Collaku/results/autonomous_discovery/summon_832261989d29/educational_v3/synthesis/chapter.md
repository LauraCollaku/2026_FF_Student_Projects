### What changed when the companion came into view?

For years, 2 Hydrae (HD 71297, HIP 41375) was studied as a bright, pulsating star with an unusual spectrum. Changes in its apparent motion suggested that a companion was tugging on it, but did not show where that companion was or how much light it contributed. On 29 December 2022, VLTI/GRAVITY observations resolved the close companion, Ab, next to the bright \(\delta\) Scuti primary, Aa. The fitted angular separation was \(167.9\,\mathrm{mas}\), corresponding to about \(8.4\,\mathrm{au}\) in the plane of the sky at the adopted distance of \(49.85\pm0.15\,\mathrm{pc}\) from the much wider companion B. The discovery changed how astronomers could interpret the older observations: light previously analysed as coming from one star could contain contributions from two. [P1] (“Introduction”; “Observations”; “Results and Discussion”)

### Comparing the published results

Before comparing two numbers, ask **what was observed, whose property was inferred, and what assumptions connected the two?** Catanzaro et al. (2013) used photometry, interferometry and parallax to establish reference parameters for HD 71297, then compared them with estimates from spectroscopy. The 2024 discovery study instead fitted two stars using the measured \(K\)-band flux ratio and broadband photometry. It used MIST isochrones—models that predict stellar properties at a common age—assuming solar metallicity and zero rotation. [P2] (PDF p. 10, §7) [P1] (“Results and Discussion”)

| Quantity | 2013 analysis of HD 71297 [P2] (PDF p. 10, §7) | 2024 two-star fit [P1] (“Results and Discussion”) |
|---|---:|---:|
| Effective temperature | \(7810\pm90\,\mathrm{K}\) (reference estimate) | \(7880\,\mathrm{K}\) for Aa |
| Radius | \(1.97\pm0.14\,R_\odot\) | \(1.64\,R_\odot\) for Aa |
| Age | \(790\pm90\,\mathrm{Myr}\) | \(630\,\mathrm{Myr}\) for the system |

The temperatures differ by only \(70\,\mathrm{K}\), but that numerical closeness does not validate the radii or ages. The 2024 values in the table are model estimates without quoted uncertainties in the cited discussion; in particular, the angular diameters in the 2024 interferometric binary fit were **fixed from the isochrone results**, not independently measured by that fit. Using only the 2013 error bars to assign a statistical significance to the differences would therefore be misleading. [P2] (PDF p. 10, §7) [P1] (“Results and Discussion”)

The two studies also raise a question about chemistry. The 2013 spectrum showed moderate underabundances of several iron-peak elements, at odds with the historical marginal metallic-line (Am) classification. The discovery study suggested that Ab’s light might affect the inferred abundance pattern, but did not measure separate abundances for Aa and Ab. Likewise, the solar metallicity assumed in the isochrone fit is not a measurement of either star’s composition. [P2] (PDF pp. 8, 10) [P1] (“Introduction”; “Results and Discussion”)

### Worked example

#### 1. How much could blended light bias a radius estimate?

Consider an **illustrative flux-based estimate** in which an observer assigns all the bolometric flux of Aa and Ab to Aa, while keeping the distance and Aa’s effective temperature fixed. This is not a reconstruction of the 2013 radius determination. To estimate the size of the effect, use the 2024 **model** radii \(R_{\rm Aa}=1.64\,R_\odot\) and \(R_{\rm Ab}=1.14\,R_\odot\), and temperatures \(T_{\rm Aa}=7880\,\mathrm{K}\) and \(T_{\rm Ab}=6320\,\mathrm{K}\). [P1] (“Results and Discussion”)

The stars share a distance, so their bolometric flux ratio equals their luminosity ratio. From the Stefan–Boltzmann relation introduced in *Stellar evolution and fate*,
\[
f_{\rm bol}=\frac{F_{\rm Ab}}{F_{\rm Aa}}
=\left(\frac{1.14}{1.64}\right)^2
 \left(\frac{6320}{7880}\right)^4
\simeq 0.20.
\]
At fixed distance and temperature, inferred radius scales as the square root of flux. Assigning the combined flux to Aa therefore gives
\[
R_{\rm one\,star}
=R_{\rm Aa}\sqrt{1+f_{\rm bol}}
\simeq 1.64\sqrt{1.20}\,R_\odot
\simeq 1.80\,R_\odot.
\]
The radius is overestimated by about **10%** in this simplified example. That shows why a companion matters even if the inferred temperature barely changes. It does not explain the full difference between the published radii, or show how much the companion affected the earlier angular-diameter estimate.

#### 2. Where is the centre of light relative to the centre of mass?

An unresolved observation can track the **photocentre**, the flux-weighted position, rather than the barycentre, the mass-weighted position. Put Aa at zero along the line joining the inner pair and Ab at the measured projected offset \(\rho=167.9\,\mathrm{mas}\). Adopt the 2024 model masses \(1.66\,M_\odot\) and \(1.18\,M_\odot\), and the model-predicted \(V\)-band flux ratio \(F_{\rm Ab}/F_{\rm Aa}=0.20\). The flux ratio here is for the **\(V\) band**, not the bolometric ratio calculated above. [P1] (“Results and Discussion”)

The barycentre lies a fraction \(1.18/(1.66+1.18)\) of the way from Aa to Ab; the \(V\)-band photocentre lies a fraction \(0.20/(1+0.20)\) of the way along the same line. Subtracting their positions gives
\[
x_{\rm light}-x_{\rm mass}
=\left(\frac{0.20}{1.20}-\frac{1.18}{2.84}\right)
  (167.9\,\mathrm{mas})
\simeq -42\,\mathrm{mas}.
\]
The minus sign means that the light centre sits on Aa’s side of the mass centre: Ab contributes a larger share of the mass than of the visible light. This is a **conditional offset at the discovery epoch**, not a measured Gaia residual or an orbital semimajor axis. It illustrates why an unresolved astrometric fit must account for the passband and the changing separation vector as the stars orbit.

### What should astronomers measure next?

**The inner orbit is the most direct test of the stellar models.** The discovery paper’s roughly \(15\)-year period is a scale estimate obtained from the projected separation and model masses, not a measured orbital period. Repeated measurements of both separation and position angle would trace the relative orbit. With sufficient orbital coverage, its fitted semimajor axis and period would give a dynamical total mass through Kepler’s third law, without using the isochrone masses as inputs. If spectra yielded the orbital velocities of both stars, their velocity amplitudes would also give the mass ratio. Together, those measurements could test the two inferred masses individually. [P1] (“Results and Discussion”)

**Separating the stars’ light would test the chemistry.** Optical flux ratios and spectra that isolate the two components—spatially, or through their changing Doppler shifts if the lines can be separated—could show whether the unusual abundances persist in Aa after accounting for Ab. Time-series photometry addresses a different question: can any repeatable eclipse signal be distinguished from pulsation? The archive’s `EB*` label does not establish that eclipses occur, and resolving a companion does not establish that its orbit crosses our line of sight. [A0] [P2] (PDF pp. 8, 10) [P1] (“Introduction”; “Results and Discussion”)

### Key ideas

- Compare published values only after identifying the component, the observable and the assumptions behind the inference.
- A resolved companion can change the interpretation of older measurements: blended light affects flux-based radii, spectra and unresolved astrometry in different ways.
- An orbit measured over time would turn the estimated masses into a test of stellar evolution models.

### Scientific uncertainties

The close companion is resolved, but the cited discovery observation does not determine the inner orbit. The component masses, radii and system age remain model-dependent, and the influence of Ab on the reported chemistry has not been isolated. The poorly constrained outer orbit also limits predictions about how B will affect the inner pair and whether the system will eventually host a bound double white dwarf. [P1] (“Results and Discussion”)