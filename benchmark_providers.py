#!/usr/bin/env python3
"""
Benchmark: Comparar qualidade e performance de 9Router vs Groq
Gera discursos com ambos os provedores e compara resultados.
"""
import os
import sys
import json
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(__file__), "config.env"))
except ImportError:
    pass

from orchestrator import Orchestrator
from ai_client import AIClient

class BenchmarkComparison:
    def __init__(self, year: int = 2026, week: int = 37, parte: str = "1"):
        self.year = year
        self.week = week
        self.parte = parte
        self.results = {
            "metadata": {
                "timestamp": datetime.now().isoformat(),
                "year": year,
                "week": week,
                "parte": parte,
            },
            "providers": {}
        }

    def run_provider(self, provider_name: str) -> dict:
        """Executa pipeline com um provedor específico"""
        print(f"\n{'='*60}")
        print(f"Testando: {provider_name.upper()}")
        print(f"{'='*60}")

        start_time = time.time()
        try:
            orch = Orchestrator(provider=provider_name)
            result = orch.run(self.year, self.week, self.parte)
            elapsed = time.time() - start_time

            discurso = result.get("discurso_gerado", "")

            benchmark = {
                "status": "success",
                "tempo_total_s": round(elapsed, 2),
                "provider_usado": result.get("meta", {}).get("parte", "?"),
                "caracteres": len(discurso) if discurso else 0,
                "palavras": len(discurso.split()) if discurso else 0,
                "linhas": len(discurso.split("\n")) if discurso else 0,
                "primeiras_100_chars": (discurso[:100] if discurso else "")[:100],
                "json_file": result.get("meta", {}).get("parte", ""),
                "pdf_file": result.get("pdf_file", ""),
            }

            print(f"✅ Sucesso!")
            print(f"   Tempo: {benchmark['tempo_total_s']}s")
            print(f"   Caracteres: {benchmark['caracteres']}")
            print(f"   Palavras: {benchmark['palavras']}")
            print(f"   Primeiras 100 chars: {benchmark['primeiras_100_chars'][:60]}...")

            return benchmark
        except Exception as e:
            elapsed = time.time() - start_time
            print(f"❌ Erro: {e}")
            return {
                "status": "failed",
                "tempo_total_s": round(elapsed, 2),
                "erro": str(e),
            }

    def compare(self) -> dict:
        """Executa ambos os provedores e compara"""
        # Testar 9Router
        self.results["providers"]["9router"] = self.run_provider("9router")

        # Testar Groq
        self.results["providers"]["groq"] = self.run_provider("groq")

        # Análise comparativa
        r1 = self.results["providers"]["9router"]
        r2 = self.results["providers"]["groq"]

        comparacao = {}

        if r1.get("status") == "success" and r2.get("status") == "success":
            t1 = r1["tempo_total_s"]
            t2 = r2["tempo_total_s"]
            c1 = r1["caracteres"]
            c2 = r2["caracteres"]
            w1 = r1["palavras"]
            w2 = r2["palavras"]

            comparacao = {
                "status": "ambos_sucesso",
                "tempo": {
                    "9router": t1,
                    "groq": t2,
                    "diferenca_s": round(t2 - t1, 2),
                    "mais_rapido": "9router" if t1 < t2 else "groq",
                    "percentual": f"{round(abs(t2 - t1) / max(t1, t2) * 100, 1)}%",
                },
                "tamanho": {
                    "9router_chars": c1,
                    "groq_chars": c2,
                    "diferenca_chars": c2 - c1,
                    "9router_palavras": w1,
                    "groq_palavras": w2,
                    "diferenca_palavras": w2 - w1,
                },
                "qualidade": {
                    "recomendacao": self._avaliar_qualidade(r1, r2),
                    "observacoes": self._gerar_observacoes(r1, r2),
                }
            }
        else:
            comparacao = {
                "status": "falha_em_um_ou_ambos",
                "9router": r1.get("status"),
                "groq": r2.get("status"),
                "detalhes": {
                    "9router_erro": r1.get("erro"),
                    "groq_erro": r2.get("erro"),
                }
            }

        self.results["comparacao"] = comparacao
        return self.results

    def _avaliar_qualidade(self, r1: dict, r2: dict) -> str:
        """Avalia qual é melhor baseado em heurísticas"""
        if r1.get("status") != "success":
            return "Groq (9Router falhou)"
        if r2.get("status") != "success":
            return "9Router (Groq falhou)"

        # Heurística simples: tamanho + velocidade
        t1, t2 = r1["tempo_total_s"], r2["tempo_total_s"]
        c1, c2 = r1["caracteres"], r2["caracteres"]

        score_9router = (c1 / max(c1, c2)) - (t1 / max(t1, t2)) * 0.3
        score_groq = (c2 / max(c1, c2)) - (t2 / max(t1, t2)) * 0.3

        if abs(score_9router - score_groq) < 0.05:
            return "Ambos comparáveis (teste adicional recomendado)"
        elif score_9router > score_groq:
            return "9Router (melhor custo-benefício)"
        else:
            return "Groq (melhor qualidade/velocidade)"

    def _gerar_observacoes(self, r1: dict, r2: dict) -> list:
        """Gera observações sobre as diferenças"""
        obs = []

        if r1["tempo_total_s"] < r2["tempo_total_s"] * 0.8:
            obs.append(f"9Router é significativamente mais rápido ({r1['tempo_total_s']}s vs {r2['tempo_total_s']}s)")
        elif r2["tempo_total_s"] < r1["tempo_total_s"] * 0.8:
            obs.append(f"Groq é significativamente mais rápido ({r2['tempo_total_s']}s vs {r1['tempo_total_s']}s)")

        if r1["caracteres"] > r2["caracteres"] * 1.2:
            obs.append(f"9Router gerou discurso mais longo ({r1['caracteres']} vs {r2['caracteres']} chars)")
        elif r2["caracteres"] > r1["caracteres"] * 1.2:
            obs.append(f"Groq gerou discurso mais longo ({r2['caracteres']} vs {r1['caracteres']} chars)")

        if not obs:
            obs.append("Ambos os provedores tiveram performance similar")

        return obs

    def save_report(self) -> str:
        """Salva relatório em JSON"""
        report_dir = Path(__file__).parent / "benchmarks"
        report_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = report_dir / f"benchmark_w{self.week}_p{self.parte}_{timestamp}.json"

        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)

        return str(report_file)

    def print_report(self):
        """Imprime relatório formatado"""
        print(f"\n{'='*60}")
        print("RELATÓRIO COMPARATIVO")
        print(f"{'='*60}\n")

        print(f"Semana: {self.week} | Parte: {self.parte}")
        print(f"Timestamp: {self.results['metadata']['timestamp']}\n")

        comp = self.results.get("comparacao", {})

        if comp.get("status") == "ambos_sucesso":
            print("✅ AMBOS OS PROVEDORES SUCESSO\n")

            print("TEMPO DE RESPOSTA:")
            print(f"  9Router: {comp['tempo']['9router']}s")
            print(f"  Groq:    {comp['tempo']['groq']}s")
            print(f"  Diferença: {comp['tempo']['diferenca_s']}s ({comp['tempo']['percentual']})")
            print(f"  Mais rápido: {comp['tempo']['mais_rapido'].upper()}\n")

            print("TAMANHO DO DISCURSO:")
            print(f"  9Router: {comp['tamanho']['9router_chars']} chars / {comp['tamanho']['9router_palavras']} palavras")
            print(f"  Groq:    {comp['tamanho']['groq_chars']} chars / {comp['tamanho']['groq_palavras']} palavras")
            print(f"  Diferença: {comp['tamanho']['diferenca_chars']} chars / {comp['tamanho']['diferenca_palavras']} palavras\n")

            print("QUALIDADE:")
            print(f"  Recomendação: {comp['qualidade']['recomendacao']}")
            print(f"  Observações:")
            for obs in comp['qualidade']['observacoes']:
                print(f"    • {obs}")
        else:
            print(f"⚠️  STATUS: {comp.get('status')}")
            print(f"  9Router: {comp.get('9router')}")
            print(f"  Groq:    {comp.get('groq')}")
            if comp.get('detalhes'):
                print(f"\n  Detalhes:")
                if comp['detalhes'].get('9router_erro'):
                    print(f"    9Router erro: {comp['detalhes']['9router_erro'][:200]}")
                if comp['detalhes'].get('groq_erro'):
                    print(f"    Groq erro: {comp['detalhes']['groq_erro'][:200]}")

        print(f"\n{'='*60}\n")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Comparar qualidade 9Router vs Groq")
    parser.add_argument("--year", type=int, default=2026, help="Ano (padrão: 2026)")
    parser.add_argument("--week", type=int, default=37, help="Semana (padrão: 37)")
    parser.add_argument("--parte", choices=["0","1","2","3","4","5","6"], default="1", help="Parte (padrão: 1)")
    args = parser.parse_args()

    print("\n" + "="*60)
    print("BENCHMARK: 9Router vs Groq")
    print("="*60)

    bench = BenchmarkComparison(args.year, args.week, args.parte)
    bench.compare()

    bench.print_report()

    report_file = bench.save_report()
    print(f"📁 Relatório salvo: {report_file}\n")


if __name__ == "__main__":
    main()
