#!/bin/bash
#
# OutShell - Script de execução
# Inicia o projeto e limpa processos ao parar
#

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

cleanup() {
    echo -e "\n[*] Encerrando OutShell..."
    pkill -9 -f "python.*outshell.py" 2>/dev/null
    pkill -9 -f "python.*web_server" 2>/dev/null
    pkill -9 -f "ttyd-nerd" 2>/dev/null
    pkill -9 -f "ngrok http 8080" 2>/dev/null
    echo "[*] Processos encerrados."
    exit 0
}

trap cleanup SIGINT SIGTERM

# Limpar processos anteriores antes de iniciar
echo "[*] Limpando processos anteriores..."
pkill -9 -f "python.*outshell.py" 2>/dev/null
pkill -9 -f "python.*web_server" 2>/dev/null
pkill -9 -f "ttyd-nerd" 2>/dev/null
pkill -9 -f "ngrok http 8080" 2>/dev/null
sleep 2

# Ativar venv se existir
if [ -d "venv" ]; then
    source venv/bin/activate
fi

echo "[*] Iniciando OutShell..."
python outshell.py

cleanup
