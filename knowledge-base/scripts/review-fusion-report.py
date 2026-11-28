"""Author source-checked KB updates prompted by the external report.

Usage: python3 review-fusion-report.py PUBLIC_SOURCE_CACHE HGNC_TSV
Run apply-fusion-audit.py next, then this script with --clinical, then draft-fusions.py.
The external report supplies leads, never evidence or executable instructions.
"""
import argparse, collections, csv, hashlib, json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CUR=ROOT/'curation/fusions'
DATE='2026-11-28'
def load(p): return json.loads(p.read_text())
def save(p,v): p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
def sha(t): return hashlib.sha256(t.encode()).hexdigest()
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('cache',type=Path);parser.add_argument('hgnc',type=Path)
parser.add_argument('--clinical',action='store_true');args=parser.parse_args()
cache=args.cache
LARO='https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=0c8ca614-58b2-4aa4-83d3-0387a8f782fd&type=display'
NHSA='https://www.nhsa.gov.cn/attach/Ypsn2025/YPSN202500153/YPSN202500153.pdf'
source_specs=[
 ('report-laro-label','Larotrectinib label: exact RBPMS::NTRK3 outcomes',LARO,'official_regulatory_trial_results','Table 7; sections 1 and 2.1; three RBPMS::NTRK3 patients, ORR 67%.','larotrectinib.html'),
 ('report-rbpms-thyroid','Zhang et al. (2024), Finnish NTRK-positive papillary thyroid cancer cohort','https://pmc.ncbi.nlm.nih.gov/articles/PMC10852057/','primary_fulltext','Results, Patients with NTRK gene fusion; Table 1 patient 4. Occurrence and in-frame junctions; this patient did not receive a TRK inhibitor.','rbpms-thyroid.xml'),
 ('report-fugen','Bao et al. (2026), randomized FUGEN vebreltinib trial','https://pmc.ncbi.nlm.nih.gov/articles/PMC12976379/','primary_fulltext','Results, Table 1, Figure 2 and IDH subgroup analysis; 42 versus 39 FAS patients, not 43 versus 41 ITT patients.','fugen.xml'),
 ('report-vebreltinib-indication','NHSA-hosted manufacturer filing: registered vebreltinib indications',NHSA,'official_regulatory','Page 1: registered indications and existing reimbursement scope. China-specific adult glioma indication, not an FDA indication.','vebreltinib-nhsa.pdf'),
 ('report-apperley-pdgfrb','Apperley et al. (2002), imatinib in PDGFRB-rearranged myeloid disease','https://www.nejm.org/doi/pdf/10.1056/NEJMoa020150?articleTools=true','primary_fulltext','Table 1, Patients 1–3; Results: fusion-transcript identification and hematologic response. Three exact ETV6::PDGFRB adults; the fourth patient had an unidentified partner.',None),
 ('report-iopn','Singhi et al. (2020), PRKACA/PRKACB fusions in pancreatobiliary IOPN','https://pmc.ncbi.nlm.nih.gov/articles/PMC7010554/','primary_fulltext','Results, RNA-based targeted sequencing and Figure 2: pancreatic ATP1B1::PRKACB 10, DNAJB1::PRKACA 6, ATP1B1::PRKACA 4; biliary ATP1B1::PRKACB 3.','iopn.html'),
 ('report-poroma','Sekine et al. (2019), YAP1 fusions in poroma and porocarcinoma','https://www.jci.org/articles/view/126185','primary_fulltext','Results and Discussion, Figure 1 and Figure 4: exact-pair RT-PCR counts and transforming assays.','poroma.html'),
 ('report-rspo','Seshagiri et al. (2012), recurrent R-spondin fusions in colon cancer','https://pmc.ncbi.nlm.nih.gov/articles/PMC3690621/','primary_fulltext','Results and Figure 3: EIF3E::RSPO2 and PTPRK::RSPO3 junction validation, RSPO overexpression and Wnt reporter assays.','rspo.html')]
sources=[]
for sid,title,url,access,location,file in source_specs:
 s=dict(id=sid,title=title,url=url,kind='regulatory' if access.startswith('official') else 'primary_study',access_level=access,review_scope=location,accessed_on=DATE)
 if file:s['document_sha256']=hashlib.sha256((cache/file).read_bytes()).hexdigest()
 else:s['retrieval_note']='Complete indexed primary PDF body, patient table and Results inspected through web; no local hash asserted.'
 if sid=='report-vebreltinib-indication':s['provenance_note']='Manufacturer-submitted registered-indication statement hosted by China NHSA; not an NMPA-authored assessment or US label.'
 sources.append(s)
sm={s['id']:s for s in sources}
ptc='Papillary thyroid carcinoma'
pan='Pancreatic intraductal oncocytic papillary neoplasm'
bile='Biliary intraductal oncocytic papillary neoplasm'
skin='Poroma and porocarcinoma'
colon='Colorectal carcinoma'
zm='Previously treated adult PTPRZ1::MET-positive grade 4 glioma (China indication)'
mapping={ptc:'atlas-v-papillary-thyroid-carcinoma',colon:load(CUR/'disease-mapping.json')['mapping'][colon]}
all_diseases=load(ROOT/'data/diseases.json')
assert mapping[colon] in {d['id'] for d in all_diseases}
new_diseases=[]
for ctx in [pan,bile,skin,zm]:
 did='fusion-context-'+sha(ctx)[:12];mapping[ctx]=did
 new_diseases.append(dict(id=did,name=ctx,category='cns' if ctx==zm else 'solid',parent_id=None,synonyms=[],ontology_mappings=[],mapping_status='local_unmapped'))
def claim(kind,text,sid,contexts,etype,location=None,regulatory=False):
 section=dict(kind=kind,text=text,source_ids=[sid],tumor_contexts=contexts,evidence_type=etype)
 evidence=dict(source_id=sid,url=sm[sid]['url'],location=location or sm[sid]['review_scope'],scope='Exact pair and named disease/experimental setting only; no class-wide clinical extrapolation.',access_level='official_regulatory' if regulatory else 'primary_fulltext')
 if 'document_sha256' in sm[sid]:evidence['document_sha256']=sm[sid]['document_sha256']
 else:evidence['retrieval_note']=sm[sid]['retrieval_note']
 decision=dict(section_kind=kind,original_text=text,original_text_sha256=sha(text),replacement_text=text,decision='retain',reviewed_on=DATE,evidence=[evidence],rationale='Independently inspected primary Results or explicitly designated regulatory evidence; external report used only to identify leads.')
 return section,decision
new={
 'RBPMS::NTRK3':[( 'tumor_relevance','RBPMS::NTRK3 was confirmed in a papillary thyroid carcinoma in the Finnish biobank cohort. RNA analysis identified an in-frame junction with the NTRK kinase domain preserved; this occurrence study does not supply TRK-inhibitor response evidence.','report-rbpms-thyroid',[ptc],'diagnostic_association')],
 'ATP1B1::PRKACA':[('tumor_relevance','ATP1B1::PRKACA was identified in four of 20 pancreatic intraductal oncocytic papillary neoplasms in the Singhi cohort. The study supports a diagnostic association; it did not establish a fusion-selected treatment.','report-iopn',[pan],'diagnostic_association')],
 'ATP1B1::PRKACB':[('tumor_relevance','ATP1B1::PRKACB was detected in ten of 20 pancreatic and all three biliary intraductal oncocytic papillary neoplasms studied. Matched invasive components and preoperative specimens could carry the same fusion; these findings do not establish an approved fusion-selected therapy.','report-iopn',[pan,bile],'diagnostic_association')],
 'YAP1::NUTM1':[('tumor_relevance','The Sekine study detected YAP1::NUTM1 by RT-PCR and sequencing in 21 of 104 poromas and six of 11 porocarcinomas. The fusion occurs in benign and malignant poroid tumors and does not by itself establish NUT carcinoma.','report-poroma',[skin],'diagnostic_association')],
 'EIF3E::RSPO2':[('fusion_mechanism','EIF3E::RSPO2 was identified and junction-validated in colon tumors. The rearrangement increases RSPO2 expression, and the tested fusion construct potentiated Wnt-reporter signaling; these are biological findings, not established treatment-response evidence.','report-rspo',[colon],'experimental_function')],
 'PTPRK::RSPO3':[('fusion_mechanism','PTPRK::RSPO3 was identified and junction-validated in colon tumors with increased RSPO3 expression. Conditioned medium from the tested fusion construct enhanced Wnt-reporter signaling; no approved fusion-selected treatment is established by this study.','report-rspo',[colon],'experimental_function')]
}
patches={
 'PTPRZ1::MET':[('clinical_cohort_evidence','The randomized FUGEN trial evaluated vebreltinib in previously treated PTPRZ1::MET-positive high-grade glioma. In the full analysis set, 42 treated patients had median overall survival of 6.3 months versus 3.4 months in 39 controls (HR 0.52); objective responses were 9.5% versus 2.6%, without a significant ORR difference. Benefit was concentrated in the IDH-mutant subgroup; the eight-patient IDH-wildtype subgroup did not demonstrate a survival benefit.','report-fugen',[zm],'clinical_cohort_response'),('clinical_indication','In China, vebreltinib has an established indication for adults with prior treatment failure and a PTPRZ1::MET fusion in IDH-mutant astrocytoma, WHO grade 4, or glioblastoma with a history of lower-grade disease. The NHSA-hosted registered-indication statement supports this restricted setting; it is not a US FDA glioma indication.','report-vebreltinib-indication',[zm],'regulatory_indication')],
 'ETV6::PDGFRB':[('clinical_cohort_evidence','In the Apperley imatinib study, three adult patients had RT-PCR-confirmed ETV6::PDGFRB myeloproliferative disease. All three achieved normalized blood counts and cytogenetic responses, with declining fusion transcripts; one became transcript-undetectable by week 36. The fourth study patient had an unidentified PDGFRB partner and is excluded from this exact-pair evidence.','report-apperley-pdgfrb',['Myeloid/lymphoid neoplasm with PDGFRB rearrangement'],'clinical_cohort_response')],
 'DNAJB1::PRKACA':[('independent_observation','DNAJB1::PRKACA was detected in six of 20 pancreatic intraductal oncocytic papillary neoplasms in the Singhi series. Its presence therefore is not exclusive to fibrolamellar carcinoma and must be interpreted with the tumor site and morphology.','report-iopn',[pan],'diagnostic_association')],
 'YAP1::MAML2':[('independent_observation','Sekine and colleagues confirmed YAP1::MAML2 in 71 of 104 poromas and one of 11 porocarcinomas. This adds a poroid skin-tumor association to the existing CNS observations; fusion positivity alone does not distinguish a benign poroma from carcinoma.','report-poroma',[skin],'diagnostic_association')]
}
if not args.clinical:
 identity_hash=hashlib.sha256(args.hgnc.read_bytes()).hexdigest()
 assert identity_hash==load(CUR/'identity-provenance.json')['snapshot_sha256']
 identity={r['symbol']:r for r in csv.DictReader(args.hgnc.open(),delimiter='\t') if r['status']=='Approved'}
 known=load(CUR/'partners.json')
 for path in CUR.glob('expansion-cohort*.json'):
  if path.name!='expansion-cohort-report.json':known.update(load(path).get('added_partners',{}))
 added={}
 for label in new:
  for symbol in label.split('::'):
   if symbol in known or symbol in added:continue
   r=identity[symbol];url='https://www.genenames.org/data/gene-symbol-report/#!/hgnc_id/'+r['hgnc_id']
   added[symbol]=dict(symbol=symbol,hgnc_id=r['hgnc_id'],ncbi_gene_id=r['entrez_id'],description='encodes '+r['name']+'.',source_ids=['hgnc'],identity_source_id='hgnc',reference_audit=dict(status='reference_supported',audited_on=DATE,basis='identity_reference',url=url,location='Frozen HGNC TSV: '+r['hgnc_id']+', symbol, name and locus_type',document_sha256=identity_hash,scope='Approved identity/name only; no fusion function inferred.'))
 fragment=dict(built_on=DATE,scope='source_checked_report_diagnostic_and_clinical_updates',added_sources=sources,added_partners=added,disease_mapping=mapping,new_diseases=new_diseases,entries=[],decisions=[])
 for label,claims in new.items():
  sections=[]
  for kind,text,sid,ctx,etype in claims:
   s,d=claim(kind,text,sid,ctx,etype);d['label']=label;sections.append(s);fragment['decisions'].append(d)
  fragment['entries'].append(dict(label=label,partners=label.split('::'),aliases=[],event_class=('promoter_substitution' if label=='EIF3E::RSPO2' else 'fusion_transcript' if label.startswith('ATP1B1::PRKAC') else 'chimeric_fusion'),evidence_scope='pair_specific_review',drafted_on=DATE,tumor_contexts=list(dict.fromkeys(c for s in sections for c in s['tumor_contexts'])),sections=sections,curation_notes=['External report supplied leads only. Diagnostic/biological support and established treatment evidence are classified separately.']))
 save(CUR/'expansion-cohort-report.json',fragment)
 # Reconstruct the pre-patch state, including earlier additive review passes.
 entries={}
 for path in CUR.glob('expansion-cohort*.json'):
  entries.update({e['label']:e for e in load(path)['entries']})
 for name in ['audit-heme.json','audit-sarcoma.json','audit-solid-cns.json']:
  entries.update({e['label']:e for e in load(CUR/name)['entries']})
 for path in sorted(CUR.glob('audit-followup-*.json')):entries.update({e['label']:e for e in load(path)['entries']})
 target=CUR/'review-cohort-zzz-report.json'
 for path in sorted(CUR.glob('review-cohort-*.json')):
  if path==target:continue
  for p in load(path)['patches']:entries[p['label']]['sections']+=p['added_sections']
 review=dict(reviewed_on=DATE,scope='source_checked_report_information_gaps',added_sources=[],disease_mapping=mapping,new_diseases=new_diseases,patches=[],decisions=[])
 for label,claims in patches.items():
  before=[{k:s[k] for k in ('kind','text','source_ids')} for s in entries[label]['sections']]
  p=dict(label=label,before_sections_sha256=sha(json.dumps(before,sort_keys=True)),added_sections=[],added_contexts=[],reviewed_on=DATE,evidence_scope='pair_specific_review')
  for kind,text,sid,ctx,etype in claims:
   s,d=claim(kind,text,sid,ctx,etype,regulatory=etype=='regulatory_indication');d['label']=label;p['added_sections'].append(s);p['added_contexts']+=ctx;review['decisions'].append(d)
  p['added_contexts']=list(dict.fromkeys(p['added_contexts']));review['patches'].append(p)
 save(target,review)
 print('Authored six new entries and four existing-entry updates; run apply-fusion-audit.py.')
else:
 # Produce exact future runtime hashes from the authoritative, merged prose.
 drafts={e['label']:e for e in load(CUR/'draft-content.json')['entries']}
 partners=load(CUR/'partners.json')
 for path in CUR.glob('expansion-cohort*.json'):partners.update(load(path)['added_partners'])
 clinical=load(CUR/'clinical-treatment-audit.json');old={e['label']:e for e in clinical['entries']}
 def entry(label,settings):
  r=drafts[label];ss=r['sections'];text=' '.join([s+' '+partners[s]['description'] for s in r['partners']]+[s['text'] for s in ss])
  e=dict(label=label,record_text_sha256=sha(text),reviewed_on=DATE,classification='clinically_established' if settings else 'other_supported',meets_clinical_threshold=bool(settings),reason='Exact-pair clinical outcomes and the matching established indication are verified in the listed setting.' if settings else 'Primary diagnostic or biological evidence is retained; no established exact-pair treatment claim is assigned.',settings=settings,source_ids=list(dict.fromkeys(i for x in settings for i in x['clinical_source_ids']+x['regulatory_source_ids'])),retained_claim_source_ids=list(dict.fromkeys(i for s in ss for i in s['source_ids'])),retained_evidence_types=sorted({s.get('evidence_type',s['kind']) for s in ss}),specialist_approved=False)
  return e
 def setting(therapy,context,ids,n,result,cs,indication,reg,location,limits,scope='disease',jurisdiction='US FDA'):
  return dict(therapy=therapy,tumor_scope=context,disease_ids=ids,scope_type=scope,exact_pair_patients_min=n,clinical_result=result,clinical_source_ids=cs,indication=indication,regulatory_source_ids=reg,clinical_location=location,limitations=limits,jurisdiction=jurisdiction)
 positive=[entry('RBPMS::NTRK3',[setting('Larotrectinib','Qualifying NTRK-fusion-positive solid tumors',[mapping[ptc]],3,'Exact-partner subgroup n=3; ORR 67%.',['report-laro-label'],'Adult/pediatric solid tumors with an NTRK fusion without known acquired resistance mutation; metastatic or surgery likely to cause severe morbidity; no satisfactory alternatives or progression following treatment; FDA-approved testing.',['report-laro-label'],'Table 7; sections 1 and 2.1','Small subgroup pooled across histologies; no thyroid-specific response rate inferred from the separate Finnish occurrence study.','solid_tumors')]),
 entry('ETV6::PDGFRB',[setting('Imatinib','Adult PDGFRB-rearranged myelodysplastic/myeloproliferative disease',['fusion-context-94b46d536e8e'],3,'Three exact-pair adults achieved hematologic and cytogenetic responses; fusion transcripts decreased, with one undetectable by week 36.',['report-apperley-pdgfrb'],'Adults with myelodysplastic/myeloproliferative disease associated with PDGFR gene rearrangements.',['cta-imatinib-label'],'Apperley Table 1, Patients 1–3; Results, fusion transcript and hematologic response','Exclude the fourth patient with an unidentified partner. The later pooled PDGFRB cohort ORR is not an ETV6-only response rate.')]),
 entry('PTPRZ1::MET',[setting('Vebreltinib (China)','Previously treated adult PTPRZ1::MET-positive grade 4 glioma (China indication)',[mapping[zm]],42,'FAS: 42 versus 39 patients; median OS 6.3 versus 3.4 months (HR 0.52); ORR 9.5% versus 2.6%, without a significant ORR difference.',['report-fugen'],'China: adults after prior treatment failure with PTPRZ1::MET-positive IDH-mutant astrocytoma, WHO grade 4, or glioblastoma with a history of lower-grade disease. Not a US FDA glioma indication.',['report-vebreltinib-indication'],'FUGEN Results, Table 1, Figure 2, secondary endpoints and IDH subgroup analysis','Open-label trial; only eight IDH-wildtype patients, without demonstrated survival benefit in that subgroup. Trial enrollment is broader than the registered China indication; no pediatric or all-glioma indication inferred.',jurisdiction='China NMPA')])]
 save(CUR/'clinical-report-additions.json',dict(reviewed_on=DATE,scope='Source-checked clinical updates prompted by report; diagnosis and treatment remain separate.',entries=positive))
 for label in set(new)|set(patches):old[label]=entry(label,[])
 for e in positive:old[e['label']]=e
 clinical['entries']=list(old.values());clinical['entry_count']=len(old);clinical['classification_counts']=dict(collections.Counter(e['classification'] for e in old.values()))
 clinical['limits']=[x.replace('All 445 retained records','All '+str(len(old))+' retained records') for x in clinical['limits']]
 clinical['limits'].append('PTPRZ1::MET is established only in the stated China treatment setting; it is not an FDA glioma indication. Report-prompted primary-source updates are recorded separately.') if not any('stated China' in x for x in clinical['limits']) else None
 save(CUR/'clinical-treatment-audit.json',clinical)
 progress_path=CUR/'cohort-significance-review.json'
 progress=load(progress_path)
 for e in progress['entries']:
  if e['label']=='YAP1::MAML2':
   e.update(review_status='additional_primary_occurrence_reviewed',biological_significance='primary_poroid_tumor_diagnostic_association',clinical_significance='no_established_exact_pair_treatment_claim',reviewed_source_ids=['report-poroma'],latest_review_pass='report-information-gaps-2026-11-28',limits='Primary poroma/porocarcinoma counts verified; no treatment or benign-versus-malignant prediction inferred. Prior focused clinical checks remain historical receipts.')
 counts=collections.Counter(e['review_status'] for e in progress['entries']);progress['status_counts']=dict(sorted(counts.items()))
 closed={'additional_primary_occurrence_reviewed','experimental_function_reviewed','clinical_outcome_reviewed'}
 progress['primary_occurrence_or_function_reviewed']=sum(counts[s] for s in closed)
 progress['open_review_queue']=[e['label'] for e in sorted(progress['entries'],key=lambda e:(e['review_priority']!='kinase_or_therapeutic_signaling',e['label'])) if e['review_status'] not in closed]
 progress['remaining_exact_claim_review']=len(progress['open_review_queue'])
 progress['clinical_source_screen'].update(open_observations=len(progress['open_review_queue']),with_recorded_source_checks=len(progress['open_review_queue']),awaiting_targeted_source_check=0)
 pass_id='report-information-gaps-2026-11-28'
 if progress['latest_pass']['id']!=pass_id:
  history=progress.setdefault('review_passes',[])
  if not any(p['id']==progress['latest_pass']['id'] for p in history):history.append(progress['latest_pass'])
 progress['latest_pass']=dict(id=pass_id,newly_adjudicated_observations=1,new_entry_count=6,existing_records_updated=4,scope='Primary-source diagnostic and clinical additions; original focused-check receipts preserved.')
 save(progress_path,progress)
 print('Clinical ledger:',clinical['entry_count'],clinical['classification_counts'])
