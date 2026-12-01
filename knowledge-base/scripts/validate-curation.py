"""Check evidence boundaries, source decisions, disclaimers, and the stage-two hold."""
import json,re
from collections import Counter
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads(p.read_text())
r=load(root/'data/evidence-curation.json');genes=load(root/'data/gene-index.json');by={g['symbol']:g for g in genes};sources={s['id']:s for s in load(root/'data/sources.json')};diseases={d['id']:d for d in load(root/'data/diseases.json')};baseline=load(root/'curation/baseline.json')
supplement=load(root/'data/hotspot-import.json') if (root/'data/hotspot-import.json').exists() else {'added_genes':[]}
sara_review=load(root/'curation/sara-tumor-suppressor-review.json')
initial_sara_additions={d['gene_id'] for d in sara_review['decisions'] if d['disposition']=='added'}
followup=sara_review['followup']
followup_rows=followup['decisions']
followup_ids={d['gene_id'] for d in followup_rows}
assert len(followup_ids)==len(followup_rows)==followup['reviewed_candidates']
assert len(followup_ids)+len(initial_sara_additions)==sara_review['discovery']['either_source_missing']
assert not followup_ids & initial_sara_additions
assert Counter(d['disposition'] for d in followup_rows)==followup['disposition_counts']
assert all(d['reason'] for d in followup_rows)
followup_additions=[d for d in followup_rows if d['disposition']=='added']
assert Counter(role for d in followup_additions for role in d['roles'])==followup['added_role_counts']
sara_additions=initial_sara_additions|{d['gene_id'] for d in followup_additions}
assert sara_additions=={g['id'] for g in genes if g['selection_reason']=='SARA tumor suppressor evidence review.'}
for d in sara_review['decisions']+followup_additions:
 g=by[d['symbol']]
 assert g['id']==d['gene_id'] and set(d['roles'])<=set(g['roles'])
 assert set(d['disease_ids'])<={a['disease_id'] for a in g['somatic_associations']}
 assert all(id in sources for id in d['source_ids'])
original_roster=[g for g in genes if g['selection_reason'] not in {
 'Requested alteration intake.', 'SARA Core hotspot with a verified primary tumor cohort observation.'
} and g['id'] not in sara_additions]
assert len(original_roster)==1133+len(supplement['added_genes'])
assert not r['stage_two_ready']
assert r['disclaimer']=='Pathologist review needed — LLM-generated summary/review.'
assert all(g['editorial']['disclaimer']==r['disclaimer'] for g in genes)
assert all(g['editorial']['status']=='draft' and g['editorial']['reviewer'] is None for g in genes)
assert all(s.get('citation_label') for s in sources.values())
assert len(r['germline_decisions'])==79
assert set(r['previous_germline_flagged_genes'])=={d['symbol'] for d in r['germline_decisions']}
assert len(r['previous_germline_flagged_genes'])==59
for d in r['germline_decisions']:
 assert d['selected_source_id'] in sources
 assert d['selected_date'] and d['selected_sgc'] and d['rationale']
 assert d['selected_classification'] in ['Disputed Evidence','Refuted Evidence','Limited']
for id,rows in load(root/'data/somatic-cohort-evidence.json').items():
 assert id in {g['id'] for g in genes}
 for row in rows:
  assert row['qvalue']<.1 and row['mutated_samples']>=3
  assert row['mutated_samples']<=row['total_samples']
  assert row['cohort'] and row['cancer_name']
for symbol in ['BRIP1','EPCAM','MRE11','NBN','RAD50','RINT1','SLX4','XRCC2']:
 assert not any('breast' in diseases[a['disease_id']]['name'].lower() for a in by[symbol]['germline_associations']),symbol
assert not any('ovarian' in diseases[a['disease_id']]['name'].lower() for a in by['BARD1']['germline_associations'])
assert any('ovarian' in diseases[a['disease_id']]['name'].lower() for a in by['BRIP1']['germline_associations'])
assert any('fanconi-like' in diseases[a['disease_id']]['name'].lower() for a in by['FANCM']['germline_associations'])
assert not any(diseases[a['disease_id']]['name']=='Fanconi anemia' for a in by['FANCM']['germline_associations'])
assert by['NPM1']['germline_associations']==[] and 'limited' in by['NPM1']['summary']['germline']['text']
for sym in ['DDX41','H3-3B','MGMT','CCND2','USP6','CDK8','MCL1','BCL2L1','BRIP1','RAD51C','MRE11','EZHIP','IGF2','TERC']:
 assert by[sym]['somatic_associations'],sym
for name,text in baseline['variant_files'].items():assert (root/'data/variants'/name).read_text()==text
remaining={g['symbol'] for g in genes if not g['somatic_associations']}
assert remaining=={g['symbol'] for g in r['remaining_somatic_gaps']}
old_missing={g['symbol'] for g in baseline['baseline_gene_flags'] if 'somatic_association_unassigned' in g['flags']}
assert old_missing-remaining==set(r['newly_assigned_somatic_genes'])
assert '`[${' not in (root/'app.js').read_text() and 'Source ${number}' not in (root/'app.js').read_text()

core_followup=load(root/'curation/sara-core-hotspot-followup.json')
core_cohorts=load(root/'curation/sara-core-primary-cohort-review.json')
positions=core_cohorts['positions']
summary=core_cohorts['summary']
assert len(positions)==summary['positions_reviewed']==541
assert {(p['gene'],p['residue']) for p in positions}=={
 (p['gene'],p['residue']) for p in core_followup['positions'] if p['current_disposition']=='open'
}
assert Counter(p['disposition'] for p in positions)==summary['position_dispositions']
studies=core_cohorts['studies']
assert len(studies)==summary['study_count']
drafts={}
for p in positions:
 hits=p['verified_cohort_rows']
 assert bool(hits)==(p['disposition']=='verified_exact_tumor_occurrence')
 for hit in hits:
  record_id=hit['record_id']
  if record_id not in drafts:
   drafts[record_id]=load(root/'data/variants'/f'{record_id}.json')
  draft=drafts[record_id]
  selector=draft['selector']
  assert (draft['gene_id'],selector['kind'],selector['hgvs_c'],selector['hgvs_p'])==(
   by[p['gene']]['id'],'exact_variant',hit['coding_hgvs'],hit['protein_hgvs']
  ),record_id
  assert selector['transcript'].split('.')[0]==hit['transcript'].split('.')[0],record_id
  assert draft['interpretation_scope']=='observation' and draft['editorial']['status']=='draft',record_id
  for study,count in hit['study_patients'].items():
   assert count>0 and studies[study]['data_source_id'] in draft['comment']['source_ids'],record_id
  assert any(re.sub(r'[^a-z0-9]','',label.lower())==
             re.sub(r'[^a-z0-9]','',diseases[draft['disease_id']]['name'].lower())
             for label in hit['tumor_labels']),record_id
 assert sum(lead['call_rows'] for lead in p.get('held_examples',[]))==sum(p['other_cohort_rows'].values())
assert len(drafts)==summary['added_variant_drafts']
print(f'Validated {len(r["newly_assigned_somatic_genes"])} newly assigned genes, 79 relationship decisions across 59 genes, named citation metadata, disclaimers, and unchanged stage-two examples. {len(remaining)} somatic gaps remain open.')
print(f'Validated {len(positions)} SARA Core position dispositions and {len(drafts)} source-linked primary-cohort drafts.')
