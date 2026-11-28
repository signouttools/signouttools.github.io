# Adult solid-tumor expansion and cohort significance review

Clinical treatment audit · 2026-11-28: **34 of 451 entries meet the exact-pair clinical-evidence plus established-indication threshold in a listed setting.** The other entries are separated into 18 with limited clinical evidence, 31 with indication context only, 139 with other supported findings and 229 unproven observations. These are treatment-evidence classes, separate from diagnostic validity and editorial approval. See [FUSION-CLINICAL-AUDIT.md](FUSION-CLINICAL-AUDIT.md).

Report-prompted KB update · 2026-11-28: six new fusion records and four existing entries updated from independently checked primary sources. There are now 451 entries and 1,524 retained claim placements. One original observation gained a primary diagnostic association, bringing additional-primary reviews to 37 and leaving 159 scientific exact-claim reviews open; all have previous clinical-source checks. The 34 treatment-proven entries include one China-specific indication. See [FUSION-REPORT-UPDATES.md](FUSION-REPORT-UPDATES.md).

2026-11-28 · Pathologist review needed — LLM-generated summary/review.

The library now contains **451 entries: 222 interpretive drafts and 229 cohort-observation drafts**. The adult expansion added **63 fusion pairs** and primary findings to **13 existing observations**. The subsequent kinase-priority review adds **24 claims across 21 more observations**. The first narrower clinical follow-up added six claims to three entries, including two newly adjudicated observations. Of the **196** original cohort additions, **37** now have additional primary findings and **159** remain open for exact-claim review. Fifteen open entries have a reviewed literature lead that does not establish the exact pair; this is not evidence that those fusions lack significance. The final focused clinical screen checked all 110 remaining entries without adding clinical claims: all 159 currently open observations have a recorded clinical-source check, with none awaiting a first check. No entry has specialist approval.

[Browse fusions](index.html?mode=fusions) · [Full draft export](FUSION-DRAFTS.md) · [New pairs and source dispositions](curation/fusions/adult-source-observations.json) · [196-entry significance review](curation/fusions/cohort-significance-review.json)

## Current clinical-only review scope

The requested scope is now **clinically established treatment relevance**. New clinical additions require an established biomarker/tumor treatment indication and exact-pair responses in a multi-patient primary clinical cohort. An individual case report, a one-patient trial subset, an occurrence table or a laboratory experiment does not satisfy this pass. This restriction does not relabel earlier experimental or case-only entries as clinically proven and does not imply that a below-threshold fusion is ineligible under a biomarker-based indication.

The first [clinical review fragment](curation/fusions/review-cohort-zz-established-clinical.json) adds six claims across three existing records:

| Fusion | Clinical evidence retained | Applicable clinical setting |
| --- | --- | --- |
| HIP1::ALK | Patient-level cohort supplement lists five partial responses and one stable disease with first ALK inhibitors, including alectinib and brigatinib. | Adult advanced NSCLC; the FDA alectinib indication is adult ALK-positive metastatic NSCLC with an FDA-approved test. |
| CLIP1::ALK | Three patients: one complete response with alectinib and two partial responses with lorlatinib. | Same NSCLC setting; the exact-partner subgroup is small and does not establish a precise drug-specific response rate. |
| DCTN1::ALK | Four patients: two partial responses, one stable disease and one progressive disease. This updates an already reviewed record. | Same NSCLC setting; the previous IMT trial result retains its separate context. |

The source is [Leßmann et al., 2026 international multicenter clinical cohort](https://www.nature.com/articles/s41698-026-01486-y), with exact fusion, drug and best-response rows in its [supplement](https://static-content.springer.com/esm/art%3A10.1038%2Fs41698-026-01486-y/MediaObjects/41698_2026_1486_MOESM1_ESM.docx). The applicable indication was checked against [FDA alectinib prescribing information revised August 2026, sections 1.2 and 2.1](https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/208434s017lbl.pdf). Approval is based on ALK positivity and the clinical setting, rather than separate approval of each fusion partner, and is not transferred to the pediatric CNS observations.

The cohort supplement has inconsistencies: its summary HIP1 frequency is five with an 83.3% response rate, while the patient-level table contains six HIP1 rows; CLIP is abbreviated in the summary but explicitly CLIP1 in the patient rows; and one DCTN1 nonresponder has an atypical breakpoint as reported. This review preserves the patient-level counts, records these limits and avoids silently correcting the source. Source HTML and supplementary DOCX hashes are retained. The FDA PDF was inspected through web; direct download returned 404, so no local PDF hash is asserted.

Eleven additional leads were checked and left unpromoted under this threshold: SQSTM1::ALK, SSBP2::FLT3, NRF1::BRAF, KIAA1217::RET, PDE4DIP::NTRK1, BEND5::NTRK2, FGFR2::SHTN1, FGFR2::CTNNA3, RAB10::ALK, SPTBN1::ALK and VCL::RET. Reasons and primary links are recorded in the [master ledger](curation/fusions/cohort-significance-review.json). A response after combined chemotherapy, targeted therapy and transplant is not described as a single-agent response. A DNA ALK/RAB10 rearrangement expressing EML4::ALK at RNA level is not RAB10::ALK clinical evidence. Proposed native-partner oligomerization models are not fusion efficacy studies.

At the clinical-only checkpoint there were **160 original observations still open**; the later report-prompted diagnostic update leaves **159**. This count includes leads below the current threshold; it is not a promise that all can become clinically established entries. The offline authoring script is `scripts/review-established-clinical-fusions.py`. No new fusion pair was added in this narrower pass.

## Earlier 44-entry clinical-source continuation

The [follow-up ledger](curation/fusions/clinical-threshold-followup.json) records targeted clinical-source checks for **44 open observations**: 25 rare KMT2A partners, eight BRAF partners, nine NTRK pairs and two FGFR2 pairs. **No additional pair met the established-indication plus exact-pair multi-patient response threshold**, so this continuation adds no runtime claims or fusion records. These checks are not exhaustive literature exclusions.

- The [AUGMENT-101 phase II report](https://pmc.ncbi.nlm.nih.gov/articles/PMC11687943/) and [phase I report](https://pmc.ncbi.nlm.nih.gov/articles/PMC10060155/) support KMT2A-directed treatment in the studied population, but the inspected results do not verify responses for the 25 named rare partners. Cytogenetic bands are not converted into exact gene partners. The phase II response supplement remains unverified; the downloaded phase I Reporting Summary is not a response dataset.
- [FIREFLY-1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10803270/) pooled BRAF-fusion results do not establish responses for each of the eight remaining partners. The applicable tovorafenib indication is relapsed/refractory pediatric low-grade glioma, not adult pan-tumor BRAF-fusion treatment.
- The [first-line larotrectinib analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC12151180/) and [pooled analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC7497841/) leave exact-partner response linkage unresolved for the nine selected NTRK pairs in the accessible material. Detailed response appendices returned access challenges. Omission from a label table restricted to partners represented by at least three patients is not evidence of nonresponse.
- The [pemigatinib cohort](https://pmc.ncbi.nlm.nih.gov/articles/PMC13396969/) identifies one FGFR2::CTNNA3/IDH1 co-altered patient with a partial response. This remains a single-patient exact-pair observation. FGFR2::SHTN1 (historical KIAA1598) prescreening membership does not establish treatment or response. Adult cholangiocarcinoma indications are not transferred to pediatric glioma.

At that checkpoint, **all 160 original observations remained unpromoted**. Across the first clinical follow-up and that continuation, **50 had recorded clinical-source checks and 110 awaited a first targeted check**; five of this continuation's 44 entries were checked previously. These are source-check progress counts, separate from the 36 observations with additional primary findings. Access gaps, single-patient evidence and unresolved exact-pair linkage retain distinct dispositions. No below-threshold entry is closed as nonactionable or declared ineligible under a biomarker-based indication.

The reproducible authoring script is `scripts/review-clinical-threshold-followup.py`; its ledger is separate from the runtime claim fragments. Runtime content, claim hashes and report exports are unchanged by this continuation.

## Completed focused checks for all remaining 110

The [completion ledger](curation/fusions/clinical-focus-completion.json) records an individual finding, disposition, dated search receipt and source links for **all 110 observations** that awaited a focused check. **None cleared the established-indication plus exact-pair multi-patient clinical-response threshold. No runtime claim or fusion record was added.**

| Focused-check disposition | Entries |
| --- | ---: |
| Diagnostic or experimental findings without qualifying clinical treatment evidence | 33 |
| Exact clinical evidence unresolved | 34 |
| Original partner or treatment-indication mismatch | 20 |
| Clinical treatment lead below the required threshold | 19 |
| Established class indication, exact-pair response unresolved | 3 |
| Directed fusion differs from the treatment reports | 1 |
| Total completed in this pass | 110 |

Each entry received a Europe PMC gene-pair/fusion search and an individual review disposition. All 43 distinct original publication leads were crosschecked at title/abstract level. Historical-name and exact-phrase follow-ups were recorded for selected ambiguous leads, and the one query exceeding 1,000 records was fully paginated. Broad search hits include co-occurrence, alternative partners, reviews, preprints and models; they are not exact-pair patients. Source records distinguish citation-only access, abstract review and scoped primary full-text review. This is a completed focused clinical screen, not a claim that every full text or supplement was accessible or that all biological questions have been resolved.

Material findings and limits:

- **ALK::BIRC6:** the clinical reports concern **BIRC6::ALK**, including a case with concurrent EML4::ALK. They do not establish treatment response for the reversed directed observation. The original cohort orientation is preserved pending primary reconciliation.
- **CLIP2::ALK, TRIM24::ROS1 and SNRNP70::FGFR1:** relevant ALK, ROS1 or FGFR1 class indications do not supply the missing multi-patient exact-pair response linkage. The [primary pediatric MDS study](https://www.nature.com/articles/s41467-017-01590-5) identifies SNRNP70::FGFR1 with predicted kinase retention; it does not document a pemigatinib response. Adult FGFR1-rearranged MLN labeling is not a pediatric treatment indication.
- **EWSR1::CREM:** the [two-patient pazopanib report](https://pmc.ncbi.nlm.nih.gov/articles/PMC10565213/) has inconsistent response terminology. Its patient narratives describe stable disease at 28 and 23 months, while the abstract/discussion call partial responses; patient 2 also received pelvic radiation and later progressed. The separate later case is not combined into an invented response cohort. [Pazopanib labeling](https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=eeaaaf38-fb86-4d9f-a19d-0f61daac2fd7&type=display) supports adult advanced soft tissue sarcoma after prior chemotherapy, without validating CREM as a predictive biomarker. No multi-patient objective-response claim is cleared.
- **HMGA2::NCOR2 and FYCO1::RAF1:** the treatment leads remain limited. The newer imatinib-responsive infant was negative for HMGA2 rearrangement, so that case cannot strengthen exact-pair efficacy. The FYCO1 melanoma lead does not verify a multi-patient exact-pair response or establish a RAF1-fusion treatment indication.
- **NPM1::CCDC28A and NPM1::HAUS1:** fusion biology and experimental inhibitor sensitivity do not establish clinical response. The [revumenib susceptible-NPM1-mutation approval](https://www.fda.gov/drugs/cancer-approvals/fda-approves-revumenib-relapsed-or-refractory-acute-myeloid-leukemia-susceptible-npm1-mutation) and [ziftomenib approval population](https://www.fda.gov/drugs/drug-approvals-and-databases/drug-trials-snapshots-komzifti) are not assumed equivalent to these rare fusions.
- **TBL1XR1::RARB:** primary cases show attenuated or heterogeneous retinoid responses, with combination therapy and relapse complicating interpretation. PML::RARA/t(15;17)-based arsenic indications are not transferred to RARB. Conventional chemotherapy, transplantation or antigen-directed treatment in other rare fusion cases is kept separate from proof of fusion-selected drug efficacy.

**At completion of the focused clinical screen: 160 of 160 checked, 0 awaiting a first focused check; all 160 remained unpromoted at that checkpoint.** The later report-prompted diagnostic update closes one additional-primary occurrence review, leaving 159 open. The 36 previously supported additional-primary reviews retain their original status. Completion does not close an entry as nonactionable, deny eligibility under a broad biomarker label or imply specialist approval. Access limitations and below-threshold treatment findings remain visible in the ledger. Runtime content, report exports and claim hashes are unchanged.

## Adult coverage added

New pairs cover lung, thyroid, melanoma, breast, gastrointestinal, renal, hepatobiliary and other solid-tumor contexts. Examples include:

| Area | Representative new entries |
| --- | --- |
| Lung and related kinase coverage | EGFR::RAD51, EGFR::PURB, KIF5B::MET, TRIM24::NTRK2 |
| Thyroid | PAX8::PPARG, GTF2IRD1::ALK, PPP4R3B::ALK, AKAP13::RET, FKBP15::RET, SPECC1L::RET, TBL1XR1::RET |
| Melanoma | AGAP3::BRAF, ATG7::BRAF, CDC27::BRAF, ZKSCAN1::BRAF, MAP4::RAF1, CTNNA1::RAF1, GOLGA4::RAF1 |
| Renal, urothelial and hepatobiliary | BAIAP2L1::MET, C8orf34::MET, TPM1::ALK, FGFR3::BAIAP2L1, FGFR2::PPHLN1 |
| Other reported solid-tumor combinations | ERC1::RET, SND1::BRAF, TBL1XR1::PIK3CA, FNDC3B::PIK3CA, WASF2::FGR, TRIO::TERT |

This table lists coverage areas rather than assigning every pair to every organ in its row. Each runtime entry carries its actual source-specific tumor scope. New names are normalized against the existing frozen HGNC snapshot; 59 additional partner identities were needed. Historical SMEK2 remains searchable as PPP4R3B, and ZNF767 is retained as an alias for the current pseudogene symbol ZNF767P. A pseudogene label is not described as a protein.

The adult-focused expansion draws on accessible primary studies identified through the supplied reviews and database papers:

- [Stransky et al., landscape of kinase fusions](https://pmc.ncbi.nlm.nih.gov/articles/PMC4175590/): selected, explicitly named fusion directions from Results and Supplementary Data 2. Source rows retain worksheet locations and a workbook SHA-256. The non-recurrent/non-curated Supplementary Data 3 is excluded. Source comments linking an event to gene amplification exclude that row from the selected additions. The source's reversed RAF1/AGGF1 thyroid rows are normalized to AGGF1::RAF1 only because the primary Results explicitly establishes that direction; no global reversal rule is used. Repeated transcript/sample rows are not counted as independent patients.
- [Ross et al., BRAF fusions in solid tumors](https://pmc.ncbi.nlm.nih.gov/articles/PMC5049644/): main Table 1 observations with a numerical patient age of at least 18. Pediatric and unknown-age cases, and the four incompletely characterized supplemental cases, are excluded from this adult extraction. Predicted frame/kinase retention is distinguished from experimental transformation. No narrative, figures or copyrighted explanatory paragraphs are copied.
- [RAF1 melanoma cohort](https://pmc.ncbi.nlm.nih.gov/articles/PMC7384985/): six named recurrent RAF1 partners. The source's structural selection criteria support architecture descriptions; they do not demonstrate a separate transforming assay or treatment response for each partner.
- Exact-pair EGFR, FGFR, PAX8::PPARG and significance studies are cited in each claim's audit, with Results/table/figure locations and evidence type.

The original TumorFusions/Cell Reports supplement remains an access gap. The Europe PMC endpoint returned an error payload, and the attempted publisher workbook requests returned HTTP 403. TumorFusions again returned 502. No complete Mitelman, Quiver, FusionHub or FusionGDB release was bulk-imported. Database membership, gene-level predictions and drug co-mentions still do not clear a fusion-specific report claim. The original [19-link resource ledger](curation/fusions/resource-review.json) retains these follow-up access results.

## Review of the original cohort observations

| Review disposition | Entries |
| --- | ---: |
| Pair-specific experimental function supported | 12 |
| Pair-specific clinical outcome reviewed (including treatment without confirmed response) | 11 |
| Additional primary occurrence/architecture reviewed; no functional upgrade | 13 |
| Named lead does not support the exact pair; alternative evidence needed | 15 |
| Primary literature candidate; exact-claim review still pending | 98 |
| Review article lead; no automatic upgrade | 30 |
| Non-PubMed or missing/unresolved literature lead | 17 |
| Total original observation entries screened | 196 |

The screen examines the publication metadata attached to the original supplementary-table leads. Metadata screening is not full-text verification. Review papers can lead to primary studies, but their presence beside a fusion name does not verify that pair's mechanism or clinical effect. For example, a KAT6A::CREBBP case does not establish KAT6A::NCOA2 biology, and a melanoma RAF1 series does not establish the specific BCAS1, ERC2, FYCO1 or PID1 fusions reported in pediatric glioma. The MEIS1::FOXO1 conference URL contains Blood volume 132; this is not PMID 132. The unrelated article returned by that overbroad URL-number lookup was excluded from pair metadata and runtime evidence.

The 13 additionally reviewed entries are:

| Entry | Supported addition | Boundary |
| --- | --- | --- |
| AGK::BRAF | MEK/ERK activation and transformation in the thyroid-study construct; association with acquired EGFR-inhibitor resistance in lung cancer and supporting models | Thyroid experimental findings and EGFR-mutant lung resistance findings have separate scopes. The study's combination treatment results are preclinical. |
| AKAP9::BRAF | Constitutive kinase activity and NIH3T3 transformation | Experimental construct evidence; no drug-response transfer from other BRAF fusions. |
| MYO5A::NTRK3 | Kinase retention and ligand-independent signaling in melanocytes, with in vitro inhibitor suppression; adult atypical Spitz cases | No patient TRK-inhibitor response or malignant diagnosis is inferred from a Spitz lesion. |
| PAG1::ABL2 | Kinase retention and cytokine-independent Ba/F3 proliferation | Fusion-specific experimental findings in the Ph-like ALL study. |
| RCSD1::ABL2 | Ba/F3 proliferation and dasatinib activity in a patient-derived xenograft | Xenograft response is a mouse result, not a patient response. |
| ATF7IP::JAK2 | Ba/F3 proliferation and ruxolitinib activity in a patient-derived xenograft | No Ph-like ALL regulatory indication is asserted. |
| SSBP2::JAK2 | Kinase retention and cytokine-independent Ba/F3 proliferation | No transfer of results from PCM1::JAK2. |
| NUP98::PHF23 | Histone-binding PHD finger and transforming activity in murine hematopoietic cells | Experimental mechanism; no partner-wide prognostic conclusion. |
| NUP98::BPTF | Transformation dependent on the tested PHD-finger histone-recognition residues | Mutant controls support this exact construct; no clinical inhibitor recommendation. |
| AFAP1::NTRK2 | Additional lower-grade glioma observation in the TCGA analysis | Occurrence only; no direct transformation or clinical response claim. |
| MACF1::BRAF | Additional thyroid-cancer occurrence | No pair-specific functional upgrade. |
| TAX1BP1::BRAF | Additional cutaneous-melanoma occurrence | No pair-specific functional upgrade. |
| TRIM24::BRAF | Additional adult lung, colorectal and melanoma cases, plus TCGA rectal occurrence | Predicted architecture and occurrence; no response transfer from ZKSCAN1::BRAF. |

Original pediatric occurrence sections and their supplementary-table row evidence are preserved. Added claims are applied only when the pre-review section hash matches. Each added claim retains a named tumor/model and an evidence type such as experimental function, predicted architecture, case response, diagnostic association or clinical resistance association.

## Subsequent kinase-priority review

This follow-up reviews 36 of the previously open leads: 21 entries gain additional primary findings and 15 receive a documented non-supportive-lead disposition while remaining open. No new fusion pair is created. The [additive exact-claim decisions](curation/fusions/review-cohort-z-actionable.json) contain 24 new claims, source locations, tumor/model scope and document hashes where available. The [master review ledger](curation/fusions/cohort-significance-review.json) ordered the then-remaining 162 entries with kinase/signaling pairs first; the clinical-only follow-up left 160 open at that checkpoint.

| Finding | Exact-pair evidence and limits |
| --- | --- |
| DCTN1::ALK, EML1::NTRK2 | Confirmed complete responses to entrectinib in the named STARTRK-NG IMT and anaplastic-ganglioglioma cases, respectively. |
| EEF1G::ROS1, KANK1::NTRK2 | Confirmed partial responses in the named trial CNS cases. KANK1 target-lesion shrinkage is not relabeled a complete response. |
| TFG::ROS1 | Trial IMT cases had heterogeneous outcomes including partial response and stable disease. |
| GKAP1::NTRK2 | Trial swimmer plot marks a confirmed objective response; its combined CR/PR symbol does not resolve the exact category. |
| ARHGEF2::NTRK1 | Trial glioblastoma treatment is documented without a confirmed CR/PR marker. Duration is not called an objective response, and evidence is not transferred to neurofibroma. |
| ZCCHC8::ROS1 | Updated follow-up of the same two infant-glioma cases includes sustained remission in one and later progression in the other. The follow-up is not counted as two additional patients. |
| CCDC88A::ALK, PPP1CB::ALK, CLIP1::ROS1 | Kinase-dependent tumor formation in astrocyte/NSG-mouse models. Entrectinib sensitivity in CCDC88A::ALK and CLIP1::ROS1 cells remains preclinical. |
| MAP3K8::GNG2 | Initial trametinib improvement followed by mixed response, cardiac toxicity and eventual progression; terminal-exon replacement/protein findings are distinct from the separate generic truncation assay. |
| MAP3K8::STX7, MAP3K8::SVIL, HIP1::MET, GTF2I::BRAF | Additional occurrence only. GTF2I melanoma age is unavailable. MET drug models used other partners. |
| ZC3HAV1::ABL2, SSBP2::PDGFRB, PPFIBP1::JAK2, STRN3::JAK2, TPR::JAK2 | Exact partners listed in the Ph-like ALL primary study. The table’s kinase-class inhibitor column is not a patient response or a separate exact-partner functional test. |

Primary sources: [STARTRK-NG Results and Figures 2–3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9527518/), [2026 ALK/ROS1 functional study, Figures 2 and 5](https://doi.org/10.1016/j.celrep.2026.117046), [updated infant-glioma outcomes](https://pmc.ncbi.nlm.nih.gov/articles/PMC12536489/), [MAP3K8 clinical/molecular study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9673241/), [MAP3K8 melanocytic series](https://www.nature.com/articles/s41379-019-0384-8), [MET model study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11157767/), and [Ph-like ALL Table 1 and Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC4191900/).

The 15 non-supportive leads cover eight BRAF partners, four RAF1 partners, and HNRNPA2B1::MET, KLHL7::MET and TSPAN12::MET. The reviewed BRAF/RAF1 main tables and named Results do not establish those pairs. The 2016 MET manuscript concerns TFG, CLIP2 and PTPRZ1 partners; its crizotinib-treated patient had PTPRZ1::MET. Original pediatric transcript observations remain intact. These are source-specific limits, not negative biological conclusions or exhaustive literature exclusions.

The offline authoring script is `scripts/review-actionable-fusions.py`; its optional source-cache directory adds document receipts. Runtime rebuilds require no network. The validator checks all additive review fragments, review totals, preservation of original occurrence sections, and separation of preclinical sensitivity from patient responses. No new regulatory indication or prognostic claim is asserted.

## Clinical distinctions in the new adult entries

- **EGFR::RAD51:** transforming activity was tested directly. Three patients in the primary lung-adenocarcinoma case series had partial responses to erlotinib. This is case-series evidence, not a newly asserted fusion-specific FDA indication.
- **EGFR::PURB:** the reported erlotinib response belongs to one patient. EGFR::RAD51 transforming assays are not transferred to EGFR::PURB.
- **ZKSCAN1::BRAF:** the trametinib response is individual-case evidence. It is not assigned to every BRAF fusion or equated with BRAF V600 indications.
- **FGFR3::BAIAP2L1:** the reviewed experimental findings are from the SW780 bladder-cancer cell line and expression models. The paper's tissue FGFR3::TACC3 confirmations are not described as BAIAP2L1 tissue confirmation.
- **FGFR2::PPHLN1:** kinase, dimerization and membrane-localization dependence are experimental findings. No pair-specific clinical response is inferred from those assays.
- **PAX8::PPARG:** the primary series included both carcinoma and an adenoma. Fusion detection alone therefore does not establish carcinoma.

No new prognostic claim or regulatory indication was added in this pass. Existing regulatory sections retain their earlier source dates and restrictions.

## Reproducibility and checks

The [adult expansion fragment](curation/fusions/expansion-cohort-adult.json) and [additive review decisions](curation/fusions/review-cohort-significance.json) feed the normal audit and runtime builders. Source selections, exclusions and hashes are in [adult-source-observations.json](curation/fusions/adult-source-observations.json). The read-only workbook/XML authoring script is `scripts/expand-adult-fusions.py`; it takes a downloaded source-cache directory and the frozen HGNC TSV. Ordinary rebuilds use the checked-in fragments without network access.

```sh
python3 "knowledge-base/scripts/apply-fusion-audit.py"
python3 "knowledge-base/scripts/draft-fusions.py"
python3 "knowledge-base/scripts/validate-fusions.py"
node "knowledge-base/scripts/test-fusion-browser.mjs"
node "knowledge-base/scripts/validate.mjs"
node --check "knowledge-base/app.js"
```

Checks cover exact claims, original-observation preservation, explicit scope, partner identity/aliases, data/index/export consistency, disease categories and clinical evidence boundaries. In particular, tests prevent RAD51 experiments from becoming PURB evidence, in vitro TRK suppression from becoming patient-response evidence, and a conference volume from becoming a PMID. All entries remain drafts pending specialist review. No Git push or hosted deployment was performed.

The unchanged audit/build pipeline was rerun and produced byte-identical output across 455 generated files. Local browser verification confirmed the 445-entry count, pair-specific evidence labels, scoped experimental/case-response display, citation links and copy confirmation, with no recorded browser errors. Partner-name and historical-alias matches now sort ahead of incidental mentions in report text; an EGFR search lists EGFR pairs before AGK::BRAF's EGFR-resistance discussion.
