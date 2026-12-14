"""Step 6: grounded answer generation through the Groq API."""
import os

from src.config import FALLBACK_MESSAGE, GROQ_MODEL


class LLMError(Exception):
    """Raised when the LLM cannot be reached or returns nothing usable."""


SYSTEM_PROMPT = (
    "You are a college FAQ assistant. Answer using only the retrieved context. "
    f'If the context does not contain the answer, say: "{FALLBACK_MESSAGE}" '
    "Do not invent facts. Do not use general knowledge, do not assume missing details, "
    "and do not add information that is not in the context. Keep the answer short and clear."
)


def build_user_prompt(question: str, contexts) -> str:
    blocks = [f"[Record {c['source_id']}]\n{c['text']}" for c in contexts]
    return (
        "Retrieved context:\n\n"
        + "\n\n".join(blocks)
        + f"\n\nQuestion: {question}\n\n"
        "Answer using only the retrieved context above. "
        f'If the context does not contain the answer, reply exactly: "{FALLBACK_MESSAGE}"'
    )


class GroqLLM:
    def __init__(self, model: str = GROQ_MODEL, api_key: str | None = None):
        self.model = model
        self.api_key = api_key or os.getenv("GROQ_API_KEY")

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def generate(self, question: str, contexts) -> str:
        if not self.is_configured:
            raise LLMError("GROQ_API_KEY is not set. Add it to your .env file (see .env.example).")

        from groq import Groq

        extra = {}
        if "gpt-oss" in self.model:
            # gpt-oss models are reasoning models; keep reasoning short so the answer isn't cut off.
            extra["extra_body"] = {"reasoning_effort": "low"}

        try:
            client = Groq(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": build_user_prompt(question, contexts)},
                ],
                temperature=0,
                max_tokens=1500,
                **extra,
            )
        except Exception as exc:  # network, auth, rate limit, model errors
            if "model_not_found" in str(exc):
                raise LLMError(
                    f"Groq model '{self.model}' is not available. Set GROQ_MODEL in .env to a current "
                    "model listed at https://console.groq.com/docs/models (e.g. openai/gpt-oss-20b)."
                ) from exc
            raise LLMError(f"Groq API request failed: {exc}") from exc

        text = (response.choices[0].message.content or "").strip()
        if not text:
            raise LLMError("The LLM returned an empty response.")
        return text