// Run production grouping/filtering against every source tumor ID in the corpus.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const root = new URL('../', import.meta.url);
const read = file => JSON.parse(fs.readFileSync(new URL(file, root), 'utf8'));
function node(tag, attrs = {}) {
  return {tag, ...attrs, value: '', children: [], setAttribute(k, v) { this[k] = v; },
    append(...items) { this.children.push(...items); }, addEventListener() {},
    replaceChildren(...items) { this.children = items; this.value = ''; },
    get options() { return this.children; }};
}
const fields = Object.fromEntries(['search', 'category', 'tumor'].map(id => [id, node('select')]));
const context = vm.createContext({document: {getElementById: id => fields[id] ||= node('div'), createElement: node,
  createTextNode: text => ({textContent: text})}, URLSearchParams});
vm.runInContext(fs.readFileSync(new URL('app.js', root), 'utf8').replace(/\ninit\(\);\s*$/, '\n'), context);
const index = read('data/browser/index.json');
context.genes = index.genes;
context.records = index.fusions;
context.hotspots = index.hotspots;
context.originals = [...read('data/diseases.json'), ...read('data/fusion-diseases.json')];
context.registry = read('data/tumor-type-aliases.json');
const run = code => vm.runInContext(code, context);
run(`state.genes = genes; state.fusions = records; state.fusionPartners = indexFusionPartners(records); state.hotspots = hotspots;
state.diseases = originals; state.diseaseMap = new Map(originals.map(d => [d.id, d]));
state.hotspotMap = new Map(hotspots.map(h => [h.gene_id, h]));
state.searchMap = new Map(genes.map(g => [g.id, '']));
populateTumors();`);
const before = fields.tumor.options.slice(1).map(o => o.value);
// The registry records the historical review size. Later fusion imports can
// add selectable contexts without invalidating the reviewed alias groups.
assert(before.length >= context.registry.reviewed_dropdown_entries);
run('configureTumorTypes(registry); populateTumors();');
const after = fields.tumor.options.slice(1);
const aliases = new Map(context.registry.groups.flatMap(g => g.member_ids.map(id => [id, g.canonical_id])));
const expected = new Set(before.map(id => aliases.get(id) || id));
assert.deepEqual(new Set(after.map(o => o.value)), expected);
assert.equal(after.length, before.length - context.registry.groups.reduce((n, g) => n + g.member_ids.length - 1, 0));
assert.equal(after.filter(o => /wilms/i.test(o.textContent)).length, 1);
assert.equal(after.find(o => /wilms/i.test(o.textContent)).textContent, 'Wilms tumor');
const key = s => s.toLowerCase().replace(/ \(hotspot cohort\)/g, '').replace(/[^a-z0-9]/g, '');
assert.equal(new Set(after.map(o => key(o.textContent))).size, after.length, 'No remaining spelling/punctuation/cohort-label duplicates');
for (const group of context.registry.groups) {
  fields.tumor.value = group.canonical_id;
  for (const id of group.member_ids) {
    context.sourceID = id;
    assert(run('matchesDisease(sourceID)'), `Canonical filter must include ${id}`);
    assert(run('siteInContext({disease_ids:[sourceID]})'), `Hotspot filter must include ${id}`);
    assert(run('fusionInContext({disease_ids:[sourceID]})'), `Fusion filter must include ${id}`);
    assert(run('variantInContext({disease_id:sourceID,includes_descendants:false})'), `Variant filter must include ${id}`);
    assert.equal(run('disease(sourceID).id'), group.canonical_id, 'Existing URL alias resolves');
    context.canonicalID = group.canonical_id;
    assert(run('isWithin(canonicalID, sourceID)'), 'Legacy alias works as ancestor');
  }
  const expectedGenes = context.genes.filter(g => g.disease_ids.some(id => group.member_ids.includes(id))).map(g => g.id);
  const matched = new Set(JSON.parse(run('JSON.stringify(matchingGenes().map(g=>g.id))')));
  for (const id of expectedGenes) assert(matched.has(id), `Merged filter lost gene ${id}`);
}
// A narrow filter still excludes broader categories and sibling subtypes.
fields.tumor.value = 'atlas-e-cxadeno';
context.sourceID = 'atlas-e-cxscc';
assert(!run('matchesDisease(sourceID)'));
context.sourceID = 'curation-b39cd30b0226';
assert(!run('matchesDisease(sourceID)'));
context.erbb2Insertion = read('data/variants/erbb2-exon-20-insertion-nsclc.json');
context.egfrInsertion = read('data/variants/egfr-exon-20-insertion-nsclc.json');
fields.tumor.value = 'atlas-v-lung-adenocarcinoma';
assert(run('variantInContext(erbb2Insertion)'), 'HER2 exon 20 eligibility context includes lung adenocarcinoma');
fields.tumor.value = 'atlas-v-lung-squamous-cell-carcinoma';
assert(!run('variantInContext(erbb2Insertion)'), 'Non-squamous HER2 context excludes squamous lung carcinoma');
assert(run('variantInContext(egfrInsertion)'), 'Broader EGFR exon 20 context retains squamous NSCLC');
fields.tumor.value = 'aml';
context.sourceID = 'fusion-context-cda6797b5406';
assert(run('matchesDisease(sourceID)'), 'Canonical AML still includes fusion subtype');
fields.category.value = 'hematologic'; fields.tumor.value = '';
run('populateTumors();');
assert(fields.tumor.options.some(o => o.value === 'hotspots-cohort-lymph'), 'Lymphoid neoplasms use the hematologic category');
context.sourceID = 'curation-intogen-LNM';
assert(run('matchesDisease(sourceID)'), 'Alias inherits canonical category');
fields.category.value = ''; run(`state.mode='fusions'; populateTumors();`);
assert.equal(new Set(fields.tumor.options.map(o => o.textContent)).size, fields.tumor.options.length);
// Merging leukemia into leukemia/lymphoma must preserve children without self-cycles.
for (const id of ['atlas-h-ball', 'atlas-h-tall']) {
  fields.tumor.value = id; context.sourceID = id;
  assert(run('matchesDisease(sourceID)'));
}
for (const d of context.originals) {
  context.sourceID = d.id;
  assert(run(`(() => {let id=disease(sourceID).id;const seen=new Set();while(id){if(seen.has(id))return false;seen.add(id);id=disease(disease(id)?.parent_id)?.id;}return true;})()`), `Canonical parent cycle at ${d.id}`);
}
// Exercise actual initialization, including the registry load and old URL values.
context.loadFixture = file => Promise.resolve(read(`data/${file}`));
context.location = {search: '?tumor=curation-intogen-WT'};
await run(`loadJSON = loadFixture; render = () => {}; init();`);
assert.equal(fields.tumor.value, 'atlas-e-wilms', 'Bookmarked Wilms alias selects the merged option');
assert(!fields.entry, 'Initialization must finish without a load error');
fields.search.value = "wilms' tumor";
assert(run(`matchingGenes().some(g => g.symbol === 'WT1')`), 'Original tumor wording remains searchable');
context.location.search = '?mode=fusions&tumor=fusion-context-ea801e61035d';
await run('init();');
assert.equal(fields.tumor.value, 'fusion-context-db1c59b8f11b', 'Fusion URL alias selects the merged option');
assert(!fields.entry, 'Fusion initialization must finish without a load error');

run(`state.mode = 'genes'; state.letter = '';`);
const searchHasGene = (query, symbol) => {
  fields.search.value = query;
  context.querySymbol = symbol;
  return run('matchingGenes().some(g => g.symbol === querySymbol)');
};
fields.tumor.value = 'colorectal';
assert(searchHasGene('BRAF', 'BRAF'));
assert(searchHasGene('BRAF V600E', 'BRAF'));
assert(!searchHasGene('BRAF V600K', 'BRAF'), 'Another BRAF allele cannot supply the colorectal link');
fields.tumor.value = 'atlas-e-melanoma';
assert(searchHasGene('BRAF V600K', 'BRAF'));
fields.tumor.value = 'aml';
assert(searchHasGene('IDH2 R140Q', 'IDH2'));
assert(!searchHasGene('IDH2 R172S', 'IDH2'), 'Other alleles at IDH2 R172 cannot supply the AML link');
fields.tumor.value = 'atlas-v-lung-adenocarcinoma';
assert(!searchHasGene('EGFRvIII', 'EGFR'));
assert(searchHasGene('EGFR L858R', 'EGFR'));
const geneRecord = symbol => read(`data/${index.genes.find(gene => gene.symbol === symbol).path}`);
context.observationGene = geneRecord('ACVR1');
assert.equal(run('literatureObservationsFor(observationGene).length'), 0);
fields.tumor.value = 'kb-diffuse-intrinsic-pontine-glioma';
assert(searchHasGene('ACVR1 R258G', 'ACVR1'));
assert.equal(run('literatureObservationsFor(observationGene).length'), 4);
context.observationGene = geneRecord('PTEN');
assert.equal(run('literatureObservationsFor(observationGene).length'), 0);
fields.tumor.value = '';
assert.equal(run('literatureObservationsFor(observationGene).length'), 1);
fields.search.value = '';
fields.tumor.value = 'colorectal';

// General loss drafts are rendered only with unfiltered tumor scope.
const atrx = index.genes.find(g => g.symbol === 'ATRX');
const bucket = read(`data/browser/genes-${String(atrx.bucket).padStart(2, '0')}.json`);
context.lossReference = bucket.genes[atrx.id].copy_number_loss;
context.lossSources = bucket.sources;
context.lossPanel = node('section');
run('state.copyNumberLoss = lossReference; state.sources = lossSources;');
assert.equal(run('copyNumberLossForContext()'), null, 'Tumor filter excludes general loss drafts');
fields.tumor.value = '';
fields.category.value = 'cns';
assert.equal(run('copyNumberLossForContext()'), null, 'Category filter excludes general loss drafts');
fields.category.value = '';
run('renderCopyNumberLoss(lossPanel, copyNumberLossForContext());');
const cards = context.lossPanel.children[0].children.filter(child => child.class === 'variant-card');
assert.deepEqual(cards.map(card => card.children[0].textContent), ['One-copy loss', 'Two-copy loss']);
assert.match(cards[0].children[1].textContent, /X-chromosome baseline/);
assert.match(cards[1].children[1].textContent, /both are absent in the tumor/);
assert.equal(cards.filter(card => card.children.some(child => child.tag === 'button')).length, 2);
console.log(`Passed full tumor review: ${before.length} source options → ${after.length} options; all ${context.registry.groups.length} groups retain gene, hotspot, fusion, variant, category, parent and legacy-ID matching.`);
