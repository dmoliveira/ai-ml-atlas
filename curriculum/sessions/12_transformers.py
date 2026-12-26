from . import session, explain, worked, experiment, problem


SESSIONS = {
    "tokenization": session(
        "Learn a small set of merge rules, apply them to unseen text and quantify how tokenization affects the number of attention positions.",
        explain(
            "A tokenizer is part of the model’s input contract",
            "A tokenizer maps text to a sequence of integer IDs. Its vocabulary assigns a unique ID to each symbol the model accepts. A single word can become one token or several. A character can also occupy several bytes. Counting characters is therefore an unreliable way to estimate the number of model positions a string will use.",
            "In a simple version of byte pair encoding, begin with small symbols. Count adjacent pairs within the permitted boundaries, merge a most frequent pair and record the rule. Repeat on the updated symbols. The training counts change after each merge. During encoding, apply the learned rules in their learned order to new text.",
            "A tokenizer can also normalize characters, split text into segments and add special symbols. Those steps determine which pairs can merge and whether the original text can be recovered exactly. Keep the tokenizer files with the model. The same integer can select an unrelated embedding in a different vocabulary.",
        ),
        worked(
            "Learn two merges from a tiny corpus",
            "Train on the words low, low and lower. Start with letters. Do not merge across words. Break frequency ties by the first pair encountered when reading left to right.",
            [
                "The pair l followed by o occurs three times. The pair o followed by w also occurs three times. The other pairs occur once. The tie rule chooses l + o → lo.",
                "The updated words are [lo, w], [lo, w] and [lo, w, e, r]. The most frequent pair is now lo followed by w, so the second merge creates low.",
                "Encode lower with the learned order. Its tokens are [low, e, r]. The word glow becomes [g, low]. The prefix g was never in the training words, so this example assumes it is in the initial alphabet.",
                "Reverse the merge order at encoding time. The rule lo + w cannot fire before lo exists. The later rule creates lo, but there is no second pass. Lower now uses [lo, w, e, r].",
            ],
            "A vocabulary alone does not specify this encoding procedure. The merge order, allowed alphabet and boundary rules are also needed to reproduce it.",
        ),
        experiment(
            "Which words benefit from a learned merge?",
            "Apply the two merges to four strings. The character count is the starting length in this simplified alphabet. Compare it with the final number of tokens.",
            """def merge(tokens, pair):
    result = []
    for token in tokens:
        if result and (result[-1], token) == pair:
            result[-1] += token
        else:
            result.append(token)
    return result

for word in ["low", "lower", "glow", "owl"]:
    tokens = list(word)
    for pair in [("l", "o"), ("lo", "w")]:
        tokens = merge(tokens, pair)
    print(word, len(word), len(tokens), " ".join(tokens), sep=" | ")""",
            ("Text", "Letters", "Tokens", "Pieces"),
            [("low", 3, 1, "low"), ("lower", 5, 3, "low e r"),
             ("glow", 4, 2, "g low"), ("owl", 3, 3, "o w l")],
            "The word owl contains the same letters as low in a different order. Neither learned pair appears. A frequent sequence can become compact while another string of the same length still needs every letter.",
            "Reverse the pair list and inspect lower. Add the learned rule e + r → er after the other two. Compare the reduction in positions for lower and glow.",
        ),
        problem(
            "Budget a prompt in tokens",
            "A model accepts at most 12 positions, including two special symbols. Under the learned tokenizer, a request has four copies of lower, with no tokens for separators in this simplified example. Does it fit? How many copies fit if e + r → er is added?",
            "Reserve the two special positions before dividing by the length of one encoded word.",
            "Ten positions remain for the words. Lower takes three tokens, so four copies require 12 content positions and 14 total. Only three copies fit under the original rules.",
            "The additional merge makes lower two tokens. Five copies fit exactly with the special symbols. A dense attention score grid for the four copies would shrink from 14² to 10² entries per head if the model accepted both lengths. In a real system, changing the tokenizer also requires compatible model parameters.",
        ),
    ),
    "embeddings": session(
        "Trace a token through an embedding lookup, account for repeated gradients and show which information a sum over positions discards.",
        explain(
            "A row of parameters represents a token",
            "An embedding table has one row per vocabulary item and one column per feature. An ID selects a row. The number is an address. Tokens with consecutive IDs need not be similar. The vector learns from the prediction task and from the contexts in which that token occurs.",
            "A lookup can be written as multiplication by a one-hot row with a single one at the token ID. The product selects the corresponding embedding. In an implementation the lookup avoids constructing a mostly zero array. During backpropagation, contributions from repeated lookups add into the same parameter row.",
            "With learned absolute positions, add one position vector to each token vector. Exchanging two tokens changes their individual vectors. If you immediately sum all the resulting vectors, the order information disappears again. A later operation must use the position-specific representations to benefit from the added information.",
        ),
        worked(
            "Swap two tokens and inspect the result",
            "Token A has vector [2, 1] and token B has [−1, 3]. Position zero contributes [0, 1] and position one contributes [1, 0].",
            [
                "For A followed by B, the two representations are [2, 2] and [0, 3]. Their sum is [2, 5].",
                "For B followed by A, the representations are [−1, 4] and [3, 1]. Their sum is also [2, 5].",
                "A readout that uses only the first position sees [2, 2] in one case and [−1, 4] in the other. A sum discards that distinction because each token and position appears exactly once.",
                "The embedding table still contains just two token rows. A repeated sequence such as A, A uses the A row twice. If the two upstream gradients are [1, −1] and [2, 3], the row receives [3, 2].",
            ],
            "The table describes the input representation. Context-dependent layers can later assign different representations to the same token in different sentences.",
        ),
        experiment(
            "Which readout preserves the order?",
            "Encode four two-token sequences with the same position vectors. Compare the first representation and the sum across the two positions.",
            """table = {"A": (2, 1), "B": (-1, 3)}
positions = [(0, 1), (1, 0)]
for text in ["AB", "BA", "AA", "BB"]:
    rows = [tuple(x+y for x, y in zip(table[t], pos))
            for t, pos in zip(text, positions)]
    total = tuple(sum(col) for col in zip(*rows))
    print(text, str(rows[0]), str(total), sep=" | ")""",
            ("Text", "First vector", "Sum"),
            [("AB", "(2, 2)", "(2, 5)"), ("BA", "(-1, 4)", "(2, 5)"),
             ("AA", "(2, 2)", "(5, 3)"), ("BB", "(-1, 4)", "(-1, 7)")],
            "The first vector distinguishes AB from BA. The sum distinguishes AA from BB but gives AB and BA identical outputs. A classifier that receives only that sum must produce the same result for both orders.",
            "Use twice the first vector plus the second instead of a simple sum. Compare AB and BA. Next remove position vectors and check whether a position-dependent readout can still distinguish them.",
        ),
        problem(
            "Count parameters and update a repeated token",
            "A vocabulary has 10,000 tokens with width 128. A model also learns 256 absolute position vectors of that width. Count the parameters and the bytes required in float32. A token appears three times and receives gradients [1, 2], [−2, 3] and [0, −1] in its first two coordinates. Compute their total.",
            "The tables have different row counts. Each scalar uses four bytes. Sum the gradients for every lookup of the same row.",
            "There are 10,000 × 128 = 1,280,000 token parameters and 256 × 128 = 32,768 position parameters. The sum is 1,312,768 scalars, occupying 5,251,072 bytes before gradients or optimizer state.",
            "The first two gradient coordinates are 1 − 2 + 0 = −1 and 2 + 3 − 1 = 4. With learning rate 0.1, a simple descent step adds 0.1 to the first coordinate and subtracts 0.4 from the second. Three lookups update one shared token row.",
        ),
    ),
    "attention": session(
        "Calculate an attention output from query, key and value vectors, then explain how score scaling and temperature affect the mixture.",
        explain(
            "Three projections, two different jobs",
            "A query describes what a position is looking for. A key helps determine how strongly that position should attend to another token. A value carries the information that will be combined. A query and a key need matching widths for their dot product. A value can have a different width because it enters only after the weights have been computed.",
            "For each query, form one score per key and divide by the square root of the key width. If the coordinates of query and key are independent with zero mean and unit variance, each product has variance one. Adding d products gives variance d. Dividing by √d brings that simple model’s variance back to one. The assumption motivates the scale even though learned vectors can have other statistics.",
            "Softmax turns the scores into nonnegative weights that sum to one along the key dimension. Subtract the largest score before exponentiating. Every exponential then lies at or below one and the common factor cancels in the ratio. The resulting weighted average belongs to the convex hull of the values. Attention weights alone cannot tell you the causal importance of a token.",
        ),
        worked(
            "Compute a vector output and check its bounds",
            "Use a query q = [2, 0, 0, 0], keys k₁ = [1, 0, 0, 0], k₂ = [0, 1, 0, 0] and k₃ = [−1, 0, 0, 0]. The values are [4, 0], [0, 6] and [−2, 2].",
            [
                "The three dot products are 2, 0 and −2. The width is four, so divide by √4 = 2. The scores are 1, 0 and −1.",
                "Subtract the largest score to get 0, −1 and −2. The exponentials are about 1, 0.3679 and 0.1353. Divide each by their sum, about 1.5032, to get weights 0.6652, 0.2447 and 0.0900.",
                "The first output coordinate is 4 × 0.6652 − 2 × 0.0900 ≈ 2.481. The second is 6 × 0.2447 + 2 × 0.0900 ≈ 1.648. Use unrounded weights for the actual calculation.",
                "The first coordinate lies between −2 and 4 and the second between 0 and 6. If an implementation produces a value outside those bounds for this single mixture, inspect the normalization axis and the pairing of keys with values.",
            ],
            "For a sequence of n tokens, each query has its own row of weights. Multiplying the n × n weights by an n × 2 value matrix gives n output vectors of width two. A subsequent projection can move those outputs outside the original coordinate bounds.",
        ),
        experiment(
            "How sharply does one query select a value?",
            "Keep the keys and values fixed. Divide the scaled scores by temperature T before softmax. Predict which output approaches the first value as T falls.",
            """from math import exp, sqrt
q = [2, 0, 0, 0]
keys = [[1, 0, 0, 0], [0, 1, 0, 0], [-1, 0, 0, 0]]
values = [[4, 0], [0, 6], [-2, 2]]
for temp in [0.5, 1, 2]:
    scores = [sum(a*b for a, b in zip(q, k))
              / sqrt(len(q)) / temp for k in keys]
    weights = [exp(s-max(scores)) for s in scores]
    weights = [w/sum(weights) for w in weights]
    out = [sum(w*v for w, v in zip(weights, col))
           for col in zip(*values)]
    print(temp, f"{weights[0]:.3f}",
          *(f"{v:.3f}" for v in out), sep=" | ")""",
            ("T", "First weight", "Output 1", "Output 2"),
            [(0.5, "0.867", "3.436", "0.736"), (1, "0.665", "2.481", "1.648"),
             (2, "0.506", "1.653", "2.216")],
            "At low temperature the first key dominates. Raising the temperature narrows the differences between logits, making the mixture more uniform. In the limit of very large temperature the output approaches the average value [2/3, 8/3].",
            "Change q to [0, 0, 0, 0]. Check the output against the average at all three temperatures. Restore the query, then swap only the first and third values and explain why the first weight stays fixed.",
        ),
        problem(
            "Detect a key–value alignment bug",
            "A query produces weights [0.7, 0.2, 0.1] for scalar values [10, 0, −5]. A programmer reverses the keys but leaves the values in place. Compute both outputs. What happens if the keys and values are reversed together?",
            "Reversing the keys reverses the weights for this query. Check which value now receives the largest weight.",
            "The original output is 0.7 × 10 + 0.2 × 0 − 0.1 × 5 = 6.5. Reversing the weights alone gives 0.1 × 10 + 0.2 × 0 − 0.7 × 5 = −2.5.",
            "Reversing both keys and values preserves every pairing. The sum is still 6.5 because only the order of its terms changes. This is a useful test for unmasked attention with fixed vectors. A position-dependent mask must be reordered consistently too.",
        ),
    ),
    "causal-mask": session(
        "Combine causal and padding masks, identify a target leak and test a decoder by changing only future tokens.",
        explain(
            "Align the input with the next-token target",
            "For next-token prediction, an input row at position i uses the sequence through that position and predicts the token at i + 1. During training, the later tokens already exist in the batch. A causal mask blocks attention from earlier positions to later keys so the network can compute the whole sequence in parallel without reading those targets.",
            "For inclusive causal attention, keep key j when j ≤ i. A padding mask removes positions that contain filler. When both apply, require both conditions. Exclude masked logits from the softmax denominator. A row with no allowed key needs an explicit policy, such as skipping the query and returning zero.",
            "An entirely masked row makes ordinary softmax undefined because there is no positive mass to normalize. Padding queries also need care when computing loss. Masking a padding key and ignoring a padding target solve different problems. Check the resulting probabilities and the labels that actually contribute to the loss.",
        ),
        worked(
            "Follow the sentence through a training batch",
            "The sequence is [start, red, bike, end]. The decoder inputs are [start, red, bike, pad]. The training targets are [red, bike, end, pad]. Treat the last query and target as padding.",
            [
                "The first row sees only start and predicts red. The second sees start and red and predicts bike. The third sees all three real inputs and predicts end.",
                "The three valid rows contain 1 + 2 + 3 = 6 allowed query–key pairs. The fourth query is skipped. None of the prediction rows can attend to the padding key.",
                "If the target sequence were accidentally copied from the input, the model could learn to repeat each visible current token. The causal mask itself would still pass a triangular-shape check.",
                "If the mask mistakenly allows j = i + 1, each of the first two rows can directly read its next-token target. The third row still cannot see end because that token is only in the target array.",
            ],
            "Test the attention mask and shifted labels independently. A low training loss can result from a task that is easier than the intended prediction problem.",
        ),
        experiment(
            "Perturb the future and inspect the prefix",
            "With equal scores, a causal output is the mean of all visible values. Replace the last value by 100. Which outputs must change?",
            """before = [2, 4, 6, 8]
after = [2, 4, 6, 100]

def outputs(values, lookahead):
    return [sum(values[:i+1+lookahead]) /
            len(values[:i+1+lookahead])
            for i in range(len(values))]

a, b = outputs(before, 0), outputs(after, 0)
leaky = outputs(after, 1)
for i, (u, v, w) in enumerate(zip(a, b, leaky)):
    print(i, f"{u:g}", f"{v:g}", f"{w:g}", sep=" | ")""",
            ("Index", "Original", "Changed", "One ahead"),
            [(0, 2, 2, 3), (1, 3, 3, 4), (2, 4, 4, 28), (3, 5, 28, 28)],
            "The first three causal outputs are identical before and after the change. One-step lookahead exposes 100 at index 2 and pushes the average to 28. The final row is identical across both masks because there is no later position.",
            "Change the second value instead. List the rows that may change. Then compare two leaky runs with different last tokens to see exactly where prefix invariance fails.",
        ),
        problem(
            "Mask a batch with unequal sequence lengths",
            "Two sequences are padded to length five. The first has five real tokens and the second has three. Count the valid attention pairs when both padded queries and padded keys are excluded. What happens if the second sequence ignores padded keys but still computes the two padded query rows?",
            "A length-m sequence with inclusive causal attention has m(m + 1)/2 valid pairs. Each padded query appears after all real keys.",
            "The two real sequences contribute 15 and 6 pairs, giving 21. Two dense five-position grids hold 50 entries before masking.",
            "With padded queries left active, each of the last two rows in the second sequence can see all three real keys. That adds six pairs, making 27. Those extra outputs can be nonzero. Exclude them from subsequent pooling and from any loss on padded targets.",
        ),
    ),
    "multihead": session(
        "Trace the shapes and costs of a multi-head attention layer and distinguish projection parameters from the memory used for scores.",
        explain(
            "Split the representation into parallel views",
            "Take an input of shape B × n × d, with batch size B, n token positions and model width d. Project it into queries, keys and values. In the common equal-width design, split each projected vector into H heads of width d/H. Pair a head’s queries with the matching keys and values.",
            "Each head forms an n × n score grid for each sequence. The normalized weights multiply that head’s values to give n vectors of head width. Concatenating H such results restores width d. A final projection can mix information across heads before the residual addition.",
            "With fixed d, four dense d × d matrices account for the query, key, value and output weights. Splitting their outputs into more heads keeps this parameter count fixed. A materialized score tensor grows linearly in H and quadratically in n. The number of multiply-adds for the query–key products is proportional to Bn²d because each head becomes narrower.",
        ),
        worked(
            "Budget a dense attention layer",
            "Use B = 2, n = 256, d = 128 and H = 4. Each scalar uses two bytes. Ignore biases, gradients and temporary storage.",
            [
                "Each head has width 32. One projected tensor contains 2 × 256 × 128 = 65,536 entries. Stored as heads it has shape 2 × 4 × 256 × 32.",
                "The scores have shape 2 × 4 × 256 × 256. This is 524,288 entries, exactly 1 MiB at two bytes per scalar.",
                "The four weight matrices contain 4 × 128² = 65,536 parameters. They use 128 KiB. Increasing H from four to eight at fixed width doubles the score storage to 2 MiB while keeping those weight matrices the same size.",
                "Doubling n instead makes the score grid four times larger. The query tensor doubles in size. The projections still have the same number of learned weights.",
            ],
            "These are tensor sizes under a stated implementation. A blockwise algorithm can avoid storing all scores simultaneously. In autoregressive generation, cached keys and values are a different memory cost.",
        ),
        experiment(
            "Trade head count against sequence length",
            "Hold batch size and model width fixed. Compare the storage for one dense score tensor with the number of scalar multiplications in the query–key products.",
            """batch, width = 2, 128
for heads, n in [(4, 128), (4, 256), (8, 256), (4, 512)]:
    scores = batch * heads * n*n
    kib = scores * 2 // 1024
    products = scores * (width // heads)
    print(heads, n, kib, products, sep=" | ")""",
            ("Heads", "Tokens", "Score KiB", "Products"),
            [(4, 128, 256, 4194304), (4, 256, 1024, 16777216),
             (8, 256, 2048, 16777216), (4, 512, 4096, 67108864)],
            "The second and third rows have identical multiplication counts. The third has twice as many scores, each from a dot product half as long. The last row quadruples the second row’s arithmetic and score storage. The counts omit value aggregation and the projection layers.",
            "Change the scalar size to four bytes. Keep the same model width and test six heads. Add a divisibility check and explain why integer division alone gives an invalid layout.",
        ),
        problem(
            "Size a sequence under a memory limit",
            "A batch of four sequences uses eight heads and float32 scores. The budget for one dense score tensor is 32 MiB. Find the largest integer sequence length that fits. If you also store a separate probability tensor of the same shape in that budget, what is the largest length?",
            "One score grid takes 4 × 8 × n² × 4 bytes. Use 1 MiB = 1,048,576 bytes and round the square root down.",
            "One tensor takes 128n² bytes. The budget is 33,554,432 bytes, allowing n² ≤ 262,144. The largest length is 512.",
            "Two tensors require 256n² bytes, so n² ≤ 131,072. The square root is about 362.04. The largest integer is 362. This budget describes only the two tensors. The inputs, output and model weights need additional space.",
        ),
    ),
    "language-loss": session(
        "Compute token-level negative log likelihood and perplexity, then compare sequences without giving short examples disproportionate weight.",
        explain(
            "Score the token that actually occurred",
            "A language model assigns a conditional probability to each possible next token. For an observed sequence, multiply the conditional probabilities of the observed tokens given their prefixes to obtain the sequence probability. This product can become tiny. Taking natural logarithms turns the multiplication into a sum.",
            "Negative log likelihood charges −ln p for an observed token with probability p. A certain correct prediction costs zero. A probability near zero incurs a large penalty. Average the losses over the tokens being scored to obtain cross-entropy in nats per token. Exponentiate that average for perplexity.",
            "For a uniform distribution over k alternatives, every observed token has probability 1/k and perplexity equals k. For a general model it is a way to express the geometric mean probability on the observed sequence. Compare models on the same text, tokenizer, context and scoring convention. Different tokenizations change what one unit of loss represents.",
        ),
        worked(
            "Pool two sentences with different lengths",
            "The first sentence has one scored token with probability 1/2. The second has three scored tokens, each with probability 1/8. All other positions are ignored.",
            [
                "The sentence losses are ln 2 and 3 ln 8 = 9 ln 2. Their per-token perplexities are 2 and 8.",
                "Pooling gives total loss 10 ln 2 across four tokens. The mean loss is 2.5 ln 2 ≈ 1.733. The perplexity is 2²·⁵ ≈ 5.657.",
                "Averaging the two perplexities gives 5. Averaging their two mean losses and exponentiating gives 4. Neither computation gives each token equal influence.",
                "The correct pooled value is the weighted geometric mean of the two perplexities, 2^(1/4) × 8^(3/4). The weights are the sentence lengths divided by the total scored length.",
            ],
            "For a masked language model, scoring only masked positions answers a different question from autoregressive next-token prediction. Include the exact loss mask and denominator when reporting a language result.",
        ),
        experiment(
            "How much does a rare token cost?",
            "Three observed tokens have probability one half. Change the probability assigned to the fourth. Compare the average loss with perplexity.",
            """from math import log, exp
for p in [0.5, 0.25, 0.125, 0.001]:
    probs = [0.5, 0.5, 0.5, p]
    loss = -sum(log(x) for x in probs) / len(probs)
    print(p, f"{loss:.3f}", f"{exp(loss):.3f}", sep=" | ")""",
            ("Last p", "Nats/token", "Perplexity"),
            [(0.5, "0.693", "2.000"), (0.25, "0.866", "2.378"),
             (0.125, "1.040", "2.828"), (0.001, "2.247", "9.457")],
            "The last probability drops by a factor of 500 across the table. The total loss increases by ln(500). Dividing by four spreads the increase across the sequence. Perplexity grows by the fourth root of 500.",
            "Repeat the first probability 99 times before the rare token. Recompute the average and compare the change. Then test a probability of zero and explain why a real implementation often uses log probabilities directly.",
        ),
        problem(
            "Mask padding in a loss calculation",
            "A batch has five positions with observed-token probabilities [0.5, 0.25, 0.5, 0.01, 0.01]. Only the first three positions are real. Compute the correct perplexity. What would happen if the two padding losses were replaced with zero but the divisor stayed five?",
            "The real tokens contribute ln 2 + ln 4 + ln 2 = 4 ln 2. Count only the terms that contribute to the objective.",
            "The total is 4 ln 2 and the mean is 4 ln 2/3. The correct perplexity is 2^(4/3) ≈ 2.520. The artificial padding probabilities play no role.",
            "Dividing by five gives perplexity 2^(4/5) ≈ 1.741, an artificially lower score. If the pad losses were also included, the score would be much higher. Remove ignored positions from both the numerator and denominator.",
        ),
    ),
}
