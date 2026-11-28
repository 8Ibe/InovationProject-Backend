import sys

if sys.version_info < (3, 11):
    sys.exit(
        f"\n❌ Ovaj projekat traži Python 3.11 ili noviji, a ti koristiš {sys.version.split()[0]}"
        f"\n   ({sys.executable})"
        "\n\n   Rešenje:"
        "\n   1. Instaliraj noviji Python: https://www.python.org/downloads/"
        "\n   2. Obriši staro okruženje:   rm -rf .venv        (Windows: rmdir /s .venv)"
        "\n   3. Napravi novo:             python3.12 -m venv .venv   (ili python3.13 ...)"
        "\n   4. Aktiviraj ga i ponovo:    pip install -r requirements.txt\n"
    )
