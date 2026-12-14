### What “near-contact” means for RU Ursae Minoris

Two stars can eclipse one another without coming close to touching. An eclipse is an overlap **on the sky**; Roche-lobe filling concerns the **three-dimensional surface** of a star in the gravitational and centrifugal field of the binary. The distinction is central to RU Ursae Minoris. Three studies call it a near-contact system and report solutions in which the cooler star fills its Roche lobe. Two of them explicitly describe the hotter star as close to filling its own. The agreement is meaningful, but the supplied abstracts do not show whether the observations require that particular configuration rather than a closely detached or shallow overcontact one. [P1] [P2] [P3]

Here the stars are labeled **H**, the hotter component, and **C**, the cooler component, following the temperature ordering in the published models. Neither label specifies which eclipse is deeper, which star is larger, or which star is more massive. The mass ratio throughout is \(q=M_{\rm C}/M_{\rm H}\), a positive dimensionless number that is not assumed to be less than unity. P1 describes the hotter primary as the more massive star in its interpretation; that ordering is a reported result, not a consequence of the labels. P2 and P3 describe the modeled pair as F0 plus a cooler K-type star, with P3 specifying K5. The archive selection lists `EB*` for V* RU UMi, while the supplied scientific classification remains unresolved. The eclipsing-binary label does not identify which star, if either, fills its lobe. [A0] [P1] [P2] [P3]

In Roche geometry, the distinction is as follows:

| Configuration | What the stellar surfaces do |
|---|---|
| **Detached** | Both stars have separate surfaces lying wholly inside their respective critical lobes. Both can be very close to filling without either actually doing so. |
| **Semidetached, H filling** | H reaches the inner critical surface; C lies inside its lobe. |
| **Semidetached, C filling** | C reaches the inner critical surface; H lies inside its lobe. This is the configuration reported by P1–P3. |
| **Marginal contact** | Both surfaces reach the inner critical surface and meet at a point in the idealized geometry, but there is no finite neck. |
| **Overcontact** | A common photospheric equipotential extends through a finite neck around the inner Lagrange point, while remaining closed inside the outer critical boundary. |

“Near-contact” is not another equipotential topology. In the interpretation advanced for RU UMi, it adds a claim to semidetachment: **C fills, and H underfills by only a small amount.** Testing that claim means determining not just which surface reaches the critical boundary, but also how the shortfall of the other surface is defined and measured.

### Building the Roche potential

Start with a circular Newtonian orbit. Let \(a\) be the distance between the stellar centers, \(P\) the orbital period, \(n=2\pi/P\) the orbital angular frequency, and \(G\) the gravitational constant. In SI units, \(a\) is in metres, \(P\) in seconds, \(n\) in radians per second, and the masses in kilograms. Subtracting the two stars’ equations of motion gives the relative acceleration: its magnitude is \(G(M_{\rm H}+M_{\rm C})/a^2\), directed along the line between them. Circular motion also requires a relative acceleration of magnitude \(n^2a\). Equating them gives

\[
n^2a=\frac{G(M_{\rm H}+M_{\rm C})}{a^2},
\qquad
a=\left[\frac{G(M_{\rm H}+M_{\rm C})P^2}{4\pi^2}\right]^{1/3}.
\]

This is Kepler’s third law for the **relative** orbit: \(a\) is the sum of the two barycentric orbital radii, not the orbital radius of either star alone. A period fixes a relation between total mass and separation, not the separation by itself. A normalized light curve can constrain sizes in units of \(a\) without yielding sizes in solar radii.

Now rotate with the orbit about the barycenter, taking \(z\) along the orbital angular momentum. In the classical Roche approximation, each star contributes a monopole gravitational potential centered on its mass center. The stellar surfaces are taken to rotate synchronously with the orbit. If the stellar centers are at \(\mathbf r_{\rm H}\) and \(\mathbf r_{\rm C}\), the effective potential per unit mass is

\[
\Phi(\mathbf r)=
-\frac{GM_{\rm H}}{|\mathbf r-\mathbf r_{\rm H}|}
-\frac{GM_{\rm C}}{|\mathbf r-\mathbf r_{\rm C}|}
-\frac{1}{2}n^2(x^2+y^2),
\]

in \(\mathrm{m^2\,s^{-2}}\). The first two terms give gravitational acceleration through \(-\nabla\Phi\); the last gives the centrifugal acceleration away from the rotation axis. A parcel moving in this frame also experiences Coriolis acceleration, but that term vanishes for material at rest in the rotating frame. A static fluid obeys \(\nabla p=-\rho\nabla\Phi\), where \(p\) is pressure and \(\rho\) is mass density. Pressure is constant along an equipotential in this idealization, which is why an equipotential is a useful model for a stellar surface. It is not a hydrodynamic solution for a stream through the inner Lagrange point, and it neglects departures from the monopole approximation, eccentricity, and asynchronous rotation. [T4010]

#### Locating the inner Lagrange point

Let \(u\) be distance along the line from H to C in units of \(a\), so H lies at \(u=0\) and C at \(u=1\). Write \(m=M_{\rm C}/(M_{\rm H}+M_{\rm C})=q/(1+q)\); the barycenter is then at \(u=m\). Divide \(\Phi\) by \(G(M_{\rm H}+M_{\rm C})/a\). On the line between the stars the dimensionless potential is

\[
\phi(u)=-\frac{1-m}{u}-\frac{m}{1-u}-\frac12(u-m)^2.
\]

By symmetry the transverse gradient vanishes on that line. The inner Lagrange point \(L_1\) is therefore the root in \(0<u<1\) of

\[
F(u)\equiv \frac{d\phi}{du}
=\frac{1-m}{u^2}-\frac{m}{(1-u)^2}-(u-m)=0.
\]

The first term rises without bound at the H end and the second tends to minus infinity at the C end. Moreover,

\[
F'(u)=-\frac{2(1-m)}{u^3}-\frac{2m}{(1-u)^3}-1<0.
\]

There is exactly one root between the centers, readily found by bisection for a specified \(q\). Equal masses place it at \(u=1/2\). It is a maximum of \(\phi\) along the line between the stars but a minimum in the transverse directions locally: the positive gravitational curvature in either transverse direction exceeds the centrifugal curvature there. Thus \(L_1\) is a **saddle**, not a minimum at which matter simply collects.

With the sign convention above, a closed surface around one star below the saddle potential is confined to that star’s side. At the saddle the two critical lobes touch. Just above the saddle, a closed common surface can pass through the neck, until it reaches an outer opening. This explains why a small change in fitted surface potential can change the classification even when the predicted light curves change very little. It also explains why lobe filling allows mass transfer without measuring its rate: the geometry locates the opening, not the density or velocity of gas flowing through it. [T4010]

### How full is a Roche lobe?

A Roche lobe has no single geometric radius. The distance to the surface is different toward the companion, away from it, and along the rotation axis. A useful common measure is the **volume-equivalent radius**: the radius of a sphere with the same volume as the lobe. For star \(j\) with companion \(k\), define \(s=M_j/M_k\). The Eggleton approximation to the volume-equivalent lobe radius is

\[
E(s)\equiv\frac{R_{{\rm L},j}}{a}
=\frac{0.49s^{2/3}}{0.6s^{2/3}+\ln(1+s^{1/3})}.
\]

Consequently, \(R_{{\rm L},{\rm H}}/a=E(1/q)\) and \(R_{{\rm L},{\rm C}}/a=E(q)\). Interchanging those arguments interchanges the assigned lobe sizes. At equal masses both lobe radii are about \(0.379a\), even though \(L_1\) lies \(0.5a\) from each star. The comparison illustrates why a distance toward \(L_1\) cannot be substituted for a volume radius.

For separate stellar surfaces or surfaces just at the critical boundary, define

\[
r_j=\frac{R_{{\rm vol},j}}{a},
\qquad
f_j=\frac{R_{{\rm vol},j}}{R_{{\rm L},j}}.
\]

Then \(f_j<1\) indicates underfilling and \(f_j=1\) indicates critical filling in the model. Overcontact is better diagnosed by the topology and potential of the common surface than by assigning two independent stellar filling factors. Also, **95% of a lobe radius is not 95% of a lobe volume**. The former corresponds to \(0.95^3\simeq0.857\) of the volume; the latter corresponds to \(0.95^{1/3}\simeq0.983\) of the radius. A directional radius or a percentage defined using potentials would be a different quantity again. P1 reports that the hotter star fills 95% of its inner lobe, but the supplied abstract does not define the percentage or give its uncertainty. It cannot be entered as a verified \(f_{\rm H}=0.95\) in this convention. [P1]

The mass ratio matters even if the fractional stellar radii are held fixed. To see why, put \(t=s^{1/3}\). Differentiating the approximation gives

\[
\alpha(s)\equiv\frac{d\ln E}{d\ln s}
=\frac13\left[
2-\frac{1.2t^2+t/(1+t)}{0.6t^2+\ln(1+t)}
\right].
\]

Thus small changes in a fit satisfy

\[
\begin{aligned}
\delta\ln f_{\rm H}&=\delta\ln r_{\rm H}+\alpha(1/q)\,\delta\ln q,\\
\delta\ln f_{\rm C}&=\delta\ln r_{\rm C}-\alpha(q)\,\delta\ln q .
\end{aligned}
\]

Increasing \(q\) shrinks H’s lobe and enlarges C’s, so at fixed stellar radii H moves **toward** filling and C moves **away** from it. In a real fit the fractional radii shift as well. A credible uncertainty on the lobe shortfall must therefore include their covariance with \(q\), not just an error bar on a radius at one adopted mass ratio.

### What the eclipse contacts actually measure

An **eclipse contact** is a tangency between projected stellar limbs; it is unrelated to whether the stars are in physical contact. To derive what the timings measure, approximate the stars as spheres in a circular orbit. Take the inclination \(i\) to be the angle between the orbital angular momentum and the line of sight, with \(i=90^\circ\) for an edge-on orbit. Let \(\theta=2\pi(\varphi-\varphi_{\rm conj})\) be orbital angle measured from conjunction, where \(\varphi\) is phase in cycles. One can choose two sky-plane components of the relative position to be \(a\sin\theta\) and \(a\cos\theta\cos i\). Their quadrature sum is the projected center-to-center distance \(d_\perp\):

\[
\frac{d_\perp^2}{a^2}
=\sin^2\theta+\cos^2\theta\cos^2 i
=\cos^2 i+\sin^2 i\,\sin^2\theta.
\]

At conjunction \(d_\perp/a=|\cos i|\). First and fourth contacts occur when the disks first touch and finally separate. There \(d_\perp/a=r_{\rm H}+r_{\rm C}\), using \(r_j\) as the fractional spherical radius in this approximation. If \(\theta_{\rm out}\) is the magnitude of the contact angle, then

\[
(r_{\rm H}+r_{\rm C})^2
=\cos^2 i+\sin^2 i\,\sin^2\theta_{\rm out},
\qquad
\Delta\varphi_{14}=\frac{\theta_{\rm out}}{\pi}.
\]

If one disk lies fully inside the other in projection for a finite interval, there are also second and third contacts. At either inner tangency,

\[
(r_{\rm H}-r_{\rm C})^2
=\cos^2 i+\sin^2 i\,\sin^2\theta_{\rm in}.
\]

This interval can be a total occultation of the smaller star when it is behind, or a complete transit of the smaller disk against the larger star when it is in front. A flat light-curve floor is not the definition of internal contact: during a transit the smaller star may cross regions of differing brightness, and even the unobscured light need not be constant. The useful information is the additional geometric constraint on the **radius difference**. [T4020]

For a partial eclipse without inner tangencies, the outer width chiefly constrains a combination of inclination and summed radii. A more inclined orbit can give the same width with smaller stars. In the circular spherical limit, measuring both outer widths does not supply two independent equations: the projected trajectory repeats at the other conjunction. The eclipse depths and ingress and egress shapes add information, but the blocked area is weighted by an unknown surface-brightness pattern. Radius ratio, temperature contrast, limb darkening, and extra light can compensate for one another. Notably, \(q\) does not appear in the spherical contact equations at all. For distorted stars, \(q\) can affect the projected silhouettes, but the contact equations must then be replaced by tangencies between actual model surfaces. [T4020] [T4026]

#### Worked example: the same contacts, different lobe assignments

Consider a **synthetic** partial-eclipse binary, not a fit to RU UMi. Set \(r_{\rm H}=E(2)\simeq0.440\), \(r_{\rm C}=E(0.40)\simeq0.303\), and \(i=74^\circ\). The projected separation at conjunction is about \(0.276a\): smaller than the radius sum \(0.743a\), but larger than the radius difference \(0.137a\). The disks overlap without inner contacts. The outer-contact equation gives \(\theta_{\rm out}\simeq0.80\) radians and a first-to-fourth contact duration of about \(0.255\) orbital cycles. Raising the inclination to \(80^\circ\) would give that same outer width with a radius sum of about \(0.728\).

Even if the original radii and inclination were known exactly, changing \(q\) would change what they imply:

| Trial \(q\) | \(R_{{\rm L},{\rm H}}/a\) | \(R_{{\rm L},{\rm C}}/a\) | Interpretation of the fixed illustrative radii |
|---:|---:|---:|---|
| 0.30 | 0.485 | 0.281 | C’s radius exceeds its lobe radius; these radii are inconsistent with separate Roche surfaces at this \(q\). |
| 0.40 | 0.460 | 0.303 | C fills by construction; H reaches about 96% of its lobe radius. |
| 0.45 | 0.449 | 0.312 | Both underfill, at about 98% and 97% of their lobe radii. |
| 0.50 | 0.440 | 0.321 | H fills by construction; C reaches about 94% of its lobe radius. |

The first row does **not** demonstrate an overcontact solution; a common surface would have to be calculated and tested. Nor does the table show that the other rows predict identical full light curves. Tidal distortion changes silhouettes and projected areas. The example isolates what the contact angles alone leave ambiguous: even the identity of the lobe-filling star can depend on the adopted \(q\).

### What multiband light-curve synthesis adds

A synthesis code constructs a surface for each component from the trial mass ratio and surface potential, or a common surface in an overcontact model. It then determines which surface elements are visible and not occulted at each phase. Schematically, the observed flux in passband \(b\) is

\[
F_b(\varphi)=
\frac{1}{D^2}\sum_{j={\rm H,C}}
\int_{\mathcal V_j(\varphi)}
I_{b,j}(\mu,T_{\rm eff},g,\ldots)\,\mu\,dA
+F_{3,b}.
\]

Here \(D\) is distance, \(dA\) is physical surface area, \(\mu\) is the cosine of the angle between the outward normal and line of sight, \(I_{b,j}\) is the passband-integrated emergent intensity, and \(\mathcal V_j\) contains only surface elements seen by the observer. In an overcontact model the sum can be understood as a partition of the common surface. \(F_{3,b}\) is uneclipsed light in the aperture. For relative photometry the overall scale is normalized, so knowing the distance does not by itself remove the mass-ratio or lobe-filling ambiguity. Model fluxes should also be averaged over the actual exposure durations when those durations appreciably smear ingress or egress.

Each item in the integrand has a distinct effect on the inference:

- **Limb darkening** changes intensity with viewing angle. In a simple linear law, \(I_b(\mu)=I_b(1)[1-u_b(1-\mu)]\), with dimensionless coefficient \(u_b\). Near ingress the companion first covers a faint limb, not a patch of average brightness. The law and its coefficients depend on passband and atmosphere; inaccuracies can change the inferred ingress shape and hence the fitted radii or inclination.
- **Gravity darkening** changes the intrinsic flux across a distorted star because the local effective gravity \(g=|\nabla\Phi|\) varies. A model may use \(T_{\rm eff}\propto g^{\beta_T}\), in which case the local bolometric flux scales as \(g^{4\beta_T}\). A temperature exponent and a flux exponent are not interchangeable, and the same prescription need not suit both stars. The vanishing effective gravity at the ideal \(L_1\) saddle also cautions against treating a local atmosphere law there as a detailed model of the gas flow.
- **Tidal distortion** changes both the eclipse silhouettes and the flux outside eclipse as the changing aspect presents different projected areas. To leading order, the companion’s quadrupolar tidal potential at radius \(R_j\) scales as \(GM_kR_j^2/a^3\). Compared with the star’s own potential scale \(GM_j/R_j\), this gives the dimensionless ratio \((M_k/M_j)(R_j/a)^3\). The strongest ellipsoidal variation generally occurs twice per orbit. It gives photometry some leverage on \(q\), but its amplitude trades off against radius, inclination, brightness weighting, and dilution. Near lobe filling, a numerical surface calculation is preferable to the leading-order scaling.
- **Irradiation** changes the brightness of the facing hemisphere. A local energy-balance approximation adds a reprocessed fraction of incident flux to the intrinsic flux. That approximation does not guarantee local reradiation or capture heat redistribution. If the facing hemisphere is modeled incorrectly, the resulting phase-dependent flux can be mistaken for a different temperature contrast or surface pattern.
- **Spots** change the brightness distribution without requiring a corresponding change in stellar shape. A cool region can produce asymmetry between the two orbital maxima or across an eclipse. Its area, location, and temperature contrast are not generally determined uniquely from an unresolved light curve. P3 modeled its data with a cool spot on C. P1 reports that historical light curves show variable asymmetry around secondary minimum and that a variable cool spot on C’s inner hemisphere best represented those variations in its analyses. These are light-curve interpretations, not direct images of C. [P1] [P3]
- **Third light** dilutes both eclipses and out-of-eclipse modulation. If \(\ell_{3,b}\) is the fraction of the local out-of-eclipse baseline contributed by uneclipsed extra flux, the observed fractional eclipse depth is \(d_{\rm obs}=(1-\ell_{3,b})d_{\rm binary}\). An unmodeled contribution can therefore be absorbed into the inferred inclination, radius ratio, or surface-brightness ratio. Including a third-light test is not evidence that RU UMi has a third stellar component.

The geometry of simultaneous observations should be common to all bands within the adopted photospheric model. The intensities need not be: the hotter star can dominate more strongly in a blue band, while the cooler star and its surface structure can carry more relative weight in a red band. Fitting bands separately is a useful diagnostic. If a lobe-filling result appears in one filter but not another, the first question is whether the difference comes from brightness modeling, contamination, or sampling—not whether the lobe changed size with wavelength. When fitting different epochs, the orbital geometry can be linked while allowing spot patterns and dataset-specific flux offsets to vary. That distinction is especially relevant given the variability reported in P1. [P1]

### Reassessing the published geometry on common terms

The supplied RU UMi abstracts support a comparison of the **configurations reported**, not a numerical reanalysis of the observations.

| Study | Observations or analysis described in the abstract | Geometry in the H/C convention |
|---|---|---|
| **P3 (2001)** | \(U\), \(B\), and \(V\) photometry from 1998 and 1999; light-curve modeling with a cool spot on the secondary. | The data favor semidetachment with **C filling**; **H** is described as near its lobe boundary. [P3] |
| **P2 (2006)** | Observations in 2003 analyzed with the Wilson–Devinney code. | A semidetached solution with **C filling**. The abstract does not quantify H’s shortfall. [P2] |
| **P1 (2008)** | CCD observations from December 1999 to April 2000 and again in March 2003; the abstract mentions analyses of velocity and light curves and of light curves alone. | **C fills** in the reported solution, and **H** is reported at 95% of its inner lobe under an unspecified percentage convention. [P1] |

There is no disagreement among these abstracts about the favored filling star. There is a difference in what can be carried forward: P3 provides a qualitative statement about H, P2’s abstract leaves H’s shortfall unquantified, and P1 gives a percentage that cannot yet be converted to a common radius convention. The observing dates and data provenance also matter. Both P1 and P2 discuss observations from 2003; the abstracts do not establish how independent those observations or the adopted constraints are. Agreement among three reports should not be counted as three independent measurements of a lobe-filling factor. [P1] [P2] [P3]

A quantitative comparison would first recover each solution’s component definitions, \(q\), \(i\), fitted potentials, and radius definitions. If a study uses \(M_{\rm H}/M_{\rm C}\), invert its mass ratio; if it defines star 1 as the star eclipsed at a reference minimum, map that label to H or C using the study’s temperature or spectral assignment. Directional radii should not be averaged and treated as volume radii without checking the definition. Where potentials are tabulated, reconstructing and integrating the model surfaces can give like-for-like values of \(r_j\). Potential values themselves are comparable only after aligning the coordinate origin, scaling, sign, and rotation assumptions.

The next step would be to fit the same light curves under detached, H-filling, C-filling, and overcontact hypotheses. At each trial \(q\), the allowed potentials, inclination, and brightness parameters must be reoptimized or marginalized over. Compare how each solution predicts the **contact regions, eclipse depths in each band, and out-of-eclipse modulation**, not only its aggregate residual. Repeat the comparison with plausible limb-darkening and irradiation prescriptions, alternate spot models, and bounded third light. A semidetached fit fixes one surface at \(L_1\) by construction; its reported exact filling factor is not an independent measurement of filling. The evidence is whether fits that are *not* required to fill approach the same boundary, and whether competing configurations leave residuals that survive changes in the brightness model. Very close to the boundary, the difference may be smaller than the data can resolve.

The SD1 and SD2 shorthand needs a separate convention check. A definition that numbers components **by mass** and uses the digit to specify the filling component calls a more-massive filler SD1 and a less-massive filler SD2. That definition must not be applied using eclipse-depth labels in place of mass ordering. P4 distinguishes the more-massive-filling and less-massive-filling cases, while P8 uses the term SD2 in an Algol context; their supplied abstracts do not by themselves document the precise convention of each RU UMi study. P1’s reported ordering and filling assignment would be consistent with the less-massive-filling case under the mass-ordered definition, but the clearest description supported here is **reported semidetached, with the cooler component filling**, not a newly assigned SD subtype. [P1] [P4] [P8]

### When a dynamical mass ratio can decide the issue

If spectra resolve lines from both stars, their orbital radial-velocity semiamplitudes provide a direct mass ratio. Let \(K_{\rm H}\) and \(K_{\rm C}\) be the semiamplitudes, and \(a_{\rm H}\) and \(a_{\rm C}\) the radii of their circular orbits about the barycenter. The center-of-mass condition gives \(M_{\rm H}a_{\rm H}=M_{\rm C}a_{\rm C}\). Since \(K_j=na_j\sin i\),

\[
q=\frac{M_{\rm C}}{M_{\rm H}}
=\frac{a_{\rm H}}{a_{\rm C}}
=\frac{K_{\rm H}}{K_{\rm C}},
\qquad
a\sin i=\frac{P}{2\pi}(K_{\rm H}+K_{\rm C}).
\]

The projection factor cancels from the ratio. The sum, together with the inclination from eclipse modeling, yields \(a\) and converts the fractional radii to physical radii. Kepler’s law gives the corresponding projected total mass,

\[
(M_{\rm H}+M_{\rm C})\sin^3 i
=\frac{P(K_{\rm H}+K_{\rm C})^3}{2\pi G}.
\]

These relations require velocities that trace the two stellar centers of mass. Line blending, rotational broadening, and nonuniform brightness across a distorted or irradiated star can bias velocities inferred from line centroids. Spectra around quadrature, when the two orbital velocities are most separated, help distinguish the components; coverage over the orbit is needed to fit reliable semiamplitudes and check the circular approximation. An orbit obtained from the lines of only one star instead supplies a mass function, not the direct ratio above. [T4008] [T4026]

Photometry is not intrinsically incapable of discriminating between Roche configurations. Well-resolved inner contacts, strong ellipsoidal modulation, and consistent multiband eclipse profiles can make the allowed geometry quite restrictive. Where the eclipses are partial and the candidate configurations lie close to the lobe boundary, a precise double-lined \(q\) is especially valuable: it fixes the two dimensionless lobe radii independently of brightness modeling. It is decisive **if** the competing light-curve solutions require different mass ratios and only one remains viable at the dynamical value. It is not sufficient if, at the same \(q\), uncertainties in the fractional radii still span the critical surface. In that case the limiting evidence is the eclipse and surface-brightness modeling, not the orbit’s mass ratio.

P1’s mention of velocity-curve analysis is a reason to inspect that analysis before calling RU UMi’s mass ratio purely photometric or proposing spectroscopy as if none existed. The supplied abstract does not state the two semiamplitudes, their uncertainties, or how velocity information constrained the geometric solution. The available record therefore does not establish whether an existing dynamical ratio already rejects the alternative configurations. [P1]

### Evidence gaps and scientific uncertainties

The strongest object-specific conclusion is that **P1–P3 favor a semidetached RU UMi with C filling its Roche lobe**, with P1 and P3 placing H near its own boundary. The archive’s eclipsing-binary designation is consistent with that interpretation but does not adjudicate it. No material supplied here establishes a confirmed reclassification, a finite overcontact neck, or a convention-checked SD subtype. [A0] [P1] [P2] [P3]

The missing items that would change the assessment are specific: the definition and uncertainty of P1’s 95%; the fitted mass ratios, inclinations, potentials, and fractional radii on common conventions; the light curves and sampling needed to determine whether either eclipse has resolved inner contacts; and the radial-velocity measurements and their treatment in the combined fit. There is also no common cross-band comparison showing how strongly the preferred configuration depends on the treatment of spots, irradiation, limb darkening, and dilution. The partial-eclipse example explains a possible ambiguity; it does not establish that RU UMi’s eclipses are partial.

The classification test is ultimately whether the cooler star remains at the critical surface and the hotter star measurably inside it when the **same** photometry is tested against competing geometries at an independently constrained \(q\). If those fits cannot distinguish a slight underfill from a critical surface, the published near-contact interpretation remains favored, but the precise Roche topology remains unresolved.