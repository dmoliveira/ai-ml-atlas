from curriculum import L

title = "Transformers & language"
summary = "Tokenize text, inspect attention and train a miniature language model."
libraries = ["Transformers", "PyTorch", "NumPy", "Matplotlib"]
requires = [9, 11]
reading = [
    ["Vaswani et al. · Attention Is All You Need", "https://arxiv.org/abs/1706.03762"],
    ["Hugging Face · BERT", "https://huggingface.co/docs/transformers/model_doc/bert"],
    ["Hugging Face · Tokenizers", "https://huggingface.co/docs/tokenizers/index"],
]
project = "Teach a tiny transformer a grammar"
brief = "Use a small BERT model initialized from a configuration to predict a missing token in synthetic commands. Test whether word order and context, rather than a single frequent label, explain the predictions."
milestones = [
    "Encode a tiny vocabulary. Draw the position of the masked token and report the majority baseline.",
    "Train the model from scratch on CPU and graph masked-token loss. Hold back combinations of context and filler tokens.",
    "Remove the informative context at evaluation. Compare the two accuracies and state why this experiment cannot demonstrate general language understanding."
]
lessons = [
    L("tokenization", "Split text into tokens",
      "A transformer reads a sequence of token identifiers. One token can represent a word, part of a word, punctuation or bytes. The tokenization scheme determines the length of the sequence and the number of entries in the embedding table.",
      "A simplified byte pair encoding routine repeatedly merges a frequent neighboring pair using a learned order. Training learns the merge rules. Encoding new text reuses them. Real tokenizers may also normalize text, split around boundaries and reserve special symbols.",
      "one non-overlapping pair merge replaces two tokens with one",
      "Start with the characters of banana. Merging a followed by n turns [b, a, n, a, n, a] into [b, an, an, a]. The six characters now occupy four token positions.",
      """tokens = list("banana")
out, i = [], 0
while i < len(tokens):
    if tokens[i:i+2] == ['a','n']:
        out.append('an')
        i += 2
    else:
        out.append(tokens[i])
        i += 1
print(out, len(out))""",
      "Write a merge function and apply it to aaaa with pair (a, a). Compare the number of possible adjacent pairs with the number of non-overlapping merges.",
      ("Why must an existing model keep its original token-to-ID mapping?", "IDs select learned embedding rows", "Every language has the same vocabulary", "Integers automatically carry word meaning", "Changing the mapping selects different vectors for familiar text even when the model parameters stay fixed."),
      [(f"A sequence starts with {n} tokens. Applying one merge rule at {m} non-overlapping positions leaves how many?", n-m, f"Each replacement reduces length by one. Subtract {m} from {n}.") for n,m in ((20,3),(8,4),(15,6),(32,12))]),

    L("embeddings", "Look up tokens and positions",
      "Token identifiers act like addresses. Each selects a learned vector that becomes a model input. Position information helps the model distinguish the same tokens arranged in different orders. One common method adds a position vector at each location.",
      "A lookup is equivalent to selecting a row with a one-hot vector, without allocating the entire one-hot matrix. Repeated tokens use the same token row. Later layers combine surrounding tokens so the same word can acquire different contextual representations.",
      "input at position i = token_table[idᵢ] + position_table[i]",
      "Use the same token vector [2, −1] twice. Position vectors [0, 1] and [1, 0] produce [2, 0] and [3, −1]. Repetition no longer forces identical input vectors.",
      """table = [[0,0], [2,-1], [1,3]]
positions = [[0,1], [1,0]]
for i, token in enumerate([1,1]):
    print([a+b for a,b in zip(table[token], positions[i])])""",
      "Swap two different token IDs while keeping positions fixed. Compare these inputs with a bag-of-words sum that ignores order.",
      ("What happens to the embedding parameter count if a token occurs 200 times?", "Its row is reused", "It acquires 200 new rows", "The table doubles every time", "The number of rows is set by the vocabulary. Repeated occurrences can contribute multiple gradients to a shared row."),
      [(f"A vocabulary contains {v} entries, each of width {d}. How many scalars are in the token table alone?", v*d, f"Each of the {v} token rows contains {d} learned values.") for v,d in ((100,8),(64,16),(2000,32),(50,12))]),

    L("attention", "Compute scaled dot-product attention",
      "Each query asks which keys match it. A dot product scores each match. Softmax turns those scores into nonnegative weights that sum to one. The output mixes the corresponding values, which can carry information different from the keys.",
      "For independent centered unit variance components, an unscaled dot product has variance proportional to the key width. Dividing by the square root of that width keeps typical scores comparable. Subtracting the largest score before exponentiation improves numerical stability.",
      "Attention(Q,K,V) = softmax(QKᵀ / √dₖ) V",
      "Two scaled scores are 0 and ln(3). Their exponentials are 1 and 3, so the weights are 0.25 and 0.75. Value scalars 4 and 12 produce an output of 10.",
      """from math import exp, log
scores, values = [0, log(3)], [4, 12]
mass = [exp(s-max(scores)) for s in scores]
weights = [m/sum(mass) for m in mass]
print(weights, sum(w*v for w,v in zip(weights,values)))""",
      "Add 1,000 to both scores. Test the stable result, then change only the values. Explain why the attention weights remain the same in each case.",
      ("Which objects are averaged using the attention weights?", "Values", "Token IDs", "Sequence lengths", "Queries and keys determine compatibility. Values are the content combined by those compatibility weights."),
      [(f"Attention weights are 0.25 and 0.75. With scalar values {a} and {b}, what is the output?", .25*a+.75*b, f"Add a quarter of {a} to three quarters of {b}.") for a,b in ((0,8),(4,12),(8,-4),(10,2))]),

    L("causal-mask", "Stop future tokens from leaking",
      "A next token predictor must answer without looking ahead. A causal attention mask suppresses scores for future positions before softmax. During training, the entire sequence can still be processed in parallel because the mask limits which positions exchange information.",
      "With targets shifted one position forward, the query at position i may attend through i. The next token is hidden. Padding masks handle a different problem by ignoring artificial filler. A row with no valid keys needs special handling to avoid an undefined softmax.",
      "allowed(i, j) when j ≤ i     •     valid pairs = n(n + 1) / 2",
      "For four input tokens, the four rows allow 1, 2, 3 and 4 keys. That is 10 valid pairs from 16. A masked language encoder may deliberately use both directions because its target token was replaced.",
      """n = 4
mask = [[int(j <= i) for j in range(n)] for i in range(n)]
for row in mask:
    print(row)
print("Allowed pairs:", sum(map(sum, mask)))""",
      "Replace ≤ by a strict comparison. Find the all-masked row. Decide whether the targets must move when the current token is hidden.",
      ("Why mask before softmax instead of zeroing probabilities afterward?", "Valid entries should still normalize to one", "It makes all positions equally weighted", "It doubles the vocabulary", "Removing probability mass after normalization generally changes the row sum. Excluding invalid scores first normalizes over only valid keys."),
      [(f"How many query-key pairs are visible in an inclusive causal mask of length {n}?", n*(n+1)//2, f"Add the integers 1 through {n}. That is {n} × {n+1} / 2.") for n in (3,5,8,12)]),

    L("multihead", "Budget a transformer block",
      "Multi-head attention lets a layer compute several different mixtures in parallel. Each head has its own projected queries, keys and values. The resulting vectors are concatenated and projected back into the model width before the residual addition.",
      "A common block also has a positionwise feedforward network and layer normalization. A dense implementation can materialize a score grid for every head. Memory efficient attention evaluates blocks of that grid without storing the full matrix. This changes memory traffic even when the theoretical interaction count is unchanged.",
      "head width = model width / heads     •     score entries = B × H × n²",
      "With one sequence of length 128 and eight heads, a dense implementation forms 131,072 scores. At two bytes each this grid occupies 256 KiB, excluding queries, keys, values and gradients.",
      """B, H, width = 1, 8, 512
assert width % H == 0
print("Head width:", width//H)
for n in [128, 256, 512]:
    print(n, "score KiB:", B*H*n*n*2/1024)""",
      "Hold model width fixed and double the number of heads. Compare head width and score storage. Then double input length instead.",
      ("How does dense score count change when sequence length triples?", "It grows ninefold", "It triples", "It stays fixed", "Every query uses one score per key. Tripling both axes multiplies the area by nine."),
      [(f"For one sequence, {h} heads and {n} positions, how many entries are in the full attention score grids?", h*n*n, f"Each head has {n} × {n} entries. Multiply by {h}.") for h,n in ((2,8),(4,16),(8,10),(1,32))]),

    L("language-loss", "Measure language model predictions",
      "A language model assigns a distribution to the next token. Cross entropy averages the surprise of the tokens that actually occurred. Exponentiating this average gives perplexity, a useful measure when the tokenizer, target positions and evaluation data stay comparable.",
      "Compute total negative log likelihood first and divide by the number of scored tokens. Mask padding and any context-only tokens. For a masked encoder, accuracy on hidden tokens answers a different question from autoregressive perplexity. Neither measure alone tests factual reliability.",
      "perplexity = exp(−Σ log p(observed token | context) / N)",
      "Two observed tokens receive probabilities 0.5 and 0.125. Their geometric mean is 0.25. The reciprocal gives perplexity 4. Averaging their separate perplexities would give 5, a different quantity.",
      """from math import exp, log
p = [0.5, 0.125]
nll = -sum(log(x) for x in p)
print("Mean nats:", nll/len(p))
print("Perplexity:", exp(nll/len(p)))""",
      "Append a very unlikely token and compare the new result. Split the sequence into unequal pieces and recover the overall value from token counts and total losses.",
      ("Why can lower perplexity across different tokenizers be misleading?", "The unit being predicted has changed", "Perplexity ignores token probabilities", "A lower value proves higher reasoning ability", "A token might represent one character or an entire phrase. Comparable likelihoods require consistent units and scoring conditions."),
      [(f"All scored tokens receive probability 1/{k}. What is perplexity?", k, f"The mean negative log probability is ln({k}). Exponentiation returns {k}.") for k in (2,5,8,20)])
]
