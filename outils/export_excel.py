"""Exporte les données intégrées à index.html (constante DATA) dans un classeur Excel.

Usage : python3 outils/export_excel.py [index.html] [telechargement/donnees-carte-sectorisation-14e.xlsx]
"""
import json, sys, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

src = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
out = sys.argv[2] if len(sys.argv) > 2 else 'telechargement/donnees-carte-sectorisation-14e.xlsx'
s = open(src, encoding='utf-8').read()
i = s.index('const DATA=') + 11; j = s.index('\n', i)
D = json.loads(s[i:j].rstrip().rstrip(';'))

F = Font(name='Arial', size=10); FB = Font(name='Arial', size=10, bold=True, color='FFFFFF')
FILL = PatternFill('solid', fgColor='1F5F7A'); FT = Font(name='Arial', size=14, bold=True)
wb = Workbook(); wb.remove(wb.active)
NIV = {'mat': 'Maternelle', 'elem': 'Élémentaire'}

def sheet(name, head, rows, note=None, widths=None):
    ws = wb.create_sheet(name)
    r0 = 1
    if note:
        ws.cell(1, 1, note).font = Font(name='Arial', size=10, italic=True); r0 = 3
    for c, h in enumerate(head, 1):
        x = ws.cell(r0, c, h); x.font = FB; x.fill = FILL; x.alignment = Alignment(wrap_text=True, vertical='top')
    for r, row in enumerate(rows, r0 + 1):
        for c, v in enumerate(row, 1):
            x = ws.cell(r, c, v); x.font = F
            if isinstance(v, float): x.number_format = '#,##0.0' if abs(v) < 1000 else '#,##0'
            elif isinstance(v, int) and not (1900 < v < 2100 and 'nnée' in str(head[c-1]) + 'Rentrée'): x.number_format = '#,##0'
    ws.freeze_panes = ws.cell(r0 + 1, 2)
    ws.auto_filter.ref = f'A{r0}:{get_column_letter(len(head))}{r0 + len(rows)}'
    for c, h in enumerate(head, 1):
        w = (widths or {}).get(c) or min(45, max(10, len(str(h)) + 2, *[len(str(row[c-1])) + 2 for row in rows[:300] if c-1 < len(row) and row[c-1] is not None] or [0]))
        ws.column_dimensions[get_column_letter(c)].width = w
    ws.row_dimensions[r0].height = 30
    return ws

# Lisez-moi
ws = wb.create_sheet('Lisez-moi')
ws['A1'] = 'Données de la carte de sectorisation du 14e'; ws['A1'].font = FT
lines = [
    f'Extrait le {datetime.date.today().strftime("%d/%m/%Y")} des données intégrées au site https://ecoles-75014.github.io/carte-sectorisation/ (Collectif écoles du 14ème en lutte, document non officiel).',
    'Licence : données dérivées sous Open Database License (ODbL) ; sources publiques sous Licence Ouverte 2.0 (INSEE, IGN, DEPP, Ville de Paris, Apur). Le détail des sources et de la méthode est dans l\'onglet « Méthode et sources » du site.',
    'Les chiffres « mairie » sont ceux des présentations GT1 A et B (novembre 2026) ; les chiffres « estimés » sont une reconstitution indépendante, à prendre comme ordre de grandeur.',
    '', 'Onglets :',
    'Écoles mat. / Écoles élém. : une ligne par école publique du 14e (capacités, effectifs, projections mairie, classes, IPS, captation du public : élèves de l\'école rapportés aux enfants de son secteur, par tranche de 10 %, plafonnée à 100 %, et nombre estimé d\'enfants du secteur, arrondi à la dizaine).',
    'Îlots mat. / Îlots élém. : une ligne par îlot (pâté de maisons ou partie), avec son école actuelle, son école 2027 (projet mairie reconstitué) et les élèves estimés.',
    'Flux : élèves déplacés d\'une école à l\'autre, chiffre annoncé par la mairie et chiffre estimé.',
    'Calage : rapport entre enfants INSEE 2019 et effectifs 2026, par école.',
    'Sites et cours : sites scolaires et surfaces non bâties (Apur).',
    'Carroyage 200 m : carreaux INSEE Filosofi 2019 couvrant le 14e.',
    'IPS écoles 14e : indice de position sociale (DEPP) des écoles publiques et privées sous contrat du 14e, rentrées 2022 à 2024.',
    'Arr. rentrées, Arr. recensements, Arr. investissements, Arr. IPS : données de l\'onglet « Paris par arrondissement » (ligne Paris puis un arrondissement par ligne).',
    'Budget 1er degré : dépenses de la Ville pour le premier degré et dépenses totales, euros constants 2025.',
]
for k, t in enumerate(lines, 3):
    ws.cell(k, 1, t).font = Font(name='Arial', size=10, bold=(t == 'Onglets :'))
ws.column_dimensions['A'].width = 160

# Écoles
hist = D['extra']['hist']; ips = D['ips']; IY = [f'{y}-{y+1}' for y in ips['y']]
import math
def capt(lv, n):
    # même calcul que capOf/capFmt du site : tranche de 10 %, plafonnée à 100 %
    r = D['capt']['sch'].get(f'{lv}|{n}')
    if not r: return None
    k = max(1, min(10, math.ceil(round(100 * r['n'] / (r['e'] * D['capt']['f'][lv])) / 10)))
    return f'{(k-1)*10+1}-{k*10} %'
def enf(lv, n):
    # même calcul que capEnf du site : enfants du secteur actuel × correction des naissances, arrondi à la dizaine
    r = D['capt']['sch'].get(f'{lv}|{n}')
    return round(r['e'] * D['capt']['f'][lv] / 10) * 10 if r else None
for lv, nm in (('mat', 'Écoles mat.'), ('elem', 'Écoles élém.')):
    rows = []
    for n, v in sorted(D[lv]['schools'].items()):
        H = hist.get(f'{lv}|{n}', {}); r = ips['sch'].get(n)
        iv = (r['v'] if r and (lv == 'elem' or r.get('p')) else [None] * len(IY))
        rows.append([n, NIV[lv], v.get('r26'), v.get('proj'), v.get('nv'), v.get('solde'), v.get('r27m'), v.get('clmax'), v.get('eqcl'), v.get('cap'),
                     H.get('c2025'), H.get('hmax'), H.get('hyear'), 'oui' if H.get('poly') else 'non', 'oui' if v.get('ferme') else 'non',
                     (r['u'] if r and (lv == 'elem' or r.get('p')) else None), *iv, capt(lv, n), enf(lv, n),
                     v['pt'][1] if v.get('pt') else None, v['pt'][0] if v.get('pt') else None])
    sheet(nm, ['École', 'Niveau', 'Effectif 2026 (mairie)', 'Projection mairie', 'Nouveau secteur (mairie)', 'Solde (mairie)', 'Effectif 2027 mairie', 'Classes max (mairie)', 'Classes équivalentes', 'Capacité (mairie)',
               'Classes 2025 (DEPP)', 'Max classes 2009-2025 (DEPP)', 'Année du max', 'Polyvalente', 'Fermée par le projet', 'UAI', *[f'IPS {y}' for y in IY], 'Captation du public (tranche)', 'Enfants du secteur estimés (arrondi à 10)', 'Latitude', 'Longitude'], rows)

# Îlots
for lv, nm in (('mat', 'Îlots mat.'), ('elem', 'Îlots élém.')):
    rows = [[p['atom'], p['s26'], p['s27'], 'oui' if p['s26'] != p['s27'] else 'non', p['est'], p['insee'], p['logements']]
            for p in (a['properties'] for a in D[lv]['atoms']['features'])]
    sheet(nm, ['Îlot', 'École actuelle (2026-2027)', 'École 2027 (mairie, reconstitué)', 'Change d\'école', 'Élèves estimés', 'Enfants INSEE 2019', 'Logements (BD TOPO)'], rows)

sheet('Flux', ['Secteur (groupe)', 'Niveau', 'De', 'Vers', 'Annoncé (mairie)', 'Estimé (reconstitution)'],
      [[f['grp'], NIV[f['lv']], f['de'], f['vers'], f.get('annonce'), f.get('estim')] for f in D['flows']])
sheet('Calage', ['Niveau', 'École', 'Enfants INSEE 2019', 'Effectif 2026', 'Ratio', 'Logements'],
      [[NIV.get(c['niveau'], c['niveau']), c['ecole'], c['enfants_insee2019'], c['effectif_R26'], c['ratio'], c['logements']] for c in D['calib']])
sheet('Sites et cours', ['Site', 'Écoles', 'Surface du site (m²)', 'Non bâti (m²)', 'Non bâti avec dalles et cours couvertes (m²)', 'Note'],
      [[x['id'], ' ; '.join(x['noms']), x.get('site'), x.get('non_bati'), x.get('avec_dalle'), x.get('note')] for x in D['extra']['sites']])
G = [c['properties'] for c in D['grid200m']['features']]
sheet('Carroyage 200 m', ['Carreau', 'Part dans le 14e', 'Individus', 'Ménages', 'Logements sociaux', 'Enfants 3-5 ans (INSEE)', 'Élèves maternelle estimés', 'Enfants 6-10 ans (INSEE)', 'Élèves élémentaire estimés',
      'Somme des niveaux de vie (€)', 'Ménages pauvres', 'Familles monoparentales', 'Ménages propriétaires', 'Valeurs approchées (secret statistique)', 'Secteur mat. actuel', 'Secteur mat. 2027', 'Secteur élém. actuel', 'Secteur élém. 2027'],
      [[g['id'], g.get('part_14e'), g.get('ind'), g.get('men'), g.get('log_soc'), g.get('mat_insee'), g.get('mat_est'), g.get('elem_insee'), g.get('elem_est'), g.get('ind_snv'), g.get('men_pauv'), g.get('men_fmp'), g.get('men_prop'),
        'oui' if g.get('i_est_200') else 'non', g.get('mat_R26') or None, g.get('mat_R27') or None, g.get('elem_R26') or None, g.get('elem_R27') or None] for g in G],
      note='INSEE, Filosofi 2019, carreaux de 200 m. Les carreaux qui débordent du 14e comptent aussi la population voisine.')
rows = [[n, 'Public', r['u'], *r['v']] for n, r in sorted(ips['sch'].items())] + [[x['n'], 'Privé sous contrat', x['u'], *x['v']] for x in ips['priv']]
rows += [['Paris, public (DEPP)', '', '', *ips['ref']['pub']], ['Paris, privé sous contrat (DEPP)', '', '', *ips['ref']['priv']], ['Paris, ensemble (DEPP)', '', '', *ips['ref']['all']], ['France, ensemble (DEPP)', '', '', *ips['ref']['nat']]]
sheet('IPS écoles 14e', ['École', 'Secteur', 'UAI', *[f'IPS {y}' for y in IY]], rows,
      note='DEPP, « Indices de position sociale dans les écoles (à partir de 2022) ». Les maternelles n\'ont pas d\'IPS ; OUEST (69) et OUEST (71) sont une même école primaire.')

# Paris par arrondissement
P = D['paris']; A = P['arr']
nom = lambda n: 'Paris' if n == 0 else ('1er' if n == 1 else f'{n}e')
def wide(name, keys, years, note=None):
    head = ['Arrondissement', 'Indicateur', *[str(y) for y in years]]
    rows = [[nom(a['n']), lab, *a[k]] for k, lab in keys for a in A]
    sheet(name, head, rows, note=note)
wide('Arr. rentrées', [('pub', 'Élèves du public'), ('priv', 'Élèves du privé sous contrat'), ('ecp', 'Écoles publiques'), ('ecv', 'Écoles privées sous contrat'), ('cl', 'Classes des écoles publiques'), ('cm', 'Maximum de classes 2009-2025 (mêmes écoles)'), ('nai', 'Naissances domiciliées (année civile)')], P['years'],
     note='DEPP, effectifs par école (rentrées) ; INSEE, état civil (naissances).')
wide('Arr. recensements', [('ce', 'Enfants de 2 à 10 ans'), ('pc', 'Population')], P['ry'], note='INSEE, recensements de la population.')
wide('Arr. investissements', [('ie', 'Investissements localisés dans les écoles (€ constants 2025)'), ('it', 'Total des investissements localisés (€ constants 2025)')], P['ilYears'],
     note='Ville de Paris, comptes administratifs, annexes « investissement localisé ». Paris Centre (1er-4e) est publié d\'un seul tenant depuis 2020.')
wide('Arr. IPS', [('ipP', 'IPS des écoles publiques'), ('ipV', 'IPS des écoles privées sous contrat'), ('ipT', 'IPS de toutes les écoles'), ('ipE', 'Écart-type de l\'IPS entre écoles publiques (Paris : moyenne des arrondissements)')], [f'{y}-{y+1}' for y in P['ipY']],
     note='DEPP. Moyenne des écoles pondérée par leurs élèves d\'élémentaire (calcul du collectif ; la DEPP publie 119,9 pour le public parisien en 2024-2025). Écart-type : dispersion des IPS des écoles publiques de l\'arrondissement, chaque école comptant pour une ; entre toutes les écoles publiques de Paris : ' + ' ; '.join(f'{v:.1f}'.replace('.', ',') + f' en {y}-{y+1}' for y, v in zip(P['ipY'], P['ipEParis'])) + '.')
sheet('Budget 1er degré', ['Année', 'Premier degré, fonctionnement (€)', 'Premier degré, investissement (€)', 'Ville et Département, fonctionnement (€)', 'Ville et Département, investissement (€)'],
      [[b['y'], b['eF'], b['eI'], b['tF'], b['tI']] for b in D['budget']], note='Ville de Paris, comptes administratifs, euros constants 2025 (déflatés par l\'indice des prix INSEE).')
wb.save(out); print(out, len(wb.sheetnames), 'onglets')
