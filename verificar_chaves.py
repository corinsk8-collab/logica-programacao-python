"""Diagnostico das chaves de API (valores mascarados, nunca impressos)."""
import os
import sys

KEYS = [
    "GROQ_API_KEY",
    "GEMINI_API_KEY",
    "META_API_KEY",
    "OPENROUTER_API_KEY",
    "TOGETHER_API_KEY",
    "NINEROUTER_KEY",
    "NINEROUTER_URL",
    "NINEROUTER_MODEL",
]

base = os.path.dirname(os.path.abspath(__file__))
cfg = os.path.join(base, "config.env")
print("Arquivo: " + cfg)

if not os.path.exists(cfg):
    print("[ERRO] config.env nao encontrado.")
    sys.exit(1)

raw = open(cfg, "rb").read()
if raw[:3] == b"\xef\xbb\xbf":
    print("[AVISO] config.env com BOM UTF-8: a 1a chave pode falhar no .bat. Salve sem BOM.")
else:
    print("[OK] sem BOM UTF-8.")

for i, line in enumerate(raw.split(b"\n"), 1):
    if line != line.rstrip(b" \t\r"):
        print(f"[AVISO] linha {i} com espaco no fim (pode invalidar a chave).")

try:
    from dotenv import load_dotenv
except ImportError:
    print("[ERRO] python-dotenv nao instalado. Rode: pip install -r requirements.txt")
    sys.exit(1)

load_dotenv(cfg)
print()
for k in KEYS:
    v = os.getenv(k, "") or ""
    if v.strip():
        print(f"[OK] {k}: len={len(v)} inicio={v[:4]}...")
    else:
        print(f"[FALTA] {k}: vazia/ausente")
