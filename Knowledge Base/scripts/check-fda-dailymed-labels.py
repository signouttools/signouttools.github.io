"""Check FDA reference rows against current DailyMed SPL labels (NDA/BLA only).
Usage: python3 scripts/check-fda-dailymed-labels.py "Knowledge Base" CACHE_DIR
Automated first pass; manual decisions are recorded in curation/fda-label-check.json.
"""
import json, re, sys, time, hashlib, subprocess, urllib.parse, collections
import xml.etree.ElementTree as ET
from pathlib import Path

kb = Path(sys.argv[1]); out = Path(sys.argv[2]); (out / 'dm').mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(out))
rows = json.loads((kb / 'data/fda-references.json').read_text())
genes = {g['id']: g for g in json.loads((kb / 'data/gene-index.json').read_text())}
exec(open(Path(__file__).with_name('fda_label_terms.py')).read())  # defines SYN, NONGENE, terms(row, genes)
NS = {'h': 'urn:hl7-org:v3'}
SEC = {'indications and usage': '34067-9', 'boxed warning': '34066-1', 'dosage and administration': '34068-7', 'contraindications': '34070-3',
       'warnings and precautions': '43685-7', 'warnings': '34071-1', 'precautions': '42232-9', 'adverse reactions': '34084-4', 'use in specific populations': '43684-0',
       'clinical pharmacology': '34090-1', 'clinical studies': '34092-7', 'description': '34089-3', 'patient counseling information': '34076-0', 'drug interactions': '34073-7'}

def get(url, path):
    if not path.exists() or path.stat().st_size == 0:
        subprocess.run(['curl', '-sS', '--max-time', '60', url, '-o', str(path)]); time.sleep(0.25)
    return path

def slug(s): return re.sub(r'[^A-Za-z0-9]+', '_', s)[:80]

def search(name):
    url = 'https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json?pagesize=100&drug_name=' + urllib.parse.quote(name)
    p = get(url, out / 'dm' / ('search_' + slug(name) + '.json'))
    try: return json.loads(p.read_text()).get('data', [])
    except Exception: return []

def spl(setid):
    p = get(f'https://dailymed.nlm.nih.gov/dailymed/services/v2/spls/{setid}.xml', out / 'dm' / (setid + '.xml'))
    try: root = ET.parse(p).getroot()
    except Exception: return None
    apps = [e.get('extension') for e in root.iter('{urn:hl7-org:v3}id') if (e.get('extension') or '').startswith(('NDA', 'BLA'))]
    for a in root.iter('{urn:hl7-org:v3}approval'):
        for i in a.iter('{urn:hl7-org:v3}id'):
            if i.get('extension'): apps.append(i.get('extension'))
    apps = sorted({a for a in apps if re.match(r'^(NDA|BLA)\d{6}$', a or '')})
    secs = collections.defaultdict(str)
    for s in root.iter('{urn:hl7-org:v3}section'):
        c = s.find('h:code', NS)
        if c is not None and c.get('code'): secs[c.get('code')] += ' ' + ' '.join(''.join(s.itertext()).split())
    eff = root.find('h:effectiveTime', NS); ver = root.find('h:versionNumber', NS)
    return dict(setid=setid, apps=apps, sections=secs, full=' '.join(''.join(root.itertext()).split()), effective=eff.get('value') if eff is not None else None,
                version=ver.get('value') if ver is not None else None, sha256=hashlib.sha256(p.read_bytes()).hexdigest(), title=None)

hit = lambda t, s: re.search(r'(?<![A-Za-z0-9])' + re.escape(t) + r'(?![A-Za-z0-9])', s, re.I)
cache = {}
def label_for(names, app=None, brand=None, ts=()):
    key = (tuple(names), app, brand, tuple(ts))
    if key in cache: return cache[key]
    best = None
    for n in names:
        data = search(n)
        if brand: data.sort(key=lambda d: brand.lower() not in d['title'].lower())
        cands = []
        for d in data[:25]:
            s = spl(d['setid'])
            if not s or not s['apps']: continue
            if app and app not in s['apps']: continue
            s = dict(s, title=d['title'], published=d.get('published_date'))
            s['term_hit'] = any(hit(t, s['sections'].get('34067-9', '')) for t in ts) * 2 + any(hit(t, s['full']) for t in ts)
            cands.append(s)
        if cands:
            # Prefer labels whose text carries the biomarker (e.g. Afinitor over Zortress), then the most recent revision.
            cands.sort(key=lambda s: (s['term_hit'], s['effective'] or ''), reverse=True); best = cands[0]; break
    cache[key] = best; return best

def names_for(row):
    th = row['therapy']
    if row['kind'] == 'companion_diagnostic':
        m = re.search(r'\b(NDA|BLA)\s*(\d{6})', th); app = m.group(1) + m.group(2) if m else None
        g = re.search(r'\(([^)]+)\)', th); b = th.split('(')[0].strip()
        nm = [g.group(1).strip()] if g else []
        return [x for x in nm + [b] if x], app, b
    if row['kind'] == 'label_biomarker_index':
        n = re.sub(r'\s*\(\d+\)\s*$', '', th).strip(); base = re.sub(r'-[a-z]{4}\b', '', n)
        parts = [n, base] + ([base.split(' and ')[0]] if ' and ' in base else [])
        return list(dict.fromkeys(parts)), None, None
    if row['kind'] == 'approval_notification':
        t = re.sub(r'^(FDA|Safety labeling update for|Safety announcement:)\s*', '', th)
        t = re.sub(r'^(grants (accelerated|traditional|regular) approval to|approves|expands|amends|grants approval to|approves (an )?(expanded|new and updated|updated) (indications?|drug labeling) for|approves new and updated indications for)\s+', '', t)
        t = re.sub(r'^(the )?(combination of |oral combination of )', '', t)
        t = re.split(r'\s+(for|with|in combination|as|under|plus|to)\s+|’s|\'s', t)[0]
        m = re.search(r'approved\s+([a-z][\w\- ]+?)\s*\(', row['criteria'])
        cand = [t] + ([m.group(1)] if m else []) + [t.split(' and ')[0]]
        cand = [re.sub(r'\s+(tablets|injection|intravesical.*|products?)$', '', c).strip() for c in cand]
        cand += [re.sub(r'-[a-z]{4}\b', '', c) for c in cand]
        cand = [c for c in cand if not re.match(r'^(grants|new |updated|safety|pediatric|endometrial|FDA )', c, re.I)]
        m3 = re.findall(r'\b([a-z]{4,}(?:mab|nib|tinib|lisib|parib|ciclib|stat|tide|platin|mustine|rubicin|taxel|mide|zomib|degib|ant|ine)(?:-[a-z]{4})?)\b', row['therapy'] + ' ' + row['criteria'][:300])
        cand += m3 + [re.sub(r'-[a-z]{4}\b', '', x) for x in m3]
        return list(dict.fromkeys([c for c in cand if c and len(c) > 3])), None, None
    return [], None, None

def pgx_sections(row):
    m = re.search(r'labeling sections:\s*(.*)$', row['criteria'])
    return [SEC[s.strip().lower()] for s in (m.group(1).split(',') if m else []) if s.strip().lower() in SEC]

checks = []
for row in rows:
    ts = terms(row, genes); names, app, brand = names_for(row)
    c = dict(id=row['id'], kind=row['kind'], therapy=row['therapy'], biomarker=row['biomarker'], gene_symbols=[genes[g]['symbol'] for g in row['gene_ids']], terms=ts, label_queries=names, expected_application=app)
    if row['kind'] == 'companion_diagnostic_group': c['status'] = 'group_label_no_single_drug'; checks.append(c); continue
    lab = label_for(names, app, brand, ts) if names else None
    if not lab and app: lab = label_for(names, None, brand, ts); c['application_mismatch'] = bool(lab)
    if not lab: c['status'] = 'no_current_nda_bla_label_found'; checks.append(c); continue
    c.update(setid=lab['setid'], spl_version=lab['version'], effective_time=lab['effective'], published=lab.get('published'), label_title=lab['title'], applications=lab['apps'], spl_sha256=lab['sha256'],
             label_url='https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=' + lab['setid'])
    ind = lab['sections'].get('34067-9', ''); listed = pgx_sections(row) if row['kind'] == 'label_biomarker_index' else []
    lst = ' '.join(lab['sections'].get(code, '') for code in listed)
    c.update(indication_hits=[t for t in ts if hit(t, ind)], listed_section_hits=[t for t in ts if hit(t, lst)], label_hits=[t for t in ts if hit(t, lab['full'])])
    if not ts: c['status'] = 'label_current_no_biomarker_term'
    elif c['indication_hits']: c['status'] = 'biomarker_in_current_indications'
    elif row['kind'] == 'label_biomarker_index' and c['listed_section_hits'] and '34067-9' not in listed: c['status'] = 'biomarker_in_listed_label_sections'
    elif c['label_hits']: c['status'] = 'biomarker_elsewhere_in_current_label'
    else: c['status'] = 'biomarker_absent_from_current_label'
    checks.append(c)
(out / 'row-checks-dm.json').write_text(json.dumps(checks, indent=1, ensure_ascii=False) + '\n')
print(collections.Counter(c['status'] for c in checks))
print(collections.Counter((c['kind'], c['status']) for c in checks))
