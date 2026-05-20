"""Smoke test: load .env and connect to PostgreSQL (Supabase). Run from repo root."""
import os
import socket
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

url = (os.environ.get("DATABASE_URL") or "").strip()
if not url:
    raise SystemExit("DATABASE_URL is missing in .env")

parsed = urlparse(url.replace("postgresql+psycopg://", "postgresql://", 1))
host = parsed.hostname or "(no host)"
port = parsed.port or 5432


def _dns_probe() -> str:
    lines = [f"Host from DATABASE_URL: {host}:{port}"]
    for family, label in (
        (socket.AF_INET, "IPv4 (AF_INET)"),
        (socket.AF_INET6, "IPv6 (AF_INET6)"),
        (socket.AF_UNSPEC, "any (AF_UNSPEC)"),
    ):
        try:
            infos = socket.getaddrinfo(host, port, family, socket.SOCK_STREAM)
            lines.append(f"DNS OK ({label}): {len(infos)} address(es)")
        except OSError as e:
            lines.append(f"DNS FAIL ({label}): {e}")
    return "\n".join(lines)


engine = create_engine(url, pool_pre_ping=True)
try:
    with engine.connect() as conn:
        one = conn.execute(text("SELECT 1")).scalar_one()
except OperationalError as e:
    err = str(e.orig) if getattr(e, "orig", None) else str(e)
    if "resolve host" in err or "nodename nor servname" in err or "Name or service not known" in err:
        print("Connection failed before TCP: hostname did not resolve.\n")
        print(_dns_probe())
        print(
            "\nWhat usually fixes this:\n"
            "1) In Supabase: Settings → Database → copy the connection string again and confirm the host matches your project.\n"
            "2) If `db.<ref>.supabase.co` never resolves on your network, use the Session pooler string instead "
            "(port 5432, host like `aws-0-<region>.pooler.supabase.com`, user often `postgres.<project-ref>`). "
            "See: https://supabase.com/docs/guides/database/connecting-to-postgres\n"
            "3) Try another DNS (e.g. router/VPN/corporate DNS blocking) or `nslookup " + host + " 8.8.8.8`.\n"
        )
    raise SystemExit(1) from e

print("OK:", one)
