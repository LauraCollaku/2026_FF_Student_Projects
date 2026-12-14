### General scientific theory

#### Reading the Hertzsprung–Russell diagram

A red giant can have a cooler surface than the Sun and still give off far more light. A young white dwarf can have a much hotter surface and give off less. The difference is **surface area**: a giant has an enormous radiating surface, while a white dwarf packs a stellar remnant into a sphere roughly the size of Earth. The Hertzsprung–Russell (H–R) diagram makes these differences visible. [T8002] (PDF p. 22) [T8014] (PDF p. 156)

In a physical H–R diagram, the vertical axis gives **bolometric luminosity** \(L\), the total power emitted across all wavelengths. The horizontal axis gives **effective temperature** \(T_{\rm eff}\), with hotter stars on the **left** and cooler stars on the right. Both axes are commonly logarithmic. An observational version can instead use absolute magnitude in a specified band and a colour index; brighter stars still go higher, even though brighter magnitudes are numerically smaller. Colour is a proxy for temperature, not a direct measurement of it: dust reddening and stellar composition can change the colour. [T8001] (PDF p. 55, §6.4) [T8002] (PDF p. 22, §1.4.1)

The radiation chapter gives us the link between the two axes. By definition, a star with effective temperature \(T_{\rm eff}\) emits a total surface flux \(\sigma T_{\rm eff}^{4}\), where \(\sigma\) is the Stefan–Boltzmann constant. Multiplying that power per unit area by the surface area of a spherical star gives its luminosity. Dividing by the same relation for the Sun makes the radius easy to read from the diagram:

\[
L=4\pi R^2\sigma T_{\rm eff}^{4},
\qquad
\frac{R}{R_\odot}
=\left(\frac{L}{L_\odot}\right)^{1/2}
 \left(\frac{T_{\rm eff}}{T_{{\rm eff},\odot}}\right)^{-2}.
\]

Thus, at the same temperature, a star 100 times as luminous has 10 times the radius. The **main sequence** runs from hot and luminous at the upper left to cool and faint at the lower right. Red giants sit above the cool part of this band because they are large. Hot white dwarfs sit below the main sequence because they are small. [T8002] (PDF p. 22) [T8014] (PDF p. 156)

#### How mass changes a star’s path

The main sequence is **not** a path that a single star travels from top to bottom. It is a band occupied by stars of different masses that are all fusing hydrogen in their cores. An **evolutionary track** follows one model star of a specified initial mass and composition through time. An **isochrone** does the opposite: it joins model stars of different masses at one age. In a coeval population, the most massive stars still burning core hydrogen mark the *main-sequence turnoff*. Older populations turn off at lower masses. [T8008] (PDF p. 485, §10.2) [T8012] (PDF p. 67, §8.4)

Initial mass influences both the conditions inside a star and the fuels its core can eventually ignite. As we saw in the nuclear-energy chapter, hotter cores favour the strongly temperature-sensitive CNO cycle over the proton–proton chain. The smallest red dwarfs can mix hydrogen throughout much of the star by convection and consume it slowly. In stars like the Sun, once central hydrogen is depleted, the helium-rich core contracts and hydrogen continues fusing in a surrounding shell. The envelope expands and the surface cools, moving the star towards the giant region even as its luminosity rises. [T8008] (PDF p. 485) [T8009] (PDF p. 142, §6.1.4)

Sun-like and many intermediate-mass stars go on to fuse helium into carbon and oxygen. After core helium burning ends, hydrogen and helium burn in shells during the **asymptotic giant branch** (AGB) phase. Winds remove the envelope and expose the core, usually a carbon–oxygen **white dwarf**. Electron degeneracy pressure supports the remnant; without sustained fusion, it radiates stored heat and cools. Much more massive stars can ignite successive fuels and build an iron-group core. Fusion beyond that point cannot provide the energy needed to sustain the core. Collapse can leave a **neutron star** or a **black hole**, with or without a bright supernova. The boundary between remnant types is not a single universal birth mass: composition, mass loss and interaction with a companion can all change the outcome. [T8009] (PDF p. 142) [T8010] (PDF p. 508, §10.4.1) [T8014] (PDF p. 156)

#### Why more massive stars run out of fuel sooner

A main-sequence lifetime is approximately **available nuclear energy divided by average power output**. If \(M\) is the star’s mass, \(X\) its initial hydrogen mass fraction, and \(f\) the effective fraction of the star whose initial hydrogen supply is consumed during core burning, then the hydrogen mass used is about \(fXM\). If fusion releases an effective energy \(\eta c^2\) per unit mass of hydrogen consumed, the energy budget gives

\[
t_{\rm MS}\simeq \frac{\eta f XMc^2}{\langle L\rangle_{\rm MS}},
\]

where \(\langle L\rangle_{\rm MS}\) is the luminosity averaged over the main sequence, not necessarily the luminosity measured today. If the available fuel fraction and composition are similar, and luminosity scales approximately as \(L\propto M^{3.5}\) over the mass range of interest, then

\[
t_{\rm MS}\propto \frac{M}{M^{3.5}}=M^{-2.5}.
\]

The exponent is a rule of thumb, not a universal law: the mass–luminosity relation changes with mass, and mixing changes how much fuel is available. The robust result is that more massive main-sequence stars generally have more fuel but spend it much faster. A solar-mass star spends roughly \(10\) billion years on the main sequence; this is the duration of **core hydrogen burning**, not the star’s current age or the time until it becomes a remnant. [T8002] (PDF p. 22, §1.4) [T8011] (PDF p. 484, §10.1.5) [T8012] (PDF p. 67)

### Applying the science to this discovery

**2 Hydrae offers a comparison between two stars of the same inferred age but different masses.** Near-infrared interferometry resolved the bright primary Aa and its close companion Ab. The 2024 study used their measured \(K\)-band flux ratio and the system’s photometry to fit MIST isochrones, assuming solar metallicity and zero rotation. The fit gave masses of \(1.66\,M_\odot\) for Aa and \(1.18\,M_\odot\) for Ab, and a common age of \(630\,\mathrm{Myr}\). These are model estimates, not dynamical mass measurements or a directly measured age. The fit puts Aa above and to the left of Ab on the H–R diagram: it is both hotter and more luminous. [P1] (“3. Results and Discussion”)

The mass difference also explains the **order** of their predicted evolution. The more massive Aa should exhaust its core hydrogen first. The study projects that Aa will become a white dwarf of about \(0.6\,M_\odot\) in roughly \(1.5\,\mathrm{Gyr}\), while Ab will become one of about \(0.5\,M_\odot\) in roughly \(6\,\mathrm{Gyr}\). Those are approximate future times **to white-dwarf formation**, not main-sequence lifetimes. The close pair is therefore a candidate progenitor of a double white dwarf, not a double white dwarf already observed. [P1] (“3. Results and Discussion”)

### Worked example

#### Where do Aa and Ab go on the H–R diagram?

Use the temperatures and radii inferred from the 2024 isochrone fit. The paper’s results section gives these as point estimates, without formal uncertainties for the values below. [P1] (“3. Results and Discussion”)

| Component | Inferred \(T_{\rm eff}\) | Inferred radius |
|---|---:|---:|
| Aa | \(7{,}880\,\mathrm{K}\) | \(1.64\,R_\odot\) |
| Ab | \(6{,}320\,\mathrm{K}\) | \(1.14\,R_\odot\) |

Using \(T_{{\rm eff},\odot}\simeq 5{,}780\,\mathrm{K}\) as a rounded solar reference, insert each radius and temperature into the Stefan–Boltzmann relation:

\[
\begin{aligned}
\frac{L_{\rm Aa}}{L_\odot}
&=(1.64)^2\left(\frac{7{,}880}{5{,}780}\right)^4
 \simeq 9.3,\\[3pt]
\frac{L_{\rm Ab}}{L_\odot}
&=(1.14)^2\left(\frac{6{,}320}{5{,}780}\right)^4
 \simeq 1.9.
\end{aligned}
\]

Plot Aa at \(7{,}880\,\mathrm{K}\) and \(\log_{10}(L/L_\odot)\simeq 0.97\), and Ab at \(6{,}320\,\mathrm{K}\) and \(\log_{10}(L/L_\odot)\simeq 0.27\). Aa is about five times as luminous: its larger surface and greater power emitted per unit area both contribute. These are **luminosities derived from the fit**, not independent measurements that confirm it. [P1] (“3. Results and Discussion”)

Now suppose an observation collects the light of Aa and Ab without separating them. Their bolometric luminosities add to about \(11.2\,L_\odot\), or \(\log_{10}(L/L_\odot)\simeq 1.05\); their temperatures do **not** add. The earlier analysis of HD 71297, which treated the light as coming from one star, reported \(\log_{10}(L/L_\odot)=1.04\pm0.026\) from photometry, a Hipparcos distance and a bolometric correction. The numerical agreement with the calculated sum shows why a plausible luminosity for the unresolved source need not be the luminosity of Aa alone. It does not prove that blending explains every difference between the two analyses. [P2] (PDF p. 3, §4.2) [P1] (“3. Results and Discussion”)

### Key ideas

- The H–R diagram plots luminosity against effective temperature. Together they constrain radius, but a point on the diagram does not by itself give a unique age.
- A track follows one star through time; an isochrone compares stars of different masses at the same age.
- More massive stars generally burn through their core hydrogen sooner. Their later evolution depends on which fuels ignite and how much mass the star retains.
- In the published fit for 2 Hydrae, Aa is hotter and more luminous than Ab and is predicted to become a white dwarf first.

### Scientific uncertainties

The 2024 age of \(630\,\mathrm{Myr}\) comes from a two-star fit assuming solar metallicity and zero rotation. The earlier single-star analysis estimated \(790\pm90\,\mathrm{Myr}\) using a different set of evolutionary models. The values should not be averaged as if they were repeated measurements of the same kind. Independent orbital masses and better-separated measurements of the components’ light would help constrain the models; the quoted remnant masses and formation times remain predictions. [P1] (“3. Results and Discussion”) [P2] (PDF p. 4, Figure 1 and Table 2)