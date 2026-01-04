#!/usr/bin/env python3
"""
OutShell - Terminal Web Seguro com Renovacao Automatica

Serve um terminal web via ttyd + Flask + ngrok com credenciais que
sao renovadas a cada 5 horas e enviadas por email.
"""
import os
import sys
import time
import signal
import secrets
import string
import subprocess
import requests
from datetime import datetime, timedelta

from config import TERMINAL_CONFIG, RENEWAL_CONFIG, NGROK_CONFIG
from email_sender import send_credentials_email


def shorten_url(url: str) -> str:
    """Encurta URL usando is.gd."""
    try:
        response = requests.get(
            "https://is.gd/create.php",
            params={"format": "simple", "url": url},
            timeout=5
        )
        if response.status_code == 200:
            return response.text.strip()
    except Exception:
        pass
    return url


class OutShell:
    def __init__(self):
        self.ttyd_process = None
        self.flask_process = None
        self.ngrok_process = None
        self.current_password = None
        self.current_url = None
        self.running = True
        self.ttyd_port = TERMINAL_CONFIG["ttyd_port"]
        self.flask_port = 8080

        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum, frame):
        print("\n[!] Encerrando OutShell...")
        self.running = False
        self.stop()
        sys.exit(0)

    def generate_password(self, length: int = None) -> str:
        length = length or RENEWAL_CONFIG["password_length"]
        alphabet = string.ascii_letters + string.digits
        return ''.join(secrets.choice(alphabet) for _ in range(length))

    def stop_ttyd(self):
        if self.ttyd_process:
            print("[*] Parando ttyd...")
            self.ttyd_process.terminate()
            try:
                self.ttyd_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.ttyd_process.kill()
            self.ttyd_process = None

    def stop_flask(self):
        if self.flask_process:
            print("[*] Parando Flask...")
            self.flask_process.terminate()
            try:
                self.flask_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.flask_process.kill()
            self.flask_process = None

    def stop_ngrok(self):
        if self.ngrok_process:
            print("[*] Parando ngrok...")
            self.ngrok_process.terminate()
            try:
                self.ngrok_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.ngrok_process.kill()
            self.ngrok_process = None

    def stop(self):
        self.stop_ngrok()
        self.stop_flask()
        self.stop_ttyd()

    def start_ttyd(self) -> bool:
        self.stop_ttyd()
        shell = TERMINAL_CONFIG["shell"]
        ttyd_bin = TERMINAL_CONFIG.get("ttyd_path", "ttyd")

        cmd = [
            ttyd_bin,
            "-W",
            "-p", str(self.ttyd_port),
            "-t", "titleFixed=OutShell",
            "-t", "fontSize=16",
            "-t", "fontFamily=JetBrains Mono NF",
            shell
        ]

        try:
            self.ttyd_process = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            time.sleep(2)

            if self.ttyd_process.poll() is None:
                print(f"[+] ttyd iniciado na porta {self.ttyd_port}")
                return True
            else:
                print("[-] ttyd falhou ao iniciar")
                return False
        except FileNotFoundError:
            print("[-] ttyd nao encontrado.")
            return False
        except Exception as e:
            print(f"[-] Erro ao iniciar ttyd: {e}")
            return False

    def start_web_server(self, username: str, password: str) -> bool:
        self.stop_flask()
        project_dir = os.path.dirname(os.path.abspath(__file__))

        web_runner = f"""
import sys
sys.path.insert(0, '{project_dir}')
from web_server import update_credentials, set_ttyd_port, run_server
update_credentials('{username}', '{password}')
set_ttyd_port({self.ttyd_port})
run_server(host='0.0.0.0', port={self.flask_port})
"""

        try:
            self.flask_process = subprocess.Popen(
                [sys.executable, "-c", web_runner],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                cwd=project_dir
            )
            time.sleep(2)

            if self.flask_process.poll() is None:
                print(f"[+] Servidor web iniciado na porta {self.flask_port}")
                return True
            else:
                print("[-] Servidor web falhou ao iniciar")
                return False
        except Exception as e:
            print(f"[-] Erro ao iniciar servidor web: {e}")
            return False

    def start_ngrok(self) -> bool:
        self.stop_ngrok()

        cmd = [
            "ngrok",
            "http",
            str(self.flask_port)
        ]

        try:
            self.ngrok_process = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            time.sleep(3)

            if self.ngrok_process.poll() is None:
                print("[+] ngrok iniciado")
                return True
            else:
                print("[-] ngrok falhou ao iniciar")
                return False
        except FileNotFoundError:
            print("[-] ngrok nao encontrado.")
            return False
        except Exception as e:
            print(f"[-] Erro ao iniciar ngrok: {e}")
            return False

    def get_ngrok_url(self, max_retries: int = 10) -> str | None:
        api_url = "http://127.0.0.1:4040/api/tunnels"

        for _ in range(max_retries):
            try:
                response = requests.get(api_url, timeout=5)
                data = response.json()
                tunnels = data.get("tunnels", [])
                for tunnel in tunnels:
                    if tunnel.get("proto") == "https":
                        return tunnel.get("public_url")
                if tunnels:
                    return tunnels[0].get("public_url")
            except requests.exceptions.ConnectionError:
                pass
            except Exception as e:
                print(f"[-] Erro ao obter URL do ngrok: {e}")
            time.sleep(1)
        return None

    def renew(self) -> bool:
        print("\n" + "=" * 50)
        print(f"[*] Renovando OutShell - {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print("=" * 50)

        self.current_password = self.generate_password()
        username = TERMINAL_CONFIG["username"]
        print(f"[+] Nova senha gerada: {self.current_password}")

        if not self.start_ttyd():
            return False

        if not self.start_web_server(username, self.current_password):
            self.stop_ttyd()
            return False

        if not self.start_ngrok():
            self.stop_flask()
            self.stop_ttyd()
            return False

        self.current_url = self.get_ngrok_url()
        if not self.current_url:
            print("[-] Nao foi possivel obter URL do ngrok")
            self.stop()
            return False

        print(f"[+] URL publica: {self.current_url}")

        short_url = shorten_url(self.current_url)
        print(f"[+] URL curta: {short_url}")

        email_sent = send_credentials_email(
            ngrok_url=short_url,
            password=self.current_password,
            username=username
        )

        if not email_sent:
            print("[!] Aviso: Email nao foi enviado, mas o servico esta rodando")

        next_renewal = datetime.now() + timedelta(hours=RENEWAL_CONFIG["interval_hours"])
        print(f"[*] Proxima renovacao: {next_renewal.strftime('%d/%m/%Y %H:%M:%S')}")
        print("=" * 50)

        return True

    def run(self):
        print(r"""
    ____        _   ____  _          _ _
   / __ \      | | / ___|| |__   ___| | |
  | |  | |_   _| | \___ \| '_ \ / _ \ | |
  | |__| | |_| | |_ ___) | | | |  __/ | |
   \____/ \__,_|\__|____/|_| |_|\___|_|_|

   Terminal Web Seguro com Renovacao Automatica
        """)

        if not self.renew():
            print("[-] Falha na inicializacao. Verifique os requisitos.")
            sys.exit(1)

        interval_seconds = RENEWAL_CONFIG["interval_hours"] * 3600

        while self.running:
            try:
                for _ in range(interval_seconds):
                    if not self.running:
                        break
                    time.sleep(1)

                    if self.ttyd_process and self.ttyd_process.poll() is not None:
                        print("[!] ttyd caiu, reiniciando...")
                        self.start_ttyd()

                    if self.flask_process and self.flask_process.poll() is not None:
                        print("[!] Servidor web caiu, reiniciando...")
                        self.start_web_server(TERMINAL_CONFIG["username"], self.current_password)

                    if self.ngrok_process and self.ngrok_process.poll() is not None:
                        print("[!] ngrok caiu, renovando...")
                        self.renew()
                        break

                if self.running:
                    self.renew()

            except Exception as e:
                print(f"[-] Erro no loop principal: {e}")
                time.sleep(60)


def check_dependencies():
    missing = []
    ttyd_path = TERMINAL_CONFIG.get("ttyd_path", "ttyd")
    if not os.path.isfile(ttyd_path):
        result = subprocess.run(["which", "ttyd"], capture_output=True)
        if result.returncode != 0:
            missing.append("ttyd")

    result = subprocess.run(["which", "ngrok"], capture_output=True)
    if result.returncode != 0:
        missing.append("ngrok")

    if missing:
        print("[-] Dependencias faltando:", missing)
        return False
    return True


def main():
    if not check_dependencies():
        sys.exit(1)
    outshell = OutShell()
    outshell.run()


if __name__ == "__main__":
    main()
