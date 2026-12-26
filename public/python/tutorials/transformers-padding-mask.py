"""Keep a pooled BERT representation stable when right padding changes."""

# %% Build a tiny untrained encoder without a model download
import torch
from transformers import BertConfig, BertModel

torch.manual_seed(17)
torch.set_num_threads(1)
config = BertConfig(vocab_size=16, hidden_size=12, num_hidden_layers=1,
                    num_attention_heads=3, intermediate_size=24,
                    max_position_embeddings=12, pad_token_id=0)
model = BertModel(config).eval()
tokens = torch.tensor([[1, 4, 8, 2]])
padded = torch.tensor([[1, 4, 8, 2, 0, 0]])
print("Keep mask", padded.ne(0).int().tolist())

# %% Test the kept positions after attention
@torch.inference_mode()
def encode(ids):
    mask = ids.ne(config.pad_token_id)
    states = model(input_ids=ids, attention_mask=mask).last_hidden_state
    return states, mask

short, _ = encode(tokens)
long, keep = encode(padded)
print("Padded shape", tuple(long.shape))
torch.testing.assert_close(short, long[:, :4], atol=1e-5, rtol=1e-5)

# %% Exclude padded outputs from the average
weights = keep.unsqueeze(-1)
pooled = (long * weights).sum(1) / weights.sum(1).clamp_min(1)
reference = short.mean(1)
print("Plain mean agrees", torch.allclose(long.mean(1), reference, atol=1e-5))
print("Masked mean agrees", torch.allclose(pooled, reference, atol=1e-5))
torch.testing.assert_close(pooled, reference, atol=1e-5, rtol=1e-5)
