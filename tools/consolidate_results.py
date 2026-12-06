"""Combine recorded observations without promoting unavailable external work."""
from pathlib import Path
from datetime import datetime, timezone
import json
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
def read(name, default):
    p = ROOT / name
    return json.loads(p.read_text()) if p.exists() else default

static = read('docs/testing/static-final.json', {})
browser = read('docs/testing/browser-final.json', {})
initial = read('docs/testing/browser-initial.json', {})
package = read('docs/testing/package-verification.json', {})
hosted = read('docs/testing/hosted-results.json', {})
release = read('docs/release.json', {})
si = {x['id']: x for x in static.get('results', [])}
bi = {x['id']: x for x in browser.get('tests', [])}
ii = {x['id']: x for x in initial.get('tests', [])}

def normalize_status(value):
    value = str(value or 'NOT RUN').upper().replace('_', ' ')
    return {'PASSED':'PASS','FAILED':'FAIL','NOTRUN':'NOT RUN','SKIPPED':'NOT RUN'}.get(value,value)

def hosted_group(test_id):
    """Use only observed checks explicitly mapped to a hosted requirement."""
    checks = hosted.get('checks', []) if isinstance(hosted, dict) else []
    members = []
    for check in checks:
        if not isinstance(check, dict): continue
        mapped = check.get('maps_to', check.get('test_ids', []))
        if isinstance(mapped, str): mapped = [mapped]
        if test_id in mapped: members.append(check)
    url = str(hosted.get('public_url') or '')
    parsed = urlparse(url)
    qualified = (parsed.scheme == 'https' and bool(parsed.hostname) and not parsed.username
                 and not parsed.password and bool(hosted.get('checked_at')))
    refs = ['docs/testing/hosted-results.json: '+', '.join(str(c.get('id','unnamed')) for c in members)] if members else []
    if not members:
        return 'BLOCKED', 'No observed public-host checks mapped to '+test_id+' have been supplied.', refs
    observations = '; '.join(str(c.get('id','unnamed'))+': '+str(c.get('observed') or 'No observation recorded') for c in members)
    statuses = [normalize_status(c.get('status')) for c in members]
    if 'FAIL' in statuses:
        return 'FAIL', observations, refs
    if not qualified:
        return 'BLOCKED', 'A valid HTTPS URL and checked_at timestamp are required. '+observations, refs
    if normalize_status(hosted.get('status')) not in ('PASS','PARTIAL'):
        return 'BLOCKED', 'The overall hosted record is not qualified as PASS or PARTIAL. '+observations, refs
    if not all(s == 'PASS' and str(c.get('observed') or '').strip() for s,c in zip(statuses,members)):
        return 'BLOCKED', observations, refs
    return 'PASS', 'Observed at '+str(hosted['checked_at'])+' on '+url+'. '+observations, refs

hosting_status, hosting_observed, hosting_refs = hosted_group('T16')
experience_status, experience_observed, experience_refs = hosted_group('T17')
hosted_404_status, hosted_404_observed, hosted_404_refs = hosted_group('R02')
hosting_note = ('Public-host HTTPS/assets checks are separately recorded as PASS.' if hosting_status == 'PASS'
                else 'Public-host HTTPS verification is separately '+hosting_status+'.')

def passed(ids, source):
    return all(source.get(k, {}).get('status') == 'PASS' for k in ids)

tests=[]
def add(ident, name, ac, observed, s=(), b=(), old=(), status=None, evidence=()):
    if status is None:
        status = 'PASS' if passed(s, si) and passed(b, bi) and passed(old, ii) else 'FAIL'
    refs = list(evidence)
    if s: refs.append('docs/testing/static-final.json: '+', '.join(s))
    if b: refs.append('docs/testing/browser-final.json: '+', '.join(b))
    if old: refs.append('docs/testing/browser-initial.json: '+', '.join(old))
    tests.append(dict(id=ident,name=name,status=status,acceptance_criteria=list(ac),method='Observed browser actions plus bounded source checks; exact scope stated below',observed=observed,evidence=refs))

add('T01','Navigation and required sections',['AC-01','AC-02'],'All six header anchors were activated, each URL fragment matched its destination, all required sections exist and the home introduction identifies the supplied student.',s=['S08','S09'],b=['F12'])
add('T02','Three-language interface, section continuity and metadata',['AC-06','AC-07'],'RU, KK and EN render the exact supplied names and translated title/description. Initial switch retained #projects. Required form-error states were checked in all three languages. This is local coverage, not owner translation approval.',b=['F03','F04','F11','F17'],old=['B01','B02'])
add('T03','Translation parity and UTF-8',['AC-06'],'All 126 UI keys match and are nonempty in each language. Files decode as UTF-8; Kazakh characters render in the browser. AI linguistic review made ten wording corrections; owner review is still pending.',s=['S02','S04','S05','S06'],b=['F03'],evidence=['docs/content/translation-review.md'])
add('T04','Preference persistence and failure handling',['AC-08'],'Theme persisted on reload. Unsupported URL language fell back safely. A local fixture made the localStorage getter throw SecurityError before initialization; rendering, language and theme controls continued to work. Unsupported saved values are guarded in source; no live corrupt-storage seed is claimed.',b=['F09','F16','F19'],old=['B12'],evidence=['site/assets/app.js: readPreference/savePreference','tools/qa-harness.html','tools/serve.mjs'])
add('T05','Responsive CSS layouts',['AC-09'],'Browser iframes configured to 360, 768 and 1440 CSS pixels showed no horizontal document overflow; 360-pixel RU/KK/EN variants passed. Scrollbar space reduces document clientWidth by 15px in this desktop engine. This is viewport testing, not physical-phone certification.',b=['F01','F03','F04','F05','F06'])
add('T06','Keyboard, focus and mobile navigation',['AC-02','AC-10'],'The keyboard skip link focused main. Mobile selection closed the menu and focused about-title. Escape closed it and restored menu-button focus. Native controls have named semantics; this is a tested keyboard sample rather than exhaustive assistive-technology certification.',s=['S10','S17'],b=['F02','F20'],old=['B13'])
add('T07','Theme legibility, touch targets and motion declarations',['AC-10','AC-13'],'Six rendered text styles in both themes exceeded 4.5:1 contrast; minimum sampled ratio was 5.30:1. Language/menu/theme targets measured 44x44px at the narrow viewport, with 14px language labels. Reduced-motion declarations were checked in source; OS-level media emulation was not performed.',s=['S17'],b=['F01','F15','F16'])
add('T08','Factual content and provenance',['AC-03','AC-04','AC-05'],'Current name, KBTU IS studies, year, school, billiards, volunteering, plans and email match the user-supplied answers. School graduation is labeled a milestone, not an invented award. The site itself supplies the selected learning portfolio; no course completions or additional projects are fabricated.',s=['S15'],evidence=['docs/content/owner-supplied-facts.json','docs/content/content-inventory.md'])
add('T09','Reviewed link destinations and contact',['AC-05','AC-11'],'The active public contact and draft URI target only ezhekhanmargulan@gmail.com. Draft subject/body are URL-encoded; unprovided project/social URLs are not rendered as dummy links. External HTTPS destinations are scheme-checked in source.',s=['S14','S16'],b=['F18'])
add('T10','Privacy wording and storage scope',['AC-12'],'Source inspection found preference writes only for language/theme, with no persistent draft fields or analytics. The visible notice explains local draft handling and independent host logging/security cookies. Form reset cleared synthetic inputs.',s=['S11','S12'],b=['F19'],evidence=['site/assets/app.js','site/assets/content.js'])
add('T11','Local security and dependency review',['AC-12'],'Bounded scans found no declared remote runtime dependencies, obvious secret signatures or unsafe HTML/evaluation sinks. Literal markup in the draft created zero child elements. CSP blocks connections/form submission. These checks do not prove absence of all vulnerabilities. '+hosting_note,s=['S11','S12','S16'],b=['F18'])
add('T12','Payload, assets and buildless deployment files',['AC-15'],'Public files total '+str(static.get('public_payload_bytes','unknown'))+' uncompressed bytes, below the 250000-byte target. Local asset references resolve in source and JavaScript syntax checks pass. The website needs no build/runtime package install on the host.',s=['S01','S03','S07','S13'])
add('T13','Source packaging and reproducibility',['AC-15'],'Source archive extracted successfully and public-file hashes matched the working release; Git bundle verification and reconstruction are recorded separately.' if package.get('status')=='PASS' else 'Package verification has not yet been recorded.',status=package.get('status','NOT RUN'),evidence=['docs/testing/package-verification.json','README.md'])
add('T14','Disabled-script, missing-content and error-page fallback',['AC-14'],'A sandbox with scripts disabled displayed confirmed profile/contact and explanatory RU/KK/EN notices; the noninteractive form stayed disabled. Removing the content script left truthful default HTML. A nested missing URL rendered the custom three-language 404 and its home link recovered correctly.',b=['F07','F08','F13','F14'])
add('T15','Second browser engine',['AC-02','AC-06','AC-09'],'The available cloud Chromium engine was tested. A second engine and real mobile hardware were not available/executed; responsive iframe checks are not substitutes for a second engine.',status='BLOCKED')
add('T16','Public InfinityFree HTTPS and deployed assets',['AC-15','AC-16'],hosting_observed,status=hosting_status,evidence=hosting_refs+['docs/deployment.md'])
add('T17','Hosted languages, navigation and mobile checks',['AC-06','AC-16'],experience_observed,status=experience_status,evidence=experience_refs)
add('T18','Owner translation review and independent human test',['AC-04','AC-11'],'Owner supplied facts. Owner wording review: '+str(release.get('owner_translation_review','PENDING; no approval recorded'))+'. Independent-person testing: '+str(release.get('human_test','NOT RUN; no independent session recorded'))+'. These external actions are not satisfied by an AI or browser check.',status='BLOCKED',evidence=['docs/testing/human-test-sheet.md','docs/owner-review-ru.md','docs/release.json'])
add('T19','Agent review findings and correction verification',[],'The coordinating assistant verified the fallback/filter/readability findings and checked the implemented corrections. Final regression passed for truthful fallback, all categories, one metadata title, 404 recovery, 44px controls and mobile heading focus. Three accepted, one corrected and one rejected planning/design suggestion are documented.',b=['F01','F02','F07','F10','F11','F13','F14','F20'],evidence=['docs/testing/initial-review.md','docs/review-decisions.md','docs/evidence/exchange-07.json'])
launch_gate = ('Hosted HTTPS and experience checks are recorded as PASS.' if hosting_status == experience_status == 'PASS'
               else 'Hosted gates remain: T16 '+hosting_status+'; T17 '+experience_status+'.')
exchange_count = len(list((ROOT/'docs/evidence').glob('exchange-*.json')))
add('T20','Complete launch/submission gate',['AC-16'],'Source and documents are prepared. '+launch_gate+' The complete-assignment gate remains blocked by second-engine coverage, owner review, independent-person testing and unrecorded teacher checkpoints. '+str(exchange_count)+' authentic assistant-orchestrated AI exchanges are preserved; they are not historical student chat.',status='BLOCKED',evidence=['docs/release.json','docs/evidence/','docs/iterations.md'])
add('T21','Local input-validation errors',['AC-17'],'Required-field errors were observed in all three languages. Malformed email and a short message were rejected; focus moved to the first invalid field and no draft was shown. Length constraints are declared and checked in code; no remote form endpoint exists.',b=['F17'],old=['B05','B06'])
add('T22','Safe draft, actual copying and cleanup',['AC-18'],'A valid synthetic draft kept markup literal, generated no child elements, matched the actual clipboard text after Copy and was cleared on reset. Editing inputs invalidated the previous draft in the initial test. No message was sent.',b=['F18','F19'],old=['B09','B10'])
add('T23','Approved recipient and honest email-app action',['AC-19'],'The visible mailto URI contains the exact supplied public recipient and encoded draft. Recipient absence is guarded in source; the current configured-recipient path was tested. The compose link was inspected without sending email or claiming client launch/delivery.',b=['F18'],s=['S14'],evidence=['site/assets/app.js: approvedEmail/renderDraft'])

mapping={
'AC-01':['T01'],'AC-02':['T01','T06'],'AC-03':['T08'],'AC-04':['T08','T18'],
'AC-05':['T08','T09'],'AC-06':['T02','T03'],'AC-07':['T02'],'AC-08':['T04'],
'AC-09':['T05'],'AC-10':['T06','T07'],'AC-11':['T09'],'AC-12':['T10','T11'],
'AC-13':['T07'],'AC-14':['T14'],'AC-15':['T12','T13','T16'],'AC-16':['T16','T17','T20'],
'AC-17':['T21'],'AC-18':['T22'],'AC-19':['T23']}
idx={t['id']:t for t in tests}
trace=[]
for ac, ids in mapping.items():
    statuses=[idx[i]['status'] for i in ids]
    status='BLOCKED' if 'BLOCKED' in statuses else 'FAIL' if 'FAIL' in statuses else 'NOT RUN' if 'NOT RUN' in statuses else 'PASS'
    notes='Tested scope is stated in each local or hosted record; no owner, teacher or physical-device approval is implied.'
    if ac=='AC-15':notes=('Public HTTPS/assets and local portability evidence are recorded; see T12/T13/T16 scope.' if hosting_status=='PASS' else 'Actual InfinityFree deployment is required; portable local files are only partial evidence.')
    if ac=='AC-16':notes=('Hosted checks are recorded, but the complete submission gate still awaits external reviews and coverage.' if hosting_status==experience_status=='PASS' else 'Actual InfinityFree hosted checks remain incomplete; read T16/T17 and the remaining T20 gate.')
    if ac=='AC-04':notes='Facts supplied; final owner review and complete-release claims remain outstanding.'
    if ac=='AC-06':notes=('Local and hosted language observations are recorded; owner wording review is a separate external gate.' if experience_status=='PASS' else 'Local rendering/key parity and AI language review passed; owner review and hosted charset check remain external gates.')
    trace.append(dict(criterion=ac,tests=ids,status=status,notes=notes))

defects=[
dict(id='R01',summary='Stale default/no-script biography and contact',initial_status='FAIL',correction='Synchronized default HTML and trilingual fallback with supplied facts.',status='FIXED',evidence='B15 -> F07/F08; exchange-07'),
dict(id='R02',summary='Missing custom 404 route and fragile nested paths',initial_status='SOURCE FINDING',correction='Root-relative 404 assets/home links, Apache ErrorDocument and local server handler.',status='FIXED AND HOST-VERIFIED' if hosted_404_status=='PASS' else 'FIXED LOCALLY',evidence='F13/F14; '+('; '.join(hosted_404_refs) if hosted_404_status=='PASS' else 'hosted 404 behavior not yet verified')),
dict(id='R03',summary='Filter ignored secondary project categories',initial_status='FAIL',correction='Use categories membership with primary-category fallback.',status='FIXED',evidence='B03 -> F10'),
dict(id='R04',summary='Two competing title sources',initial_status='SOURCE FINDING',correction='Use localized metaTitle only.',status='FIXED',evidence='F11'),
dict(id='R05',summary='Small text/touch controls and glyph boxes',initial_status='OBSERVED',correction='14px labels, 16px prose, 44px mobile controls, remove decorative arrow glyphs.',status='FIXED',evidence='B14 and initial screenshot -> F01/F15 and final screenshots'),
dict(id='R06',summary='Mobile navigation focus needed verification',initial_status='REVIEW ITEM',correction='Explicit heading focus after selection and menu focus on Escape.',status='VERIFIED',evidence='F02/F20')]

hosted_checks = hosted.get('checks',[]) if isinstance(hosted,dict) else []
environment='Local Node static server via managed preview; Cloud Chrome/Chromium through Cua; one desktop engine with 360/768/1440 CSS-pixel iframe fixtures; Python/Node bounded source verification. '
environment+=('Hosted record: '+str(hosted.get('environment') or 'environment not supplied')+'; '+str(hosted.get('public_url') or 'URL not supplied')+'. ' if hosted_checks else 'No public-host execution record supplied. ')
environment+='No second browser engine or independent human test has been established.'
limitations=['Historical local-run limitation: '+str(x) for x in browser.get('limitations',[])]
limitations+=list(hosted.get('limitations',[])) if isinstance(hosted,dict) else []
output={'generated_at':datetime.now(timezone.utc).isoformat(),'environment':environment,
'raw_counts':{'static_pass':sum(x.get('status')=='PASS' for x in si.values()),'browser_final_pass':sum(x.get('status')=='PASS' for x in bi.values()),'hosted_pass':sum(isinstance(x,dict) and normalize_status(x.get('status'))=='PASS' for x in hosted_checks)},
'tests':tests,'traceability':trace,'defects':defects,'limitations':limitations}
(ROOT/'docs/testing/results.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
from collections import Counter
print(json.dumps({'tests':dict(Counter(x['status'] for x in tests)),'raw_counts':output['raw_counts'],'traceability':len(trace)},ensure_ascii=False))
