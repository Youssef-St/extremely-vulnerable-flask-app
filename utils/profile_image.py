import ipaddress
import socket
from base64 import b64encode
from mimetypes import guess_type
from urllib.parse import urlparse
from urllib.request import urlopen

ALLOWED_SCHEMES = {"http", "https"}
MAX_SIZE = 5 * 1024 * 1024


def validate_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in ALLOWED_SCHEMES or not parsed.hostname:
        raise ValueError("Only http and https URLs are allowed")

    try:
        infos = socket.getaddrinfo(parsed.hostname, parsed.port or 80)
    except socket.gaierror as exc:
        raise ValueError("Unknown host") from exc

    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            raise ValueError("Internal addresses are not allowed")


def download(url: str) -> bytes:
    validate_url(url)
    # Schéma et adresse validés ci-dessus : suppression justifiée des alertes.
    # nosemgrep: python.lang.security.audit.dynamic-urllib-use-detected.dynamic-urllib-use-detected
    with urlopen(url, timeout=5) as response:  # nosec B310
        return response.read(MAX_SIZE)


def get_base64_image_blob(url: str) -> str:
    response = download(url)
    mimetype = guess_type(url)[0] or 'image/png'
    data = b64encode(response).decode('ascii')

    return f"data:{mimetype};base64,{data}"
