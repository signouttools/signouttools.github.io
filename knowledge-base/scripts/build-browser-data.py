"""Project authoritative JSON into static search data and lazy detail shards."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
BUCKET_COUNT = 64


def read(file):
    return json.loads((DATA / file).read_text())


def source_ids(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if key == 'source_ids':
                yield from item
            else:
                yield from source_ids(item)
    elif isinstance(value, list):
        for item in value:
            yield from source_ids(item)


def index_by_gene(records):
    grouped = defaultdict(list)
    for record in records:
        grouped[record['gene_id']].append(record)
    return grouped


def alteration_search_index(variants, hotspot_sites, observations):
    """Map searchable exact allele spellings to the context of that evidence row."""
    contexts = defaultdict(set)

    def add(labels, ids, descendants=False):
        for label in filter(None, labels):
            for word in unicodedata.normalize('NFKD', label.lower()).split():
                token = word.rstrip(',;')
                if re.fullmatch(r'(?:[a-z]\d+[a-z*]|[a-z]\d+_[a-z]\d+(?:delins|del|dup|ins)[a-z]*|'
                                r'[a-z]\d+[a-z]fs(?:\*|ter)?\d*|[pcgnmr]\.[a-z0-9*+_>=():?-]+|rs\d+|'
                                r'egfrviii|metex14|ex\d+(?:del|ins)|[a-z][a-z0-9]+-(?:itd|ptd|kdd|td))', token):
                    contexts[token].update((id, descendants) for id in ids)

    for record in variants:
        selector = record['selector']
        add([record['label'], selector['hgvs_c'], selector['hgvs_p'], *selector['aliases']],
            [record['disease_id']], record['includes_descendants'])
    for site in hotspot_sites:
        for allele in site['alleles']:
            add([allele['label']], allele['disease_ids'])
    for observation in observations:
        add(observation['labels'], [observation['disease_id']])
    return {term: [dict(disease_id=id, includes_descendants=descendants)
                   for id, descendants in sorted(scopes)] for term, scopes in sorted(contexts.items())}


def import_intake(symbols):
    """Retain submitted rows verbatim, with stable gene links and table headings."""
    entries = defaultdict(list)
    rows = []
    heading = 'Internal tandem duplications'
    columns = []
    aliases = {'METEX14': 'MET', 'EGFRVIII': 'EGFR', 'PAR1': 'CRLF2'}
    for line in (ROOT / 'curation/alteration-intake.md').read_text().splitlines():
        if line.startswith('#'):
            heading = line.lstrip('# ').strip()
        if not line.startswith('|'):
            columns = []
            continue
        values = [value.strip() for value in line.strip('|').split('|')]
        if not columns:
            columns = values
            continue
        if all(re.fullmatch(r'[: -]+', value) for value in values):
            continue
        if len(values) != len(columns):
            raise ValueError(f'Invalid intake row: {line}')
        locus = 'MET' if columns[0] == 'Region' else values[0].upper()
        if 'BRCA1/2' in locus:
            locus = locus.replace('BRCA1/2', 'BRCA1 BRCA2')
        if 'CDKN2A/B' in locus:
            locus = locus.replace('CDKN2A/B', 'CDKN2A CDKN2B')
        if 'RAD51C/D' in locus:
            locus = locus.replace('RAD51C/D', 'RAD51C RAD51D')
        matched = {aliases.get(token, token) for token in re.findall('[A-Z0-9]+', locus)}
        matched &= symbols.keys()
        if not matched:
            raise ValueError(f'No gene record for intake row: {line}')
        row = {'section': heading, 'fields': dict(zip(columns, values))}
        rows.append(row)
        for symbol in sorted(matched):
            entries[symbols[symbol]].append(row)
    return entries, rows


def fusion_summary(record):
    keys = ('id', 'label', 'partners', 'aliases', 'tumor_contexts', 'disease_ids',
            'clinical_disease_ids', 'evidence_scope')
    summary = {key: record[key] for key in keys if key in record}
    summary['audit'] = {'status': record['audit']['status']}
    if assessment := record.get('clinical_assessment'):
        summary['clinical_assessment'] = dict(
            classification=assessment['classification'],
            meets_clinical_threshold=assessment['meets_clinical_threshold'],
            settings=[{key: s[key] for key in ('scope_type', 'disease_ids', 'therapy', 'tumor_scope')}
                      for s in assessment['settings']],
        )
    return summary


def copy_number_loss_drafts(gene, library, record):
    symbol = gene['symbol']
    if record['x_linked']:
        one = (f'A validated one-copy loss involving {symbol} is interpreted relative to the local '
               'X-chromosome baseline. Deletion of the only baseline copy removes the covered sequence. '
               'When a genomic copy remains, its functional contribution depends on allelic expression.')
    else:
        one = (f'Validated single-copy loss of {symbol} from a diploid local baseline leaves one '
               'genomic copy. This can reduce gene dosage. The function of the retained allele '
               'requires separate evidence.')
    two = (f'Validated deletion of both tumor copies of {symbol} across the gene or a functionally '
           'essential interval supports biallelic inactivation.')
    if record['x_linked']:
        two += ' This wording applies when two copies were present at baseline and both are absent in the tumor.'
    return {
        'checked_on': library['checked_on'],
        'source_ids': library['source_ids'],
        'notes': library['notes'],
        'context': record['context'],
        'drafts': [
            {'label': 'One-copy loss', 'text': one, 'source_ids': library['source_ids']},
            {'label': 'Two-copy loss', 'text': two, 'source_ids': library['source_ids']},
        ],
    }


def build(write):
    manifest = read('manifest.json')
    genes = [read(file) for file in manifest['gene_files']]
    symbols = {gene['symbol']: gene['id'] for gene in genes}
    variants = index_by_gene(read(file) for file in manifest['variant_files'])
    disruptions = index_by_gene(read(manifest['disruption_file']))
    comment_overrides = read(manifest['report_comment_override_file'])
    sources = {source['id']: source for source in read(manifest['source_file'])}
    copy_number_loss = read('copy-number-loss.json')
    copy_number_loss_by_gene = {record['gene_id']: record for record in copy_number_loss['records']}
    diseases = {d['id']: d for d in read(manifest['disease_file'])}
    fusion_diseases = read(manifest['fusion_disease_file'])
    for disease in fusion_diseases:
        diseases.setdefault(disease['id'], disease)
    for group in read('tumor-type-aliases.json')['groups']:
        terms = sorted({term for key in group['member_ids']
                        for term in (diseases[key]['name'], *diseases[key]['synonyms'])})
        for key in group['member_ids']:
            diseases[key] = {**diseases[key], 'synonyms': terms}
    fda_refs = defaultdict(list)
    all_fda = {ref['id']: ref for ref in read(manifest['fda_reference_file'])}
    for ref in all_fda.values():
        for gene_id in ref['gene_ids']:
            fda_refs[gene_id].append(ref)
    hotspots = {item['gene_id']: item for item in read(manifest['hotspot_index_file'])}
    fusion_records = [read(f'fusions/{record["id"]}.json')
                      for record in read(manifest['fusion_browser_file'])['records']]
    fusions = [fusion_summary(fusion) for fusion in fusion_records]
    fusion_search = {}
    for fusion in fusion_records:
        settings = (fusion.get('clinical_assessment') or {}).get('settings', [])
        terms = [fusion['label'], *fusion['aliases'], *(p['symbol'] for p in fusion['partners']),
                 *fusion['tumor_contexts'], *(s['text'] for s in fusion['sections']),
                 *(s[key] for s in settings for key in ('therapy', 'tumor_scope', 'indication'))]
        words = re.findall('[a-z0-9]+', unicodedata.normalize('NFKD', ' '.join(terms).lower()))
        fusion_search[fusion['id']] = ' '.join(dict.fromkeys(words))
    write('browser/fusion-search.json', fusion_search)
    fusion_terms = defaultdict(set)
    for fusion in fusions:
        for partner in fusion['partners']:
            fusion_terms[partner['hgnc_id']].update([fusion['label'], *fusion['aliases']])
    intake, intake_rows = import_intake(symbols)
    buckets = [{} for _ in range(BUCKET_COUNT)]
    listing = []
    for gene, path in zip(genes, manifest['gene_files']):
        gene_id = gene['id']
        bucket = int(gene_id.split(':')[1]) % BUCKET_COUNT
        cited = set(source_ids(gene))
        hotspot = hotspots.get(gene_id)
        details = read(hotspot['file']) if hotspot else []
        observations = gene.get('literature_variant_observations', [])
        refs = {r['id']: r for r in fda_refs[gene_id]}
        for site in details:
            for variant in (site, *site['alleles']):
                for key in ('fda_reference_ids', 'fda_exclusion_reference_ids'):
                    refs.update({id: all_fda[id] for id in variant.get(key, [])})
        gene_variants = []
        for variant in variants[gene_id]:
            projected = {**variant, 'comment': comment_overrides.get(variant['id'], variant['comment'])}
            gene_variants.append(projected)
        addendum = dict(variants=gene_variants, disruptions=disruptions[gene_id],
                        fda=list(refs.values()), intake=intake[gene_id])
        if gene_id in copy_number_loss_by_gene:
            addendum['copy_number_loss'] = copy_number_loss_drafts(
                gene, copy_number_loss, copy_number_loss_by_gene[gene_id])
        cited.update(source_ids(addendum))
        cited.update(source_ids(details))
        addendum['source_ids'] = sorted(cited)
        buckets[bucket][gene_id] = addendum
        associations = (*gene['germline_associations'], *gene['somatic_associations'], *gene['mosaic_associations'])
        disease_ids = sorted({a['disease_id'] for a in gene['somatic_associations']}
                             | {a['disease_id'] for a in gene_variants}
                             | {a['disease_id'] for a in observations
                                if diseases[a['disease_id']]['category'] not in ('constitutional', 'mosaic')}
                             | {id for record in disruptions[gene_id] for id in record['disease_ids']})
        disease_terms = [term for a in (*associations, *observations) for term in
                         (diseases[a['disease_id']]['name'], *diseases[a['disease_id']]['synonyms'])]
        variant_terms = [term for v in gene_variants for term in
                         (v['label'], v['selector']['hgvs_c'], v['selector']['hgvs_p'],
                          *v['selector']['aliases'], v['comment']['text'])]
        sections = gene.get('report_summary', gene['summary'])
        search_terms = [gene['symbol'], gene['name'], *gene['aliases'], *gene['roles'], *gene['pathways'],
                        *(s['text'] for s in sections.values()), *disease_terms, *variant_terms,
                        *(term for o in observations for term in (*o['labels'], o['text'])),
                        *(hotspot['terms'] if hotspot else []), *sorted(fusion_terms[gene_id]),
                        *(term for r in fda_refs[gene_id] for term in (r['therapy'], r['biomarker'], r['criteria'])),
                        *(value for row in intake[gene_id] for value in row['fields'].values())]
        if gene_id in copy_number_loss_by_gene:
            search_terms.append('copy-number deletion one-copy loss single-copy loss two-copy loss biallelic inactivation')
        listing.append(dict(id=gene_id, symbol=gene['symbol'], name=gene['name'], roles=gene['roles'],
                            path=path, bucket=bucket, disease_ids=disease_ids,
                            search=' '.join(dict.fromkeys(word for term in search_terms if term
                                                         for word in term.lower().split()))))
        if allele_search := alteration_search_index(gene_variants, details, observations):
            listing[-1]['alteration_search'] = allele_search
        if inherited_ids := sorted({v['disease_id'] for v in gene_variants if v['includes_descendants']}):
            listing[-1]['inherited_variant_disease_ids'] = inherited_ids
    for number, bucket in enumerate(buckets):
        cited = sorted({key for entry in bucket.values() for key in entry.pop('source_ids')})
        write(f'browser/genes-{number:02}.json',
              {'genes': bucket, 'sources': [sources[key] for key in cited]})
    write('browser/index.json', {
        'genes': listing, 'hotspots': [{k: v for k, v in h.items() if k != 'terms'} for h in hotspots.values()],
        'fusions': fusions, 'variant_count': sum(map(len, variants.values())) + sum(map(len, disruptions.values()))
        + sum(item['site_count'] for item in hotspots.values()),
        'intake_count': len(intake_rows)
    })
    # Maintain the legacy aggregate for offline validation/export tools.
    write(manifest['gene_index_file'], genes, pretty=True)
    print(f'{len(genes)} genes, {sum(map(len, variants.values()))} variant comments, {len(intake_rows)} attachment rows')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Fail if a browser projection differs from its inputs.')
    args = parser.parse_args()
    stale = []

    def write(file, data, pretty=False):
        path = DATA / file
        content = json.dumps(data, ensure_ascii=False, indent=2 if pretty else None,
                             separators=None if pretty else (',', ':')) + '\n'
        if args.check:
            if not path.exists() or path.read_text() != content:
                stale.append(file)
        elif not path.exists() or path.read_text() != content:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)

    build(write)
    if stale:
        parser.exit(1, 'Stale browser projections: ' + ', '.join(stale) + '\n')


if __name__ == '__main__':
    main()
