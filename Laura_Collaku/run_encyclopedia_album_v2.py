"""Cosmic Discovery: flippable collectibles and an interactive scientific book.
Run from the project root: python run_encyclopedia_album_v2.py
No paid API calls. Artwork loads from credited public sources in the browser.
"""
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
import math

ARTWORK = {
    'HD 226868': ('https://imagine.gsfc.nasa.gov/features/yba/CygX1_mass/density/images/cygx1_palomar.png', 'Optical observation of the star field', 'Palomar Observatory / NASA HEASARC', 'https://imagine.gsfc.nasa.gov/features/yba/CygX1_mass/density/data.html'),
    'Cygnus X-1 black hole': ('https://chandra.si.edu/photo/2011/cygx1/cygx1_ill.jpg', 'Artist’s illustration of the binary system', 'NASA/CXC/M. Weiss', 'https://chandra.si.edu/photo/2011/cygx1/'),
    'Cygnus X-1': ('https://chandra.si.edu/photo/2011/cygx1/cygx1_ill.jpg', 'Artist’s illustration of the binary system', 'NASA/CXC/M. Weiss', 'https://chandra.si.edu/photo/2011/cygx1/'),
}
PALETTE = {'Rare':'#328BFF','Epic':'#B15CFF','Mythic':'#FF4141','Cosmic':'#FFD700'}

# Curated introductory theory, NOT measured properties of individual objects.
TOPICS = {
 'black hole': {
 'Physics': ('Gravitation and spacetime', 'An event horizon is a causal boundary. General relativity describes the geometry of spacetime outside it. A rotating black hole requires a Kerr model rather than a Schwarzschild model.'),
 'Chemistry': ('Composition of surrounding matter', 'The chemical composition of accreting gas can be studied through its spectrum. Ionization, atomic transitions and plasma conditions affect absorption and emission lines. The black hole itself has no ordinary observable chemical composition.'),
 'Mathematics': ('Schwarzschild radius', 'For a nonrotating, uncharged black hole, rₛ = 2GM/c². G is the gravitational constant, M is mass, and c is the speed of light. This idealized relation is not a measurement of the rotating Cygnus X-1 black hole.'),
 'Astrophysics': ('Accretion and compact-object formation', 'Matter outside the horizon can release gravitational binding energy through an accretion flow. Massive stars can form black holes through core collapse; the specific evolutionary history requires observational evidence and modelling.'),
 'Optics & spectroscopy': ('X-ray spectra', 'Thermal emission and inverse Compton scattering can shape the spectrum of an accreting black hole. Spectral modelling can constrain the physical state of the emitting material.'),
 },
 'supergiant': {
 'Physics': ('Radiation and stellar structure', 'Pressure gradients oppose gravity in hydrostatic models. Radiation can transfer momentum to material in a luminous star and help drive an outflow.'),
 'Chemistry': ('Stellar atmospheres', 'Atomic and ionic absorption and emission lines can constrain abundances and ionization. Abundance estimates require atmospheric models; a spectral class alone does not determine the chemical composition.'),
 'Mathematics': ('Wien’s displacement law', 'For an ideal blackbody, λₘₐₓ = b/T, with b ≈ 2.898 × 10⁻³ m K. This applies to spectral radiance per unit wavelength and is an approximation for a stellar spectrum.'),
 'Astrophysics': ('Massive-star evolution', 'Massive stars evolve through successive nuclear burning stages. Binary interactions, winds, metallicity and initial mass affect the evolution. The particular history of HD 226868 requires system-specific evidence.'),
 'Optics & spectroscopy': ('Stellar spectral lines', 'Line strengths, shapes and ratios can constrain temperature, ionization, surface gravity and wind properties. A hot star’s spectrum is not exactly a blackbody.'),
 }
}


# Display-only literature supplements. These are not database measurements.
# Retain publication year and scope; never silently replace stored values.
PAPER_2021 = ('Miller-Jones et al. (2021)', 'https://doi.org/10.1126/science.abb3363')
PAPER_2009 = ('Caballero-Nieves et al. (2009)', 'https://doi.org/10.1088/0004-637X/701/2/1895')
PAPER_2011 = ('Orosz et al. (2011)', 'https://doi.org/10.1088/0004-637X/742/2/84')
PAPER_2026 = ('Nature Astronomy (2026)', 'https://doi.org/10.1038/s41550-026-02828-3')

FACTS = {
    'Cygnus X-1 black hole': [
        ('Mass', '21.2 ± 2.2 M☉', PAPER_2021),
        ('System distance', '2.22 (+0.18 / −0.17) kpc', PAPER_2021),
        ('Binary period', '≈ 5.6 days', PAPER_2026),
        ('Companion', 'HD 226868 · O-type supergiant', PAPER_2009),
        ('Accretion', 'Wind-fed X-ray binary', PAPER_2026),
    ],
    'HD 226868': [
        ('Spectral type', 'O9.7 Iab', PAPER_2009),
        ('Mass', '40.6 (+7.7 / −7.1) M☉', PAPER_2021),
        ('Effective temperature', '30,000 ± 2,500 K', PAPER_2011),
        ('System distance', '2.22 (+0.18 / −0.17) kpc', PAPER_2021),
        ('Binary period', '≈ 5.6 days', PAPER_2026),
        ('Companion', 'Stellar-mass black hole', PAPER_2009),
    ],
    'Cygnus X-1': [
        ('Black hole mass', '21.2 ± 2.2 M☉', PAPER_2021),
        ('Donor mass', '40.6 (+7.7 / −7.1) M☉', PAPER_2021),
        ('System distance', '2.22 (+0.18 / −0.17) kpc', PAPER_2021),
        ('Binary period', '≈ 5.6 days', PAPER_2026),
    ],
}

OVERVIEWS = {
    'Cygnus X-1 black hole': [
        ('Identity and environment', 'This object is the compact component of Cygnus X-1, not the entire binary. The massive optical star is a separate entity. The surrounding gas and any jets are outside the event horizon.'),
        ('How astronomers infer its mass', 'Radio astrometry constrains the distance and orbital motion. Combined with optical observations and a binary model, these data constrain the component masses. The 2021 value is a model-dependent estimate with reported uncertainty, not a direct weighing of the black hole.'),
        ('Why the system shines', 'Gas supplied by the stellar wind can enter an accretion flow. Dissipation transfers gravitational energy to the gas; photons produced outside the horizon can escape. Hot electrons can scatter lower-energy photons into the X-ray band.'),
        ('What remains uncertain', 'The mass, spin and geometry inferred for a black hole depend on observations and modelling assumptions. A nonrotating Schwarzschild radius calculated from the reported mass is a theoretical comparison, not a direct horizon measurement.'),
    ],
    'HD 226868': [
        ('Identity and environment', 'HD 226868 is the luminous massive stellar component of Cygnus X-1. The O9.7 Iab spectral designation characterizes the optical spectrum and luminosity class. It is not a classification of the compact companion.'),
        ('How astronomers study it', 'Ultraviolet and optical spectra are compared with model atmospheres to estimate effective temperature and surface gravity. Binary modelling uses orbital observations to constrain the masses. Different model assumptions can lead to different parameter estimates.'),
        ('Stellar wind and binary interaction', 'A hot luminous star can transfer radiation momentum to its atmosphere and drive a wind. Some gas can be captured by the compact companion, helping power the X-ray source. The wind may also alter observed spectra through absorption.'),
        ('Chemical and evolutionary context', 'Spectral lines encode ionization and elemental abundances, but quantitative abundance estimates require atmosphere models. Nuclear burning, wind mass loss and binary interactions influence massive-star evolution; the specific future of this system requires evolutionary modelling.'),
    ],
    'Cygnus X-1': [
        ('System identity', 'A high-mass X-ray binary consists of a massive donor star and a compact accretor. Here the star and the black hole have separate catalogue records.'),
        ('Observational methods', 'Radio astrometry, optical spectra and X-ray observations probe different aspects of the system, from distance and motion to the accretion flow.'),
    ],
}


def literature_facts(entity):
    return FACTS.get(entity['canonical_name'], [])


def literature_table(entity):
    facts = literature_facts(entity)
    if not facts:
        return ''
    rows = ''.join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td><td><a href="{e(src[1])}" target="_blank" rel="noopener noreferrer">{e(src[0])}</a></td></tr>' for k,v,src in facts)
    return '<section class="literature"><h2>Published physical properties</h2><p class="muted">Selected literature estimates, not yet imported into the local measurement database. Values refer to the indicated component or whole system; studies may use different models.</p><table class="fact-table"><thead><tr><th>Quantity</th><th>Reported value</th><th>Source</th></tr></thead><tbody>'+rows+'</tbody></table><p class="muted">M☉ = solar mass; kpc = kiloparsec. Reported uncertainties are retained where supplied.</p></section>'


def overview_text(entity):
    entries = OVERVIEWS.get(entity['canonical_name'], [])
    return ''.join(f'<section class="reading"><h3>{e(title)}</h3><p>{e(text)}</p></section>' for title,text in entries)


def e(value):
    return escape(str(value), quote=True)


def safe_url(value):
    if not isinstance(value, str):
        return None
    try:
        parsed = urlsplit(value)
        return value if parsed.scheme in {'http','https'} and parsed.netloc else None
    except ValueError:
        return None


def label(key):
    return str(key).replace('_',' ').replace('ra deg','RA (degrees)').replace('dec deg','Dec (degrees)').title()


def render_value(value):
    if value is None:
        return '<span class="muted">Unknown / not recorded</span>'
    if isinstance(value, bool):
        return 'Yes' if value else 'No'
    if isinstance(value, dict):
        return '<dl>' + ''.join(f'<dt>{e(label(k))}</dt><dd>{render_value(v)}</dd>' for k,v in value.items()) + '</dl>'
    if isinstance(value, (list, tuple)):
        return '<ol>' + ''.join(f'<li>{render_value(v)}</li>' for v in value) + '</ol>' if value else '<p class="muted">No records available.</p>'
    url = safe_url(value)
    if url:
        return f'<a href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(url)}</a>'
    return e(value)


def artwork(entity):
    art = ARTWORK.get(entity['canonical_name'])
    if not art:
        return '<div class="art placeholder">✧<small>No verified artwork registered</small></div>'
    url, kind, credit, source = art
    return (f'<figure><div class="art"><img src="{e(url)}" alt="{e(kind)}" loading="lazy" referrerpolicy="no-referrer">'
            '<span class="image-fallback" hidden>Artwork unavailable offline</span></div>'
            f'<figcaption>{e(kind)} · <a href="{e(source)}" target="_blank" rel="noopener noreferrer">{e(credit)}</a></figcaption></figure>')


def basic(card):
    entity = card['entity']
    ctx = card['scientific_profile']
    rows = [('Type', entity['object_type']), ('Entity', entity.get('entity_kind') or 'Unknown')]
    for key, value, source in literature_facts(entity):
        rows.append((key, value))
    if not literature_facts(entity):
        if entity.get('ra_deg') is not None and entity.get('dec_deg') is not None:
            rows.append(('RA / Dec', f"{entity['ra_deg']:.4f}° / {entity['dec_deg']:.4f}°"))
        for claim in ctx.get('classification_claims', []):
            if claim.get('scientific_status') == 'supported' and not claim.get('review_required'):
                value = claim.get('classification_name')
                if value and value != entity['object_type']:
                    rows.append(('Classification', value))
        for rel in ctx.get('relationships', []):
            if rel.get('scientific_status') == 'supported' and rel.get('connected_object_name'):
                rows.append((str(rel.get('relationship_name', 'Related')).replace('_',' ').title(), rel['connected_object_name']))
    rows.append(('Discovered (UTC)', card['discovered_at'][:10]))
    facts = ''.join(f'<dt>{e(key)}</dt><dd>{e(value)}</dd>' for key,value in rows)
    note = '<p class="card-source">Literature estimates · sources in book</p>' if literature_facts(entity) else ''
    return (f'<span class="serial">#{e(card["card_id"])}</span><h2>{e(entity["canonical_name"])}</h2>'
            f'<dl class="quick-facts">{facts}</dl>{note}')


def banner(card):
    return f'<div class="banner">✦ {e(card["rarity"].upper())} ✦</div>'


def details(title, value, opened=False):
    return f'<details {"open" if opened else ""}><summary>{e(title)}</summary>{render_value(value)}</details>'


def graph(kind):
    if kind == 'black hole':
        # Hypothetical mass, solar units. Schwarzschild radius in km.
        title, model, lo, hi, start, unit = 'Schwarzschild radius vs. mass', 'schwarzschild', 1, 50, 20, 'M☉'
        note = 'Idealized nonrotating, uncharged black hole. Mass is a hypothetical input, not a stored measurement.'
    elif kind == 'supergiant':
        title, model, lo, hi, start, unit = 'Blackbody peak wavelength vs. temperature', 'wien', 5000, 50000, 30000, 'K'
        note = 'Ideal blackbody model. Temperature is a hypothetical input, not a measured value for this star.'
    else:
        return '<p>No object-specific graph has been registered. Observational graphs require appropriate data and provenance.</p>'
    return f'''<div class="model" data-model="{model}"><h3>{e(title)}</h3><p class="muted">{e(note)}</p>
    <svg viewBox="0 0 360 224" role="img" aria-label="{e(title)}"><g class="plot"></g></svg>
    <label>Model input: <output class="input-value"></output> {e(unit)}<input type="range" min="{lo}" max="{hi}" value="{start}" step="{1 if model=='schwarzschild' else 500}"></label>
    <p class="model-result" aria-live="polite"></p></div>'''


def advanced(card):
    kind = card['entity']['object_type'].lower()
    model_kind = next((k for k in TOPICS if k in kind), '')
    topics = TOPICS.get(model_kind, {})
    names = ['Physics','Chemistry','Mathematics','Astrophysics','Optics & spectroscopy','Graphs & simulations','Research library']
    nav = ''.join(f'<button type="button" class="topic-button" data-topic="{i}" aria-pressed="{str(i==0).lower()}">{e(n)}</button>' for i,n in enumerate(names))
    panels = []
    for i,name in enumerate(names):
        if name == 'Graphs & simulations':
            content = graph(model_kind)
        elif name == 'Research library':
            context = card['scientific_profile']
            sources = []
            seen = set()
            for section in ('classification_claims','relationships'):
                for record in context.get(section, []):
                    for item in record.get('evidence', []):
                        key = (item.get('source_name'), item.get('source_url'), item.get('bibcode'))
                        if key not in seen:
                            seen.add(key)
                            sources.append(dict(zip(('source_name','source_url','bibcode'),key)))
            content = '<p>References attached to stored classification and relationship evidence. Full-paper retrieval is not yet connected.</p>' + render_value(sources)
        elif name in topics:
            title, text = topics[name]
            content = f'<p class="eyebrow">GENERAL THEORY · NOT OBJECT-SPECIFIC MEASUREMENTS</p><h3>{e(title)}</h3><p>{e(text)}</p>'
        else:
            content = '<p class="muted">An object-specific lesson has not yet been registered for this discipline.</p>'
        panels.append(f'<section class="topic-panel" data-panel="{i}" {"hidden" if i else ""}><h2>{e(name)}</h2>{content}</section>')
    return f'<nav class="topic-nav" aria-label="Scientific disciplines">{nav}</nav>{"".join(panels)}'


def card_html(card):
    entity = card['entity']
    ctx = card['scientific_profile']
    color = PALETTE[card['rarity']]
    sections = ''.join(details(title,ctx.get(key,[]), opened=(key=='classification_claims')) for title,key in (
        ('Astronomical identity','entity'),('Classification & evidence','classification_claims'),('Physical measurements','measurements'),('Preferred measurements','preferred_measurements'),('Catalogue identifiers','identifiers'),('Relationships & evidence','relationships')))
    return f'''<article class="card-unit" style="--rarity:{color}">
      <div class="card"><div class="card-rotator">
        <section class="face front">{banner(card)}{artwork(entity)}<span class="serial">#{e(card['card_id'])}</span><h2>{e(entity['canonical_name'])}</h2><p>{e(entity['object_type'])}</p></section>
        <section class="face reverse" inert>{banner(card)}{basic(card)}</section>
      </div></div>
      <button class="open-book action" type="button">Flip card &amp; open encyclopaedia ↻</button>
      <dialog class="book-dialog" aria-label="Encyclopaedia of {e(entity['canonical_name'])}">
        <div class="book-toolbar"><span>COSMIC DISCOVERY / ENCYCLOPAEDIA</span><button class="close-book" type="button" autofocus>Close ×</button></div>
        <div class="spread">
          <aside class="page left-page"><div class="mini-card">{banner(card)}{basic(card)}</div>
            <h2>Field notes</h2><p>Study the object in the right-hand page, or open the advanced scientific chapters below.</p>
            <p class="muted">The fact sheet distinguishes selected literature estimates from local database records.</p>
            <div class="left-bottom"><button type="button" class="learn-more">Learn more →</button><button type="button" class="overview-button" hidden>← Return to encyclopaedia</button><span class="page-number">01</span></div>
          </aside>
          <div class="page right-page"><section class="overview"><p class="eyebrow">SCIENTIFIC ENCYCLOPAEDIA</p><h1>{e(entity['canonical_name'])}</h1>{overview_text(entity)}{literature_table(entity)}<h2 class="record-heading">Scientific database records</h2>{sections}</section>
            <section class="advanced" hidden><p class="eyebrow">ADVANCED SCIENTIFIC EXPLORATION</p>{advanced(card)}</section><span class="page-number">02</span></div>
        </div>
      </dialog>
    </article>'''


CSS = r'''
*{box-sizing:border-box} [hidden]{display:none!important} body{margin:0;background:radial-gradient(ellipse at 50% 0,#22304e,#080b15 65%);color:#e9edf8;font-family:system-ui,sans-serif;min-height:100vh;padding:36px 20px} header{text-align:center;margin:8px 0 45px} header h1{font-size:clamp(25px,5vw,45px);color:#f5db91;letter-spacing:.15em;margin-bottom:8px} header p{color:#b4bfd6} .album{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),330px));gap:38px;justify-content:center;max-width:1450px;margin:auto} button{cursor:pointer;font:inherit} button:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid #5b86b7;outline-offset:3px}.card{perspective:1200px}.card-rotator{height:470px;position:relative;transform-style:preserve-3d;transition:transform .65s ease}.card-unit.flipped .card-rotator{transform:rotateY(180deg)}.face,.mini-card{border:4px solid var(--rarity);background:linear-gradient(150deg,color-mix(in srgb,var(--rarity) 18%,#080c18),#080c18 65%);color:#edf0fa;border-radius:20px;box-shadow:0 0 12px var(--rarity),0 0 25px color-mix(in srgb,var(--rarity) 48%,transparent);padding:16px}.face{position:absolute;inset:0;backface-visibility:hidden;overflow:auto}.reverse{transform:rotateY(180deg)}.banner{background:var(--rarity);color:#080b14;text-align:center;padding:11px 6px;font-weight:900;letter-spacing:.14em;border-radius:8px;margin-bottom:15px}.face h2,.mini-card h2{color:var(--rarity);font-size:22px;line-height:1.15;overflow-wrap:anywhere;margin:10px 0}.face p,.mini-card p{margin:8px 0}.face hr,.mini-card hr{border:0;border-top:1px solid var(--rarity);margin:14px 0}.face small,.mini-card small{color:#b4bfd6}.serial{color:var(--rarity);font-size:12px;letter-spacing:.12em}figure{margin:0 0 10px}.art{height:222px;border-radius:10px;background:#0b1120;overflow:hidden;position:relative;display:grid;place-items:center}.art img{width:100%;height:100%;object-fit:contain;display:block}.placeholder{font-size:40px;color:#8794b5;text-align:center}.placeholder small,.image-fallback{font-size:12px;color:#b4bfd6}.placeholder small{display:block}figcaption{font-size:11px;color:#c1cbe0;margin-top:6px;line-height:1.35}figcaption a{color:inherit}.action{display:block;margin:20px auto 0;border:2px solid var(--rarity);background:transparent;color:var(--rarity);padding:12px 18px;border-radius:9px;font-weight:700}.action:hover{background:var(--rarity);color:#080b14}.book-dialog{width:min(1120px,96vw);max-width:96vw;max-height:94vh;padding:12px;background:#332619;color:#f5e6c6;border:1px solid #a68b57;border-radius:16px;box-shadow:0 20px 70px #000b}.book-dialog[open]{animation:book-open .45s ease both}.book-dialog::backdrop{background:#02040bdc;backdrop-filter:blur(5px)}@keyframes book-open{from{opacity:0;transform:scale(.94) rotateX(-8deg)}to{opacity:1;transform:none}}.book-toolbar{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:3px 4px 12px;font-size:12px;letter-spacing:.12em}.close-book{background:transparent;color:#ffe9b6;border:1px solid #bba06b;padding:7px 12px;border-radius:7px}.spread{display:grid;grid-template-columns:minmax(0, .85fr) minmax(0,1.15fr);gap:3px;background:#665037;border-radius:10px;overflow:hidden}.page{min-height:640px;max-height:calc(94vh - 74px);overflow:auto;padding:28px;position:relative;background:#f4e7ca;color:#362b21;font-family:Georgia,serif;line-height:1.55}.left-page{display:flex;flex-direction:column;background:linear-gradient(90deg,#f3e7cc 90%,#d1ba8c)}.right-page{background:linear-gradient(90deg,#d9c39c,#fff1d7 6%,#f8ebd1);display:flex;flex-direction:column}.mini-card{width:min(220px,100%);font-family:system-ui,sans-serif;padding:12px;margin:0 0 22px;box-shadow:0 0 8px var(--rarity),0 6px 14px #352a2066}.mini-card h2{font-size:18px}.mini-card p{font-size:13px}.mini-card .banner{font-size:12px;padding:7px}.page h1,.page h2,.page h3{line-height:1.2;color:#583c24}.page h1{font-size:28px;margin:8px 0 22px}.page h2{font-size:23px;margin:10px 0}.page .mini-card h2{color:var(--rarity)}.page p{margin:8px 0 14px}.eyebrow{font-family:system-ui,sans-serif;letter-spacing:.12em;font-size:10px;font-weight:800;color:#785b3a}.muted{color:#796c5c;font-style:italic}.left-bottom{margin-top:auto;padding-top:24px}.learn-more,.overview-button{background:#654529;color:#fff4d8;border:1px solid #7d5a35;border-radius:7px;padding:12px 16px;font-weight:700;width:100%;font-family:system-ui,sans-serif}.page-number{display:block;text-align:center;color:#8e795d;font-size:12px;margin-top:20px}.right-page>.page-number{margin-top:auto;padding-top:12px}details{border-bottom:1px solid #ccb48c;padding:10px 0}summary{cursor:pointer;font-weight:bold;color:#654529}dl{margin:10px 0}dt{font-weight:bold;font-size:12px;color:#715536}dd{margin:2px 0 9px;overflow-wrap:anywhere}ol{padding-left:22px}li{margin:10px 0}.page a{color:#254e7c;overflow-wrap:anywhere}.topic-nav{display:flex;flex-wrap:wrap;gap:6px;margin:14px 0 20px}.topic-button{border:1px solid #b99c6b;background:#ffefd0;color:#583c24;padding:7px 10px;border-radius:5px;font:600 12px system-ui}.topic-button[aria-pressed=true]{background:#654529;color:#fff4d8}.model svg{width:100%;height:auto;background:#fff8e9;border:1px solid #d5bd93;border-radius:6px}.model label{display:block;margin-top:10px}.model input{display:block;width:100%;accent-color:#654529}.model-result{font-weight:bold}.model svg text{font-family:system-ui,sans-serif;font-size:10px;fill:#654529}.empty{text-align:center;color:#b4bfd6}@media(max-width:700px){body{padding:18px 12px}.spread{grid-template-columns:1fr}.page{min-height:0;max-height:none;padding:20px}.left-page{background:#f3e7cc}.right-page{background:#f8ebd1}.book-toolbar{letter-spacing:0}.mini-card{max-width:190px}.book-dialog{max-height:94vh;overflow:auto}.art{height:220px}}@media(prefers-reduced-motion:reduce){.card-rotator{transition:none}.book-dialog[open]{animation:none}}
/* Version 2: near full-screen book, smaller textbook typography. */
.book-dialog{width:min(1900px,98vw);max-width:98vw;height:96vh;max-height:96vh;padding:9px;overflow:hidden}
.book-toolbar{height:36px;padding:0 6px 6px}
.spread{height:calc(100% - 36px);grid-template-columns:minmax(0,.84fr) minmax(0,1.16fr)}
.page{height:100%;min-height:0;max-height:none;padding:clamp(16px,2.1vw,36px);font-size:14px;line-height:1.55}
.page h1{font-size:25px;margin:6px 0 16px}.page h2{font-size:19px;margin:14px 0 9px}.page h3{font-size:16px;margin:15px 0 5px}
.page p{margin:5px 0 11px}.page dt{font-size:11px}.page dd{font-size:13px}.page details{padding:7px 0}.page .topic-button{font-size:11px}
.mini-card{width:min(300px,100%);margin:0 0 12px;padding:12px}.page .mini-card h2{font-size:17px;margin:5px 0 9px}.mini-card .banner{margin-bottom:8px}
.quick-facts{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.2fr);gap:0;margin:6px 0 0;font:12px/1.35 system-ui,sans-serif}
.quick-facts dt,.quick-facts dd,.page .quick-facts dt,.page .quick-facts dd{padding:5px 2px;margin:0;border-bottom:1px solid #ffffff20;font-size:12px;overflow-wrap:anywhere}
.quick-facts dt,.page .quick-facts dt{color:#b4bfd6;font-weight:600}.quick-facts dd{color:#f3f5ff}.card-source,.page .mini-card .card-source{color:#c3cee2;font-size:10px;margin:7px 0 0;line-height:1.4}
.reverse h2{font-size:19px;margin:6px 0 12px}.reverse .banner{margin-bottom:10px}.left-bottom{padding-top:12px}.page-number{margin-top:8px}
.fact-table{width:100%;border-collapse:collapse;font-size:12px;line-height:1.45;table-layout:fixed;margin:9px 0}.fact-table th,.fact-table td{text-align:left;vertical-align:top;padding:7px 5px;border-bottom:1px solid #d2bc94;overflow-wrap:anywhere}.fact-table thead th{color:#583c24;background:#e8d5af}.fact-table th:first-child{width:32%}.reading p{max-width:90ch}.record-heading{border-top:1px solid #bca27b;padding-top:12px}
@media(max-width:700px){.book-dialog{height:96vh;overflow:auto}.spread{height:auto;grid-template-columns:1fr}.page{height:auto;padding:16px;font-size:14px}.mini-card{max-width:300px}.page h1{font-size:22px}}

'''

JS = r'''
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
document.querySelectorAll('.card-unit').forEach(unit=>{
 const dialog=unit.querySelector('dialog'), open=unit.querySelector('.open-book'), front=unit.querySelector('.front'), reverse=unit.querySelector('.reverse');
 const overview=dialog.querySelector('.overview'), advanced=dialog.querySelector('.advanced'), learn=dialog.querySelector('.learn-more'), back=dialog.querySelector('.overview-button');
 function mode(deep){overview.hidden=deep;advanced.hidden=!deep;learn.hidden=deep;back.hidden=!deep;dialog.querySelector('.right-page').scrollTop=0;}
 open.addEventListener('click',()=>{if(open.disabled)return;open.disabled=true;unit.classList.add('flipped');front.inert=true;reverse.inert=false;setTimeout(()=>{if(!dialog.open){mode(false);dialog.showModal();}},reduced?0:600);});
 dialog.querySelector('.close-book').addEventListener('click',()=>dialog.close());
 dialog.addEventListener('close',()=>{unit.classList.remove('flipped');front.inert=false;reverse.inert=true;open.disabled=false;open.focus();});
 learn.addEventListener('click',()=>{mode(true);advanced.querySelector('.topic-button').focus();});back.addEventListener('click',()=>{mode(false);learn.focus();});
 const buttons=dialog.querySelectorAll('.topic-button'), panels=dialog.querySelectorAll('.topic-panel');
 buttons.forEach(b=>b.addEventListener('click',()=>{buttons.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));panels.forEach(p=>p.hidden=p.dataset.panel!==b.dataset.topic);}));
});
document.querySelectorAll('.art img').forEach(img=>{const fail=()=>{img.hidden=true;img.nextElementSibling.hidden=false;};img.addEventListener('error',fail);if(img.complete&&!img.naturalWidth)fail();});
const NS='http://www.w3.org/2000/svg';
function svg(tag,attrs,text){const el=document.createElementNS(NS,tag);Object.entries(attrs).forEach(([k,v])=>el.setAttribute(k,v));if(text!==undefined)el.textContent=text;return el;}
document.querySelectorAll('.model').forEach(box=>{
 const input=box.querySelector('input'), plot=box.querySelector('.plot'), out=box.querySelector('.model-result'), isBH=box.dataset.model==='schwarzschild';
 const xmin=+input.min,xmax=+input.max, f=x=>isBH?2.95334*x:2.897771955e6/x, ymax=isBH?150:600;
 const X=x=>50+(x-xmin)/(xmax-xmin)*290,Y=y=>188-y/ymax*158;
 function draw(){const x=+input.value,y=f(x);box.querySelector('.input-value').textContent=x.toLocaleString();out.textContent=(isBH?'Model radius: ':'Model peak wavelength: ')+y.toFixed(2)+(isBH?' km':' nm');plot.replaceChildren();
  for(let i=0;i<=3;i++){let tick=ymax*i/3;plot.append(svg('line',{x1:50,x2:340,y1:Y(tick),y2:Y(tick),stroke:'#ddcaaa'}),svg('text',{x:45,y:Y(tick)+3,'text-anchor':'end'},tick.toFixed(0)));}
  for(let i=0;i<=3;i++){let tick=xmin+(xmax-xmin)*i/3;plot.append(svg('text',{x:X(tick),y:203,'text-anchor':'middle'},Math.round(tick).toString()));}
  plot.append(svg('path',{d:'M50 30 V188 H340',fill:'none',stroke:'#654529','stroke-width':1.4}),svg('text',{x:50,y:18},isBH?'Radius (km)':'Peak wavelength (nm)'),svg('text',{x:195,y:220,'text-anchor':'middle'},isBH?'Hypothetical mass (solar masses)':'Hypothetical temperature (K)'));
  const path=Array.from({length:101},(_,i)=>{let t=xmin+(xmax-xmin)*i/100;return (i?'L':'M')+X(t).toFixed(2)+' '+Y(f(t)).toFixed(2);}).join(' ');
  plot.append(svg('path',{d:path,stroke:'#8e3f36','stroke-width':2.5,fill:'none'}),svg('circle',{cx:X(x),cy:Y(y),r:5,fill:'#b04435',stroke:'#fff8e9','stroke-width':1.5}));
 }
 input.addEventListener('input',draw);draw();
});
'''


def render_album(cards):
    cards = list(cards)
    content = ''.join(card_html(card) for card in cards) or '<p class="empty">No discoveries recorded yet.</p>'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Cosmic Discovery — Encyclopaedia Album</title><style>{CSS}</style></head><body><header><h1>COSMIC DISCOVERY</h1><p>YOUR ASTRONOMICAL COLLECTION · {len(cards)} discoveries</p></header><main class="album">{content}</main><script>{JS}</script></body></html>'''


def main():
    from src.cosmic_discovery.card_generator import build_card_album
    output = Path('results/encyclopedia_album_v2/index.html')
    output.parent.mkdir(parents=True, exist_ok=True)
    cards = build_card_album()
    output.write_text(render_album(cards), encoding='utf-8')
    print(f'COSMIC DISCOVERY ENCYCLOPAEDIA V2 GENERATED\nCards: {len(cards)}\nAlbum: {output.resolve()}')


if __name__ == '__main__':
    main()
