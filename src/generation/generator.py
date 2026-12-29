import torch

from transformers.generation import GenerationMixin
from transformers import (
    PreTrainedTokenizerBase,
    AutoTokenizer,
    AutoModelForCausalLM,
    PreTrainedModel,
    )
from typing import cast, Protocol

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


def generate_answer(
    prompt: str,
    model: GenerationMixin,
    tokenizer: PreTrainedTokenizerBase,
) -> str:
    """Generate an answer using the loaded language model."""

    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        add_special_tokens=False,
    )

    inputs = inputs.to(model.device)

    prompt_length = inputs["input_ids"].shape[-1]

    reveal_type(model.generate)
    reveal_type(inputs)

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=200,
        )

    answer_ids = outputs[0][prompt_length:]

    answer = cast(
        str,
        tokenizer.decode(
            answer_ids,
            skip_special_tokens=True,
        ),
    )

    return answer.strip()
