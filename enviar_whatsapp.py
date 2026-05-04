"""
Envia o relatório para o número de WhatsApp configurado.

Método principal : pywhatkit → abre WhatsApp Web no navegador e envia a mensagem.
Método alternativo: CallMeBot → API gratuita via HTTP (não precisa de browser).

Configure WHATSAPP_METODO=callmebot no .env para usar a API sem browser.
"""

import os
import time
import urllib.parse
import requests
from dotenv import load_dotenv

load_dotenv()

WHATSAPP_NUMERO = os.getenv("WHATSAPP_NUMERO", "")          # Ex: +5511999999999
CALLMEBOT_APIKEY = os.getenv("CALLMEBOT_APIKEY", "")        # Apenas para método callmebot
WHATSAPP_METODO = os.getenv("WHATSAPP_METODO", "pywhatkit") # "pywhatkit" ou "callmebot"
WHATSAPP_ESPERA_SEGUNDOS = int(os.getenv("WHATSAPP_ESPERA_SEGUNDOS", "20"))

MAX_CHARS_WHATSAPP = 4000   # Limite seguro por mensagem


def _validar_numero(numero: str) -> str:
    numero = numero.strip().replace(" ", "").replace("-", "")
    if not numero.startswith("+"):
        raise ValueError(
            f"Número de WhatsApp inválido: '{numero}'. "
            "Use o formato internacional, ex: +5511999999999"
        )
    return numero


def _dividir_mensagem(mensagem: str, limite: int = MAX_CHARS_WHATSAPP) -> list[str]:
    if len(mensagem) <= limite:
        return [mensagem]

    partes = []
    while mensagem:
        if len(mensagem) <= limite:
            partes.append(mensagem)
            break
        # Tenta cortar em quebra de linha
        corte = mensagem.rfind("\n", 0, limite)
        if corte == -1:
            corte = limite
        partes.append(mensagem[:corte].strip())
        mensagem = mensagem[corte:].strip()

    return partes


def enviar_via_pywhatkit(numero: str, mensagem: str) -> None:
    try:
        import pywhatkit as pwk
    except ImportError:
        raise ImportError(
            "Pacote 'pywhatkit' não instalado. Execute: pip install pywhatkit"
        )

    numero = _validar_numero(numero)
    partes = _dividir_mensagem(mensagem)

    for i, parte in enumerate(partes, 1):
        print(f"Enviando parte {i}/{len(partes)} via WhatsApp Web...")
        pwk.sendwhatmsg_instantly(
            phone_no=numero,
            message=parte,
            wait_time=WHATSAPP_ESPERA_SEGUNDOS,
            tab_close=True,
            close_time=3,
        )
        if len(partes) > 1:
            time.sleep(5)

    print(f"Mensagem enviada para {numero} via WhatsApp Web.")


def enviar_via_callmebot(numero: str, mensagem: str) -> None:
    """
    CallMeBot é uma API gratuita que envia mensagens WhatsApp.
    Registro: https://www.callmebot.com/blog/free-api-whatsapp-messages/
    Após registrar seu número, você receberá a APIKEY pelo próprio WhatsApp.
    """
    if not CALLMEBOT_APIKEY:
        raise ValueError(
            "CALLMEBOT_APIKEY não configurado no .env. "
            "Registre seu número em: https://www.callmebot.com/blog/free-api-whatsapp-messages/"
        )

    numero = _validar_numero(numero)
    partes = _dividir_mensagem(mensagem)
    url = "https://api.callmebot.com/whatsapp.php"

    for i, parte in enumerate(partes, 1):
        print(f"Enviando parte {i}/{len(partes)} via CallMeBot...")
        params = {
            "phone": numero,
            "text": parte,
            "apikey": CALLMEBOT_APIKEY,
        }
        resposta = requests.get(url, params=params, timeout=30)
        if resposta.status_code != 200:
            raise RuntimeError(
                f"CallMeBot retornou status {resposta.status_code}: {resposta.text}"
            )
        print(f"  Parte {i} enviada. Resposta: {resposta.text.strip()[:100]}")
        if len(partes) > 1:
            time.sleep(3)

    print(f"Mensagem enviada para {numero} via CallMeBot.")


def enviar_relatorio(mensagem: str, numero: str | None = None) -> None:
    numero_destino = numero or WHATSAPP_NUMERO
    if not numero_destino:
        raise ValueError(
            "Número de WhatsApp não configurado. "
            "Defina WHATSAPP_NUMERO no arquivo .env"
        )

    metodo = WHATSAPP_METODO.lower().strip()
    print(f"Método de envio: {metodo}")

    if metodo == "callmebot":
        enviar_via_callmebot(numero_destino, mensagem)
    else:
        enviar_via_pywhatkit(numero_destino, mensagem)


if __name__ == "__main__":
    # Teste rápido com mensagem de exemplo
    mensagem_teste = "Teste do Monitor de ADS — relatório será enviado toda segunda-feira."
    enviar_relatorio(mensagem_teste)
