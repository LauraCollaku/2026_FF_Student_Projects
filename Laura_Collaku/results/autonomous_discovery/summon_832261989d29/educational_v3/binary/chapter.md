### General scientific theory

Two stars can pass in front of each other as seen from Earth without coming anywhere near each other in space. The resulting dip in brightness is an **eclipse**. Whether a pair eclipses depends on how we view its orbit; whether the stars are detached or exchanging mass depends on how large they are compared with the space available to them. A binary’s light and motion let us investigate these two questions separately.

#### How one collapsing cloud can make two stars

In *The birth of stars*, we saw that gravity can overcome gas pressure in a cold molecular cloud. Collapse need not produce a single centre: if two or more dense regions become self-gravitating, they can collapse separately. This is **fragmentation**. The Jeans mass from that chapter gives an intuition for why it happens. At fixed sound speed \(c_s\), the characteristic mass needed for collapse scales as \(M_{\rm J}\propto \rho^{-1/2}\). If the gas density \(\rho\) rises by a factor of 100 while cooling keeps the temperature nearly constant, \(M_{\rm J}\) falls by a factor of 10. Smaller regions can then collapse under their own gravity. This scaling explains why fragmentation is possible, not how many stars a particular cloud will make. [T4003] (PDF p. 490) [T4001] (PDF p. 180)

A companion can form in a separate condensation within a collapsing core, or it can form later in a massive disk around a young star. In a disk, self-gravity must overcome pressure and orbital shear, and the gas must cool efficiently enough for a growing clump to keep contracting. If two protostars remain gravitationally bound, they can become a binary. Their initial masses and spacing need not survive unchanged: the stars can accrete at different rates, and interactions with gas or other young stars can reshape their orbit. A present-day separation or mass ratio is therefore a clue to formation, not a record of it.

#### Detached, semidetached, and contact binaries

Imagine watching a circular binary in a frame that rotates with the stars. In this frame, the gravity of both stars and the centrifugal effect together define an *effective potential*. The critical surface through the inner Lagrange point \(L_1\), between the stars, outlines a **Roche lobe** around each one. If a star expands to fill its lobe, gas near its surface can flow through \(L_1\) toward its companion. [T4020] (PDF p. 145)

| Configuration | What the stars are doing |
|---|---|
| **Detached** | Both stars fit inside their Roche lobes. Neither undergoes Roche-lobe overflow. |
| **Semidetached** | One star fills its lobe and can transfer gas through \(L_1\); the other remains inside its own lobe. |
| **Contact** | Both stars fill or overfill their lobes, and their outer layers meet at or around \(L_1\). |

These configurations can change as the stars evolve. For example, an initially more massive star can expand first, fill its Roche lobe, and transfer enough gas to become the *less* massive star. Its more advanced evolutionary state then reflects its earlier mass, not its current one. None of these configurations guarantees an eclipse: even a contact binary can be viewed face-on. [T4019] (PDF p. 150) [T4007] (PDF p. 80)

#### Eclipse geometry and light curves

Start with two spherical stars of radii \(R_1\) and \(R_2\) in a circular orbit with centre-to-centre separation \(a\). Define the inclination \(i\) as the angle between the orbital axis and the line of sight: \(i=0^\circ\) is face-on and \(i=90^\circ\) is edge-on. Let \(\phi\) be the orbital angle measured from conjunction, when one star passes closest to the line of sight to the other. One component of their separation on the sky is \(a\sin\phi\). The other, \(a\cos\phi\), is shortened by projection to \(a\cos\phi\cos i\). Adding these perpendicular components in quadrature gives
\[
d_\perp(\phi)=a\sqrt{\sin^2\phi+\cos^2\phi\cos^2 i}.
\]
The minimum projected separation is therefore \(d_{\min}=a|\cos i|\). The stellar disks overlap, and an eclipse occurs, if
\[
a|\cos i|<R_1+R_2.
\]
This is why stars that are small compared with their separation eclipse only when seen very nearly edge-on. In an eccentric orbit, the stars can be at different separations at the two conjunctions, so the circular criterion cannot simply be applied with \(a\) as their instantaneous separation. [T4006] (PDF p. 79) [T4007] (PDF p. 80)

**First and fourth contact** mark the start and end of the overlap. If \(d_{\min}<|R_1-R_2|\), the smaller disk fits entirely inside the larger in projection, and there are also two internal contacts. This produces total occultation if the smaller star is *behind*, but a transit across the larger disk if it is *in front*. Eclipse duration measures the length of the path across the disks divided by the projected relative speed. In a central eclipse, if the stars are small compared with \(a\), that path from first to fourth contact is approximately \(2(R_1+R_2)\) and the speed is approximately \(2\pi a/P\), where \(P\) is the orbital period. The duration thus constrains \((R_1+R_2)/a\); an off-centre passage can shorten the eclipse without making either star smaller. [T4006] (PDF p. 79) [T4007] (PDF p. 80)

A **light curve** records flux over time. If the rear star has uniform surface brightness, blocking an overlap area \(A_{\rm ov}\) removes the same fraction of its light as of its disk area:
\[
\frac{\Delta F}{F_0}
=\frac{F_{\rm back}}{F_0}\,
 \frac{A_{\rm ov}}{\pi R_{\rm back}^2},
\]
where \(F_0\) is the total out-of-eclipse flux and \(F_{\rm back}\) is the contribution of the rear star in the observing band. This is why eclipse depth depends on both *how much area* is hidden and *which star* is behind. The deeper dip is called the **primary eclipse**. In real light curves, stellar disks are usually dimmer near their edges (*limb darkening*), and light from an unresolved third star can dilute both dips. In a circular orbit the two conjunctions are half a period apart; in an eccentric orbit, the eclipses need not be. [T4006] (PDF p. 79) [T4007] (PDF p. 80)

#### What the mass ratio measures

Define \(q=M_2/M_1\), keeping track of which star is numbered 1. From the centre-of-mass relation in *Gravity and orbital motion*, \(M_1a_1=M_2a_2\), where \(a_1\) and \(a_2\) are the semimajor axes of the two stars’ orbits around their common barycentre. Thus \(q=a_1/a_2\): the less massive star travels on the larger orbit. [T4016] (PDF p. 76)

If both stars’ spectral lines can be tracked, their Doppler shifts give radial-velocity semiamplitudes \(K_1\) and \(K_2\). In a circular orbit \(K_j=(2\pi a_j/P)\sin i\) for star \(j\). Dividing cancels the period and the projection factor:
\[
q=\frac{M_2}{M_1}=\frac{a_1}{a_2}=\frac{K_1}{K_2}.
\]
The result also holds for eccentric Keplerian orbits, because the same eccentricity factor enters both semiamplitudes. The ratio can therefore be measured without knowing the inclination, provided both velocity curves are detectable. A single velocity amplitude does not give \(q\) on its own, and a brightness ratio is not a substitute for a mass ratio. [T4017] (PDF p. 78) [T4018] (PDF p. 108)

### Applying the science to this discovery

Near-infrared VLTI/GRAVITY observations on 2022 December 29 resolved **Aa and Ab**, the inner pair of 2 Hydrae. The fitted angular separation was \(167.9\,\mathrm{mas}\), corresponding to about \(8.4\,\mathrm{au}\) **in projection** at the distance the authors adopted from the wide companion B, \(49.85\pm0.15\,\mathrm{pc}\). B itself was reported at a projected separation of about \(528\,\mathrm{au}\). This hierarchy tells us which stars form the inner pair, but it does not tell us whether they formed as separate condensations or whether one formed in a disk. [P1] (§1, “Introduction”; §2, “Observations”; §3, “Results and Discussion”)

The model radii of Aa and Ab add up to only about \(0.013\,\mathrm{au}\), far smaller than their separation on the observing date. At that spacing, a circular pair with comparable masses would be comfortably detached. The observation is consistent with detachment, but a single projected separation does not establish how close the stars get at periastron. Nor does resolving the pair establish that it eclipses. The archive labels 2 Hydrae `EB*`, but the interferometric discovery establishes a companion, not an eclipse. The study also identifies Aa as a \(\delta\) Scuti pulsator, so intrinsic brightness changes must be distinguished from any dips caused by occultation. [A0] [P1] (§1, “Introduction”; §3, “Results and Discussion”)

### Worked example

**What do the published estimates imply for the mass ratio and the alignment needed for an eclipse?** The discovery paper estimates \(M_{\rm Aa}=1.66\,M_\odot\), \(M_{\rm Ab}=1.18\,M_\odot\), \(R_{\rm Aa}=1.64\,R_\odot\), and \(R_{\rm Ab}=1.14\,R_\odot\). These are **model estimates**, not dynamical masses or eclipse-derived radii. The authors fit MIST isochrones to the interferometric \(K\)-band flux ratio and photometry, assuming solar metallicity and zero rotation. Section 3 does not quote uncertainties for the individual masses and radii. [P1] (§3, “Results and Discussion”)

1. **Calculate the model mass ratio.** Taking Aa as star 1,
   \[
   q_{\rm Ab/Aa}=\frac{1.18\,M_\odot}{1.66\,M_\odot}\simeq 0.71.
   \]
   If both radial-velocity curves were measured, this mass ratio would predict \(K_{\rm Ab}/K_{\rm Aa}=1/q\simeq1.41\): the less massive Ab would have the larger velocity swing. This is a prediction from the model masses, not a velocity measurement.

2. **Test the eclipse geometry under a circular-orbit assumption.** The model radii give
   \[
   R_{\rm Aa}+R_{\rm Ab}=2.78\,R_\odot\simeq0.0129\,\mathrm{au}.
   \]
   For a circular orbit the true separation is \(a\), so \(a\) must be at least as large as the reported projected separation of about \(8.4\,\mathrm{au}\). The eclipse condition then requires
   \[
   |\cos i|<\frac{R_{\rm Aa}+R_{\rm Ab}}{a}
   \ \lesssim\ \frac{0.0129}{8.4}
   \simeq1.54\times10^{-3}.
   \]
   In that circular model, the orbit would have to lie within about \(0.09^\circ\) of edge-on, or even closer if \(a\) is larger. This is a requirement, **not** an inclination estimate. If the orbit is eccentric, the stars could be much closer at conjunction than they were on the observing date, and this bound would not follow.

3. **Distinguish a flux ratio from an eclipse depth.** The same study predicts \(F_{\rm Ab}/F_{\rm Aa}=0.20\) in the \(V\) band. If Ab were completely hidden behind Aa and the photometry included only the inner pair, the lost fraction would be \(0.20/(1+0.20)\simeq0.17\), or about **17%**. Light from B, if included, would dilute the dip further. This is a conditional light-curve prediction, not a reported eclipse. [P1] (§3, “Results and Discussion”)

### Key ideas

- A collapsing core or a young star’s disk can fragment to form companions. Subsequent accretion and orbital evolution can change the masses and spacing.
- Roche-lobe filling determines whether a binary is detached, semidetached, or in contact. Projected overlap determines whether it eclipses.
- Eclipse timing constrains geometry; eclipse depth depends on the blocked area and the light contributed by the star behind.
- The less massive star has the larger barycentric orbit and radial-velocity semiamplitude. For a double-lined pair, \(q=M_2/M_1=K_1/K_2\).

### Scientific uncertainties

The interferometric observation establishes Aa–Ab at a measured projected separation, not a full orbit. The inclination, closest approach, and eclipse status are not established here, and the ratio \(q\simeq0.71\) depends on the stellar models. Repeated measurements of the relative positions could constrain the orbit; velocity curves for both stars would test the mass ratio directly.