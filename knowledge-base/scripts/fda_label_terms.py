SYN = {'ERBB2': ['HER2', 'HER-2', 'ERBB2'], 'CD274': ['PD-L1', 'PDL1', 'CD274'], 'ABL1': ['BCR-ABL', 'BCR::ABL1', 'BCR-ABL1', 'Philadelphia', 'ABL1'],
       'BCR': ['BCR-ABL', 'BCR::ABL1', 'BCR-ABL1', 'Philadelphia'],
       'ESR1': ['ESR1', 'estrogen receptor', 'ER-positive', 'hormone receptor', 'HR-positive', 'HR+', 'ER+'], 'PGR': ['progesterone receptor', 'hormone receptor', 'HR-positive', 'PGR'],
       'AR': ['androgen receptor'], 'KIT': ['KIT', 'CD117'], 'MS4A1': ['CD20', 'MS4A1'], 'TNFRSF8': ['CD30'], 'TNFRSF17': ['BCMA', 'B-cell maturation antigen'],
       'FOLR1': ['FRα', 'folate receptor', 'FOLR1'], 'CLDN18': ['CLDN18', 'Claudin 18', 'claudin'], 'NTRK1': ['NTRK'], 'NTRK2': ['NTRK'], 'NTRK3': ['NTRK'],
       'FGFR1': ['FGFR1', 'FGFR'], 'FGFR2': ['FGFR2', 'FGFR'], 'FGFR3': ['FGFR3', 'FGFR'],
       'MLH1': ['dMMR', 'mismatch repair', 'MSI-H', 'MLH1'], 'MSH2': ['dMMR', 'mismatch repair', 'MSI-H', 'MSH2'], 'MSH6': ['dMMR', 'mismatch repair', 'MSI-H', 'MSH6'], 'PMS2': ['dMMR', 'mismatch repair', 'MSI-H', 'PMS2'],
       'BRCA1': ['BRCA1', 'BRCA', 'BRCAm', 'HRR', 'homologous recombination'], 'BRCA2': ['BRCA2', 'BRCA', 'BRCAm', 'HRR', 'homologous recombination'],
       'KMT2A': ['KMT2A', 'MLL'], 'IL2RA': ['CD25'], 'TACSTD2': ['Trop-2', 'TROP2'], 'CD3E': ['CD3'], 'GUCY2C': ['GUCY2C'], 'SSTR2': ['somatostatin receptor'],
       'FOLH1': ['PSMA', 'prostate-specific membrane antigen'], 'HLA-A': ['HLA-A*02:01', 'HLA-A'], 'DPYD': ['DPD', 'DPYD', 'dihydropyrimidine dehydrogenase'],
       'UGT1A1': ['UGT1A1'], 'TPMT': ['TPMT'], 'NUDT15': ['NUDT15'], 'G6PD': ['G6PD'], 'CYP2D6': ['CYP2D6'], 'MKI67': ['Ki-67', 'Ki67', 'MKI67'], 'CD33': ['CD33'],
       'CD38': ['CD38'], 'CD19': ['CD19'], 'CD22': ['CD22'], 'CD52': ['CD52'], 'SLAMF7': ['SLAMF7'], 'CCR4': ['CCR4'], 'NECTIN4': ['Nectin-4'], 'F3': ['tissue factor'],
       'GPRC5D': ['GPRC5D'], 'DLL3': ['DLL3'], 'CEACAM5': ['CEACAM5'], 'MET': ['MET', 'c-Met'], 'PDGFRA': ['PDGFRA'], 'CSF1R': ['CSF1R', 'CSF-1R'],
       'ESR2': ['ESR2'], 'VHL': ['VHL', 'von Hippel-Lindau'], 'NRG1': ['NRG1'], 'IDH1': ['IDH1'], 'IDH2': ['IDH2'], 'FLT3': ['FLT3'], 'NPM1': ['NPM1'],
       'RET': ['RET'], 'ROS1': ['ROS1'], 'ALK': ['ALK'], 'EGFR': ['EGFR'], 'KRAS': ['KRAS', 'K-Ras', 'RAS'], 'NRAS': ['NRAS', 'RAS'], 'BRAF': ['BRAF'], 'PIK3CA': ['PIK3CA'],
       'AKT1': ['AKT1'], 'PTEN': ['PTEN'], 'ATM': ['ATM', 'HRR'], 'PALB2': ['PALB2', 'HRR'], 'CHEK2': ['CHEK2', 'HRR'], 'CDK12': ['CDK12', 'HRR'], 'NF1': ['NF1', 'neurofibromatosis'],
       'TP53': ['TP53', '17p'], 'JAK2': ['JAK2'], 'CALR': ['CALR'], 'MPL': ['MPL'], 'H3-3A': ['H3 K27M', 'H3K27M'], 'FCGR3A': ['FCGR3A']}
NONGENE = {'msi': ['MSI-H', 'microsatellite instability'], 'tmb': ['TMB-H', 'tumor mutational burden'], 'dmmr': ['dMMR', 'mismatch repair'], 'mismatch': ['dMMR', 'mismatch repair']}

def terms(row, genes):
    import re
    t = []
    for gid in row['gene_ids']:
        s = genes[gid]['symbol']; t += SYN.get(s, [s])
    if not t:
        blob = (row['biomarker'] + ' ' + row['criteria']).lower()
        for k, v in NONGENE.items():
            if k in blob: t += v
        if row['kind'] != 'approval_notification':
            b = row['biomarker']
            if b not in ('See indication', 'Group-labeled test'):
                parts = re.split(r'[(),]|\band\b|\bor\b', b)
                for x in parts:
                    x = x.strip()
                    if not x or len(x) < 2: continue
                    m = re.match(r'Chromosome (\d+)([pq]);(\d+)([pq])', x)
                    if m: t += [f't({m.group(1)};{m.group(3)})']; continue
                    m = re.match(r'Chromosome (\d+[pq])', x)
                    if m: t += [m.group(1), f'del({m.group(1)})']; continue
                    t.append(x)
                    if x in ('CD20 antigen', 'MS4A1'): t.append('CD20')
                    if x == 'CD25 antigen': t.append('CD25')
                    if x == 'PML-RARA': t += ['PML/RARα', 'PML/RAR-alpha', 't(15;17)', 'PML-RAR']
                    if x == 'Factor V Leiden': t.append('Factor V')
                    if x == 'Prothrombin': t.append('prothrombin')
                    if x == 'SSTR': t.append('somatostatin receptor')
                    if x == 'PSMA': t.append('PSMA')
    return list(dict.fromkeys(t))
