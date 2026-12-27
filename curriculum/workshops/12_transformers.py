from . import workshop


WORKSHOPS = {
    "tokenization": workshop(
        "Transformers", "Budget a prompt with a local WordPiece vocabulary",
        (
            "A device accepts at most four token positions, including the two special tokens BERT adds around a sentence. The text is “Playing ball”. Test three tokenizer configurations using a vocabulary that contains play, the continuation ##ing and ball.",
            "Build a temporary vocabulary file for BertTokenizer. Compare case-sensitive tokenization, lowercasing and lowercasing with the entire word playing added to the vocabulary. The model’s embedding table would also need a row for any genuinely new token.",
            "Use encode to count the positions supplied to the model. Count the occurrences of the unknown-token ID separately. A short encoding can be misleading if one of its words has been replaced by an unknown token.",
        ),
        ("Tokenizer", "Positions used", "Unknown tokens"),
        [("Case sensitive", 4, 1), ("Lowercase pieces", 5, 0), ("Whole word", 4, 0)],
        (
            "Which configuration fits the four-position limit and represents both words without an unknown token?",
            "Count the start and end markers. Lowercasing makes the first word match either one whole entry or two pieces.",
            "Whole word",
            "With playing in the lowercase vocabulary, the encoding is [CLS], playing, ball, [SEP]. There are four positions and no unknown words.",
            "With only pieces, play and ##ing take two positions together, so the full sequence needs five. The case-sensitive tokenizer has no piece matching the uppercase P. It produces one [UNK] instead of keeping the word.",
        ),
        (
            "Replace the sentence with “Play ball”. Does adding playing still save a position?",
            "Both lowercase vocabularies contain play and ball. They both produce four positions including the markers. Vocabulary changes only save space on text where the new entries replace longer sequences of pieces.",
        ),
        """from pathlib import Path
from tempfile import TemporaryDirectory
from transformers import BertTokenizer

base = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]", "play", "##ing", "ball"]
rows = []
with TemporaryDirectory() as folder:
    path = Path(folder) / "vocab.txt"
    for name, lower, extra in [
        ("Case sensitive", False, []), ("Lowercase pieces", True, []),
        ("Whole word", True, ["playing"]),
    ]:
        path.write_text("\\n".join(base + extra), encoding="utf-8")
        tokenizer = BertTokenizer(vocab_file=str(path), do_lower_case=lower)
        ids = tokenizer.encode("Playing ball")
        rows.append((name, len(ids), ids.count(tokenizer.unk_token_id)))""",
    ),
    "embeddings": workshop(
        "PyTorch", "Control how repeated tokens contribute to an embedding update",
        (
            "A sequence contains token IDs 1, 1, 1 and 2. Give each ID a two-dimensional embedding. For a controlled gradient check, sum all the output coordinates and differentiate that scalar with respect to the embedding table.",
            "The same row is used three times for ID 1. Compare an ordinary sum, a sum with scale_grad_by_freq enabled and a mean over token positions. The frequency option divides each row’s gradient by the number of times that ID occurs in the batch.",
            "Read the gradient for the first coordinate of each of the two used rows. The second coordinate behaves identically. The table starts at zero in every run, so only the way gradients are aggregated changes.",
        ),
        ("Reduction", "Gradient at ID 1", "Gradient at ID 2"),
        [("Sum", 3, 1), ("Frequency scaling", 1, 1), ("Mean over tokens", 0.75, 0.25)],
        (
            "Which setting preserves the singleton’s unit gradient and prevents the frequent token from receiving three times as much?",
            "The unscaled sum contributes one per occurrence. Compare dividing the whole batch by four with dividing each individual row by its frequency.",
            "Frequency scaling",
            "The unscaled row gradients are three and one. Frequency scaling divides the first by three and the second by one. Both become one. A mean over positions instead divides both by four and preserves their original ratio.",
            "The setting changes how the backward pass combines repeated occurrences. The lookup values are identical before the update. With a real objective the incoming gradients can vary by position, so frequency scaling averages the contributions to a row.",
        ),
        (
            "Change the IDs to 1, 1, 2, 2. Which reductions now give both rows the same gradient?",
            "All three do. Summing gives two per row, frequency scaling gives one and averaging over the four positions gives 0.5. The equal counts remove the imbalance, but the absolute update sizes still differ.",
        ),
        """import torch
from torch import nn

ids = torch.tensor([1, 1, 1, 2])
rows = []
for name in ("Sum", "Frequency scaling", "Mean over tokens"):
    table = nn.Embedding(3, 2, scale_grad_by_freq=name == "Frequency scaling")
    with torch.no_grad():
        table.weight.zero_()
    features = table(ids)
    loss = features.sum() / (len(ids) if name == "Mean over tokens" else 1)
    loss.backward()
    first, second = table.weight.grad[1:, 0].tolist()
    rows.append((name, first, second))""",
    ),
    "attention": workshop(
        "PyTorch", "Use a gradient to recover an attention weight",
        (
            "A scalar query of one attends to two scalar keys, zero and ln(3). The associated values are two and ten. Set the score multiplier explicitly in scaled_dot_product_attention and disable dropout.",
            "At scale one the unnormalized weights are exp(0) = 1 and exp(ln(3)) = 3. Scaling the scores by two squares the ratio of the unnormalized weights. The output is the weighted sum of the two values.",
            "Differentiate the output with respect to the second value while holding the keys and query fixed. This gradient equals the weight on the second key. It tells you how much the output would move if only that value changed.",
        ),
        ("Score multiplier", "Attention output", "Second-value gradient"),
        [("Scale 0", 6, 0.5), ("Scale 1", 8, 0.75), ("Scale 2", 9.2, 0.9)],
        (
            "Which scale gives an output of eight and makes a one-unit change to the second value move the result by 0.75?",
            "Normalize the two unscaled weights by their sum, four. Then multiply the normalized weights by two and ten.",
            "Scale 1",
            "The normalized weights are 1/4 and 3/4. The output is 2/4 + 30/4 = 8. Its derivative with respect to the second value is 3/4 because that value appears only in the weighted sum.",
            "Scale zero makes the two weights equal. At scale two the weights are 1/10 and 9/10. The larger score difference concentrates the output near ten. The gradient interpretation assumes the values can change independently of the keys.",
        ),
        (
            "Add five to both keys and keep scale one. What happens to the output and the value gradient?",
            "Both exponentials gain the same factor exp(5), which cancels during normalization. The weight on the second key remains 0.75 and the output stays eight. Only differences between the scores matter here.",
        ),
        """import math
import torch
from torch.nn.functional import scaled_dot_product_attention

query = torch.ones(1, 1, 1, 1)
keys = torch.tensor([0.0, math.log(3)]).view(1, 1, 2, 1)
rows = []
for scale in (0, 1, 2):
    values = torch.tensor([2.0, 10.0], requires_grad=True)
    output = scaled_dot_product_attention(
        query, keys, values.view(1, 1, 2, 1), scale=scale, dropout_p=0.0
    )
    output.sum().backward()
    rows.append((f"Scale {scale}", output.item(), values.grad[1].item()))""",
    ),
    "causal-mask": workshop(
        "PyTorch", "Test a causal mask with a missing token in the middle",
        (
            "A sequence has values 2, 100 and 4. The middle position stands for a missing observation. Give all queries and keys zero scores so that each row averages the values of its visible positions.",
            "In scaled_dot_product_attention a Boolean True in attn_mask permits a query to see a key. The lower triangle restricts attention to the current and earlier positions. Expand the valid-key mask to the same three-by-three shape so that every row excludes the missing key.",
            "Inspect the outputs at the first and last positions. The first should see two alone. The last should average two and four. The middle query is ignored when evaluating the result.",
        ),
        ("Mask", "First output", "Last output"),
        [("Causal only", 2, 35.3333), ("Valid keys only", 3, 3), ("Both masks", 2, 3)],
        (
            "Which mask prevents both future information and the missing observation from reaching the two valid queries?",
            "The last query exposes the missing-key problem. The first query exposes access to a future value.",
            "Both masks",
            "Intersect the two allowed sets with a Boolean AND. The first query sees the first key alone, giving two. The last query sees the first and last keys, giving (2 + 4)/2 = 3.",
            "The causal mask alone lets the last query average all three values, including 100. The valid-key mask alone lets the first query see four from the future. Check the Boolean convention of the particular API before transferring a mask.",
        ),
        (
            "Change the last value from four to ten. What should remain invariant under the combined mask?",
            "The first output stays two. The last becomes (2 + 10)/2 = 6. Changing only future values is a direct way to test whether an earlier prediction can see information that should be unavailable.",
        ),
        """import torch
from torch.nn.functional import scaled_dot_product_attention

scores = torch.zeros(1, 1, 3, 1)
values = torch.tensor([2.0, 100.0, 4.0]).view(1, 1, 3, 1)
causal = torch.ones(3, 3, dtype=torch.bool).tril()
valid = torch.tensor([True, False, True]).expand_as(causal)
rows = []
for name, mask in [
    ("Causal only", causal), ("Valid keys only", valid), ("Both masks", causal & valid),
]:
    result = scaled_dot_product_attention(scores, scores, values, attn_mask=mask)
    rows.append((name, result[0, 0, 0, 0].item(), result[0, 0, 2, 0].item()))""",
    ),
    "multihead": workshop(
        "PyTorch", "Measure per-head attention maps in cross-attention",
        (
            "Two sequences each contain five queries. Each query can attend to eight memory positions. Keep the model width at twelve and split that width across one, three or six heads.",
            "Build a MultiheadAttention layer with batch_first=True and no biases. Its query, key, value and output projections each have twelve input and twelve output dimensions. Splitting the projections into heads changes the width of each head.",
            "Request individual attention weights with average_attn_weights=False. Their shape is (batch, heads, queries, keys). Measure the number of entries returned for inspection and the number of trainable parameters. The returned tensor is only one part of the layer’s memory use.",
        ),
        ("Heads", "Parameters", "Returned weights"),
        [("1 head", 576, 80), ("3 heads", 576, 240), ("6 heads", 576, 480)],
        (
            "Which is the largest head count that returns at most 300 attention weights for this batch?",
            "Each head contributes 2 × 5 × 8 weights. Its width must also divide the model width evenly.",
            "3 heads",
            "With three heads the per-head width is four and the returned tensor has 2 × 3 × 5 × 8 = 240 entries. Six heads need 480. All three arrangements use 4 × 12 × 12 = 576 projection coefficients.",
            "You can increase the number of returned attention values without increasing the number of parameters. This example uses cross-attention, so the number of query positions differs from the number of key positions.",
        ),
        (
            "Set average_attn_weights=True. How many entries come back for six heads? What information is lost?",
            "The result has shape (2, 5, 8), giving 80 values. Each entry averages the six head-specific weights. The mean can hide two heads that focus on entirely different memory positions.",
        ),
        """import torch
from torch import nn

queries = torch.zeros(2, 5, 12)
memory = torch.zeros(2, 8, 12)
rows = []
for heads in (1, 3, 6):
    layer = nn.MultiheadAttention(12, heads, bias=False, batch_first=True)
    output, weights = layer(queries, memory, memory, average_attn_weights=False)
    assert output.shape == queries.shape
    count = sum(p.numel() for p in layer.parameters())
    name = "1 head" if heads == 1 else f"{heads} heads"
    rows.append((name, count, weights.numel()))""",
    ),
    "language-loss": workshop(
        "Transformers", "Check which positions contribute to a masked language loss",
        (
            "A miniature BERT input contains a start marker, a masked word, an end marker and padding. The vocabulary has eight entries. The training objective is to predict just the masked word, whose original ID is six.",
            "Set every parameter of BertForMaskedLM to zero for a transparent baseline. All logits are zero and softmax gives probability 1/8 to every vocabulary entry. An attention mask hides the padding key. The labels tensor decides which positions contribute to the loss.",
            "Compare labeling all four positions, only the three nonpadding positions and only the masked position. A label of −100 tells the loss to skip that position. The model reports the mean over the remaining positions.",
        ),
        ("Labels scored", "Positions counted", "Mean loss (nats)"),
        [("All positions", 4, 2.0794), ("Exclude padding", 3, 2.0794), ("Masked only", 1, 2.0794)],
        (
            "Which labeling makes the training signal come only from recovering the hidden word?",
            "Inspect the labels rather than the attention mask. All three runs use exactly the same attention mask.",
            "Masked only",
            "The labels are −100, 6, −100 and −100. Only ID six is scored. The mean negative log likelihood is −ln(1/8) ≈ 2.0794, which corresponds to perplexity eight.",
            "The other two runs give the same mean because every token has probability 1/8 in this baseline. They would also reward predicting visible markers. Counting scored positions catches a mistake that this loss value hides.",
        ),
        (
            "For the all-position run, compute the total negative log likelihood. Why is the mean still unchanged?",
            "Four equal contributions give 4 ln(8) ≈ 8.3178. Dividing by four returns ln(8). With a trained model, different positions can have very different probabilities, so changing which labels count can also change the mean.",
        ),
        """import torch
from transformers import BertConfig, BertForMaskedLM

config = BertConfig(vocab_size=8, hidden_size=8, num_hidden_layers=1,
                    num_attention_heads=2, intermediate_size=16)
model = BertForMaskedLM(config).eval()
ids = torch.tensor([[1, 2, 3, 0]])
attention = torch.tensor([[1, 1, 1, 0]])
rows = []
with torch.no_grad():
    for parameter in model.parameters():
        parameter.zero_()
    for name, target in [
        ("All positions", [1, 6, 3, 0]), ("Exclude padding", [1, 6, 3, -100]),
        ("Masked only", [-100, 6, -100, -100]),
    ]:
        labels = torch.tensor([target])
        loss = model(input_ids=ids, attention_mask=attention, labels=labels).loss
        rows.append((name, (labels != -100).sum().item(), loss.item()))""",
    ),
}
