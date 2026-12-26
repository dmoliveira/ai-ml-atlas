"""Use Hugging Face Transformers to learn a synthetic masked-token rule offline."""

# %% Build a tiny vocabulary with two contexts and 24 interchangeable fillers
# Input is [start, context, filler, mask, end]. Target is 6 for 4 and 7 for 5.
from pathlib import Path
import matplotlib.pyplot as plt
import torch
from transformers import BertConfig, BertForMaskedLM

torch.manual_seed(14)
torch.set_num_threads(1)
PAD, START, MASK, END = 0, 1, 2, 3
def data(held_out):
    rows, labels = [], []
    for filler in range(8, 32):
        for context in [4, 5]:
            # Each filler appears in training. Hold out selected combinations.
            reserved = filler % 3 == 0 and context == 4 + (filler % 2)
            if reserved == held_out:
                rows.append([START, context, filler, MASK, END])
                labels.append([-100, -100, -100, context+2, -100])
    return torch.tensor(rows), torch.tensor(labels)

X, y = data(False)
test, truth = data(True)
majority = y[:, 3].mode().values
print("Train and test examples", len(X), len(test), "baseline", (truth[:, 3] == majority).float().mean().item())

# %% Train from a configuration, with no pretrained weights or tokenizer
config = BertConfig(vocab_size=32, hidden_size=32, num_hidden_layers=1,
                    num_attention_heads=4, intermediate_size=64,
                    max_position_embeddings=8, pad_token_id=PAD,
                    hidden_dropout_prob=.05, attention_probs_dropout_prob=.05)
model = BertForMaskedLM(config)
optimizer = torch.optim.AdamW(model.parameters(), lr=.004)
losses = []
for step in range(160):
    optimizer.zero_grad()
    result = model(input_ids=X, labels=y)
    result.loss.backward()
    optimizer.step()
    losses.append(result.loss.item())

# %% Score only the missing position, then ablate its informative context
model.eval()
no_context = test.clone()
no_context[:, 1] = MASK
with torch.inference_mode():
    for name, batch in [("Test", test), ("Masked context", no_context)]:
        guess = model(input_ids=batch).logits[:, 3].argmax(1)
        correct = (guess == truth[:, 3]).float()
        print(name, "predictions", guess.tolist(), "accuracy", correct.mean().item())
assert losses[-1] < losses[0]
fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
ax.plot(losses, color="#0d7876")
ax.set(xlabel="Training step", ylabel="Cross entropy", title="Only the hidden position contributes loss")
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/12.png", dpi=120)
if plt.get_backend().lower() != "agg":
    plt.show()
