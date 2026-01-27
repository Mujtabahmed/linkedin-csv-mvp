import openai
import json
import hashlib
import logging
from typing import Dict, List, Any, Optional
from app.config.settings import settings
from app.db.postgres_client import postgres_client

logger = logging.getLogger(__name__)


class OpenAIClient:
    """OpenAI API client with caching and retry logic."""

    def __init__(self):
        openai.api_key = settings.OPENAI_API_KEY
        self.model = settings.OPENAI_MODEL
        self.max_tokens = settings.OPENAI_MAX_TOKENS
        self.temperature = settings.OPENAI_TEMPERATURE

    def _generate_cache_key(self, prompt: str, model: str) -> str:
        """Generate SHA256 hash for cache key."""
        content = f"{model}:{prompt}"
        return hashlib.sha256(content.encode()).hexdigest()

    def _get_cached_response(self, cache_key: str) -> Optional[Dict]:
        """Get cached LLM response."""
        if not settings.ENABLE_LLM_CACHE:
            return None

        try:
            cached = postgres_client.get_llm_cache(cache_key)
            if cached:
                logger.info(f"Cache hit for key: {cache_key[:16]}...")
                return cached.response
        except Exception as e:
            logger.warning(f"Cache lookup failed: {e}")

        return None

    def _cache_response(self, cache_key: str, prompt_type: str, input_data: Dict, response: Dict):
        """Cache LLM response."""
        if not settings.ENABLE_LLM_CACHE:
            return

        try:
            postgres_client.insert_llm_cache({
                "input_hash": cache_key,
                "model": self.model,
                "prompt_type": prompt_type,
                "input_data": input_data,
                "response": response,
            })
            logger.info(f"Cached response for key: {cache_key[:16]}...")
        except Exception as e:
            logger.warning(f"Cache insert failed: {e}")

    def complete(
        self,
        prompt: str,
        prompt_type: str = "generic",
        use_json_mode: bool = True,
        use_cache: bool = True,
    ) -> Dict[str, Any]:
        """
        Call OpenAI API with caching.

        Args:
            prompt: The prompt text
            prompt_type: Type of prompt for cache categorization
            use_json_mode: Whether to use JSON response format
            use_cache: Whether to use caching

        Returns:
            Parsed JSON response or {"error": "..."}
        """
        cache_key = self._generate_cache_key(prompt, self.model)

        # Check cache
        if use_cache:
            cached = self._get_cached_response(cache_key)
            if cached:
                return cached

        try:
            # Call OpenAI API
            response = openai.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that returns valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"} if use_json_mode else None,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
            )

            content = response.choices[0].message.content
            parsed = json.loads(content)

            # Cache response
            if use_cache:
                self._cache_response(
                    cache_key,
                    prompt_type,
                    {"prompt": prompt[:200]},  # Store truncated prompt
                    parsed
                )

            return parsed

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            return {"error": "Invalid JSON response from LLM"}
        except Exception as e:
            logger.error(f"OpenAI API call failed: {e}")
            return {"error": str(e)}

    def parse_title(self, title: str) -> Dict[str, Any]:
        """Parse job title to extract seniority, function, etc."""
        from app.utils.prompt_templates import format_title_parse_prompt

        prompt = format_title_parse_prompt(title)
        return self.complete(prompt, prompt_type="title_parse")

    def parse_titles_batch(self, titles: List[str]) -> List[Dict[str, Any]]:
        """Parse multiple titles in one API call."""
        from app.utils.prompt_templates import format_batch_title_parse_prompt

        prompt = format_batch_title_parse_prompt(titles)
        response = self.complete(prompt, prompt_type="batch_title_parse")

        if "error" in response:
            return [{"error": response["error"]} for _ in titles]

        # Response should be an array
        if isinstance(response, list):
            return response
        elif "titles" in response:
            return response["titles"]
        else:
            return [response]

    def enrich_company(self, company_name: str) -> Dict[str, Any]:
        """Enrich company information."""
        from app.utils.prompt_templates import format_company_enrich_prompt

        prompt = format_company_enrich_prompt(company_name)
        return self.complete(prompt, prompt_type="company_enrich")


# Global OpenAI client instance
openai_client = OpenAIClient()
