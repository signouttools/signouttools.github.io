/* The JSON records are authoritative. No patient data or persistent storage. */
'use strict';
const $ = id => document.getElementById(id);
const DISCLAIMER = 'Pathologist review needed — LLM-generated summary/review.';
const state = {
  genes: [], variants: [], diseases: [], sources: [], selected: null, letter: '', tab: 'gene',
  diseaseMap: new Map(), searchMap: new Map(), alterationSearchTerms: new Set(), hotspots: [], hotspotMap: new Map(),
  hotspotCache: new Map(), geneDetails: new Map(), disruptions: [], fda: [], intake: [], copyNumberLoss: null,
  mode: 'genes', fusions: [], fusionSearchMap: new Map(), fusionDetails: new Map(), fusionLoaded: false,
  requests: new Map()
};
const categories = {solid: 'Solid tumors', hematologic: 'Hematologic neoplasms', cns: 'CNS tumors', pan_cancer: 'Multiple cancer types'};
const roleNames = {oncogene: 'Oncogene', tumor_suppressor: 'Tumor suppressor', metabolic_driver: 'Metabolic driver', other: 'Role not assigned'};
function el(tag, attrs = {}, text = '') {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  node.textContent = text;
  return node;
}
const normalize = text => text.toLowerCase().normalize('NFKD').replace(/[–—−]/g, '-');
const disease = id => state.diseaseMap.get(id);
function configureTumorTypes(registry) {
  // Keep source IDs in the evidence files; resolve reviewed equivalents to one
  // shared record for display, search, filtering, and existing bookmarked URLs.
  const originals = new Map(state.diseases.map(d => [d.id, d]));
  const aliases = new Map();
  const canonicalRecords = new Map();
  for (const group of registry.groups) {
    if (!originals.has(group.canonical_id)) throw new Error(`Unknown canonical tumor: ${group.canonical_id}`);
    if (!group.member_ids.includes(group.canonical_id)) throw new Error('Canonical tumor must belong to its alias group');
    const members = group.member_ids.map(id => {
      if (!originals.has(id) || aliases.has(id)) throw new Error(`Invalid tumor alias: ${id}`);
      aliases.set(id, group.canonical_id);
      return originals.get(id);
    });
    canonicalRecords.set(group.canonical_id, {...originals.get(group.canonical_id), name: group.name,
      synonyms: [...new Set(members.flatMap(d => [d.name, ...d.synonyms]))].filter(name => name !== group.name)});
  }
  state.diseaseMap = new Map([...originals].map(([id, record]) =>
    [id, canonicalRecords.get(aliases.get(id)) || record]));
  state.diseases = [...new Map([...state.diseaseMap.values()].map(d => [d.id, d])).values()];
}
function isWithin(id, ancestor) {
  id = disease(id)?.id || id;
  ancestor = disease(ancestor)?.id || ancestor;
  const seen = new Set();
  while (id && !seen.has(id)) {
    if (id === ancestor) return true;
    seen.add(id);
    const parent = disease(id)?.parent_id;
    id = disease(parent)?.id || parent;
  }
  return false;
}
function matchesDisease(id) {
  return (!$('category').value || disease(id)?.category === $('category').value) &&
    (!$('tumor').value || isWithin(id, $('tumor').value));
}
function variantInContext(variant) {
  if ($('category').value && disease(variant.disease_id)?.category !== $('category').value) return false;
  const selected = $('tumor').value;
  if (!selected || selected === disease(variant.disease_id)?.id) return true;
  // A broad selection may display a more specific comment, with its own context visible.
  // A specific selection may inherit a broader comment only if explicitly permitted.
  return isWithin(variant.disease_id, selected) ||
    (variant.includes_descendants && isWithin(selected, variant.disease_id));
}
function commentsFor(gene) {
  return state.variants.filter(item => item.gene_id === gene.id && variantInContext(item));
}
function literatureObservationsFor(gene) {
  return (gene.literature_variant_observations || []).filter(variantInContext);
}
function siteInContext(item) {
  return !($('category').value || $('tumor').value) || item.disease_ids.some(matchesDisease);
}
function geneDiseaseIDs(gene) { return gene.disease_ids; }
const alterationScopes = {
  biological: 'Biological context', observation: 'Published observation',
  diagnostic: 'Diagnostic or classification evidence', prognostic: 'Prognostic evidence',
  predictive: 'Predictive evidence in the stated indication', clinical_study: 'Clinical study evidence',
  resistance_observation: 'Post-treatment resistance observation'
};
const fusionNormalize = text => normalize(text).replace(/[^a-z0-9]+/g, ' ').trim();
const clinicalClassNames = {
  clinically_established: 'Clinically proven treatment evidence',
  limited_clinical: 'Limited clinical evidence · treatment not established',
  indication_only: 'Indication context only · exact-pair response unverified',
  other_supported: 'Other supported evidence · treatment not established',
  observation_only: 'Unproven observation'
};
function fusionClinicalSettings(fusion) {
  return (fusion.clinical_assessment?.settings || []).filter(setting =>
    !($('category').value || $('tumor').value) ||
    (setting.scope_type === 'solid_tumors' ?
      (!$('category').value || ['solid', 'cns', 'pan_cancer'].includes($('category').value)) &&
      (!$('tumor').value || ['solid', 'cns'].includes(disease($('tumor').value)?.category)) :
      setting.disease_ids.some(matchesDisease)));
}
function fusionClinicalClass(fusion) {
  const category = fusion.clinical_assessment?.classification || 'observation_only';
  return category === 'clinically_established' && !fusionClinicalSettings(fusion).length ? 'other_context' : category;
}
function fusionClinicalLabel(fusion) {
  const category = fusionClinicalClass(fusion);
  return category === 'other_context' ? 'Treatment evidence established in another tumor setting' : clinicalClassNames[category];
}
function fusionScopeLabel(fusion) {
  const settings = fusionClinicalSettings(fusion);
  return settings.length ? 'Treatment evidence: ' + settings.map(s => s.tumor_scope).join(' · ') : fusion.tumor_contexts.join(' · ');
}
function fusionClinicalMatches(fusion) {
  const selected = $('fusion-evidence').value;
  const category = fusionClinicalClass(fusion);
  return !selected || (selected === 'not_established' ? category !== 'clinically_established' : category === selected);
}
function fusionsForGene(gene) { return state.fusionPartners.get(gene.id) || []; }
function indexFusionPartners(records) {
  const partners = new Map();
  for (const fusion of records) {
    for (const id of new Set(fusion.partners.map(p => p.hgnc_id))) {
      if (!partners.has(id)) partners.set(id, []);
      partners.get(id).push(fusion);
    }
  }
  return partners;
}
function fusionInContext(fusion) {
  return !($('category').value || $('tumor').value) || [...fusion.disease_ids, ...(fusion.clinical_disease_ids || [])].some(matchesDisease) || fusionClinicalSettings(fusion).length > 0;
}
function matchingFusions() {
  const tokens = fusionNormalize($('search').value).split(/\s+/).filter(Boolean);
  const nameScore = fusion => tokens.length ? Math.max(...[fusion.label, ...fusion.aliases].map(name => {
    const words = fusionNormalize(name).split(/\s+/);
    return tokens.every(token => words.includes(token)) ? (words.length === tokens.length ? 2 : 1) : 0;
  })) : 0;
  return state.fusions.filter(f => (!state.letter || f.label.startsWith(state.letter)) &&
    tokens.every(token => state.fusionSearchMap.get(f.id).includes(token)) && fusionInContext(f) && fusionClinicalMatches(f))
    .sort((a, b) => nameScore(b) - nameScore(a) || a.label.localeCompare(b.label));
}
function setMode(mode) {
  state.mode = mode === 'fusions' ? 'fusions' : 'genes'; state.letter = ''; state.selected = null;
  $('tumor').value = ''; populateTumors(); render();
}
function matchingGenes() {
  const tokens = normalize($('search').value.trim()).split(/\s+/).filter(Boolean);
  const symbolMatch = gene => Number(tokens.includes(normalize(gene.symbol)));
  const filteringTumors = $('category').value || $('tumor').value;
  return state.genes.filter(gene => (!state.letter || gene.symbol.startsWith(state.letter)) &&
    tokens.every(token => {
      if (filteringTumors && state.alterationSearchTerms.has(token)) {
        return gene.alteration_search?.[token]?.some(variantInContext);
      }
      return state.searchMap.get(gene.id).includes(token);
    }) &&
    (!filteringTumors || geneDiseaseIDs(gene).some(matchesDisease) ||
      gene.inherited_variant_disease_ids?.some(disease_id => variantInContext({disease_id, includes_descendants: true})) ||
      state.hotspotMap.get(gene.id)?.disease_ids.some(matchesDisease) || fusionsForGene(gene).some(fusionInContext)))
    .sort((a, b) => symbolMatch(b) - symbolMatch(a) || a.symbol.localeCompare(b.symbol));
}
function updateURL() {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries({q: $('search').value.trim(), category: $('category').value, tumor: $('tumor').value, letter: state.letter, gene: state.selected, view: state.tab === 'variants' ? 'variants' : ''})) {
    if (value && key !== 'gene') params.set(key, value);
  }
  if (state.mode === 'genes' && state.tab === 'fusions') params.set('view', 'fusions');
  if (state.mode === 'fusions') { params.set('mode', 'fusions'); if (state.selected) params.set('fusion', state.selected); params.delete('view'); }
  else if (state.selected) params.set('gene', state.selected);
  if (state.mode === 'fusions' && $('fusion-evidence').value) params.set('evidence', $('fusion-evidence').value);
  history.replaceState(null, '', `${location.pathname}${params.size ? '?' + params : ''}`);
}
function populateTumors() {
  const previous = $('tumor').value;
  $('tumor').replaceChildren(el('option', {value: ''}, 'All tumor types'));
  const somaticIDs = new Set(state.mode === 'fusions' ? state.fusions.flatMap(f => [...f.disease_ids, ...(f.clinical_disease_ids || [])]) : state.genes.flatMap(geneDiseaseIDs));
  if (state.mode === 'genes') {
    state.hotspots.forEach(h => h.disease_ids.forEach(id => somaticIDs.add(id)));
    state.fusions.forEach(f => [...f.disease_ids, ...(f.clinical_disease_ids || [])].forEach(id => somaticIDs.add(id)));
  }
  for (const id of [...somaticIDs]) {
    somaticIDs.delete(id);
    somaticIDs.add(disease(id)?.id || id);
  }
  // Include the ancestors of linked somatic diseases so broad categories remain selectable.
  for (const id of [...somaticIDs]) {
    let parent = disease(id)?.parent_id;
    const seen = new Set();
    while (parent && !seen.has(parent)) { seen.add(parent); somaticIDs.add(disease(parent)?.id || parent); parent = disease(parent)?.parent_id; }
  }
  state.diseases.filter(d => somaticIDs.has(d.id) && (!$('category').value || d.category === $('category').value))
    .sort((a, b) => a.name.localeCompare(b.name))
    .forEach(d => $('tumor').append(el('option', {value: d.id}, d.name)));
  if ([...$('tumor').options].some(o => o.value === previous)) $('tumor').value = previous;
}
function renderAlphabet() {
  $('alphabet').replaceChildren();
  for (const letter of ['', ...'ABCDEFGHIJKLMNOPQRSTUVWXYZ']) {
    const button = el('button', {type: 'button', id: `letter-${letter || 'all'}`, 'aria-pressed': String(letter === state.letter), 'aria-label': letter ? `${state.mode === 'fusions' ? 'Fusions' : 'Genes'} starting with ${letter}` : 'All first letters'}, letter || 'All');
    button.disabled = !!letter && !(state.mode === 'fusions' ? state.fusions.some(f => f.label.startsWith(letter)) : state.genes.some(g => g.symbol.startsWith(letter)));
    button.addEventListener('click', () => { state.letter = letter; render(); });
    $('alphabet').append(button);
  }
}
function render() {
  const focusID = document.activeElement?.id;
  $('copy-status').textContent = '';
  for (const mode of ['genes', 'fusions']) $(`mode-${mode}`).setAttribute('aria-pressed', String(state.mode === mode));
  $('browse-title').textContent = state.mode === 'fusions' ? 'Browse fusions' : 'Browse genes';
  $('fusion-evidence-field').hidden = state.mode !== 'fusions';
  $('fusion-evidence-summary').hidden = state.mode !== 'fusions';
  $('search').placeholder = state.mode === 'fusions' ? 'Fusion, partner, alias, tumor, or therapy…' : 'Gene, disease, pathway, or alteration…';
  $('search-help').textContent = state.mode === 'fusions' ? 'Try “EML4::ALK”, “ALK EML4”, “MLL”, or “synovial”. Either partner order finds the same catalog entry.' : 'Try “FLT3 ITD”, “MYCN amplification”, “IKZF1 deletion”, or “R132H”. All search words must match.';
  if (state.mode === 'fusions') {
    if (state.fusionLoaded) renderFusionBrowser();
    else renderPendingFusions();
    updateURL();
    return;
  }
  const genes = matchingGenes();
  if (!genes.some(g => g.id === state.selected)) state.selected = genes[0]?.id || null;
  $('result-count').textContent = `${genes.length} of ${state.genes.length.toLocaleString()} draft genes`;
  renderAlphabet();
  $('gene-list').replaceChildren();
  for (const gene of genes) {
    const item = el('li');
    const button = el('button', {type: 'button', id: `gene-${gene.id}`, class: 'gene-button', 'aria-current': String(state.selected === gene.id), 'aria-controls': 'entry'});
    button.append(el('strong', {}, gene.symbol), el('span', {}, gene.name), el('span', {class: 'gene-meta'}, `${roleNames[gene.roles[0]] || 'Gene'} · Draft`));
    button.addEventListener('click', () => { state.selected = gene.id; render(); });
    item.append(button); $('gene-list').append(item);
  }
  if (!genes.length) {
    $('gene-list').append(el('li', {class: 'empty'}, 'No genes match these filters.'));
    $('entry').replaceChildren(el('h2', {}, 'No matching genes'), el('p', {class: 'empty'}, 'Try a broader search or reset the filters. Tumor filters include only the disease associations currently assigned in these drafts.'));
    const reset = el('button', {type: 'button', class: 'quiet'}, 'Reset filters');
    reset.addEventListener('click', resetFilters); $('entry').append(reset);
  } else renderGeneSelection(genes.find(g => g.id === state.selected));
  updateURL();
  if (focusID && /^(letter-|gene-)/.test(focusID)) $(focusID)?.focus({preventScroll: true});
}

function loadingEntry(message) {
  const loading = el('p', {role: 'status', class: 'loading'}, message);
  $('entry').replaceChildren(loading);
  return loading;
}

function detailError(loading, error) {
  if (!loading.isConnected) return;
  loading.textContent = error.message;
  const retry = el('button', {type: 'button', class: 'quiet'}, 'Retry');
  retry.addEventListener('click', render);
  loading.after(retry);
}

function renderPendingFusions() {
  $('gene-list').replaceChildren();
  $('result-count').textContent = 'Loading fusion catalog…';
  $('fusion-evidence-summary').textContent = '';
  const loading = loadingEntry('Loading source-linked fusion drafts…');
  readOnce('browser/fusion-search.json')
    .then(index => {
      state.fusionSearchMap = new Map(Object.entries(index));
      state.fusionLoaded = true;
      if (loading.isConnected) render();
    }).catch(error => detailError(loading, error));
}

function renderGeneSelection(row) {
  const show = ({gene, details, sources}) => {
    Object.assign(state, {sources, variants: details.variants, disruptions: details.disruptions,
      fda: details.fda, intake: details.intake, copyNumberLoss: details.copy_number_loss || null});
    renderEntry(gene);
  };
  const cached = state.geneDetails.get(row.id);
  if (cached) { show(cached); return; }
  const loading = loadingEntry(`Loading ${row.symbol}…`);
  const bucket = String(row.bucket).padStart(2, '0');
  Promise.all([readOnce(row.path), readOnce(`browser/genes-${bucket}.json`)])
    .then(([gene, bundle]) => {
      const details = {gene, details: bundle.genes[row.id], sources: bundle.sources};
      if (!details.details) throw new Error(`Missing detail data for ${row.symbol}`);
      state.geneDetails.set(row.id, details);
      if (loading.isConnected) show(details);
    }).catch(error => detailError(loading, error));
}
function citationLabel(source) {
  return source.pmid ? `PMID ${source.pmid}` : source.citation_label || source.title;
}
function renderFusionBrowser() {
  const rows = matchingFusions();
  if (!rows.some(f => f.id === state.selected)) state.selected = rows[0]?.id || null;
  $('result-count').textContent = `${rows.length} of ${state.fusions.length} fusion drafts`;
  const proven = state.fusions.filter(f => f.clinical_assessment?.meets_clinical_threshold).length;
  $('fusion-evidence-summary').textContent = `${proven} entries meet the clinical treatment threshold in a listed setting. The remaining ${state.fusions.length - proven} retain their separate evidence status. Tumor filters also restrict the verified treatment setting.`;
  renderAlphabet(); $('gene-list').replaceChildren();
  for (const fusion of rows) {
    const item = el('li');
    const button = el('button', {type: 'button', class: 'gene-button', 'aria-current': String(state.selected === fusion.id), 'aria-controls': 'entry'});
    button.append(el('strong', {}, fusion.label), el('span', {}, fusionScopeLabel(fusion)), el('span', {class: 'gene-meta clinical-label'}, fusionClinicalLabel(fusion)), el('span', {class: 'gene-meta'}, fusionEvidenceLabel(fusion)));
    button.addEventListener('click', () => { state.selected = fusion.id; render(); });
    item.append(button); $('gene-list').append(item);
  }
  if (!rows.length) {
    $('gene-list').append(el('li', {class: 'empty'}, 'No fusion drafts match these filters.'));
    $('entry').replaceChildren(el('h2', {}, 'No matching fusions'), el('p', {class: 'empty'}, 'Try either partner name, a fusion alias, or reset the filters.'));
    const reset = el('button', {type: 'button', class: 'quiet'}, 'Reset filters'); reset.addEventListener('click', resetFilters); $('entry').append(reset); return;
  }
  renderFusionSelection(rows.find(f => f.id === state.selected));
}

function renderFusionSelection(row) {
  const cached = state.fusionDetails.get(row.id);
  if (cached) { renderFusionDetail(cached.fusion, cached.sources); return; }
  const loading = loadingEntry(`Loading ${row.label}…`);
  Promise.all([readOnce(`fusions/${row.id}.json`), readOnce(state.manifest.fusion_source_file)])
    .then(([fusion, sources]) => {
      state.fusionDetails.set(row.id, {fusion, sources});
      if (loading.isConnected) renderFusionDetail(fusion, sources);
    }).catch(error => detailError(loading, error));
}

function renderFusionDetail(fusion, sources) {
  const entry = $('entry'); entry.replaceChildren();
  entry.setAttribute('aria-label', `${fusion.label} fusion entry`);
  const heading = el('div', {class: 'entry-heading'});
  heading.append(el('h2', {}, fusion.label), el('span', {class: 'badge'}, 'Draft · specialist review pending')); entry.append(heading);
  entry.append(el('p', {class: 'notice entry-disclaimer'}, DISCLAIMER));
  entry.append(el('p', {class: 'context'}, 'Reported biological/occurrence contexts: ' + fusion.tumor_contexts.join(' · ')));
  entry.append(renderFusionClinicalAssessment(fusion, sources));
  if (fusion.evidence_scope === 'cohort_observation') entry.append(el('p', {class: 'notice'}, 'Cohort observation. The cited study reports this fusion in the listed specimens. Functional significance, diagnostic specificity, prognosis and treatment response have not been adjudicated for this entry.'));
  entry.append(el('p', {class: 'metadata'}, `${fusion.event_class.replaceAll('_', ' ')}${fusion.aliases.length ? ' · Also known as ' + fusion.aliases.join(', ') : ''}`));
  const partnerLinks = el('div', {class: 'tags', 'aria-label': 'Gene partners'});
  for (const partner of fusion.partners) {
    const gene = state.genes.find(g => g.id === partner.hgnc_id);
    if (gene) {
      const button = el('button', {type: 'button', class: 'quiet'}, `${partner.symbol} gene overview`);
      button.addEventListener('click', () => { state.mode = 'genes'; state.tab = 'fusions'; state.selected = gene.id; state.letter = ''; $('search').value = ''; $('category').value = ''; $('tumor').value = ''; populateTumors(); render(); });
      partnerLinks.append(button);
    } else partnerLinks.append(el('span', {class: 'tag'}, partner.symbol));
  }
  entry.append(partnerLinks);
  const sections = fusion.sections, ids = [...new Set([...fusion.report_comment.source_ids, ...fusionClinicalSettings(fusion).flatMap(s => [...s.clinical_source_ids, ...s.regulatory_source_ids])])];
  const sectionHeading = el('div', {class: 'section-heading'});
  const copy = el('button', {type: 'button', class: 'quiet'}, fusion.evidence_scope === 'cohort_observation' ? 'Copy observation draft' : 'Copy fusion draft');
  copy.addEventListener('click', () => copyDraft(fusionClinicalCopyPrefix(fusion, sources) + (fusion.evidence_scope === 'cohort_observation' ? 'Cohort observation; functional and clinical significance not adjudicated. ' : '') + sections.map(s => `${s.text} ${citationText(s.source_ids, sources)}`).join(' '), ids, sources, fusion.audit?.audited_on || fusion.editorial.drafted_on));
  sectionHeading.append(el('h3', {}, fusion.evidence_scope === 'cohort_observation' ? 'Fusion observation' : 'Report paragraph'), copy); entry.append(sectionHeading);
  const paragraph = el('p', {class: 'paragraph'});
  sections.forEach((s, i) => { if (i) paragraph.append(document.createTextNode(' ')); paragraph.append(citeText(s, ids, 'span', sources)); }); entry.append(paragraph);
  const audit = el('details', {class: 'association-group evidence-review'});
  audit.append(el('summary', {}, 'Evidence audit and remaining limits'));
  audit.append(el('p', {}, fusion.audit?.summary || 'Source review recorded; specialist approval remains pending.'));
  const decisions = el('ul');
  for (const s of sections) {
    const label = s.kind.replaceAll('_', ' '), status = ({primary_fulltext_supported: 'primary results checked', primary_abstract_supported: 'primary abstract checked', official_regulatory_supported: 'official regulatory evidence checked', reference_supported: 'gene, identity or authoritative reference checked'})[s.fulltext_audit_status] || 'review pending';
    const item = el('li', {}, `${label}: ${status}.${s.evidence_type ? ' Evidence type: ' + s.evidence_type.replaceAll('_', ' ') + '.' : ''}${s.tumor_contexts?.length ? ' Scope: ' + s.tumor_contexts.join('; ') + '.' : ''}`);
    for (const evidence of s.audit_evidence || []) {
      item.append(document.createTextNode(' '), el('a', {href: evidence.url, target: '_blank', rel: 'noopener noreferrer'}, evidence.location || 'Evidence location'));
    }
    decisions.append(item);
  }
  audit.append(decisions); entry.append(audit, renderSources(ids, sources));
  entry.append(el('p', {class: 'review-line'}, `Evidence audit ${fusion.audit?.audited_on || 'pending'} · Specialist review pending. Held claims are excluded from this paragraph.`));
}
function fusionEvidenceLabel(fusion) {
  if (fusion.evidence_scope === 'cohort_observation') return 'Cohort observation · Draft';
  if (fusion.evidence_scope === 'pair_specific_review') return 'Pair-specific evidence · Draft';
  return fusion.audit?.status === 'primary_fulltext_supported' ? 'Primary results checked · Draft' : 'Reference-supported · Draft';
}
function fusionClinicalCopyPrefix(fusion, sources) {
  const settings = fusionClinicalSettings(fusion);
  return `${fusionClinicalLabel(fusion)}. ${settings.length ? 'Verified settings: ' + settings.map(s => `${s.therapy} — ${s.tumor_scope}. ${s.clinical_result} ${citationText(s.clinical_source_ids, sources)} Indication: ${s.indication} ${citationText(s.regulatory_source_ids, sources)} ${s.limitations}`).join(' ') : 'No established exact-pair treatment claim is assigned in the selected setting.'} `;
}
function renderFusionClinicalAssessment(fusion, sources) {
  const assessment = fusion.clinical_assessment;
  const box = el('section', {class: `clinical-assessment ${fusionClinicalClass(fusion) === 'clinically_established' ? 'clinical-established' : ''}`, 'aria-label': 'Clinical treatment evidence'});
  box.append(el('h3', {}, fusionClinicalLabel(fusion)), el('p', {}, assessment?.reason || 'Clinical treatment evidence has not been verified.'));
  if (fusionClinicalClass(fusion) === 'other_context') box.append(el('p', {}, 'The verified treatment evidence below applies to a different tumor setting from the selected filter.'));
  for (const setting of assessment?.settings || []) {
    const detail = el('div', {class: 'clinical-setting'});
    detail.append(el('strong', {}, `${setting.therapy} · ${setting.tumor_scope}`), el('p', {}, setting.clinical_result), el('p', {}, `Indication: ${setting.indication}`));
    if (setting.limitations) detail.append(el('p', {class: 'metadata'}, setting.limitations));
    const ids = [...new Set([...setting.clinical_source_ids, ...setting.regulatory_source_ids])];
    detail.append(renderSources(ids, sources));
    box.append(detail);
  }
  if (assessment?.focused_check) {
    box.append(el('p', {class: 'metadata'}, assessment.focused_check.finding));
    box.append(el('a', {href: `curation/fusions/${assessment.focused_check.ledger}`}, 'Focused clinical review sources and limits'));
  }
  box.append(el('p', {class: 'metadata'}, 'Treatment classification is separate from diagnostic validity and biological evidence. An unverified exact-pair result does not establish nonactionability or rule out eligibility under a broader biomarker indication.'));
  return box;
}
function citationText(ids, registry = state.sources) {
  return `(${ids.map(id => citationLabel(registry.find(s => s.id === id))).join(', ')})`;
}
function citeText(section, sourceIDs, tag = 'span', registry = state.sources) {
  const span = el(tag, {}, section.text);
  span.append(document.createTextNode(' ('));
  section.source_ids.forEach((id, index) => {
    const source = registry.find(s => s.id === id);
    if (index) span.append(document.createTextNode(', '));
    span.append(el('a', {href: source.url, target: '_blank', rel: 'noopener noreferrer', 'aria-label': `${citationLabel(source)}: ${source.title}`, title: source.title}, citationLabel(source)));
  });
  span.append(document.createTextNode(')'));
  return span;
}
function renderEntry(gene) {
  const entry = $('entry'); entry.replaceChildren();
  entry.setAttribute('aria-label', `${gene.symbol} gene entry`);
  const heading = el('div', {class: 'entry-heading'});
  const name = el('div');
  name.append(el('h2', {}, gene.symbol), el('p', {class: 'gene-name'}, gene.name));
  heading.append(name, el('span', {class: 'badge'}, 'Draft · unreviewed')); entry.append(heading);
  entry.append(el('p', {class: 'notice entry-disclaimer'}, DISCLAIMER));
  entry.append(el('p', {class: 'metadata'}, `${gene.id} · NCBI Gene ${gene.ncbi_gene_id} · Aliases: ${gene.aliases.join(', ')}`));
  const tags = el('div', {class: 'tags'});
  [...gene.roles.map(r => roleNames[r] || r), ...gene.pathways].forEach(text => tags.append(el('span', {class: 'tag'}, text)));
  entry.append(tags);
  const variants = commentsFor(gene);
  const tabs = el('div', {class: 'tabs', role: 'tablist', 'aria-label': 'Entry sections'});
  const extraCount = state.hotspotCache.has(gene.id) ? state.hotspotCache.get(gene.id).filter(siteInContext).length : state.hotspotMap.get(gene.id)?.site_count || 0;
  const disruptionCount = state.disruptions.filter(d => d.gene_id === gene.id && siteInContext(d)).length;
  const relatedFusions = fusionsForGene(gene).filter(fusionInContext);
  const literatureObservations = literatureObservationsFor(gene);
  const copyNumberLoss = copyNumberLossForContext();
  const copyNumberCount = copyNumberLoss?.drafts.length || 0;
  const tabEntries = [['gene', 'Gene overview'], ['variants', `Variant comments (${variants.length + extraCount + disruptionCount + literatureObservations.length + copyNumberCount})`], ['fusions', `Fusions (${relatedFusions.length})`]];
  tabEntries.forEach(([tab, label], index) => {
    const button = el('button', {type: 'button', id: `tab-${tab}`, role: 'tab', 'aria-selected': String(state.tab === tab), 'aria-controls': `panel-${tab}`, tabindex: state.tab === tab ? '0' : '-1'}, label);
    button.addEventListener('click', () => { state.tab = tab; render(); $(`tab-${tab}`).focus(); });
    button.addEventListener('keydown', event => {
      if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
      event.preventDefault();
      state.tab = event.key === 'Home' ? 'gene' : event.key === 'End' ? 'fusions' : tabEntries[(index + (event.key === 'ArrowLeft' ? 2 : 1)) % tabEntries.length][0];
      render(); $(`tab-${state.tab}`).focus();
    });
    tabs.append(button);
  });
  entry.append(tabs);
  const panel = el('section', {id: `panel-${state.tab}`, role: 'tabpanel', 'aria-labelledby': `tab-${state.tab}`, tabindex: '0'});
  if (state.tab === 'gene') renderGenePanel(panel, gene);
  else if (state.tab === 'fusions') {
    if (!relatedFusions.length) panel.append(el('p', {class: 'empty'}, 'No audited fusion draft for this partner matches the selected tumor scope.'));
    for (const fusion of relatedFusions) {
      const button = el('button', {type: 'button', class: 'quiet fusion-link'}, fusion.label);
      button.addEventListener('click', () => { state.mode = 'fusions'; state.selected = fusion.id; state.letter = ''; $('fusion-evidence').value = ''; $('search').value = ''; $('category').value = ''; $('tumor').value = ''; populateTumors(); render(); });
      panel.append(button, el('p', {class: 'metadata'}, fusionScopeLabel(fusion)), el('p', {class: 'clinical-label'}, fusionClinicalLabel(fusion)));
    }
  }
  else {
    if (variants.length) renderVariants(panel, variants);
    if (copyNumberLoss) renderCopyNumberLoss(panel, copyNumberLoss);
    if (state.intake.length) renderIntake(panel);
    if (literatureObservations.length) {
      const section = el('section', {class: 'literature-variants'});
      section.append(el('h3', {}, 'Published variant observations'));
      for (const observation of literatureObservations) {
        section.append(el('p', {}, observation.labels.join(', ')));
        section.append(citeText(observation, observation.source_ids));
        section.append(el('p', {class: 'metadata'}, `${disease(observation.disease_id).name} · ${observation.classification}`));
      }
      panel.append(section);
    }
    renderHotspots(panel, gene);
  }
  entry.append(panel);
  entry.append(el('p', {class: 'review-line'}, `Revision ${gene.editorial.revision} · Sources checked ${gene.editorial.sources_checked_on} · Specialist review pending`));
}
function renderGenePanel(panel, gene) {
  const sections = gene.report_summary ? Object.values(gene.report_summary) : ['function', 'germline', 'somatic'].map(key => gene.summary[key]);
  const associations = [...gene.germline_associations, ...gene.somatic_associations, ...gene.mosaic_associations];
  const sourceIDs = [...new Set([...sections.flatMap(s => s.source_ids), ...associations.flatMap(a => a.source_ids)])];
  const heading = el('div', {class: 'section-heading'});
  const copy = el('button', {type: 'button', class: 'quiet'}, 'Copy draft paragraph');
  copy.addEventListener('click', () => copyDraft(sections.map(s => `${s.text} ${citationText(s.source_ids)}`).join(' '), [...new Set(sections.flatMap(s => s.source_ids))], state.sources, gene.editorial.sources_checked_on));
  heading.append(el('h3', {}, 'Report paragraph'), copy); panel.append(heading);
  const paragraph = el('p', {class: 'paragraph'});
  sections.forEach((section, index) => { if (index) paragraph.append(document.createTextNode(' ')); paragraph.append(citeText(section, sourceIDs)); });
  panel.append(paragraph);
  if (gene.report_gaps?.length) {
    const gaps = gene.report_gaps.map(g => g.startsWith('germline') ? 'germline' : 'somatic').join(' and ');
    panel.append(el('p', {class: 'metadata'}, `Curation pending: ${gaps} disease associations. Unsupported associations are omitted from the report paragraph.`));
  }
  const associationDetails = el('details', {class: 'association-details'});
  associationDetails.append(el('summary', {}, 'View disease associations'));
  const groups = el('div', {class: 'association-groups'});
  for (const [key, label] of [['germline_associations', 'Inherited disease'], ['somatic_associations', 'Somatic cancer associations'], ['mosaic_associations', 'Postzygotic mosaic disease']]) {
    if (key === 'mosaic_associations' && !gene[key].length) continue;
    const group = el('section', {class: `association-group${key === 'mosaic_associations' ? ' mosaic' : ''}`});
    group.append(el('h3', {}, label));
    if (!gene[key].length) group.append(el('p', {}, key === 'somatic_associations'
      ? 'No tumor-specific somatic association is assigned in this draft.'
      : 'No constitutional disease link is assigned in this draft. See the paragraph for evidence limitations.'));
    else {
      const list = el('ul');
      gene[key].forEach(a => {
        const d = disease(a.disease_id);
        const item = el('li');
        item.append(citeText({text: d.name, source_ids: a.source_ids}, sourceIDs));
        item.append(el('p', {class: 'metadata'}, a.mechanism));
        list.append(item);
      });
      group.append(list);
    }
    groups.append(group);
  }
  associationDetails.append(groups); panel.append(associationDetails);
  if (gene.review_notes) {
    const notes = el('details', {class: 'association-group evidence-review'});
    notes.append(el('summary', {}, 'View curation notes'), citeText(gene.review_notes, gene.review_notes.source_ids, 'p'));
    panel.append(notes);
    for (const id of gene.review_notes.source_ids) if (!sourceIDs.includes(id)) sourceIDs.push(id);
  }
  panel.append(renderSources(sourceIDs));
  renderFDA(panel, gene);
}
// Current-label check results (curation/fda-label-check.json); a label match is never an eligibility determination.
const LABEL_STATUS = {
  current_label_biomarker_present: 'Biomarker named in the current label',
  current_label_biomarker_in_other_section: 'Mentioned in the current label, outside the selection sections',
  current_label_drug_confirmed: 'Drug has a current label',
  biomarker_not_found_in_current_label: 'Biomarker not found in the current label',
  no_current_nda_bla_label_found: 'No current NDA/BLA label found in DailyMed',
  group_label_not_drug_specific: 'Class-level test; no single drug label',
};
function renderLabelCheck(item, ref) {
  const check = ref.label_check;
  if (!check) return;
  const box = el('div', {class: 'label-check'});
  const line = el('p');
  line.append(el('span', {class: 'tag'}, LABEL_STATUS[ref.review_status] || ref.review_status), ` Checked ${check.checked_on}`);
  if (check.label_url) { line.append(' against '); line.append(el('a', {href: check.label_url, target: '_blank', rel: 'noopener noreferrer'}, `${check.label_title || 'the current label'} (DailyMed)`)); }
  line.append('.');
  box.append(line);
  if (check.note) box.append(el('p', {class: 'label-note'}, check.note));
  const match = ref.indication_match;
  if (match?.indications?.length) {
    const list = el('ul', {class: 'indication-list'});
    for (const ind of match.indications) {
      const parts = [ind.disease, ind.biomarker_criterion, ind.setting, ind.prior_therapy && `after ${ind.prior_therapy}`, ind.combination && `with ${ind.combination}`, ind.age, ind.approval_type === 'accelerated' ? 'accelerated approval' : ''].filter(Boolean);
      list.append(el('li', {}, `${ind.label_section ? ind.label_section + ': ' : ''}${parts.join('; ')}`));
    }
    box.append(el('p', {class: 'label-note'}, 'Matching labeled indications:'), list);
  } else if (match?.status === 'no_matching_indication') {
    box.append(el('p', {class: 'label-note'}, 'No current labeled indication is defined by this biomarker; it appears as study, safety or exclusion context.'));
  }
  item.append(box);
}
function renderFDAEvidence(panel, refs, exclusions = []) {
  const details = el('details', {class: 'fda-evidence'});
  details.append(el('summary', {}, 'View FDA source references'));
  const unique = [...new Map(refs.map(ref => [[ref.therapy, ref.context, ref.criteria, exclusions.includes(ref.id)].join('|'), ref])).values()];
  for (const ref of unique) {
    const item = el('details', {class: 'fda-reference'});
    item.append(el('summary', {}, `${ref.therapy} · ${ref.context}`));
    const status = exclusions.includes(ref.id) || ref.evidence_types.includes('negative_or_exclusion_biomarker_possible')
      ? 'Possible exclusion or negative biomarker in source text · applicability unverified'
      : ref.eligibility_asserted ? 'Applicability adjudicated for the cited indication' : 'Source text match · applicability unverified';
    item.append(el('p', {class: 'metadata'}, status));
    item.append(citeText({text: ref.criteria, source_ids: ref.source_ids}, ref.source_ids, 'p'));
    renderLabelCheck(item, ref);
    const list = el('ul');
    ref.links.forEach(link => { const li = el('li'); li.append(el('a', {href: link.url, target: '_blank', rel: 'noopener noreferrer'}, link.title || 'FDA label / approval record')); list.append(li); });
    item.append(list); details.append(item);
  }
  panel.append(details);
}
function renderFDA(panel, gene) {
  const refs = state.fda.filter(r => r.gene_ids.includes(gene.id));
  if (!refs.length) return;
  const section = el('section', {class: 'fda-references'});
  section.append(el('h3', {}, 'FDA source index'));
  section.append(el('p', {class: 'metadata'}, 'Gene-linked source references. Check the specific biomarker, tumor and indication in each source.'));
  renderFDAEvidence(section, refs);
  panel.append(section);
}
function draftCard(record, title, context, {regulatory = true} = {}) {
  const card = el('details', {class: 'variant-card'});
  card.append(el('summary', {}, title), el('p', {class: 'notice'}, DISCLAIMER));
  const comment = record.report_comment || record.comment;
  card.append(citeText(comment, comment.source_ids, 'p'));
  const technical = el('details'); technical.append(el('summary', {}, 'Applicability and annotation notes'));
  if (context) technical.append(el('p', {class: 'context'}, context));
  const notes = el('ul');
  (record.applicability_notes || []).forEach(note => notes.append(el('li', {}, note)));
  technical.append(notes); card.append(technical);
  const exclusions = record.fda_exclusion_reference_ids || [];
  const regulatoryIDs = [...(record.fda_reference_ids || []), ...exclusions];
  const refs = regulatory ? state.fda.filter(ref => regulatoryIDs.includes(ref.id)) : [];
  if (refs.length) renderFDAEvidence(card, refs, exclusions);
  const copy = el('button', {type: 'button', class: 'quiet'}, 'Copy draft comment');
  copy.addEventListener('click', () => copyDraft(`${comment.text} ${citationText(comment.source_ids)}`, comment.source_ids));
  card.append(copy, renderSources(comment.source_ids));
  return card;
}
async function renderHotspots(panel, gene) {
  const disruptions = state.disruptions.filter(d => d.gene_id === gene.id && siteInContext(d));
  disruptions.forEach(d => panel.append(draftCard(d, d.label, 'Conditional loss-of-function interpretation · gene-level disease evidence')));
  const index = state.hotspotMap.get(gene.id);
  const copyNumberCount = copyNumberLossForContext()?.drafts.length || 0;
  const literatureCount = literatureObservationsFor(gene).length;
  if (!index && !disruptions.length && !commentsFor(gene).length && !literatureCount && !copyNumberCount) panel.append(el('p', {class: 'empty'}, 'No hotspot or disruption comment is assigned to this gene in the selected context.'));
  if (index) {
    const loading = el('p', {role: 'status'}, 'Loading source-linked hotspot comments…'); panel.append(loading);
    try {
      if (!state.hotspotCache.has(gene.id)) state.hotspotCache.set(gene.id, await readOnce(index.file));
      if (!panel.isConnected) return;
      loading.remove();
      const input = el('input', {type: 'search', id: 'site-search', placeholder: 'Filter residues or observed alleles, e.g. V600E'});
      const label = el('label', {for: 'site-search'}, 'Filter hotspot and allele comments');
      const count = el('p', {role: 'status'}); const list = el('div');
      panel.append(label, input, count, list);
      const items = state.hotspotCache.get(gene.id).filter(siteInContext);
      $('tab-variants').textContent = `Variant comments (${items.length + disruptions.length + commentsFor(gene).length + literatureCount + copyNumberCount})`;
      const draw = () => {
        const q = normalize(input.value.trim());
        const filtered = items.filter(s => normalize([s.residue, ...s.alleles.filter(siteInContext).map(a => a.label)].join(' ')).includes(q));
        count.textContent = `${filtered.length} of ${items.length} hotspot sites in this tumor context. Open a site for its draft and observed allele comments.`;
        list.replaceChildren();
        for (const site of filtered) {
          const context = `${site.releases.join(', ').toUpperCase()} · ${site.kind.replaceAll('_', ' ')} · Source transcript: ${site.source_transcript || 'not supplied'}`;
          const matchingAlleles = site.alleles.filter(siteInContext);
          const card = draftCard(site, `${gene.symbol} ${site.residue} · ${matchingAlleles.length} observed alleles`, context, {regulatory: false});
          const contexts = el('details'); contexts.append(el('summary', {}, 'View all reported tumor contexts'), el('p', {}, [...new Set(site.disease_ids.map(id => disease(id).name))].join('; ') || 'not supplied')); card.append(contexts);
          if (matchingAlleles.length) {
            const alleles = el('details');
            alleles.append(el('summary', {}, `Observed allele drafts (${matchingAlleles.length})`));
            alleles.append(el('p', {class: 'metadata'}, 'Allele observations use the tumor contexts recorded for that allele in the source cohorts.'));
            let built = false;
            alleles.addEventListener('toggle', () => {
              if (!alleles.open || built) return;
              built = true;
              matchingAlleles.forEach(a => {
                const contexts = [...new Set(a.disease_ids.map(id => disease(id)?.name).filter(Boolean))];
                const alleleCard = draftCard(a, `${gene.symbol} ${a.label}`, 'Source protein annotation; clinical HGVS mapping and allele-specific significance need review.');
                alleleCard.append(el('p', {class: 'context'}, contexts.length ? `Reported tumor contexts: ${contexts.join(' · ')}` : 'Allele-level tumor context was unavailable.'));
                alleles.append(alleleCard);
              });
            });
            card.append(alleles);
          }
          list.append(card);
        }
      };
      input.addEventListener('input', draw); draw();
    } catch (error) { loading.textContent = `Hotspot comments could not load: ${error.message}`; }
  }
  renderFDA(panel, gene);
}
function renderVariants(panel, variants) {
  if (!variants.length) {
    panel.append(el('p', {class: 'empty'}, 'No pilot hotspot comments are available for this gene in the selected tumor context. This does not imply that clinically relevant alterations are absent.'));
    return;
  }
  for (const variant of variants) {
    const comment = variant.comment;
    const sourceIDs = [...new Set([...variant.comment.source_ids, ...variant.selector.source_ids])];
    const card = el('section', {class: 'variant-card'});
    const top = el('div', {class: 'variant-top'});
    top.append(el('h3', {}, variant.label), el('span', {class: 'badge'}, 'Draft')); card.append(top);
    const context = `${disease(variant.disease_id).name} · ${alterationScopes[variant.interpretation_scope]}`;
    card.append(el('p', {class: 'context'}, context));
    const selector = variant.selector;
    const hgvs = [[selector.transcript, selector.hgvs_c].filter(Boolean).join(':'), selector.hgvs_p].filter(Boolean);
    if (hgvs.length) card.append(el('p', {class: 'hgvs'}, hgvs.join(' · ')));
    card.append(el('p', {class: 'metadata'}, selector.definition));
    if (selector.rna_junction) card.append(el('p', {class: 'metadata'}, `RNA junction E${selector.rna_junction.join(' → E')} (conventional exon numbering)`));
    if (selector.copy_number) {
      const {extent, assay, criterion, baseline} = selector.copy_number;
      const copyNumber = el('dl', {class: 'alteration-fields'});
      for (const [label, value] of [['Extent', extent], ['Assay', assay], ['Criterion', criterion], ['Baseline', baseline]]) {
        copyNumber.append(el('dt', {}, label), el('dd', {}, value));
      }
      card.append(copyNumber);
    }
    const p = el('p', {class: 'paragraph'}); p.append(citeText(comment, sourceIDs)); card.append(p);
    const notes = el('ul'); variant.applicability_notes.forEach(note => notes.append(el('li', {}, note))); card.append(notes);
    const copy = el('button', {type: 'button', class: 'quiet'}, 'Copy draft comment');
    copy.addEventListener('click', () => copyDraft(`${context}\n${comment.text} ${citationText(comment.source_ids)}`, comment.source_ids, state.sources, variant.editorial.sources_checked_on));
    card.append(copy, renderSources(sourceIDs)); panel.append(card);
  }
}

function renderIntake(panel) {
  const intake = el('details', {class: 'association-group'});
  intake.append(el('summary', {}, `Submitted alteration scope (${state.intake.length})`));
  intake.append(el('p', {class: 'metadata'}, 'Curation intake from the submitted table. These rows record proposed scope and are shown outside the report comments.'));
  for (const row of state.intake) {
    intake.append(el('h4', {}, row.section));
    const fields = el('dl', {class: 'alteration-fields'});
    for (const [key, value] of Object.entries(row.fields)) fields.append(el('dt', {}, key), el('dd', {}, value));
    intake.append(fields);
  }
  panel.append(intake);
}
function copyNumberLossForContext() {
  return $('tumor').value || $('category').value ? null : state.copyNumberLoss;
}
function renderCopyNumberLoss(panel, reference) {
  const section = el('details', {class: 'association-group'});
  section.append(el('summary', {}, 'General copy-number loss drafts'));
  const notes = el('ul');
  reference.notes.forEach(note => notes.append(el('li', {}, note)));
  section.append(notes);
  for (const draft of reference.drafts) {
    const card = el('section', {class: 'variant-card'});
    card.append(el('h4', {}, draft.label), citeText(draft, draft.source_ids, 'p'));
    const copy = el('button', {type: 'button', class: 'quiet'}, `Copy ${draft.label.toLowerCase()} draft`);
    copy.addEventListener('click', () => copyDraft(
      `${draft.text} ${citationText(draft.source_ids)}`, draft.source_ids, state.sources, reference.checked_on));
    card.append(copy);
    section.append(card);
  }
  for (const note of reference.context) section.append(citeText(note, note.source_ids, 'p'));
  const sourceIDs = [...new Set([...reference.source_ids, ...reference.context.flatMap(note => note.source_ids)])];
  section.append(renderSources(sourceIDs));
  panel.append(section);
}
function renderSources(ids, registry = state.sources) {
  const details = el('details', {class: 'source-list'});
  details.append(el('summary', {}, `Sources & provenance (${ids.length})`));
  const list = el('ul');
  ids.forEach(id => {
    const source = registry.find(s => s.id === id);
    const item = el('li');
    item.append(el('a', {href: source.url, target: '_blank', rel: 'noopener noreferrer'}, `${citationLabel(source)} — ${source.title}`));
    item.append(el('small', {}, `${source.publisher || source.kind.replaceAll('_', ' ')} · Accessed ${source.accessed_on}${source.pmid ? ' · PMID ' + source.pmid : ''}`));
    if (source.version) item.append(el('small', {}, source.version));
    list.append(item);
  });
  details.append(list); return details;
}
async function copyDraft(text, ids, registry = state.sources, checkedOn = '2026-11-26') {
  const sources = ids.map(id => { const s = registry.find(s => s.id === id); return `${citationLabel(s)} — ${s.title}: ${s.url}`; }).join('\n');
  const attribution = ids.some(id => id.startsWith('hotspots-')) ? '\n\nContains information from Cancer Hotspots (https://www.cancerhotspots.org/), made available under the Open Database License (ODbL 1.0): https://opendatacommons.org/licenses/odbl/1-0/.' : '';
  const content = `${DISCLAIMER}\nDRAFT — specialist review pending\n${text}\n\nSources checked ${checkedOn}\n${sources}${attribution}`;
  try {
    await navigator.clipboard.writeText(content);
    $('copy-status').textContent = 'Copied with draft status and source links.';
  } catch {
    $('copy-status').textContent = 'Clipboard access is unavailable. Select and copy the visible text and its sources.';
  }
}
function resetFilters() {
  $('search').value = ''; $('category').value = ''; $('tumor').value = ''; $('fusion-evidence').value = ''; state.letter = '';
  populateTumors(); render();
}
async function loadJSON(path) {
  const url = new URL(path, new URL('data/', location.href));
  // Manifest paths must stay in the local data directory.
  const base = new URL('data/', location.href);
  if (url.origin !== base.origin || !url.pathname.startsWith(base.pathname)) throw new Error('Invalid data path');
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Could not load ${path} (${response.status})`);
  return response.json();
}
function readOnce(path) {
  if (!state.requests.has(path)) {
    state.requests.set(path, loadJSON(path).catch(error => {
      state.requests.delete(path);
      throw error;
    }));
  }
  return state.requests.get(path);
}
async function init() {
  try {
    const manifest = await loadJSON('manifest.json');
    const [index, diseases, fusionDiseases, tumorTypes] = await Promise.all([
      loadJSON('browser/index.json'), loadJSON(manifest.disease_file),
      loadJSON(manifest.fusion_disease_file), loadJSON('tumor-type-aliases.json')
    ]);
    const {genes, hotspots, fusions, variant_count} = index;
    const diseaseIDs = new Set(diseases.map(d => d.id));
    Object.assign(state, {manifest, genes, hotspots, fusions, fusionPartners: indexFusionPartners(fusions),
      diseases: [...diseases, ...fusionDiseases.filter(d => !diseaseIDs.has(d.id))]});
    state.hotspotMap = new Map(hotspots.map(h => [h.gene_id, h]));
    configureTumorTypes(tumorTypes);
    state.searchMap = new Map(genes.map(g => [g.id, normalize(g.search)]));
    state.alterationSearchTerms = new Set(genes.flatMap(g => Object.keys(g.alteration_search || {})));
    const params = new URLSearchParams(location.search);
    state.mode = params.get('mode') === 'fusions' ? 'fusions' : 'genes';
    if (['clinically_established','not_established','limited_clinical','indication_only','other_supported','observation_only'].includes(params.get('evidence'))) $('fusion-evidence').value = params.get('evidence');
    $('search').value = params.get('q') || '';
    if (Object.hasOwn(categories, params.get('category'))) $('category').value = params.get('category');
    populateTumors();
    const tumorID = disease(params.get('tumor'))?.id;
    if ([...$('tumor').options].some(o => o.value === tumorID)) $('tumor').value = tumorID;
    const letter = params.get('letter') || '';
    state.letter = /^[A-Z]$/.test(letter) ? letter : '';
    state.selected = state.mode === 'fusions' ? (state.fusions.some(f => f.id === params.get('fusion')) ? params.get('fusion') : null) : (genes.some(g => g.id === params.get('gene')) ? params.get('gene') : null);
    state.tab = ['variants', 'fusions'].includes(params.get('view')) ? params.get('view') : 'gene';
    $('gene-total').textContent = genes.length.toLocaleString(); $('variant-total').textContent = variant_count.toLocaleString();
    $('search').addEventListener('input', render);
    $('fusion-total').textContent = state.fusions.length.toLocaleString();
    for (const mode of ['genes', 'fusions']) { $(`mode-${mode}`).disabled = false; $(`mode-${mode}`).addEventListener('click', () => setMode(mode)); }
    $('category').addEventListener('change', () => { populateTumors(); render(); });
    $('tumor').addEventListener('change', render);
    $('fusion-evidence').addEventListener('change', render);
    $('reset').addEventListener('click', resetFilters);
    for (const id of ['search', 'category', 'tumor', 'fusion-evidence', 'reset']) $(id).disabled = false;
    render();
  } catch (error) {
    $('result-count').textContent = 'Examples unavailable';
    $('entry').replaceChildren(el('h2', {}, 'Unable to load the pilot'), el('p', {class: 'empty'}, 'Serve this folder through HTTP using the command in the plan. If already served, check that all data files are present and reload.'), el('p', {class: 'metadata'}, error.message));
  }
}
init();
