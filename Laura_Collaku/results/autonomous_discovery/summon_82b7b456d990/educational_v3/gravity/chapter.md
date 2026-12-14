### General scientific theory

#### Gravity bends motion

Two stars passing near each other accelerate towards each other. If they have enough sideways motion, they can keep missing each other, falling around a common centre rather than colliding. Whether they return for another passage depends on their orbital energy; how fast they move at different points in the orbit depends on their angular momentum.

Let \(\mathbf r=\mathbf r_2-\mathbf r_1\) point from mass \(m_1\) to mass \(m_2\), and let \(r=|\mathbf r|\). Newton’s law gives the force on the second mass:
\[
\mathbf F_2=-\frac{Gm_1m_2}{r^3}\mathbf r,\qquad
\mathbf F_1=-\mathbf F_2.
\]
Here \(G\) is the gravitational constant. The minus sign denotes attraction, and the force magnitude falls as \(1/r^2\): doubling the separation reduces the force to one-quarter. The law applies to point masses and also describes the mutual force between non-overlapping, spherically symmetric bodies. Inside an extended mass distribution, one generally cannot put all the mass at the centre and use this same force law. [T2011] (PDF p. 28) [T2002] (PDF p. 47)

#### The centre of mass: both stars move

The **centre of mass**, or **barycentre**, is the mass-weighted position. With \(M=m_1+m_2\),
\[
\mathbf R=\frac{m_1\mathbf r_1+m_2\mathbf r_2}{M}.
\]
Taking two time derivatives gives \(M\ddot{\mathbf R}=\mathbf F_1+\mathbf F_2=0\) for an isolated pair. The barycentre moves at constant velocity while the stars orbit it. Measured from the barycentre, the stars lie on opposite sides and satisfy \(m_1|\mathbf r_1-\mathbf R|=m_2|\mathbf r_2-\mathbf R|\). The less massive star therefore travels on the larger orbit. If the two barycentric semimajor axes are \(a_1\) and \(a_2\), then \(m_1a_1=m_2a_2\), and the relative orbit has semimajor axis \(a=a_1+a_2\). [T2013] (PDF p. 77) [T2015] (PDF p. 104)

To find the changing separation, subtract the two stars’ accelerations:
\[
\ddot{\mathbf r}=\frac{\mathbf F_2}{m_2}-\frac{\mathbf F_1}{m_1}
=-\frac{GM}{r^3}\mathbf r.
\]
This is why the relative orbit tells us about the **sum** of the masses, not just the mass of the brighter star. [T2015] (PDF p. 104)

#### Angular momentum and Kepler’s three laws

Write \(\mathbf v=\dot{\mathbf r}\). The angular momentum of the pair about its barycentre is \(\mathbf L=\mu\mathbf h\), where \(\mu=m_1m_2/M\) is the **reduced mass** and \(\mathbf h=\mathbf r\times\mathbf v\) is the angular momentum per unit reduced mass. Gravity acts along the separation vector, so it cannot exert a torque on the relative orbit:
\[
\frac{d\mathbf h}{dt}=\mathbf r\times\ddot{\mathbf r}=0.
\]
A nonzero \(\mathbf h\) fixes the orbital plane. In time \(dt\), the separation vector sweeps out a small triangle of area \(\tfrac12|\mathbf r\times\mathbf v|\,dt\). Thus \(dA/dt=h/2\), where \(h=|\mathbf h|\). This is **Kepler’s second law**: equal areas are swept out in equal times. At the nearest and farthest points, the velocity is perpendicular to the separation, so \(rv=h\) there. The stars move faster relative to each other at the nearer point. [T2014] (PDF p. 78)

**Kepler’s first law** describes the shape. For a bound, nonradial two-body orbit, the relative trajectory is an ellipse with the force centre at one focus. To see where the shape comes from, let \(\nu\) be the orbital angle measured from closest approach and set \(u=1/r\). Since \(r^2\dot\nu=h\), we have \(\dot r=-h\,du/d\nu\). Substituting into the radial equation \(\ddot r-r\dot\nu^2=-GM/r^2\) gives
\[
\frac{d^2u}{d\nu^2}+u=\frac{GM}{h^2},
\qquad
r=\frac{h^2/(GM)}{1+e\cos\nu}.
\]
The eccentricity \(e\) sets the shape: \(e=0\) is a circle, and \(0<e<1\) is a noncircular ellipse. Evaluating the radius at the two ends of the ellipse gives \(r_{\rm near}=a(1-e)\), \(r_{\rm far}=a(1+e)\), and \(h^2=GMa(1-e^2)\). [T2014] (PDF p. 78)

For **Kepler’s third law**, divide the ellipse’s area \(\pi a^2\sqrt{1-e^2}\) by the constant sweep rate \(h/2\). Substitution gives
\[
P=2\pi\sqrt{\frac{a^3}{GM}},
\qquad
P^2=\frac{4\pi^2a^3}{G(m_1+m_2)}.
\]
At fixed total mass, a wider orbit takes longer. At fixed semimajor axis, a more massive pair completes the orbit sooner. For a binary, \(a\) is the semimajor axis of the **relative** orbit, not the semimajor axis of either star alone or the separation in a single image. [T2014] (PDF p. 78) [T2015] (PDF p. 104)

#### Orbital energy: return or escape?

With the potential energy set to zero at infinite separation, integrating the inverse-square force gives \(U=-Gm_1m_2/r\). In the barycentric frame the kinetic energy is \(\tfrac12\mu v^2\), so the conserved orbital energy per unit reduced mass is
\[
\epsilon=\frac{E}{\mu}=\frac{v^2}{2}-\frac{GM}{r}.
\]
At closest approach, \(v=h/r_{\rm near}\). Inserting \(h^2=GMa(1-e^2)\) and \(r_{\rm near}=a(1-e)\) yields
\[
\epsilon=\frac{GM(1+e)}{2r_{\rm near}}-\frac{GM}{r_{\rm near}}
=-\frac{GM}{2a}.
\]
The total orbital energy is therefore \(E=-Gm_1m_2/(2a)\). A smaller \(a\) means a more tightly bound pair, and at fixed \(a\) the energy does not depend on eccentricity. Rearranging gives the **vis-viva equation**, \(v^2=GM(2/r-1/a)\): as the stars draw closer, their potential energy decreases and their relative speed rises. For nonradial motion in this ideal model, negative energy gives a bound ellipse, zero energy is the parabolic escape threshold, and positive energy gives an unbound hyperbola. [T2011] (PDF p. 28) [T2014] (PDF p. 78)

### Applying the science to this discovery

**The parallax of NGC 7789 875 gives a physical scale, not an orbit.** The SIMBAD entry identifies the stellar source as Gaia DR3 1995009805037420672 and reports a parallax of \(0.495\pm0.0109\) milliarcseconds (mas), attributed to Gaia catalogue bibcode `2020yCat.1350....0G`. [A0] At the approximate distance of \(2.02\) kpc inferred in the preceding chapter, \(1\) mas on the sky corresponds to about \(2.02\) astronomical units (AU) in projection. That is the conversion needed to turn a fitted angular orbit into the physical semimajor axis in Kepler’s third law. It does not turn a single apparent separation into an orbit or establish that the star has a companion.

There is also a distinction between **a companion orbit** and **motion in a cluster or through the Galaxy**. Repeated Doppler shifts consistent with orbital motion can help identify a binary; an orbit fit can then distinguish that motion from the system’s overall radial velocity. [T2013] (PDF p. 77) To assess membership in NGC 7789, the relevant comparison is instead whether the star’s parallax and proper motion, and its systemic radial velocity when available, are consistent with the cluster population. The catalogue name alone does not verify membership. Even if membership were verified, motion within a cluster would generally respond to its distributed mass and neighbouring stars, not to a single point mass at its centre. Likewise, the Galactic orbits studied by Tarricq and colleagues describe cluster motion through the Milky Way, not binary motion around a stellar barycentre. [P5] (PDF p. 4, §2.3) [P2] (PDF pp. 2, 13)

### Worked example

**What total mass would a hypothetical resolved binary have at this distance?** Use the catalogue parallax for NGC 7789 875 only to set the distance scale. The fitted relative angular semimajor axis \(\alpha=1.00\) mas and period \(P=2.00\) years are **illustrative inputs**, not measurements of this source. Assume the angular fit has accounted for inclination and that the two-body approximation applies.

1. **Convert angle to length.** By the definition of the parsec, a length of \(1\) AU subtends \(1\) mas at \(1\) kpc. Using the inferred distance from [A0],
   \[
   a=\left(\frac{\alpha}{1\,\mathrm{mas}}\right)
     \left(\frac{d}{1\,\mathrm{kpc}}\right)\mathrm{AU}
   \simeq 2.02\,\mathrm{AU}.
   \]
2. **Apply Kepler’s third law.** In AU, years and solar masses, the two-body law gives
   \[
   \frac{m_1+m_2}{M_\odot}
   \simeq \frac{(a/\mathrm{AU})^3}{(P/\mathrm{yr})^2}
   =\frac{(2.02)^3}{(2.00)^2}\simeq 2.06.
   \]
3. **Propagate the quoted parallax uncertainty alone.** Holding the illustrative angle and period fixed, the inferred mass scales as \(d^3\), or as \(\varpi^{-3}\) under direct parallax inversion. To first order,
   \[
   \frac{\sigma_M}{M}\simeq 3\frac{\sigma_\varpi}{\varpi}
   =3\frac{0.0109}{0.495}\simeq 0.066.
   \]
   The parallax contributes about \(0.14\,M_\odot\) of formal uncertainty to this illustrative result. This does not include a parallax zero-point correction or any uncertainty in a real orbit fit.

The result is the **combined mass of the hypothetical pair**, not a mass estimate for NGC 7789 875. To divide the total between the stars, we would also need a mass ratio, obtainable in principle from the ratio of their barycentric semimajor axes.

### Key ideas

- Both bodies orbit their barycentre; the less massive body traces the larger orbit.
- A central force exerts no torque on the relative orbit. Conservation of angular momentum explains Kepler’s equal-area law.
- A fitted relative semimajor axis and period give the total mass of an isolated pair. Orbital energy distinguishes a bound orbit from an escape trajectory.
- Parallax supplies a distance scale for orbital measurements, but it cannot establish an orbit on its own.

### Scientific uncertainties

The catalogue parallax supplies an approximate distance scale for NGC 7789 875. The evidence summarized here does not establish cluster membership or a companion orbit for the source. It therefore does not support a target-specific dynamical mass, orbital energy, or angular momentum.