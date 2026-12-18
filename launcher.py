"""Ponto de entrada do executável Windows do Mira Certa Hub.

O PyInstaller empacota este arquivo em modo janela (sem console):
dois cliques no MiraCertaHub.exe abrem direto a interface gráfica.
"""

from app.gui import abrir_gui

if __name__ == "__main__":
    raise SystemExit(abrir_gui("claro"))
