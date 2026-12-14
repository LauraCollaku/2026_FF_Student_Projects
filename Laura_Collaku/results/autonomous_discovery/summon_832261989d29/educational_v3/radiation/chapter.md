### General scientific theory

A stellar spectrum has a broad **continuum** crossed by narrow dips and sometimes bright peaks. The continuum gives clues to temperature; the positions of the lines identify atoms and ions and reveal their motion. But the light that reaches a telescope is not necessarily the light that left the star. To interpret it, we need to follow three steps: how radiation is produced, how matter changes it, and how motion shifts it.

#### Thermal radiation: why hotter objects are brighter and bluer

A **blackbody** absorbs all radiation incident on it. In thermal equilibrium, its emitted spectrum depends only on its temperature \(T\). To see why, consider the standing electromagnetic waves in a cavity. Counting wave modes, including the two polarizations, gives \(8\pi\nu^2/c^3\) modes per unit volume per unit frequency at frequency \(\nu\). There are more modes at higher frequencies, but they are also harder to excite: adding one photon to a mode costs energy \(h\nu\). The thermal weights for \(0,1,2,\ldots\) photons form a geometric series with ratio \(e^{-h\nu/(k_{\rm B}T)}\). Its mean photon number is \(1/(e^{h\nu/(k_{\rm B}T)}-1)\). Multiplying the number of modes by their mean energy gives the spectral energy density \(u_\nu\). For isotropic radiation, \(u_\nu=4\pi B_\nu/c\), so the **Planck law** is [T7002] (PDF p. 97) [T7004] (PDF p. 99)
\[
B_\nu(T)=\frac{2h\nu^3}{c^2}\frac{1}{e^{h\nu/(k_{\rm B}T)}-1}.
\]
Here \(B_\nu\) is spectral radiance: power per unit projected area, solid angle, and frequency interval. The symbols \(h\), \(c\), and \(k_{\rm B}\) denote Planck’s constant, the speed of light, and Boltzmann’s constant.

A spectrum plotted per unit wavelength uses \(B_\lambda=B_\nu|d\nu/d\lambda|\), with \(\nu=c/\lambda\). The Jacobian matters: equal wavelength intervals do not span equal frequency intervals. This gives
\[
B_\lambda(T)=\frac{2hc^2}{\lambda^5}\frac{1}{e^{hc/(\lambda k_{\rm B}T)}-1}.
\]
Writing \(x=hc/(\lambda k_{\rm B}T)\) and setting \(dB_\lambda/d\lambda=0\) gives \(5(1-e^{-x})=x\) at the peak. The nonzero root \(x\simeq4.965\) yields **Wien’s displacement law**, \(\lambda_{\max}T\simeq2.898\times10^{-3}\,\mathrm{m\,K}\). This is the peak of \(B_\lambda\), not the wavelength obtained by converting the peak frequency of \(B_\nu\). [T7001] (PDF p. 24)

Integrating the radiance over the outward hemisphere gives a surface flux per unit frequency of \(\pi B_\nu\); the factor \(\pi\) comes from projecting the surface area along each direction. In the integral over frequency, the substitution \(x=h\nu/(k_{\rm B}T)\) makes \(\nu^3d\nu\) proportional to \(T^4x^3dx\). The remaining integral is independent of \(T\), giving the **Stefan–Boltzmann law**, \(F_{\rm bol}=\sigma T^4\), where \(F_{\rm bol}\) is the surface flux summed over all wavelengths. A star’s effective temperature \(T_{\rm eff}\) is defined by this bolometric relation. It does not imply that the star emits a perfect Planck spectrum at every wavelength. [T7004] (PDF p. 99) [T7011] (PDF p. 52)

#### Atomic transitions: why lines have characteristic wavelengths

As we saw in *Stellar chemistry and nuclear energy*, ionization determines how much of an element is present in each charge state. Within one charge state, electrons can occupy only certain bound energy levels. If the lower and upper levels have energies \(E_l\) and \(E_u\), energy conservation sets the rest frequency and vacuum wavelength:
\[
h\nu_0=E_u-E_l,\qquad \lambda_0=\frac{hc}{E_u-E_l}.
\]
An atom in the lower level can absorb a photon and move up. An atom in the upper level can decay and emit a photon spontaneously, or an incident photon can stimulate the downward transition. In hydrogen, the transition between \(n=2\) and \(n=3\) gives the Balmer \(H\alpha\) line near \(656\,\mathrm{nm}\). [T7008] (PDF p. 426) [T7009] (PDF p. 174)

A line’s **wavelength** can identify a transition, but its **strength** is not simply a count of atoms. Absorption depends on how many absorbers occupy the lower level and on how readily the transition occurs. Temperature and electron density can change the excitation and ionization balance without changing the elemental abundance. The line profile carries other information: thermal motions broaden it through a spread of Doppler shifts, while collisions and finite excited-state lifetimes also contribute to its width. [T7011] (PDF p. 52) [T7006] (PDF p. 329) [T7016] (PDF p. 44)

#### Doppler spectroscopy: why a whole line can shift

For a source receding at a line-of-sight speed \(v_r\ll c\), the source moves roughly \(v_r/\nu_0\) farther away between successive wave crests. To first order, that extra distance stretches the observed wavelength by a fraction \(v_r/c\):
\[
z\equiv \frac{\lambda_{\rm obs}-\lambda_0}{\lambda_0}
\simeq\frac{v_r}{c}.
\]
Positive \(v_r\) gives a redshift; negative \(v_r\) gives a blueshift. A bulk velocity shifts the line centre, whereas a distribution of velocities can broaden or distort the profile. For example, the approaching and receding sides of a rotating star contribute different shifts to the same unresolved spectrum. In a binary, repeated spectra can trace orbital motion if a component’s lines can be distinguished and other sources of variation, such as pulsation, can be separated. Doppler shifts probe motion **along** the line of sight, not across the sky. [T7011] (PDF p. 52)

#### Radiative transfer: why a line appears dark or bright

Follow a beam of spectral radiance \(I_\nu\) a distance \(ds\) toward the observer. Material removes a fraction \(\alpha_\nu ds\) of the beam by absorption and scattering out of it. Material also adds \(j_\nu ds\) by emission and, when relevant, scattering into the beam. Here \(\alpha_\nu\) is the extinction coefficient in inverse length, and \(j_\nu\) is the addition to radiance per unit path length. The transfer equation is [T7018] (PDF p. 16)
\[
\frac{dI_\nu}{ds}=-\alpha_\nu I_\nu+j_\nu.
\]
Define the dimensionless **optical depth** along the path by \(d\tau_\nu=\alpha_\nu ds\), and define the **source function** by \(S_\nu=j_\nu/\alpha_\nu\). Then \(dI_\nu/d\tau_\nu=-I_\nu+S_\nu\). For a layer with constant \(S_\nu\), multiplying by \(e^{\tau_\nu}\) and integrating gives
\[
I_{\nu,\rm out}=I_{\nu,\rm in}e^{-\tau_\nu}
                 +S_\nu(1-e^{-\tau_\nu}),
\]
where \(\tau_\nu\) is the total optical depth through the layer. The first term is transmitted background light; the second is what the layer adds. An optically thin layer (\(\tau_\nu\ll1\)) barely changes the beam. An optically thick layer (\(\tau_\nu\gg1\)) hides the background, and the emerging intensity tends to \(S_\nu\) in this constant-source model.

In a stellar atmosphere, when true absorption and thermal emission dominate and the material is in local thermodynamic equilibrium, \(S_\nu=B_\nu(T)\). The light that escapes typically samples layers around optical depth unity measured inward from the surface along the ray. At a strong line, the opacity is higher than in the neighbouring continuum, so that depth is reached farther out. If those layers are cooler, the line appears in absorption. Conversely, a layer whose line source function exceeds the incident background intensity can produce an emission line. The same transition can therefore appear either dark or bright. [T7008] (PDF p. 426) [T7016] (PDF p. 44) [T7018] (PDF p. 16)

For a foreground dust screen whose emission and scattering **into** the beam are negligible, the direct flux is reduced by \(e^{-\tau_\lambda}\). In magnitudes, the **extinction** is
\[
A_\lambda=-2.5\log_{10}\!\left(\frac{F_{\lambda,\rm obs}}{F_{\lambda,\rm intrinsic}}\right)
=\frac{2.5}{\ln 10}\tau_\lambda\simeq1.086\,\tau_\lambda.
\]
Dust usually extinguishes blue light more strongly than red light, so it dims and **reddens** a star. For example, illustrative optical depths of \(0.60\) in blue and \(0.30\) in visual light would transmit about \(55\%\) and \(74\%\), respectively, increasing the blue-minus-visual colour by \(1.086(0.60-0.30)\simeq0.33\,\mathrm{mag}\). A redder continuum does not, by itself, prove a lower temperature. [T7011] (PDF p. 52)

### Applying the science to this discovery

The close companion to **2 Hydrae** appeared in near-infrared interference measurements even though earlier high-resolution optical spectroscopy had not distinguished its lines. On 29 December 2022, VLTI/GRAVITY observed the system in the \(K\) band. The interference data were better described by a two-star model, with a reported projected separation of \(167.9\,\mathrm{mas}\) between Aa and Ab. The distinction is physical: interferometry separated the stars through the angular information in their combined light; it did not require their spectral lines to have separate Doppler shifts. [P1] (“Observations”; “Results and Discussion”)

The earlier optical analysis of the same target, under the name **HD 71297**, fitted individual features, including six Fe II lines shown in its Figure 4. It also illustrates why a sharp spectrum is not enough to remove model uncertainty: the authors found that uncertainties in atomic damping affected the surface gravity inferred from the pressure-broadened Mg I line wings. Those fits describe the recorded spectrum; they do not give an independently measured spectrum or abundance pattern for Ab. The discovery paper suggested that light from Ab might have influenced the earlier abundance interpretation, but did not establish how much. [P2] (PDF pp. 6, 9) [P1] (“Results and Discussion”)

Why might the companion be easier to distinguish in the infrared? The discovery team’s stellar models make Ab both **smaller and cooler** than Aa. Its smaller disk reduces its flux at every wavelength, but its lower temperature penalizes its visible light more strongly than its infrared light. Planck’s law lets us estimate how much the contrast changes. [P1] (“Results and Discussion”)

### Worked example

**How does the modelled brightness contrast change from visible light to the near-infrared?**

**Inputs.** The discovery paper reports \(T_{\rm Aa}=7880\,\mathrm K\), \(R_{\rm Aa}=1.64\,R_\odot\), \(T_{\rm Ab}=6320\,\mathrm K\), and \(R_{\rm Ab}=1.14\,R_\odot\). These are **model estimates**, not direct component measurements. They come from a MIST isochrone fit using the interferometric \(K\)-band flux ratio and photometry, assuming solar metallicity and zero rotation. The cited section does not give uncertainties for these four estimates. Use \(0.55\,\mu\mathrm m\) and \(2.2\,\mu\mathrm m\) as representative wavelengths, not as exact substitutes for the \(V\) and \(K\) filter passbands. [P1] (“Results and Discussion”)

**1. Separate emitting area from surface brightness.** Approximate each star as a uniform blackbody disk. At a shared distance \(d\), its observed monochromatic flux before extinction is \(F_\lambda\simeq\pi(R/d)^2B_\lambda(T)\). If foreground extinction is the same for both components, it cancels in the monochromatic ratio. Comparing only Aa and Ab gives
\[
\frac{F_{\lambda,\rm Ab}}{F_{\lambda,\rm Aa}}
\simeq
\left(\frac{1.14}{1.64}\right)^2
\frac{e^{hc/(\lambda k_{\rm B}T_{\rm Aa})}-1}
     {e^{hc/(\lambda k_{\rm B}T_{\rm Ab})}-1}.
\]

**2. Evaluate the ratio at each wavelength.** The projected-area ratio is \(0.483\). At \(0.55\,\mu\mathrm m\), the Planck exponents for Aa and Ab are about \(3.32\) and \(4.14\), giving a flux ratio of **\(0.21\)**. At \(2.2\,\mu\mathrm m\), the exponents are about \(0.83\) and \(1.03\), giving a ratio of **\(0.34\)**. These ratios are relative to Aa’s flux, not to the total light of the system.

**Interpretation.** In this approximation, Ab still contributes less light than Aa, but its relative contribution is larger in the near-infrared. The visible estimate is close to the paper’s **predicted** \(V\)-band ratio of \(20\%\). Neither of the calculated numbers is a measured bandpass ratio, and the infrared result is not an independent test of the stellar fit: the measured \(K\)-band contrast was already an input to that fit. The calculation explains the direction and approximate size of the change, not whether a given instrument will detect Ab. [P1] (“Results and Discussion”)

### Key ideas

- Planck’s law gives the shape of a thermal spectrum. Hotter bodies emit more flux per unit area and peak at shorter wavelengths when plotted per unit wavelength.
- Atomic energy gaps set rest wavelengths. Line strength depends on level populations and radiative transfer; a Doppler shift instead measures line-of-sight motion.
- Optical depth determines how much background light survives. Emission and scattering into the beam can add light, so higher opacity does not always mean a darker feature.
- In 2 Hydrae, the cooler companion’s larger relative contribution in the infrared helps explain why near-infrared interferometry complemented optical spectroscopy.

### Scientific uncertainties

The blackbody calculation does not capture real stellar atmospheres, spectral lines, or filter transmission. The discovery study’s estimated component temperatures and radii are model-dependent, and the cited work does not establish how much Ab changed individual lines in the earlier optical analysis. The sky-plane astrometric evidence and the resolved separation are not measurements of the components’ radial velocities. No numerical extinction is adopted for 2 Hydrae here; the foreground-screen values above are illustrative. [P1] (“Introduction”; “Results and Discussion”) [P2] (PDF pp. 6, 9)