#!/usr/bin/env python3
"""
Servidor web com página de login Gruvbox e proxy completo para o OutShell.
Usa aiohttp para suportar proxy de WebSocket.
"""
import os
from pathlib import Path
import aiohttp
from aiohttp import web, WSMsgType
import aiohttp_session
from aiohttp_session.cookie_storage import EncryptedCookieStorage
from cryptography.fernet import Fernet
import base64

CREDENTIALS = {"username": "admin", "password": "changeme"}
TTYD_PORT = 7681
BASE_DIR = Path(__file__).parent

# CSS para carregar a fonte NerdFont
FONT_CSS = """
<style>
@font-face {
    font-family: 'JetBrains Mono NF';
    src: url('/fonts/JetBrainsMonoNerdFont-Regular.ttf') format('truetype');
    font-weight: normal;
    font-style: normal;
}
</style>
"""

LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>OutShell - Login</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
            background-color: #282828;
            color: #ebdbb2;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            background-image:
                radial-gradient(ellipse at top left, #3c3836 0%, transparent 50%),
                radial-gradient(ellipse at bottom right, #1d2021 0%, transparent 50%);
        }
        .container { width: 100%; max-width: 420px; padding: 20px; }
        .login-box {
            background: linear-gradient(145deg, #3c3836 0%, #282828 100%);
            border: 2px solid #504945;
            border-radius: 12px;
            padding: 40px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(235, 219, 178, 0.1);
        }
        .logo { text-align: center; margin-bottom: 30px; }
        .logo h1 {
            font-size: 2.5rem;
            font-weight: 700;
            color: #fe8019;
            text-shadow: 0 0 20px rgba(254, 128, 25, 0.3);
            letter-spacing: 2px;
        }
        .logo .subtitle {
            color: #928374;
            font-size: 0.85rem;
            margin-top: 8px;
            letter-spacing: 3px;
            text-transform: uppercase;
        }
        .terminal-icon { font-size: 3rem; margin-bottom: 10px; display: block; }
        .form-group { margin-bottom: 24px; }
        .form-group label {
            display: block;
            margin-bottom: 8px;
            color: #a89984;
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .form-group input {
            width: 100%;
            padding: 14px 16px;
            background: #1d2021;
            border: 2px solid #504945;
            border-radius: 8px;
            color: #ebdbb2;
            font-size: 1rem;
            font-family: inherit;
            transition: all 0.3s ease;
        }
        .form-group input:focus {
            outline: none;
            border-color: #fe8019;
            box-shadow: 0 0 0 3px rgba(254, 128, 25, 0.2);
        }
        .form-group input::placeholder { color: #665c54; }
        .btn-login {
            width: 100%;
            padding: 14px;
            background: linear-gradient(135deg, #fe8019 0%, #d65d0e 100%);
            border: none;
            border-radius: 8px;
            color: #282828;
            font-size: 1rem;
            font-weight: 700;
            font-family: inherit;
            cursor: pointer;
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 2px;
        }
        .btn-login:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(254, 128, 25, 0.4);
        }
        .error-msg {
            background: rgba(251, 73, 52, 0.15);
            border: 1px solid #fb4934;
            color: #fb4934;
            padding: 12px 16px;
            border-radius: 8px;
            margin-bottom: 20px;
            text-align: center;
        }
        .footer { text-align: center; margin-top: 24px; color: #665c54; font-size: 0.75rem; }
        .footer span { color: #b8bb26; }
        .cursor {
            display: inline-block;
            width: 10px;
            height: 20px;
            background: #fe8019;
            margin-left: 4px;
            animation: blink 1s infinite;
            vertical-align: middle;
        }
        @keyframes blink { 0%, 50% { opacity: 1; } 51%, 100% { opacity: 0; } }
    </style>
</head>
<body>
    <div class="container">
        <div class="login-box">
            <div class="logo">
                <span class="terminal-icon">>_</span>
                <h1>OutShell<span class="cursor"></span></h1>
                <p class="subtitle">Terminal Seguro</p>
            </div>
            {error_html}
            <form method="POST" action="/login">
                <div class="form-group">
                    <label for="username">Usuario</label>
                    <input type="text" id="username" name="username" placeholder="Digite seu usuario" autocomplete="username" required autofocus>
                </div>
                <div class="form-group">
                    <label for="password">Senha</label>
                    <input type="password" id="password" name="password" placeholder="Digite sua senha" autocomplete="current-password" required>
                </div>
                <button type="submit" class="btn-login">Acessar Terminal</button>
            </form>
            <div class="footer">Protegido por <span>OutShell</span></div>
        </div>
    </div>
</body>
</html>
"""


def get_login_html(error: str = None) -> str:
    error_html = ""
    if error:
        error_html = f'<div class="error-msg">{error}</div>'
    return LOGIN_TEMPLATE.replace("{error_html}", error_html)


async def login_get(request):
    session = await aiohttp_session.get_session(request)
    if session.get("authenticated"):
        raise web.HTTPFound("/terminal")
    return web.Response(text=get_login_html(), content_type="text/html")


async def login_post(request):
    session = await aiohttp_session.get_session(request)
    if session.get("authenticated"):
        raise web.HTTPFound("/terminal")

    data = await request.post()
    username = data.get("username", "")
    password = data.get("password", "")

    if username == CREDENTIALS["username"] and password == CREDENTIALS["password"]:
        session["authenticated"] = True
        raise web.HTTPFound("/terminal")
    else:
        return web.Response(
            text=get_login_html("Usuario ou senha incorretos"),
            content_type="text/html"
        )


async def logout(request):
    session = await aiohttp_session.get_session(request)
    session.clear()
    raise web.HTTPFound("/login")


async def index(request):
    session = await aiohttp_session.get_session(request)
    if session.get("authenticated"):
        raise web.HTTPFound("/terminal")
    raise web.HTTPFound("/login")


async def terminal(request):
    """Serve a página do ttyd após autenticação, injetando CSS da fonte."""
    session = await aiohttp_session.get_session(request)
    if not session.get("authenticated"):
        raise web.HTTPFound("/login")

    try:
        async with aiohttp.ClientSession() as client:
            async with client.get(f"http://127.0.0.1:{TTYD_PORT}/") as resp:
                content = await resp.read()
                # Injetar CSS da fonte no <head>
                html = content.decode('utf-8')
                html = html.replace('</head>', f'{FONT_CSS}</head>')
                return web.Response(
                    text=html,
                    status=resp.status,
                    content_type="text/html"
                )
    except Exception as e:
        return web.Response(text=f"Erro ao conectar ao terminal: {e}", status=502)


async def serve_font(request):
    """Serve os arquivos de fonte."""
    font_name = request.match_info.get("font_name", "")
    font_path = BASE_DIR / "fonts" / font_name

    if font_path.exists() and font_path.suffix == '.ttf':
        with open(font_path, 'rb') as f:
            return web.Response(
                body=f.read(),
                content_type="font/ttf",
                headers={"Cache-Control": "public, max-age=31536000"}
            )
    return web.Response(text="Font not found", status=404)


async def ws_proxy(request):
    """Proxy WebSocket para o ttyd com suporte melhorado para mobile."""
    session = await aiohttp_session.get_session(request)
    if not session.get("authenticated"):
        return web.Response(text="Unauthorized", status=401)

    # Aceitar o subprotocolo tty que o ttyd espera
    ws_server = web.WebSocketResponse(protocols=["tty"])
    await ws_server.prepare(request)

    import asyncio

    try:
        async with aiohttp.ClientSession() as client:
            async with client.ws_connect(
                f"ws://127.0.0.1:{TTYD_PORT}/ws",
                protocols=["tty"],
                heartbeat=30,
                receive_timeout=None
            ) as ws_client:

                async def forward_to_client():
                    try:
                        async for msg in ws_client:
                            if ws_server.closed:
                                break
                            if msg.type == WSMsgType.BINARY:
                                await ws_server.send_bytes(msg.data)
                            elif msg.type == WSMsgType.TEXT:
                                await ws_server.send_str(msg.data)
                            elif msg.type in (WSMsgType.CLOSE, WSMsgType.ERROR):
                                break
                    except Exception:
                        pass

                async def forward_to_ttyd():
                    try:
                        async for msg in ws_server:
                            if ws_client.closed:
                                break
                            if msg.type == WSMsgType.BINARY:
                                await ws_client.send_bytes(msg.data)
                            elif msg.type == WSMsgType.TEXT:
                                await ws_client.send_str(msg.data)
                            elif msg.type in (WSMsgType.CLOSE, WSMsgType.ERROR):
                                break
                    except Exception:
                        pass

                await asyncio.gather(
                    forward_to_client(),
                    forward_to_ttyd(),
                    return_exceptions=True
                )

    except Exception as e:
        print(f"WebSocket error: {e}")

    if not ws_server.closed:
        await ws_server.close()

    return ws_server


async def proxy_static(request):
    """Proxy para recursos estáticos do ttyd."""
    session = await aiohttp_session.get_session(request)
    path = request.match_info.get("path", "")

    if path not in ["login", "logout"] and not session.get("authenticated"):
        raise web.HTTPFound("/login")

    try:
        async with aiohttp.ClientSession() as client:
            url = f"http://127.0.0.1:{TTYD_PORT}/{path}"
            async with client.get(url, params=request.query) as resp:
                content = await resp.read()
                content_type = resp.headers.get("content-type", "application/octet-stream")
                return web.Response(
                    body=content,
                    status=resp.status,
                    content_type=content_type
                )
    except Exception as e:
        return web.Response(text=str(e), status=502)


def update_credentials(username: str, password: str):
    global CREDENTIALS
    CREDENTIALS["username"] = username
    CREDENTIALS["password"] = password


def set_ttyd_port(port: int):
    global TTYD_PORT
    TTYD_PORT = port


def create_app():
    app = web.Application()

    # Gerar chave para sessão criptografada
    fernet_key = Fernet.generate_key()
    secret_key = base64.urlsafe_b64decode(fernet_key)

    aiohttp_session.setup(app, EncryptedCookieStorage(secret_key))

    app.router.add_get("/", index)
    app.router.add_get("/login", login_get)
    app.router.add_post("/login", login_post)
    app.router.add_get("/logout", logout)
    app.router.add_get("/terminal", terminal)
    app.router.add_get("/terminal/", terminal)
    app.router.add_get("/ws", ws_proxy)
    app.router.add_get("/terminal/ws", ws_proxy)
    app.router.add_get("/fonts/{font_name}", serve_font)
    app.router.add_get("/{path:.*}", proxy_static)

    return app


def run_server(host: str = "0.0.0.0", port: int = 8080):
    app = create_app()
    web.run_app(app, host=host, port=port, print=lambda x: None)


if __name__ == "__main__":
    print("[*] Iniciando servidor web...")
    run_server()
