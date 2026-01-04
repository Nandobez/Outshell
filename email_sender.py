"""
Módulo de envio de emails para o OutShell
"""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from datetime import datetime
from config import EMAIL_CONFIG, BASE_DIR


def send_credentials_email(ngrok_url: str, password: str, username: str = "admin") -> bool:
    """
    Envia email com as credenciais de acesso do OutShell.

    Args:
        ngrok_url: URL completa do ngrok (ex: https://xxxx.ngrok.io)
        password: Senha gerada para acesso
        username: Nome de usuário (padrão: admin)

    Returns:
        True se enviado com sucesso, False caso contrário
    """
    sender_email = EMAIL_CONFIG["sender_email"]
    sender_password = EMAIL_CONFIG["sender_password"]
    recipient_email = EMAIL_CONFIG["recipient_email"]

    # Criar mensagem com suporte a imagens
    msg = MIMEMultipart("related")
    msg["Subject"] = f"OutShell Renovado - {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    msg["From"] = sender_email
    msg["To"] = recipient_email

    # Container para as partes alternativas (texto/html)
    msg_alternative = MIMEMultipart("alternative")
    msg.attach(msg_alternative)

    # Corpo do email em texto simples
    text_content = f"""
OutShell Renovado!

Suas novas credenciais de acesso:

URL de Acesso: {ngrok_url}
Usuario: {username}
Senha: {password}

Valido por 5 horas.

---
Gerado automaticamente pelo OutShell
    """

    # Corpo do email em HTML - Tema Gruvbox com Logo
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{
                font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', 'Courier New', monospace;
                background-color: #1d2021;
                color: #ebdbb2;
                margin: 0;
                padding: 20px;
            }}
            .wrapper {{
                max-width: 500px;
                margin: 0 auto;
            }}
            .container {{
                background: linear-gradient(145deg, #3c3836 0%, #282828 100%);
                border: 2px solid #504945;
                border-radius: 12px;
                padding: 35px;
                box-shadow: 0 10px 40px rgba(0, 0, 0, 0.5);
            }}
            .header {{
                text-align: center;
                margin-bottom: 30px;
                padding-bottom: 20px;
                border-bottom: 1px solid #504945;
            }}
            .logo {{
                width: 100px;
                height: auto;
                margin: 0 auto 10px auto;
                display: block;
            }}
            .terminal-icon {{
                font-size: 28px;
                color: #fe8019;
                margin-bottom: 10px;
            }}
            h1 {{
                color: #fe8019;
                font-size: 28px;
                margin: 0;
                letter-spacing: 2px;
            }}
            .subtitle {{
                color: #928374;
                font-size: 12px;
                margin-top: 8px;
                text-transform: uppercase;
                letter-spacing: 3px;
            }}
            .credential-box {{
                background: #1d2021;
                border: 1px solid #504945;
                border-left: 4px solid #fe8019;
                border-radius: 8px;
                padding: 18px 20px;
                margin: 15px 0;
            }}
            .credential-box.url-box {{
                border-left-color: #8ec07c;
            }}
            .credential-box.user-box {{
                border-left-color: #fabd2f;
            }}
            .credential-box.pass-box {{
                border-left-color: #fb4934;
            }}
            .label {{
                color: #928374;
                font-size: 11px;
                text-transform: uppercase;
                letter-spacing: 2px;
                margin-bottom: 8px;
            }}
            .value {{
                color: #ebdbb2;
                font-size: 18px;
                word-break: break-all;
                font-weight: bold;
            }}
            .value.url {{
                color: #8ec07c;
            }}
            .value.user {{
                color: #fabd2f;
            }}
            .value.pass {{
                color: #fb4934;
            }}
            a {{
                color: #8ec07c;
                text-decoration: none;
            }}
            a:hover {{
                text-decoration: underline;
            }}
            .btn {{
                display: block;
                background: linear-gradient(135deg, #fe8019 0%, #d65d0e 100%);
                color: #282828;
                text-align: center;
                padding: 14px 24px;
                border-radius: 8px;
                text-decoration: none;
                font-weight: bold;
                font-size: 14px;
                text-transform: uppercase;
                letter-spacing: 2px;
                margin: 25px 0 20px 0;
            }}
            .footer {{
                text-align: center;
                margin-top: 25px;
                padding-top: 20px;
                border-top: 1px solid #504945;
                color: #665c54;
                font-size: 11px;
            }}
            .footer .valid {{
                color: #b8bb26;
                font-weight: bold;
            }}
        </style>
    </head>
    <body>
        <div class="wrapper">
            <div class="container">
                <div class="header">
                    <img src="cid:duck_logo" alt="OutShell" class="logo">
                    <div class="terminal-icon">>_</div>
                    <h1>OutShell</h1>
                    <div class="subtitle">Terminal Renovado</div>
                </div>

                <div class="credential-box url-box">
                    <div class="label">URL de Acesso</div>
                    <div class="value url"><a href="{ngrok_url}">{ngrok_url}</a></div>
                </div>

                <div class="credential-box user-box">
                    <div class="label">Usuario</div>
                    <div class="value user">{username}</div>
                </div>

                <div class="credential-box pass-box">
                    <div class="label">Senha</div>
                    <div class="value pass">{password}</div>
                </div>

                <a href="{ngrok_url}" class="btn">Acessar Terminal</a>

                <div class="footer">
                    <span class="valid">Valido por 5 horas</span><br><br>
                    Gerado em {datetime.now().strftime('%d/%m/%Y as %H:%M:%S')}
                </div>
            </div>
        </div>
    </body>
    </html>
    """

    # Anexar partes de texto
    part1 = MIMEText(text_content, "plain")
    part2 = MIMEText(html_content, "html")
    msg_alternative.attach(part1)
    msg_alternative.attach(part2)

    # Anexar logo como imagem embutida
    logo_path = BASE_DIR / "DuckLogo.png"
    if logo_path.exists():
        with open(logo_path, "rb") as f:
            logo_data = f.read()
            logo_image = MIMEImage(logo_data)
            logo_image.add_header("Content-ID", "<duck_logo>")
            logo_image.add_header("Content-Disposition", "inline", filename="DuckLogo.png")
            msg.attach(logo_image)

    try:
        # Conectar e enviar
        with smtplib.SMTP(EMAIL_CONFIG["smtp_server"], EMAIL_CONFIG["smtp_port"]) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())

        print(f"[+] Email enviado com sucesso para {recipient_email}")
        return True

    except smtplib.SMTPAuthenticationError:
        print("[-] Erro de autenticacao. Verifique email e senha de app.")
        return False
    except smtplib.SMTPException as e:
        print(f"[-] Erro ao enviar email: {e}")
        return False
    except Exception as e:
        print(f"[-] Erro inesperado: {e}")
        return False


if __name__ == "__main__":
    # Teste
    send_credentials_email(
        ngrok_url="https://teste-1234.ngrok.io",
        password="TestPassword123",
        username="admin"
    )
