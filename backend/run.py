"""Run ULTRON with a controllable Uvicorn server for graceful shutdown."""

import uvicorn

from backend.main import app


def main() -> None:
    config = uvicorn.Config(app, host="127.0.0.1", port=8000, log_level="info")
    server = uvicorn.Server(config)
    app.state.uvicorn_server = server
    server.run()


if __name__ == "__main__":
    main()

