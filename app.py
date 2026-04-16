"""SnapGrab backend entrypoint.

Run:
1. pip install yt-dlp
2. python app.py
"""

from http.server import HTTPServer

from config.settings import HOST, PORT, ensure_download_dir
from controllers.api_controller import ApiController
from server.http_handler import SnapGrabHandler
from services.media_service import MediaService


def create_server() -> HTTPServer:
    """Build HTTP server with fully wired dependencies."""
    ensure_download_dir()
    controller = ApiController(media_service=MediaService())
    SnapGrabHandler.configure(controller)
    return HTTPServer((HOST, PORT), SnapGrabHandler)


def main() -> None:
    """Start application server lifecycle."""
    server = create_server()
    print("=" * 50)
    print("  SnapGrab Server Running")
    print("  Open: http://localhost:{0}".format(PORT))
    print("=" * 50)
    print("  Press Ctrl+C to stop\n")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Server stopped.")
        server.server_close()


if __name__ == "__main__":
    main()
