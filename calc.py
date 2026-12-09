# -*- coding: utf-8 -*-
"""Calcula verbas rescisorias (demissao sem justa causa) para um salario e meses de casa.
Reproduz a logica de internal/features/pseo/rescisao.go + tax_tables.go (2026).
Uso: python calc.py 3000 24  ->  total liquido aproximado
"""
import sys

INSS_TETO = 988.09
DESconto_SIMPLIFICADO = 607.20
REDUCAO_ISENCAO_ATE = 5000.00
REDUCAO_INTEGRAL_ATE = 7350.00
REDUCAO_TETO_FAIXA_ISENTA = 312.89
REDUCAO_COEF = 0.133145
REDUCAO_CONST = 978.62

INSS_FAIXAS = [(1621.00, 0.075), (2902.84, 0.09), (4354.27, 0.12), (8475.55, 0.14)]
IRRF_FAIXAS = [(2428.80, 0.0, 0.0), (2826.65, 0.075, 182.16), (3751.05, 0.15, 394.16),
               (4664.68, 0.225, 675.49), (float('inf'), 0.275, 908.73)]

def round2(v):
    return round(v + 1e-9, 2)

def calc_inss(salario):
    if salario <= 0:
        return 0.0
    total = 0.0
    anterior = 0.0
    for ate, aliq in INSS_FAIXAS:
        if salario <= anterior:
            break
        base = min(salario, ate)
        total += (base - anterior) * aliq
        anterior = ate
    if total > INSS_TETO:
        return INSS_TETO
    return total

def irrf_tabela(base):
    for ate, aliq, ded in IRRF_FAIXAS:
        if ate != float('inf') and base > ate:
            continue
        if aliq == 0:
            return 0.0
        return base * aliq - ded
    return 0.0

def reducao_irrf(rendimento):
    if rendimento <= REDUCAO_ISENCAO_ATE:
        return REDUCAO_TETO_FAIXA_ISENTA
    if rendimento <= REDUCAO_INTEGRAL_ATE:
        return max(0.0, REDUCAO_CONST - REDUCAO_COEF * rendimento)
    return 0.0

def calc_irrf(base, rendimento):
    if base <= 0:
        return 0.0
    imposto = irrf_tabela(base)
    if imposto <= 0:
        return 0.0
    reducao = min(imposto, reducao_irrf(rendimento))
    return max(0.0, imposto - reducao)

def irrf_base_mensal(salario, inss, deducoes=0.0):
    desconto = inss + deducoes
    if desconto < DESconto_SIMPLIFICADO:
        desconto = DESconto_SIMPLIFICADO
    base = salario - desconto
    if base < 0:
        return 0.0
    return base

def aviso_previo_dias(meses):
    if meses < 0:
        meses = 0
    dias = 30 + 3 * (meses // 12)
    if dias > 90:
        dias = 90
    return dias

def calc(salario, meses):
    dias_trab = 15
    meses_ano = min(meses, 12)
    saldo = round2(salario / 30.0 * dias_trab)
    decimo = round2(salario / 12.0 * meses_ano)
    ferias = round2(salario / 12.0 * meses_ano)
    terco = round2(ferias / 3.0)
    aviso_dias = aviso_previo_dias(meses)
    aviso = round2(salario * aviso_dias / 30.0)
    fgts_acum = round2(salario * 0.08 * meses)
    multa = round2(fgts_acum * 0.40)
    total_verbas = round2(saldo + decimo + ferias + terco + aviso + multa)
    # descontos
    inss_saldo = calc_inss(saldo)
    base_saldo = irrf_base_mensal(saldo, inss_saldo)
    irrf_saldo = calc_irrf(base_saldo, saldo)
    inss_decimo = calc_inss(decimo)
    base_decimo = irrf_base_mensal(decimo, inss_decimo)
    irrf_decimo = calc_irrf(base_decimo, decimo)
    inss = round2(inss_saldo + inss_decimo)
    irrf = round2(irrf_saldo + irrf_decimo)
    descontos = round2(inss + irrf)
    liquido = round2(total_verbas - descontos)
    return {
        "salario": salario, "meses": meses, "aviso_dias": aviso_dias,
        "saldo": saldo, "decimo": decimo, "ferias": ferias, "terco": terco,
        "aviso": aviso, "fgts_acum": fgts_acum, "multa": multa,
        "total_verbas": total_verbas, "inss": inss, "irrf": irrf,
        "descontos": descontos, "liquido": liquido,
    }

if __name__ == "__main__":
    sal = float(sys.argv[1]) if len(sys.argv) > 1 else 3000
    mes = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    r = calc(sal, mes)
    print(f"Salario R$ {r['salario']:,.2f} | {r['meses']} meses de casa")
    print(f"Saldo de salario: R$ {r['saldo']:,.2f}")
    print(f"13o proporcional: R$ {r['decimo']:,.2f}")
    print(f"Ferias proporcionais: R$ {r['ferias']:,.2f}")
    print(f"1/3 ferias: R$ {r['terco']:,.2f}")
    print(f"Aviso previo ({r['aviso_dias']} dias): R$ {r['aviso']:,.2f}")
    print(f"Multa FGTS 40%: R$ {r['multa']:,.2f}")
    print(f"Total bruto: R$ {r['total_verbas']:,.2f}")
    print(f"INSS: R$ {r['inss']:,.2f} | IRRF: R$ {r['irrf']:,.2f}")
    print(f"Total liquido: R$ {r['liquido']:,.2f}")
