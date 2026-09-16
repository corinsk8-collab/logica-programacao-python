import json
import os
import tempfile
from datetime import datetime
from pathlib import Path


class Storage:
    @staticmethod
    def save_json(data: dict, filename: str = None) -> str:
        """Salva o JSON completo da reunião na pasta 'output/' (ao lado deste arquivo)."""
        output_dir = Path(__file__).resolve().parent / "output"
        output_dir.mkdir(parents=True, exist_ok=True)

        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"reuniao_{timestamp}.json"

        filepath = output_dir / filename

        # Escrita atômica: escreve em temp file e renomeia
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=str(output_dir), delete=False, suffix=".tmp"
            ) as tmp:
                json.dump(data, tmp, ensure_ascii=False, indent=2)
                tmp_path = tmp.name
            os.replace(tmp_path, str(filepath))
        except OSError as e:
            # Fallback: escrita direta
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"[AVISO] Escrita atômica falhou ({e}), usado fallback direto.")

        return str(filepath)
