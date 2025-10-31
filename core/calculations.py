
def calcular_hse_media(hse_days: list[float]) -> float:
    
    if not hse_days:
        raise ValueError("Lista de HSE está vazia.")
    return sum(hse_days) / len(hse_days)


def calcular_geracao_mensal(demanda_kwh_mes: float, perdas_percentual: float) -> float:
    
    if perdas_percentual >= 100:
        raise ValueError("Perdas não podem ser 100% ou mais.")
    return demanda_kwh_mes / (1 - perdas_percentual / 100)


def calcular_numero_paineis(
    geracao_mensal_ajustada: float,
    hse_media: float,
    potencia_painel_kwp: float
) -> int:
    
    if hse_media <= 0 or potencia_painel_kwp <= 0:
        raise ValueError("HSE média e potência do painel devem ser positivas.")
    energia_mensal_painel = 30 * hse_media * potencia_painel_kwp
    return round(geracao_mensal_ajustada / energia_mensal_painel)

def calcular_sistema( lat, lon, demanda, potencia_painel, preco_painel, cobertura, tarifa, perdas):
    demanda_ajustada = demanda * cobertura
   
    hse_days = [5.0] * 12
   
    hse_media = calcular_hse_media(hse_days)

    geracao_ajustada = calcular_geracao_mensal(demanda_ajustada, perdas * 100)
    
    potencia_painel_kwp = potencia_painel / 1000

    num_paineis = calcular_numero_paineis(geracao_ajustada, hse_media, potencia_painel_kwp)

    media_geracao = num_paineis * 30 * hse_media * potencia_painel_kwp * (1 - perdas)

    investimento = num_paineis * preco_painel

    economia_anual = media_geracao * tarifa * 12
    payback = investimento / economia_anual if economia_anual > 0 else 0

    return num_paineis, media_geracao, investimento, payback