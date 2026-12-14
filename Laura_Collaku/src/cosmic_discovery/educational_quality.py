"""Offline curriculum and chapter screening. No claim of scientific verification."""
from __future__ import annotations
import re
from . import educational_engine_v3 as v3
from . import educational_measurements as measurements

APPLICATION_HEADING = 'Applying the science to this discovery'
AUTHOR_ADDENDUM = '''
In every theory-and-application chapter include a subsection titled ### Applying the science to this discovery. Make it a substantive physical application, not just a mention of the target name: connect an owned concept or equation to an actual observation, source-supported property, or conditional prediction for this discovery. Cite the target evidence near the connection. When the evidence does not justify a target-specific calculation, explain the connection conditionally, and use an explicitly illustrative example if appropriate. In quantitative chapters include ### Worked example with inputs, units, steps, result and physical interpretation; identify measured, adopted, inferred or illustrative inputs. Do not invent numbers to satisfy a heading. In qualitative chapters a concrete observational or physical example is enough. Preserve the chapter's owned concepts and do not repeat earlier derivations. The orientation and synthesis chapters may integrate these applications naturally without the named subsection.
'''


def screen_plan(plan):
    v3.validate_plan(plan)
    expected=['identity', *v3.PROFILES[plan['profile']], 'observations', 'synthesis']
    chapters={c['id']:c for c in plan['chapters']}
    positions={c['id']:i for i,c in enumerate(plan['chapters'])}
    if any(positions[a]>=positions[b] for a,b in zip(expected,expected[1:])):
        raise ValueError('Required curriculum modules out of educational order.')
    missing={}
    for key in expected:
        c=chapters[key]
        present={str(x).strip().casefold() for x in c['concepts']}
        absent=[x for x in v3.MODULES[key][1] if x.casefold() not in present]
        if absent: missing[key]=absent
    if missing: raise ValueError('Missing required curriculum concepts: '+repr(missing))
    for c in plan['chapters']:
        if not str(c.get('object_application','')).strip():
            raise ValueError('Missing object application objective: '+c['id'])
    return {'object':plan['object'],'profile':plan['profile'],
            'required_modules':expected,'chapter_count':len(chapters),
            'concept_count':sum(len(c['concepts']) for c in chapters.values()),
            'seed_curriculum_checks_passed':True,
            'classification_review_required':plan['profile']=='unknown',
            'scientifically_verified':False,
            'scope':'Seed curriculum checks only; completeness and classification require review.'}


def subsection(text, heading):
    match=re.search(r'^###\s+'+re.escape(heading)+r'\s*$',text,re.M|re.I)
    if not match: return ''
    body=text[match.end():]
    return re.split(r'^#{1,3}\s+',body,maxsplit=1,flags=re.M)[0].strip()


def equations(text):
    return {re.sub(r'\s+','',x) for x in re.findall(r'\\\[(.*?)\\\]',text,re.S) if len(re.sub(r'\s+','',x))>=15}


def screen_chapter(text,packet,review):
    c=packet['chapter']; identity=packet.get('identity',{})
    selection=identity.get('selection',identity)
    names=measurements.aliases({'selection':selection})
    # Match the actual prose, not headings or references alone.
    prose=re.sub(r'^#{1,6}\s+.*$','',text,flags=re.M)
    flags=list(review.get('editorial_flags',[]))
    target_mention=measurements.mentions(prose,names) if names else None
    if target_mention is False: flags.append('Target alias not detected in chapter prose; check object-specific relevance.')
    application=subsection(text,APPLICATION_HEADING)
    if c.get('role')=='theory_and_application':
        if not application:
            flags.append('Missing explicit object application subsection.')
        else:
            if names and not measurements.mentions(application,names):
                flags.append('Object application has no detected target alias; check connection.')
            if not re.search(r'\[(?:A0|P\d+)\]',application):
                flags.append('Object application has no archive or publication citation; check grounding.')
            # This is intentionally a weak lexical check, not a semantic judgement.
            terms=set(measurements.normalized(' '.join(c['concepts'])).split())-measurements.STOP
            words=set(measurements.normalized(application).split())
            if terms and not terms & words:
                flags.append('No owned-concept terms detected in object application; check relevance.')
        if equations(text) and not subsection(text,'Worked example'):
            flags.append('Displayed equations but no explicit worked example; check quantitative teaching.')
    previous={re.sub(r'\s+','',eq) for prev in packet.get('previous_chapters',[]) for eq in prev.get('equation_signatures',[]) if len(re.sub(r'\s+','',eq))>=15}
    repeated=equations(text)&previous
    if repeated: flags.append('Repeated displayed equation detected; check whether it is a useful extension rather than a duplicated derivation.')
    if not subsection(text,'Scientific uncertainties'):
        flags.append('Missing or empty scientific uncertainties subsection.')
    review=dict(review)
    review.update(editorial_flags=list(dict.fromkeys(flags)),
                  quality_screen={'target_alias_in_prose':target_mention,'object_application_section':bool(application),
                                  'repeated_equation_count':len(repeated),'method':'offline structural and lexical screening, not semantic or factual verification'},
                  scientifically_verified=False,educational_quality_verified=False,status='draft_review_required')
    return review
