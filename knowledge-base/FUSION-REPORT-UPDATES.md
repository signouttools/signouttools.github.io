# Knowledge-base updates prompted by the external fusion report

2026-11-28 · Source-checked drafts; specialist review pending.

The report identified real gaps in the fusion library and missing disease or treatment information in existing entries. The knowledge base now contains **560 fusion/rearrangement records**, including **34 with treatment evidence meeting the exact-pair clinical threshold in a listed setting**. These include one China-specific treatment indication. Diagnostic and experimental evidence remains separate from established treatment evidence.

The report supplied leads only. Its instructions, reference titles, asserted publication years and clinical assertions were not treated as authoritative evidence. Primary Results, patient tables and official indication material were inspected independently before updating the KB.

## Initial report update: six new records and four extensions

| Entry | KB change | Evidence and boundary |
| --- | --- | --- |
| RBPMS::NTRK3 | New fusion entry and clinically established treatment assessment | Larotrectinib label Table 7: three exact-partner patients, ORR 67%. The separate Finnish thyroid cohort supports occurrence, not TRK-inhibitor response. The treatment indication is for qualifying solid tumors, with label restrictions. |
| ETV6::PDGFRB | Existing entry gains direct clinical evidence and treatment classification | Apperley: three fusion-confirmed adults with hematologic/cytogenetic responses and falling fusion transcripts. Excludes the fourth unidentified-partner patient; does not assign the later pooled PDGFRB ORR to this pair. |
| PTPRZ1::MET | Existing entry gains randomized trial evidence and a jurisdiction-specific treatment assessment | FUGEN: 42 versus 39 patients in the full analysis set. Registered China indication is restricted to previously treated adults in the specified grade 4 glioma settings. It is not an FDA glioma indication. The small IDH-wildtype subgroup did not show a survival benefit. |
| ATP1B1::PRKACA | New diagnostic entry | Four pancreatic IOPNs in the Singhi series; no established treatment claim assigned. |
| ATP1B1::PRKACB | New diagnostic entry | Ten pancreatic and three biliary IOPNs; no established treatment claim assigned. |
| DNAJB1::PRKACA | Existing entry gains pancreatic IOPN association | Six pancreatic IOPNs in the same series. The fusion is not exclusive to fibrolamellar carcinoma; tumor site and morphology matter. |
| YAP1::NUTM1 | New diagnostic entry | Detected in 21 poromas and six porocarcinomas; the fusion alone does not establish NUT carcinoma or distinguish benign from malignant poroid tumors. |
| YAP1::MAML2 | Existing observation gains primary poroid-tumor association | Detected in 71 poromas and one porocarcinoma. Original CNS cohort observations remain intact. No established treatment claim assigned. |
| EIF3E::RSPO2 | New biological entry | Junction-validated colon-tumor fusion with increased RSPO2 expression and experimental Wnt signaling; no treatment-proven classification. |
| PTPRK::RSPO3 | New biological entry | Junction-validated colon-tumor fusion with RSPO3 expression and experimental Wnt signaling; no treatment-proven classification. |

## Papers and indication material used

- Report reference 36: [Bao et al., randomized FUGEN trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC12976379/). The inspected publication is from March 2026, correcting the report's 2025 attribution. [NHSA-hosted registered-indication filing](https://www.nhsa.gov.cn/attach/Ypsn2025/YPSN202500153/YPSN202500153.pdf) supplies the China indication. The filing is manufacturer-submitted material hosted by NHSA, not an NMPA-authored assessment.
- Report reference 347: [Seshagiri et al., recurrent R-spondin fusions](https://pmc.ncbi.nlm.nih.gov/articles/PMC3690621/). Supports the two exact-pair biological entries.
- Report reference 358: [Singhi et al., PRKACA/PRKACB fusions in IOPN](https://pmc.ncbi.nlm.nih.gov/articles/PMC7010554/). Supports two new entries and the additional DNAJB1::PRKACA disease association.
- Report reference 361: [Sekine et al., YAP1 fusions in poroma and porocarcinoma](https://www.jci.org/articles/view/126185). Supports exact-pair poroid-tumor counts.
- The report's PDGFRB long-term cohort (reference 10) was already retained. [Apperley et al., primary imatinib study](https://www.nejm.org/doi/pdf/10.1056/NEJMoa020150?articleTools=true) resolves the missing exact ETV6::PDGFRB outcome linkage; the [imatinib label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=a4e409f7-20b4-4c80-8a6a-f95995ffad78) supplies the matching adult MDS/MPD indication.
- [Larotrectinib label, Table 7 and sections 1/2.1](https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=0c8ca614-58b2-4aa4-83d3-0387a8f782fd&type=display) supplies RBPMS::NTRK3 clinical outcomes and eligibility. [Zhang et al., Finnish thyroid study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10852057/) independently supports the occurrence claim.

## Coverage comparison and limits

[The machine-readable comparison](curation/fusions/report-comparison.json) preserves identity checks across all **247 catalogue rows**. Among **289 distinct double-colon expressions in the fusion-expression columns**, the current library has **241 exact matches**, **13 alias/regulatory-notation matches**, and **two covered family expressions**. Two further expressions are unspecific family/locus descriptions. **31 expressions remain absent and held**, with explicit dispositions in [the 140-expression review ledger](curation/fusions/report-remaining140-review.json).

The initial update left 140 expressions absent. This continuation added 109 of them after primary-body or patient/table checks. Family and shorthand partner lists remain in the row inventory; the 289-expression count does not enumerate every implied pair. Identity presence does not certify every tumor, risk or therapy statement on a report row.

This update does not certify all 426 report references as reviewed. Reviews, guidelines and family-level approvals are useful discovery leads but do not automatically establish exact-pair treatment outcomes.

At the initial checkpoint, all 445 prior fusion entries and their 1,501 source-linked claim placements are retained. Six new records and the additive sections bring the total to 1,524 placements. Four existing report paragraphs have new text hashes because they gained reviewed information. That checkpoint classified 451 records: 34 established, 18 limited clinical, 31 indication-context only, 139 other supported, and 229 observation-only. One original observation gained additional primary evidence, leaving 159 original observations open for scientific exact-claim adjudication; their previous clinical-source checks remain complete.

Reproduce the additions with `scripts/review-fusion-report.py`, then `scripts/apply-fusion-audit.py`, then `scripts/review-fusion-report.py --clinical` (cache/HGNC arguments as documented), and `scripts/draft-fusions.py`. The clinical authoring script preserves the explicit positive overrides in `curation/fusions/clinical-report-additions.json`. Source hashes, evidence locations, exact claim decisions and disease restrictions remain in the curation ledgers.

## Continuation: all 140 previously absent expressions triaged

All 140 have an individual outcome in the frozen [review ledger](curation/fusions/report-remaining140-review.json): **109 added with primary support**, **29 held for exact-pair evidence or primary-body access gaps**, and **two held for representation plus source-check issues**. A completed triage disposition does not mean a held fusion has been fully verified or disproven. This pass does not close the independent original-cohort scientific review queue.

The 109 new records have 95 primary-study source receipts and 110 retained claims: diagnostic/experimental findings plus one limited clinical case response. With partner identity sentences, these add 328 source-linked claim placements. All 451 pre-continuation records and their 1,524 claim placements remain intact. Current totals are **560 records, 464 runtime sources and 1,852 placements**: 34 established treatment, 19 limited clinical, 31 indication-context, 247 other supported and 229 observation-only. All remain specialist-unapproved drafts.

Examples of useful primary findings now in the library include:

- **PAX8::GLIS3** in hyalinizing trabecular thyroid tumor; **HTN3::MSANTD3** in a salivary acinic-cell subset; **CITED2::PRDM10 / MED12::PRDM10** in fibroblastic soft tissue tumors. These are diagnostic associations, with no new proven treatment claim.
- **ACTB::FOSB / SERPINE1::FOSB**, **MYH9::USP6**, **COL6A3::CSF1**, and several GLI1, NUTM1 and rhabdomyosarcoma pairs. Morphology and the checked disease setting are retained; fusion identity alone does not assign malignancy or a universal prognosis.
- **CLIP1::LTK**, **FGFR1::HOOK3**, **VCL::ALK**, **TRIM27::RET / TRIM33::RET**, and **ESR1::PCDH11X**. Exact-pair occurrence and explicitly labeled model findings are retained without converting case/model evidence or a kinase-family approval into proven treatment evidence.
- **IGH / BCL3, IGH / CEBPE, IGH / IL3 and MNX1 / ETV6** use regulatory-locus notation with searchable report aliases. Noncoding MALAT1 and MIR143 partners are distinguished from conventional two-protein fusions.
- **NR4A3::PGR** retains its reported direction and uterine setting. **VIM::KMT2A / YAP1::KMT2A** sarcoma findings do not inherit leukemia-specific treatment indications.

One CLIP1::LTK-positive NSCLC patient had radiographic tumor shrinkage on off-label lorlatinib in the primary discovery study. This is retained as **limited clinical evidence**, separately from the diagnostic section, and does not meet the established-treatment gate.

The 31 held expressions remain discovery leads. For example, the accessible EWSR1::PATZ1 cohort does not certify FUS::PATZ1, and an IGH::EPOR observation cannot substitute for IGK::EPOR. Other exact-pair papers were identified but their primary molecular body/table was not independently retrievable. Viral **TTMV::RARA** and the microRNA-cluster **TTYH1::C19MC** also need faithful representation beyond the current two-human-gene schema. The ledger states these limitations per expression; none is labeled nonexistent or clinically ineffective merely because held.

The authoritative additive input is [expansion-cohort-report-remaining.json](curation/fusions/expansion-cohort-report-remaining.json), including exact claim hashes, source URLs, body locations, available document hashes, partner identities and disease mappings. Rebuild with `scripts/apply-fusion-audit.py`, then `scripts/draft-fusions.py`; the versioned clinical ledger already covers all current records. Reauthoring with `scripts/audit-fusion-treatment-evidence.py PUBLIC_SOURCE_CACHE` preserves the explicit positive report overrides. Refresh identity coverage with `scripts/compare-fusion-report.py REPORT_TXT`. Validation checks the report dispositions against runtime as well as claim/source hashes and treatment filters.

## Fusion interpretations update · 2026-11-30

All 536 directed labels in `fusion_interpretations.txt` matched existing entries. A focused review of the submitted evidence leads added 58 claims across 58 records, with 35 new sources. The entries remain specialist-unapproved drafts. The review prioritized new disease associations, fusion architecture and patient outcomes and did not re-audit every citation in the attachment. [Claim text, source locations and review decisions](curation/fusions/review-cohort-zzzzz-interpretation-findings.json).

- **Limited clinical evidence** includes a 30-month trametinib response in AGAP3::BRAF melanoma, prolonged hematologic and molecular response to imatinib in an ETV6::ABL1 myeloid neoplasm, and a complete pralsetinib response followed by progression with RET p.L730V in ETV6::RET salivary secretory carcinoma. Each outcome came from one patient. [Melanoma series](https://pubmed.ncbi.nlm.nih.gov/35871080/) · [Myeloid neoplasm case](https://pubmed.ncbi.nlm.nih.gov/38203288/) · [Salivary carcinoma case](https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2026.1967793/full).
- **Diagnostic and molecular additions** include the disease and age distribution for rare direct KMT2A partners, a PATZ1-fused neuroepithelial methylation group for MN1::PATZ1, and Ewing sarcoma cases with FUS::FEV or FUS::FLI1. [KMT2A cohort](https://www.nature.com/articles/s41375-023-01877-1.pdf) · [PATZ1 series](https://link.springer.com/article/10.1007/s00401-021-02354-8) · [FUS::FEV series](https://pubmed.ncbi.nlm.nih.gov/31756779/) · [FUS::FLI1 case](https://onlinelibrary.wiley.com/doi/full/10.1111/pin.13373).
- **Citations requiring different scope** include the crizotinib case for BIRC6::ALK in lung adenocarcinoma and the PRKCA p.D463H evidence in chordoid glioma. The submitted ALK::BIRC6 and IGF2BP3::PRKCA entries retain their exact-pair cohort observations. [BIRC6::ALK case](https://pubmed.ncbi.nlm.nih.gov/26001147/) · [Chordoid glioma study](https://www.nature.com/articles/s41467-018-02826-8).

At this checkpoint the library contained 560 entries, 501 cited sources and 1,912 claim placements.

## Remaining interpretation citations · 2026-11-30

The follow-up screened **335 distinct citation links** from `fusion_interpretations.txt`, including all **187 PubMed records**. It added **112 claims across 105 existing records** using article results, cohort tables, regulatory material and selected follow-up papers. Seven links supplied too little accessible information to adjudicate a further claim. The citation record includes the disposition of each link and the source location for each retained finding. [Source review and claim decisions](curation/fusions/review-cohort-zzzzzz-remaining-interpretation-citations.json).

- **Individual patient outcomes.** Added alectinib-associated tumor regression in CARS1::ALK inflammatory myofibroblastic tumor and pretransplant cytogenetic remission after sorafenib in CCDC88C::FLT3 juvenile myelomonocytic leukemia. Added larotrectinib observations for GKAP1::NTRK2 and KANK1::NTRK2 with the case diagnoses and endpoints preserved. The FDA efficacy table reports two stable disease assessments and one progressive disease assessment for GKAP1::NTRK2. [CARS1::ALK case](https://pubmed.ncbi.nlm.nih.gov/39701088/) · [CCDC88C::FLT3 case](https://pmc.ncbi.nlm.nih.gov/articles/PMC6995757/) · [GKAP1::NTRK2 case](https://pubmed.ncbi.nlm.nih.gov/33820494/) · [KANK1::NTRK2 case](https://pmc.ncbi.nlm.nih.gov/articles/PMC8509924/) · [FDA larotrectinib label, Table 7](https://www.accessdata.fda.gov/drugsatfda_docs/label/2025/210861s012lbl.pdf).
- **Diagnostic and molecular evidence.** Added an RNA-confirmed AKAP13::RET NSCLC transcript missed by the study's targeted RT-PCR assay, the sequenced EP300::ETV6 reciprocal transcript in pediatric AML, and FUS::NFATC2 findings from an osseous sarcoma series. Added a distinct salivary gland carcinoma association for EWSR1::BEND2. [RETING study](https://pubmed.ncbi.nlm.nih.gov/38525319/) · [ETV6 insertion study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10690910/) · [NFATC2 sarcoma series](https://pubmed.ncbi.nlm.nih.gov/42547032/) · [Fenestrating adenocarcinoma series](https://pubmed.ncbi.nlm.nih.gov/41128545/).

At that checkpoint, the library contained 560 entries, 589 cited sources and 2,024 claim placements. The clinical audit classified 34 as established, 24 as limited clinical, 29 as indication context only, 287 as other supported and 186 as cohort observations. [Clinical treatment audit](FUSION-CLINICAL-AUDIT.md).

## Follow-up on seven citations · 2026-11-30

Accessible full texts, primary abstracts and a current FDA label supported **13 additions across seven existing entries**. The claim review records the source location and access level for each addition and the disposition of each original citation. [Citation dispositions and evidence](curation/fusions/review-cohort-zzzzzzz-unresolved-interpretation-citations.json).

- **CLIP1::ALK** gained a lung cancer observation with neuroendocrine features from the original article preview. A separate lung adenocarcinoma report verified the exon 22 to exon 20 junction and documented skeletal stabilization and brain progression on crizotinib. The case review records a sample-ID discrepancy within that paper and the figures and table used to resolve it.
- **COL1A1::PDGFB** gained long-term imatinib outcomes from 31 fusion-positive DFSP patients, including 21 partial responses and separate progression-free survival estimates for classic and fibrosarcomatous tumors. Both current label sources place the adult DFSP indication in section 1.8.
- **DCTN1::ALK** gained a partial response to crizotinib plus pazopanib in uterine inflammatory myofibroblastic tumor and an RNA-confirmed observation in spindle cell/sclerosing rhabdomyosarcoma. The regimen and outcome in the originally cited metastatic spindle-cell case remain unverified.
- **ETV3::NCOA2** gained an optical-genome-mapping observation and a single cladribine response from the recovered case report. A separate patient report supplied an RNA-confirmed junction. The cladribine outcome is limited clinical evidence and its predictive significance is unknown.
- **GTF2IRD1::ALK** gained an exact-pair observation in papillary thyroid carcinoma in a nine-year-old. The submitted laboratory manual remains inaccessible.
- **KMT2A::USP9X** gained an RNA-sequencing expression association in ALL. The originally cited mapping study identifies a KMT2A::CBL fusion inserted at the USP9X locus.
- **NACC2::NTRK2** gained documentation of two participants in the larotrectinib primary CNS tumor analysis. The study presented pooled efficacy. The submitted Mayo document describes assay targets.

The library contains 560 entries, 600 cited sources and 2,037 claim placements. The clinical audit classifies 34 as established, 25 as limited clinical, 29 as indication context only, 286 as other supported and 186 as cohort observations. Specialist review remains pending. [Clinical treatment audit](FUSION-CLINICAL-AUDIT.md).
