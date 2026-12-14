### General scientific theory

A star’s spectrum can reveal iron atoms in its atmosphere, even though most of the star’s energy comes from hydrogen nuclei fusing far below that atmosphere. These are two different kinds of evidence. Spectral lines tell us about electrons bound to atoms and ions; nuclear reactions change the nuclei themselves. This chapter connects the two: composition affects both what a star looks like and how it generates energy, but a surface spectrum is not a direct sample of the core.

#### Elemental abundance and ionisation

An **elemental abundance** counts how much of an element is present, regardless of how many electrons its atoms have lost. Stellar models usually describe composition by mass: \(X\) is the hydrogen mass fraction, \(Y\) the helium mass fraction, and \(Z\) the mass fraction of all elements heavier than helium, so \(X+Y+Z=1\). Spectroscopists often use number ratios instead. For example,
\[
[\mathrm{Fe/H}]
=\log_{10}\!\left[
\frac{(n_{\mathrm{Fe}}/n_{\mathrm H})_\star}
     {(n_{\mathrm{Fe}}/n_{\mathrm H})_\odot}
\right].
\]
A value of zero means a solar iron-to-hydrogen number ratio; a difference of \(-0.30\) dex means about half that ratio. Iron is only one contributor to \(Z\): a measurement of \([\mathrm{Fe/H}]\) alone does not tell us the abundance of carbon, nitrogen, and oxygen.

Ionisation changes the charge of an atom, not its elemental identity. Fe I denotes neutral iron and Fe II denotes singly ionised iron. Both count toward the iron abundance, but they produce different sets of lines. In a dilute gas in **local thermodynamic equilibrium** (LTE), the Saha equation gives the ratio of adjacent ionisation stages:
\[
\frac{n_{i+1}}{n_i}
=\frac{2}{n_e}
 \left(\frac{2\pi m_e k_{\rm B}T}{h^2}\right)^{3/2}
 \frac{U_{i+1}(T)}{U_i(T)}
 \exp\!\left(-\frac{\chi_i}{k_{\rm B}T}\right).
\]
Here \(n_i\) and \(n_{i+1}\) are the number densities of the two stages, \(n_e\) is the free-electron number density, \(U_i\) is the partition function that accounts for the bound energy levels of stage \(i\), and \(\chi_i\) is its ionisation energy. The exponential expresses the energy cost of removing an electron. At fixed \(n_e\), increasing \(T\) generally favours the higher ionisation stage; at fixed \(T\), increasing \(n_e\) favours recombination. A weak Fe I line therefore does not, by itself, imply a low iron abundance. There may instead be less iron in the neutral stage, or fewer neutral atoms in the particular level that absorbs the light.

#### Binding energy sets the yield; reaction rates set the power

A nucleus has less rest mass than the same protons and neutrons separated. The energy needed to pull it apart is its **binding energy**. For a nucleus with \(z\) protons, \(A-z\) neutrons, and mass \(m_{\rm nuc}\),
\[
B=\big[z m_p+(A-z)m_n-m_{\rm nuc}\big]c^2.
\]
If the products of a reaction have less total rest mass than the reactants, the difference is released as energy. The binding energy per nucleon generally rises from light nuclei toward the iron group, which is why fusing light nuclei can release energy. [T6006] (PDF p. 406) [T6009] (PDF p. 36)

To calculate the energy released by converting hydrogen to helium, count four initial protons and two ambient electrons. The electrons are included because they annihilate with the two positrons produced in the reaction sequences below. The final helium-4 nucleus has two protons and two neutrons, so
\[
\begin{aligned}
Q_{\rm total}
  &= (4m_p+2m_e-m_\alpha)c^2\\
  &= B_\alpha-2(m_n-m_p)c^2+2m_ec^2\\
  &\simeq 28.296-2(1.293)+2(0.511)
   =26.73\,\mathrm{MeV}.
\end{aligned}
\]
That is about \(0.7\%\) of the initial rest-mass energy. The energy deposited as heat is smaller than \(Q_{\rm total}\), because the emitted neutrinos carry some energy out of the star. [T6006] (PDF p. 406) [T6011] (PDF p. 135)

A large energy yield does not guarantee a large power output. For a two-body reaction, a single nucleus of species \(i\) reacts at a rate \(n_j\langle\sigma v\rangle\), where \(\sigma\) is the reaction cross section, \(v\) is the relative speed, and the brackets denote an average over collision speeds. Multiply by \(n_i\) to count reactions per unit volume, then divide by two if the reactants are identical, since each pair would otherwise be counted twice:
\[
r_{ij}=\frac{n_i n_j}{1+\delta_{ij}}\langle\sigma v\rangle,
\qquad
\epsilon_{ij}=\frac{r_{ij}Q_{\rm heat}}{\rho}.
\]
Here \(r_{ij}\) has units \(\mathrm{m^{-3}\,s^{-1}}\), and \(\epsilon_{ij}\), the heating rate per unit mass, has units \(\mathrm{W\,kg^{-1}}\) when \(Q_{\rm heat}\) is in joules. This is the nuclear contribution to the local energy-generation term introduced in *Inside a star*. At fixed composition and temperature, doubling the density gives four times as many reactions per unit volume but only twice as much heating per kilogram. [T6012] (PDF p. 481)

Temperature acts through \(\langle\sigma v\rangle\). Positively charged nuclei repel one another, and most collisions do not bring them close enough for the strong nuclear force to bind them. Fusion still occurs because nuclei can **tunnel** through the electric barrier. Faster collisions are more likely to penetrate it, so the reaction rate is especially sensitive to the high-energy part of the thermal distribution. [T6016] (PDF p. 136)

#### The proton–proton chain and the CNO cycle

In the **proton–proton chain**, the first step is slow because one proton must turn into a neutron through the weak interaction. The resulting deuterium nucleus readily captures another proton. In the pp I branch, both steps happen twice before the two helium-3 nuclei fuse:
\[
\begin{aligned}
p+p&\rightarrow{}^{2}\mathrm H+e^++\nu_e,\\
{}^{2}\mathrm H+p&\rightarrow{}^{3}\mathrm{He}+\gamma,\\
{}^{3}\mathrm{He}+{}^{3}\mathrm{He}&\rightarrow{}^{4}\mathrm{He}+2p.
\end{aligned}
\]
The first two steps use six protons altogether, and the last returns two: the net consumption is four. Other branches process helium-3 differently, changing the neutrino energies but still producing helium-4 overall. [T6010] (PDF p. 407) [T6012] (PDF p. 481)

The **CNO cycle** achieves the same net conversion using pre-existing carbon, nitrogen, and oxygen nuclei as catalysts. In its main branch,
\[
\begin{aligned}
{}^{12}\mathrm C+p&\rightarrow{}^{13}\mathrm N+\gamma,
&{}^{13}\mathrm N&\rightarrow{}^{13}\mathrm C+e^++\nu_e,\\
{}^{13}\mathrm C+p&\rightarrow{}^{14}\mathrm N+\gamma,
&{}^{14}\mathrm N+p&\rightarrow{}^{15}\mathrm O+\gamma,\\
{}^{15}\mathrm O&\rightarrow{}^{15}\mathrm N+e^++\nu_e,
&{}^{15}\mathrm N+p&\rightarrow{}^{12}\mathrm C+{}^{4}\mathrm{He}.
\end{aligned}
\]
Counting the proton captures again gives four. The last step returns carbon-12, so the cycle does not consume one carbon nucleus for every helium nucleus it makes. The slow capture on nitrogen-14 limits the pace of this branch. [T6012] (PDF p. 481) [T6014] (PDF p. 409)

Proton capture by a CNO nucleus faces a higher electric barrier than proton–proton fusion. It is less competitive in cooler cores, but its rate rises much more steeply with temperature. Useful **local approximations** for heating per unit mass are
\[
\epsilon_{\rm pp}\propto \rho X^2T^4,\qquad
\epsilon_{\rm CNO}\propto \rho X X_{\rm CNO}T^{17},
\]
where \(X_{\rm CNO}\) is the combined mass fraction of the catalysts. The abundance factors come from counting pairs: two protons for pp, versus a proton and a catalyst for CNO. The exponents describe approximate temperature sensitivities in relevant regimes; they are not universal constants. The pp chain dominates in the Sun, while CNO burning generally dominates in hotter, more massive main-sequence stars. There is no sharp mass boundary independent of composition and age. [T6012] (PDF p. 481) [T6014] (PDF p. 409)

#### After core hydrogen burning

When hydrogen runs low at the centre, the helium-rich core contracts and heats while hydrogen can continue burning in a surrounding shell. If the core reaches helium ignition, the **triple-alpha process** combines three helium-4 nuclei into carbon-12. Some of that carbon captures another helium nucleus to make oxygen-16. Stars that lose their envelopes without igniting carbon can leave carbon–oxygen white dwarfs. Much more massive stars can proceed through carbon, neon, oxygen, and silicon burning, building an iron-group core. Ordinary fusion of iron-group material into still heavier nuclei cannot supply the energy needed to sustain that core. [T6012] (PDF p. 481) [T6018] (PDF p. 35) [T6009] (PDF p. 36)

### Applying the science to this discovery

**2 Hydrae shows why an atmospheric abundance and a nuclear fuel supply are not the same measurement.** Catanzaro and colleagues analysed the optical spectrum of HD 71297, the same target, without separating the light of the close pair now called Aa and Ab. One of their model-atmosphere fits gave \(T_{\rm eff}=7700\pm150\,\mathrm K\). They compared the abundances inferred from Fe I and Fe II lines and applied a \(+0.11\) dex correction to the Fe I abundance inferred under LTE. The correction illustrates that even for the *same spectrum*, assumptions about the ionisation and excitation of iron affect the abundance inferred from its lines. The authors reported moderately subsolar abundances for iron-peak elements. [P2] (PDF p. 7, Figs. 5–6; abstract) [P1] (“Introduction”)

The later interferometric study resolved Ab and suggested that its light might contribute to the unusual abundance pattern. Its fit to the interferometric \(K\)-band flux ratio and photometry gave masses of \(1.66\,M_\odot\) for Aa and \(1.18\,M_\odot\) for Ab, assuming solar metallicity and zero rotation. These are **isochrone estimates**, not dynamical masses; the study does not quote uncertainties for them in its results section. The assumed solar metallicity is not an independent measurement of either star’s composition. [P1] (“Results and Discussion”)

For ordinary near-solar main-sequence models, those masses suggest a larger CNO contribution in Aa than in Ab: Aa is on the hotter, higher-mass side of the usual transition, while Ab is nearer the mass range where the two pathways compete. That is a model-based expectation, not a measured division of the stars’ power. Neither the fitted \(T_{\rm eff}\) nor the photospheric iron abundance can be substituted for \(T\) or \(X_{\rm CNO}\) in the core-rate equations. Looking ahead, the discovery study predicts that both Aa and Ab will become white dwarfs, not that either will progress through the advanced burning stages of a massive star. [T6014] (PDF p. 409) [P1] (“Results and Discussion”)

### Worked example

#### How much could Ab dilute a weak line from Aa?

**Input:** The discovery fit predicts a \(V\)-band flux ratio \(F_{\rm Ab}/F_{\rm Aa}\simeq0.20\); this is a model prediction, not a measured ratio at an individual optical line. For illustration, take it to be the local continuum ratio near a weak line and assume Ab contributes no absorption of its own there. [P1] (“Results and Discussion”)

1. Ab adds continuum light but, under this assumption, no line absorption. The composite equivalent width \(W_{\rm blend}\), which is the line’s integrated deficit relative to the continuum, is therefore
   \[
   W_{\rm blend}
   =W_{\rm Aa}\frac{F_{\rm Aa}}{F_{\rm Aa}+F_{\rm Ab}}
   =\frac{W_{\rm Aa}}{1.20}
   \simeq0.83W_{\rm Aa}.
   \]
2. For a weak line at fixed atmospheric parameters, equivalent width is approximately proportional to the number abundance. Interpreting the blend as Aa alone would then shift the inferred logarithmic abundance by
   \[
   \Delta\log_{10}n\simeq\log_{10}(0.83)\simeq-0.08\,\mathrm{dex}.
   \]

The line would look about **17% weaker**, even though Aa’s composition had not changed. This is an estimate of the scale of one possible bias, not a correction to the published abundances: Ab can have its own absorption lines, and the continuum ratio need not be the same at every wavelength.

#### Why a modest temperature change can favour CNO burning

**Illustrative inputs, not temperatures for 2 Hydrae:** Compare two parcels at \(15.0\) and \(16.5\) million kelvin, holding density and composition fixed and using the local power laws above. The pp heating increases by \(1.10^4\simeq1.46\), whereas CNO heating increases by \(1.10^{17}\simeq5.05\). Thus the ratio \(\epsilon_{\rm CNO}/\epsilon_{\rm pp}\) increases by a factor of about **3.45**. A modest temperature change can shift the balance substantially, but without the starting ratio this calculation cannot tell us which pathway dominates. [T6012] (PDF p. 481)

### Key ideas

- Abundance counts nuclei of an element; ionisation determines how those nuclei are distributed among charge states. Either can change the strength of a spectral line.
- Binding energy determines how much energy a reaction can release. Density, composition, and temperature determine how often it happens.
- The pp chain and CNO cycle both turn hydrogen into helium. CNO burning needs catalysts and gains ground more rapidly as the core gets hotter.
- In 2 Hydrae, the spectrum constrains atmospheric models and the interferometry constrains the two-star fit. Neither directly measures nuclear reaction rates.

### Scientific uncertainties

The cited studies do not establish separate photospheric abundance patterns for Aa and Ab or quantify their pp and CNO power fractions. The optical flux ratio used in the dilution example is model-predicted, and blending need not affect every line in the same way. The inferred masses support a qualitative comparison of the stars’ burning regimes, but a quantitative comparison would require interior models constrained by better component masses and compositions.