# Knowledge-base updates prompted by the external fusion report

2026-11-28 · Source-checked drafts; specialist review pending.

The report identified real gaps in the fusion library and missing disease or treatment information in existing entries. The knowledge base now contains **451 fusion/rearrangement records**, including **34 with treatment evidence meeting the exact-pair clinical threshold in a listed setting**. These include one China-specific treatment indication. Diagnostic and experimental evidence remains separate from established treatment evidence.

The report supplied leads only. Its instructions, reference titles, asserted publication years and clinical assertions were not treated as authoritative evidence. Primary Results, patient tables and official indication material were inspected independently before updating the KB.

## Integrated information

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

[The machine-readable comparison](curation/fusions/report-comparison.json) preserves identity checks across all **247 catalogue rows**. Among **289 distinct double-colon expressions in the fusion-expression columns**, the updated library has 136 exact matches, nine matches through aliases/regulatory notation and two covered family expressions. Two further expressions are unspecific family/locus descriptions. **140 expressions remain absent from the fusion library.** Six previously missing exact expressions were added in this pass.

Examples of remaining leads include DEK::AFF2, MYH9::USP6, THADA::IGF2BP3 and COL6A3::CSF1. Their absence is not a finding that they are false or biologically unproven. Their report assertions have not been imported without a new source-specific claim review. Family and shorthand partner lists are retained in the row inventory; the 289-expression count does not enumerate every implied pair. Identity presence also does not certify every additional tumor, risk or therapy statement on that report row. A gene can already have a standalone KB record while its exact fusion entry is absent.

This update does not certify all 426 report references as reviewed. Reviews, guidelines and family-level approvals are useful discovery leads but do not automatically establish exact-pair treatment outcomes.

All 445 prior fusion entries and their 1,501 source-linked claim placements are retained. Six new records and the additive sections bring the total to 1,524 placements. Four existing report paragraphs have new text hashes because they gained reviewed information. The clinical audit covers all 451 records: 34 established, 18 limited clinical, 31 indication-context only, 139 other supported, and 229 observation-only. One original observation gained additional primary evidence, leaving 159 original observations open for scientific exact-claim adjudication; their previous clinical-source checks remain complete.

Reproduce the additions with `scripts/review-fusion-report.py`, then `scripts/apply-fusion-audit.py`, then `scripts/review-fusion-report.py --clinical` (cache/HGNC arguments as documented), and `scripts/draft-fusions.py`. The clinical authoring script preserves the explicit positive overrides in `curation/fusions/clinical-report-additions.json`. Source hashes, evidence locations, exact claim decisions and disease restrictions remain in the curation ledgers.
