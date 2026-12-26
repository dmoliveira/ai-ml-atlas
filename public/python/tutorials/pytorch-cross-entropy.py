"""Compare cross entropy on logits and on already normalized scores."""

# %% Start with two class scores
import torch
from torch.nn import CrossEntropyLoss

torch.set_num_threads(1)
logits = torch.tensor([[2.0, 0.0]], requires_grad=True)
target = torch.tensor([0], dtype=torch.long)
prob = logits.softmax(dim=1)
print(f"Class 0 probability = {prob[0, 0].item():.4f}")

# %% Compare a single normalization with a repeated one
criterion = CrossEntropyLoss()
loss = criterion(logits, target)
twice = criterion(prob, target)
print(f"From logits = {loss.item():.4f}")
print(f"From probabilities = {twice.item():.4f}")
torch.testing.assert_close(loss, -prob[0, 0].log())

# %% Check the derivative of the correct loss
loss.backward()
expected = prob.detach() - torch.tensor([[1.0, 0.0]])
torch.testing.assert_close(logits.grad, expected)
print("Gradient", [round(x, 4) for x in logits.grad[0].tolist()])
print("Sum near zero", logits.grad.sum().abs().item() < 1e-6)
