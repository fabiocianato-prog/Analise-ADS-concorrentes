#!/usr/bin/env bash
# Configura o cron job para rodar o monitor toda segunda-feira às 09:00.
# Execute uma única vez: bash setup_cron.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="$(command -v python3 || command -v python)"
CRON_LOG="$SCRIPT_DIR/cron.log"
CRON_JOB="0 9 * * 1 cd \"$SCRIPT_DIR\" && $PYTHON main.py >> \"$CRON_LOG\" 2>&1"

# Verifica se já existe
if crontab -l 2>/dev/null | grep -qF "main.py"; then
    echo "Cron job já configurado. Nenhuma alteração feita."
    crontab -l | grep "main.py"
    exit 0
fi

# Adiciona ao crontab
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

echo ""
echo "Cron job criado com sucesso!"
echo ""
echo "Agenda: toda segunda-feira às 09:00"
echo "Log:    $CRON_LOG"
echo "Pasta:  $SCRIPT_DIR"
echo ""
echo "Para verificar: crontab -l"
echo "Para remover:   crontab -e  (e apague a linha com main.py)"
