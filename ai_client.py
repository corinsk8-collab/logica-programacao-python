import logging
import os
import json
from abc import ABC, abstractmethod
from typing import Optional

try:
    from exceptions import ConfigurationError, APIError
except ImportError:
    ConfigurationError = ValueError  # fallback
    APIError = RuntimeError

try:
    from google import genai
    from google.genai import types
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

logger = logging.getLogger(__name__)


class AIProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str, model: str, temperature: float = 0.3, max_tokens: int = 4000) -> str:
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        pass


class GeminiProvider(AIProvider):
    """Google Gemini - Modelos atuais: gemini-1.5-flash, gemini-1.5-pro, gemini-2.0-flash-exp"""
    def __init__(self, api_key: str):
        if not GEMINI_AVAILABLE:
            raise RuntimeError("google-genai não instalado. pip install google-genai")
        self.client = genai.Client(api_key=api_key)

    def generate(self, prompt: str, model: str = "gemini-1.5-flash", temperature: float = 0.3, max_tokens: int = 4000) -> str:
        try:
            response = self.client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=temperature, max_output_tokens=max_tokens),
            )
            return response.text or ""
        except APIError:
            raise
        except Exception as e:
            error_msg = str(e)
            if "404" in error_msg or "not found" in error_msg.lower():
                raise APIError(f"Gemini: Modelo '{model}' não encontrado (404)") from e
            elif "401" in error_msg or "403" in error_msg:
                raise APIError("Gemini: API key inválida (401/403)") from e
            elif "429" in error_msg:
                raise APIError("Gemini: Rate limit excedido (429)") from e
            raise APIError(f"Gemini: {error_msg}") from e

    @property
    def name(self) -> str:
        return "Gemini"


class GroqProvider(AIProvider):
    """Groq - SDK oficial (pip install groq)
    Modelo recomendado: openai/gpt-oss-120b"""
    def __init__(self, api_key: str):
        try:
            from groq import Groq
        except ImportError:
            raise RuntimeError("groq não instalado. pip install groq")
        self.client = Groq(api_key=api_key)

    def generate(self, prompt: str, model: str = "openai/gpt-oss-120b", temperature: float = 1.0, max_tokens: int = 4000) -> str:
        try:
            completion = self.client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_completion_tokens=max_tokens,
                top_p=1,
                reasoning_effort="medium",
                stream=True,
                stop=None,
            )
            result = []
            for chunk in completion:
                content = chunk.choices[0].delta.content or ""
                result.append(content)
            return "".join(result)
        except APIError:
            raise
        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg or "unauthorized" in error_msg.lower():
                raise APIError("Groq: API key inválida (401)") from e
            elif "404" in error_msg or "not found" in error_msg.lower():
                raise APIError(f"Groq: Modelo '{model}' não encontrado (404)") from e
            elif "429" in error_msg:
                raise APIError("Groq: Rate limit excedido (429)") from e
            raise APIError(f"Groq: {error_msg}") from e

    @property
    def name(self) -> str:
        return "Groq"


class OpenAICompatibleProvider(AIProvider):
    """OpenRouter, Together AI (REST), DeepSeek, etc. - compatíveis com OpenAI API"""
    def __init__(self, api_key: str, base_url: str, model: str, provider_name: str = "OpenAI-compat"):
        if not REQUESTS_AVAILABLE:
            raise RuntimeError("requests não instalado. pip install requests")
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.default_model = model
        self.provider_name = provider_name
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

    def generate(self, prompt: str, model: str = None, temperature: float = 0.3, max_tokens: int = 4000) -> str:
        payload = {
            "model": model or self.default_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        resp = requests.post(f"{self.base_url}/chat/completions", headers=self.headers, json=payload, timeout=60)
        self._handle_error(resp)
        data = resp.json()
        return data["choices"][0]["message"]["content"]

    def _handle_error(self, resp):
        if resp.status_code in (400, 401, 403):
            raise APIError(f"{self.provider_name}: Erro de requisição/autenticação ({resp.status_code}): {resp.text[:200]}")
        elif resp.status_code == 404:
            raise APIError(f"{self.provider_name}: Modelo/endpoint não encontrado (404)")
        elif resp.status_code == 429:
            raise APIError(f"{self.provider_name}: Rate limit excedido (429)")
        elif resp.status_code >= 500:
            raise APIError(f"{self.provider_name}: Erro do servidor ({resp.status_code})")
        resp.raise_for_status()

    @property
    def name(self) -> str:
        return self.provider_name


class MetaProvider(AIProvider):
    """Meta AI API (Llama oficial via Llama API)
    Nota: Use OPENROUTER ou TOGETHER para acessar modelos Llama.
    Mantido para compatibilidade mas pode precisar de endpoint correto."""
    def __init__(self, api_key: str):
        if not REQUESTS_AVAILABLE:
            raise RuntimeError("requests não instalado. pip install requests")
        self.api_key = api_key
        self.base_url = "https://api.llama-api.com/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

    def generate(self, prompt: str, model: str = "llama-3.1-70b-instruct", temperature: float = 0.3, max_tokens: int = 4000) -> str:
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        resp = requests.post(self.base_url, headers=self.headers, json=payload, timeout=120)
        self._handle_error(resp)
        data = resp.json()
        return data["choices"][0]["message"]["content"]

    def _handle_error(self, resp):
        if resp.status_code == 401:
            raise APIError("Meta: API key inválida (401)")
        elif resp.status_code == 404:
            raise APIError("Meta: Modelo/endpoint não encontrado (404) - verifique se a API está disponível")
        elif resp.status_code == 429:
            raise APIError("Meta: Rate limit excedido (429)")
        elif resp.status_code >= 500:
            raise APIError(f"Meta: Erro do servidor ({resp.status_code})")
        resp.raise_for_status()

    @property
    def name(self) -> str:
        return "Meta AI (Llama API)"


class TogetherSDKProvider(AIProvider):
    """Together AI - SDK oficial (pip install together)
    Modelos atuais: meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo, meta-llama/Meta-Llama-3.1-405B-Instruct-Turbo"""
    def __init__(self, api_key: str = None):
        try:
            from together import Together
        except ImportError:
            raise RuntimeError("together não instalado. pip install together")
        self.client = Together(api_key=api_key)

    def generate(self, prompt: str, model: str = "meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo", temperature: float = 0.3, max_tokens: int = 4000) -> str:
        response = self.client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content or ""

    @property
    def name(self) -> str:
        return "Together AI (SDK)"


class NineRouterProvider(AIProvider):
    """9Router local - Gateway AI com fallback automático entre 34 modelos kr/
    URL: http://localhost:20128
    Recomendado: kr/auto (fallback inteligente, muito estável)
    Alternativas: kr/claude-haiku-4.5, kr/deepseek-3.2, kr/claude-sonnet-4.5
    """
    def __init__(self, api_key: str, base_url: str = "http://localhost:20128"):
        if not REQUESTS_AVAILABLE:
            raise RuntimeError("requests não instalado. pip install requests")
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

    def generate(self, prompt: str, model: str = "kr/auto", temperature: float = 0.3, max_tokens: int = 4000) -> str:
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }
        try:
            resp = requests.post(f"{self.base_url}/v1/chat/completions", headers=self.headers, json=payload, timeout=120)
            self._handle_error(resp)
            data = resp.json()
            return data["choices"][0]["message"]["content"]
        except APIError:
            raise
        except Exception as e:
            error_msg = str(e)
            if "Connection refused" in error_msg or "Failed to establish" in error_msg:
                raise APIError(f"9Router: Servidor não encontrado em {self.base_url} (offline?)") from e
            raise APIError(f"9Router: {error_msg}") from e

    def _handle_error(self, resp):
        if resp.status_code == 401:
            raise APIError("9Router: API key inválida (401) - verifique NINEROUTER_KEY")
        elif resp.status_code == 403:
            raise APIError("9Router: Acesso negado (403)")
        elif resp.status_code == 404:
            raise APIError("9Router: Modelo/endpoint não encontrado (404)")
        elif resp.status_code == 429:
            raise APIError("9Router: Rate limit excedido (429) - aguarde alguns minutos")
        elif resp.status_code >= 500:
            raise APIError(f"9Router: Erro do servidor ({resp.status_code}) - servidor pode estar offline")
        resp.raise_for_status()

    @property
    def name(self) -> str:
        return "9Router (Local AI Gateway)"


class PromptOnlyProvider(AIProvider):
    """Modo manual - retorna o prompt para copiar/colar em qualquer IA"""
    def generate(self, prompt: str, model: str = "", temperature: float = 0.3, max_tokens: int = 4000) -> str:
        return (
            "[MODO MANUAL - Copie o prompt abaixo e cole na IA de sua preferência]\n\n"
            "=== PROMPT GERADO ===\n"
            f"{prompt}\n"
            "=== FIM DO PROMPT ===\n\n"
            "Sugestões de IAs gratuitas:\n"
            "- https://aistudio.google.com (Gemini)\n"
            "- https://chat.groq.com (Groq - rápido)\n"
            "- https://huggingface.co/chat (HuggingFace)\n"
            "- 9Router local: http://localhost:20128"
        )

    @property
    def name(self) -> str:
        return "Manual (Prompt Only)"


class AIClient:
    """Cliente unificado com múltiplos provedores"""

    PROVIDERS = {
        "9router": ("NINEROUTER_KEY", lambda k: NineRouterProvider(k, os.getenv("NINEROUTER_URL", "http://localhost:20128")), "kr/auto"),
        "groq": ("GROQ_API_KEY", GroqProvider, "openai/gpt-oss-120b"),
        "openrouter": ("OPENROUTER_API_KEY", lambda k: OpenAICompatibleProvider(k, "https://openrouter.ai/api/v1", "meta-llama/llama-3.1-70b-instruct", "OpenRouter"), "meta-llama/llama-3.1-70b-instruct"),
        "together": ("TOGETHER_API_KEY", TogetherSDKProvider, "meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo"),
        "meta": ("META_API_KEY", MetaProvider, "llama-3.1-70b-instruct"),
        "gemini": ("GEMINI_API_KEY", GeminiProvider, "gemini-1.5-flash"),
        "manual": (None, PromptOnlyProvider, ""),
    }

    AUTO_PRIORITY = ["9router", "groq", "openrouter", "together", "gemini", "meta", "manual"]

    def __init__(self, provider: str = "auto", api_key: str = None, model: str = None):
        self.provider_name = provider.lower()
        self.provider, self._resolved_provider_name = self._create_provider(provider, api_key, model)

    def _create_provider(self, provider: str, api_key: str, model: str) -> tuple[AIProvider, str]:
        provider = provider.lower()

        if provider == "auto":
            for pname in self.AUTO_PRIORITY:
                try:
                    prov, resolved = self._create_provider(pname, api_key, model)
                    return prov, resolved
                except Exception as e:
                    logger.debug(f"{pname} falhou: {e}")
                    continue
            raise ConfigurationError("Nenhum provedor disponível")

        if provider not in self.PROVIDERS:
            raise ConfigurationError(f"Provedor desconhecido: {provider}. Opções: {list(self.PROVIDERS.keys())}")

        env_var, provider_class, default_model = self.PROVIDERS[provider]

        if provider == "manual":
            return provider_class(), provider

        key = api_key or os.getenv(env_var)
        if not key:
            raise ConfigurationError(f"API key não encontrada para {provider}. Defina {env_var} ou passe --api-key")

        return provider_class(key), provider

    def generate_preparation(self, prompt: str, model: str = None, temperature: float = 0.3, max_tokens: int = 4000) -> str:
        resolved_name = getattr(self, '_resolved_provider_name', self.provider_name)
        default_model = self.PROVIDERS.get(resolved_name, (None, None, ""))[2]
        model = model or default_model
        if not model and resolved_name != "manual":
            raise ConfigurationError(f"Modelo não definido para provedor {resolved_name}")
        logger.info(f"Usando provedor: {self.provider.name} | Modelo: {model or 'N/A'}")
        return self.provider.generate(prompt, model, temperature, max_tokens)

    @classmethod
    def list_providers(cls) -> dict:
        return {name: {"env": info[0], "default_model": info[2]} for name, info in cls.PROVIDERS.items()}


def create_ai_client(provider: str = "auto", api_key: str = None, model: str = None) -> Optional[AIClient]:
    """Factory — tenta o provider pedido; se falhar, cai para manual"""
    try:
        return AIClient(provider, api_key, model)
    except Exception as e:
        logger.warning(f"Falha ao inicializar {provider}: {e}")
        logger.info("Usando modo manual (prompt para copiar/colar)")
        return AIClient("manual")