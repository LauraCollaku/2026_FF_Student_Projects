### General scientific theory

Gravity did not switch off when the protostar stopped collapsing. Instead, compression raised the pressure inside it until the pressure difference across each layer could support that layer’s weight. The star could then change slowly while still losing energy from its surface. To understand its interior, we need to answer two different questions: **what supports the star, and how does energy get out?**

#### Stellar plasma and its equation of state

Deep inside an ordinary star, temperatures are high enough to strip electrons from atoms. The result is a **plasma**: a gas of mobile ions and electrons that is nearly electrically neutral on large scales. Both ions and electrons contribute to gas pressure, even though the ions account for nearly all the mass. Cooler layers can be only partly ionized, so the number of free particles per kilogram can change with depth. [T5002] (PDF p. 475)

An **equation of state** tells us how pressure depends on density, temperature, and composition. Where the particles behave as a classical ideal gas and the radiation is close to local thermal equilibrium, the pressure is approximately
\[
P=P_{\rm gas}+P_{\rm rad},\qquad
P_{\rm gas}=nk_{\rm B}T=\frac{\rho k_{\rm B}T}{\mu m_{\rm u}},
\qquad
P_{\rm rad}=\frac{a_{\rm R}T^4}{3}.
\]
Here \(n\) counts the gas particles per unit volume, \(\rho\) is mass density, \(k_{\rm B}\) is Boltzmann’s constant, \(\mu m_{\rm u}=\rho/n\) is the mean mass per particle, \(m_{\rm u}\) is the atomic mass unit, and \(a_{\rm R}\) is the radiation constant. [T5002] (PDF p. 475)

To see why composition matters, count the particles in a fully ionized hydrogen–helium mixture. Each hydrogen atom yields two particles per roughly one atomic mass unit; each helium atom yields three per roughly four atomic mass units. For hydrogen and helium mass fractions \(X\) and \(Y\), neglecting heavier elements, this gives
\[
\frac{1}{\mu}\simeq 2X+\frac{3}{4}Y.
\]
An illustrative mixture with \(X=0.70\) and \(Y=0.30\) has \(\mu\simeq0.62\). At the same density and temperature, a gas with more particles per kilogram has higher gas pressure. Radiation pressure behaves differently: doubling \(T\) increases \(P_{\rm rad}\) sixteenfold, while it only doubles \(P_{\rm gas}\) at fixed density and ionization. The ideal-gas expression is a starting point, not a universal rule: in a dense white dwarf, for instance, electron degeneracy changes the equation of state. [T5002] (PDF p. 475) [T5001] (PDF p. 460)

#### Hydrostatic equilibrium: the pressure difference supports the weight

Take a thin radial slice with thickness \(dr\) and cross-sectional area \(A\). The inner face is pushed outward by \(P(r)A\); the outer face is pushed inward by \(P(r+dr)A\). The net outward pressure force is \(-A(dP/dr)\,dr\). The slice has mass \(\rho A\,dr\), so its weight is \(\rho A\,dr\,g\). Equating the two forces and using spherical symmetry gives
\[
\frac{dP}{dr}=-\rho g=-\frac{Gm(r)\rho}{r^2},
\]
where \(m(r)\) is the mass enclosed within radius \(r\), and \(G\) is the gravitational constant. It is the **pressure gradient**, not high pressure by itself, that supplies the outward force. The minus sign says that pressure falls outward. [T5006] (PDF p. 117) [T5009] (PDF p. 120)

This equation also explains why an ordinary stellar interior is much hotter than its surface. For a star of total mass \(M\) and radius \(R\), estimate a characteristic pressure drop as \(P_\star/R\) and a characteristic gravity as \(GM/R^2\). Then \(P_\star/\rho_\star\sim GM/R\). If gas pressure dominates, the equation of state gives
\[
T_{\rm scale}\sim\frac{\mu m_{\rm u}}{k_{\rm B}}\frac{GM}{R}.
\]
This is an order-of-magnitude **interior temperature scale**, not a central temperature: the real density, gravity, and temperature all vary with radius. [T5009] (PDF p. 120)

#### The four stellar structure equations

In a spherical, slowly evolving star, four equations describe the change in enclosed mass \(m\), pressure \(P\), luminosity \(L\), and temperature \(T\) with radius. A shell of volume \(4\pi r^2dr\) adds a mass \(dm=4\pi r^2\rho\,dr\). If it supplies net heat at a rate \(\epsilon\) per kilogram in a thermally steady model, it adds a luminosity \(dL=\epsilon\,dm\). Together with hydrostatic balance and a prescription for the temperature gradient, this gives [T5011] (PDF p. 432) [T5012] (PDF p. 474)
\[
\begin{aligned}
\frac{dm}{dr}&=4\pi r^2\rho &&\text{(mass)},\\
\frac{dP}{dr}&=-\frac{Gm\rho}{r^2} &&\text{(force balance)},\\
\frac{dL}{dr}&=4\pi r^2\rho\,\epsilon &&\text{(energy balance)},\\
\frac{dT}{dr}&=\frac{T}{P}\,\nabla\,\frac{dP}{dr},
\qquad \nabla\equiv\frac{d\ln T}{d\ln P}
&&\text{(energy transport)}.
\end{aligned}
\]
Here \(L(r)\) is the total power flowing outward through the sphere at \(r\); \(\epsilon\) is in \(\mathrm{W\,kg^{-1}}\). A shell with \(\epsilon=0\) can still carry a large luminosity: it passes along energy supplied farther in. A contracting star can also supply luminosity by releasing energy as its structure changes; hydrostatic balance alone does not imply thermal steady state. [T5011] (PDF p. 432) [T5002] (PDF p. 475) [T5015] (PDF p. 132)

To solve the equations, a model needs the equation of state, the composition, the energy generation rate, and a way to calculate transport. It also needs boundary conditions: \(m=L=0\) at the centre, and the interior must match an atmosphere at the outside. The effective temperature \(T_{\rm eff}\) is defined by the emergent luminosity, \(L(R)=4\pi R^2\sigma T_{\rm eff}^4\), where \(\sigma\) is the Stefan–Boltzmann constant. It is not the temperature of the deep interior. [T5002] (PDF p. 475) [T5012] (PDF p. 474)

#### When radiation gives way to convection

In opaque layers, photons travel only a short distance before interacting with matter. Energy diffuses outward because the radiation energy density \(u=a_{\rm R}T^4\) is higher on the hot side of a layer than on the cool side. If \(\kappa\) is the opacity per unit mass used for diffusion, the photon mean free path is \(1/(\kappa\rho)\). Multiplying the energy-density gradient by the diffusion coefficient \(c/(3\kappa\rho)\), with \(c\) the speed of light, yields the radiative flux:
\[
F_{\rm rad}
=-\frac{c}{3\kappa\rho}\frac{du}{dr}
=-\frac{4a_{\rm R}cT^3}{3\kappa\rho}\frac{dT}{dr}.
\]
Radiation therefore needs a steeper temperature gradient to carry the same flux through a more opaque layer. To test whether radiation can carry **all** the local luminosity, set \(F_{\rm rad}=L/(4\pi r^2)\), solve for \(dT/dr\), and divide by the hydrostatic pressure gradient in logarithmic form. The required gradient is [T5007] (PDF p. 128) [T5012] (PDF p. 474)
\[
\nabla_{\rm rad}=\frac{3\kappa LP}{16\pi a_{\rm R}cGmT^4}.
\]

Now imagine nudging a small parcel outward in a layer of uniform composition. It expands to match the lower surrounding pressure. If it exchanges little heat during the displacement, it cools along the **adiabatic** gradient \(\nabla_{\rm ad}\). When \(\nabla_{\rm rad}>\nabla_{\rm ad}\), the surrounding temperature drops faster than the parcel’s. The parcel arrives warmer and less dense than its surroundings, so buoyancy keeps it rising. This is the **Schwarzschild criterion** for convection. In deep layers where convection is efficient, the actual gradient is often close to \(\nabla_{\rm ad}\), not to the steeper gradient radiation alone would require. Near the surface, convection can be less efficient. [T5014] (PDF p. 130) [T5015] (PDF p. 132)

For a monatomic ideal gas with fixed ionization and negligible radiation pressure, \(\nabla_{\rm ad}=2/5\). As an illustration, if a layer initially requires \(\nabla_{\rm rad}=0.25\), doubling its opacity with the other local quantities held fixed raises the required gradient to \(0.50\). The radiative state would now be unstable to convection. The value \(0.50\) is the gradient **radiation alone would need**, not the final gradient after the layer adjusts. [T5014] (PDF p. 130) [T5015] (PDF p. 132) [T5017] (PDF p. 68)

### Applying the science to this discovery

The 2022 VLTI/GRAVITY observations resolved 2 Hydrae’s close companion Ab next to the bright primary Aa, which the discovery paper describes as a \(\delta\) Scuti pulsator. The interferometric flux ratio, combined with infrared and visible photometry, let the authors fit the two stars with MIST stellar-evolution models. For Aa they inferred \(M=1.66\,M_\odot\), \(R=1.64\,R_\odot\), and \(T_{\rm eff}=7880\,\mathrm{K}\), assuming solar metallicity and zero rotation. The fitted radius was not a direct measurement of Aa’s disk: the authors fixed the angular diameters in the interferometric fit using the stellar models. A hydrostatic model describes the background structure about which the primary pulsates, not its instantaneous motion. [P1] (“Introduction”; “Observations”; “Results and Discussion”)

The two stars also show why it matters to identify which component produces which signal. The discovery paper reports an X-ray luminosity of \((8\pm1)\times10^{28}\,\mathrm{erg\,s^{-1}}\) for 2 Hydrae and proposes the cooler Ab as the source. Surface convection can help sustain the magnetic activity that heats a stellar corona, so a companion offers a physical explanation for the X-rays without requiring a strongly active outer convection zone in Aa. The system-level X-ray signal does not, by itself, locate the emitting star or map either star’s interior. [P1] (“Introduction”; “Results and Discussion”) [T5004] (PDF p. 151)

### Worked example

**What do Aa’s fitted mass and radius tell us about its surface gravity and interior temperature scale?** Use the model-inferred \(M=1.66\,M_\odot\) and \(R=1.64\,R_\odot\). The paper does not quote uncertainties for those estimates in its results section, so the calculations below are approximate consequences of that fit, not new measurements. [P1] (“Results and Discussion”)

**1. Calculate the surface gravity.** Using \(g_\odot\simeq274\,\mathrm{m\,s^{-2}}\),
\[
g_{\rm Aa}=g_\odot\frac{M/M_\odot}{(R/R_\odot)^2}
=274\,\mathrm{m\,s^{-2}}\frac{1.66}{1.64^2}
\simeq169\,\mathrm{m\,s^{-2}}.
\]
Aa’s fitted mass is greater than the Sun’s, yet its model surface gravity is only about \(62\%\) as large: the larger radius more than offsets the extra mass. In the usual spectroscopic convention, \(\log g=\log_{10}[g/(\mathrm{cm\,s^{-2}})]\), this gives \(4.23\). An earlier photometric analysis of HD 71297, before the close companion was resolved, reported a mean \(\log g=4.17\pm0.17\) dex across its calibrations. The values are compatible, but the earlier analysis was not a measurement of Aa’s light in isolation. [P2] (PDF p. 3, §4.1) [P1] (“Results and Discussion”)

**2. Estimate an interior temperature scale.** Assume a gas-pressure-dominated interior and use the illustrative fully ionized mixture above, \(\mu\simeq0.62\); that composition is **not** a measurement of Aa’s interior. Then
\[
T_{\rm scale}\sim
\frac{0.62\,m_{\rm u}}{k_{\rm B}}\frac{GM_\odot}{R_\odot}
\frac{1.66}{1.64}
\simeq 1.4\times10^7\,\mathrm{K}.
\]
The contrast with the fitted \(T_{\rm eff}=7880\,\mathrm{K}\) is the point: the surface flux and the pressure needed to support the star describe very different thermal conditions. The estimate explains why the deep interior can be on a scale of millions of kelvin without determining the temperature of any particular layer. [T5009] (PDF p. 120) [P1] (“Results and Discussion”)

### Key ideas

- In a stellar plasma, ions and electrons both contribute to gas pressure. Ionization and composition change the number of particles per kilogram.
- Hydrostatic equilibrium balances gravity against the outward force from the pressure gradient. It does not imply that energy transport or slow evolution has stopped.
- The four structure equations track mass, pressure, luminosity, and temperature. Radiation transports energy by diffusion; convection can develop when radiation alone would require too steep a temperature gradient.

### Scientific uncertainties

The published mass, radius, and effective temperature for Aa depend on the adopted stellar models and their composition and rotation assumptions. The observations discussed here constrain global properties, not the location of Aa’s convective boundaries or its central temperature. Likewise, Ab is a proposed source of the system’s X-rays, not a component-level identification from the X-ray observation. [P1] (“Introduction”; “Results and Discussion”)