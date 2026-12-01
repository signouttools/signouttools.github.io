"""Refresh human-readable current coverage and all-gene draft export."""
import json,collections
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads(p.read_text())
r=load(root/'data/hotspot-import.json');f=load(root/'data/fda-review.json');genes=load(root/'data/gene-index.json');sites=load(root/'data/hotspots.json');ds=load(root/'data/disruption-comments.json');sources={s['id']:s for s in load(root/'data/sources.json')};by={g['id']:g for g in genes}
supplements=[]
for reason,label in [('Requested alteration intake.','alteration-intake'),('SARA tumor suppressor evidence review.','SARA review')]:
 count=sum(g['selection_reason']==reason for g in genes)
 if count:supplements.append(f'{count} {label} genes')
intake_note=', '+', '.join(supplements[:-1])+(', ' if len(supplements)>1 else '')+'and '+supplements[-1] if supplements else ''
def cited(section):
 return section['text']+' ('+', '.join('['+('PMID '+str(sources[s]['pmid']) if sources[s].get('pmid') else sources[s]['citation_label'])+']('+sources[s]['url']+')' for s in section['source_ids'])+').'
text=['# Gene paragraph drafts','',r['disclaimer'],'',f'All {len(genes):,} entries remain drafts. Includes the original 1,133-gene roster, {len(r["added_genes"])} hotspot supplement genes{intake_note}. See EVIDENCE-REVIEW.md and HOTSPOT-REVIEW.md for limitations.','']
for g in genes:
 text+=['## '+g['symbol'],'',r['disclaimer'],'',' '.join(cited(part) for part in g.get('report_summary',g['summary']).values()),'']
 if g.get('report_gaps'):text+=['Curation note (outside report text): '+', '.join(g['report_gaps'])+'.','']
(root/'DRAFTS.md').write_text('\n'.join(text))
text=['# Cancer Hotspots import and FDA evidence review','',r['disclaimer'],'','Updated 2026-11-26. The user authorized stage-two drafting while unresolved stage-one evidence remains open. No entry is approved for clinical use.','','## Coverage','',f'- **{len(genes):,} gene drafts**: original 848 + 285 roster, {len(r["added_genes"])} hotspot supplement genes{intake_note}.',f'- **{r["canonical_hotspot_gene_count"]} distinct HGNC genes** from {r["hotspot_gene_count"]} submitted symbols across all three original release workbooks. **Zero unrepresented genes.**',f'- **{r["site_count"]:,} residue/indel-region records** and **{r["allele_count"]:,} source allele annotations**, each with a cited recurrence draft.',f'- **{len(ds)} conditional disruption/truncation comments** for genes selected for loss-of-function review. These do not classify every truncation as pathogenic.','- The original two disease-specific pilot comments are preserved byte-for-byte.','- The union is not a count of independently validated drivers; some V1-only observations are historical.','','## Release provenance','','| Workbook | Sheet | Data rows imported |','| --- | --- | ---: |']
text += [f'| {s["workbook"]} | {s["sheet"]} | {s["imported_rows"]:,} |' for s in r['sheets']]
text += ['','Source membership is recorded separately from workbook location. V3 has 164 new hotspot residues plus cumulative SNV and indel allele sheets, including rows labeled V2. The V1 and V2 API responses were identical at retrieval, so release membership is derived from the original workbooks. Observations from different sheets and releases overlap and must not be summed.','','V1: [PMID 26619011](https://pubmed.ncbi.nlm.nih.gov/26619011/). V2: [PMID 29247016](https://pubmed.ncbi.nlm.nih.gov/29247016/). V3: [PMID 41895280](https://pubmed.ncbi.nlm.nih.gov/41895280/). Original files and SHA-256 receipts are retained under `hotspots/original/` and `data/hotspot-import.json`.','','## Interpretation boundaries','','Hotspot-site comments describe statistical recurrence. Allele comments document an observed source annotation. Neither assigns pathogenicity, oncogenicity, diagnostic criteria, prognostic significance, or therapy sensitivity. Source transcripts can be unversioned; protein annotations are not converted into validated clinical HGVS. Synonymous and stop annotations are retained for source fidelity. Alternative V1 protein numbering is preserved rather than silently collapsed.','','New gene drafts use HGNC identity, NCBI/RefSeq references, reviewed UniProt/GO function, and conservative relationship-specific GenCC selection. Strong/definitive assertions require ClinGen support or agreement of two independent submitters; opposed disease/inheritance relationships are excluded from retained assertions pending review. Original assertions are retained in `data/hotspot-gene-evidence.json`.','','Conditional disruption comments require a relevant transcript, credible loss of function, gene/disease mechanism, and allelic-state review. Exceptions are stated for genes such as DICER1, EZH2, NOTCH1/2, RUNX1, DNMT3A, MUTYH, and TP53. Terminal neomorphic truncation mechanisms such as ASXL1 and PPM1D are excluded from this generic set. The set is an editorial selection, not an exhaustive tumor-suppressor catalog.','','## FDA evidence: source index complete; current labels checked; eligibility not adjudicated','',f'The index contains **{f["reference_count"]} FDA reference rows**, with gene-level links for **{f["genes_with_references"]} genes**: all 235 rows from the specific companion-diagnostic table, 9 group-label rows, 333 Oncology rows from the pharmacogenomic-labeling table, and 211 approval notifications present at retrieval. **{f["exact_source_allele_text_matches"]} allele annotations** match exact allele text in FDA criteria/notification descriptions.','', 'The browser displays therapy names, source biomarker criteria, tumor context, FDA source links, and available label/approval-record links. The allele card labels exact source-text matches and possible exclusions. Copyable hotspot comments contain the cited observation; unadjudicated FDA matches stay in the reference panel.','']
text += ['- '+s for s in f['limitations']]
text += ['','**Current-label check (2026-11-28).** Every row was matched to the current NDA/BLA label in DailyMed and its biomarker text was searched in Indications and Usage, the FDA-listed labeling sections, or the full label; unconfirmed rows were reviewed manually ([curation/fda-label-check.json](curation/fda-label-check.json)). Results: '+', '.join(f'{v} {k.replace("_"," ")}' for k,v in f['label_check_counts'].items())+'. Two false gene links were removed (BCR = biochemical recurrence; KIT = HEPZATO KIT product name).','','**Still not adjudicated:** row-level eligibility (tumor type, line of therapy, combinations, age, germline/somatic restriction and exact allele). A biomarker present in a label may be an exclusion or study-population descriptor. This remains a reference index, not an indication database.','','FDA sources: [companion diagnostics](https://www.fda.gov/medical-devices/in-vitro-diagnostics/list-fda-authorized-companion-diagnostic-devices-in-vitro-and-imaging-tools), [labeling biomarkers](https://www.fda.gov/drugs/science-and-research-drugs/table-pharmacogenomic-biomarkers-drug-labeling), [oncology notifications](https://www.fda.gov/drugs/cancer-approvals/oncology-cancerhematologic-malignancies-approval-notifications), and [current labels at Drugs@FDA](https://www.accessdata.fda.gov/scripts/cder/daf/).','','## Added gene drafts','','| HGNC ID | Approved symbol | Source releases |','| --- | --- | --- |']
text += [f'| {g["id"]} | [{g["symbol"]}](?q={g["symbol"]}&gene={g["id"].replace(":","%3A")}) | {", ".join(g["releases"])} |' for g in sorted(r['added_genes'],key=lambda x:x['symbol'])]
text += ['','## Conditional disruption genes','',', '.join(d['symbol'] for d in ds)+'.','','## Files and reproducibility','','- `data/hotspots.json`: source-preserving site records, original row provenance, statistical fields and contexts, cited drafts.','- `data/hotspot-alleles.json`: all observed allele annotations and cited recurrence drafts.','- `data/hotspot-import.json`: coverage, aliases, original-file receipts, and added genes.','- `data/hotspot-index.json` / `data/hotspot-genes/`: generated compact search index and per-gene browser shards.','- `data/disruption-comments.json`: conditional loss-of-function comments.','- `data/fda-references.json` / `data/fda-review.json`: complete source-row index and unresolved label-review status.','','```sh','python3 "knowledge-base/scripts/fetch-hotspot-sources.py" /path/to/hotspot-cache','# Read-only spreadsheet import requires xlrd and openpyxl; FDA parsing requires lxml.','python3 "knowledge-base/scripts/import-hotspots.py" /path/to/hotspot-cache /path/to/draft-cache /path/to/hgnc-cache','python3 "knowledge-base/scripts/import-fda-references.py" /path/to/hotspot-cache','python3 "knowledge-base/scripts/draft-disruptions.py"','python3 "knowledge-base/scripts/link-hotspot-fda.py"','python3 "knowledge-base/scripts/prepare-report-comments.py"','python3 "knowledge-base/scripts/build-hotspot-browser.py"','python3 "knowledge-base/scripts/build-browser-data.py"','python3 "knowledge-base/scripts/write-hotspot-review.py"','node "knowledge-base/scripts/validate.mjs"','python3 "knowledge-base/scripts/validate-curation.py"','python3 "knowledge-base/scripts/validate-hotspots.py" /path/to/hotspot-cache','```','','Initial new-gene drafting additionally requires NCBI Gene ESummary JSON batches named `ncbi-extra-*.json` in the hotspot cache, the HGNC complete TSV, and the existing GenCC/UniProt source snapshots. Source-specific artifacts are not substitutes for clinical review.','','Cancer Hotspots-derived database portions are made available under [ODbL 1.0](hotspots/LICENSE-ODbL-1.0.txt), with [attribution](hotspots/ATTRIBUTION.md). Other source licenses continue to apply to their respective material.']
sara_path = root / 'curation/sara-hotspot-review.json'
if sara_path.exists():
    sara = load(sara_path)
    comparison = sara['comparison']
    accepted = sara['accepted_records']
    selected_genes = len({record['gene'] for record in accepted})
    clinvar_matches = sum(bool(record['sara_clinvar_exact_rows']) for record in accepted)
    label_counts = comparison['clinvar_label_counts']
    oncogenic_rows = label_counts['Oncogenic'] + label_counts['Likely_oncogenic']
    clinical_impact_rows = label_counts['Tier_I_-_Strong'] + label_counts['Tier_II_-_Potential']
    sara_section = [
        '## SARA hotspot review',
        '',
        f'SARA’s bundled hotspot tiers supplied candidates for {len(accepted)} new exact-variant comments across {selected_genes} genes. Primary studies support the individual substitution and tumor context. The comments appear under **Variant comments** with versioned RefSeq notation and the scope of the evidence. [Source locations and decisions](curation/sara-hotspot-review.json).',
        '',
        '| SARA tier | Input rows | Unique gene–residue pairs | Cancer Hotspots point matches | Any Cancer Hotspots position overlap | Outside imported positions |',
        '| --- | ---: | ---: | ---: | ---: | ---: |',
        *[
            f'| {tier["tier"]} | {tier["input_rows"]:,} | {tier["unique_canonicalized_loci"]:,} | '
            f'{tier["cancer_hotspots_point_matches"]:,} | {tier["cancer_hotspots_any_position_overlap"]:,} | '
            f'{tier["no_position_overlap"]:,} |'
            for tier in comparison['tiers']
        ],
        '',
        'The tiers are nested. The comparison resolves gene symbols and unambiguous aliases. Position overlap includes splice annotations and indel intervals and does not establish an equivalent allele or transcript.',
        '',
        f'The GRCh37 ClinVar table contains {comparison["clinvar_rows"]:,} rows, including {oncogenic_rows:,} labeled Oncogenic or Likely oncogenic and {clinical_impact_rows:,} carrying Tier I or Tier II clinical-impact labels. SARA uses the same browser review flag for exact ClinVar matches and positions within its chosen hotspot window. Its local ClinVar rows omit condition accessions. The review matched {clinvar_matches} selected substitutions to offline rows and used the cited literature for each tumor claim. [ClinVar classification types](https://www.ncbi.nlm.nih.gov/clinvar/docs/clinsig/).',
        '',
        'Examples include CSF3R T618I in chronic neutrophilic leukemia, FGFR4 N535K in rhabdomyosarcoma, POLE A456P and S459F in endometrial carcinoma, and EGFR G724S and C797S in the setting of osimertinib resistance. The two verified nucleotide routes to EGFR C797S have their own selectors. Lab findings are identified by model, and the resistance observations are tied to the reported inhibitor and setting.',
        '',
        'Residue entries without verifiable allele or tumor evidence remain candidate leads. SARA’s tumor suppressor lists contain gene symbols, and its COSMIC matrices describe mutational signatures. The ClinGen somatic oncogenicity framework distinguishes biological classification from clinical impact. [ClinGen somatic oncogenicity recommendations](https://pmc.ncbi.nlm.nih.gov/articles/PMC9081216/).',
        '',
    ]
    fda_heading = text.index('## FDA evidence: source index complete; current labels checked; eligibility not adjudicated')
    text[fda_heading:fda_heading] = sara_section

core_followup_path = root / 'curation/sara-core-hotspot-followup.json'
if core_followup_path.exists():
    core_followup = load(core_followup_path)
    summary = core_followup['summary']
    followup_section = [
        '## SARA Core follow-up',
        '',
        f'The follow-up screened all {summary["screened_positions"]:,} Core positions outside the imported Cancer Hotspots catalog. Previously added exact-variant comments covered {summary["prior_positions"]} of those positions. The new pass added **{summary["added_records"]} exact-allele drafts across {summary["new_positions"]} positions and {summary["new_record_genes"]} genes** in Variant comments. [Position dispositions and source locations](curation/sara-core-hotspot-followup.json).',
        '',
        f'The GRCh37 ClinVar snapshot contained coding missense SNV leads at {summary["positions_with_snapshot_missense_leads"]} positions, including {summary["positions_with_snapshot_somatic_labels"]} with an oncogenicity or somatic clinical-impact label. The screen used versioned RefSeq coding coordinates. One genomic substitution can map to different residue numbers across transcripts. Exact-allele sources establish the selector, and published studies establish the stated tumor context and evidence scope.',
        '',
        'New entries include ABL1 V299L on BCR::ABL1 after tyrosine kinase inhibitor treatment in chronic myeloid leukemia, NOTCH1 V1576E, L1593P and R1598P in T-cell acute lymphoblastic leukemia, and H3C3 p.Lys28Met in diffuse midline glioma. For POLE codon 424, the endometrial carcinoma draft cites evidence for c.1270C>A (p.Leu424Ile). SARA’s bundled snapshot instead flags c.1270C>G (p.Leu424Val).',
        '',
        f'{summary["remaining_positions_without_exact_record"]} positions lacked an exact-variant draft at that checkpoint. The position ledger records the snapshot screen across the full set. Primary-source review focused on selected alleles.',
        '',
    ]
    continuation = core_followup.get('continuation')
    if continuation:
        followup_section.extend([
            '### Review of the 553 open Core positions',
            '',
            f'The continuation added **{continuation["added_record_count"]} exact-allele drafts across {continuation["accepted_position_count"]} positions and {continuation["gene_count"]} genes**. The bundled ClinVar snapshot matched {continuation["accepted_with_exact_snapshot_match"]} of the added records by genomic allele. Primary studies supplied the tumor context for each addition.',
            '',
            f'The additional snapshot screen found SNV rows with consequence fields beyond the original missense-only screen at {continuation["positions_with_additional_snapshot_snv_consequence_rows"]} positions. At {continuation["positions_with_snapshot_nonsense_consequence_rows"]} of those positions, at least one row included a nonsense annotation. A row may describe effects on multiple transcripts. Position-level overlap does not establish a transcript-specific consequence.',
            '',
            'H3C4 p.Lys28Met was documented in a posterior fossa group A ependymoma classified by DNA methylation. JAK1 p.Tyr652His was documented in two hematologic tumor contexts, with c.1954T>C confirmed independently of the different alternate allele at the same position in the bundled snapshot. KIT p.Ala829Pro was observed in treated GIST. The PDGFRA p.Asp846Tyr and p.Tyr849Cys imatinib findings came from cell-based experiments.',
            '',
            f'**{continuation["remaining_open_positions"]} positions remain open.** The continuation records the additional screen for all 553 positions and the source decisions for selected candidates. KBTBD4 Pro311 and KRAS Arg68 remain open because the studies reviewed identified the protein changes without an exact coding assignment for the cited tumor observations.',
            '',
        ])
    fda_heading = text.index('## FDA evidence: source index complete; current labels checked; eligibility not adjudicated')
    text[fda_heading:fda_heading] = followup_section

primary_cohort_path = root / 'curation/sara-core-primary-cohort-review.json'
if primary_cohort_path.exists():
    review = load(primary_cohort_path)
    summary = review['summary']
    dispositions = summary['position_dispositions']
    primary_section = [
        '### Review of the 541 remaining Core positions',
        '',
        f'The mutation and tumor tables from {summary["study_count"]} published studies were searched at all {summary["positions_reviewed"]} remaining positions. The review added **{summary["added_variant_drafts"]:,} draft observations across {dispositions["verified_exact_tumor_occurrence"]} positions**. The [position ledger](curation/sara-core-primary-cohort-review.json) records exact coding and protein changes, tumor annotations, study-level counts, and the reasons individual calls were held.',
        '',
        f'{dispositions["cohort_lead_needs_exact_review"]} positions had leads that still need allele or tumor-context verification. {dispositions["no_matching_call_in_reviewed_primary_cohorts"]} positions had no qualifying call in the studies searched. The study tables vary in tumor representation, sequencing coverage, and eligible variant classes.',
        '',
        'KBTBD4 p.Pro311_Arg312dup was confirmed in medulloblastoma by checking the published insertion against the RefSeq coding sequence. DDX3X p.Arg276Lys was documented in SHH medulloblastoma. The gene roster now includes CSNK2B after its p.Arg86Cys substitution was verified in WNT medulloblastoma.',
        '',
        'The drafts record tumor occurrence. Keep each study’s patient counts separate because studies can reuse samples. Clinical significance requires claim-specific evidence and editorial review.',
        '',
    ]
    fda_heading = text.index('## FDA evidence: source index complete; current labels checked; eligibility not adjudicated')
    text[fda_heading:fda_heading] = primary_section
(root/'HOTSPOT-REVIEW.md').write_text('\n'.join(text)+'\n')
print('Wrote review report and',len(genes),'gene paragraphs')
