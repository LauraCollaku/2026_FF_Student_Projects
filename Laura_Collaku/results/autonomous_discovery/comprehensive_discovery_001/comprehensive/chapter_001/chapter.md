The archived International Celestial Reference System (ICRS) position of RU Ursae Minoris is \(\alpha=204.73673050351996^\circ,\ \delta=+69.80310282126^\circ\), or approximately \(13^{\rm h}38^{\rm m}56.8153^{\rm s},\ +69^\circ48'11.170''\). In the supplied SIMBAD snapshot, that position belongs to **V* RU UMi**, object identifier **11673387**. The snapshot groups the variable-star name, the Gaia and TESS identifiers, and the older catalogue aliases under that one record. This establishes which target the archive means by RU UMi. It does not, by itself, establish that every photometric aperture isolated the target, identify the discovery observer, or settle the binary’s physical classification. Those are three different questions, and each requires different evidence. [A0]

### One target under several names

An astronomical catalogue identifier identifies an entry in a particular catalogue. Cross-identification is the further claim that entries made by different observers or instruments refer to the same source on the sky. The supplied archive makes the following cross-identifications for RU UMi. [A0]

| Catalogue or naming system | Identifier in the archive |
|---|---|
| Variable-star name and SIMBAD main identifier | RU Ursae Minoris, abbreviated RU UMi; `V* RU UMi` |
| SIMBAD internal object identifier | `11673387` |
| TESS Input Catalog | `TIC 153991851` |
| Gaia Data Release 3 | `Gaia DR3 1686621699950649344` |
| Earlier Gaia releases | `Gaia DR1 1686621699950649344`; `Gaia DR2 1686621699950649344` |
| Tycho catalogue | `TYC 4402-504-1` |
| Two Micron All Sky Survey | `2MASS J13385680+6948111` |
| Bonner Durchmusterung | `BD+70 751` |
| Other indexed aliases | `[GGM2006] 966749`; `SV* BV 343` |

The Gaia source number appears under all three releases in this record. That is a useful link across releases, not three independent confirmations of the identity: Gaia releases can share observations while refining the astrometric solution. Likewise, SIMBAD’s OID is a database key, not a measurement or a substitute for the Gaia source number. And none of the aliases in the table is presented as the identifier of an individual stellar component. They identify the **catalogued target**; the two eclipsing stars are distinguished through the variation of the combined light and, where possible, through their spectra. [A0; P1–P3]

The name itself encodes less history than it might seem to. *Ursae Minoris* is the Latin genitive of *Ursa Minor*, and *UMi* is the constellation abbreviation. `RU` belongs to the traditional variable-star letter sequence: after the single letters R through Z, the two-letter series starts RR, RS, RT, RU. Thus RU is the thirteenth slot in the conventional sequence. It is not a date, an observer’s initials, or a claim that this was the thirteenth variable ever noticed in Ursa Minor. Similarly, the `V*` prefix in the SIMBAD identifier marks a variable-star name; it does not tell us how the star varies. The older alias `SV* BV 343` is a search key for the historical record, not a discovery citation in its own right. [A0]

### How closely do the positions agree?

The 2MASS identifier provides a numerical consistency check without requiring a second coordinate table. Read as a coordinate-based name, `J13385680+6948111` gives a nominal position of \(13^{\rm h}38^{\rm m}56.80^{\rm s},\ +69^\circ48'11.1''\). Those digits are less precise than a full astrometric catalogue row. Even so, their agreement with the archived position can be quantified. [A0]

Right ascension is an angle measured around the celestial pole. One second of right-ascension *time* represents \(15''\) of angle on the equator, but at declination \(\delta\) the corresponding east–west displacement on the sky is smaller by \(\cos\delta\). To see why, take a unit sphere. A circle at fixed declination has radius \(\cos\delta\), so a small longitude change \(d\alpha\), in radians, sweeps out an arc \(\cos\delta\,d\alpha\). The corresponding north–south arc is simply \(d\delta\). For two nearby positions the angular separation \(\theta\) is therefore

\[
\theta \simeq \sqrt{(\Delta\alpha\cos\delta)^2+(\Delta\delta)^2},
\]

where the angular differences and \(\theta\) are expressed in the same units. At RU UMi’s declination, \(\cos\delta\simeq0.345\). Taking the archived position minus the position encoded in the 2MASS name gives

\[
\begin{aligned}
\Delta\alpha\cos\delta
&\simeq (0.01532\ {\rm s\ of\ RA\ time})
       (15''/{\rm s\ of\ RA\ time})(0.345)
 \simeq 0.079'',\\
\Delta\delta &\simeq 0.070'',\\
\theta &\simeq 0.106''.
\end{aligned}
\]

The positions agree to about a tenth of an arcsecond **at the precision of this name-based comparison**. That supports the archive’s identification, but the offset is not a measurement of RU UMi’s motion. It compares a position encoded to limited precision in a name with an archive coordinate whose reference epoch is not specified in the supplied extract. A proper-motion test requires the full catalogue positions, their epochs, and their uncertainties. [A0]

#### A reference frame is not a date

**ICRS** specifies the axes used to express a position. A **reference epoch** specifies when a fitted position applies. A star can move across an ICRS grid whose axes do not move with it. An older chart can introduce a third label, the **equinox**, which specifies the orientation of an older equatorial coordinate grid. Transforming an old grid into ICRS and propagating a star’s position from one date to another solve different problems. The date an old plate was exposed need not be the equinox of the coordinates published for it. [T1001; T1016]

The standard native astrometric reference epochs for Gaia DR1, DR2, and DR3 are J2015.0, J2015.5, and J2016.0, respectively. These describe the catalogue solutions, not their publication dates. The supplied SIMBAD coordinate carries the provenance bibcode `2020yCat.1350....0G`, but the extract gives no explicit epoch for the displayed numbers. One should not assign them an epoch of 2020 from that code, or assume they retain Gaia’s native epoch rather than having been propagated by the service. The many decimal places preserve the reported value; they are not a statement of positional accuracy. [A0]

#### Propagating a position and comparing uncertainties

Proper motion is the angular drift of a source across the sky, distinct from the annual apparent displacement caused by parallax. Let \((\alpha_0,\delta_0)\) be a barycentric catalogue position at reference epoch \(t_0\). Gaia’s `pmra` convention is \(\mu_{\alpha *}=\dot\alpha\cos\delta\), the eastward motion on the sky, while `pmdec` is \(\mu_\delta=\dot\delta\), the northward motion. Both are normally in milliarcseconds per Julian year (\({\rm mas\,yr^{-1}}\)). Integrating constant proper motion over \(\Delta t=t-t_0\), in Julian years, gives the first-order angular displacements

\[
\Delta x=\mu_{\alpha *}\Delta t,\qquad
\Delta y=\mu_\delta\Delta t .
\]

Since \(1^\circ=3.6\times10^6\) mas, the corresponding coordinates in degrees are approximately

\[
\alpha(t)=\alpha_0+\frac{\mu_{\alpha *}\Delta t}
                              {3.6\times10^6\cos\delta_0},
\qquad
\delta(t)=\delta_0+\frac{\mu_\delta\Delta t}{3.6\times10^6}.
\]

The cosine is needed to recover the change in the **coordinate** \(\alpha\); it must not be applied again to the eastward displacement \(\Delta x\). For example, at RU UMi’s declination, propagating backward from J2016.0 to J2000.0 would shift the sky position \(16\) mas westward **per** \(+1\ {\rm mas\,yr^{-1}}\) of eastward proper motion. The associated decrease in the right-ascension coordinate would be about \(46\) mas of angle. This is a conversion factor, not a measurement of RU UMi’s proper motion: the supplied extract contains neither component. [A0; T1016]

The linear approximation assumes a small angular excursion and nearly constant apparent motion. A precise long-baseline match can instead propagate the full astrometric solution, including perspective effects if significant. For comparison between barycentric catalogue positions, annual parallax is not added to the mean positions. For a comparison to the apparent position on a specific exposure, the prediction and the image calibration must use compatible conventions. The archived parallax is \(3.5336\pm0.0144\) mas, so the parallax displacement for a projected baseline of \(1\) au is of order \(3.5\) mas: small compared with the \(0.106''\) name-based comparison, but relevant to an audit at milliarcsecond precision. Parallax and proper motion cannot be substituted for one another. [A0; T1015; T1016]

An epoch-matched comparison also needs an error budget. In one tangent-plane direction, write the propagated position as \(x=x_0+\mu_x\Delta t\). Taking the variance gives

\[
\sigma_x^2(t)=\sigma_{x_0}^2
+2\Delta t\,{\rm Cov}(x_0,\mu_x)
+(\Delta t)^2\sigma_{\mu_x}^2.
\]

If \(x\) is in mas, all three terms have units of \({\rm mas}^2\). The last term shows why even a precise modern position can have a much less precise prediction on a decades-old plate. In two dimensions one propagates the covariance ellipse, then judges the match against the combined uncertainties of the target prediction and the comparison position, including any image-calibration error. If one catalogue copied its position from the other, their errors cannot be treated as independent; agreement may be a trace of catalogue provenance rather than fresh astrometric evidence. [A0; T1016]

### From a catalogue match to the source of the eclipses

The archive identifies TIC 153991851 and Gaia DR3 1686621699950649344 with RU UMi. To audit that link at catalogue level, one would retrieve the native Gaia row by source ID and the versioned TIC row by TIC number, inspect the cross-identifiers and their provenance, and compare positions at a common epoch. A TIC field that names a Gaia counterpart should be interpreted in the context of the TIC version and the Gaia release it used. The next step is a field search for alternative sources near the predicted location, extending across the actual photometric aperture. A close match to the nominal target coordinates does not show that a nearby variable contributes no signal. No native TIC row, Gaia neighbourhood table, or image is supplied here. [A0]

For an image-level audit, one would project the epoch-matched Gaia positions onto a finder image and onto the detector pixels of the relevant time series using each image’s world-coordinate solution. Historical plate images should be checked against the original finder chart or comparison-star pattern where available. On TESS images, the important question is not only which star lies nearest the aperture center but **where the light that disappears in eclipse originates**. A difference image made by subtracting a registered average of in-eclipse exposures from a comparable out-of-eclipse average can localize that disappearing light. A peak consistent with RU UMi supports the assignment; a displaced peak calls for a neighbour check. If the images cannot resolve two possible sources, an ambiguous centroid does not choose between them. Higher-resolution time-series imaging through an eclipse can then be more decisive. [A0; P7]

Even a constant neighbour matters. Let \(F_{\rm RU}\) be the out-of-eclipse flux from RU UMi admitted by the aperture, \(F_{\rm n}\) the admitted flux from constant neighbours, and \(\Delta F_{\rm RU}\) the flux lost during eclipse, all in the same band and units. The measured fractional eclipse depth is

\[
D_{\rm obs}
=\frac{\Delta F_{\rm RU}}{F_{\rm RU}+F_{\rm n}}
=D_{\rm RU}\frac{F_{\rm RU}}{F_{\rm RU}+F_{\rm n}},
\qquad
D_{\rm RU}=\frac{\Delta F_{\rm RU}}{F_{\rm RU}}.
\]

A correct cross-identification can therefore coexist with a diluted eclipse. A variable neighbour poses a different problem: it can produce or distort a periodic signal. These are reasons to check pixels and apertures when comparing surveys or historical light curves, not findings that either effect has been measured for RU UMi. [A0; P1; P7]

### What the historical record actually dates

A variable star can have several legitimate “firsts”: the earliest surviving image, the observation on which variability was recognized, the first published announcement, the assignment of the formal name, and the first convincing demonstration that the variations are eclipses. These events need not have occurred in that order in the surviving literature. A plate taken before discovery may become the earliest known record only after someone re-examines it. A designation list can establish when a name appeared without establishing who first saw the variability.

For RU UMi, the supplied material contains neither the discovery notice nor the original designation list, and it supplies no early plate log, finder chart, or dated table of the first minima. The archive verifies that `RU UMi`, `SV* BV 343`, and `BD+70 751` are linked names; it does not assign discovery priority to any of them. A defensible reconstruction would start with the original entry behind the BV alias and the designation publication, compare their positions or finder charts with the modern field after allowing for frame and epoch, and read the dated observations in the cited announcements. It would report plate date, report date, naming date, and first eclipse interpretation separately wherever the records permit. No discoverer or discovery year can be established from the supplied evidence. [A0]

The earliest **explicit observing dates** in the supplied object-specific abstracts are May and July 1998, followed by March, May, and July 1999. They are not the earliest observations known to exist. The 2008 abstract reports a comparison of historical light curves over a 32-year interval and an analysis of accumulated times of minimum light. That establishes a longer observational record, but the abstract does not identify its first exposure, first timed eclipse, or first observer. A span without a verified start and end is not a discovery date. [P3; P1]

#### Three object-specific studies in publication order

The inventory labels run P1, P2, P3, but the publication sequence runs **P3 → P2 → P1**. The journal metadata dates publication; the observing dates below date data collection. The available text is the set of published abstracts, not the full papers or their data tables. [P1–P3]

| Publication | Observational basis stated in the abstract | Published interpretation |
|---|---|---|
| **2001 — “A Photometric Study of the Near-Contact System RU Ursae Minoris,”** *Astronomy & Astrophysics* **369**, 960. DOI `10.1051/0004-6361:20010178`. [P3] | \(U\), \(B\), and \(V\) photometry in 1998–1999; six new times of minimum light and a revised ephemeris. | The light-curve solution favored a semidetached geometry: the cooler secondary fills its inner Roche lobe and the hotter primary is close to filling its own. A cool spot on the secondary was used in modelling the light curves. |
| **2006 — “The Near-Contact Binary RU Ursae Minoris,”** *Publications of the Astronomical Society of Japan* **58**, 361. DOI `10.1093/pasj/58.2.361`. [P2] | Observations made in 2003, Wilson–Devinney light-curve modelling, and orbital-period analysis. | The solution again placed the secondary at its Roche limit. The reported period decrease was opposite to the prediction for conservative transfer from a less massive secondary to a more massive primary. The paper proposed mass and angular-momentum loss and discussed evolution toward an A-type contact binary as a possibility. |
| **2008 — “A Long-Term Photometric Study of the Near-Contact Binary RU Ursae Minoris,”** *Publications of the Astronomical Society of the Pacific* **120**, 720. DOI `10.1086/589976`. [P1] | New CCD photometry from December 1999 to April 2000 and again in March 2003; historical light curves and eclipse timings. The abstract also describes analyses using velocity and light curves. | The solution put the secondary at its limiting lobe and reported the primary as filling 95% of its inner Roche lobe. The paper discussed magnetic braking combined with transfer from secondary to primary, and modelled changing asymmetry around secondary minimum with a variable cool spot. It described the evidence that the hotter star had left the main sequence as weak. |

Chronology matters here. The 2008 publication used some observations made before the 2003 observations described in the 2006 paper. Conversely, the fact that both abstracts mention 2003 does not establish that they used the same exposures, or that their timing analyses were independent. The full observing logs and timing tables would be needed to decide. Likewise, the 2008 abstract in the snapshot has blanks where numerical rates should appear. The period, mass-transfer, and angular-momentum-loss rates missing from that abstract cannot safely be reconstructed by carrying over values from another paper. [P1; P2]

#### What changed in the interpretation

The measurements and the models occupy different levels of the historical record. A **time of minimum** is an estimate of when an eclipse reached its lowest light, inferred from sampled photometry. An **ephemeris** predicts when such minima should recur. In its simplest form, the predicted time of a primary eclipse is \(T(E)=T_0+P_0E\), where \(T_0\) is a reference primary minimum, \(P_0\) is the period, and \(E\) is the integer number of elapsed cycles. Subtracting the prediction from an observed minimum gives an observed-minus-calculated residual. An incorrect constant period produces a linear trend in that residual; a gradually changing period can produce curvature. Historical timing comparisons also depend on correctly assigning cycles, identifying primary versus secondary minima, and putting the times on compatible time standards. Changing eclipse asymmetry can shift a fitted minimum without requiring an equivalent change in orbital period. [P1–P3]

The 2006 paper reported \(\dot P=-1.72\times10^{-8}\ {\rm d\,yr^{-1}}\), about \(-1.49\ {\rm ms\,yr^{-1}}\). That is a fitted rate of change of the **period**, not the amount by which each eclipse arrives early relative to an old prediction. The physical significance the paper attached to the sign is easy to see. For a circular, Newtonian binary of masses \(M_1\) and \(M_2\), separation \(a\), and total mass \(M=M_1+M_2\), the orbital angular momentum is

\[
J_{\rm orb}=\frac{M_1M_2}{M}\sqrt{GMa},
\]

where \(G\) is the gravitational constant. If mass is transferred internally, \(M\) stays constant, and if orbital angular momentum is also conserved, logarithmic differentiation gives

\[
d\ln a=-2\bigl(d\ln M_1+d\ln M_2\bigr).
\]

Kepler’s law, \(P^2=4\pi^2a^3/(GM)\), then gives \(d\ln P=\tfrac32d\ln a\). If the less massive star loses a small mass \(dm>0\) to the more massive one, so \(dM_1=dm\) and \(dM_2=-dm\), then

\[
d\ln P=3\,dm\left(\frac{1}{M_2}-\frac{1}{M_1}\right)>0
\qquad\text{when }M_1>M_2.
\]

The reported negative sign therefore disagrees with **that idealized transfer model** if the inferred donor and mass ordering are correct and the measured trend is secular. The sign alone does not identify a particular loss mechanism. This is why the 2006 and 2008 proposed explanations belong in the record as interpretations of the timing, not direct measurements of an outflow or magnetic-braking torque. [P1; P2]

The same distinction applies to the lobe and spot results. A Roche lobe is the limiting region around a star in the rotating gravitational model of a binary. *Semidetached* means that one star fills its lobe while the other does not; *near-contact* in these papers describes how close the other star is inferred to be to its own limit. The papers agree in favoring the cooler secondary as the lobe-filling star. But the reported 95% filling should not be turned into a 5% deficit in radius or volume without consulting the paper’s definition. A cool spot can reproduce asymmetric light curves, but that fit does not amount to a resolved image of the secondary’s surface. [P1–P3]

### An archive type is not a completed classification review

The snapshot gives RU UMi the SIMBAD type **`EB*`**, meaning *eclipsing binary*. This broad object type is not the same as the unstarred `EB` used in some variable-star schemes for a particular light-curve morphology, nor does it specify a Roche configuration. The project’s separate record still says *Unclassified*, with entity kind unresolved and classification review required. There is no contradiction: the archive has an eclipsing-binary label, the object-specific papers favor a semidetached near-contact interpretation, and the project has not promoted that physical interpretation to a reviewed classification. [A0; P1–P3]

The archive also lists spectral type `A2` without a supplying spectral bibcode in the snapshot. The object papers describe an approximately F0 hotter component and a cooler K-type component, specified as K5 in the 2001 abstract. The entries need not answer the same question: the snapshot does not say how its `A2` was obtained or whether it refers to a component or the combined light, while a type used in a binary analysis may be adopted rather than newly measured. It would be premature either to discard `A2` as erroneous or to substitute it for an independently verified primary-star type. [A0; P2; P3]

Later catalogue and survey papers linked to the object provide useful routes for checking the record, but their abstracts principally describe samples and methods. A bibliographic link to a contact-candidate search is not proof that RU UMi is a contact binary; a link to a semidetached search is not an independent fit of this particular target. Such a claim would require locating the target-specific row or discussion, verifying the identifier, and reading the reported result and flags. [P4–P7]

### What 96 references do—and do not—count

The value **96** is the snapshot’s `nbref` for SIMBAD OID 11673387: the number of bibliographic records indexed to that object by the service at the time represented by the snapshot. It is not the number of independent observations, eclipse minima, or studies dedicated to RU UMi. One object-specific paper can contribute many minima; a survey or compilation can contribute a bibliographic association while giving the star only a table entry. Nor does the supplied set of ten abstracts reproduce the 96-reference bibliography. A reference count can change as more literature is published and as existing literature is indexed. [A0; P1–P10]

The selection query requested up to 200 archive objects within \(2^\circ\) of the ICRS center \((206.3887630873795^\circ,+68.98165215406335^\circ)\), with `nbref >= 20`. It imposed no eclipsing-binary type filter. Its \(2^\circ\) is a **radius**: a spherical cap of angular radius \(r\) subtends \(\Omega=2\pi(1-\cos r)\), obtained by integrating the rings \(2\pi\sin\theta\,d\theta\) from \(\theta=0\) to \(r\). Here that is about \(12.56\ {\rm deg}^2\). RU UMi lies about \(1.01^\circ\) from the center and its recorded reference count easily passes the filter. The query has a `TOP 200` cap but no explicit ordering, so if more than 200 objects qualified, the query alone does not specify which eligible objects made it into the returned subset. [A0]

Randomizing a sky region does not randomize the processes that make objects eligible. Even with sky centers drawn uniformly in solid angle, the reference threshold favors sources that have attracted sustained observation or appear in repeatedly indexed catalogues. Brightness, sky coverage, observational history, and ease of recognizing variability can all affect that process. There is also selection before bibliography enters the picture: for a circular binary with approximately spherical stars of radii \(R_1,R_2\) and separation \(a\), an eclipse requires roughly \(a|\cos i|\lesssim R_1+R_2\), where \(i=90^\circ\) is edge-on. For isotropic orbital orientations, \(|\cos i|\) is uniform between zero and one, so the geometric eclipse probability is approximately \((R_1+R_2)/a\) when that ratio is below one. Detecting an eclipse then depends on depth, cadence, and coverage. The reference filter adds another selection on top of those effects. RU UMi is a useful case study because it has a substantial record; neither that record nor the random sky draw makes it representative of eclipsing binaries. [A0; P6; P7]

### Evidence gaps and scientific uncertainties

- **Astrometry and source localization.** The archive supplies a coherent set of aliases and a position consistent with the coordinates encoded in the 2MASS name. It does not supply the explicit epoch of the displayed position, the numerical Gaia proper-motion components and covariance, the native TIC row, or matched images and eclipse difference maps. The association is established at archive level; local contamination and pixel-level localization have not been independently verified here. [A0]
- **Discovery, designation, and first eclipses.** The original discovery announcement, naming entry, charts or plates, and earliest timed minima remain unexamined in the supplied record. The dated 1998–1999 campaign and the later reference to a 32-year light-curve interval constrain the history but do not establish discovery priority or the first eclipse date. [A0; P1; P3]
- **Study overlap and period change.** The publication order is secure from the metadata. The overlap of the observing material, the details of the historical timing reductions, and the significance of the apparent secular trend require the original tables and fits. The numerical rates omitted from the supplied P1 abstract remain unknown here. [P1–P3]
- **Physical classification.** The broad archival `EB*` label and the recurring semidetached near-contact interpretation are distinct claims. How close the primary is to filling its lobe, how uniquely the spot model explains the asymmetries, and what causes the reported timing trend remain questions for a reviewed fit to the underlying data rather than conclusions supplied by the names or the reference count. [A0; P1–P3]