"""Reproduce the additive kinase-priority review from explicitly adjudicated claims.

Optional cache argument records SHA-256 receipts for downloaded primary documents.
Ordinary runtime rebuilds use the checked-in review fragment without network access.
Never infers significance from a keyword, gene family, or candidate PMID.
"""
import collections
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CUR = ROOT / 'curation/fusions'
DATE = '2026-11-28'
CACHE = Path(sys.argv[1]) if len(sys.argv) > 1 else None

def load(p): return json.loads(p.read_text())
def save(p, d): p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
def sha(t): return hashlib.sha256(t.encode()).hexdigest()

original = {e['label']: e for e in load(CUR / 'expansion-cohort.json')['entries']}
fragment = {'reviewed_on': DATE, 'patches': [], 'decisions': [], 'added_sources': [], 'disease_mapping': {}, 'new_diseases': []}
sources = {}

def source(sid, title, url, location, filename=None):
    s = {'id': sid, 'title': title, 'url': url, 'kind': 'primary_study', 'citation_label': title,
         'accessed_on': DATE, 'access_level': 'primary_fulltext', 'review_scope': location,
         'reuse_notes': 'Original factual synthesis only; named primary Results/figure inspected. No database prose reused.'}
    if filename and CACHE:
        s['document_sha256'] = hashlib.sha256((CACHE / filename).read_bytes()).hexdigest()
    sources[sid] = s
    fragment['added_sources'].append(s)

source('actionable-startrk-ng', 'Desai et al. (2022), STARTRK-NG entrectinib trial',
       'https://pmc.ncbi.nlm.nih.gov/articles/PMC9527518/',
       'Results and Figures 2A–B and 3A,C. Figure 2A confirmed response categories differ from maximum target-lesion shrinkage; Figure 2B combines CR/PR in one marker.', 'startrk.html')
source('actionable-alk-ros1-2026', 'Postlmayr et al. (2026), distinct ALK/ROS1 fusions in infant glioma',
       'https://doi.org/10.1016/j.celrep.2026.117046',
       'Results: kinase function is indispensable; Figures 2B–C and 5G. Exact tested constructs and kinase-dead controls; no patient response study.')
source('actionable-ros1-followup', 'Papusha et al. (2025), challenges in infant-type hemispheric gliomas',
       'https://pmc.ncbi.nlm.nih.gov/articles/PMC12536489/',
       'Results: targeted therapy; Table 1. ZCCHC8::ROS1 outcomes update the two previously published cases, not two additional independent patients.', 'PMC12536489.xml')
source('actionable-map3k8', 'Newman et al. (2019), MAP3K8 fusions in melanoma',
       'https://pmc.ncbi.nlm.nih.gov/articles/PMC9673241/',
       'Main text treatment history and Figures 1C–D, 2B,D–E. Truncated MAP3K8 soft-agar assays are not exact-partner functional tests.', 'map3k8.html')
source('actionable-map3k8-series', 'Houlier et al. (2020), 33 MAP3K8-fused melanocytic tumors',
       'https://www.nature.com/articles/s41379-019-0384-8',
       'Results/discussion: current series has SVIL and STX7; cross-study pooled counts are not independent new patients. No exact-partner drug-response inference.')
source('actionable-met-2024', 'Zuckermann et al. (2024), MET-fusion glioma models',
       'https://pmc.ncbi.nlm.nih.gov/articles/PMC11157767/',
       'Results and Figure 1C: HIP1::MET infant tumor occurrence. Drug models are TFG::MET and TRIM24::MET, not HIP1::MET.', 'PMC11157767.html')
source('actionable-phlike-2014', 'Roberts et al. (2014), targetable kinase lesions in Ph-like ALL',
       'https://pmc.ncbi.nlm.nih.gov/articles/PMC4191900/',
       'Table 1 exact partners; Results and Figure 3 identify the distinct constructs actually functionally tested. A kinase-class TKI column is not a response for each listed partner.', 'PMC4191900.html')
# Already registered source; reused by exact ID below.
sources['adult-ross-2016'] = next(s for s in load(CUR / 'sources.json') if s['id'] == 'adult-ross-2016')

mapping = load(CUR / 'disease-mapping.json')['mapping'].copy()
for path in CUR.glob('expansion-cohort*.json'):
    mapping.update(load(path)['disease_mapping'])
patches = {}

def add(label, kind, text, sid, context, evidence_type, location):
    if label not in patches:
        before = [{k: s[k] for k in ('kind', 'text', 'source_ids')} for s in original[label]['sections']]
        patch = {'label': label, 'before_sections_sha256': sha(json.dumps(before, sort_keys=True)),
                 'added_sections': [], 'added_contexts': [], 'reviewed_on': DATE}
        patches[label] = patch
        fragment['patches'].append(patch)
    p = patches[label]
    if context not in mapping:
        did = 'fusion-context-' + sha(context)[:12]
        mapping[context] = did
        fragment['disease_mapping'][context] = did
        fragment['new_diseases'].append({'id': did, 'name': context, 'category': 'heme' if 'lymphoblastic' in context else 'solid',
            'parent_id': None, 'synonyms': [], 'ontology_mappings': [], 'mapping_status': 'local_unmapped'})
    p['added_contexts'] = list(dict.fromkeys(p['added_contexts'] + [context]))
    p['added_sections'].append({'kind': kind, 'text': text, 'source_ids': [sid], 'tumor_contexts': [context], 'evidence_type': evidence_type})
    if evidence_type in ('experimental_function', 'case_response', 'clinical_treatment_observation'):
        p['evidence_scope'] = 'pair_specific_review'
    evidence = {'source_id': sid, 'url': sources[sid]['url'], 'location': location,
                'scope': evidence_type + '; exact reported pair and named tumor/model only.', 'access_level': 'primary_fulltext'}
    if sources[sid].get('document_sha256'): evidence['document_sha256'] = sources[sid]['document_sha256']
    else: evidence['retrieval_note'] = 'Indexed primary Results/figure text inspected; abstract alone not used.'
    fragment['decisions'].append({'label': label, 'section_kind': kind, 'original_text': text, 'original_text_sha256': sha(text),
        'replacement_text': text, 'decision': 'retain', 'reviewed_on': DATE, 'evidence': [evidence],
        'rationale': 'Exact-partner finding; patient outcomes, drug experiments, inferred structure and occurrence distinguished.'})

for label in ['CCDC88A::ALK', 'PPP1CB::ALK', 'CLIP1::ROS1']:
    add(label, 'fusion_mechanism', label + ' expressed in immortalized normal human astrocytes induced intracranial tumors in NSG mice; matched kinase-dead controls did not form tumors. This supports kinase-dependent tumorigenicity in the tested infant-glioma model.',
        'actionable-alk-ros1-2026', 'Infant-type hemispheric glioma', 'experimental_function', 'Results: Kinase function is indispensable; Figure 2B–C')
for label in ['CCDC88A::ALK', 'CLIP1::ROS1']:
    add(label, 'therapeutic_models', label + ' astrocyte models were more sensitive to entrectinib than their kinase-dead controls in vitro. These experiments support a therapeutic hypothesis; they do not establish a patient response or a clinical combination regimen.',
        'actionable-alk-ros1-2026', 'Infant-type hemispheric glioma', 'experimental_function', 'Results: pharmacological inhibition; Figure 5G and S5C')

add('ZCCHC8::ROS1', 'clinical_evidence',
    'Two previously reported infant-glioma cases received entrectinib. Updated follow-up describes sustained remission in one child, but tumor reduction followed by progression at eight months and death after repeat surgery in the other. The update concerns the same two patients and does not demonstrate uniformly durable benefit.',
    'actionable-ros1-followup', 'Infant-type hemispheric glioma', 'case_response', 'Results: targeted therapy, two previously described ZCCHC8::ROS1 patients; reference 20')
# Figure 2A categories, not just percentage shrinkage. Historical trial diagnoses retained.
for label, context, response in [
    ('DCTN1::ALK', 'Inflammatory myofibroblastic tumor', 'a confirmed complete response'),
    ('EEF1G::ROS1', 'Desmoplastic infantile astrocytoma with anaplastic features', 'a confirmed partial response'),
    ('EML1::NTRK2', 'Anaplastic ganglioglioma (trial diagnosis)', 'a confirmed complete response'),
    ('KANK1::NTRK2', 'CNS ganglioneuroblastoma (trial diagnosis)', 'a confirmed partial response')]:
    add(label, 'clinical_evidence', 'In STARTRK-NG, the patient with ' + label + ' and ' + context + ' had ' + response + ' to entrectinib on blinded independent central review. This is a partner-specific trial observation, not a response rate for all tumors carrying this fusion.',
        'actionable-startrk-ng', context, 'case_response', 'Figure 2A, exact fusion/histology label and confirmed response legend; Figure 2B')
add('TFG::ROS1', 'clinical_evidence', 'STARTRK-NG documented entrectinib activity in TFG::ROS1 inflammatory myofibroblastic tumors, including a confirmed partial response and stable disease in different patients. The plotted outcomes are heterogeneous and should not be collapsed into a uniform response claim.',
    'actionable-startrk-ng', 'Inflammatory myofibroblastic tumor', 'case_response', 'Figure 2A, three TFG::ROS1 labels and confirmed response patterns; Figure 3C')
add('GKAP1::NTRK2', 'clinical_evidence', 'The GKAP1::NTRK2 glioblastoma patient in STARTRK-NG has a confirmed objective-response marker on the entrectinib swimmer plot. That marker combines complete and partial responses, so this review does not assign a specific response category from that panel.',
    'actionable-startrk-ng', 'Glioblastoma (trial diagnosis)', 'case_response', 'Figure 2B, GKAP1::NTRK2 row; legend combines first CR/PR')
add('ARHGEF2::NTRK1', 'clinical_evidence', 'STARTRK-NG documents entrectinib treatment of an ARHGEF2::NTRK1 glioblastoma patient. Its swimmer-plot row lacks the confirmed CR/PR marker; treatment duration alone does not establish an objective response. This glioblastoma observation does not establish benefit in neurofibroma.',
    'actionable-startrk-ng', 'Glioblastoma (trial diagnosis)', 'clinical_treatment_observation', 'Figure 2B, ARHGEF2::NTRK1 row and response-marker legend')
add('MAP3K8::GNG2', 'fusion_architecture', 'The MAP3K8::GNG2 spitzoid melanoma retained the MAP3K8 kinase region and replaced its terminal regulatory exon. Fusion protein and phosphorylated MEK were detected in tumor tissue. The study’s separate truncated-MAP3K8 transformation assay is not an exact-partner fusion assay.',
    'actionable-map3k8', 'Spitzoid melanoma', 'predicted_architecture', 'Main text molecular characterization; Figure 2B,D–E; Figure 3D tests truncation')
add('MAP3K8::GNG2', 'clinical_evidence', 'An adolescent with MAP3K8::GNG2 spitzoid melanoma initially improved on trametinib, then had a mixed response and cardiac toxicity; treatment was withdrawn. Disease later progressed despite further therapies. Increased fusion copy number and expression at relapse were associated findings, not a proven resistance mechanism.',
    'actionable-map3k8', 'Spitzoid melanoma', 'case_response', 'Main text treatment history; Figure 1C–D and Extended Data 3')
for label in ['MAP3K8::STX7', 'MAP3K8::SVIL']:
    add(label, 'independent_observation', label + ' was identified in the primary melanocytic-tumor series. This supports occurrence in that setting; pooled partner frequencies across studies and generic MAP3K8 truncation experiments do not establish an independent exact-partner drug response.',
        'actionable-map3k8-series', 'MAP3K8-rearranged melanocytic tumor', 'cohort_detection', 'Results/discussion: 3′ partners identified in current series versus previous studies')
add('HIP1::MET', 'independent_observation', 'HIP1::MET was reported in an infant-type hemispheric glioma in the 2024 MET study. The capmatinib and radiotherapy experiments used TFG::MET and TRIM24::MET models; their efficacy is not direct HIP1::MET treatment evidence.',
    'actionable-met-2024', 'Infant-type hemispheric glioma', 'cohort_detection', 'Results and Figure 1C; model identities in Results and Discussion')
add('GTF2I::BRAF', 'independent_observation', 'GTF2I::BRAF was detected in a metastatic melanoma of unknown primary in the Ross series. Patient age was unavailable. This adds an occurrence observation but does not establish an adult case, exact-partner transformation or drug response.',
    'adult-ross-2016', 'Melanoma of unknown primary', 'cohort_detection', 'Table 1, case 51, age N/A')
for label in ['ZC3HAV1::ABL2', 'SSBP2::PDGFRB', 'PPFIBP1::JAK2', 'STRN3::JAK2', 'TPR::JAK2']:
    add(label, 'independent_observation', label + ' was identified in the Ph-like ALL kinase-fusion series. Its inclusion beside a kinase-class inhibitor in Table 1 establishes neither a patient response nor an exact-partner functional assay.',
        'actionable-phlike-2014', 'Ph-like B-lymphoblastic leukemia', 'cohort_detection', 'Table 1; Results and Figure 3 distinguish functionally tested constructs')

save(CUR / 'review-cohort-z-actionable.json', fragment)
progress = load(CUR / 'cohort-significance-review.json')
for e in progress['entries']:
    if e['label'] not in patches: continue
    p = patches[e['label']]
    levels = {s['evidence_type'] for s in p['added_sections']}
    e['review_status'] = ('experimental_function_reviewed' if 'experimental_function' in levels else
                          'clinical_outcome_reviewed' if levels & {'case_response','clinical_treatment_observation'} else 'additional_primary_occurrence_reviewed')
    e['biological_significance'] = 'supported_experimental_function' if 'experimental_function' in levels else 'no_exact_partner_functional_upgrade'
    e['clinical_significance'] = ('treatment_documented_without_confirmed_objective_response' if e['label'] == 'ARHGEF2::NTRK1' else
                                  'preclinical_drug_sensitivity_only' if e['label'] in ['CCDC88A::ALK', 'CLIP1::ROS1'] else
                                  'pair_specific_clinical_outcome' if 'case_response' in levels else 'no_new_patient_treatment_or_prognostic_claim')
    e['reviewed_source_ids'] = sorted({sid for s in p['added_sections'] for sid in s['source_ids']})
    e['limits'] = 'Claims restricted to named tumor/model and tested variant; source cohorts may overlap. No new prognostic or regulatory eligibility claim.'
# Explicit failed-lead adjudications remain OPEN for alternative exact-pair primary evidence.
failed = {}
for partner in ['ANTXR1','EML4','JAKMIP2','MBNL1','NRF1','PID1','RNF130','TNS3']:
    failed[partner+'::BRAF'] = ('adult-ross-2016', 'Main Table 1 and body do not establish this exact pair; other BRAF partners and responses cannot be transferred.')
for partner in ['BCAS1','ERC2','FYCO1','PID1']:
    failed[partner+'::RAF1'] = ('adult-raf1-melanoma', 'Named recurrent partners in the primary Results do not include this pair; no exact-pair function or response added.')
for partner in ['HNRNPA2B1','KLHL7','TSPAN12']:
    failed[partner+'::MET'] = ('https://doi.org/10.1038/nm.4204', 'Primary manuscript reports TFG::MET, CLIP2::MET and PTPRZ1::MET, not this pair; the treated patient had PTPRZ1::MET.')
for e in progress['entries']:
    if e['label'] in failed:
        src, note = failed[e['label']]
        e['review_status'] = 'lead_not_supportive_exact_pair_open'
        e['lead_adjudication'] = {'reviewed_on': DATE, 'source': src, 'finding': note, 'scope': 'Named lead only; not evidence that this fusion lacks significance.'}
    if e['label'] in patches or e['label'] in failed: e['latest_review_pass'] = 'actionable-priority-2026-11-28'
    genes=set(e['label'].split('::'))
    e['review_priority'] = 'kinase_or_therapeutic_signaling' if genes & set('ALK ROS1 NTRK1 NTRK2 NTRK3 RET MET FGFR1 FGFR2 FGFR3 BRAF RAF1 MAP3K8 ABL1 ABL2 PDGFRB FLT3 JAK2'.split()) else 'other_biological_or_diagnostic'
counts=collections.Counter(e['review_status'] for e in progress['entries'])
progress['status_counts']=dict(sorted(counts.items()))
progress['primary_occurrence_or_function_reviewed']=sum(counts[x] for x in ['experimental_function_reviewed','clinical_outcome_reviewed','additional_primary_occurrence_reviewed'])
progress['experimental_function_supported']=counts['experimental_function_reviewed']
progress['remaining_exact_claim_review']=196-progress['primary_occurrence_or_function_reviewed']
closed={'experimental_function_reviewed','clinical_outcome_reviewed','additional_primary_occurrence_reviewed'}
progress['open_review_queue']=[e['label'] for e in sorted(progress['entries'], key=lambda e:(e['review_priority']!='kinase_or_therapeutic_signaling',e['label'])) if e['review_status'] not in closed]
progress['latest_pass']={'id':'actionable-priority-2026-11-28','added_primary_review_entries':len(patches),'added_claims':len(fragment['decisions']),
                         'unsupportive_leads_still_open':len(failed), 'new_entry_count':0,
                         'limits':'A failed named lead remains in the open queue; it is not a negative biological finding. Clinical outcome review includes documented treatment without a confirmed response.'}
save(CUR / 'cohort-significance-review.json', progress)
print(json.dumps(progress['latest_pass'],indent=2)); print(progress['status_counts']);print('Remaining',progress['remaining_exact_claim_review'])
