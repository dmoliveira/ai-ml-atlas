from math import log

from . import checkpoint, investigation, trace


STUDIES = {
    "tokenization": investigation(
        "Find why a tokenizer chooses a shorter piece first",
        (
            "An engineer implements a tokenizer by taking the longest vocabulary item that matches the beginning of each remaining string. A reference tokenizer gives different results even though the two vocabularies contain the same pieces.",
            "In this byte-pair encoding exercise, the learned merge order is part of the model. Start with characters, choose the eligible pair with the earliest rank, replace its nonoverlapping occurrences from left to right and repeat.",
            "Use the word abcd. The vocabulary contains a, b, c, d and all the merged pieces below. Treat each named piece as a single token once it is created. There are no spaces or boundary markers in this miniature example.",
        ),
        ("Rank", "Left piece", "Right piece", "Merged piece"),
        [(1, "c", "d", "cd"), (2, "b", "c", "bc"), (3, "a", "bc", "abc")],
        [
            checkpoint(
                "Apply the highest-priority eligible rule",
                "Initially the adjacent pairs are (a, b), (b, c) and (c, d). The last two share a character. The earlier rank takes priority even though its pair starts further to the right.",
                "How many tokens remain after the first merge pass?",
                3,
                "Only the c and d in the final two positions merge during this pass.",
                "The first pass produces [a, b, cd]. Three tokens remain. The b and c can no longer merge because that c is now part of cd.",
                "Frequency helped determine the rules during training. At encoding time the learned order determines which rule wins on a particular input.",
            ),
            checkpoint(
                "Test whether the longest piece is reachable",
                "The second rule needs b followed by a standalone c. The third rule needs a followed by bc. Neither can run on [a, b, cd]. Now remove the final d from the original word and restart the ranked algorithm on abc.",
                "How many tokens does the ranked algorithm produce for the shortened word abc?",
                1,
                "Without d the first rule is unavailable. Merge b with c, then look at the third rule.",
                "The shorter word becomes [a, bc] and then [abc]. It uses one token. The original four-character word still uses three tokens, [a, b, cd].",
                "The piece abc belongs to the vocabulary but cannot be formed in this context with these ranks. A vocabulary tells you which pieces exist. The rules tell you how to construct them.",
            ),
            checkpoint(
                "Compare the two token budgets",
                "The longest-prefix procedure starts at the first character and chooses the longest matching item in the vocabulary. Its first choice is abc, leaving the suffix d.",
                "How many tokens would the longest-prefix procedure return?",
                2,
                "The vocabulary contains abc as a merged piece and d as an original character.",
                "The greedy result is [abc, d]. Both procedures reconstruct the same text, but the ranked tokenizer uses three IDs and the greedy procedure uses two.",
                "A model trained with one tokenizer receives a different sequence of embeddings and positions under the other. Save the merge ranks and any preprocessing rules alongside the vocabulary.",
            ),
        ],
        (
            "Change the order of the first two rules",
            "Swap ranks one and two and tokenize abcd again. Does the ranked algorithm now agree with the greedy procedure?",
            "Merging b and c first gives [a, bc, d]. The c and d rule is now unavailable. The third rule can merge the first two tokens into abc.",
            "The result is [abc, d]. A test that only checks text reconstruction would accept both versions. A compatibility test should also compare the exact token sequence for inputs with overlapping candidates.",
        ),
        """word = "abcd"
rules = [("c", "d"), ("b", "c"), ("a", "bc")]
def ranked(text, merges):
    tokens = list(text)
    for left, right in merges:
        out, i = [], 0
        while i < len(tokens):
            if tokens[i:i+2] == [left, right]:
                out.append(left+right)
                i += 2
            else:
                out.append(tokens[i])
                i += 1
        tokens = out
    return tokens

vocab = set(word) | {a+b for a, b in rules}
suffix, greedy = word, []
while suffix:
    piece = max((p for p in vocab if suffix.startswith(p)), key=len)
    greedy.append(piece)
    suffix = suffix[len(piece):]
answers = len(ranked(word, rules[:1])), len(ranked(word[:-1], rules)), len(greedy)""",
        trace(
            "['b', 'an', 'an', 'a'] 4",
            "Use aaaa and merge (a, a). There are three adjacent candidate pairs, but only two nonoverlapping merges. The left-to-right scan produces [aa, aa]. The middle candidate shares a character with each of the two selected pairs.",
            (2, "The initial string becomes six characters. The output list starts empty and the index points at the first unprocessed character."),
            (6, "The scan tests the next two characters. At index one it finds a and n, emits an and advances by two to avoid reusing the n."),
            (9, "A nonmatching character passes through unchanged. The final a has no following n, so it becomes a single token."),
            (10, "Two pair merges each reduce the token count by one. The output contains four pieces and still joins to the original word."),
        ),
    ),
    "embeddings": investigation(
        "Backpropagate through a shared embedding table",
        (
            "A small language model uses the same table for input token vectors and output class weights. An update to one row can change the representation of a word and the score assigned to that word as a possible next token.",
            "For a hidden vector h, the output logit for token j is h · Eⱼ, where Eⱼ is that token’s row. The derivative of cross-entropy with respect to a logit is its predicted probability minus its target indicator.",
            "Use a three-token vocabulary. The hidden state is (1, 2), and the correct next token is B. For this calculation hold h fixed when finding the direct output gradient. Compute the output contribution first, then add a separate gradient from the input path.",
        ),
        ("Token", "Embedding row", "Predicted probability", "Target indicator"),
        [("A", "(0, 0)", "1/7", 0), ("B", "(ln 2, 0)", "2/7", 1),
         ("C", "(0, ln 2)", "4/7", 0)],
        [
            checkpoint(
                "Check the output scores",
                "The dot product for A is zero. The score for B is ln(2). For C the second hidden coordinate multiplies its second embedding coordinate by two.",
                "What is the unnormalized softmax mass for token C?",
                4,
                "Exponentiate the logit 2 ln(2).",
                "The mass is exp(2 ln(2)) = 4. The other masses are one and two, giving a total of seven. The probabilities therefore match the table.",
                "The model currently favors C, although B is the observed target. A learning step should increase the relative score of B under these conditions.",
            ),
            checkpoint(
                "Compute the direct gradient for B",
                "The logit derivative for B is 2/7 − 1 = −5/7. For a dot product with fixed h, the derivative of that logit with respect to the row Eᵦ is the vector h.",
                "What is the direct output gradient for the second coordinate of Eᵦ?",
                -10 / 7,
                "Multiply −5/7 by the second hidden coordinate, two.",
                "The direct gradient is −10/7 ≈ −1.429. The first coordinate receives −5/7. A gradient descent step on these terms would increase both coordinates of the B row.",
                "Even the row of A has a nonzero direct output gradient. Its probability is positive, so its logit contributes to the softmax normalization despite A being an incorrect class.",
            ),
            checkpoint(
                "Add the contribution from the input path",
                "Suppose B also occurred in the context. Backpropagation through the hidden state supplies an additional gradient of (1/7, 3/7) for its row. Both paths refer to the same parameter.",
                "What is the total gradient for the second coordinate of Eᵦ?",
                -1,
                "Add the input contribution of 3/7 to the direct output contribution of −10/7.",
                "The combined gradient is −7/7 = −1. The first coordinate’s total is −5/7 + 1/7 = −4/7. The optimizer should update the shared row once with this combined gradient.",
                "If the tables were independent, the two terms would update separate parameters. Sharing the table changes both the parameter count and the flow of learning signals.",
            ),
        ],
        (
            "Count the parameters saved by tying",
            "For a vocabulary of 30,000 tokens and width 256, how many learned scalars does sharing the input and output table save? Ignore biases.",
            "Each table holds 30,000 × 256 = 7,680,000 scalars. Separate tables require twice that count. Sharing saves one complete table.",
            "At four bytes per float32 value the saved parameter storage is 30,720,000 bytes. The output computation still needs a score for every token. Weight sharing does not by itself remove that computation.",
        ),
        """from math import exp, log

table = [(0, 0), (log(2), 0), (0, log(2))]
hidden = (1, 2)
mass = [exp(sum(a*b for a, b in zip(row, hidden))) for row in table]
target = 1
d_logit = mass[target] / sum(mass) - 1
direct = [d_logit * v for v in hidden]
from_input = [1/7, 3/7]
total = [a+b for a, b in zip(direct, from_input)]
answers = mass[2], direct[1], total[1]""",
        trace(
            "[2, 0]\n[3, -1]",
            "Use token IDs [1, 2]. The inputs are [2, 0] and [2, 3]. Swapping the IDs gives [1, 4] and [3, −1]. The bag-of-words sum of token vectors is [3, 2] in either order. Summing the position-adjusted inputs also loses the order here.",
            (2, "The first table is indexed by token ID and the second by sequence position. Their vectors have the same width so corresponding coordinates can be added."),
            (3, "The loop reads token ID one twice. The enumerate call supplies positions zero and one."),
            (4, "The first token vector [2, −1] receives [0, 1] at position zero. The second copy receives [1, 0] at position one. The output preserves two distinct vectors for the repeated token."),
        ),
    ),
    "attention": investigation(
        "Calculate what a query learns from its keys",
        (
            "A single attention head reads two locations. You know the query, the keys and the values. A useful diagnostic is to ask how the output would change if the query paid slightly more attention to the first location.",
            "For one query, compute a scaled dot product with each key and normalize the scores with softmax. The output is a weighted average of the values. The derivative with respect to a score depends on how far that value lies from the current output.",
            "Use query q = (2, 0, 0, 0), key width four and the two key–value pairs below. Each value is a scalar. Divide each query–key dot product by √4 before normalization.",
        ),
        ("Location", "Key", "Value"),
        [("First", "(ln 3, 0, 0, 0)", 8), ("Second", "(0, 1, 0, 0)", 4)],
        [
            checkpoint(
                "Scale the dot products",
                "The first key points along the first coordinate. Its dot product with q is 2 ln(3). The second key is perpendicular to the query and has dot product zero.",
                "What is the scaled score for the first location?",
                log(3),
                "Divide 2 ln(3) by two. Evaluate the natural logarithm.",
                "The first score is ln(3) ≈ 1.099. The second score is zero. Their exponentials are three and one, so the weights are 3/4 and 1/4.",
                "Skipping the scaling would give masses nine and one, producing weights 0.9 and 0.1. The scaling changes the sharpness of this distribution.",
            ),
            checkpoint(
                "Combine the values",
                "Multiply each scalar value by its own attention weight, then sum the contributions. The values are eight and four. The query and keys decide their relative weights.",
                "What is the attention output?",
                7,
                "Use 0.75 × 8 + 0.25 × 4.",
                "The output is six plus one, giving seven. This lies between the two values, closer to eight because the first key receives more attention.",
                "Changing the first value to 12 would move the output to ten without changing the weights. The key determines the match and the value determines what that location contributes.",
            ),
            checkpoint(
                "Measure the sensitivity to the first score",
                "Write the output as o = (eˢ × 8 + 4)/(eˢ + 1), where s is the first score and the second score stays zero. Differentiating gives ∂o/∂s = w₁(8 − o).",
                "What is the derivative of the output with respect to the first scaled score?",
                0.75,
                "The first weight is 0.75 and the difference between the first value and the output is one.",
                "The derivative is 0.75 × (8 − 7) = 0.75. A small positive change of 0.01 in the scaled score should raise the output by about 0.0075.",
                "The corresponding derivative for the second score is 0.25 × (4 − 7) = −0.75. Increasing both scores by the same amount leaves the output unchanged because the two derivatives cancel.",
            ),
        ],
        (
            "Test the gradient with equal values",
            "Set both values to eight and keep the query and keys unchanged. What happens to the score derivatives? What does this tell you about learning through attention?",
            "Every normalized weighted average of two eights is eight. Both score derivatives are zero because each value equals the current output.",
            "The model can still receive a gradient through the values. For this head and query, changing only the attention weights cannot change the output. Distinct values can provide a learning signal about which locations to favor.",
        ),
        """from math import exp, log, sqrt

q = [2, 0, 0, 0]
keys = [[log(3), 0, 0, 0], [0, 1, 0, 0]]
values = [8, 4]
scores = [sum(a*b for a, b in zip(q, k)) / sqrt(len(q)) for k in keys]
mass = [exp(s-max(scores)) for s in scores]
weights = [m/sum(mass) for m in mass]
output = sum(w*v for w, v in zip(weights, values))
sensitivity = weights[0] * (values[0] - output)
answers = scores[0], output, sensitivity""",
        trace(
            "[0.25, 0.75] 10.0",
            "Add 1,000 to both scores. Subtracting the maximum recovers a difference of about −ln(3) and zero. The weights stay at approximately 0.25 and 0.75. Change the values to four and 20 to get output 16. Only the scores enter the normalization.",
            (2, "The two scores are already computed. The second exceeds the first by the natural logarithm of three. The paired values are four and 12."),
            (3, "Subtracting the largest score keeps each exponential at most one. The two masses are 1/3 and one, with the same ratio as the original exponentials."),
            (5, "Normalization gives weights 1/4 and 3/4. The weighted sum is 1 + 9 = 10. The scalar example uses the same normalization as vector attention."),
        ),
    ),
    "causal-mask": investigation(
        "Pack two documents without letting them leak into each other",
        (
            "To fill a training batch, a language model places two short documents in a single sequence. A standard causal mask hides future tokens, but tokens in the second document can still attend to the first. Decide which attention entries must be removed.",
            "Each query may see its own token and earlier tokens from the same document. A blocked key receives zero probability after masking and normalization. For independent examples, the document identifier must also match.",
            "The table shows five positions in a packed sequence. Ignore padding. Each document starts with its own beginning marker. The next-token loss is computed only when the target belongs to the same document as the input.",
        ),
        ("Position", "Document", "Input token"),
        [(0, "A", "Start A"), (1, "A", "red"), (2, "A", "lamp"),
         (3, "B", "Start B"), (4, "B", "blue")],
        [
            checkpoint(
                "Count all causal pairs before blocking documents",
                "A plain causal mask has one visible key at position zero. Each subsequent position sees one more key, including its own key.",
                "How many query–key pairs are allowed across the five positions by the plain causal mask?",
                15,
                "Add the row lengths one through five.",
                "The total is 1 + 2 + 3 + 4 + 5 = 15. The last two queries can each read all three positions of document A.",
                "Nothing in the plain mask distinguishes a document boundary. The second document can exploit unrelated context even though it never sees a future token.",
            ),
            checkpoint(
                "Remove the cross-document pairs",
                "Apply the document test as well as the causal test. The first three query rows have lengths one, two and three. The first query in B can read only its own beginning marker.",
                "How many allowed pairs remain in the document-aware mask?",
                9,
                "The two queries in B now see one and two keys.",
                "There are six pairs within A and three within B, for nine total. The mask removes 2 × 3 = 6 cross-document pairs.",
                "The permitted entries form two lower-triangular blocks along the diagonal. In a dense implementation the full matrix may still be allocated even though only nine entries receive attention weight.",
            ),
            checkpoint(
                "Audit the next-token targets",
                "Shift the token sequence one position to the left to obtain potential targets. Exclude the target across the document boundary and exclude the final position, which has no following token in this example.",
                "How many positions contribute to the next-token loss?",
                3,
                "The first two positions predict red and lamp. The first position in B predicts blue.",
                "Positions zero, one and three contribute. Position two would otherwise predict the start of an unrelated document. Position four has no target. The valid count is three.",
                "Attention masking controls which inputs the model can read. Loss masking controls which outputs receive supervision. Packing independent documents requires checking both decisions.",
            ),
        ],
        (
            "Verify the mask by changing a document",
            "Replace red and lamp with other words of equal token length. Which outputs should remain unchanged under the document-aware mask? Assume deterministic evaluation and no operations that mix documents outside attention.",
            "All outputs in B should remain unchanged. The query at position three sees only its own input and position four sees only the two B positions.",
            "Compare the logits at positions three and four before and after the change. A difference would indicate a path across the boundary. In a multi-layer transformer, check every attention layer because a single unmasked layer can transmit information.",
        ),
        """documents = ["A", "A", "A", "B", "B"]
n = len(documents)
causal = [[j <= i for j in range(n)] for i in range(n)]
packed = [[allowed and documents[i] == documents[j]
           for j, allowed in enumerate(row)] for i, row in enumerate(causal)]
targets = [a == b for a, b in zip(documents, documents[1:])]
answers = sum(map(sum, causal)), sum(map(sum, packed)), sum(targets)""",
        trace(
            "[1, 0, 0, 0]\n[1, 1, 0, 0]\n[1, 1, 1, 0]\n[1, 1, 1, 1]\nAllowed pairs: 10",
            "Using j < i makes row zero entirely blocked and leaves six pairs. A softmax of all negative infinity has no defined normalizer. If the current input is hidden, revise the alignment or introduce a visible beginning token so that the prediction has exactly the prefix you intend.",
            (2, "The row index i is the query position and the column index j is the key position. Converting the comparison to an integer prints allowed pairs as ones."),
            (4, "Each row adds one visible key. The last query can use every position, while the first sees only itself."),
            (5, "The inner sums count visible keys in each row. The outer sum adds 1 + 2 + 3 + 4 to obtain ten."),
        ),
    ),
    "multihead": investigation(
        "Budget a key–value cache for autoregressive decoding",
        (
            "A decoder generates one token at a time. Recomputing the keys and values for the full prefix at each step wastes work. A cache stores those vectors for reuse. You need to know how fast it grows when the context gets longer.",
            "For this calculation, each layer stores one key vector and one value vector per token for each key–value head. The query for the next token is computed when needed. Ignore allocation overhead, model weights and temporary tensors.",
            "Use a batch of two sequences, eight decoder layers, eight query heads, 64 numbers per head and two bytes per number. Compare separate key–value heads with four query heads sharing each key–value head.",
        ),
        ("Design", "Query heads", "Key–value heads", "Context length"),
        [("Separate", 8, 8, 512), ("Grouped", 8, 2, 512)],
        [
            checkpoint(
                "Count stored values for one token",
                "In the separate design, each of eight heads stores a 64-element key and a 64-element value. Count one token from one sequence at one layer.",
                "How many scalar values does that token require in the cache for this layer?",
                1024,
                "Multiply the number of heads by the head width and by two for keys and values.",
                "The count is 8 × 64 × 2 = 1,024 scalars. At two bytes each, the layer stores 2,048 bytes for one token in one sequence.",
                "Both keys and values matter. Keys determine the scores for a future query. Values provide the vectors combined by the attention weights.",
            ),
            checkpoint(
                "Scale to a full batch and all layers",
                "Multiply the per-token byte count by 512 positions, eight layers and two sequences. Express the total in mebibytes, where one MiB is 1,048,576 bytes.",
                "How many MiB does the separate design require for the full cache?",
                16,
                "One layer for one sequence needs 512 × 2,048 bytes, exactly one MiB.",
                "The total is 2 × 8 × 512 × 2,048 = 16,777,216 bytes, or 16 MiB. Doubling the context to 1,024 would double the cache to 32 MiB.",
                "Cached key and value storage grows linearly with context length. A dense score matrix for every query in a full sequence grows quadratically because each query has a score for each key.",
            ),
            checkpoint(
                "Share keys and values across query heads",
                "The grouped design still has eight query heads, but each group of four uses the same key and value heads. Only two key heads and two value heads must be stored.",
                "How many MiB does the grouped design require for the same batch and context length?",
                4,
                "The number of stored heads falls from eight to two. All other factors stay fixed.",
                "The cache is one quarter of the original size, so it requires four MiB. Each newly generated position across the two sequences adds 8 KiB to the grouped cache.",
                "The queries can still differ within a group, so their attention distributions can differ. Sharing the key and value projections changes the architecture. Evaluate an appropriately trained model before relying on this design.",
            ),
        ],
        (
            "Find the longest supported context",
            "Suppose the cache alone can occupy at most 24 MiB. With all other dimensions fixed, what context length fits in each design?",
            "The separate design spends 16 MiB on 512 positions. A budget of 24 MiB accommodates 512 × 24/16 = 768 positions. The grouped design spends four MiB on the same length.",
            "The grouped design therefore fits 512 × 24/4 = 3,072 positions. This calculation bounds only the cache. Check the model’s supported context length and the rest of the memory budget before using the result.",
        ),
        """batch, layers, length = 2, 8, 512
width, bytes_per_scalar = 64, 2

def scalars_per_token(heads):
    return 2 * heads * width

def cache_mib(heads):
    n = batch * layers * length * scalars_per_token(heads)
    return n * bytes_per_scalar / 1024**2

answers = scalars_per_token(8), cache_mib(8), cache_mib(2)""",
        trace(
            "Head width: 64\n128 score KiB: 256.0\n256 score KiB: 1024.0\n512 score KiB: 4096.0",
            "With 16 heads and width 512 each head has width 32. At length 128, dense score storage doubles to 512 KiB. With the original eight heads and twice the length, storage quadruples to 1,024 KiB. The two changes affect different factors.",
            (2, "The batch has one sequence. The assertion checks that model width 512 can be split evenly among eight heads."),
            (3, "Each head receives 512/8 = 64 coordinates. That width determines the vector size used in each dot product."),
            (5, "The loop budgets one dense n by n score matrix per head. Each entry uses two bytes. Dividing by 1,024 reports KiB. The formula describes a materialized score tensor, not the total memory of an attention implementation."),
        ),
    ),
    "language-loss": investigation(
        "Compare language models that use different tokenizers",
        (
            "Two models assign probabilities to the same four-character string. One tokenizer splits it into four tokens and the other uses two. The model with lower per-token perplexity appears to be better. Check what happens when the unit of comparison is the original text.",
            "The chain rule multiplies the conditional probabilities assigned to a particular sequence. Its negative log probability is the sum of the negative logs. Perplexity exponentiates the average loss per token, so its unit depends on the tokenizer.",
            "Use the ASCII string abcd and the two deterministic tokenizations below. Compare the assigned canonical sequences only. Both models omit a separate end marker for this calculation.",
        ),
        ("Model", "Tokens", "Conditional probabilities"),
        [("A", "a, b, c, d", "1/2, 1/2, 1/2, 1/2"),
         ("B", "ab, cd", "1/4, 1/2")],
        [
            checkpoint(
                "Compute the token-level result for A",
                "Every observed token has conditional probability one half. A sequence of four such tokens has probability (1/2)⁴. Perplexity is the inverse of the geometric mean of these probabilities.",
                "What is model A’s per-token perplexity?",
                2,
                "The average negative log probability is ln(2). Exponentiate it.",
                "The four-token probability is 1/16 and the loss is 4 ln(2). Dividing by four gives ln(2), so perplexity is two.",
                "The token-level score is measured per character here because each token is exactly one ASCII character. Model B uses a different unit.",
            ),
            checkpoint(
                "Compute the token-level result for B",
                "B assigns probability one quarter to the first token and one half to the second given the first. The probability of this canonical sequence is one eighth.",
                "What is model B’s per-token perplexity?",
                8**0.5,
                "Take the square root of the inverse sequence probability because B uses two tokens.",
                "The perplexity is √8 ≈ 2.828. This is higher than A’s two. Yet B assigned twice as much probability to its observed token sequence as A did.",
                "B’s prediction units cover twice as much text. A comparison that treats each token as the same amount of information mixes prediction difficulty with segmentation.",
            ),
            checkpoint(
                "Normalize by the same number of bytes",
                "Use negative base-two log probability divided by the original byte count. The string has four ASCII bytes. The observed sequence for B has probability 1/8, which costs three bits.",
                "How many bits per original byte does model B assign to this sequence?",
                0.75,
                "Divide three bits by four bytes.",
                "B uses 3/4 = 0.75 bits per byte. A uses four bits over four bytes, or one bit per byte. Under this convention B gives the observed text the lower normalized loss.",
                "The calculation compares canonical encodings. If multiple token sequences can decode to the same text, the probability of that decoded string can differ from the probability of one chosen sequence.",
            ),
        ],
        (
            "Pool results across two records",
            "Model B also assigns 12 bits of loss to an eight-byte record. Compute the combined bits per byte. Why should you avoid averaging the two record scores equally?",
            "The total loss is 3 + 12 = 15 bits and the total length is 4 + 8 = 12 bytes. The combined result is 15/12 = 1.25 bits per byte.",
            "An equal-weight average of 0.75 and 1.5 gives 1.125. That weights each record equally regardless of length. For a corpus-level byte score, sum losses and lengths before dividing.",
        ),
        """from math import log2, prod

text = "abcd"
a = [0.5] * 4
b = [0.25, 0.5]

def perplexity(probabilities):
    return prod(probabilities)**(-1 / len(probabilities))

bits_b = -sum(log2(p) for p in b)
answers = perplexity(a), perplexity(b), bits_b / len(text.encode("utf-8"))""",
        trace(
            "Mean nats: 1.3862943611198906\nPerplexity: 4.0",
            "Append probability 1/64. The total loss becomes 10 ln(2) across three tokens. The perplexity is 2 raised to 10/3, about 10.079. Splitting after the first token gives losses ln(2) and 9 ln(2) over lengths one and two. Sum the losses and divide by three before exponentiating.",
            (2, "The two numbers are probabilities assigned to the observed tokens, each conditioned on its previous context."),
            (3, "The negative log probabilities are ln(2) and ln(8), so their sum is ln(16). The natural logarithm measures loss in nats."),
            (5, "The mean loss is ln(16)/2 = ln(4). Exponentiating gives perplexity four, the inverse geometric mean of the two probabilities."),
        ),
    ),
}
