import os

import numpy as np
import torch
from grading import require

device = os.getenv("LEARN_GPU", "cpu")
if device == "cuda" and not torch.cuda.is_available():
    raise RuntimeError("No CUDA device in this PyTorch installation")
EVIDENCE = {"torch": str(torch.__version__), "device": device}
QUIZ = [
    ("CPU 侧原数组随后被覆盖，要求快照中几个元素改变？", 0, "区分复制与共享。", "检查负步幅切片。"),
    ("反传权重从 1 改成 −2，非零梯度变为几倍？", -2, "损失本身不变。", "查梯度累积。"),
    (
        "整批重复两次，按权重和平均的梯度是原来的几倍？",
        1,
        "分子分母同步变化。",
        "解释零权重样本的作用。",
    ),
]
MUTANTS = [
    (
        1,
        "    return torch.tensor(x.copy(), device=device, dtype=torch.float64)\n",
        "    return torch.tensor(x[::-1].copy(), device=device, dtype=torch.float64)\n",
    ),
    (
        2,
        "    loss.backward(loss.new_tensor(weight))\n",
        "    loss.backward(loss.new_tensor(1.0))\n",
    ),
    (
        3,
        "    return torch.stack([gradient, gradient / len(w), gradient / weights.sum()])\n",
        "    return torch.stack([gradient, gradient / len(w), gradient / len(w)])\n",
    ),
]


def check(answer, level, variant, seed, tmp):
    rng = np.random.default_rng(seed)
    x = np.array([1.0, -2.0, 0.25, 0.5, 3.0] if variant else [1.0, 0.25, 2.0])
    y = rng.integers(-8, 9, len(x)).astype(float) / 8
    a = -2.0 if variant else 3.0

    def validate(v, expected):
        require(
            isinstance(v, torch.Tensor) and v.dtype == torch.float64 and v.device.type == device,
            "dtype/device",
        )
        arr = v.detach().cpu().numpy()
        require(
            arr.shape == np.shape(expected) and np.allclose(arr, expected, atol=1e-9, rtol=0),
            "value or reduction",
        )

    if level == 1:
        v = x[::-1] if variant else x
        ref = v.copy()
        t = answer.solve1(v, device)
        x.fill(19)
        validate(t, ref)
    elif level == 2:
        for w in (1.0, -2.0, 0.0):
            loss, grad = answer.solve2(x.copy(), y.copy(), a, w, device)
            validate(loss, np.dot(a * x - y, a * x - y) / 2)
            validate(grad, w * np.dot(a * x - y, x))
    else:
        for ids in [np.arange(len(x)), rng.permutation(len(x)), np.tile(np.arange(len(x)), 2)]:
            weights = np.where(ids == 0, 0.0, 4.0 + ids)
            gx = np.dot(weights, (a * x[ids] - y[ids]) * x[ids])
            validate(
                answer.solve3(x[ids], y[ids], weights.copy(), a, device),
                [gx, gx / len(ids), gx / weights.sum()],
            )
