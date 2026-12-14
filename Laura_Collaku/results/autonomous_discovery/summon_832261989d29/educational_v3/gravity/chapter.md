### General scientific theory

A star can reveal an unseen companion by changing how it moves across the sky. The clue is that gravity pulls on both bodies: the brighter star does not sit still while the fainter one goes around it. Newton’s law tells us how the pair moves, and Kepler’s laws tell us what that motion can reveal about the masses.

#### Newtonian gravitation and the centre of mass

Consider two stars of masses \(m_1\) and \(m_2\), with positions \(\mathbf r_1\) and \(\mathbf r_2\). Define the separation vector \(\mathbf r=\mathbf r_2-\mathbf r_1\) and its length \(r=|\mathbf r|\). Treat the stars as point masses, a good approximation when their separation is large compared with their sizes and departures from spherical symmetry are unimportant. The force on star 2 is
\[
\mathbf F_2=-\frac{Gm_1m_2}{r^3}\mathbf r.
\]
Here \(G\) is the gravitational constant. The minus sign means that the force points back toward star 1, and its magnitude is proportional to \(1/r^2\): doubling the separation quarters the force. Star 1 feels an equal and opposite force. [T2011] (PDF p. 28)

Let \(M=m_1+m_2\). The **centre of mass**, or **barycentre**, is
\[
\mathbf R=\frac{m_1\mathbf r_1+m_2\mathbf r_2}{M}.
\]
For an isolated pair, \(M\ddot{\mathbf R}=\mathbf F_1+\mathbf F_2=0\), so the barycentre moves at constant velocity even as the stars accelerate around it. Substituting \(\mathbf r_2=\mathbf r_1+\mathbf r\) gives
\[
\mathbf r_1-\mathbf R=-\frac{m_2}{M}\mathbf r,
\qquad
\mathbf r_2-\mathbf R=\frac{m_1}{M}\mathbf r.
\]
The stars stay on opposite sides of the barycentre. The more massive star makes the smaller excursion; neither star is fixed at the focus of the *other star’s barycentric orbit*. [T2015] (PDF p. 104)

To describe the **relative orbit**, subtract the two accelerations:
\[
\ddot{\mathbf r}
=\frac{\mathbf F_2}{m_2}-\frac{\mathbf F_1}{m_1}
=-\frac{G(m_1+m_2)}{r^3}\mathbf r.
\]
This looks like motion around a single central mass, but the mass in the relative equation is the **sum** of the two masses. That is why a binary orbit can weigh the pair. [T2015] (PDF p. 104)

#### Angular momentum and Kepler’s laws

Let \(\mathbf v=\dot{\mathbf r}\) be the relative velocity and define the **specific orbital angular momentum** \(\mathbf h=\mathbf r\times\mathbf v\). The pair’s orbital angular momentum about its barycentre is \(\mathbf L=\mu\mathbf h\), where \(\mu=m_1m_2/M\) is the reduced mass. Gravity acts along \(\mathbf r\), so it exerts no torque on the relative orbit:
\[
\frac{d\mathbf h}{dt}=\mathbf r\times\ddot{\mathbf r}=0.
\]
The fixed direction of \(\mathbf h\) defines the normal to the orbital plane. In a short time \(dt\), the separation vector sweeps out a triangle of area \(dA=\tfrac12|\mathbf r\times\mathbf v|\,dt\). Therefore
\[
\frac{dA}{dt}=\frac{h}{2},
\qquad h=|\mathbf h|.
\]
This is **Kepler’s second law**: equal areas are swept out in equal times. At closest and farthest approach, the velocity is entirely transverse. Since \(h=rv\) at those points, the stars move faster relative to each other at closest approach. [T2014] (PDF p. 78)

To see where the orbital shape comes from, let \(\phi\) be the angle in the orbital plane. Conservation of angular momentum gives \(r^2\dot\phi=h\). For \(h\ne0\), writing \(u=1/r\) turns the radial equation into
\[
\ddot r-r\dot\phi^2=-\frac{GM}{r^2}
\quad\Longrightarrow\quad
\frac{d^2u}{d\phi^2}+u=\frac{GM}{h^2}.
\]
Choosing \(\phi=0\) at closest approach gives the solution
\[
r=\frac{p}{1+e\cos\phi},\qquad p=\frac{h^2}{GM}.
\]
For \(0\le e<1\), this is an ellipse, with a circle as the \(e=0\) case. That is **Kepler’s first law**: the relative separation vector traces an ellipse with its origin at a focus. Each star traces a scaled ellipse about the barycentre. [T2011] (PDF p. 28) [T2014] (PDF p. 78)

The closest and farthest separations are \(p/(1+e)\) and \(p/(1-e)\). Their average is the relative semimajor axis \(a\), so \(p=a(1-e^2)\). The ellipse has area \(\pi a^2\sqrt{1-e^2}\). Dividing that area by the rate \(h/2\) and substituting \(h^2=GMa(1-e^2)\) gives **Kepler’s third law**:
\[
P^2=\frac{4\pi^2a^3}{G(m_1+m_2)}.
\]
Here \(P\) is the common orbital period, and \(a\) is the semimajor axis of the **relative** orbit, the sum of the two barycentric semimajor axes. It is not either star’s individual semimajor axis or the separation seen in a single image. A fitted \(a\) in physical units and a fitted \(P\) give the total dynamical mass. [T2014] (PDF p. 78) [T2015] (PDF p. 104)

#### Orbital energy: what makes an orbit bound?

In the barycentric frame, dividing the orbital kinetic and potential energies by \(\mu\) gives the specific orbital energy
\[
\varepsilon=\frac{v^2}{2}-\frac{GM}{r}.
\]
The kinetic term increases as the stars fall toward each other, while the potential term becomes more negative. Taking the scalar product of the relative equation of motion with \(\mathbf v\) shows that these changes cancel: \(d(v^2/2)/dt=-GM\dot r/r^2\), while \(d(-GM/r)/dt=+GM\dot r/r^2\).

For an ellipse, evaluate \(\varepsilon\) at closest approach, where \(r=a(1-e)\) and \(v=h/r\). Substituting \(h^2=GMa(1-e^2)\) yields
\[
\varepsilon=-\frac{GM}{2a},\qquad
E_{\rm orb}=-\frac{Gm_1m_2}{2a}.
\]
Rearranging the specific-energy equation gives the **vis-viva equation**,
\[
v^2=GM\left(\frac{2}{r}-\frac{1}{a}\right).
\]
At fixed masses, a smaller \(a\) means a more tightly bound orbit. At fixed \(a\), changing the eccentricity changes the angular momentum but not the energy or period. With the potential set to zero at infinite separation, negative energy describes a bound orbit; zero and positive energy describe parabolic and hyperbolic escape trajectories, respectively, for nonzero angular momentum. [T2011] (PDF p. 28)

### Applying the science to this discovery

Before the close companion to **2 Hydrae** was resolved, changes in the system’s apparent motion had already hinted at one. When two stars are unresolved, astrometry can track their **photocentre**—their light-weighted position—rather than their barycentre. The two need not coincide, so orbital motion can leave a signature even when the stars look like a single point. On 2022 December 29, VLTI/GRAVITY observations resolved the inner pair, **Aa and Ab**. The interferometric fit gave a sky-plane separation of \(167.9\) milliarcseconds, corresponding to about \(8.4\,\mathrm{au}\) at the adopted distance of \(49.85\pm0.15\,\mathrm{pc}\) from the wide companion B. [P1] (“1. Introduction”; “2. Observations”; “3. Results and Discussion”)

The paper reports a projected separation of roughly \(528\,\mathrm{au}\) for B. That contrast in scales motivates treating Aa and Ab as a two-body system for a first estimate: a distant star accelerates both inner stars in nearly the same direction, and it is the **difference** between those accelerations that perturbs their relative orbit. Over longer times, B can torque the inner orbit, so the inner pair’s angular momentum need not be conserved on its own even when the total angular momentum of the isolated triple is conserved. [P1] (“1. Introduction”; “3. Results and Discussion”)

### Worked example

**What does the 2022 snapshot tell us about the barycentre and the orbital timescale?**

Use the reported projected separation \(s_\perp\simeq8.4\,\mathrm{au}\) and the paper’s mass estimates \(m_{\rm Aa}=1.66\,M_\odot\) and \(m_{\rm Ab}=1.18\,M_\odot\). The separation in au is inferred from the fitted angular separation and the adopted distance. The masses are **not dynamical measurements**: they come from fitting MIST stellar-evolution models to photometry and the interferometric \(K\)-band flux ratio, assuming solar metallicity and zero rotation. The results section does not quote uncertainties for the fitted separation or these mass estimates. [P1] (“1. Introduction”; “3. Results and Discussion”)

1. **Locate the projected barycentre.** The model masses sum to \(2.84\,M_\odot\). Projecting the centre-of-mass equation onto the sky preserves the mass fractions, so the barycentre lies
   \[
   \frac{1.18}{2.84}(8.4\,\mathrm{au})\simeq3.5\,\mathrm{au}
   \]
   from Aa toward Ab, and about \(4.9\,\mathrm{au}\) from Ab. These are projected offsets inferred for that epoch, not fitted orbital semimajor axes.

2. **Estimate a period under an explicit assumption.** Use \(8.4\,\mathrm{au}\) as a trial value for the relative semimajor axis. In years, astronomical units and solar masses, Kepler’s third law gives
   \[
   \frac{P}{\mathrm{yr}}
   \simeq\sqrt{\frac{(a/\mathrm{au})^3}{M/M_\odot}}
   =\sqrt{\frac{8.4^3}{2.84}}
   \simeq14.4.
   \]
   This reproduces the paper’s estimate of **about \(15\) years**. It is an orbital timescale, not a measured period. The image gives only the sky-plane component of the separation at one instant, and even the true three-dimensional separation can differ from \(a\) on an eccentric orbit. At fixed mass, doubling the assumed \(a\) would lengthen the estimated period by \(2^{3/2}\), almost a factor of three. [P1] (“3. Results and Discussion”)

### Key ideas

- Both stars orbit their common barycentre. The more massive star moves through the smaller orbit.
- A central gravitational force conserves orbital angular momentum in an isolated pair, producing Kepler’s equal-area law. Orbital energy determines whether the pair is bound and, if bound, fixes the semimajor axis for given masses.
- Kepler’s third law can turn a fitted orbit into a dynamical mass. A single projected separation, as in the 2 Hydrae discovery observation, provides a scale but not an orbit.

### Scientific uncertainties

The discovery observation does not establish the inner orbit’s semimajor axis, eccentricity, inclination or period. Repeated resolved positions would trace the sky-plane orbit; radial velocities could help constrain the line-of-sight motion. The archive’s `EB*` label is not by itself confirmation of eclipses, and resolving Aa and Ab does not establish that either star passes in front of the other. [A0] [P1] (“2. Observations”; “3. Results and Discussion”)