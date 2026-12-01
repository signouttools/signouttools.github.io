# Knowledge Base — plan and draft implementation

SARA Core primary-study review · 2026-11-30. Searched published mutation and tumor tables for all **541 remaining positions** and added **1,028 draft observations across 304 positions** with verified alleles and tumor contexts. The [position ledger](curation/sara-core-primary-cohort-review.json) documents found, held, and unmatched calls. [Primary-study review](HOTSPOT-REVIEW.md#review-of-the-541-remaining-core-positions).

SARA Core hotspot continuation · 2026-11-30. Reviewed additional ClinVar consequence annotations across the 553 open positions and added **14 exact-allele drafts across 12 positions** after checking primary tumor evidence. That pass left 541 positions open for the primary-study review. [Core continuation results](HOTSPOT-REVIEW.md#review-of-the-553-open-core-positions).

SARA tumor suppressor literature follow-up · 2026-11-30. Reviewed all 163 remaining candidates and added 72 source-linked gene drafts. The new entries include 48 scoped tumor suppressor roles and 24 tumor observations with the gene-level role unassigned. The other 91 candidates had limited or conflicting evidence, or the primary studies supported a different mechanism. The [curation record](curation/sara-tumor-suppressor-review.json) documents each decision and links the evidence for the additions.

SARA Core hotspot follow-up · 2026-11-30. Screened the 580 Core positions outside the imported Cancer Hotspots catalog and added **17 exact-allele drafts across 15 positions and 13 genes** using ClinVar and primary tumor studies. [Core follow-up results](HOTSPOT-REVIEW.md#sara-core-follow-up).

SARA hotspot review · 2026-11-30. Compared all three bundled hotspot tiers with the existing Cancer Hotspots catalog and reviewed SARA’s offline ClinVar table. Added **23 exact-variant drafts across 16 genes** with source-supported tumor contexts. The **Variant comments** tab shows the new drafts. [Hotspot comparison and findings](HOTSPOT-REVIEW.md#sara-hotspot-review).

SARA tumor suppressor review · 2026-11-30. Added 18 source-linked gene drafts and updated the biological roles of 20 existing genes. SARA builds its filters from three nested lists with 1,489 core, 4,842 broad and 7,040 maximal symbols. All 7,040 resolved to approved HGNC genes and 945 were already in the knowledge base. The OncoKB tumor suppressor or dual-role calls and the IntOGen loss-of-function calls identified 181 absent genes for candidate screening. The selected additions cite primary tumor studies, with experimental findings identified by model. COL2A1, PTPN6 and RPL5 have tumor observations with their gene-level roles left unassigned. The [curation record](curation/sara-tumor-suppressor-review.json) lists the additions, revisions and source IDs. [OncoKB cancer gene list](https://www.oncokb.org/cancerGenes) · [IntOGen downloads](https://www.intogen.org/download).

Disease-specific copy-number loss follow-up · 2026-11-30. The **Variant comments** tab has 133 new drafts across 41 genes and 37 tumor contexts. These describe 33 single-copy losses and 100 homozygous deletions. The review screened all 134 submitted genes against 1,865 tumor-adjusted zero-copy intervals. Whole-gene calls required coverage of the GRCh37 RefSeq coding-transcript span and a usable tumor annotation. Published cohort calls are recorded as observations when clinical significance was outside the study's scope. The [pan-cancer study and supplements](https://pmc.ncbi.nlm.nih.gov/articles/PMC5663922/#Sec20) provide the sample annotations and copy-number intervals.

Copy-number loss review · 2026-11-30. The **Variant comments** tab now includes a general one-copy and two-copy reference for all 134 genes in the submission. Open it with the tumor filters cleared. The [reference data](data/copy-number-loss.json) retains the submission receipt, assay context, and selected source-linked gene notes. New disease-specific drafts cover CDKN2B homozygous deletion in astrocytoma, IDH-mutant, MTAP and BAP1 loss in pleural mesothelioma, CDKN2C homozygous loss in plasma cell myeloma, and VHL loss in clear cell renal cell carcinoma.

Final gene description review · 2026-11-30. Reviewed the 727 remaining entries from the submitted descriptions. This pass revised 90 gene drafts and added 68 gene-to-PubMed links. The [follow-up record](curation/gene-description-followup.json) records the disposition of every queued claim and the sources for additions.

Gene description follow-up · 2026-11-30. Screened the 1,068 blurbs retained during the initial reconciliation, checked gene-reference snapshots and selected literature, and revised 168 more gene drafts. The update adds 112 gene-to-PubMed links. The [follow-up record](curation/gene-description-followup.json) preserves the evidence and search results from that pass.

Gene description reconciliation · 2026-11-29. All 1,304 submitted symbols matched existing entries. The review updated 236 report drafts and added 86 gene-to-publication links from the submission. The [intake record](curation/gene-description-intake.json) preserves the submitted text, the sections revised for each gene, and the disposition of each supplied PubMed link. It also identifies the four library genes with no submitted description. Revised drafts are available in the browser and the [compiled gene paragraphs](DRAFTS.md).

Fusion citation follow-up · 2026-11-30. Screened all 335 distinct citation links in the submitted writeups. The latest pass added 13 findings and regulatory statements across the seven entries with access-limited citations. The library contains 560 entries and 34 meet the established treatment evidence threshold. [Follow-up on seven citations](FUSION-REPORT-UPDATES.md#follow-up-on-seven-citations--2026-11-30).

Focused report update · 2026-11-29. Compared the four submitted reports with the library. All 1,304 submitted gene symbols and all 536 directed fusion labels resolve to existing records or aliases. The update revises three gene paragraphs and two fusion comments, adds five copy-number loss and four sequence-variant comments, and records seven exact-allele literature observations. The submitted variant backlog and generic loss templates remain leads for targeted curation.

Alteration expansion · 2026-11-29. The Variant comments tab includes source-linked drafts for copy-number gain, amplification, loss, internal and partial tandem duplication, kinase-domain duplication, tandem multiplication, exon skipping, intragenic deletion, indels, and post-treatment splice observations. The [submitted table](curation/alteration-intake.md) is preserved as searchable curation intake. Its proposed assay windows, priorities, and restricted targets appear under **Submitted alteration scope**. They are outside the report comments.

Version 0.5.1 has 59 disease-scoped variant comments. The second pass adds pediatric EGFR duplications, BCOR ITD in infantile soft-tissue tumors, additional KMT2A and UBTF duplications, ERG and PAX5 loss, CTNNB1 and CBL exon events, selected reportable indels, and new EGFR and CDK4 copy-number entries.

## Static browser build

Edit authoritative gene and variant JSON under `data/genes/` and `data/variants/`, register new records in `data/manifest.json`, and place citations and tumor IDs in the shared registries. Copy-number selectors carry extent, assay, criterion, and reference baseline. For tandem and exon events, exon numbers and RNA junctions are optional structured fields. Use source-specific numbering and document any transcript limitations.

The browser starts with a generated search index and tumor definitions. It loads the selected gene and its scoped citation bundle, hotspot details when the variants tab opens, and individual fusion details when selected. The full gene and fusion exports remain available to offline tools.

Edit existing report prose in its gene record and update its citation bindings when the claim changes. The historical report generator seeds gene projections for fresh imports and preserves authored sections during rebuilds.

```sh
python3 knowledge-base/scripts/build-hotspot-browser.py  # after changing hotspot records
python3 knowledge-base/scripts/build-browser-data.py
python3 knowledge-base/scripts/build-browser-data.py --check
node knowledge-base/scripts/validate.mjs
```

Clinical treatment audit · 2026-11-30. **34 of 560 entries meet the exact-pair clinical-evidence plus established-indication threshold in a listed setting.** The audit classifies 25 entries as limited clinical evidence, 29 as indication context only, 286 as other supported evidence and 186 as cohort observations. [Clinical treatment audit](FUSION-CLINICAL-AUDIT.md).

Report-prompted KB update · 2026-11-28: the continuation reviewed all 140 previously absent explicit expressions and added **109 primary-supported diagnostic or experimental records**. **31 expressions remain held** for exact-pair/source-access or representation gaps, with individual reasons in [the review ledger](curation/fusions/report-remaining140-review.json). There are now **560 entries and 1,852 retained claim placements**. The 34 treatment-proven entries are unchanged and include one China-specific indication. This report queue is separate from the 159 original cohort scientific reviews. See [FUSION-REPORT-UPDATES.md](FUSION-REPORT-UPDATES.md).

Hotspot library v0.4 · 2026-11-26 · Pathologist review needed — LLM-generated summary/review.

Fusion expansion · 2026-11-28: **560 fusion/rearrangement drafts** are integrated through the **Fusions & rearrangements** view and links from gene entries: **332 interpretive drafts plus 228 cohort observations**. The adult expansion added 63 solid-tumor pairs and primary findings to 13 original observations, including nine with experimental-function support. All 196 original cohort additions have a literature-lead screen; 159 remain open after the report-prompted diagnostic update. The first clinical-only pass added six clinical/indication claims across HIP1::ALK, CLIP1::ALK and the existing DCTN1::ALK record. The final continuation completed focused checks for all remaining 110 observations without adding clinical claims. All 159 currently open observations have recorded clinical-source checks, with 0 awaiting a first focused check. Their scientific exact-claim adjudications remain open; none of this pass met the established-indication plus exact-pair multi-patient clinical-response threshold. Individual experimental, case-response, diagnostic, regulatory and reference claims remain explicitly scoped. See [FUSION-ADULT-REVIEW.md](FUSION-ADULT-REVIEW.md) for the latest findings and limits, [FUSION-COVERAGE.md](FUSION-COVERAGE.md) for source intake and provenance, [FUSION-REVIEW.md](FUSION-REVIEW.md) for the original audit, and [FUSION-DRAFTS.md](FUSION-DRAFTS.md) for current prose. All entries remain specialist-unapproved drafts.

## Purpose and current boundary

Build a searchable molecular pathology reference that helps a sign-out professional draft a report. Stage one is a dictionary of approximately 500–1,000 cancer-panel genes, each with one concise paragraph covering normal function, germline disease associations, and somatic cancer associations. Stage two adds alteration-specific comments in explicitly defined disease contexts.

The dictionary has **1,308 source-linked gene drafts**: the original 848 proposed and 285 reserve genes, 172 hotspot supplement genes, and three genes added from the alteration intake. All **432 distinct hotspot genes** are represented. The three releases yield **1,633 site drafts and 4,468 observed-allele drafts**, with **112 conditional disruption comments**. The original two disease-specific pilot files remain unchanged. See [HOTSPOT-REVIEW.md](HOTSPOT-REVIEW.md) for provenance, added genes, licensing, and the incomplete FDA label-adjudication queue. See [EVIDENCE-REVIEW.md](EVIDENCE-REVIEW.md) for the original 528 unresolved somatic-association gaps. All entries remain unreviewed drafts.

The user authorized stage-two drafting and US FDA evidence indexing on 2026-11-26 while stage-one review remains open. This supersedes the original proposed sequencing below. The FDA index contains 788 official-source reference rows. On 2026-11-28 each row was checked against the current DailyMed NDA/BLA label (see [HOTSPOT-REVIEW.md](HOTSPOT-REVIEW.md)); row-level eligibility is **not yet adjudicated**, so it is not an indication database.

Open `index.html` through an HTTP server. From the repository root:

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

Then visit <http://127.0.0.1:8765/knowledge-base/>. This is a static GitHub Pages-compatible prototype. It reads bundled JSON; it has no database service, analytics, patient entry, or external runtime lookup. Source links open only when selected. Direct `file://` opening is unsupported because browsers restrict local JSON fetching.

## Report-language standard

Copyable comments use concise, self-contained, third-person language suitable for a molecular report. Gene paragraphs describe normal function and supported germline, mosaic, and somatic disease associations. Hotspot comments describe the observed alteration, established biological effect where supported, and relevant cancer contexts. Disruption comments describe the conditional loss-of-function mechanism and gene-specific exceptions. Citations accompany biological claims. Omit generic interpretation reminders (for example, that clinical significance depends on context, effects vary by allele, or tumor-only findings do not establish germline origin). Retain concrete gene-specific mechanisms and disease associations.

Panel membership, selection rationale, dataset versions, extraction methods, source-assertion grading, and curation notes remain outside report paragraphs. Selection provenance is available in the interface’s About section and the original inventory. Unresolved associations are omitted from the report projection and flagged separately; missing evidence is not converted into a negative clinical claim. All report comments retain draft status and the pathologist-review disclaimer.

`report_summary` in each gene and `report_comment` in hotspot/disruption records provide the report-language projections. The underlying evidence summaries and assertions remain available for audit. The two original pilot files use report projections in `data/report-comment-overrides.json`. After regenerating evidence, run `prepare-report-comments.py` before building browser shards and the draft export.

## Stage one: selecting the gene inventory

**Recommendation:** target 600–800 genes for the first release, allowing 500–1,000 after the source union and gap review. This is a planning range, not a measured union. Avoid adding weakly relevant genes solely to reach a number.

1. Obtain dated, version-specific *complete gene lists* from at least three independent broad oncology assays. Proposed anchors are MSK-IMPACT (the institutional page currently describes 505 genes), Illumina TruSight Oncology 500 (526 DNA genes), and FoundationOne CDx (324 genes). A marketing gene count alone cannot establish membership.
2. Add a hematologic source such as MSK-IMPACT Heme, and institution/provider lists covering myeloid, lymphoid, CNS, pediatric, and sarcoma testing. The current MSK clinical overview describes a 468-gene Heme assay; an older 400-gene list must remain a distinct panel version. Record the exact list actually acquired.
3. Normalize all symbols to HGNC IDs, retain submitted and historical symbols, resolve withdrawn/ambiguous symbols manually, and deduplicate by HGNC ID. Histone renaming and aliases such as MLL/KMT2A require special attention. CDKN2A transcript products remain one gene, with transcript-specific discussion when needed.
4. Classify selection as **recurrent panel member** (at least two independently sourced assay families), **specialty supplement** (a documented heme/CNS/pediatric/sarcoma gap), or **manual addition** (explicit rationale and evidence). Versions of one assay family do not count as independent panels. Inclusion priority is an editorial property, not a clinical evidence tier.
5. Audit coverage across solid tumors, myeloid and lymphoid neoplasms, CNS tumors, pediatric tumors, and mesenchymal tumors. Include genes chiefly relevant to fusions, copy-number changes, or promoter alterations; don't limit the dictionary to SNVs. Do not treat panel inclusion as proof of a cancer association or drug response.
6. Deliver the candidate roster **before bulk prose**: HGNC ID, approved symbol, aliases, panel memberships/versions, assay family, tested alteration classes, selection reason, priority, and coverage flags. Report raw and normalized counts, overlaps, exclusions, unresolved mappings, and source-license restrictions. Freeze a versioned roster for approval.

The five acquired panel definitions and versioned memberships are recorded in `data/panels.json` and each gene record. The original inventory review remains a historical selection artifact; the live gene dictionary also includes the hotspot supplement.

## Information architecture

| Object | Authoritative file | Main responsibility |
| --- | --- | --- |
| Gene | `data/genes/<HGNC-number>.json` | Stable identity; function, germline and somatic statements; typed disease links; panel provenance; editorial state |
| Variant comment | `data/variants/<stable-id>.json` | One alteration selector plus one disease context and a scoped, cited comment |
| Disease | `data/diseases.json` | Stable local ID, preferred name, synonyms, parent, broad category, optional validated ontology mappings |
| Source | `data/sources.json` | Title, publisher, URL, source type, access date, optional version/PMID, reuse notes |
| Panel | `data/panels.json` | Provider, family, version, exact-list URL and acquisition state |
| Release | `data/manifest.json` | Schema/data version, release state, record file paths and build date |
| Contract | `schemas/knowledge-base.schema.json` | JSON Schema 2020-12 with entity definitions |

Keep one gene per file so edits and review diffs remain manageable. Store paragraph components separately (`function`, `germline`, `somatic`) and join them in that order for the short report paragraph. Do not maintain a second manually edited copy of the same paragraph. Each component carries source IDs. Disease links also carry sources, association type, and mechanism; the browser's tumor filters use **somatic links only**.

Use stable HGNC-based IDs even when symbols change. Clinical variants use a versioned RefSeq transcript, HGVS c. and p. description, and familiar aliases. The pilot's transcripts are examples, not a blanket commitment to a canonical transcript policy. In stage two, add assembly and normalized genomic coordinates when available, preserve the original submitted representation, and document the validation tool/version.

## Disease navigation and search

The UI supports keyword search, an A–Z selector, broad tumor category, and tumor type. Search spans symbols, names, aliases, paragraphs, pathway terms, linked disease names/synonyms, and hotspot aliases. Multiple words must all match; gene-symbol matches sort first. Filters combine with AND. A broad disease selection includes descendants; a specific tumor selection does not automatically include generic pan-cancer associations. Show a clear empty state with reset controls.

Use a local disease hierarchy now; adopt a pinned OncoTree release and NCIt mappings after scope approval. The pilot explicitly contains **unmapped local disease IDs**, not invented OncoTree codes. Maintain preferred names, synonyms (e.g. AML), parent-child relationships, taxonomy release, and mapping review status. Distinguish an organ (brain), a family (diffuse glioma), and an integrated diagnosis. Preserve age or lineage qualifiers when they change interpretation. Allow multiple parents in a future ontology migration if required; the initial local hierarchy has a single parent.

Broad pan-cancer genes remain discoverable through their actual curated disease links and a separate pan-cancer category. Do not propagate germline syndrome-associated cancers into somatic search results. Stage two must filter individual comments by disease applicability independently of gene-level associations; a BRAF melanoma comment must not be presented as a colorectal comment.

## Editorial guidelines

### Review depth and reconciliation

Use a focused, proportionate source review. Start with an appropriate authoritative source or the relevant publication and check that it supports the specific statement and its scope. An abstract or existing authoritative synthesis may be sufficient when it supports the claim; do not routinely download and exhaustively review every paper or supplement. Read the relevant full text, tables, or additional sources when needed to establish support, resolve a meaningful conflict, address a suspected omission, or understand nuance that could change the comment. If the available source does not support the intended detail, qualify or omit that detail and record the gap.

Reconciliation means resolving differences that matter to the proposed claim, such as the exact alteration, fusion orientation, disease, mechanism, or evidence type. It does not require explaining every difference between publications or resolving unrelated questions. Retain a concise citation and, when a decision is non-obvious, a short reason and any material limitation. Avoid exhaustive search receipts and new audit ledgers for routine claims; use existing records and required validation. Do not represent a focused review as an exhaustive literature review.

The depth of the report comment is independent of the depth of the search: include detailed, relevant mechanisms and other useful nuance when supported, without padding or an arbitrary length cap. Apply this approach to remaining gene, variant, fusion, citation and FDA evidence work: prioritize claims useful to report drafting, use existing credible sources first, and investigate further only as needed for the claim. Historical audits and queues document their own scope and do not by themselves require exhaustive continuation. Keep unresolved gaps visible without treating them as negative findings or completed reviews. Existing validation and claim-specific citation safeguards still apply.

### Gene paragraph

Aim for **80–300 words**. This is a soft target: use the length needed to describe the gene accurately and clearly. Follow this fixed order:

The completed paragraph source pass is recorded in [GENE-PARAGRAPH-REVIEW.md](GENE-PARAGRAPH-REVIEW.md), with per-gene word counts and evidence gaps in `data/gene-paragraph-review.json`. Source descriptions, decisions, and receipts are retained in `curation/gene-paragraph-source-review.json`. Regeneration applies `expand-gene-paragraphs.py` after the citation audit. Normal-function expansions are retained separately from disease-claim adjudication; entries may remain below the target when the supported concise explanation is adequate or additional functional detail is uncertain.

1. **Normal function:** state the encoded protein or RNA, its principal biological role, and the relevant pathway in plain language. Use NCBI Gene/RefSeq as the default functional source; verify specialized mechanisms against primary literature or an authoritative protein resource.
2. **Germline disease:** describe established pathogenic/likely pathogenic variant associations, including non-neoplastic syndromes when relevant. State inheritance and allele/mechanism restrictions where supported. A susceptibility association, Mendelian syndrome, and postzygotic mosaic disorder are different assertions. Put mosaic disease in a separate structured field, and explicitly identify it in the prose if mentioned. For a gene with no established inherited association found in the reviewed sources, use a qualified statement and record the search scope/date; absence of a curated association is not proof that none exists.
3. **Somatic cancer:** state the principal alteration mechanism and a few representative tumor associations. For broadly altered genes, say they are altered across many cancer types. Use “mutated” for sequence mutations and “altered” when also discussing copy number, rearrangements, or expression. Avoid exhaustive tumor lists, unsourced frequencies, and implications that every variant is pathogenic.

Write original synthesis, with citations attached to the claims they support. Avoid copying database paragraphs. Do not conflate detection with causality, prognostic value, diagnostic specificity, or treatment benefit. Avoid drug or prognosis statements in the stage-one paragraph unless separately reviewed and explicitly in scope. Do not infer inherited status from a tumor result or VAF alone.

### Source hierarchy and reuse

- **Identity:** HGNC; retain the source release/date and identifiers. HGNC data is CC0.
- **Function:** NCBI Gene/RefSeq first; UniProt or primary mechanistic studies when additional detail is needed.
- **Germline:** GeneReviews and ClinGen expert curation, then relevant primary studies; ClinVar assertions require review status, disease, date and conflicts to be assessed. A single submission is not an established gene–disease relationship.
- **Somatic:** primary disease cohorts and functional studies, supported by curated cancer resources where licensing permits. Record study population, assay and denominator before quoting mutation prevalence. Distinguish any mutation from an established driver.
- **Interpretation:** authoritative disease classification, professional guidance, and regulatory labels for any future diagnostic/prognostic/predictive statement, with edition, jurisdiction and date.

GeneCards, OMIM, COSMIC, OncoKB, CIViC, and similar resources may help discovery, but public accessibility does not imply unrestricted bulk reuse. Review terms before ingestion or redistribution, including any commercial-use restriction. Prefer public, linkable evidence and original prose; record per-source reuse notes. No scraping or bulk redistribution of licensed summaries is authorized by this plan. The sample ClinVar records support nomenclature only; their germline assertions are not used to classify the pilot's somatic variants.

### Review and versioning

Use `draft → in_review → approved → retired`. Automated drafts stay `draft`. Record author, reviewer, review date, source-check date, revision, and change note. `approved` requires a named specialist and completed review date, not just successful schema validation. This pilot uses no fictitious reviewer and does not claim clinical approval.

Recommended future cadence: quarterly source and symbol checks, annual substantive gene review, and event-triggered review for major changes in classification or clinical evidence. Treatment comments may need a shorter interval. This is a recommendation only; no automation is scheduled. Keep released snapshots immutable, maintain a changelog, and distinguish source access from medical review. Retire records without breaking stable links.

## Stage two: alteration- and disease-specific comments

Keep these as separate records referencing gene and disease IDs. The schema reserves selectors for exact variants, codons, exon events, loss of function, amplification, deletion, and fusions. The preview exercises exact variants only. A future loss-of-function record must define qualifying alteration classes and exclude VUS, terminal truncations, and non-disruptive splice changes where inappropriate; a sequence call alone does not establish biallelic loss. Capture fusion partner/orientation and domain retention when relevant.

Each comment needs: normalized alteration and aliases; tumor context; mechanism; short report text; applicability restrictions; evidence references; editorial status; and an explicit interpretation scope (`biological` in this pilot). Later add separate diagnostic/prognostic/predictive assertions with evidence framework/version, level, jurisdiction, therapy, indication, line of therapy, resistance/sensitivity direction, and review date. Germline ACMG/AMP categories, somatic oncogenicity, and AMP/ASCO/CAP clinical significance are separate concepts and must never share one ambiguous “pathogenic” field.

Do not apply a gene-wide comment to every missense variant, transfer a hotspot comment to a different substitution, or copy clinical implications between tumors. Require exact selector and disease matching, documented inheritance rules for parent contexts, and explicit exceptions. An exact protein hotspot can arise from more than one nucleotide event; future matching should normalize equivalent representations without silently expanding biological scope.

The two pilot comments are **BRAF p.Val600Glu in melanoma** and **IDH1 p.Arg132His in diffuse glioma**, both limited to biological context. They make no treatment recommendation or integrated diagnostic assignment.

## Implementation sequence and acceptance criteria

| Milestone | Deliverable | Gate |
| --- | --- | --- |
| Current pilot | Plan, schema, three gene paragraphs, two hotspot comments, searchable preview | User reviews scope, format and interface |
| Inventory | Reproducible versioned panel union plus specialty gap report | User approves roster and priorities |
| Editorial calibration | 15–20 diverse genes from the approved roster | Specialist agrees on depth and wording |
| Stage-one batches | Groups of 25–50 genes; sources and disease tags reviewed together | Validate every file and review every clinical assertion |
| Stage-one release | Approved dictionary, search index, release manifest, review log | No unresolved identity/citation errors; required coverage audit passes |
| Stage-two pilot | Agree evidence framework; test exact hotspots and tumor-suppressor mechanisms across diseases | Specialist confirms applicability rules before expanding |

Stage one is complete only when every included gene has the required paragraph, verified identity, explicit germline status, source-backed somatic tags, and specialist approval. Counts reflect records actually present; never show 600 placeholders as completed entries. Every record remains labeled as a draft; the preview reads its counts from the bundled data.

The validator checks required structure, duplicate IDs, source and disease references, hierarchy cycles, panel version references, gene links, exact-variant selector requirements, URL schemes, and approval metadata. Build a compact generated search index after the inventory grows; avoid fetching 800 individual files at page load. Preserve source records as the authority and verify the generated index against them. The current browser uses the generated static index and lazy detail loads described above.

## Questions to settle before expansion

1. Which assays should anchor the inventory? Default proposal: MSK-IMPACT, TSO500, FoundationOne CDx, plus heme/CNS/pediatric/sarcoma supplements. A local laboratory panel can take priority if supplied.
2. Should germline coverage include **all established Mendelian diseases**, or focus on cancer predisposition with brief mention of other major syndromes? The pilot uses the broader option.
3. Is a single paragraph targeting **80–300 words**, with optional structured details and citations below it, the desired report-writing format?
4. Who will provide specialist approval before entries can be marked approved? Until a reviewer is designated and reviews content, all entries remain drafts.
5. US FDA regulatory indexing is now authorized. Current labels were checked on 2026-11-28; exact allele/disease eligibility still needs adjudication before therapeutic report language can be approved.

## Source anchors consulted for this plan

- [MSK-IMPACT overview](https://www.mskcc.org/msk-impact)
- [MSK testing overview, including Heme](https://www.mskcc.org/cancer-care/diagnosis-treatment/diagnosing/next-generation-tumor-genetic-testing)
- [Illumina TSO500 product and gene-list links](https://www.illumina.com/products/by-type/clinical-research-products/trusight-oncology-500.html)
- [FoundationOne CDx product features](https://www.foundationmedicine.com/sites/default/files/document/F1CDx_Product_Features.pdf)
- [HGNC data license](https://www.genenames.org/about/license/)
- [OncoTree source and documentation](https://github.com/cBioPortal/oncotree)

Per-claim pilot sources are in `data/sources.json` and linked in the preview.

## Validation

```sh
node 'knowledge-base/scripts/validate.mjs'
node --check 'knowledge-base/app.js'
python3 'knowledge-base/scripts/validate-curation.py'
python3 'knowledge-base/scripts/validate-hotspots.py'
python3 'knowledge-base/scripts/validate-report-comments.py'
```

The dependency-free validator covers the executable subset of this schema used by the pilot, plus cross-record rules. It is not a general JSON Schema engine. Use a full Draft 2020-12 validator in production CI before accepting external submissions.

## Applying the evidence review

After regenerating base drafts, run `python3 scripts/curate-evidence.py <draft-input-cache>` to reapply the source decisions, named citations and disclaimers. That historical script records the stage-one review boundary; stage-two drafting was subsequently authorized. It expects the original roster, so do not run it directly against the expanded dictionary. Rebuild the original base, apply the historical review, then apply the hotspot supplement and derived-index pipeline documented in [HOTSPOT-REVIEW.md](HOTSPOT-REVIEW.md). Evidence-review receipts and remaining gaps are in `data/evidence-curation.json`.

## Primary literature supplementation

Report comments retain database provenance and add primary-study PMID references where a retained gene–disease/inheritance assertion or original tumor-cohort record provides a matching publication. Common examples also have targeted literature links. Reviews, guidelines, editorials, and retracted articles are excluded. Automatically linked articles have metadata/abstract screening; detailed full-text and supplementary-data claim review remains open. `data/primary-citation-review.json` records each claim link, its assertion/cohort provenance, input receipts, and limitations. These citation links are reapplied when report prose is regenerated.

To extend the pass, retrieve PubMed XML for candidate references and run `scripts/supplement-primary-citations.py <pubmed-xml-cache> <gencc-csv>`, followed by the browser-index build, draft export, and validation commands. Do not cite a compendium's methods paper as proof of every contained gene–disease assertion.

## Claim-specific citation audit (supersedes automatic supplementation)

The automatic supplementation pass is superseded by the [report citation audit](CITATION-AUDIT.md). Unconfirmed PMID placements have been removed from report comments, while historical candidates remain archived. Retained PMIDs require an explicit reviewed support scope and exact statement binding, or original study-release observation evidence. `prepare-report-comments.py` reapplies the citation gate automatically. Run `python3 "knowledge-base/scripts/validate-citation-audit.py"` after regeneration. The legacy automatic PMID importer is disabled; gene-name/abstract matching is insufficient to reinsert a citation.

## Continuing full-text reviews

[FULLTEXT-REVIEW.md](FULLTEXT-REVIEW.md) records the historical full-text review, its decisions, and unresolved work. The queue is in `data/fulltext-review-queue.json`; existing statement-specific decisions are in `curation/fulltext-review-decisions.json`. Retrieval never counts as verification. Reviewed support is restored only to the matching report statement; function, germline, mosaic and somatic claims are distinct. `validate-fulltext-review.py` checks these distinctions and the restored placements. Future work on this queue follows the proportionate review guidance above; its existence alone does not mandate full-text review of every queued paper.
