"""Attention setting for bfloat16 models on GPUs without native bfloat16, such as the Kaggle T4."""


def run_attention_in_float32() -> None:
    """Compute only the attention step in float32 and return it in bfloat16.

    PyTorch has no compact attention kernel for bfloat16 on a T4. The one it falls back to needs 4 GB for a page of
    8,000 image patches, and half the pages of the first teacher trial ran out of memory.
    """
    import torch
    functional = torch.nn.functional
    if getattr(functional.scaled_dot_product_attention, "is_widened", False):
        return
    compute_attention = functional.scaled_dot_product_attention

    def compute_wide_attention(query, key, value, attn_mask=None, *arguments, **options):
        """Widen bfloat16 inputs and leave every other type as it was."""
        if query.dtype != torch.bfloat16:
            return compute_attention(query, key, value, attn_mask, *arguments, **options)
        if attn_mask is not None and attn_mask.is_floating_point():
            attn_mask = attn_mask.float()
        return compute_attention(query.float(), key.float(), value.float(), attn_mask, *arguments, **options).to(
            query.dtype)

    compute_wide_attention.is_widened = True
    functional.scaled_dot_product_attention = compute_wide_attention
