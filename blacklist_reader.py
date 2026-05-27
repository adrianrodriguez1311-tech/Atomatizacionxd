#!/usr/bin/env python3
"""
blacklist_reader.py
-------------------
Lee las 10 primeras direcciones IP/redes de la lista negra FireHOL Level 1
disponible en:
  https://github.com/firehol/blocklist-ipsets/blob/master/firehol_level1.netset

La lista contiene comentarios (líneas que empiezan por '#') y entradas
en formato CIDR (ej. 1.10.16.0/20) o IPs sueltas (ej. 5.188.10.1).
El script filtra los comentarios y extrae las 10 primeras entradas válidas.
"""

import urllib.request
import sys

# ──────────────────────────────────────────────
# CONFIGURACIÓN
# ──────────────────────────────────────────────
# URL del fichero raw en GitHub (raw.githubusercontent.com para obtener texto plano)
URL = (
    "https://raw.githubusercontent.com/firehol/blocklist-ipsets"
    "/master/firehol_level1.netset"
)
MAX_ENTRIES = 10          # Número de entradas a mostrar
TIMEOUT     = 15          # Tiempo máximo de espera en segundos


def fetch_raw(url: str, timeout: int = 15) -> list[str]:
    """Descarga el fichero de la URL y devuelve sus líneas como lista."""
    print(f"[*] Descargando lista desde:\n    {url}\n")
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "blacklist-reader/1.0 (educational script)"}
        )
        with urllib.request.urlopen(req, timeout=timeout) as response:
            raw = response.read().decode("utf-8", errors="replace")
        return raw.splitlines()
    except Exception as exc:
        print(f"[!] Error al descargar la lista: {exc}", file=sys.stderr)
        sys.exit(1)


def parse_entries(lines: list[str]) -> list[str]:
    """
    Filtra líneas vacías y comentarios (#).
    Devuelve únicamente entradas de IP/CIDR válidas.
    """
    entries = []
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        entries.append(stripped)
    return entries


def print_banner(total_valid: int) -> None:
    """Imprime una cabecera informativa."""
    print("=" * 60)
    print("  FireHOL Level 1 – Lista Negra de IPs")
    print("=" * 60)
    print(f"  Entradas válidas en la lista completa : {total_valid}")
    print(f"  Mostrando las primeras                : {MAX_ENTRIES}")
    print("=" * 60)
    print()


def main() -> None:
    # 1. Descarga
    lines = fetch_raw(URL, TIMEOUT)

    # 2. Parseo – separa comentarios de entradas reales
    comments = [l for l in lines if l.strip().startswith("#")]
    entries  = parse_entries(lines)

    # 3. Cabecera con metadatos extraídos de los comentarios
    print_banner(len(entries))

    # Mostrar las primeras líneas de comentario (suelen ser metadatos del fichero)
    print("── Metadatos del fichero (primeras líneas de comentario) ──")
    for c in comments[:6]:
        print(f"  {c}")
    print()

    # 4. Mostrar las MAX_ENTRIES primeras entradas
    print(f"── Primeras {MAX_ENTRIES} entradas (IP / red CIDR) ──────────────────")
    for idx, entry in enumerate(entries[:MAX_ENTRIES], start=1):
        # Determinar si es una red CIDR o una IP suelta
        tipo = "CIDR (red)" if "/" in entry else "IP  (host)"
        print(f"  [{idx:02d}]  {tipo}   {entry}")

    print()
    print("[✓] Script finalizado correctamente.")


if __name__ == "__main__":
    main()
