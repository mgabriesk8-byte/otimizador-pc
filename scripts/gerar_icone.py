"""Gera assets/teczinho.ico a partir do PNG próprio embutido no app.

Usado só no build (local ou GitHub Actions); o .ico gerado não é
versionado. Requer Pillow, instalado apenas no ambiente de build.
"""

from __future__ import annotations

import base64
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.assets import TECZINHO_PNG_B64  # noqa: E402


def main() -> int:
    from PIL import Image

    imagem = Image.open(io.BytesIO(base64.b64decode(TECZINHO_PNG_B64))).convert("RGBA")
    destino = Path(__file__).resolve().parent.parent / "assets" / "teczinho.ico"
    destino.parent.mkdir(parents=True, exist_ok=True)
    tamanhos = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    imagem.save(destino, format="ICO", sizes=tamanhos)
    print(f"Ícone gerado: {destino} ({destino.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
