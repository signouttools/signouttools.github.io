"""Build the 2026-11-28 adult solid-tumor expansion and scoped cohort review.

Offline inputs: directory containing Stransky ncomms5846-s3.xlsx,
PMC4175590.xml, PMC5049644.xml, PMC3554204.xml, cached JCI HTML,
cohort-literature-metadata.json; and the frozen HGNC TSV. Reads workbooks only.
Only explicitly selected source rows enter runtime. Original claims stay intact.
"""
import argparse
import collections
import csv
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CUR = ROOT / 'curation/fusions'
DATE = '2026-11-28'


def load(path):
    return json.loads(path.read_text())


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def sha(value):
    return hashlib.sha256(value).hexdigest()


def section_hash(sections):
    return sha(json.dumps([{k: s[k] for k in ('kind', 'text', 'source_ids')} for s in sections], sort_keys=True).encode())


# These directions are corroborated by the Results text and named diagrams.
# The supplement's first RAF1/AGGF1 rows are inconsistent with its Results;
# they are normalized only for this explicitly documented pair, never globally.
SELECTED = '''GTF2IRD1::ALK|SMEK2::ALK|TPM1::ALK|CEP85L::ROS1|AKAP13::RET|FKBP15::RET|SPECC1L::RET|TBL1XR1::RET|ERC1::RET|ATG7::BRAF|SND1::BRAF|CDC27::BRAF|ZC3HAV1::BRAF|FAM114A2::BRAF|AGGF1::RAF1|FGFR3::ELAVL3|PAN3::NTRK2|TRIM24::NTRK2|IGF2BP3::PRKCA|TANC2::PRKCA|ADCY9::PRKCB|GGA2::PRKCB|SPNS1::PRKCB|BAIAP2L1::MET|C8ORF34::MET|KIF5B::MET|TFG::MET|TBL1XR1::PIK3CA|FNDC3B::PIK3CA|WASF2::FGR|ANXA4::PKN1|TECR::PKN1|TRIO::TERT'''.split('|')
SELECTED += ['AGK::BRAF', 'MACF1::BRAF', 'TAX1BP1::BRAF', 'TRIM24::BRAF', 'AFAP1::NTRK2']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    parser.add_argument('hgnc', type=Path)
    args = parser.parse_args()
    import openpyxl

    cache = args.cache
    identity_hash = sha(args.hgnc.read_bytes())
    if identity_hash != load(CUR / 'identity-provenance.json')['snapshot_sha256']:
        raise ValueError('Review changed HGNC snapshot before import')
    with args.hgnc.open() as stream:
        identity = {r['symbol']: r for r in csv.DictReader(stream, delimiter='\t') if r['status'] == 'Approved'}
    old = collections.defaultdict(list)
    for symbol, row in identity.items():
        for name in row['prev_symbol'].split('|'):
            old[name].append(symbol)

    def normalize(name):
        if name in identity:
            return name
        # The source's capitalization differs from the approved C8orf34 symbol.
        if name == 'C8ORF34':
            return 'C8orf34'
        if len(old[name]) != 1:
            raise ValueError('Unresolved source symbol: ' + name)
        return old[name][0]

    def pair(raw):
        return '::'.join(normalize(s) for s in raw.split('::'))

    base = load(CUR / 'pre-audit-content.json')['entries']
    pediatric = load(CUR / 'expansion-cohort.json')['entries']
    existing = {e['label']: e for e in base + pediatric}
    partners = load(CUR / 'partners.json') | load(CUR / 'expansion-cohort.json')['added_partners']
    added_partners = {}
    mapping = load(CUR / 'disease-mapping.json')['mapping'] | load(CUR / 'expansion-cohort.json')['disease_mapping']
    diseases = load(ROOT / 'data/diseases.json') + load(CUR / 'disease-mapping.json')['new_diseases'] + load(CUR / 'expansion-cohort.json')['new_diseases']
    names = {d['name'].casefold(): d for d in diseases if d['category'] not in ('constitutional', 'mosaic')}
    added_diseases = []
    sources = {}
    new_entries = {}
    decisions = []
    patches = {}

    def context(name, category='solid', parent=None):
        if name not in mapping:
            if name.casefold() in names:
                mapping[name] = names[name.casefold()]['id']
            else:
                did = 'fusion-context-' + sha(name.encode())[:12]
                disease = {'id': did, 'name': name, 'category': category, 'parent_id': parent,
                           'synonyms': [], 'ontology_mappings': [], 'mapping_status': 'local_unmapped'}
                added_diseases.append(disease)
                names[name.casefold()] = disease
                mapping[name] = did
        return name

    def source(sid, title, url, scope, filename=None, pmid=None):
        s = {'id': sid, 'title': title, 'url': url, 'kind': 'primary_study', 'citation_label': title,
             'accessed_on': DATE, 'access_level': 'primary_fulltext', 'review_scope': scope,
             'reuse_notes': 'Original scoped synthesis of primary findings; source locations retained. No proprietary database prose copied.'}
        if pmid:
            s['pmid'] = pmid
        if filename:
            s['document_sha256'] = sha((cache / filename).read_bytes())
        sources[sid] = s

    source('adult-stransky-2014', 'Stransky et al. (2014), landscape of kinase fusions',
           'https://pmc.ncbi.nlm.nih.gov/articles/PMC4175590/',
           'Results and Supplementary Data 2; occurrence, explicitly predicted structures, expression. No pair-wide functional or drug-response inference.', 'PMC4175590.xml', '25204415')
    source('adult-ross-2016', 'Ross et al., distribution of BRAF fusions in solid tumors',
           'https://pmc.ncbi.nlm.nih.gov/articles/PMC5049644/',
           'Table 1 main cases 1–55, Figure 1, Results and Figures 4–5. Adult selection requires a numerical age >=18; supplemental S1–S4 and unknown ages excluded from adult import.', 'PMC5049644.xml')
    source('adult-jci-agk', 'Ricarte-Filho et al. (2013), kinase fusions in radiation-associated thyroid cancer',
           'https://www.jci.org/articles/view/69766', 'Results, AGK-BRAF; Figure 3, experimental signaling and transformation.', 'jci-agk.html')
    source('adult-jci-akap9', 'Ciampi et al. (2005), oncogenic AKAP9-BRAF fusion',
           'https://www.jci.org/articles/view/23237', 'Results, kinase and transforming activity; Figure 4.', 'jci-akap.html')
    source('adult-ntrk-spitz', 'Yeh et al. (2016), NTRK3 kinase fusions in Spitz tumours',
           'https://pmc.ncbi.nlm.nih.gov/articles/PMC5071153/', 'Results, functional validation, Figure 2; Table 1, mixed-age atypical Spitz tumors. In vitro activity is not patient treatment evidence.')
    source('adult-braf-ar', 'Vojnic et al. (2019), acquired BRAF fusions and EGFR-inhibitor resistance',
           'https://pmc.ncbi.nlm.nih.gov/articles/PMC6486868/', 'Results: resistant patient samples; Figures 1–3, engineered and cDNA-expressing lung cancer models.', pmid='30831205')
    source('adult-egfr', 'Konduri et al. (2016), EGFR fusions in lung cancer',
           'https://pmc.ncbi.nlm.nih.gov/articles/PMC4893907/', 'Results, Table 1, Figures 1–3: EGFR-RAD51 experiments and pair-specific erlotinib case responses. No regulatory indication asserted.', pmid='27102076')
    source('adult-fgfr3-bai', 'Williams et al. (2013), oncogenic FGFR3 fusions in bladder cancer',
           'https://pmc.ncbi.nlm.nih.gov/articles/PMC3554204/', 'Results, Figures 2 and 6–7: FGFR3-BAIAP2L1 in SW780 cells and experimental activity; tissue TACC3 findings are not BAIAP2L1 tissue confirmation.', 'PMC3554204.xml', '23175443')
    source('adult-raf1-melanoma', 'RAF1-fusion melanoma clinicopathological cohort',
           'https://pmc.ncbi.nlm.nih.gov/articles/PMC7384985/', 'Results, Comprehensive genomic profiling: named recurrent partners and inferred architecture. No transfer to BCAS1/ERC2/FYCO1/PID1.', 'PMC7384985.xml', '32123303')
    source('cohort-phlike-function', 'Oncogenic role and therapeutic targeting of ABL-class and JAK-STAT alterations in Ph-like ALL',
           'https://ashpublications.org/bloodadvances/article/1/20/1657/16288/Oncogenic-role-and-therapeutic-targeting-of-ABL',
           'Results, Figure 2: named fusion constructs, kinase retention and cytokine-independent Ba/F3 proliferation. Table 1: patient-derived xenograft drug experiments, not patient responses.')
    source('cohort-nup98-phd', 'Mechanistic insights into chromatin targeting by leukemic NUP98-PHF23 fusion',
           'https://www.nature.com/articles/s41467-020-17098-4',
           'Results, Functional PHD finger is critical in leukemic transformation; Figure 5. NUP98-PHF23/BPTF constructs and binding-deficient mutant controls. No prognostic or clinical treatment conclusion.')
    source('adult-pax8-pparg', 'Follicular thyroid tumors with the PAX8-PPARgamma1 rearrangement',
           'https://pmc.ncbi.nlm.nih.gov/articles/PMC1603430/',
           'Results: Detection of the PAX8-PPARgamma1 translocation. RT-PCR/sequence-confirmed carcinoma and adenoma specimens; fusion is not carcinoma-exclusive.', pmid='15972966')
    source('adult-fgfr2-pphln1', 'Li et al. (2020), FGFR2-PPHLN1 biological activation',
           'https://pmc.ncbi.nlm.nih.gov/articles/PMC7451725/',
           'Results: transformation assays, kinase dependence, membrane localization and PPHLN1-mediated dimerization; preclinical model only.', filename='PMC7451725.xml', pmid='32854034')

    def partner(symbol):
        if symbol in partners or symbol in added_partners:
            return
        row = identity[symbol]
        description = ('encodes ' + row['name'] + '.' if row['locus_type'] == 'gene with protein product'
                       else 'is annotated by HGNC as ' + row['name'] + ' (' + row['locus_type'] + ').')
        added_partners[symbol] = {'symbol': symbol, 'hgnc_id': row['hgnc_id'], 'ncbi_gene_id': row['entrez_id'] or None,
            'description': description, 'source_ids': ['hgnc'], 'identity_source_id': 'hgnc',
            'reference_audit': {'status': 'reference_supported', 'audited_on': DATE, 'basis': 'identity_reference',
                'url': 'https://www.genenames.org/data/gene-symbol-report/#!/hgnc_id/' + row['hgnc_id'],
                'location': 'Frozen HGNC TSV: ' + row['hgnc_id'] + ', symbol, name and locus_type',
                'document_sha256': identity_hash, 'scope': 'Approved identity/name only; no fusion mechanism inferred.'}}

    def entry(label, contexts):
        for s in label.split('::'):
            partner(s)
        if label in existing:
            if label not in patches:
                patches[label] = {'label': label, 'before_sections_sha256': section_hash(existing[label]['sections']),
                                  'added_sections': [], 'added_contexts': [], 'reviewed_on': DATE}
            target = patches[label]
            target['added_contexts'] = sorted(set(target['added_contexts']) | set(contexts))
        else:
            target = new_entries.setdefault(label, {'label': label, 'partners': label.split('::'), 'aliases': [],
                'event_class': 'fusion_transcript', 'evidence_scope': 'cohort_observation', 'drafted_on': DATE,
                'tumor_contexts': [], 'sections': [], 'curation_notes': []})
            target['tumor_contexts'] = sorted(set(target['tumor_contexts']) | set(contexts))
        return target

    def add(label, kind, text, sid, location, contexts, level='cohort_detection', rows=None, filename=None):
        target = entry(label, contexts)
        key = 'added_sections' if label in existing else 'sections'
        if any(s['kind'] == kind for s in target[key]):
            raise ValueError('Duplicate section kind: ' + label + ' ' + kind)
        s = {'kind': kind, 'text': text, 'source_ids': [sid], 'tumor_contexts': contexts, 'evidence_type': level}
        target[key].append(s)
        if level in ('experimental_function', 'case_response', 'clinical_resistance_association', 'diagnostic_association'):
            target['evidence_scope'] = 'pair_specific_review'
        evidence = {'source_id': sid, 'url': sources[sid]['url'], 'location': location,
                    'scope': level + '; restricted to the named tumor/model and reported fusion variant.',
                    'access_level': 'primary_fulltext'}
        if rows:
            evidence['source_rows'] = rows
        if filename:
            evidence['document_sha256'] = sha((cache / filename).read_bytes())
        elif sources[sid].get('document_sha256'):
            evidence['document_sha256'] = sources[sid]['document_sha256']
        else:
            evidence['retrieval_note'] = 'Indexed primary Results/table/figure body inspected; abstract alone not used.'
        decisions.append({'label': label, 'section_kind': kind, 'original_text': text,
                          'original_text_sha256': sha(text.encode()), 'replacement_text': text, 'decision': 'retain',
                          'reviewed_on': DATE, 'evidence': [evidence],
                          'rationale': 'Original synthesis restricted to the named primary finding and exact pair; no kinase-family transfer.'})

    workbook = openpyxl.load_workbook(cache / 'ncomms5846-s3.xlsx', read_only=True, data_only=True)
    rows = list(workbook.active.values)
    if rows[1][:3] != ('GENE1', 'GENE2', 'CANCER_TYPE'):
        raise ValueError('Unexpected Stransky headers')
    selected = {pair(s) for s in SELECTED}
    grouped = collections.defaultdict(list)
    raw_inventory = []
    for n, r in enumerate(rows[2:], 3):
        raw = str(r[0]) + '::' + str(r[1])
        corrected = 'AGGF1::RAF1' if raw == 'RAF1::AGGF1' else raw
        try:
            canonical = pair(corrected)
        except ValueError:
            canonical = None
        receipt = {'row': n, 'submitted_pair': raw, 'normalized_pair': canonical, 'diagnosis': r[2],
                   'source_comment': r[6], 'orientation_note': 'AGGF1::RAF1 is explicit in Results; supplement has reversed thyroid rows.' if corrected != raw else None}
        raw_inventory.append(receipt)
        if canonical in selected and not r[6]:
            grouped[canonical].append(receipt)
    if set(grouped) != selected:
        raise ValueError('Selected source rows missing: ' + str(selected - grouped.keys()))
    for label, receipt in grouped.items():
        contexts = []
        for diagnosis in sorted({r['diagnosis'] for r in receipt}):
            name = diagnosis.replace(':  TCGA', '').strip()
            name = {'Rectum adenocarcinoma': 'Rectal adenocarcinoma', 'Brain Lower Grade Glioma': 'Lower-grade glioma (TCGA study category)',
                    'Glioblastoma multiforme': 'Glioblastoma', 'Skin Cutaneous Melanoma': 'Cutaneous melanoma',
                    'Head and Neck squamous cell carcinoma': 'Head and neck squamous cell carcinoma'}.get(name, name)
            category = 'cns' if 'glioma' in name.lower() or name == 'Glioblastoma' else 'solid'
            contexts.append(context(name, category))
        kind = 'independent_observation' if label in existing else 'tumor_relevance'
        add(label, kind, label + ' was reported in ' + '; '.join(contexts) + ' specimens in the TCGA kinase-fusion analysis of Stransky et al.',
            'adult-stransky-2014', 'Supplementary Data 2, GENE1/GENE2/CANCER_TYPE, rows ' + ', '.join(str(r['row']) for r in receipt) + '; corresponding named Results subsection',
            contexts, rows=[r['row'] for r in receipt], filename='ncomms5846-s3.xlsx')

    # Structured Table 1 extraction; no OCR and no transfer of aggregate ages.
    root = ET.parse(cache / 'PMC5049644.xml').getroot()
    table = root.find('.//table-wrap[@id="ijc29825-tbl-0001"]')
    ross = collections.defaultdict(list)
    ross_inventory = []
    for row in table.findall('.//tr')[1:]:
        cells = [''.join(c.itertext()).strip() for c in row]
        if len(cells) != 7:
            raise ValueError('Unexpected Ross table shape')
        case, group, diagnosis, sex, age, sample, submitted = cells
        if case.startswith('S'):
            ross_inventory.append({'case': case, 'submitted_pair': submitted, 'disposition': 'excluded_incompletely_characterized_supplemental_case'})
            continue
        if not age.isdigit() or int(age) < 18:
            ross_inventory.append({'case': case, 'submitted_pair': submitted, 'disposition': 'excluded_age_unknown_or_pediatric'})
            continue
        canonical = pair(submitted.replace('‐', '::'))
        receipt = {'case': case, 'submitted_pair': submitted, 'normalized_pair': canonical,
                   'diagnosis': diagnosis, 'age_eligibility': 'adult_age_verified', 'disposition': 'adult_case_observation'}
        ross_inventory.append(receipt)
        ross[canonical].append(receipt)
    # Per-pair source diagnosis stays recognizable, without changing historical
    # study diagnoses into modern integrated classifications.
    for label, receipt in ross.items():
        # Preserve the original interpretive corpus; this pass targets new pairs
        # and the 196 observation drafts, not already-reviewed classic fusions.
        if label in {e['label'] for e in base}:
            continue
        contexts = [context(x, 'cns' if any(t in x.lower() for t in ('glioma', 'astrocytoma')) else 'solid')
                    for x in sorted({r['diagnosis'] for r in receipt})]
        kind = 'adult_case_observation' if label in existing or label in new_entries else 'tumor_relevance'
        add(label, kind, label + ' was identified by genomic profiling in adult cases labeled ' + '; '.join(contexts) + ' in the series of Ross et al. The reported fusion was predicted to be in frame and retain the BRAF kinase domain.',
            'adult-ross-2016', 'Table 1, main cases ' + ', '.join(r['case'] for r in receipt) + '; Figure 1 and Results, fusion architecture', contexts, level='predicted_architecture')

    for symbol in ['MAP4', 'CTNNA1', 'LRCH3', 'GOLGA4', 'CTDSPL', 'PRKAR2A']:
        label = symbol + '::RAF1'
        ctx = [context('Cutaneous melanoma')]
        add(label, 'tumor_relevance', label + ' was a recurrent partner combination in the RAF1-rearranged melanoma series. The selected rearrangements removed the RAF1 regulatory region while retaining its kinase domain; this was a structural classification, rather than a separate transforming assay for every partner.',
            'adult-raf1-melanoma', 'Results: Comprehensive genomic profiling; Figure 3a and cohort selection criteria', ctx, level='predicted_architecture')

    # Three original cohort observations receive experimental-function support.
    agk_ctx = [context('Papillary thyroid carcinoma')]
    add('AGK::BRAF', 'fusion_mechanism', 'The AGK::BRAF construct identified in radiation-associated papillary thyroid carcinoma retained the BRAF kinase region and lacked its amino-terminal regulatory region. It increased MEK/ERK phosphorylation, growth and soft-agar colony formation in NIH3T3 cells.',
        'adult-jci-agk', 'Results: AGK-BRAF localization and signaling; Figure 3A–F', agk_ctx, 'experimental_function')
    akap_ctx = [context('Papillary thyroid carcinoma')]
    add('AKAP9::BRAF', 'fusion_mechanism', 'AKAP9::BRAF retains the BRAF catalytic region while losing its amino-terminal regulatory domains. The thyroid-cancer construct showed constitutive kinase activity and transformed NIH3T3 cells in focus assays.',
        'adult-jci-akap9', 'Results: kinase activity and transforming activity; Figure 4', akap_ctx, 'experimental_function')
    myo_ctx = [context('Atypical Spitz tumor')]
    add('MYO5A::NTRK3', 'fusion_mechanism', 'MYO5A::NTRK3 was identified in atypical Spitz tumors, including adult cases, and retains the NTRK3 kinase domain. Expression in immortalized mouse melanocytes activated MAPK, PI3K and PLCγ1 signaling without added neurotrophin-3; DS-6051a suppressed this signaling in vitro.',
        'adult-ntrk-spitz', 'Results: Identification and functional validation; Figure 2; Table 1 cases 6–8', myo_ctx, 'experimental_function')
    lung_ctx = [context('EGFR-mutant lung adenocarcinoma after EGFR-inhibitor progression')]
    add('AGK::BRAF', 'clinical_evidence', 'AGK::BRAF was detected in EGFR-mutant lung cancers after progression on EGFR inhibitors. Engineered lung-cancer models supported a resistance mechanism; combined EGFR/MEK inhibition was evaluated preclinically in this study.',
        'adult-braf-ar', 'Results: resistant samples and clinical courses; Figures 1–3', lung_ctx, 'clinical_resistance_association')

    for label in ['EGFR::RAD51', 'EGFR::PURB']:
        ctx = [context('Lung adenocarcinoma')]
        if label.endswith('RAD51'):
            add(label, 'fusion_mechanism', 'EGFR::RAD51 retains the EGFR kinase domain and replaces its carboxyl-terminal tail with RAD51 sequence. It activated MAPK and PI3K/AKT signaling, supported interleukin-3-independent Ba/F3 growth and increased soft-agar colony formation in NR6 cells.',
                'adult-egfr', 'Results: EGFR-RAD51 is oncogenic; Figure 2 and Supplementary Figure S5', ctx, 'experimental_function')
            text = 'In the reported lung-adenocarcinoma case series, three patients with EGFR::RAD51 had partial responses to erlotinib. This is pair-specific case-series evidence, rather than a fusion-specific regulatory indication.'
        else:
            add(label, 'tumor_relevance', 'EGFR::PURB was reported in metastatic lung adenocarcinoma.',
                'adult-egfr', 'Results: Patient 3; Table 1; Supplementary Figure S3', ctx)
            text = 'One patient with EGFR::PURB-positive lung adenocarcinoma had a partial response to erlotinib, ongoing at 20 months in the report. This observation is individual-case treatment evidence.'
        add(label, 'clinical_evidence', text, 'adult-egfr', 'Table 1 and Results, patient treatment courses', ctx, 'case_response')
    ctx = [context('Bladder urothelial carcinoma')]
    add('FGFR3::BAIAP2L1', 'fusion_mechanism', 'FGFR3::BAIAP2L1 was characterized in the SW780 bladder-cancer cell line. The full-length fusion was constitutively phosphorylated and promoted anchorage-independent growth in NIH3T3 cells. The tested urothelial-cell model retained ERK signaling but did not activate PLCγ1.',
        'adult-fgfr3-bai', 'Results: FGFR3-BAIAP2L1 fusion; Figures 2, 6 and 7', ctx, 'experimental_function')
    add('PAX8::PPARG', 'tumor_relevance', 'PAX8::PPARG was confirmed by RT-PCR and sequencing in follicular thyroid carcinomas and in a follicular adenoma in the reported series. Its occurrence in an adenoma means that fusion detection alone does not establish carcinoma.',
        'adult-pax8-pparg', 'Results: Detection of the PAX8-PPARgamma1 Translocation',
        [context('Follicular thyroid carcinoma'), context('Follicular thyroid adenoma')], 'diagnostic_association')
    add('FGFR2::PPHLN1', 'fusion_mechanism', 'In cell models of the cholangiocarcinoma-associated FGFR2::PPHLN1 fusion, transformation required an active FGFR2 kinase and the PPHLN1 dimerization region. The fusion activated ERK, STAT3 and AKT signaling, and its biological activity depended on membrane localization.',
        'adult-fgfr2-pphln1', 'Results: transformation, signaling, dimerization and membrane-localization experiments',
        [context('Intrahepatic cholangiocarcinoma')], 'experimental_function')
    # Pair-specific clinical response in the Ross series; no response transfer to
    # every BRAF fusion and no inference from BRAF V600 drug indications.
    add('ZKSCAN1::BRAF', 'clinical_evidence', 'A patient with ZKSCAN1::BRAF-positive metastatic spitzoid melanoma had radiographic tumor regression on trametinib in the reported case. This is single-patient evidence.',
        'adult-ross-2016', 'Results: Clinical outcomes; Table 1 case 38; Figure 4', [context('Cutaneous melanoma Spitzoid')], 'case_response')

    # Independent experiments also support several hematologic observations;
    # no kinase-wide claim or patient response is inferred from mouse assays.
    all_ctx = [context('Ph-like B-lymphoblastic leukemia', 'hematologic', 'atlas-h-ball')]
    for label in ['PAG1::ABL2', 'RCSD1::ABL2', 'ATF7IP::JAK2', 'SSBP2::JAK2']:
        text = 'In the Ph-like ALL functional study, the tested ' + label + ' construct was in frame, retained the kinase domain and supported interleukin-3-independent proliferation of Ba/F3 cells.'
        location = 'Results: functional role of kinase alterations; Figure 2A–B'
        if label == 'RCSD1::ABL2':
            text += ' Dasatinib reduced leukemia burden in the RCSD1::ABL2 patient-derived xenograft model; this was a mouse experiment.'
            location += '; Table 1, ALL9'
        if label == 'ATF7IP::JAK2':
            text += ' Ruxolitinib reduced leukemia burden in the ATF7IP::JAK2 patient-derived xenograft model; this was a mouse experiment.'
            location += '; Table 1, ALL21'
        add(label, 'fusion_mechanism', text, 'cohort-phlike-function', location, all_ctx, 'experimental_function')
    aml_ctx = [context('Pediatric acute myeloid leukemia', 'hematologic', 'aml')]
    add('NUP98::PHF23', 'fusion_mechanism', 'NUP98::PHF23 contains a PHF23 PHD finger that recognizes methylated histone H3 lysine 4. The tested fusion transformed murine hematopoietic stem/progenitor cells, with the histone-binding PHD finger contributing to leukemic transformation.',
        'cohort-nup98-phd', 'Results: PHF23 histone binding and Functional PHD finger is critical in leukemic transformation; Figure 5a–d', aml_ctx, 'experimental_function')
    add('NUP98::BPTF', 'fusion_mechanism', 'The tested NUP98::BPTF construct transformed murine hematopoietic stem/progenitor cells. Mutating the BPTF PHD-finger residues needed for H3K4me3 recognition abolished this transforming activity in the assay.',
        'cohort-nup98-phd', 'Results: Functional PHD finger is critical in leukemic transformation; Figure 5b, e–f', aml_ctx, 'experimental_function')

    # Pair-level source metadata screen covers all original 196 observations.
    # Non-PubMed URLs (e.g. Blood volume 132) must never become PMID 132.
    metadata_raw = (cache / 'cohort-literature-metadata.json').read_bytes()
    metadata = {r['id']: r for r in json.loads(metadata_raw)['resultList']['result']}
    screen = []
    observations = load(CUR / 'expansion-observations.json')['pediatric']['pairs']
    for item in observations:
        if item['disposition'] != 'new_cohort_observation_draft':
            continue
        label = item['label']
        lead = (item.get('literature_followup') or {}).get('candidate_reference')
        match = re.fullmatch(r'https?://pubmed\.ncbi\.nlm\.nih\.gov/(\d+)/?', lead or '')
        record = metadata.get(match.group(1)) if match else None
        pubtypes = record.get('pubTypeList', {}).get('pubType', []) if record else []
        status = 'review_reference_discovery_only' if 'Review' in pubtypes else 'primary_candidate_exact_claim_review_pending' if record else 'non_pubmed_or_missing_literature_lead'
        patch = patches.get(label)
        if patch:
            status = 'experimental_function_reviewed' if patch.get('evidence_scope') == 'pair_specific_review' else 'additional_primary_occurrence_reviewed'
        screen.append({'label': label, 'candidate_reference': lead, 'candidate_pmid': match.group(1) if match else None,
                       'title': record.get('title') if record else None, 'pmcid': record.get('pmcid') if record else None,
                       'publication_types': pubtypes, 'review_status': status,
                       'biological_significance': 'supported_experimental_function' if patch and patch.get('evidence_scope') == 'pair_specific_review' else 'not_upgraded_to_functional_claim',
                       'clinical_significance': 'resistance_association_plus_preclinical_models' if label == 'AGK::BRAF' else 'no_new_patient_treatment_or_prognostic_claim',
                       'limits': 'Metadata screening is not full-text verification. A candidate article may cover a different pair or summarize earlier reports.'})

    # Legacy aliases; a source-era symbol is retained even after HGNC renaming.
    for label, e in new_entries.items():
        aliases = set()
        for i, symbol in enumerate(e['partners']):
            for old_name in identity[symbol]['prev_symbol'].split('|'):
                if old_name:
                    symbols = e['partners'].copy()
                    symbols[i] = old_name
                    aliases.add('::'.join(symbols))
        e['aliases'] = sorted(aliases - {label})
        e['curation_notes'].append('No drug-family eligibility or prognosis inferred from occurrence; named evidence type and tumor scope retained per section.')
    new_labels = set(new_entries)
    expansion_decisions = [d for d in decisions if d['label'] in new_labels]
    review_decisions = [d for d in decisions if d['label'] not in new_labels]
    receipts = {'reviewed_on': DATE, 'hgnc_sha256': identity_hash,
                'stransky_workbook_sha256': sha((cache / 'ncomms5846-s3.xlsx').read_bytes()),
                'ross_xml_sha256': sha((cache / 'PMC5049644.xml').read_bytes()),
                'literature_metadata_sha256': sha(metadata_raw),
                'stransky_license': 'CC BY 4.0', 'ross_license': 'CC BY-NC-ND, as stated by the source; only factual fusion/diagnosis observations and original synthesis retained, no copied narrative or figures redistributed',
                'attribution': 'Stransky et al., Nat Commun 5:4846 (2014); Ross et al., Int J Cancer 138:881–890 (2016); primary significance studies cited per claim.'}
    save(CUR / 'expansion-cohort-adult.json', {'built_on': DATE, 'scope': 'adult_solid_tumor_expansion', 'receipts': receipts,
        'added_sources': list(sources.values()), 'added_partners': added_partners, 'entries': list(new_entries.values()),
        'decisions': expansion_decisions, 'disease_mapping': mapping, 'new_diseases': added_diseases})
    save(CUR / 'review-cohort-significance.json', {'reviewed_on': DATE, 'patches': list(patches.values()),
        'decisions': review_decisions, 'method': 'Exact original-section hash, additive claims, explicit tumor/model and evidence type; no removal of original observation provenance.'})
    save(CUR / 'adult-source-observations.json', {'reviewed_on': DATE, 'receipts': receipts,
        'stransky_raw_rows': raw_inventory, 'ross_case_dispositions': ross_inventory,
        'new_labels': sorted(new_entries), 'existing_labels_with_added_claims': sorted(patches),
        'limits': ['Stransky non-recurrent Supplementary Data 3 is not imported.',
                   'Source comments linking events to amplification exclude those rows from the selected TCGA additions.',
                   'AGGF1/RAF1 orientation corrected only where the primary Results explicitly establishes it.',
                   'Stransky rows can represent repeated transcript/sample records; row counts are not unique patients.',
                   'The Ross four incompletely characterized supplemental cases and pediatric/unknown-age cases are excluded from the adult case extraction.',
                   'No clinical response is transferred between different RAF/BRAF, EGFR or NTRK fusion partners.']})
    save(CUR / 'cohort-significance-review.json', {'reviewed_on': DATE, 'screened_entries': len(screen),
        'primary_occurrence_or_function_reviewed': sum(bool(patches.get(s['label'])) for s in screen),
        'experimental_function_supported': sum(s['biological_significance'] == 'supported_experimental_function' for s in screen),
        'status_counts': dict(collections.Counter(s['review_status'] for s in screen)), 'entries': screen,
        'limits': ['All 196 entries received literature-lead metadata screening; only the explicitly patched subset received additional primary claim adjudication.',
                   'The MEIS1::FOXO1 Blood conference URL contains volume 132; this is not PMID 132. Non-PubMed URLs are not parsed as PubMed IDs.',
                   'The RAF1 melanoma paper does not establish BCAS1::RAF1, ERC2::RAF1, FYCO1::RAF1 or PID1::RAF1 function.',
                   'KAT6A::NCOA2 is not established by a KAT6A::CREBBP case paper; those fusions are not interchangeable.',
                   'Pediatric source evidence remains valid for transcript occurrence even when the literature lead is a review, unavailable or mismatched.']})
    print(json.dumps({'new_entries': len(new_entries), 'existing_entries_with_additions': len(patches),
                      'new_partner_identities': len(added_partners), 'cohort_status_counts': dict(collections.Counter(s['review_status'] for s in screen))}, indent=2))


if __name__ == '__main__':
    main()
