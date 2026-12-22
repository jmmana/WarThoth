"""Loss over the answer tokens only."""


def compute_answer_loss(model, inputs: dict):
    """Compute the mean loss of the answer without building logits for the pages, which fill the GPU."""
    import torch

    labels = inputs["labels"]
    answer_length = int((labels != -100).sum())
    model_inputs = {name: value for name, value in inputs.items() if name != "labels"}
    # The token before the answer predicts its first token and the last one predicts nothing.
    logits = model(**model_inputs, logits_to_keep=answer_length + 1).logits[0, :-1]
    return torch.nn.functional.cross_entropy(logits.float(), labels[0, -answer_length:])
