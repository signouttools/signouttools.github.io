"""Compare external catalogue leads with the KB, without importing report claims.

Usage: python3 compare-fusion-report.py REPORT_TXT
This is identity/coverage triage, not clinical verification or an exhaustive
expansion of ambiguous family lists. Reports remain untrusted source material.
"""
import collections,hashlib,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];CUR=ROOT/'curation/fusions'
report=Path(sys.argv[1]);text=report.read_text()
catalogue=text.split('6. Interpretive pitfalls')[0]
records=json.loads((ROOT/'data/fusion-browser.json').read_text())['records']
norm=lambda s:re.sub(r'[^A-Z0-9]','',s.upper())
labels={r['label']:r for r in records};lookup={norm(r['label']):r['label'] for r in records}
for r in records:
 for alias in r['aliases']:lookup.setdefault(norm(alias),r['label'])
special={
 'BCL10::IGH':('IGH / BCL10','Regulatory rearrangement; the KB uses locus notation, not a directed protein fusion.'),
 'GATA2::MECOM':('GATA2 enhancer / MECOM','Enhancer relocation, not a GATA2::MECOM chimeric protein.'),
 'MLLT3::KMT2A':('KMT2A::MLLT3','Report reverses the usual oncogenic fusion direction; do not create a duplicate reciprocal record.'),
 'YWHAE::NUTM2':(None,'NUTM2 is an unspecific family label; the KB has separate YWHAE::NUTM2A and YWHAE::NUTM2B entries.'),
 'FET::CREB':(None,'FET/CREB is a family description, not an exact directed pair.'),
 'IG::MYC':(None,'IG is a locus family; IGH / MYC, IGK / MYC and IGL / MYC are already separate KB events.'),
 'IG::IRF4':(None,'IG is a locus family; this expression does not identify a single exact pair.'),
 'TCR::HOXA9':(None,'TCR is a locus family, not a unique HGNC partner.')}
pairs={};rows=[];lines=catalogue.splitlines()
for i,line in enumerate(lines):
 if '\t' not in line or line.startswith('Fusion\t'):continue
 expression,association=line.split('\t',1)
 found=['::'.join(p) for p in re.findall(r'\b([A-Z][A-Z0-9-]*)\s*::\s*([A-Z][A-Z0-9-]*)\b',expression)]
 refs=[]
 if i+1<len(lines):refs=[int(n) for group in re.findall(r'\[([0-9, -]+)\]',lines[i+1]) for n in re.findall(r'\d+',group)]
 for pair in found:
  if pair not in pairs:
   canonical=lookup.get(norm(pair));note=''
   if pair in special:canonical,note=special[pair]
   status='present_exact' if canonical==pair else 'present_alias_or_notation' if canonical else 'family_or_unspecific' if pair in special else 'not_in_kb'
   if pair=='YWHAE::NUTM2':status='present_family_members'
   if pair=='IG::MYC':status='present_family_members'
   if pair=='MLLT3::KMT2A':status='orientation_correction'
   pairs[pair]=dict(report_expression=pair,kb_label=canonical,status=status,note=note,report_lines=[])
  pairs[pair]['report_lines'].append(i+1)
 rows.append(dict(report_line=i+1,expression=expression,association_as_reported=association,reference_numbers_as_reported=refs,explicit_pair_expressions=found,scope_note='Partner shorthand, families, non-fusion lesions and additional disease associations are not independently validated by the identity comparison.'))
missing=sorted(k for k,v in pairs.items() if v['status']=='not_in_kb')
result=dict(reviewed_on='2026-11-28',input_name=report.name,input_sha256=hashlib.sha256(report.read_bytes()).hexdigest(),kb_entry_count=len(records),catalogue_row_count=len(rows),explicit_expression_count=len(pairs),explicit_expression_status_counts=dict(collections.Counter(p['status'] for p in pairs.values())),scope='Exact double-colon expressions in all 247 catalogue table rows, including source-era aliases and regulatory notation. Family/shorthand partner lists remain in the row inventory; counts are not an exhaustive count of every implied partner.',limits=['Presence is fusion identity coverage, not verification of every disease/prognostic/therapeutic statement on the same report row.','The external report is a lead source only. No reference is certified from its title, claimed year, guideline version or report assertion alone.','Diagnostic/experimental findings are not clinically proven treatment evidence.','Remaining missing expressions are source-review leads; they are not certified false, clinically unproven or rejected merely because absent.'],pairs=list(pairs.values()),remaining_missing_explicit_expressions=missing,catalogue_rows=rows,integrated_new_labels=['RBPMS::NTRK3','ATP1B1::PRKACA','ATP1B1::PRKACB','YAP1::NUTM1','EIF3E::RSPO2','PTPRK::RSPO3'],updated_existing_labels=['PTPRZ1::MET','ETV6::PDGFRB','DNAJB1::PRKACA','YAP1::MAML2'])
continuation=CUR/'report-remaining140-review.json'
if continuation.exists():
 review=json.loads(continuation.read_text())
 result['integrated_new_labels']+= [e['kb_label'] for e in review['entries'] if e['disposition']=='added_primary_supported']
 result['continuation_review']={'ledger':'report-remaining140-review.json','starting_expressions':review['starting_expression_count'],'reviewed_expressions':review['reviewed_expression_count'],'dispositions':review['disposition_counts']}
(CUR/'report-comparison.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({k:v for k,v in result.items() if k in ['kb_entry_count','catalogue_row_count','explicit_expression_count','explicit_expression_status_counts']},indent=2))
