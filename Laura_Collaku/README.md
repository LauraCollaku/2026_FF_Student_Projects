# Cosmic Discovery

**Author:** Laura Collaku  
**Vilnius University — Faculty of Physics, Light Engineering**

Cosmic Discovery is a scientific programming and educational astronomy project that combines real astronomical data, automated literature research, a relational database and AI-assisted scientific writing in an interactive discovery game. Each discovery is intended to teach the physics behind a real astronomical object, not simply display a catalogue entry.

## 1. Research question and motivation

**Can astronomical archive data, research publications and textbook knowledge be combined automatically to create a scientifically grounded, object-specific educational encyclopaedia for a randomly selected astronomical object?**

The motivation is to make astronomy engaging while retaining the depth of university-level physics. Instead of presenting only names, coordinates and classifications, the application connects the discovered object with the physical laws, mathematical models, chemical and nuclear processes, formation mechanisms and observational methods relevant to it.

The original project began with a database as an organised system for storing, finding, relating and updating collected information. SQLite provides a local-file database engine for this purpose. The project subsequently expanded into a research pipeline and a browser-based educational application.

## 2. Objectives

- Discover real astronomical objects through public scientific archives.
- Store object identities, classifications, measurements, relationships and provenance in a structured database.
- Construct a curriculum adapted to each object's scientific classification.
- Retrieve relevant publications and textbook material and identify candidate numerical evidence.
- Generate explanations that connect established theory and mathematics to the discovered object.
- Present the results through an interactive collection of astronomical cards and scientific field guides.

## 3. Data sources and acquisition

| Source | Role in the project |
| --- | --- |
| [SIMBAD (CDS)](https://simbad.cds.unistra.fr/simbad/) | Object discovery, celestial coordinates, catalogue identifiers, classifications, available measurements and bibliographic records. |
| [arXiv](https://arxiv.org/), [Crossref](https://www.crossref.org/) and [Semantic Scholar](https://www.semanticscholar.org/) | Publication metadata, DOI resolution and discovery of accessible scientific papers. |
| DOI-linked publishers and accessible repositories | Full scientific text where retrieval and access permissions allow it. |
| [CDS HiPS2FITS](https://alasky.cds.unistra.fr/hips-image-services/hips2fits) / Digitized Sky Survey | Optical sky cutouts centred on the discovered object's coordinates. |
| Locally supplied astronomy and physics textbooks | General scientific theory, retrieved using a SQLite FTS5 index of PDF text. |
| OpenAI Responses API | AI-assisted synthesis of retrieved evidence into educational chapters. This is a generation service, not an observational data source. |

The development textbook index contained 19 books, 8,171 searchable pages and 3,059 indexed sections. The original textbooks, extracted passages and private research caches are not redistributed. Users can construct their own index using lawfully accessible PDFs, as described below.

Public astronomical data and publication metadata are retrieved programmatically. Full-text access is not guaranteed: where retrieval fails, the system retains available metadata or abstracts rather than inventing the missing evidence.

## 4. Methodology and system architecture

```mermaid
flowchart TD
    A[Summon an object] --> B[SIMBAD archive query]
    B --> C[Identity, classification and SQLite storage]
    C --> D[Adaptive educational curriculum]
    C --> E[Literature and numerical evidence retrieval]
    D --> F[Chapter-specific textbook retrieval]
    E --> G[Evidence preparation]
    F --> G
    G --> H[Authorised AI chapter generation]
    H --> I[Citation and educational quality screening]
    I --> J[Saved chapters and scientific field guide]
    I --> K[Reusable theory draft library]
    C --> L[Collectible card and rarity reveal]
```

### Astronomical discovery and classification

The discovery algorithm queries randomly selected sky regions and selects eligible SIMBAD records, using bibliographic coverage as one criterion. It imports the selected object's identity, aliases, coordinates, classification and available measurements into the local database. Because eligibility depends on archive coverage and reference counts, this is not an unbiased sample of the universe.

The curriculum engine uses class-specific scientific profiles and a cached SIMBAD classification hierarchy. An unfamiliar subtype can inherit its broader scientific category; genuinely unresolved classifications receive provisional plans rather than invented physical identities. For example, an eclipsing binary can lead to chapters on orbital mechanics, stellar structure, fusion, radiation and Roche geometry, whereas an evolved star requires additional evolutionary physics.

### Research and educational synthesis

The research pipeline retrieves publications associated with an object, attempts to obtain accessible full text, and collects numerical passages with source provenance. Numerical candidates are not automatically treated as verified measurements: their object association, units, uncertainties and scientific context must be assessed.

The educational engine assigns scientific concepts to chapters and retrieves relevant textbook passages independently of the object-specific literature. Chapters are generated sequentially, with awareness of previously written material. The writing instructions call for physical explanations, mathematical derivations, worked examples and applications to the actual object. Where measured inputs are unavailable, illustrative calculations must be identified as such.

Generated text is screened for citation and structural problems, missing educational elements, repetition and object-specific relevance. These checks are safeguards, not independent scientific peer review. General-theory sections can be stored as reusable draft candidates; only explicitly reviewed modules are eligible for automatic reuse.

### Interactive application

The local web interface provides a collection gallery, astronomical survey images when available, four rarity tiers (Rare, Epic, Mythic and Cosmic), rarity-specific card rotations and synthesised sound effects, a loading screen with generation progress, and a chapter-based field guide with mathematical notation. Scientific research and paid AI writing are separate operations. Completed chapter files can be retained if writing is interrupted or the local spending allowance is reached.

## 5. Installation and execution

The development environment was Linux under WSL with Python 3.14. Run the following commands from the `Laura_Collaku/` directory. The supplied dependency snapshot records the development environment; compatibility with other Python versions or platforms has not been established.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-local-lock.txt
python src/cosmic_discovery/database.py
```

The database is generated at `data/cosmic_discovery.db` and is intentionally excluded from version control.

### Prepare scientific data

For textbook-assisted generation, place lawfully accessible astronomy and physics PDFs directly in `~/cosmic_textbooks/` and run:

```bash
mkdir -p ~/cosmic_textbooks
# Add your own accessible PDF textbooks to this directory before indexing.
PYTHONPATH=src python -m cosmic_discovery.textbook_ingestion --build
```

Refresh the astronomical classification hierarchy with:

```bash
PYTHONPATH=src python -c "from cosmic_discovery.educational_hierarchy import sync_taxonomy; print(len(sync_taxonomy()))"
```

The hierarchy and astronomical research services require internet access; textbook indexing is local. The precise retrieved data and educational results may vary with the available literature, taxonomy, textbooks and API model access.

### Configure optional AI generation

For paid scientific writing, create a local credentials file:

```bash
cp -n .env.example .env
chmod 600 .env
```

Edit `.env` locally and set `OPENAI_API_KEY` to your own valid key. Never commit or share the populated file. Research-only discovery and reading saved examples do not require paid AI generation. New AI writing requires compatible model access and an explicitly authorised local spending allowance.

### Launch the application

```bash
PYTHONPATH=src python -m cosmic_discovery.web_app
```

Open <http://localhost:8765> in a browser and keep the server running.

1. Select **Summon** to discover an astronomical object and retrieve scientific evidence.
2. View the revealed card and open its field guide.
3. For a fresh discovery, authorise a writing allowance and select **Generate remaining chapters** to generate educational content.
4. Open the saved book and navigate its chapters after writing completes.

A local spending allowance is an estimate-based safeguard, not a guaranteed provider-side charge cap. Survey images and externally hosted mathematical rendering may also require internet access. Generation times vary with source availability and model response time.

### Run automated tests

```bash
PYTHONPATH=src python -m pytest -q
```

## 6. Results

The exported discovery summary records the following saved educational outputs:

| Astronomical object | SIMBAD type | V3 chapters planned | V3 chapters written | Earlier V2 chapters | Saved words |
| --- | --- | ---: | ---: | ---: | ---: |
| RU Ursae Minoris (`V* RU UMi`) | EB* — eclipsing binary | 11 | 0 | 4 | 18,223 |
| NGC 7789 875 | HB* — horizontal branch star | 11 | 2 | 0 | 2,215 |
| 2 Hya (`* 2 Hya`) | EB* — eclipsing binary | 10 | 10 | 0 | 15,801 |
| **Total for these examples** | | **32** | **12** | **4** | **36,239** |

Word counts are whitespace-based counts of saved chapter files. Planned chapters are not completed chapters. The 2 Hya result demonstrates that the V3 workflow produced all ten planned chapter files for one discovery. This does not establish that every scientific claim or derivation in the book is correct.

The development process also produced the following intermediate results:

- The first RU UMi experiment generated four extensive V2 chapters, including mathematical treatments of Roche geometry and eclipse observations. Its repetitive research-audit style motivated the redesigned educational engine.
- A subsequent RU UMi research-only run retrieved matched PDF text for five of ten investigated publications and collected 461 unverified numerical evidence candidates without paid AI generation.
- NGC 7789 875 exposed a missing subtype mapping. The classification hierarchy upgrade allowed its curriculum to expand from four provisional chapters to eleven planned chapters.
- An earlier full regression test run reported 4,365 passing tests before the later educational and website upgrades. This is a historical development result, not a final test count for the submitted version.

Representative chapter files, curriculum plans and curated bibliographic metadata are included in `results/autonomous_discovery/`. The machine-readable export index is `results/submission_summary.json`.

The submitted examples are presentation snapshots: full source passages, private evidence packets, API caches and spending records are excluded. They are intended to be read as saved results, not used to resume paid generation. Start a fresh summon to reproduce the pipeline with locally retrieved evidence.

## 7. Repository organisation and reproducibility

| Path | Purpose |
| --- | --- |
| `src/cosmic_discovery/` | Database, astronomical archives, research, classification, AI integration, educational modules and website. |
| `src/cosmic_discovery/web_assets/` | Browser interface and interactive presentation assets. |
| `tests/` | Automated software regression tests. |
| `data/` | Non-private project resources and local generated data directories. |
| `results/` | Representative scientific outputs and the export summary. |
| `requirements-local-lock.txt` | Dependency versions recorded from the development environment. |
| `.env.example` | Empty credential template. |

The `.gitignore` retains representative results instead of excluding the whole results directory. Generated databases, raw and processed private caches, private textbook PDFs, credentials and log files are excluded. The code and data acquisition steps above describe how to regenerate local inputs. Submitted results preserve selected metadata and generated explanations rather than redistributing third-party research files.

## 8. Scientific limitations and future development

Cosmic Discovery is a research and educational prototype. Catalogue classifications may be incomplete, publications may be inaccessible, and AI-generated scientific explanations may contain errors. Extracted numerical candidates require verification against the original sources. Survey cutouts show the surrounding sky and are not necessarily resolved images of individual objects. Automated educational checks and a completed book do not replace scientific review.

Future work includes more systematic verification of published measurements, wider coverage of uncommon classifications, improved retrieval and generation speed, scientific diagrams and simulations, and expansion of the reviewed reusable theory library. Evaluation of learning outcomes and independent assessment of scientific accuracy remain open research questions.

## 9. Demonstration

A short demonstration video (approximately 30 seconds) is to accompany the final submission. It will show astronomical discovery, the rarity reveal, the collection and a previously generated scientific field guide. A finished example can be shown separately from the live research process, which may take longer than the video.
