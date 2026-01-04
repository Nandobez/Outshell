<div align="center">

```
    ____        _   ____  _          _ _
   / __ \      | | / ___|| |__   ___| | |
  | |  | |_   _| | \___ \| '_ \ / _ \ | |
  | |__| | |_| | |_ ___) | | | |  __/ | |
   \____/ \__,_|\__|____/|_| |_|\___|_|_|

   Terminal Web Seguro com Renovacao Automatica
```

</div>

# OutShell

Terminal web seguro com renovacao automatica de credenciais via ttyd + ngrok.

## Requisitos

- Python 3.10+
- ttyd (versao com Nerd Fonts incluida)
- ngrok (com conta gratuita)

### Instalacao das dependencias

```bash
# ttyd-nerd (versao com suporte a Nerd Fonts)
# Ja esta incluido no projeto como ./ttyd-nerd
# Para usar, basta dar permissao de execucao:
chmod +x ttyd-nerd

# Se preferir compilar do zero:
# 1. Clone: git clone https://github.com/nicm/ttyd
# 2. Compile com suporte a Nerd Fonts seguindo as instrucoes do repositorio

# ngrok - baixe de https://ngrok.com/download
# ou via snap:
sudo snap install ngrok

# Dependencias Python
pip install -r requirements.txt
```

## Configuracao

Na **primeira execucao**, o OutShell ira pedir as informacoes necessarias:

```
==================================================
  OutShell - Configuração Inicial
==================================================

Bem-vindo! Configure suas credenciais de email.

Email do remetente (Gmail): seu_email@gmail.com
Senha de App (16 caracteres): ****************
Email do destinatário: destino@gmail.com
Usuário do terminal [admin]:
Shell [/bin/bash]:
Ngrok Authtoken (opcional):

[+] Configurações salvas em .outshell_config.json
==================================================
```

As configuracoes sao salvas em `.outshell_config.json` (arquivo protegido com permissoes restritas).

### Antes de executar

1. **Ngrok**: Crie uma conta gratuita em https://ngrok.com e obtenha seu authtoken

2. **Gmail - Senha de App**:
   - Acesse https://myaccount.google.com/security
   - Ative a verificacao em duas etapas
   - Va em "Senhas de app" e crie uma nova
   - Copie a senha de 16 caracteres gerada

### Variaveis de Ambiente (opcional)

Voce tambem pode usar variaveis de ambiente (tem prioridade sobre o arquivo):

```bash
export OUTSHELL_EMAIL="seu_email@gmail.com"
export OUTSHELL_EMAIL_PASSWORD="suasenhaDeApp16chars"
export OUTSHELL_RECIPIENT="email_destino@gmail.com"
export OUTSHELL_USERNAME="admin"
export OUTSHELL_SHELL="/bin/bash"
export NGROK_AUTHTOKEN="seu_token_ngrok"
```

## Uso

```bash
python outshell.py
```

O sistema ira:

1. Gerar uma senha aleatoria
2. Iniciar o ttyd com autenticacao
3. Expor via ngrok
4. Enviar email com URL e credenciais
5. Renovar tudo automaticamente a cada 5 horas

### Exemplo de email recebido

```
OutShell Renovado!

URL de Acesso: https://abc123.ngrok.io
Usuario: admin
Senha: xK9mP2nL4qRs

Valido por 5 horas.
```

## Estrutura

```
outshell/
├── outshell.py      # Script principal
├── config.py        # Configuracoes
├── email_sender.py  # Modulo de envio de email
├── requirements.txt
└── README.md
```

## Seguranca

- Senhas sao geradas com `secrets` (criptograficamente seguras)
- Credenciais renovadas a cada 5 horas
- Autenticacao obrigatoria via ttyd
- Conexao HTTPS via ngrok

## Personalizacao

Edite `config.py` para ajustar:

- `interval_hours`: Intervalo de renovacao (padrao: 5h)
- `password_length`: Tamanho da senha (padrao: 12)
- `ttyd_port`: Porta local do ttyd (padrao: 7681)
- `region`: Regiao do ngrok (padrao: sa - South America)

## Executar como servico (systemd)

Crie `/etc/systemd/system/outshell.service`:

```ini
[Unit]
Description=OutShell - Terminal Web Seguro
After=network.target

[Service]
Type=simple
User=seu_usuario
WorkingDirectory=/caminho/para/outshell
Environment="OUTSHELL_EMAIL=seu_email@gmail.com"
Environment="OUTSHELL_EMAIL_PASSWORD=suasenha"
Environment="OUTSHELL_RECIPIENT=destino@gmail.com"
ExecStart=/usr/bin/python3 outshell.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable outshell
sudo systemctl start outshell
```
