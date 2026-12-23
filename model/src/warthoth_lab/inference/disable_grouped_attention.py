"""Attention setting for GPUs such as the Kaggle T4."""


def disable_grouped_attention() -> None:
    """Make transformers repeat keys and values itself.

    PyTorch supports grouped keys only in kernels for newer GPUs. On a T4 it falls back to one whose memory grows
    with the square of the length: 10 GB for a three page invoice.
    """
    from transformers.integrations import sdpa_attention

    if not hasattr(sdpa_attention, "use_gqa_in_sdpa"):
        raise RuntimeError("This transformers version changed its attention code; check disable_grouped_attention.")
    sdpa_attention.use_gqa_in_sdpa = lambda *_arguments: False
