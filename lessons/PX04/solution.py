import torch


def solve1(x, device):
    return torch.tensor(x.copy(), device=device, dtype=torch.float64)


def solve2(x, y, a, weight, device):
    t = torch.tensor(a, dtype=torch.float64, device=device, requires_grad=True)
    loss = (t * solve1(x, device) - solve1(y, device)).square().sum() / 2
    loss.backward(loss.new_tensor(weight))
    return loss.detach(), t.grad


def solve3(x, y, w, a, device):
    t = torch.tensor(a, dtype=torch.float64, device=device, requires_grad=True)
    weights = solve1(w, device)
    loss = (weights * (t * solve1(x, device) - solve1(y, device)).square()).sum() / 2
    (gradient,) = torch.autograd.grad(loss, t)
    return torch.stack([gradient, gradient / len(w), gradient / weights.sum()])
