"""
Ponto de entrada principal.
Executa toda a rotina de monitoramento:
  1. Coleta anúncios da Meta Ads Library
  2. Salva relatorio.txt
  3. Envia resumo pelo WhatsApp
"""

import sys
import traceback
from monitor_ads import gerar_relatorio, salvar_relatorio
from enviar_whatsapp import enviar_relatorio

CAMINHO_RELATORIO = "relatorio.txt"


def main() -> int:
    print("=" * 60)
    print("MONITOR DE ADS CONCORRENTES — iniciando...")
    print("=" * 60)

    # 1. Coleta e gera o relatório
    print("\n[1/3] Coletando anúncios da Meta Ads Library...")
    try:
        relatorio_completo, resumo_whatsapp = gerar_relatorio()
    except ValueError as e:
        print(f"\nERRO de configuração: {e}")
        print("Verifique o arquivo .env e tente novamente.")
        return 1
    except Exception as e:
        print(f"\nERRO ao gerar relatório: {e}")
        traceback.print_exc()
        return 1

    # 2. Salva em relatorio.txt
    print(f"\n[2/3] Salvando relatório em '{CAMINHO_RELATORIO}'...")
    try:
        salvar_relatorio(relatorio_completo, CAMINHO_RELATORIO)
    except OSError as e:
        print(f"\nERRO ao salvar arquivo: {e}")
        return 1

    # 3. Envia pelo WhatsApp
    print("\n[3/3] Enviando resumo pelo WhatsApp...")
    try:
        enviar_relatorio(resumo_whatsapp)
    except ImportError as e:
        print(f"\nERRO: {e}")
        print("Instale as dependências: pip install -r requirements.txt")
        return 1
    except ValueError as e:
        print(f"\nERRO de configuração: {e}")
        return 1
    except Exception as e:
        print(f"\nERRO ao enviar WhatsApp: {e}")
        traceback.print_exc()
        print("\nO relatório foi salvo em relatorio.txt mesmo assim.")
        return 1

    print("\n" + "=" * 60)
    print("Rotina concluída com sucesso.")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())
