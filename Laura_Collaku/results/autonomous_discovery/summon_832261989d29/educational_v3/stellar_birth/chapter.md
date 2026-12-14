### General scientific theory

#### Molecular clouds: where stars begin

A star begins to form when a dense patch of cold gas starts drawing in more material than pressure can push back. The patch may be only a small part of a **molecular cloud**, a region of interstellar gas in which most of the hydrogen is molecular, \(\mathrm{H_2}\). Dust and the gas itself shield cloud interiors from ultraviolet radiation that would otherwise break molecules apart. Dense, shielded cores can be as cold as about \(10\,\mathrm{K}\). At those temperatures, \(\mathrm{H_2}\) emits weakly, so astronomers often trace the gas with carbon monoxide (CO) emission. A bright CO line does not necessarily mean proportionally more gas: once the line becomes optically thick, photons from deeper in the cloud are less likely to escape. [T3002] (PDF p. 278)

Cooling helps explain why a dense patch can keep contracting. Compression heats the gas, but collisions can excite molecules, which then emit photons. If the photons escape, they carry energy away. Dust also radiates. As long as cooling is fast enough, the gas can contract without heating much, so pressure rises less rapidly than it would if the heat were trapped. [T3005] (PDF p. 179)

#### Gravitational collapse and the Jeans instability

Imagine making a slight overdensity in an otherwise uniform cloud. Gravity draws gas toward the overdensity; the resulting pressure gradient pushes it back. On small scales, pressure can communicate across the disturbance quickly enough to reverse the compression. On large scales, self-gravity can amplify it. The boundary between these outcomes is the **Jeans length**. [T3006] (PDF p. 228) [T3007] (PDF p. 622)

To find that boundary, take an initially static gas with background density \(\rho_0\). Assume the perturbations are small and isothermal, and neglect rotation, turbulence and magnetic fields. Write the fractional density perturbation as \(\delta=\delta\rho/\rho_0\), its velocity as \(\mathbf u\), and its gravitational potential as \(\phi\). The standard local Jeans calculation keeps the gravity of the perturbation, not the global gravity of the idealized uniform background. Mass conservation, the force equation and Poisson’s equation then give
\[
\frac{\partial\delta}{\partial t}=-\nabla\cdot\mathbf u,\qquad
\frac{\partial\mathbf u}{\partial t}=-c_s^2\nabla\delta-\nabla\phi,\qquad
\nabla^2\phi=4\pi G\rho_0\delta.
\]
Here \(c_s\) is the isothermal sound speed. The ideal-gas relation \(P=\rho k_{\rm B}T/(\mu m_{\rm H})\) gives \(c_s^2=k_{\rm B}T/(\mu m_{\rm H})\), where \(\mu m_{\rm H}\) is the mean mass per gas particle.

Differentiate the mass-conservation equation with respect to time and substitute the other two equations:
\[
\frac{\partial^2\delta}{\partial t^2}
=c_s^2\nabla^2\delta+4\pi G\rho_0\delta.
\]
For a sinusoidal disturbance with wavenumber \(k=2\pi/\lambda\) and time dependence \(e^{-i\omega t}\), this becomes
\[
\omega^2=c_s^2k^2-4\pi G\rho_0.
\]
The pressure term grows with \(k^2\), so short wavelengths oscillate. For long wavelengths, \(\omega^2<0\) and there is an exponentially growing solution. Setting \(\omega^2=0\) gives the threshold:
\[
\lambda_{\rm J}=c_s\sqrt{\frac{\pi}{G\rho_0}},\qquad
M_{\rm J}\equiv\frac{4\pi}{3}\rho_0
\left(\frac{\lambda_{\rm J}}{2}\right)^3
=\frac{\pi^{5/2}}{6}\frac{c_s^3}{G^{3/2}\rho_0^{1/2}}.
\]
The mass convention here is the mass inside a sphere of radius \(\lambda_{\rm J}/2\). At fixed composition, \(M_{\rm J}\propto T^{3/2}\rho_0^{-1/2}\): cooling or compression lowers the mass scale for instability. This is a threshold in an idealized gas, not a prediction of a star’s final mass. In a real cloud, turbulence can stir gas on large scales while compressing it into dense patches on smaller ones; magnetic fields, rotation and the cloud’s finite geometry also affect which patches collapse. [T3007] (PDF p. 622) [T3009] (PDF p. 189) [T3008] (PDF p. 449)

#### From a collapsing core to an accreting protostar

Early in collapse, radiation can escape and the gas can remain nearly isothermal. Eventually the center becomes opaque enough to trap heat. Pressure then builds a temporary **first hydrostatic core**. Further compression raises its central temperature to roughly \(2{,}000\,\mathrm{K}\), where molecular hydrogen starts to dissociate. Breaking the molecules absorbs energy that would otherwise raise the temperature and pressure, so the center collapses again. Once dissociation is largely complete, pressure can halt this second collapse and a compact **protostar** forms. Much of the original gas can still be outside it. [T3011] (PDF p. 452)

That surrounding gas rarely falls straight in. Recall from *Gravity and orbital motion* that material with specific angular momentum \(j\) has \(j=rv\) in a circular orbit. If the central protostar of mass \(M_*\) dominates gravity, then \(v^2=GM_*/r\). Combining the two gives the **circularization radius**
\[
r_{\rm c}=\frac{j^2}{GM_*}.
\]
This is the radius at which gas could settle into a circular orbit if it dissipated energy without losing angular momentum. To move farther inward through the disk, gas must shed angular momentum. Gravitational and magnetic stresses can transfer it outward, and disk winds can carry it away. [T3011] (PDF p. 452) [T3013] (PDF p. 455)

Accretion also supplies energy before sustained hydrogen fusion begins. A small mass \(\Delta m\) that moves from far away to near the protostar’s radius \(R_*\) releases gravitational energy of order \(GM_*\Delta m/R_*\). Dividing by the elapsed time gives the characteristic accretion power,
\[
L_{\rm acc}\sim\frac{GM_*\dot M}{R_*},
\]
where \(\dot M\) is the rate at which mass reaches the protostar. Some of this power can be radiated by the disk or near the stellar surface; some can heat the gas or help drive outflows. At fixed mass and radius, a higher accretion rate supplies more power. Outflows also remove gas, one reason the finished star need not contain all the mass of its parent core. [T3011] (PDF p. 452) [T3015] (PDF p. 450)

#### From protostar to main-sequence star

Once most of the envelope has been accreted or dispersed, a young star can keep shining as it contracts. Contraction raises the central temperature. For an object with sufficient mass, sustained core hydrogen fusion eventually supplies the energy the star radiates, marking its arrival on the **main sequence**. The appearance of a protostar and the start of sustained hydrogen burning are therefore distinct milestones. The order of the later stages also depends on mass: a sufficiently massive star can begin core hydrogen burning while it is still accreting. [T3011] (PDF p. 452) [T3013] (PDF p. 455)

### Applying the science to this discovery

For **2 Hydrae**, the observations show the outcome of star formation, not the collapsing gas. VLTI/GRAVITY resolved the inner pair Aa and Ab at a projected separation of \(167.9\,\mathrm{mas}\) on 2022 December 29, corresponding to about \(8.4\,\mathrm{au}\) at the adopted distance of \(49.85\pm0.15\,\mathrm{pc}\) from the wide companion. A fit to MIST stellar-evolution models, using photometry and the interferometric \(K\)-band flux ratio and assuming solar metallicity and zero rotation, gave \(1.66\,M_\odot\) for Aa, \(1.18\,M_\odot\) for Ab and a system age of \(630\,\mathrm{Myr}\). These are model estimates; the paper does not quote uncertainties for them. [P1] (“Introduction”) [P1] (“Observations”) [P1] (“Results and Discussion”)

Those masses give a constraint on any proposed birth history. **If Aa and Ab grew from a single gas reservoir, and their fitted masses approximate their masses at the end of accretion, that reservoir had to supply about \(2.84\,M_\odot\) to the two stars alone.** It would have needed more gas if some was ejected or left over. The measured separation constrains the present architecture, but it cannot be substituted for a Jeans length: it is a projected distance between stars at one epoch, whereas the Jeans length describes disturbances in gas before or during collapse. Accretion and interactions can change stellar separations after the first condensations form. [P1] (“Results and Discussion”) [T3009] (PDF p. 189) [T3013] (PDF p. 455)

### Worked example

**How does an illustrative Jeans mass compare with the mass needed to build Aa and Ab?** Take a hypothetical cold core at \(T=10\,\mathrm{K}\), with total gas-particle number density \(n=10^5\,\mathrm{cm^{-3}}=10^{11}\,\mathrm{m^{-3}}\) and mean particle mass \(\mu m_{\rm H}=2.33m_{\rm H}\). These are illustrative inputs, **not** measurements of 2 Hydrae’s natal gas.

1. **Find the mass density and sound speed.** Using \(m_{\rm H}\simeq1.67\times10^{-27}\,\mathrm{kg}\),
   \[
   \rho_0=\mu m_{\rm H}n\simeq3.9\times10^{-16}\,\mathrm{kg\,m^{-3}},
   \qquad
   c_s=\sqrt{\frac{k_{\rm B}T}{\mu m_{\rm H}}}\simeq0.19\,\mathrm{km\,s^{-1}}.
   \]
2. **Find the instability scale.** The thermal Jeans formulas give
   \[
   \lambda_{\rm J}\simeq2.1\times10^{15}\,\mathrm{m}\simeq0.067\,\mathrm{pc},
   \qquad
   M_{\rm J}\simeq0.91\,M_\odot.
   \]
   In the idealized gas, disturbances longer than this Jeans length can grow. A region containing one Jeans mass at this density has a mass of less than one solar mass; that is an instability scale, not the amount of gas ultimately available to an accreting system.
3. **Compare with a conditional mass budget.** Suppose one common reservoir supplied the inner pair and only an illustrative fraction \(\epsilon=1/3\) of its gas ended up in Aa and Ab. Using the published model masses,
   \[
   M_{\rm reservoir}=\frac{M_{\rm Aa}+M_{\rm Ab}}{\epsilon}
   =\frac{1.66+1.18}{1/3}\,M_\odot
   \simeq 8.5\,M_\odot.
   \]
   This is roughly nine Jeans masses **under the assumed gas conditions**. It does not predict nine stars, or even require that the initial reservoir fragment. The two calculations answer different questions: the Jeans calculation asks which disturbances can grow; the mass budget asks how much gas must be available to build a given pair. Neither the assumed efficiency nor the resulting reservoir mass is a measurement of 2 Hydrae. [P1] (“Results and Discussion”)

**Conceptual exercise.** If the hypothetical gas becomes eight times denser and twice as hot, what happens to its Jeans mass? Use \(M_{\rm J}\propto T^{3/2}\rho_0^{-1/2}\) to explain why compression does not always make smaller masses unstable.

### Key ideas

- Molecular gas and dust can radiate away the heat of compression, allowing dense regions to remain cold as they contract.
- The Jeans criterion compares pressure with self-gravity. It gives a scale for the onset of collapse, not a final stellar mass or a count of fragments.
- After a protostar forms, angular momentum shapes how gas accretes, and outflows limit how much of the reservoir becomes stellar mass. Sustained core hydrogen fusion marks a later milestone.

### Scientific uncertainties

The observations of 2 Hydrae do not identify its natal cloud or determine its initial temperature, density, angular momentum or accretion history. The inner pair’s model-dependent masses constrain the amount of material that had to reach the stars, but neither those masses nor the present projected separation tells us how the gas was first divided between them. [P1] (“Results and Discussion”)