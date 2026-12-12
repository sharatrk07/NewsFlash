import json

from .routes import handle


def respond(request) -> None:
    """Answer a GET request. Used by the Vercel functions and the local dev server."""
    status, body, cache = handle(request.path)
    data = json.dumps(body).encode()
    request.send_response(status)
    request.send_header("Content-Type", "application/json; charset=utf-8")
    if status == 200 and cache:
        request.send_header("Cache-Control", f"public, s-maxage={cache}, stale-while-revalidate={cache * 2}")
    else:
        request.send_header("Cache-Control", "no-store")
    request.send_header("Content-Length", str(len(data)))
    request.end_headers()
    request.wfile.write(data)
