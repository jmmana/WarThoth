"""Loss of the current adapter on documents it does not learn from."""


def compute_validation_loss(model, batches, device: str, world: int) -> float | None:
    """Average the loss of the prepared inputs of every GPU, leaving the model ready to keep training."""
    import torch

    from .compute_answer_loss import compute_answer_loss

    totals = torch.zeros(2, device=device)
    model.eval()
    with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16, enabled=device.startswith("cuda")):
        for inputs in batches:
            loss = compute_answer_loss(model, {name: value.to(device) for name, value in inputs.items()})
            totals += torch.stack([loss.float(), torch.ones((), device=device)])
    model.train()
    if world > 1:
        torch.distributed.all_reduce(totals)
    return round(float(totals[0] / totals[1]), 4) if totals[1] > 0 else None
