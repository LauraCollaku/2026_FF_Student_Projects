"""Extensible internal scientific taxonomy for Cosmic Discovery.

Scientific concepts are defined independently of external
astronomical archive classification systems.

Hierarchy links represent subtype relationships.
"""


TAXONOMY_VERSION = "1.0.0"


CLASSIFICATION_DEFINITIONS = []


CLASSIFICATION_HIERARCHY = []


def define_classification(
    name,
    group,
    dimension,
    description,
    parents=()
):
    """Register a scientific classification definition."""

    CLASSIFICATION_DEFINITIONS.append({
        "classification_name": name,
        "classification_group": group,
        "classification_dimension": dimension,
        "description": description
    })

    for parent in parents:

        CLASSIFICATION_HIERARCHY.append({
            "child": name,
            "parent": parent
        })


# ============================================================
# FUNDAMENTAL ASTRONOMICAL CONCEPTS
# ============================================================


define_classification(
    "Astronomical entity",
    "Fundamental astronomy",
    "physical_nature",
    "A distinct entity, structure, event or phenomenon "
    "studied within astronomy."
)


define_classification(
    "Astronomical object",
    "Fundamental astronomy",
    "physical_nature",
    "A distinct physical object or body studied in astronomy.",
    parents=("Astronomical entity",)
)


define_classification(
    "Astronomical structure",
    "Fundamental astronomy",
    "physical_nature",
    "An identifiable spatial organization of astronomical "
    "matter or objects.",
    parents=("Astronomical entity",)
)


define_classification(
    "Astronomical system",
    "Fundamental astronomy",
    "physical_nature",
    "An organized collection of physically associated "
    "astronomical components.",
    parents=("Astronomical entity",)
)


define_classification(
    "Astronomical event",
    "Fundamental astronomy",
    "physical_nature",
    "An astronomical occurrence associated with a "
    "particular time or interval.",
    parents=("Astronomical entity",)
)


define_classification(
    "Astrophysical phenomenon",
    "Fundamental astronomy",
    "physical_nature",
    "A physical process or observable effect occurring "
    "in an astronomical environment.",
    parents=("Astronomical entity",)
)


# ============================================================
# STELLAR ASTROPHYSICS
# ============================================================


define_classification(
    "Stellar object",
    "Stellar astrophysics",
    "physical_nature",
    "An astronomical object representing a star, "
    "a forming star or a stellar remnant.",
    parents=("Astronomical object",)
)


define_classification(
    "Star",
    "Stellar astrophysics",
    "physical_nature",
    "A self-gravitating luminous plasma object whose "
    "evolution includes sustained nuclear fusion.",
    parents=("Stellar object",)
)


define_classification(
    "Protostar",
    "Stellar astrophysics",
    "evolutionary_stage",
    "A forming stellar object undergoing gravitational "
    "contraction and generally accreting material before "
    "sustained core hydrogen fusion begins.",
    parents=("Stellar object",)
)


define_classification(
    "Main-sequence star",
    "Stellar astrophysics",
    "evolutionary_stage",
    "A star generating energy through sustained "
    "hydrogen fusion in its core.",
    parents=("Star",)
)


define_classification(
    "Red dwarf",
    "Stellar astrophysics",
    "physical_subtype",
    "A cool, low-mass main-sequence star.",
    parents=("Main-sequence star",)
)


define_classification(
    "Giant star",
    "Stellar astrophysics",
    "physical_subtype",
    "A star with a substantially larger radius and "
    "luminosity than a main-sequence star of similar "
    "effective temperature.",
    parents=("Star",)
)


define_classification(
    "Red giant",
    "Stellar astrophysics",
    "physical_subtype",
    "An evolved giant star with a relatively cool "
    "photosphere and expanded outer envelope.",
    parents=("Giant star",)
)


define_classification(
    "Supergiant star",
    "Stellar astrophysics",
    "physical_subtype",
    "A highly luminous star belonging to the "
    "supergiant luminosity category.",
    parents=("Star",)
)


define_classification(
    "Red supergiant",
    "Stellar astrophysics",
    "physical_subtype",
    "A supergiant star with a relatively low "
    "effective surface temperature.",
    parents=("Supergiant star",)
)


define_classification(
    "Blue supergiant",
    "Stellar astrophysics",
    "physical_subtype",
    "A hot and highly luminous supergiant star.",
    parents=("Supergiant star",)
)


define_classification(
    "Wolf-Rayet star",
    "Stellar astrophysics",
    "physical_subtype",
    "A star characterized by prominent broad emission "
    "lines associated with powerful stellar winds.",
    parents=("Star",)
)


define_classification(
    "Stellar remnant",
    "Stellar astrophysics",
    "physical_nature",
    "A compact physical remnant produced through "
    "stellar evolution.",
    parents=("Stellar object",)
)


define_classification(
    "Compact object",
    "Compact-object astrophysics",
    "physical_nature",
    "An astronomical object characterized by an "
    "exceptionally compact physical configuration.",
    parents=("Astronomical object",)
)


define_classification(
    "White dwarf",
    "Compact-object astrophysics",
    "physical_subtype",
    "A stellar remnant supported predominantly by "
    "electron degeneracy pressure.",
    parents=("Stellar remnant", "Compact object")
)


define_classification(
    "Neutron star",
    "Compact-object astrophysics",
    "physical_subtype",
    "An extremely dense compact stellar remnant "
    "composed predominantly of neutron-rich matter.",
    parents=("Stellar remnant", "Compact object")
)


define_classification(
    "Magnetar",
    "Compact-object astrophysics",
    "physical_subtype",
    "A neutron star characterized by exceptionally "
    "strong magnetic fields and associated activity.",
    parents=("Neutron star",)
)


define_classification(
    "Pulsar",
    "Compact-object astrophysics",
    "observational_characteristic",
    "A rotating neutron star observed through periodic "
    "pulses of electromagnetic radiation.",
    parents=("Neutron star",)
)
# ============================================================
# BLACK HOLES
# ============================================================


define_classification(
    "Black hole",
    "Compact-object astrophysics",
    "physical_nature",
    "A region of spacetime bounded by an event horizon "
    "from within which signals cannot escape to distant "
    "external observers.",
    parents=("Compact object",)
)


define_classification(
    "Stellar-mass black hole",
    "Compact-object astrophysics",
    "physical_subtype",
    "A black hole with a mass on the stellar scale.",
    parents=("Black hole",)
)


define_classification(
    "Intermediate-mass black hole",
    "Compact-object astrophysics",
    "physical_subtype",
    "A black hole with a mass intermediate between "
    "stellar-mass and supermassive black holes.",
    parents=("Black hole",)
)


define_classification(
    "Supermassive black hole",
    "Compact-object astrophysics",
    "physical_subtype",
    "A black hole typically possessing a mass of "
    "hundreds of thousands to billions of solar masses.",
    parents=("Black hole",)
)


define_classification(
    "Primordial black hole",
    "Compact-object astrophysics",
    "physical_subtype",
    "A hypothetical black hole formed through processes "
    "in the early universe rather than stellar collapse.",
    parents=("Black hole",)
)


# ============================================================
# SUBSTELLAR OBJECTS
# ============================================================


define_classification(
    "Substellar object",
    "Substellar astrophysics",
    "physical_nature",
    "An astronomical body with insufficient mass to "
    "sustain ordinary stellar hydrogen fusion.",
    parents=("Astronomical object",)
)


define_classification(
    "Brown dwarf",
    "Substellar astrophysics",
    "physical_subtype",
    "A substellar object unable to sustain ordinary "
    "hydrogen fusion but potentially capable of "
    "temporary deuterium fusion.",
    parents=("Substellar object",)
)


# ============================================================
# PLANETARY SCIENCE
# ============================================================


define_classification(
    "Planetary body",
    "Planetary science",
    "physical_nature",
    "A natural astronomical body studied within "
    "planetary science, including planets, dwarf "
    "planets and natural satellites.",
    parents=("Astronomical object",)
)


define_classification(
    "Planet",
    "Planetary science",
    "physical_nature",
    "A nonstellar astronomical body classified as a "
    "planet under an applicable planetary definition.",
    parents=("Planetary body",)
)


define_classification(
    "Exoplanet",
    "Planetary science",
    "physical_subtype",
    "A planet located outside the Solar System.",
    parents=("Planet",)
)


define_classification(
    "Terrestrial planet",
    "Planetary science",
    "physical_subtype",
    "A planet composed predominantly of rocky "
    "and metallic materials.",
    parents=("Planet",)
)


define_classification(
    "Giant planet",
    "Planetary science",
    "physical_subtype",
    "A large planet with a substantial volatile-rich "
    "interior or gaseous envelope.",
    parents=("Planet",)
)


define_classification(
    "Gas giant",
    "Planetary science",
    "physical_subtype",
    "A giant planet composed predominantly of "
    "hydrogen and helium.",
    parents=("Giant planet",)
)


define_classification(
    "Ice giant",
    "Planetary science",
    "physical_subtype",
    "A giant planet with a substantial proportion "
    "of elements heavier than hydrogen and helium.",
    parents=("Giant planet",)
)


define_classification(
    "Hot Jupiter",
    "Planetary science",
    "physical_subtype",
    "A Jupiter-like giant exoplanet receiving intense "
    "stellar irradiation, typically in a close orbit.",
    parents=("Exoplanet", "Gas giant")
)


define_classification(
    "Super-Earth",
    "Planetary science",
    "physical_subtype",
    "An exoplanet in a mass or radius category above "
    "Earth and below larger giant planets, without "
    "necessarily possessing an Earth-like composition.",
    parents=("Exoplanet",)
)


define_classification(
    "Mini-Neptune",
    "Planetary science",
    "physical_subtype",
    "An exoplanet smaller than Neptune, typically "
    "possessing a substantial volatile-rich envelope.",
    parents=("Exoplanet",)
)


define_classification(
    "Circumbinary planet",
    "Planetary science",
    "system_configuration",
    "A planet orbiting both stars of a binary "
    "stellar system.",
    parents=("Planet",)
)


define_classification(
    "Rogue planet",
    "Planetary science",
    "system_configuration",
    "A planetary-mass object not gravitationally "
    "bound to a host star.",
    parents=("Planetary body",)
)


define_classification(
    "Dwarf planet",
    "Planetary science",
    "physical_subtype",
    "A body orbiting the Sun that is approximately "
    "in hydrostatic equilibrium, has not cleared "
    "its orbital neighbourhood and is not a satellite.",
    parents=("Planetary body",)
)


define_classification(
    "Natural satellite",
    "Planetary science",
    "physical_nature",
    "A naturally occurring astronomical body "
    "gravitationally bound in orbit around another "
    "nonstellar astronomical body.",
    parents=("Astronomical object",)
)


define_classification(
    "Moon",
    "Planetary science",
    "physical_subtype",
    "A natural satellite orbiting a planet, dwarf "
    "planet or other minor planetary body.",
    parents=("Natural satellite",)
)


define_classification(
    "Exomoon",
    "Planetary science",
    "physical_subtype",
    "A natural satellite of an extrasolar planet.",
    parents=("Moon",)
)


# ============================================================
# SMALL SOLAR SYSTEM BODIES
# ============================================================


define_classification(
    "Small Solar System body",
    "Planetary science",
    "physical_nature",
    "A body orbiting the Sun that is neither a planet, "
    "a dwarf planet nor a natural satellite.",
    parents=("Astronomical object",)
)


define_classification(
    "Asteroid",
    "Planetary science",
    "physical_subtype",
    "A small Solar System body typically composed "
    "of rocky, metallic or carbon-rich material.",
    parents=("Small Solar System body",)
)


define_classification(
    "Comet",
    "Planetary science",
    "physical_subtype",
    "A small Solar System body containing volatile "
    "materials that may produce a coma and tails "
    "when heated by solar radiation.",
    parents=("Small Solar System body",)
)


define_classification(
    "Meteoroid",
    "Planetary science",
    "physical_subtype",
    "A relatively small natural solid body moving "
    "through interplanetary space.",
    parents=("Astronomical object",)
)


define_classification(
    "Trans-Neptunian object",
    "Planetary science",
    "observational_characteristic",
    "A Solar System body whose orbital semimajor "
    "axis exceeds that of Neptune.",
    parents=("Astronomical object",)
)


define_classification(
    "Near-Earth asteroid",
    "Planetary science",
    "physical_subtype",
    "An asteroid with an orbital perihelion "
    "distance below 1.3 astronomical units.",
    parents=("Asteroid",)
)


define_classification(
    "Interstellar object",
    "Planetary science",
    "physical_subtype",
    "A natural astronomical body travelling through "
    "interstellar space, including objects passing "
    "through the Solar System on unbound trajectories.",
    parents=("Astronomical object",)
)
# ============================================================
# GALACTIC ASTROPHYSICS
# ============================================================


define_classification(
    "Galaxy",
    "Galactic astrophysics",
    "physical_nature",
    "A gravitationally bound system containing stars, "
    "stellar remnants, and potentially interstellar matter "
    "and dark matter.",
    parents=("Astronomical system",)
)


define_classification(
    "Spiral galaxy",
    "Galactic astrophysics",
    "morphology",
    "A galaxy characterized by a disk containing "
    "recognizable spiral structure.",
    parents=("Galaxy",)
)


define_classification(
    "Barred spiral galaxy",
    "Galactic astrophysics",
    "morphology",
    "A spiral galaxy containing an elongated central "
    "stellar bar.",
    parents=("Spiral galaxy",)
)


define_classification(
    "Unbarred spiral galaxy",
    "Galactic astrophysics",
    "morphology",
    "A spiral galaxy without a prominent central "
    "stellar bar.",
    parents=("Spiral galaxy",)
)


define_classification(
    "Elliptical galaxy",
    "Galactic astrophysics",
    "morphology",
    "A galaxy characterized by a predominantly "
    "ellipsoidal stellar distribution.",
    parents=("Galaxy",)
)


define_classification(
    "Lenticular galaxy",
    "Galactic astrophysics",
    "morphology",
    "A disk galaxy with a central bulge and little "
    "or no prominent spiral structure.",
    parents=("Galaxy",)
)


define_classification(
    "Irregular galaxy",
    "Galactic astrophysics",
    "morphology",
    "A galaxy lacking a regular spiral or "
    "elliptical morphology.",
    parents=("Galaxy",)
)


define_classification(
    "Dwarf galaxy",
    "Galactic astrophysics",
    "physical_subtype",
    "A galaxy with relatively low stellar mass "
    "and luminosity compared with larger galaxies.",
    parents=("Galaxy",)
)


define_classification(
    "Dwarf spheroidal galaxy",
    "Galactic astrophysics",
    "morphology",
    "A low-luminosity dwarf galaxy with a diffuse "
    "approximately spheroidal stellar distribution.",
    parents=("Dwarf galaxy",)
)


define_classification(
    "Dwarf irregular galaxy",
    "Galactic astrophysics",
    "morphology",
    "A dwarf galaxy exhibiting irregular morphology.",
    parents=("Dwarf galaxy", "Irregular galaxy")
)


define_classification(
    "Ultra-diffuse galaxy",
    "Galactic astrophysics",
    "observational_characteristic",
    "A galaxy with a large effective radius and "
    "exceptionally low surface brightness.",
    parents=("Galaxy",)
)


define_classification(
    "Starburst galaxy",
    "Galactic astrophysics",
    "observational_characteristic",
    "A galaxy undergoing an unusually intense "
    "episode of star formation.",
    parents=("Galaxy",)
)


define_classification(
    "Active galaxy",
    "Galactic astrophysics",
    "observational_characteristic",
    "A galaxy hosting an active galactic nucleus.",
    parents=("Galaxy",)
)


define_classification(
    "Active galactic nucleus",
    "Galactic astrophysics",
    "physical_nature",
    "A luminous galactic nuclear region powered "
    "primarily by accretion onto a supermassive "
    "black hole.",
    parents=("Astronomical structure",)
)


define_classification(
    "Seyfert galaxy",
    "Galactic astrophysics",
    "physical_subtype",
    "An active galaxy exhibiting characteristic "
    "nuclear emission associated with accretion.",
    parents=("Active galaxy",)
)


define_classification(
    "Radio galaxy",
    "Galactic astrophysics",
    "observational_characteristic",
    "An active galaxy exhibiting prominent "
    "radio emission associated with nuclear activity.",
    parents=("Active galaxy",)
)


define_classification(
    "Quasar",
    "Galactic astrophysics",
    "physical_subtype",
    "A highly luminous active galactic nucleus "
    "powered by accretion onto a supermassive "
    "black hole.",
    parents=("Active galactic nucleus",)
)


define_classification(
    "Blazar",
    "Galactic astrophysics",
    "observational_characteristic",
    "An active galactic nucleus with a relativistic "
    "jet oriented approximately toward the observer.",
    parents=("Active galactic nucleus",)
)


define_classification(
    "BL Lacertae object",
    "Galactic astrophysics",
    "physical_subtype",
    "A blazar characterized by weak or absent "
    "prominent optical emission lines.",
    parents=("Blazar",)
)


define_classification(
    "Flat-spectrum radio quasar",
    "Galactic astrophysics",
    "physical_subtype",
    "A radio-loud quasar with blazar characteristics "
    "and a relatively flat radio spectrum.",
    parents=("Quasar", "Blazar")
)


# ============================================================
# INTERSTELLAR MEDIUM AND NEBULAE
# ============================================================


define_classification(
    "Interstellar structure",
    "Interstellar medium",
    "physical_nature",
    "An identifiable structure formed from matter "
    "within the interstellar medium.",
    parents=("Astronomical structure",)
)


define_classification(
    "Interstellar cloud",
    "Interstellar medium",
    "physical_nature",
    "A concentration of gas and potentially dust "
    "within the interstellar medium.",
    parents=("Interstellar structure",)
)


define_classification(
    "Molecular cloud",
    "Interstellar medium",
    "physical_subtype",
    "An interstellar cloud containing a substantial "
    "fraction of molecular gas.",
    parents=("Interstellar cloud",)
)


define_classification(
    "Giant molecular cloud",
    "Interstellar medium",
    "physical_subtype",
    "A massive and spatially extended molecular cloud "
    "that may host regions of star formation.",
    parents=("Molecular cloud",)
)


define_classification(
    "Nebula",
    "Interstellar medium",
    "physical_nature",
    "An identifiable astronomical cloud or extended "
    "structure composed of gas and potentially dust.",
    parents=("Interstellar structure",)
)


define_classification(
    "Emission nebula",
    "Interstellar medium",
    "observational_characteristic",
    "A nebula observed through radiation emitted "
    "by its constituent material.",
    parents=("Nebula",)
)


define_classification(
    "Reflection nebula",
    "Interstellar medium",
    "observational_characteristic",
    "A nebula visible primarily through scattering "
    "of radiation from nearby sources.",
    parents=("Nebula",)
)


define_classification(
    "Dark nebula",
    "Interstellar medium",
    "observational_characteristic",
    "A nebula detected through extinction of "
    "background radiation by intervening material.",
    parents=("Nebula",)
)


define_classification(
    "H II region",
    "Interstellar medium",
    "physical_subtype",
    "A region of predominantly ionized hydrogen "
    "maintained by ionizing radiation.",
    parents=("Interstellar structure",)
)


define_classification(
    "Planetary nebula",
    "Interstellar medium",
    "physical_subtype",
    "An ionized gaseous envelope expelled during "
    "the late evolution of a low- or intermediate-mass "
    "star.",
    parents=("Nebula",)
)


define_classification(
    "Supernova remnant",
    "Interstellar medium",
    "physical_nature",
    "An expanding structure produced by a supernova "
    "and its interaction with surrounding material.",
    parents=("Interstellar structure",)
)


define_classification(
    "Pulsar wind nebula",
    "Interstellar medium",
    "physical_subtype",
    "A nebula powered by the relativistic particle "
    "wind of a pulsar.",
    parents=("Nebula",)
)


define_classification(
    "Star-forming region",
    "Interstellar medium",
    "observational_characteristic",
    "An astronomical region containing ongoing "
    "or recent stellar formation.",
    parents=("Interstellar structure",)
)


define_classification(
    "Bok globule",
    "Interstellar medium",
    "physical_subtype",
    "A relatively small, dense and isolated "
    "dark molecular cloud.",
    parents=("Molecular cloud", "Dark nebula")
)


define_classification(
    "Herbig-Haro object",
    "Interstellar medium",
    "physical_subtype",
    "A localized emission structure produced by "
    "shocks associated with outflows from young "
    "stellar objects.",
    parents=("Interstellar structure",)
)


# ============================================================
# ASTRONOMICAL SYSTEMS
# ============================================================


define_classification(
    "Stellar system",
    "Astronomical systems",
    "system_configuration",
    "A gravitationally associated system of stars "
    "or stellar remnants.",
    parents=("Astronomical system",)
)


define_classification(
    "Binary stellar system",
    "Astronomical systems",
    "system_configuration",
    "A gravitationally bound system containing "
    "two stellar components.",
    parents=("Stellar system",)
)


define_classification(
    "Multiple stellar system",
    "Astronomical systems",
    "system_configuration",
    "A gravitationally associated stellar system "
    "containing three or more stellar components.",
    parents=("Stellar system",)
)


define_classification(
    "Eclipsing binary",
    "Astronomical systems",
    "observational_characteristic",
    "A binary stellar system whose orbital geometry "
    "produces observable eclipses.",
    parents=("Binary stellar system",)
)


define_classification(
    "Spectroscopic binary",
    "Astronomical systems",
    "observational_characteristic",
    "A binary stellar system identified through "
    "orbital signatures in its observed spectrum.",
    parents=("Binary stellar system",)
)


define_classification(
    "Contact binary",
    "Astronomical systems",
    "system_configuration",
    "A binary stellar system whose components "
    "share a common outer envelope.",
    parents=("Binary stellar system",)
)


define_classification(
    "X-ray binary",
    "Astronomical systems",
    "physical_subtype",
    "A binary system containing a compact accretor "
    "and a donor component, producing significant "
    "X-ray emission.",
    parents=("Binary stellar system",)
)


define_classification(
    "High-mass X-ray binary",
    "Astronomical systems",
    "physical_subtype",
    "An X-ray binary containing a high-mass "
    "stellar donor.",
    parents=("X-ray binary",)
)


define_classification(
    "Low-mass X-ray binary",
    "Astronomical systems",
    "physical_subtype",
    "An X-ray binary containing a low-mass "
    "stellar donor.",
    parents=("X-ray binary",)
)


define_classification(
    "Cataclysmic variable system",
    "Astronomical systems",
    "physical_subtype",
    "An interacting binary system in which "
    "a white dwarf accretes material from "
    "a companion.",
    parents=("Binary stellar system",)
)


define_classification(
    "Planetary system",
    "Astronomical systems",
    "system_configuration",
    "A system containing one or more planets "
    "gravitationally bound to a host star "
    "or stellar system.",
    parents=("Astronomical system",)
)


define_classification(
    "Star cluster",
    "Astronomical systems",
    "physical_nature",
    "A concentration of stars associated through "
    "mutual gravity, although some clusters may be "
    "undergoing dynamical dissolution.",
    parents=("Stellar system",)
)


define_classification(
    "Open star cluster",
    "Astronomical systems",
    "physical_subtype",
    "A generally loose stellar cluster formed "
    "from a common star-forming environment.",
    parents=("Star cluster",)
)


define_classification(
    "Globular star cluster",
    "Astronomical systems",
    "physical_subtype",
    "A dense gravitationally bound stellar cluster "
    "with an approximately spheroidal distribution.",
    parents=("Star cluster",)
)


# ============================================================
# LARGE-SCALE COSMIC STRUCTURES
# ============================================================


define_classification(
    "Galaxy association",
    "Large-scale structures",
    "physical_nature",
    "An identifiable physical association of galaxies.",
    parents=("Astronomical structure",)
)


define_classification(
    "Galaxy group",
    "Large-scale structures",
    "physical_subtype",
    "A relatively small physical association "
    "of galaxies.",
    parents=("Galaxy association",)
)


define_classification(
    "Galaxy cluster",
    "Large-scale structures",
    "physical_subtype",
    "A massive gravitationally bound association "
    "of galaxies, dark matter and typically "
    "hot intracluster gas.",
    parents=("Galaxy association",)
)


define_classification(
    "Galaxy supercluster",
    "Large-scale structures",
    "physical_subtype",
    "A large-scale association of galaxy groups "
    "and clusters that is not necessarily "
    "gravitationally bound as a whole.",
    parents=("Astronomical structure",)
)


define_classification(
    "Cosmic web",
    "Large-scale structures",
    "physical_nature",
    "The large-scale interconnected distribution "
    "of matter forming filaments, sheets, "
    "nodes and voids.",
    parents=("Astronomical structure",)
)


define_classification(
    "Cosmic filament",
    "Large-scale structures",
    "morphology",
    "An elongated overdense structure within "
    "the large-scale distribution of matter.",
    parents=("Astronomical structure",)
)


define_classification(
    "Cosmic wall",
    "Large-scale structures",
    "morphology",
    "An extended sheet-like overdense structure "
    "in the cosmic matter distribution.",
    parents=("Astronomical structure",)
)


define_classification(
    "Cosmic void",
    "Large-scale structures",
    "physical_subtype",
    "A large cosmological region with a matter "
    "density substantially below the cosmic mean.",
    parents=("Astronomical structure",)
)
# ============================================================
# ASTRONOMICAL EVENTS AND TRANSIENTS
# ============================================================


define_classification(
    "Astronomical transient",
    "Time-domain astronomy",
    "physical_subtype",
    "An astronomical event characterized by a temporary "
    "appearance or substantial change in observable emission.",
    parents=("Astronomical event",)
)


define_classification(
    "Supernova",
    "Stellar explosions",
    "physical_subtype",
    "A powerful stellar explosion associated with "
    "catastrophic stellar evolution or thermonuclear disruption.",
    parents=("Astronomical transient",)
)


define_classification(
    "Core-collapse supernova",
    "Stellar explosions",
    "physical_subtype",
    "A supernova resulting from the gravitational "
    "collapse of a massive stellar core.",
    parents=("Supernova",)
)


define_classification(
    "Thermonuclear supernova",
    "Stellar explosions",
    "physical_subtype",
    "A supernova powered primarily by runaway "
    "thermonuclear reactions in degenerate stellar matter.",
    parents=("Supernova",)
)


define_classification(
    "Type Ia supernova",
    "Stellar explosions",
    "observational_characteristic",
    "A supernova spectroscopically characterized by "
    "the absence of hydrogen and characteristic silicon "
    "absorption near maximum light.",
    parents=("Supernova",)
)


define_classification(
    "Type II supernova",
    "Stellar explosions",
    "observational_characteristic",
    "A supernova whose observed spectrum contains "
    "prominent hydrogen features.",
    parents=("Supernova",)
)


define_classification(
    "Type Ib supernova",
    "Stellar explosions",
    "observational_characteristic",
    "A supernova characterized by helium spectral "
    "features and the absence of prominent hydrogen lines.",
    parents=("Supernova",)
)


define_classification(
    "Type Ic supernova",
    "Stellar explosions",
    "observational_characteristic",
    "A supernova lacking prominent hydrogen "
    "and helium spectral features.",
    parents=("Supernova",)
)


define_classification(
    "Superluminous supernova",
    "Stellar explosions",
    "observational_characteristic",
    "A supernova exhibiting exceptionally high "
    "luminosity compared with ordinary supernovae.",
    parents=("Supernova",)
)


define_classification(
    "Pair-instability supernova",
    "Stellar explosions",
    "physical_subtype",
    "A thermonuclear stellar explosion triggered by "
    "electron-positron pair production reducing "
    "pressure support within a sufficiently massive star.",
    parents=("Thermonuclear supernova",)
)


define_classification(
    "Nova",
    "Stellar explosions",
    "physical_subtype",
    "A transient brightening produced by a thermonuclear "
    "runaway on the surface of an accreting white dwarf.",
    parents=("Astronomical transient",)
)


define_classification(
    "Kilonova",
    "Time-domain astronomy",
    "physical_subtype",
    "A transient electromagnetic event powered "
    "substantially by radioactive decay of nuclei "
    "synthesized in neutron-rich merger ejecta.",
    parents=("Astronomical transient",)
)


define_classification(
    "Tidal disruption event",
    "Time-domain astronomy",
    "physical_subtype",
    "An event in which a star is partially or completely "
    "disrupted by the tidal gravitational field "
    "of a black hole.",
    parents=("Astronomical event",)
)


define_classification(
    "Compact-object merger",
    "Relativistic astrophysics",
    "physical_subtype",
    "An event in which two compact astronomical "
    "objects coalesce into a resulting system or remnant.",
    parents=("Astronomical event",)
)


define_classification(
    "Binary black hole merger",
    "Relativistic astrophysics",
    "physical_subtype",
    "The coalescence of two black holes.",
    parents=("Compact-object merger",)
)


define_classification(
    "Binary neutron star merger",
    "Relativistic astrophysics",
    "physical_subtype",
    "The coalescence of two neutron stars.",
    parents=("Compact-object merger",)
)


define_classification(
    "Neutron star-black hole merger",
    "Relativistic astrophysics",
    "physical_subtype",
    "The coalescence of a neutron star and a black hole.",
    parents=("Compact-object merger",)
)


define_classification(
    "Gamma-ray burst",
    "High-energy astrophysics",
    "observational_characteristic",
    "A transient burst of intense gamma-ray radiation "
    "originating from an astrophysical source.",
    parents=("Astronomical transient",)
)


define_classification(
    "Short gamma-ray burst",
    "High-energy astrophysics",
    "observational_characteristic",
    "A gamma-ray burst belonging to the observational "
    "population characterized by relatively short durations.",
    parents=("Gamma-ray burst",)
)


define_classification(
    "Long gamma-ray burst",
    "High-energy astrophysics",
    "observational_characteristic",
    "A gamma-ray burst belonging to the observational "
    "population characterized by relatively long durations.",
    parents=("Gamma-ray burst",)
)


define_classification(
    "Fast radio burst",
    "Radio astronomy",
    "observational_characteristic",
    "A brief and intense astrophysical radio burst "
    "typically lasting milliseconds.",
    parents=("Astronomical transient",)
)


define_classification(
    "Gravitational-wave event",
    "Gravitational-wave astronomy",
    "observational_characteristic",
    "An astronomical event identified through a "
    "transient gravitational-wave signal.",
    parents=("Astronomical event",)
)


define_classification(
    "Stellar flare",
    "Stellar astrophysics",
    "physical_subtype",
    "A rapid release of energy in a stellar atmosphere "
    "associated with magnetic activity.",
    parents=("Astronomical transient",)
)


define_classification(
    "Solar flare",
    "Solar physics",
    "physical_subtype",
    "A stellar flare occurring on the Sun.",
    parents=("Stellar flare",)
)


define_classification(
    "Coronal mass ejection",
    "Stellar astrophysics",
    "physical_subtype",
    "An event involving the expulsion of plasma "
    "and magnetic fields from a stellar corona.",
    parents=("Astronomical event",)
)


# ============================================================
# ASTROPHYSICAL PHENOMENA
# ============================================================


define_classification(
    "Gravitational lensing",
    "Relativistic astrophysics",
    "physical_subtype",
    "The deflection of light by spacetime curvature "
    "associated with a gravitational field.",
    parents=("Astrophysical phenomenon",)
)


define_classification(
    "Strong gravitational lensing",
    "Relativistic astrophysics",
    "physical_subtype",
    "Gravitational lensing producing effects such as "
    "multiple images, arcs or Einstein rings.",
    parents=("Gravitational lensing",)
)


define_classification(
    "Weak gravitational lensing",
    "Relativistic astrophysics",
    "physical_subtype",
    "Gravitational lensing producing relatively small "
    "distortions in observed source images.",
    parents=("Gravitational lensing",)
)


define_classification(
    "Gravitational microlensing",
    "Relativistic astrophysics",
    "physical_subtype",
    "Gravitational lensing typically detected through "
    "changes in apparent brightness when individual "
    "lensed images cannot be spatially resolved.",
    parents=("Gravitational lensing",)
)


define_classification(
    "Einstein ring",
    "Relativistic astrophysics",
    "observational_characteristic",
    "A ring-like lensed image produced by near "
    "alignment of a background source, gravitational "
    "lens and observer.",
    parents=("Astronomical entity",)
)


define_classification(
    "Accretion",
    "Astrophysical processes",
    "physical_subtype",
    "The accumulation of matter onto an astronomical "
    "object or system through gravitational processes.",
    parents=("Astrophysical phenomenon",)
)


define_classification(
    "Accretion disk",
    "Astrophysical structures",
    "physical_nature",
    "A rotating distribution of matter surrounding "
    "a central object and transporting mass and "
    "angular momentum.",
    parents=("Astronomical structure",)
)


define_classification(
    "Astrophysical jet",
    "Astrophysical structures",
    "physical_nature",
    "A collimated outflow of matter and energy "
    "from an astronomical source.",
    parents=("Astronomical structure",)
)


define_classification(
    "Relativistic jet",
    "High-energy astrophysics",
    "physical_subtype",
    "An astrophysical jet containing material "
    "moving at relativistic velocities.",
    parents=("Astrophysical jet",)
)


define_classification(
    "Gravitational wave",
    "Relativistic astrophysics",
    "physical_subtype",
    "A propagating perturbation of spacetime "
    "curvature described by general relativity.",
    parents=("Astrophysical phenomenon",)
)


define_classification(
    "Cosmic microwave background",
    "Cosmology",
    "physical_subtype",
    "Relic electromagnetic radiation originating "
    "from the early universe and observed today "
    "predominantly at microwave wavelengths.",
    parents=("Astrophysical phenomenon",)
)


define_classification(
    "Cosmic ray",
    "Astroparticle physics",
    "physical_nature",
    "A high-energy particle of extraterrestrial "
    "origin, commonly a proton or atomic nucleus.",
    parents=("Astronomical entity",)
)


define_classification(
    "Astrophysical neutrino",
    "Astroparticle physics",
    "physical_nature",
    "A neutrino produced by an astrophysical process.",
    parents=("Astronomical entity",)
)


# ============================================================
# OBSERVATIONAL CHARACTERISTICS
# ============================================================


define_classification(
    "Electromagnetic source",
    "Observational astronomy",
    "observational_characteristic",
    "An astronomical entity detected through "
    "electromagnetic radiation."
)


define_classification(
    "Radio source",
    "Radio astronomy",
    "observational_characteristic",
    "An astronomical source detected at radio wavelengths.",
    parents=("Electromagnetic source",)
)


define_classification(
    "Microwave source",
    "Observational astronomy",
    "observational_characteristic",
    "An astronomical source detected at microwave wavelengths.",
    parents=("Electromagnetic source",)
)


define_classification(
    "Infrared source",
    "Infrared astronomy",
    "observational_characteristic",
    "An astronomical source detected at infrared wavelengths.",
    parents=("Electromagnetic source",)
)


define_classification(
    "Optical source",
    "Optical astronomy",
    "observational_characteristic",
    "An astronomical source detected at visible wavelengths.",
    parents=("Electromagnetic source",)
)


define_classification(
    "Ultraviolet source",
    "Ultraviolet astronomy",
    "observational_characteristic",
    "An astronomical source detected at ultraviolet wavelengths.",
    parents=("Electromagnetic source",)
)


define_classification(
    "X-ray source",
    "High-energy astrophysics",
    "observational_characteristic",
    "An astronomical source detected through X-ray radiation.",
    parents=("Electromagnetic source",)
)


define_classification(
    "Gamma-ray source",
    "High-energy astrophysics",
    "observational_characteristic",
    "An astronomical source detected through gamma-ray radiation.",
    parents=("Electromagnetic source",)
)


define_classification(
    "Variable source",
    "Time-domain astronomy",
    "observational_characteristic",
    "An astronomical source exhibiting measurable "
    "variations in observed emission."
)


define_classification(
    "Variable star",
    "Stellar astrophysics",
    "observational_characteristic",
    "A star exhibiting measurable variations "
    "in observed brightness.",
    parents=("Star", "Variable source")
)


define_classification(
    "Pulsating variable star",
    "Stellar astrophysics",
    "observational_characteristic",
    "A variable star whose brightness changes "
    "are associated with stellar pulsations.",
    parents=("Variable star",)
)


define_classification(
    "Cepheid variable",
    "Stellar astrophysics",
    "physical_subtype",
    "A pulsating variable star belonging to the "
    "Cepheid family of radially pulsating stars, "
    "including classical and Type II Cepheids, "
    "which exhibit characteristic period-luminosity "
    "relationships.",
    parents=("Pulsating variable star",)
)


define_classification(
    "RR Lyrae variable",
    "Stellar astrophysics",
    "physical_subtype",
    "A pulsating variable star typically associated "
    "with the horizontal branch of stellar evolution.",
    parents=("Pulsating variable star",)
)


define_classification(
    "Mira variable",
    "Stellar astrophysics",
    "physical_subtype",
    "A long-period pulsating evolved star "
    "exhibiting large brightness variations.",
    parents=("Pulsating variable star",)
)


define_classification(
    "Emission-line source",
    "Spectroscopic astronomy",
    "observational_characteristic",
    "An astronomical source exhibiting identifiable "
    "emission lines in its observed spectrum.",
    parents=("Electromagnetic source",)
)


define_classification(
    "Polarized radiation source",
    "Observational astronomy",
    "observational_characteristic",
    "An astronomical source exhibiting measurable "
    "polarization of its electromagnetic radiation.",
    parents=("Electromagnetic source",)
)
