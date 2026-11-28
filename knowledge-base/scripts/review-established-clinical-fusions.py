"""Add a narrowly scoped clinical cohort review backed by an established indication.

Usage: python3 review-established-clinical-fusions.py SOURCE_CACHE
The cache contains rare-alk-2026.html and rare-alk-supplement.docx.
Ordinary runtime builds read the resulting audited fragment without network access.
"""
import collections
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CUR=ROOT/'curation/fusions'
CACHE=Path(sys.argv[1])
DATE='2026-11-28'
PASS='established-clinical-2026-11-28'
TARGET=CUR/'review-cohort-zz-established-clinical.json'

def load(p):return json.loads(p.read_text())
def save(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def file_sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

# Freeze and check the inspected patient-level source table, not the ambiguous
# abbreviated CLIP summary row or the inconsistent HIP1 frequency denominator.
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
r=ET.fromstring(zipfile.ZipFile(CACHE/'rare-alk-supplement.docx').read('word/document.xml'))
tables=r.findall('.//w:tbl',ns)
rows=[[''.join(c.itertext()).strip() for c in row.findall('w:tc',ns)] for row in tables[2].findall('w:tr',ns)][1:]
observations={}
for label,expected in {'HIP1::ALK':{'PR':5,'SD':1},'CLIP1::ALK':{'CR':1,'PR':2},'DCTN1::ALK':{'PR':2,'SD':1,'PD':1}}.items():
    selected=[row for row in rows if row[0]==label.replace('::','-')]
    if dict(collections.Counter(row[-1] for row in selected))!=expected:raise ValueError('Review changed primary response rows: '+label)
    observations[label]=selected

# Compose prior additive sections explicitly so the DCTN1 follow-up is hash safe.
entries={e['label']:e for e in load(CUR/'expansion-cohort.json')['entries']}
for path in sorted(CUR.glob('review-cohort-*.json')):
    if path==TARGET:continue
    for patch in load(path)['patches']:
        if patch['label'] in entries:entries[patch['label']]['sections']+=patch['added_sections']

policy='New additions require an established biomarker/tumor treatment indication plus exact-pair multi-patient clinical cohort evidence. Isolated case responses, single-patient trial subsets, preclinical studies and transcript occurrence do not qualify for this pass. Approval is biomarker/context-based, not separate approval of every partner or variant.'
cohort_url='https://www.nature.com/articles/s41698-026-01486-y'
supp_url='https://static-content.springer.com/esm/art%3A10.1038%2Fs41698-026-01486-y/MediaObjects/41698_2026_1486_MOESM1_ESM.docx'
label_url='https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/208434s017lbl.pdf'
sources=[{'id':'clinical-rare-alk-2026','title':'Leßmann et al. (2026), multicenter clinical outcomes in rare ALK NSCLC','citation_label':'Rare ALK NSCLC multicenter cohort (2026)','url':cohort_url,'kind':'primary_study','access_level':'primary_fulltext','accessed_on':DATE,'document_sha256':file_sha(CACHE/'rare-alk-2026.html'),'review_scope':'Results and patient-level supplementary table; exact fusion, first TKI and best response. Do not transfer pooled ORR to each pair.','supplement_url':supp_url,'supplement_sha256':file_sha(CACHE/'rare-alk-supplement.docx')},
{'id':'clinical-alectinib-fda-2026','title':'FDA ALECENSA prescribing information, revised August 2026','citation_label':'FDA alectinib prescribing information (August 2026)','url':label_url,'kind':'regulatory','access_level':'official_regulatory','accessed_on':DATE,'review_scope':'Sections 1.2 and 2.1: adult ALK-positive metastatic NSCLC and FDA-approved test requirement. Biomarker indication, not individual partner approval.','retrieval_note':'Official FDA PDF inspected through web; direct download returned 404, so no local document hash is asserted.'}]
fragment={'reviewed_on':DATE,'scope':'established_clinical_actionability_only','clinical_scope_policy':policy,'patches':[],'decisions':[],'added_sources':sources,'disease_mapping':{},'new_diseases':[],
          'source_limits':['The patient-level table lists six HIP1::ALK patients (five PR, one SD); the summary frequency column lists five with ORR 83.3%. Patient rows are retained and no pooled/summary denominator is silently corrected.','The source abbreviates CLIP-ALK in its summary, while the three patient rows explicitly identify CLIP1-ALK.','The source reports DCTN1 exon 5 / ALK exon 2 in one nonresponder; this is retained as reported and not normalized to a canonical kinase-domain breakpoint.'],
          'patient_row_receipts':observations}
mapping=load(CUR/'disease-mapping.json')['mapping'].copy()
for path in list(CUR.glob('expansion-cohort*.json'))+list(CUR.glob('review-cohort-*.json')):
    if path!=TARGET:mapping.update(load(path).get('disease_mapping',{}))
clinical_context='Adult advanced non-small cell lung cancer'
indication_context='Adult ALK-positive metastatic non-small cell lung cancer'
for ctx in [clinical_context,indication_context]:
    if ctx not in mapping:
        did='fusion-context-'+sha(ctx)[:12];mapping[ctx]=did
        fragment['disease_mapping'][ctx]=did
        fragment['new_diseases'].append({'id':did,'name':ctx,'category':'solid','parent_id':None,'synonyms':[],'ontology_mappings':[],'mapping_status':'local_unmapped'})
texts={
'HIP1::ALK':'In the international multicenter advanced-NSCLC cohort, the patient-level supplement lists six HIP1::ALK cases: five partial responses and one stable disease with the first ALK inhibitor received. Treatments included alectinib and brigatinib. These retrospective observations support clinical activity in this tumor setting; they do not establish benefit in pediatric glioma or every fusion variant.',
'CLIP1::ALK':'In the international multicenter advanced-NSCLC cohort, three explicitly named CLIP1::ALK patients responded to their first ALK inhibitor: one complete response with alectinib and two partial responses with lorlatinib. This small retrospective subgroup supports clinical activity in NSCLC, with limited precision for individual drugs and variants.',
'DCTN1::ALK':'The international multicenter advanced-NSCLC cohort included four DCTN1::ALK cases: two partial responses, one stable disease and one progressive disease with the first ALK inhibitor received. This clinical cohort supports activity with heterogeneous outcomes; the separate inflammatory-myofibroblastic-tumor trial response is not an NSCLC response estimate.'}
for label,text in texts.items():
    before=[{k:s[k] for k in ('kind','text','source_ids')} for s in entries[label]['sections']]
    p={'label':label,'before_sections_sha256':sha(json.dumps(before,sort_keys=True)),'added_sections':[],'added_contexts':[clinical_context,indication_context],'reviewed_on':DATE,'evidence_scope':'pair_specific_review'}
    fragment['patches'].append(p)
    claims=[('clinical_cohort_evidence',text,'clinical-rare-alk-2026',clinical_context,'clinical_cohort_response','primary_fulltext','Results: treatment outcome; patient-level supplementary table, exact fusion/drug/best-response rows'),
            ('clinical_indication','Alectinib has an FDA indication for adults with ALK-positive metastatic NSCLC detected by an FDA-approved test. This indication is based on ALK positivity and the clinical setting; it is not a separate approval of '+label+' or an indication for pediatric brain tumors.','clinical-alectinib-fda-2026',indication_context,'regulatory_indication','official_regulatory','Sections 1.2 and 2.1, adult metastatic NSCLC indication and patient selection')]
    for kind,prose,sid,ctx,etype,access,location in claims:
        p['added_sections'].append({'kind':kind,'text':prose,'source_ids':[sid],'tumor_contexts':[ctx],'evidence_type':etype})
        evidence={'source_id':sid,'url':next(s['url'] for s in sources if s['id']==sid),'location':location,'access_level':access,'scope':'Exact clinical setting only; no gene-family extrapolation or partner-specific FDA approval asserted.'}
        if access=='primary_fulltext':evidence.update({'document_sha256':file_sha(CACHE/'rare-alk-2026.html'),'supplement_url':supp_url,'supplement_sha256':file_sha(CACHE/'rare-alk-supplement.docx')})
        else:evidence['retrieval_note']='Official FDA prescribing-information PDF body inspected through web.'
        fragment['decisions'].append({'label':label,'section_kind':kind,'original_text':prose,'original_text_sha256':sha(prose),'replacement_text':prose,'decision':'retain','reviewed_on':DATE,'evidence':[evidence],'rationale':policy})
save(TARGET,fragment)
progress=load(CUR/'cohort-significance-review.json')
for e in progress['entries']:
    if e['label'] in texts:
        e.update({'review_status':'clinical_outcome_reviewed','clinical_significance':'established_alk_nsclc_indication_with_exact_pair_multicenter_responses','biological_significance':'no_new_functional_claim','reviewed_source_ids':[s['id'] for s in sources],'latest_review_pass':PASS,'limits':'Clinically established ALK-positive NSCLC treatment setting with a small exact-partner cohort. Not a separate partner-specific approval; no transfer to pediatric CNS tumors.'})
    e['clinical_focus_disposition']='qualifying_multicenter_evidence_integrated' if e['label'] in texts else 'awaiting_established_clinical_evidence_review'
# Preserve researched leads without promoting single-patient or preclinical findings.
leads={
'SQSTM1::ALK':('https://pmc.ncbi.nlm.nih.gov/articles/PMC11623360/','Isolated alectinib case response; does not qualify for the narrowed multi-patient clinical threshold.'),
'SSBP2::FLT3':('https://pmc.ncbi.nlm.nih.gov/articles/PMC13197295/','Single patient receiving gilteritinib with chemotherapy then transplant; no clinical promotion in this pass.'),
'NRF1::BRAF':('https://pmc.ncbi.nlm.nih.gov/articles/PMC6549557/','Single trametinib case with transient response, toxicity and later progression; remains open under the clinical threshold.'),
'KIAA1217::RET':('https://www.oncotarget.com/article/9137/text/','Direct experimental function and drug sensitivity; no exact-pair multi-patient clinical outcome established in the inspected study.'),
'PDE4DIP::NTRK1':('https://pmc.ncbi.nlm.nih.gov/articles/PMC6263791/','Exact-pair response in one SCOUT trial patient; NTRK class indication established, but a single-patient partner subset is below this pass’s stricter multi-patient threshold. This does not deny biomarker-based eligibility.'),
'BEND5::NTRK2':('https://pmc.ncbi.nlm.nih.gov/articles/PMC12188291/','Single postoperative larotrectinib case; disease control after resection is not a multi-patient response study.'),
'FGFR2::SHTN1':('https://pmc.ncbi.nlm.nih.gov/articles/PMC12768439/','Proposed fusion-activation model supported by native Shootin1 oligomerization; not clinically validated fusion treatment evidence.'),
'FGFR2::CTNNA3':('https://pmc.ncbi.nlm.nih.gov/articles/PMC11900356/','Individual FGFR inhibitor course with stable disease/mixed response and progression; functional models used FGFR2::BICC1, not CTNNA3.'),
'RAB10::ALK':('https://pmc.ncbi.nlm.nih.gov/articles/PMC7938725/','Gastric-cancer patient declined ALK inhibitors. A different DNA ALK-RAB10 lung case (PMC9439748) expressed EML4::ALK on RNA testing; its response is not RAB10::ALK evidence.'),
'SPTBN1::ALK':('https://pmc.ncbi.nlm.nih.gov/articles/PMC4974806/','Single crizotinib nonresponse with concomitant MET/HER2 abnormalities; no multi-patient efficacy conclusion.'),
'VCL::RET':('https://doi.org/10.1200/PO-26-00232','New 2026 infant case identified, but full treatment report access limited; isolated case is below the narrowed threshold.')}
for e in progress['entries']:
    if e['label'] in leads:
        url,note=leads[e['label']]
        e['clinical_focus_disposition']='lead_checked_below_clinical_threshold_or_access_limited'
        e['clinical_focus_lead_review']={'reviewed_on':DATE,'url':url,'finding':note,'runtime_claim_added':False}
counts=collections.Counter(e['review_status'] for e in progress['entries']);progress['status_counts']=dict(sorted(counts.items()))
closed={'experimental_function_reviewed','clinical_outcome_reviewed','additional_primary_occurrence_reviewed'}
progress['primary_occurrence_or_function_reviewed']=sum(counts[s] for s in closed)
progress['remaining_exact_claim_review']=196-progress['primary_occurrence_or_function_reviewed']
progress['open_review_queue']=[e['label'] for e in sorted(progress['entries'],key=lambda e:(e['review_priority']!='kinase_or_therapeutic_signaling',e['label'])) if e['review_status'] not in closed]
progress['clinical_scope_policy']={'requested_on':DATE,'rule':policy,'applies_to':'This and subsequent additions; prior evidence is not relabeled clinically proven.','qualifying_labels_this_pass':list(texts)}
history=progress.setdefault('review_passes',[])
if progress.get('latest_pass',{}).get('id')!=PASS and progress.get('latest_pass') and not any(p['id']==progress['latest_pass']['id'] for p in history):history.append(progress['latest_pass'])
progress['latest_pass']={'id':PASS,'newly_adjudicated_observations':2,'previously_reviewed_entries_updated':1,'added_claims':6,'below_threshold_or_access_limited_leads':len(leads),'new_entry_count':0}
save(CUR/'cohort-significance-review.json',progress)
print(progress['latest_pass']);print('Remaining exact-claim review',progress['remaining_exact_claim_review'])
