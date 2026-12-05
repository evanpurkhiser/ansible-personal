import os
from pathlib import Path

import uvicorn
from codex_thread_bridge.bridge import Bridge
from codex_thread_bridge.ledger import open_endpoint_ledger
from codex_thread_bridge.rpc import AppServer
from codex_thread_bridge.server import make_server


def main():
    control_socket = (
        Path(os.environ["CODEX_HOME"]) / "app-server-control/app-server-control.sock"
    )
    socket_path, ledger = open_endpoint_ledger(
        control_socket, Path(os.environ["STATE_DIRECTORY"])
    )
    server = make_server(Bridge(AppServer(socket_path), ledger))
    server.settings.stateless_http = True
    server.settings.transport_security.allowed_hosts = ["localhost"]
    mcp_socket = Path(os.environ["RUNTIME_DIRECTORY"]) / "mcp.sock"
    uvicorn.run(server.streamable_http_app(), uds=str(mcp_socket))


if __name__ == "__main__":
    main()
