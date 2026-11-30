"""Validate the separate fusion draft corpus and prevent evidence/scope regressions."""
import collections
import hashlib
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def load(path):return json.loads((ROOT/path).read_text())
def check(condition,message):
    if not condition:raise ValueError(message)

index=load('data/fusion-index.json')
audit=load('curation/fusions/audit-decisions.json')
approved_claims={(d['label'],d['section_kind'],d.get('replacement_text') or d['original_text']) for d in audit['decisions'] if d['decision']!='remove'}
sources=load('data/fusion-sources.json')
source_map={s['id']:s for s in sources}
check(len(source_map)==len(sources),'Duplicate source IDs')
for s in sources:
    check(s['url'].startswith('https://'),s['id']+' has invalid URL')
    check(bool(s['review_scope']) and bool(s['access_level']),s['id']+' missing provenance')
records=[load('data/'+path) for path in index['record_files']]
browser=load('data/fusion-browser.json')
check(browser['records']==records,'Runtime browser differs from authoritative records')
check(len({r['id'] for r in records})==len(records),'Duplicate record IDs')
check(len({r['label'] for r in records})==len(records),'Duplicate labels')
check(len(records)==len(index['records']),'Index count mismatch')
check({p.name for p in (ROOT/'data/fusions').glob('*.json')}=={Path(p).name for p in index['record_files']},'Unindexed fusion file')
text_export=(ROOT/'FUSION-DRAFTS.md').read_text()
claims=[]
for r,listing in zip(records,index['records']):
    label=r['label']
    check(r['editorial']['status']=='draft' and r['editorial']['reviewer'] is None,label+' incorrectly promoted')
    check(listing['id']==r['id'] and listing['partners']==r['partners'],label+' index mismatch')
    check(listing['evidence_scope']==r['evidence_scope'],label+' index lost evidence scope')
    check(len(r['partners'])>=2,label+' missing partners')
    check(bool(r['tumor_contexts']),label+' missing tumor scope')
    function_sections=[s for s in r['sections'] if s['kind']=='partner_function']
    check([s['partner'] for s in function_sections]==[p['symbol'] for p in r['partners']],label+' partner sentence mismatch')
    for p in r['partners']:
        if p['symbol']=='TCR loci':
            check(r['event_class']=='regulatory_rearrangement' and p['hgnc_id'] is None,label+' invalid categorical locus')
        else:check(re.fullmatch(r'HGNC:\d+',p['hgnc_id'] or ''),label+' invalid HGNC ID')
    for s in r['sections']:
        check(s['source_ids'] and set(s['source_ids'])<=source_map.keys(),label+' dangling citation')
        check(s['fulltext_audit_status'] in ['primary_fulltext_supported','primary_abstract_supported','official_regulatory_supported','reference_supported'],label+' unaudited claim in runtime')
        check(s.get('evidence_review_status',s['fulltext_audit_status'])==s['fulltext_audit_status'],label+' conflicting legacy evidence status')
        check(s['claim_sha256']==hashlib.sha256(s['text'].encode()).hexdigest(),label+' stale claim hash')
        check(s.get('audit_evidence') and all(e.get('location') and e.get('url') for e in s['audit_evidence']),label+' missing exact evidence location')
        check(all(e.get('source_id') in s['source_ids'] for e in s['audit_evidence']),label+' audit evidence is not in the section citation list')
        if s['kind']!='partner_function':
            check(any(source_map[i]['kind'] not in ['gene_reference','identity_reference'] for i in s['source_ids']),label+' fusion claim supported only by gene identity/function')
            check((label,s['kind'],s['text']) in approved_claims,label+' changed text bypassed source audit')
            if s['fulltext_audit_status']=='primary_fulltext_supported':check(any(e['access_level']=='primary_fulltext' for e in s['audit_evidence']),label+' primary status without primary-body evidence')
            if s['fulltext_audit_status']=='primary_abstract_supported':check(any(e['access_level']=='primary_abstract' for e in s['audit_evidence']),label+' abstract status without primary-abstract evidence')
        claims.append((r['id'],s['kind'],s['claim_sha256']))
    text=' '.join(s['text'] for s in r['sections'])
    check(r['report_comment']['text']==text,label+' report projection mismatch')
    check(r['text_sha256']==hashlib.sha256(text.encode()).hexdigest(),label+' stale report hash')
    check(r['report_comment']['source_ids']==list(dict.fromkeys(i for s in r['sections'] for i in s['source_ids'])),label+' citation union mismatch')
    check('\n## '+label+'\n' in text_export,label+' missing from export')
    check(not re.search(r'context matters|clinical significance depends|interpret.{0,20}context|further studies are needed',text,re.I),label+' generic filler')
queue=load('data/fusion-evidence-review-queue.json')
check(queue['claim_count']==len(claims),'Review queue count mismatch')
check(collections.Counter((c['fusion_id'],c['section_kind'],c['claim_sha256']) for c in queue['claims'])==collections.Counter(claims),'Review queue does not match exact claims')
stats=load('data/fusion-drafting-review.json')
check(stats['total_entries']==len(records),'Coverage count mismatch')
clinical_audit=load('curation/fusions/clinical-treatment-audit.json')
check(load('data/fusion-clinical-audit.json')==clinical_audit,'Published clinical audit is stale')
clinical_by_label={e['label']:e for e in clinical_audit['entries']}
check(set(clinical_by_label)=={r['label'] for r in records},'Clinical audit omitted or duplicated records')
check(len(clinical_by_label)==len(clinical_audit['entries'])==clinical_audit['entry_count'],'Clinical classification count mismatch')
clinical_counts=collections.Counter(e['classification'] for e in clinical_audit['entries'])
check(dict(clinical_counts)==clinical_audit['classification_counts']==stats['clinical_treatment_classifications'],'Clinical classification totals differ')
disease_ids={d['id'] for d in load('data/diseases.json')+load('data/fusion-diseases.json')}
allowed_classes={'clinically_established','limited_clinical','indication_only','other_supported','observation_only'}
for r,listing in zip(records,index['records']):
    e=r['clinical_assessment'];label=r['label']
    check(e==clinical_by_label[label]==listing['clinical_assessment'],label+' clinical audit differs between views')
    check(e['classification'] in allowed_classes,label+' unknown clinical classification')
    check(e['record_text_sha256']==r['text_sha256'],label+' clinical classification bypassed the record hash guard')
    check(e['specialist_approved'] is False,label+' evidence classification became editorial approval')
    check(e['meets_clinical_threshold']==(e['classification']=='clinically_established')==bool(e['settings']),label+' clinical threshold and evidence receipts disagree')
    check(set(e['source_ids'])<=source_map.keys(),label+' missing clinical-audit source')
    expected_ids=list(dict.fromkeys(d for setting in e['settings'] for d in setting['disease_ids']))
    check(r['clinical_disease_ids']==listing['clinical_disease_ids']==expected_ids,label+' clinical tumor scope differs between views')
    for setting in e['settings']:
        check(setting['exact_pair_patients_min']>=2,label+' treatment proof is a single-patient subset')
        check(setting['clinical_result'] and setting['clinical_location'] and setting['indication'],label+' missing exact clinical outcome/indication receipt')
        check(setting['disease_ids'] and set(setting['disease_ids'])<=disease_ids,label+' clinical treatment has an unknown tumor scope')
        check(set(setting['clinical_source_ids']+setting['regulatory_source_ids'])<=set(e['source_ids']),label+' clinical citations differ from audit')
        check(all(source_map[s]['access_level'] in ['primary_fulltext','primary_main_body_web','official_regulatory_trial_results'] for s in setting['clinical_source_ids']),label+' treatment proof relies on a case abstract or class label alone')
        check(all(source_map[s]['access_level'] in ['official_regulatory','official_regulatory_trial_results','official_label_or_approval_excerpt'] for s in setting['regulatory_source_ids']),label+' established indication lacks a regulatory source')
    if e['classification']=='observation_only':check(r['evidence_scope']=='cohort_observation',label+' diagnostic/biological evidence mislabeled as detection only')
for label in ['ALK::BIRC6','EGFR::RAD51','GKAP1::NTRK2','FAM131B::BRAF','KMT2A::ABI1']:
    check(not clinical_by_label[label]['meets_clinical_threshold'],label+' inherited unsupported exact-pair treatment proof')
check(clinical_by_label['ATP1B1::NRG1']['settings'][0]['disease_ids']==['atlas-v-pancreatic-ductal-adenocarcinoma'],'ATP1B1 pancreatic response became lung response')
check(clinical_by_label['NCOA4::RET']['settings'][0]['disease_ids']==['fusion-clinical-other-ret-solid'],'NCOA4 non-lung response became lung response')
original={r['label'] for r in load('inventory/fusion-roster.json')['fusion_candidates']}
written={r['label'] for r in records}
held={r['label'] for r in stats['deferred']}
held.update(r['label'] for r in stats['held_entries'])
check(not (held & written),'Deferred pair received a blurb')
check(original <= written|held,'Unaccounted original pair')
check(stats['original_pairs_not_drafted']==sorted(original-written),'Coverage gaps do not match roster')
check(stats['by_event_class']==dict(collections.Counter(r['event_class'] for r in records)),'Event class counts differ')
if audit.get('followup_passes'):
    targets={e['label'] for e in load('curation/fusions/followup-baseline.json')['entries']}
    assignments=[label for p in audit['followup_passes'] for label in p['labels']]
    check(targets<=set(assignments),'Follow-up omitted a requested target')
    check(len(assignments)==len(set(assignments)),'Follow-up has overlapping entry assignments')
    followup=stats['followup_review']
    check(followup['target_count']==len(targets),'Follow-up target count mismatch')
    check(followup['primary_supported_count']==sum(r['label'] in targets and r['audit']['status']=='primary_fulltext_supported' for r in records),'Follow-up primary evidence count mismatch')
    check(followup['integrated_count']==len(targets & written),'Follow-up integration count mismatch')
manifest=load('data/manifest.json')
check(manifest.get('fusion_index_file')=='fusion-index.json' and manifest.get('fusion_browser_file')=='fusion-browser.json','Fusion corpus not integrated in runtime manifest')
check(manifest.get('fusion_source_file')=='fusion-sources.json' and manifest.get('fusion_disease_file')=='fusion-diseases.json','Fusion runtime references missing')
diseases=load('data/diseases.json')+load('data/fusion-diseases.json');disease_map={d['id']:d for d in diseases}
check(len(disease_map)==len(diseases),'Duplicate runtime disease IDs')
for r in records:
    check(r['disease_ids'] and set(r['disease_ids'])<=disease_map.keys(),r['label']+' unknown disease link')
    check(all(disease_map[i]['category'] not in ['constitutional','mosaic'] for i in r['disease_ids']),r['label']+' inherited disease used as fusion tumor scope')
for d in diseases:
    if d['parent_id']:check(d['parent_id'] in disease_map,d['name']+' missing parent')
expansion_path=ROOT/'curation/fusions/expansion-observations.json'
if expansion_path.exists():
    expansion=json.loads(expansion_path.read_text())
    pairs=expansion['pediatric']['pairs']
    check(len(pairs)==expansion['pediatric']['published_pairs']==272,'Pediatric extraction pair total differs from study')
    check(len({p['label'] for p in pairs})==len(pairs),'Normalized pediatric pair collision')
    additions={p['label']:p for p in pairs if p['disposition']=='new_cohort_observation_draft'}
    observed={r['label']:r for r in records if r['label'] in additions}
    patches={}
    for review_path in sorted((ROOT/'curation/fusions').glob('review-cohort-*.json')):
        for patch in json.loads(review_path.read_text())['patches']:
            combined=patches.setdefault(patch['label'],{'added_contexts':[],'added_sections':[]})
            combined['added_contexts']+=patch['added_contexts']
            combined['added_sections']+=patch['added_sections']
    check(observed.keys()==additions.keys(),'Cohort additions differ from source extraction')
    check(len(observed)==expansion['new_runtime_entries'],'Incorrect expansion count')
    for label,r in observed.items():
        p=additions[label]
        check(r['event_class']=='fusion_transcript',label+' observation incorrectly assumes a protein fusion')
        expected_contexts=list(dict.fromkeys(p['tumor_contexts']+patches.get(label,{}).get('added_contexts',[])))
        check(r['tumor_contexts']==expected_contexts,label+' occurrence tumor scope changed without reviewed addition')
        sections=[s for s in r['sections'] if s['kind']!='partner_function']
        expected_count=1+len(patches.get(label,{}).get('added_sections',[]))
        check(len(sections)==expected_count,label+' observation acquired unreviewed claims')
        s=next(s for s in sections if s['kind']=='tumor_relevance')
        check(s['source_ids']==[p['source_id']],label+' observation was re-sourced')
        check(s['audit_evidence'][0]['source_rows']==[row['row'] for row in p['source_rows']],label+' source row evidence mismatch')
        check(s['audit_evidence'][0]['document_sha256']==expansion['receipts']['pediatric_workbook_sha256'],label+' workbook provenance mismatch')
    wgs=expansion['wgs']
    check(len(wgs['pairs'])==wgs['distinct_directed_pairs']==178,'WGS pair count mismatch')
    check(all(p['report_eligible'] is False for p in wgs['pairs']),'WGS observation incorrectly cleared for report prose')
    check(not any(p.get('source_id')=='van-belzen-2023-wgs' for r in records for s in r['sections'] for p in s.get('audit_evidence',[])),'WGS candidates bypassed review queue')
    check(stats['evidence_scope_counts']['cohort_observation']==sum(r['evidence_scope']=='cohort_observation' for r in records),'Scope statistics mismatch')
adult_path=ROOT/'curation/fusions/expansion-cohort-adult.json'
if adult_path.exists():
    adult=json.loads(adult_path.read_text())
    adult_labels={e['label'] for e in adult['entries']}
    record_map={r['label']:r for r in records}
    check(adult_labels<=record_map.keys(),'Adult additions missing from runtime')
    check(not adult_labels & set(additions),'Adult expansion overwrote a pediatric record')
    check('AGGF1::RAF1' in adult_labels and 'RAF1::AGGF1' not in adult_labels,'Unresolved source orientation became a second entry')
    for label in adult_labels|patches.keys():
        for s in record_map[label]['sections']:
            if s.get('evidence_type'):
                check(s.get('tumor_contexts') and set(s['tumor_contexts'])<=set(record_map[label]['tumor_contexts']),label+' reviewed claim lost tumor/model scope')
                check(s['evidence_type'] in ['cohort_detection','predicted_architecture','experimental_function','case_response','clinical_treatment_observation','clinical_resistance_association','diagnostic_association','clinical_cohort_response','regulatory_indication'],label+' unknown evidence type')
    for label in ['EGFR::RAD51','EGFR::PURB','ZKSCAN1::BRAF']:
        clinical=[s for s in record_map[label]['sections'] if s['kind']=='clinical_evidence']
        check(len(clinical)==1 and clinical[0]['evidence_type']=='case_response',label+' case evidence incorrectly classified')
    check(not any(s['kind']=='fusion_mechanism' for s in record_map['EGFR::PURB']['sections']),'RAD51 transforming experiments transferred to PURB')
    check(not any(s['kind']=='clinical_evidence' for s in record_map['MYO5A::NTRK3']['sections']),'In vitro TRK experiment became a patient-response claim')
    screen=load('curation/fusions/cohort-significance-review.json')
    check(screen['screened_entries']==len(screen['entries'])==196,'Incomplete cohort literature screen')
    check({e['label'] for e in screen['entries']}==set(additions),'Significance screen differs from original cohort additions')
    meis=next(e for e in screen['entries'] if e['label']=='MEIS1::FOXO1')
    check(meis['candidate_pmid'] is None,'Conference volume misparsed as PMID')
    check(all(e['candidate_pmid']!='132' for e in screen['entries']),'Unrelated anesthesia article entered fusion review')
    review_statuses=collections.Counter(e['review_status'] for e in screen['entries'])
    check(dict(review_statuses)==screen['status_counts'],'Review status totals are stale')
    reviewed=sum(review_statuses[s] for s in ['experimental_function_reviewed','clinical_outcome_reviewed','additional_primary_occurrence_reviewed'])
    check(reviewed==screen['primary_occurrence_or_function_reviewed'],'Primary review total is stale')
    if 'remaining_exact_claim_review' in screen:
        check(screen['remaining_exact_claim_review']==196-reviewed,'Open review count includes a non-supportive lead as resolved')
    actionable_path=ROOT/'curation/fusions/review-cohort-z-actionable.json'
    if actionable_path.exists():
        new_review=json.loads(actionable_path.read_text())
        for p in new_review['patches']:
            r=record_map[p['label']]
            check(not any(s['kind'] in ['prognosis','therapeutics'] for s in r['sections']),p['label']+' priority review acquired unreviewed prognosis/regulatory eligibility')
        treatment=next(s for s in record_map['ARHGEF2::NTRK1']['sections'] if s['kind']=='clinical_evidence')
        check(treatment['evidence_type']=='clinical_treatment_observation','Treatment duration became an objective response')
        for label in ['CCDC88A::ALK','CLIP1::ROS1']:
            check(not any(s['kind']=='clinical_evidence' for s in record_map[label]['sections']),label+' entrectinib experiments became patient evidence')
    clinical_path=ROOT/'curation/fusions/review-cohort-zz-established-clinical.json'
    if clinical_path.exists():
        clinical=json.loads(clinical_path.read_text())
        source_lookup={s['id']:s for s in clinical['added_sources']}
        for patch in clinical['patches']:
            label=patch['label']
            check({s['evidence_type'] for s in patch['added_sections']}=={'clinical_cohort_response','regulatory_indication'},label+' clinical-only pass acquired a weaker evidence class')
            check(len(clinical['patient_row_receipts'][label])>1,label+' clinical-only pass relies on a single patient')
            for section in patch['added_sections']:
                expected='official_regulatory' if section['evidence_type']=='regulatory_indication' else 'primary_fulltext'
                check(all(source_lookup[sid]['access_level']==expected for sid in section['source_ids']),label+' regulatory and cohort evidence conflated')
        check(len(screen['open_review_queue'])==len(set(screen['open_review_queue']))==screen['remaining_exact_claim_review'],'Open clinical review queue is stale')
        for entry in screen['entries']:
            if entry.get('clinical_focus_lead_review'):
                check(entry['clinical_focus_lead_review']['runtime_claim_added'] is False,entry['label']+' below-threshold lead incorrectly promoted')
followup_path=ROOT/'curation/fusions/clinical-threshold-followup.json'
if followup_path.exists():
    followup=json.loads(followup_path.read_text())
    entries=followup['entries']
    labels={e['label'] for e in entries}
    source_ids={s['id'] for s in followup['sources']}
    check(len(labels)==len(entries)==followup['candidate_count'],'Clinical source-check ledger has duplicate or stale entries')
    check(labels<=set(followup['starting_open_labels']),'Clinical source check lacks starting-queue provenance')
    check(dict(collections.Counter(e['group'] for e in entries))==followup['group_counts'],'Clinical source-check group totals are stale')
    for e in entries:
        check(set(e['source_ids'])<=source_ids,e['label']+' clinical screen has an unknown source')
        check(e['group_finding_ref'] in followup['group_findings'],e['label']+' clinical screen lost its group finding')
        check(not e['runtime_claim_added'] and not e['clinically_proven_assigned'] and not e['closed_as_nonactionable'],e['label']+' unresolved source check became a clinical conclusion')
    screen=load('curation/fusions/cohort-significance-review.json')
    open_labels=set(screen['open_review_queue'])
    checked={e['label'] for e in screen['entries'] if e['label'] in open_labels and (e.get('clinical_focus_lead_review') or e.get('clinical_focus_followup'))}
    counts=screen['clinical_source_screen']
    check(counts['open_observations']==len(open_labels),'Clinical screen open count is stale')
    check(counts['with_recorded_source_checks']==len(checked),'Clinical source-check total is stale')
    check(counts['awaiting_targeted_source_check']==len(open_labels-checked),'Clinical screen pending count is stale')
completion_path=ROOT/'curation/fusions/clinical-focus-completion.json'
if completion_path.exists():
    completion=json.loads(completion_path.read_text())
    entries=completion['entries']
    labels={e['label'] for e in entries}
    source_ids={s['id'] for s in completion['sources']}
    check(len(labels)==len(entries)==completion['candidate_count']==completion['completed_focused_checks'],'Clinical completion has duplicate, missing or stale entry counts')
    check(labels==set(completion['starting_awaiting_labels']),'Clinical completion differs from its starting queue')
    check(dict(collections.Counter(e['disposition'] for e in entries))==completion['disposition_counts'],'Clinical completion dispositions are stale')
    check(len(source_ids)==len(completion['sources']),'Clinical completion has duplicate source IDs')
    screen=load('curation/fusions/cohort-significance-review.json')
    previous_checked={e['label'] for e in screen['entries'] if e.get('clinical_focus_lead_review') or (e.get('clinical_focus_followup') and e['clinical_focus_followup']['pass_id']!=completion['id'])}
    if screen['latest_pass']['id']==completion['id']:
        check(labels==set(screen['open_review_queue'])-previous_checked,'Clinical completion omitted an awaiting observation')
        check(screen['clinical_source_screen']['awaiting_targeted_source_check']==0,'Completed clinical screen still has unchecked entries')
    for e in entries:
        check(e['finding'] and e['review_stage']=='focused_clinical_check_complete',e['label']+' lost its individual clinical review disposition')
        check(set(e['source_ids'])<=source_ids,e['label']+' completion has an unknown source')
        check(not any(e[k] for k in ['clinically_proven_assigned','runtime_claim_added','closed_as_nonactionable','scientific_exact_claim_review_resolved']),e['label']+' negative screen became an unsupported clinical/scientific conclusion')
        receipt=e['search_receipt']
        check(receipt['provider']=='Europe PMC' and receipt['query'] and receipt['url'].startswith('https://www.ebi.ac.uk/europepmc/'),e['label']+' lost its search provenance')
        check(bool(re.fullmatch('[0-9a-f]{64}',receipt['response_sha256'])),e['label']+' search receipt hash is invalid')
        pages=[r for r in e['supplemental_search_receipts'] if r['role']=='pagination_continuation']
        check(receipt['retrieved_record_count']+sum(r['retrieved_record_count'] for r in pages)==receipt['hit_count'],e['label']+' source query was truncated')
report_review_path=ROOT/'curation/fusions/report-remaining140-review.json'
if report_review_path.exists():
    report=load('curation/fusions/report-remaining140-review.json')
    outcomes=report['entries'];starting=report['starting_expressions']
    check(len(starting)==len(set(starting))==report['starting_expression_count'],'Duplicate or stale report starting queue')
    check({e['report_expression'] for e in outcomes}==set(starting) and len(outcomes)==report['reviewed_expression_count']==len(starting),'Report review omitted or duplicated an expression')
    check(dict(collections.Counter(e['disposition'] for e in outcomes))==report['disposition_counts'],'Report dispositions stale')
    added=[e for e in outcomes if e['disposition']=='added_primary_supported']
    check(len(added)==report['added_entry_count'],'Report added count stale')
    by_label={r['label']:r for r in records}
    for e in outcomes:
        check(len(e['search_receipts'])==2,e['report_expression']+' lost discovery provenance')
        for receipt in e['search_receipts']:
            check(receipt['retrieved_record_count']<=receipt['hit_count'] and re.fullmatch('[0-9a-f]{64}',receipt['response_sha256']),e['report_expression']+' invalid bounded search receipt')
        if e['disposition']=='added_primary_supported':
            r=by_label.get(e['kb_label']);check(r is not None,e['report_expression']+' reviewed addition absent from runtime')
            check(e['claim'] in [s['text'] for s in r['sections']],e['report_expression']+' reviewed claim lost')
            check(not r['clinical_assessment']['meets_clinical_threshold'] and not r['clinical_assessment']['settings'],e['report_expression']+' diagnostic/case finding became treatment proof')
            check(all(x['access_level']=='primary_fulltext' and x['location'] for x in e['evidence']),e['report_expression']+' missing primary body receipt')
        else:
            check(e['kb_label'] is None and e['reason'] and e['report_expression'] not in by_label,e['report_expression']+' held lead leaked into runtime')
    comparison=load('curation/fusions/report-comparison.json')
    check(set(comparison['remaining_missing_explicit_expressions'])=={e['report_expression'] for e in outcomes if e['disposition']!='added_primary_supported'},'Report comparison disagrees with held expressions')
    check(by_label['EWSR1::NFATC1']['event_class']=='gene_rearrangement','DNA-only observation incorrectly became a confirmed RNA transcript')
    clip=by_label['CLIP1::LTK']
    check(clip['clinical_assessment']['classification']=='limited_clinical' and any(s.get('evidence_type')=='case_response' for s in clip['sections']),'Single-patient LTK response lost its limited clinical classification')
print(f'Validated {len(records)} draft entries, {len(sources)} sources and {len(claims)} exact-hash claim-review placements.')
print('Checked partner IDs, retained-source evidence, exact audit hashes, runtime/index/export consistency, held-candidate exclusion and disease filters.')
