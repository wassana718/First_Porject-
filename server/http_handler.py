"""HTTP transport layer for static files and API endpoints."""

import json
from http.server import SimpleHTTPRequestHandler
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from controllers.api_controller import ApiController
from models.response_models import JsonResponse, FileResponse
from routes.api_routes import API_PLATFORMS, API_GRAB, API_DOWNLOAD


class SnapGrabHandler(SimpleHTTPRequestHandler):
    """
    Custom request handler that serves static frontend assets and JSON/file APIs.

    Keeping endpoint contract stable ensures the existing UI works unchanged.
    """

    controller: ApiController = None

    @classmethod
    def configure(cls, controller: ApiController) -> None:
        cls.controller = controller

    def do_OPTIONS(self) -> None:
        """Handle CORS preflight requests."""
        self.send_response(204)
        self._set_cors_headers()
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == API_PLATFORMS:
            return self._send_json_response(self.controller.list_platforms())

        if parsed.path == "/":
            self.path = "/index.html"
        return SimpleHTTPRequestHandler.do_GET(self)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        body = self._read_json_body()
        if isinstance(body, JsonResponse):
            return self._send_json_response(body)

        if parsed.path == API_GRAB:
            return self._send_json_response(self.controller.grab_media(body))

        if parsed.path == API_DOWNLOAD:
            controller_response = self.controller.download_media(body)
            if isinstance(controller_response, JsonResponse):
                return self._send_json_response(controller_response)
            return self._send_file_response(controller_response)

        return self._send_json_response(JsonResponse(payload={"error": "Endpoint not found"}, status_code=404))

    def log_message(self, format: str, *args: Any) -> None:
        """Use a concise, branded log line for local observability."""
        print("  [SnapGrab] {0}".format(args[0]))

    def _read_json_body(self) -> Any:
        content_length = int(self.headers.get("Content-Length", 0))
        body_raw = self.rfile.read(content_length).decode()

        try:
            return json.loads(body_raw) if body_raw else {}
        except json.JSONDecodeError:
            return JsonResponse(payload={"error": "Invalid JSON"}, status_code=400)

    def _send_json_response(self, response: JsonResponse) -> None:
        self.send_response(response.status_code)
        self.send_header("Content-Type", "application/json")
        self._set_cors_headers()
        self.end_headers()
        self.wfile.write(json.dumps(response.payload).encode())

    def _send_file_response(self, response: FileResponse) -> None:
        file_path = Path(response.file_path)
        if not file_path.exists():
            return self._send_json_response(JsonResponse(payload={"error": "File download failed"}, status_code=500))

        self.send_response(200)
        self.send_header("Content-Type", response.content_type)
        self.send_header("Content-Disposition", 'attachment; filename="{0}"'.format(response.download_name))
        self._set_cors_headers()
        self.end_headers()

        # Stream in chunks to keep memory stable for larger files.
        with file_path.open("rb") as media_file:
            while True:
                chunk = media_file.read(64 * 1024)
                if not chunk:
                    break
                self.wfile.write(chunk)

        self.controller.cleanup_download(file_path)

    def _set_cors_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
