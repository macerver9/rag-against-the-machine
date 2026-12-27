from transformers import (
    PreTrainedTokenizerBase,
    AutoTokenizer,
    AutoModelForCausalLM,
    PreTrainedModel,
    )
from typing import cast


MODEL_NAME = "Qwen/Qwen3-0.6B"

SYSTEM_PROMPT = """\
You are a retrieval-augmented assistant specialized in vLLM.

Answer the question using only the information provided
in the sources.

Do not invent facts, values, names, parameters or behavior.

If the sources do not contain enough information to answer,
clearly state that the information is insufficient.

Keep your answer concise, factual and directly relevant.
"""


def load_model(
) -> tuple[PreTrainedModel, PreTrainedTokenizerBase]:
    """Load the Qwen model and its tokenizer."""

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        device_map="auto",
    )

    return model, tokenizer


def build_prompt(
    question: str,
    context: str,
    tokenizer: PreTrainedTokenizerBase,
) -> str:
    """Build the conversation prompt using the model chat template."""

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": (
                f"Question:\n{question}\n\n"
                f"Sources:\n{context}"
            ),
        },
    ]

    return cast(
        str,
        tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        ),
    )
