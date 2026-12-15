"""Servidor local do ARA 527 — só 127.0.0.1:5270, só stdlib."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import analisar, demo_roteiro
from .web import HTML

PORTA = 5270


class Manipulador(BaseHTTPRequestHandler):
    def _json(self, obj, status=200):
        corpo = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        if self.path == "/":
            corpo = HTML.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)
        elif self.path == "/api/health":
            self._json({"ok": True, "agente": "ara527", "porta": PORTA})
        elif self.path == "/api/demo":
            self._json(analisar(demo_roteiro()))
        else:
            self._json({"erro": "rota não encontrada"}, 404)

    def do_POST(self):
        if self.path != "/api/analisar":
            self._json({"erro": "rota não encontrada"}, 404)
            return
        try:
            tamanho = int(self.headers.get("Content-Length", 0))
            roteiro = json.loads(self.rfile.read(tamanho) or b"{}")
            self._json(analisar(roteiro))
        except Exception as e:  # entrada do usuário: erro claro, sem derrubar
            self._json({"erro": str(e)}, 400)

    def log_message(self, *args):  # silêncio no terminal
        pass


def servir(porta: int = PORTA):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    print(f"ARA 527 Viagens em http://127.0.0.1:{porta} (Ctrl+C para sair)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
