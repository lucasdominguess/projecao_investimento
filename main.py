import pandas as pd
import dotenv 
import os
from telegrambot import TelegramBot
from log_config import setup_logging

# Carregar variáveis de ambiente do arquivo .env
try:
    env = dotenv.load_dotenv()
    bot = TelegramBot()
    log = setup_logging("projecao_investimento")
    os.makedirs("relatorios", exist_ok=True)
except Exception as e:
    print(f"Erro : {e}")
    exit(1)
log.info('Iniciando')
# Dados iniciais
data = {
    'Valor_ação': float(os.environ['VALOR_ACAO']),
    'Dividendo_mensal_por_ação': float(os.environ['DIVIDENDO_MENSAL_POR_ACAO']),
    'Aporte_mensal': float(os.environ['APORTE_MENSAL']),
    'Meses': int(os.environ['MESES']),
    'Ativo': os.environ['ATIVO']
}

name_spreadsheet = f"proj_{data['Ativo']}_{data['Aporte_mensal']}_{data['Meses']}.xlsx"

# Inicializando variáveis
acoes = 0
saldo_acoes = []
aportes = data['Aporte_mensal']
resto_aporte = 0
dividendos_acumulados = 0
valor_investido = 0

for mes in range(1, data['Meses'] + 1):
    valor_disponivel = aportes + resto_aporte

    # Dividendos recebidos
    div_min = acoes * data['Dividendo_mensal_por_ação']
    valor_disponivel += div_min
    dividendos_acumulados += div_min
    valor_investido += aportes

    # Compra de ações com valor disponível (apenas inteiras)
    acoes_compradas = int(valor_disponivel // data['Valor_ação'])
    acoes += acoes_compradas

    # Calcula o resto do aporte para o próximo mês
    resto_aporte = valor_disponivel - (acoes_compradas * data['Valor_ação'])

    # Salvar dados
    saldo_acoes.append({
        'Mês': mes,
        'Ações totais': round(acoes, 4),
        'Valor total aproximado': round(acoes * data['Valor_ação'], 2),
        'Dividendos recebidos no mês (R$)': round(div_min, 2),
        'Dividendos acumulados (R$)': round(dividendos_acumulados, 2),
        'Valor investido (R$)': round(valor_investido, 2),
        'Resto aporte (R$)': round(resto_aporte, 2),
    })

# Criando DataFrame
resultado = pd.DataFrame(saldo_acoes)
# criar uma planilha Excel
resultado.to_excel(f"relatorios/{name_spreadsheet}", index=False)
log.info(f"Planilha {name_spreadsheet} criada com sucesso.")
bot.send_message(f"Planilha {name_spreadsheet} criada com sucesso.")
log.info("Finalizando")

print(resultado)