"""Apply the DailyMed label check (curation/fda-label-check.json) to the FDA reference index.
Usage: python3 "Knowledge Base/scripts/apply-fda-label-check.py"
A label-text check is not an eligibility determination; eligibility_asserted stays false.
"""
import json,collections
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads(p.read_text())
def save(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
check=load(root/'curation/fda-label-check.json');rows={r['id']:r for r in check['rows']}
refs=load(root/'data/fda-references.json')
for ref in refs:
 r=rows[ref['id']]
 for gid in check['false_gene_links_removed'].get(ref['id'][4:12],[]):
  if gid in ref['gene_ids']:ref['gene_ids'].remove(gid)
 ref['review_status']=r['status'];ref['eligibility_asserted']=False
 ref['label_check']={k:v for k,v in r.items() if k not in ('id','status') and v is not None}
 ref['label_check']['checked_on']=check['checked_on']
save(root/'data/fda-references.json',refs)
rev=load(root/'data/fda-review.json')
rev.update(label_checked_on=check['checked_on'],label_check_source=check['source'],label_check_method=check['method'],
 label_check_counts=dict(collections.Counter(r['status'] for r in check['rows'])),
 coverage_status='source_index_complete_current_label_text_checked_eligibility_not_adjudicated',
 gene_linked_count=sum(1 for r in refs if r['gene_ids']),genes_with_references=len({g for r in refs for g in r['gene_ids']}))
rev['limitations']=[l for l in rev['limitations'] if 'Current marketing/withdrawal status' not in l]+check['limits']
save(root/'data/fda-review.json',rev)
print(json.dumps(rev['label_check_counts']),rev['gene_linked_count'],rev['genes_with_references'])
