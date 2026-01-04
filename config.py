"""
Configurações do OutShell
"""
import os
import json
from pathlib import Path
from getpass import getpass

# Diretório base
BASE_DIR = Path(__file__).parent
CONFIG_FILE = BASE_DIR / ".outshell_config.json"


def load_or_create_config():
    """Carrega configurações do arquivo ou pede ao usuário na primeira execução."""

    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass

    # Primeira execução - pedir informações ao usuário
    print("\n" + "=" * 50)
    print("  OutShell - Configuração Inicial")
    print("=" * 50)
    print("\nBem-vindo! Configure suas credenciais de email.")
    print("(As informações serão salvas localmente)")
    print("(Pressione Ctrl+C para cancelar)\n")

    config = {}

    try:
        # Email do remetente
        config["sender_email"] = input("Email do remetente (Gmail): ").strip()

        # Senha de app
        print("\nPara usar Gmail, você precisa de uma 'Senha de App':")
        print("  1. Acesse https://myaccount.google.com/security")
        print("  2. Ative verificação em duas etapas")
        print("  3. Vá em 'Senhas de app' e crie uma nova")
        config["sender_password"] = getpass("Senha de App (16 caracteres): ").strip()

        # Email destinatário
        config["recipient_email"] = input("\nEmail do destinatário: ").strip()

        # Username do terminal
        default_user = "admin"
        username = input(f"\nUsuário do terminal [{default_user}]: ").strip()
        config["username"] = username if username else default_user

        # Shell
        default_shell = "/bin/bash"
        shell = input(f"Shell [{default_shell}]: ").strip()
        config["shell"] = shell if shell else default_shell

        # Ngrok authtoken
        print("\nConfigure o ngrok (deixe vazio se já configurou via 'ngrok config'):")
        config["ngrok_authtoken"] = input("Ngrok Authtoken (opcional): ").strip()

    except (KeyboardInterrupt, EOFError):
        print("\n\n[!] Configuração cancelada pelo usuário.")
        print("[*] Execute novamente para configurar.")
        raise SystemExit(0)

    # Salvar configurações
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(config, f, indent=2)
        # Proteger arquivo com permissões restritas
        os.chmod(CONFIG_FILE, 0o600)
        print(f"\n[+] Configurações salvas em {CONFIG_FILE}")
    except IOError as e:
        print(f"\n[!] Aviso: Não foi possível salvar configurações: {e}")

    print("=" * 50 + "\n")

    return config


def get_config():
    """Retorna as configurações, priorizando variáveis de ambiente."""
    saved = load_or_create_config()

    return {
        "email": {
            "smtp_server": "smtp.gmail.com",
            "smtp_port": 587,
            "sender_email": os.environ.get("OUTSHELL_EMAIL", saved.get("sender_email", "")),
            "sender_password": os.environ.get("OUTSHELL_EMAIL_PASSWORD", saved.get("sender_password", "")),
            "recipient_email": os.environ.get("OUTSHELL_RECIPIENT", saved.get("recipient_email", "")),
        },
        "terminal": {
            "shell": os.environ.get("OUTSHELL_SHELL", saved.get("shell", "/bin/bash")),
            "username": os.environ.get("OUTSHELL_USERNAME", saved.get("username", "admin")),
            "ttyd_port": 7681,
            "ttyd_path": str(BASE_DIR / "ttyd-nerd"),
        },
        "renewal": {
            "interval_hours": 5,
            "password_length": 12,
        },
        "ngrok": {
            "authtoken": os.environ.get("NGROK_AUTHTOKEN", saved.get("ngrok_authtoken", "")),
            "region": "sa",
        }
    }


# Carregar configurações
_config = None

def _ensure_config():
    global _config
    if _config is None:
        _config = get_config()
    return _config


# Manter compatibilidade com imports existentes
@property
def EMAIL_CONFIG():
    return _ensure_config()["email"]

@property
def TERMINAL_CONFIG():
    return _ensure_config()["terminal"]

@property
def RENEWAL_CONFIG():
    return _ensure_config()["renewal"]

@property
def NGROK_CONFIG():
    return _ensure_config()["ngrok"]


# Para imports diretos, usar funções
def get_email_config():
    return _ensure_config()["email"]

def get_terminal_config():
    return _ensure_config()["terminal"]

def get_renewal_config():
    return _ensure_config()["renewal"]

def get_ngrok_config():
    return _ensure_config()["ngrok"]


# Inicializar na importação (manter compatibilidade)
_cfg = _ensure_config()
EMAIL_CONFIG = _cfg["email"]
TERMINAL_CONFIG = _cfg["terminal"]
RENEWAL_CONFIG = _cfg["renewal"]
NGROK_CONFIG = _cfg["ngrok"]
