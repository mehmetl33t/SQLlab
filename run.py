import os
import socket

from app import create_app

app = create_app()


def _pick_port(host: str) -> int:
    explicit = os.getenv("LAB_PORT")
    if explicit:
        return int(explicit)
    for candidate in (8080, 5055):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind((host, candidate))
                return candidate
            except OSError:
                continue
    return 5055


if __name__ == "__main__":
    bind_host = os.getenv("LAB_BIND_IP", "127.0.0.1")
    bind_port = _pick_port(bind_host)
    print(f"\n[+] SiberBank hazir! Tarayicinizdan su adrese gidin: http://127.0.0.1:{bind_port}\n")
    app.run(host=bind_host, port=bind_port, debug=False)
