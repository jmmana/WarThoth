"""Tensors of one training example."""


def build_training_inputs(processor, images: list, prompt: str, answer: str, end_token_id: int) -> dict:
    """Build model inputs whose loss covers only the answer and its end token."""
    import torch

    content = [*({"type": "image", "image": image} for image in images), {"type": "text", "text": prompt}]
    inputs = dict(processor.apply_chat_template([{"role": "user", "content": content}], tokenize=True,
                                                add_generation_prompt=True, return_dict=True, return_tensors="pt"))
    prompt_ids = inputs["input_ids"]
    answer_ids = processor.tokenizer(answer, add_special_tokens=False)["input_ids"] + [end_token_id]
    answer_ids = torch.tensor([answer_ids], dtype=prompt_ids.dtype)
    for name, value in inputs.items():
        # Masks and token types follow the text length; pixel tensors do not.
        if name != "input_ids" and value.shape == prompt_ids.shape:
            fill = torch.ones_like(answer_ids) if name == "attention_mask" else torch.zeros_like(answer_ids)
            inputs[name] = torch.cat([value, fill.to(value.dtype)], dim=1)
    inputs["input_ids"] = torch.cat([prompt_ids, answer_ids], dim=1)
    inputs["labels"] = torch.cat([torch.full_like(prompt_ids, -100), answer_ids], dim=1)
    return inputs
