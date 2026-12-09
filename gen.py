# -*- coding: utf-8 -*-
import csv, sys
sys.path.insert(0, '.')
from calc import calc

salarios = [2000, 2500, 3000, 3500, 4000, 4500, 5000, 6000, 7000, 8000, 10000, 12000]
meses_list = [12, 24, 36, 60]

rows = []
for s in salarios:
    for m in meses_list:
        r = calc(s, m)
        rows.append(r)

# CSV
with open('dados/rescisao-2026.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['salario_bruto','meses_casa','aviso_previo_dias','saldo_salario','decimo_terceiro','ferias_proporcionais','terco_ferias','aviso_previo','multa_fgts_40','total_bruto','inss','irrf','total_liquido'])
    for r in rows:
        w.writerow([r['salario'], r['meses'], r['aviso_dias'], f"{r['saldo']:.2f}", f"{r['decimo']:.2f}", f"{r['ferias']:.2f}", f"{r['terco']:.2f}", f"{r['aviso']:.2f}", f"{r['multa']:.2f}", f"{r['total_verbas']:.2f}", f"{r['inss']:.2f}", f"{r['irrf']:.2f}", f"{r['liquido']:.2f}"])
print("CSV rows:", len(rows))
