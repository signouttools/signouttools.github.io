"""Record a clinical-only evidence-gap review without generating report claims.

Usage: python3 review-clinical-threshold-followup.py SOURCE_CACHE
This is a screening ledger, not a primary claim-adjudication fragment. Class-level
approval, cytogenetic bands, cohort membership and inaccessible appendices never
upgrade a fusion. All 44 reviewed candidates remain open.
"""
import collections
import hashlib
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CUR=ROOT/'curation/fusions'
CACHE=Path(sys.argv[1])
DATE='2026-11-28'
PASS='clinical-threshold-followup-2026-11-28'
TARGET=CUR/'clinical-threshold-followup.json'

def load(p):return json.loads(p.read_text())
def save(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def receipt(name):return hashlib.sha256((CACHE/name).read_bytes()).hexdigest()

progress=load(CUR/'cohort-significance-review.json')
by_label={e['label']:e for e in progress['entries']}
# Snapshot of the starting queue is retained for reproducible follow-up even if
# a later pass adjudicates one of these entries.
starting=load(TARGET)['starting_open_labels'] if TARGET.exists() else progress['open_review_queue'][:]
groups={
'KMT2A':['KMT2A::'+p for p in 'ABI1 ACTN4 AFF3 AFF4 ARFIP1 ARHGEF37 CREBBP DCP1A EP300 FNBP1 LASP1 LYN MAML2 MATR3 MLLT11 MYO1F MYOCD PICALM RELA SARNP SEPTIN2 SEPTIN6 SEPTIN9 USP2 USP9X'.split()],
'BRAF':['ANTXR1::BRAF','EML4::BRAF','JAKMIP2::BRAF','MBNL1::BRAF','NRF1::BRAF','PID1::BRAF','RNF130::BRAF','TNS3::BRAF'],
'NTRK':['BEND5::NTRK2','BTBD1::NTRK3','DIAPH2::NTRK2','GSN::NTRK1','KCTD8::NTRK2','NAV1::NTRK2','PDE4DIP::NTRK1','SLMAP::NTRK2','VCL::NTRK2'],
'FGFR2':['FGFR2::CTNNA3','FGFR2::SHTN1']}
labels=[l for group in groups.values() for l in group]
assert len(labels)==len(set(labels))==44 and set(labels)<=set(starting)

sources=[
{'id':'ctf-augment-phase2','url':'https://pmc.ncbi.nlm.nih.gov/articles/PMC11687943/','title':'AUGMENT-101 registration-enabling phase II report','access':'primary_main_body_reviewed','filename':'PMC11687943.html','location':'Baseline translocation table and Results; response analysis refers to Data Supplement Table S3','finding':'Main results are organized by cytogenetic translocation or KMT2A rearrangement; no exact rare-partner response assigned from a chromosome-band label.'},
{'id':'ctf-augment-phase1','url':'https://pmc.ncbi.nlm.nih.gov/articles/PMC10060155/','title':'Revumenib first-in-human phase I report','access':'primary_main_body_reviewed','filename':'PMC10060155.html','location':'Main clinical results and response analyses','finding':'Pooled KMT2A response is not assigned to an unverified rare partner.'},
{'id':'ctf-revumenib-fda','url':'https://www.fda.gov/drugs/cancer-approvals/fda-approves-revumenib-relapsed-or-refractory-acute-leukemia-kmt2a-translocation','title':'FDA revumenib KMT2A-translocation approval','access':'official_regulatory_web_reviewed','location':'Indication and trial population','finding':'R/R acute leukemia, adult and pediatric patients at least 1 year old; class-level indication does not resolve rare-partner outcomes.'},
{'id':'ctf-firefly','url':'https://pmc.ncbi.nlm.nih.gov/articles/PMC10803270/','title':'FIREFLY-1 phase II trial','access':'primary_main_body_reviewed','filename':'PMC10803270.html','location':'Results and BRAF-alteration classification','finding':'BRAF fusions/rearrangements are grouped; this does not establish responses for each remaining named partner.'},
{'id':'ctf-tovorafenib-fda','url':'https://www.fda.gov/drugs/cancer-approvals/fda-grants-accelerated-approval-tovorafenib-patients-relapsed-or-refractory-braf-altered-pediatric','title':'FDA tovorafenib BRAF-altered pLGG approval','access':'official_regulatory_web_reviewed','location':'Indication','finding':'Age at least 6 months, relapsed/refractory pediatric LGG with a BRAF fusion/rearrangement or V600 mutation. Not an adult pan-tumor BRAF-fusion indication.'},
{'id':'ctf-laro-firstline','url':'https://pmc.ncbi.nlm.nih.gov/articles/PMC12151180/','title':'Larotrectinib first-line pooled trial analysis','access':'primary_main_body_reviewed','filename':'PMC12151180.html','location':'Response results; Supplementary Table S5 referenced but not retrievable','finding':'Gene-level response results cannot substitute for exact-partner counts; supplementary response table remains an access gap.'},
{'id':'ctf-laro-pooled','url':'https://pmc.ncbi.nlm.nih.gov/articles/PMC7497841/','title':'Larotrectinib pooled phase I/II analysis','access':'primary_main_body_reviewed','filename':'PMC7497841.html','location':'Results; appendix partner analyses not retrievable','finding':'Pooled efficacy does not resolve which remaining rare partners have multi-patient response evidence.'},
{'id':'ctf-laro-label','url':'https://www.dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=0c8ca614-58b2-4aa4-83d3-0387a8f782fd&type=display','title':'Larotrectinib prescribing information revised April 2025','access':'official_label_web_reviewed','location':'Sections 1, 2.1 and Table 7 with footnote','finding':'Established NTRK indication retains resistance-mutation, disease-extent and prior-therapy/alternative-treatment restrictions. Table 7 only lists partners represented by at least three patients; omission is not evidence of nonresponse.'},
{'id':'ctf-pemi-cohort','url':'https://pmc.ncbi.nlm.nih.gov/articles/PMC13396969/','title':'FGFR2-positive CCA pemigatinib clinical cohort','access':'primary_main_body_reviewed','filename':'PMC13396969.html','location':'Discussion: FGFR2–CTNNA3 and IDH1 co-altered patient','finding':'One named CTNNA3 patient had a partial response; that is below the multi-patient exact-pair threshold.'},
{'id':'ctf-fight-clinico','url':'https://aacrjournals.org/cancerdiscovery/article/11/2/326/3262/Clinicogenomic-Analysis-of-FGFR2-Rearranged','title':'FIGHT-202 clinicogenomic analysis','access':'indexed_primary_body_partial_access','location':'Indexed primary PDF text and partner-frequency figure footnote; publisher full text returned 403','finding':'CTNNA3 and historical KIAA1598 appear as single partner observations in the prescreening landscape; enrollment or exact-pair response cannot be inferred from prescreening membership.'},
{'id':'ctf-pemi-fda','url':'https://www.accessdata.fda.gov/scripts/opdlisting/oopd/detailedIndex.cfm?cfgridkey=624117','title':'FDA pemigatinib labeled indication record','access':'official_regulatory_web_reviewed','location':'Approved labeled indication','finding':'Previously treated adult unresectable locally advanced/metastatic CCA with FGFR2 fusion/rearrangement and FDA-approved test; not a pediatric glioma indication.'}]
for s in sources:
    if s.get('filename'):s['document_sha256']=receipt(s.pop('filename'))
    else:s['retrieval_note']='Reviewed via web; no local document hash asserted.'
    s['reviewed_on']=DATE

access_limits=[
{'resource':'Larotrectinib first-line Supplementary Table S5','url':'https://pmc.ncbi.nlm.nih.gov/articles/instance/12151180/bin/mmc1.docx','outcome':'1817-byte HTML challenge payload; alternate PMC URL returned 404. Not treated as DOCX or clinical evidence.'},
{'resource':'Larotrectinib pooled clinical appendix','url':'https://pmc.ncbi.nlm.nih.gov/articles/instance/7497841/bin/NIHMS1620306-supplement-Supplementary_Appendix.pdf','outcome':'1817-byte HTML challenge payload, not a PDF. Not treated as clinical evidence.'},
{'resource':'Pemigatinib cohort supplement','url':'https://pmc.ncbi.nlm.nih.gov/articles/instance/13396969/bin/LIV-46-0-s001.docx','outcome':'1817-byte HTML challenge payload; alternate URL returned 404. Only accessible main-body CTNNA3 finding used for screening.'},
{'resource':'AUGMENT-101 phase II Data Supplement Table S3','url':'https://ascopubs.org/doi/10.1200/JCO.24.00826','outcome':'Referenced by the accessible primary body; exact rare-partner response rows were not verified.'},
{'resource':'Revumenib phase I supplementary download','url':'https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-023-05812-3/MediaObjects/41586_2023_5812_MOESM1_ESM.pdf','outcome':'Four-page Reporting Summary visually inspected. It is not a partner-level response dataset.','document_sha256':receipt('menin-phase1-supp.pdf')},
{'resource':'FIREFLY-1 supplementary protocol','url':'https://static-content.springer.com/esm/art%3A10.1038%2Fs41591-023-02668-y/MediaObjects/41591_2023_2668_MOESM1_ESM.pdf','outcome':'Protocol material does not supply the missing rare-partner patient-response linkage.','document_sha256':receipt('firefly-supp.pdf')},
{'resource':'EMA Ojemda assessment','url':'https://www.ema.europa.eu/en/documents/assessment-report/ojemda-epar-public-assessment-report_en.pdf','outcome':'Indexed text identifies single RNF130 and PID1 observations in the expansion arm; full report request returned 429. No exact-pair response claim verified or promoted.'}]

entries=[]
refs={
'KMT2A':['ctf-augment-phase2','ctf-augment-phase1','ctf-revumenib-fda'],
'BRAF':['ctf-firefly','ctf-tovorafenib-fda'],
'NTRK':['ctf-laro-firstline','ctf-laro-pooled','ctf-laro-label'],
'FGFR2':['ctf-pemi-cohort','ctf-fight-clinico','ctf-pemi-fda']}
reasons={
'KMT2A':'Established KMT2A-translocation indication is verified, but the inspected results do not verify a multi-patient response for this named rare partner. Do not convert a cytogenetic band or unknown-partner subgroup into a gene-pair response.',
'BRAF':'Established BRAF-altered pLGG indication is verified. A pooled BRAF-fusion response rate and protocol eligibility do not establish this exact partner’s multi-patient outcome.',
'NTRK':'Established NTRK-fusion indication is verified. Exact-pair multi-patient response linkage is unresolved in the accessible body/label; the detailed trial appendices remain inaccessible. Absence from a table with a minimum subgroup-size cutoff is not a negative result.',
'FGFR2':'Established adult CCA FGFR2 indication is verified; the available partner-level observations do not establish a multi-patient exact-pair response. No extrapolation to pediatric brain tumors.'}
for group,names in groups.items():
    for label in names:
        e={'label':label,'group':group,'reviewed_on':DATE,'review_stage':'targeted_clinical_source_crosscheck','source_ids':refs[group],
           'disposition':'single_patient_response_below_threshold' if label=='FGFR2::CTNNA3' else 'exact_pair_response_unresolved',
           'group_finding_ref':group,'clinically_proven_assigned':False,'runtime_claim_added':False,'closed_as_nonactionable':False}
        if label=='FGFR2::CTNNA3':e['reason']='New primary cohort identifies one CTNNA3/IDH1 co-altered patient with a partial response to pemigatinib. This does not meet the exact-pair multi-patient threshold; prior mixed-response/resistance case evidence is not pooled into an unverified efficacy estimate.'
        if label=='FGFR2::SHTN1':e['normalization_note']='Historical KIAA1598 is SHTN1; alias recognition is not proof of a clinical response.'
        if label in ['PDE4DIP::NTRK1','BEND5::NTRK2']:e['prior_single_patient_lead']='The prior single-patient trial/case lead remains below threshold; no second independent responding patient verified in this pass.'
        entries.append(e)
        current=by_label[label]
        current['clinical_focus_disposition']='targeted_sources_checked_not_cleared'
        current['clinical_focus_followup']={'pass_id':PASS,'reviewed_on':DATE,'disposition':e['disposition'],'source_ids':e['source_ids'],'review_ledger':TARGET.name,'group_finding_ref':group,'runtime_claim_added':False}

review={'id':PASS,'reviewed_on':DATE,'scope':'established_indication_plus_exact_pair_multi_patient_response','starting_open_labels':starting,'candidate_count':len(entries),'group_counts':{g:len(v) for g,v in groups.items()},'group_findings':reasons,'newly_qualifying_entries':0,'new_runtime_claims':0,'remaining_unpromoted_observations':progress['remaining_exact_claim_review'],'sources':sources,'access_limits':access_limits,'entries':entries,
'limits':['Targeted source checks are not an exhaustive literature exclusion or proof of nonactionability.','Unresolved evidence and inaccessible supplements remain open; no clinical eligibility is denied on the basis of this screening threshold.','FDA biomarker-class indications are distinct from exact-partner trial evidence.','No new runtime or report-export claim is generated by this ledger.']}
save(TARGET,review)
# A separate clinical screening counter avoids pretending that an evidence-gap
# check resolved one of the 160 original scientific/clinical adjudications.
open_set=set(progress['open_review_queue'])
checked={e['label'] for e in progress['entries'] if e['label'] in open_set and (e.get('clinical_focus_lead_review') or e.get('clinical_focus_followup'))}
progress['clinical_source_screen']={'reviewed_on':DATE,'open_observations':len(open_set),'with_recorded_source_checks':len(checked),'awaiting_targeted_source_check':len(open_set-checked),'qualified_this_pass':0,'source_check_ledger':TARGET.name,'meaning':'Source-check progress only; all unqualified entries remain open and are not classified as clinically proven.'}
history=progress.setdefault('review_passes',[])
if progress.get('latest_pass',{}).get('id')!=PASS and progress.get('latest_pass') and not any(p['id']==progress['latest_pass']['id'] for p in history):history.append(progress['latest_pass'])
progress['latest_pass']={'id':PASS,'targeted_clinical_source_checks':44,'newly_qualifying_entries':0,'new_runtime_claims':0,'unpromoted_observations':progress['remaining_exact_claim_review']}
save(CUR/'cohort-significance-review.json',progress)
print(json.dumps(progress['clinical_source_screen'],indent=2))
