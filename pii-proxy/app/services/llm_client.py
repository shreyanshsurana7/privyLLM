import os
import httpx
from typing import Optional


async def query_llm(prompt: str, model: str = 'llama3') -> str:
    """
    Query an external LLM API (Ollama or OpenAI compatible).
    Returns the generated text or raises an exception on error.
    """
    base_url = os.getenv("LLM_BASE_URL", "http://localhost:11434")
    api_key = os.getenv("OPENAI_API_KEY")  # Only needed for OpenAI

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            if "openai" in base_url.lower() or api_key:
                # OpenAI API format
                headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
                data = {
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 1000
                }
                response = await client.post(
                    f"{base_url}/chat/completions",
                    json=data,
                    headers=headers
                )
                response.raise_for_status()
                result = response.json()
                return result["choices"][0]["message"]["content"]
            else:
                # Ollama API format
                data = {
                    "model": model,
                    "prompt": prompt,
                    "stream": False
                }
                response = await client.post(
                    f"{base_url}/api/generate",
                    json=data
                )
                response.raise_for_status()
                result = response.json()
                return result["response"]
        except httpx.HTTPStatusError as e:
            raise Exception(f"HTTP error: {e.response.status_code} - {e.response.text}")
        except httpx.RequestError as e:
            raise Exception(f"Request error: {str(e)}")
        except Exception as e:
            raise Exception(f"Unexpected error: {str(e)}")