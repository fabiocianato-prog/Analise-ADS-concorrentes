# Monitor de ADS Concorrentes — Meta Ads Library

Rotina semanal que coleta os anúncios ativos dos concorrentes na Meta Ads Library,
gera um relatório em português e envia o resumo por WhatsApp toda segunda-feira.

---

## Estrutura dos arquivos

```
monitor_ads.py       → Coleta dados da Meta Ads Library e gera o relatório
enviar_whatsapp.py   → Envia o resumo pelo WhatsApp (Web ou CallMeBot)
main.py              → Orquestrador: executa tudo em sequência
requirements.txt     → Dependências Python
.env.example         → Template de configuração (copie para .env)
setup_cron.sh        → Configura cron job no Linux/macOS
.github/workflows/   → Workflow do GitHub Actions (alternativa ao cron local)
relatorio.txt        → Relatório gerado (criado automaticamente)
```

---

## Configuração inicial

### 1. Instalar dependências

```bash
pip install -r requirements.txt
```

### 2. Criar o arquivo .env

```bash
cp .env.example .env
```

Edite o `.env` e preencha:

| Variável | Descrição |
|---|---|
| `META_ACCESS_TOKEN` | Token da Meta Graph API (ver abaixo) |
| `WHATSAPP_NUMERO` | Seu número com DDI, ex: `+5511999999999` |
| `WHATSAPP_METODO` | `pywhatkit` (padrão) ou `callmebot` |
| `CALLMEBOT_APIKEY` | Apenas se usar o método `callmebot` |

### 3. Obter o META_ACCESS_TOKEN

1. Acesse [developers.facebook.com](https://developers.facebook.com) e crie um App do tipo **Business**
2. Vá em **Ferramentas > Explorador da API do Graph**
3. Gere um **User Access Token** com a permissão `ads_read`
4. Cole o token no `.env`

> Para uso contínuo, gere um token de longa duração (válido por 60 dias).
> Renovação manual: repita o passo 3 quando o token expirar.

---

## Execução manual

```bash
python main.py
```

Isso irá:
1. Buscar os anúncios ativos dos últimos 7 dias para os 11 concorrentes configurados
2. Salvar o relatório completo em `relatorio.txt`
3. Abrir o WhatsApp Web e enviar o resumo para o número configurado

---

## Agendamento automático (toda segunda-feira)

### Opção A — Cron job local (Linux / macOS)

Requer que o computador esteja ligado às 09:00 nas segundas.

```bash
bash setup_cron.sh
```

O log fica em `cron.log` na pasta do projeto.

### Opção B — GitHub Actions (servidor, 24/7)

O workflow `.github/workflows/monitor-segunda.yml` já está configurado
para rodar toda segunda-feira às 09:00 (horário de Brasília).

**Configurar os Secrets no GitHub:**

1. No repositório: **Settings > Secrets and variables > Actions**
2. Adicione o secret `META_ACCESS_TOKEN` com o valor do seu token

O relatório gerado fica disponível em **Actions > [execução] > Artifacts**.

Para envio pelo WhatsApp via GitHub Actions, use o método **CallMeBot**
(sem browser) e descomente o bloco no arquivo do workflow.
Adicione também os secrets `WHATSAPP_NUMERO` e `CALLMEBOT_APIKEY`.

---

## Métodos de envio pelo WhatsApp

### pywhatkit (padrão — WhatsApp Web)

- Abre o Chrome/Firefox com o WhatsApp Web
- Você precisa estar logado no WhatsApp Web no navegador padrão
- Funciona somente no computador (com interface gráfica)

### CallMeBot (alternativa sem browser)

API gratuita — funciona em servidor, cron headless ou GitHub Actions.

1. Salve o número **+34 644 60 46 47** na agenda do seu celular como "CallMeBot"
2. Envie a mensagem `I allow callmebot to send me messages` para esse número pelo WhatsApp
3. Você receberá uma mensagem com sua `APIKEY`
4. Coloque no `.env`: `WHATSAPP_METODO=callmebot` e `CALLMEBOT_APIKEY=sua_apikey`

---

## Concorrentes monitorados

| ID da Página |
|---|
| 799335903256792 |
| 397960920064105 |
| 100069231527179 |
| 61585838494527  |
| 204956190126815 |
| 100083641268889 |
| 279526965441489 |
| 106606495794600 |
| 194658554755609 |
| 61566534453653  |
| 100093574322734 |

Para adicionar ou remover concorrentes, edite a lista `CONCORRENTES` em `monitor_ads.py`.

---

## Exemplo de relatório gerado

```
============================================================
RELATÓRIO DE ANÚNCIOS - META ADS LIBRARY
Gerado em: 05/05/2025 09:03
Período: últimos 7 dias  |  Status: ATIVOS
============================================================

────────────────────────────────────────────────────────────
CONCORRENTE: Nome da Página
ID da página: 799335903256792
Anúncios ativos (últimos 7 dias): 3

  [1] ID do anúncio: 123456789
      Data de início : 02/05/2025
      Plataformas    : Facebook, Instagram
      Alcance est.   : 10.000 – 50.000
      Título         : Oferta especial de maio
      Copy           : Aproveite nossos preços exclusivos...
```
