"""Deep learning decisions and small examples students can check by hand."""
from . import topic

NETWORKS = {
    "neuron": topic(
        "Artificial neuron", "activation rectified linear unit ReLU linear layers MLP multilayer perceptron",
        "A neuron combines weighted inputs with a bias and an activation function. ReLU passes positive values through and maps negative values to zero.",
        "Two dense layers compute 2x + 1 and then 3 times their input minus 4. A student expects the stack to bend around a nonlinear boundary.",
        "Insert a nonlinear activation between the two maps.", "Widen both layers and keep only affine operations.",
        "Composition gives 3(2x + 1) − 4 = 6x − 1. Any finite stack of affine maps collapses to one affine map. A ReLU after the first map can introduce a change of slope where 2x + 1 crosses zero.",
        "matrix-maps"),
    "network-shapes": topic(
        "Neural network parameters", "tensor shapes dense layer batch size weights biases activations",
        "A dense layer shares weights and biases across a batch. Changing batch size changes activation storage while leaving the learned parameter count fixed.",
        "A dense layer with 8 inputs and 4 outputs including a bias per output is applied to 32 examples. An estimate budgets 1,152 separate learned values.",
        "Count one 8 × 4 weight matrix and four biases.", "Count a new weight matrix for every example.",
        "The layer has 32 weights and 4 biases, for 36 parameters. Its output holds 32 × 4 = 128 activations. Returning to a batch of one changes the output shape but loads exactly the same weights.",
        "multihead"),
    "backprop": topic(
        "Backpropagation", "reverse mode autodiff chain rule computational graph derivatives",
        "Backpropagation applies the chain rule in reverse through a computation graph. Contributions from every path to a shared parameter must be added.",
        "A graph computes y = w² + 3w. A debugger reports a derivative of 4 at w = 2 because it follows only the squared branch.",
        "Accumulate both paths into the gradient for w.", "Multiply the two branch derivatives together.",
        "The two parallel contributions are 2w and 3, totaling 7 at w = 2. Multiplication applies along a chain of composed operations. A small centered perturbation of w checks the complete graph.",
        "derivatives"),
    "minibatches": topic(
        "Mini-batch gradient descent", "SGD loss reduction mean batch sampling update",
        "A mini-batch update estimates a training gradient from a subset of examples. Averaging gradients keeps a duplicated batch on the same scale.",
        "A training script averages the mean loss of a full batch of 8 and a final batch of 2. Their means are 1 and 6, so it reports an epoch loss of 3.5 per example.",
        "Weight each loss by the number of examples it summarizes.", "Give each batch a 50% share of the average.",
        "The summed loss is 8 × 1 + 2 × 6 = 20 over 10 examples. The per-example mean is 2. Giving the final batch equal influence would weight each of its examples four times as heavily.",
        "macro-micro"),
    "momentum": topic(
        "Optimizer momentum", "velocity exponential moving average SGD learning rate",
        "Momentum carries information from earlier gradients into the next optimizer step. A zero gradient can still produce a nonzero update.",
        "With v_new = 0.9v + g, the old velocity is 2 and the next gradient is 0. A training log marks any parameter change as an error.",
        "Use the decayed velocity 1.8 in the update.", "Reset the velocity whenever the gradient reaches zero.",
        "Subtracting 0.1 times the new velocity changes the parameter by −0.18. The optimizer retains state beyond the parameters. Resuming from weights alone can therefore change the next training step.",
        "reproduction"),
    "dropout": topic(
        "Dropout", "PyTorch train eval inference scaling regularization",
        "Inverted dropout randomly zeros activations during training and scales retained values. Standard evaluation passes the activations through unchanged.",
        "A PyTorch layer uses dropout probability 0.25. At evaluation the programmer manually multiplies every output by 0.75 after calling eval().",
        "Remove the extra multiplication during evaluation.", "Apply the same multiplication twice for deeper layers.",
        "During training a retained activation of 6 becomes 6/0.75 = 8. Its expectation is 0.75 × 8 = 6. In evaluation mode the ordinary dropout layer already returns 6. The extra scaling would produce 4.5.",
        "reproduction"),
}

VISION = {
    "pixel-tensors": topic(
        "Image tensor layout", "RGB NCHW NHWC transpose permute channels pixels",
        "An image tensor stores axes for height, width and channels, often with a batch axis. Changing the order of axes requires a permutation.",
        "A row contains two RGB pixels, [1, 2, 3] and [4, 5, 6]. A direct reshape into three color rows puts 1 and 2 into the red channel.",
        "Move the channel axis before the pixel axis.", "Keep the reshape because it preserves all six numbers.",
        "Red should be [1, 4], green [2, 5] and blue [3, 6]. A reshape preserves the flattened order, so it can produce a plausible shape with the wrong meaning. Inspect a known pixel after a layout change.",
        "matrix-maps"),
    "convolution": topic(
        "Convolution filters", "CNN kernel cross correlation feature map edge detector",
        "A convolutional layer slides learned filters over local patches. PyTorch Conv2d uses cross-correlation, retaining the filter’s spatial order.",
        "A hand calculation on the patch [2, 5] and weights [−1, 1] gives −3. The stored neural network filter gives +3 with zero bias.",
        "Apply the stored weights in their original order.", "Reverse the patch and retain the same weights.",
        "Cross-correlation gives −1 × 2 + 1 × 5 = 3. Flipping the kernel as in mathematical convolution gives the opposite sign for this asymmetric filter. Symmetric filters can mask the convention difference.",
        "frequencies"),
    "stride-padding": topic(
        "Stride and padding", "convolution output size spatial resolution dilation kernel",
        "Stride is the spacing between filter placements. Padding extends input boundaries and can change the size of the resulting feature map.",
        "A length-8 input is scanned with a width-3 filter, stride 2, no padding and unit dilation. A student counts starts at 0, 2, 4 and 6.",
        "Keep only starts 0, 2 and 4.", "Count the incomplete final patch as a full one.",
        "The patch starting at 6 would need indices 6, 7 and 8. Index 8 is outside the input. With no padding and a floor-based convolution the output length is floor((8 − 3)/2) + 1 = 3.",
        "pooling"),
    "pooling": topic(
        "Receptive field", "max pooling average downsampling receptive field size",
        "A receptive field is the region of the input that can affect an output. Pooling and stride change how neighboring regions overlap.",
        "Two width-3, stride-1 filters are stacked with no dilation. A report says one interior output sees nine distinct input positions along the line.",
        "Count the union of the three overlapping windows.", "Multiply the two kernel widths.",
        "The second filter uses three adjacent first-layer outputs. Those use input positions 0–2, 1–3 and 2–4. Nine paths reach only five distinct positions. Larger early strides would change this count.",
        "stride-padding"),
    "augmentation": topic(
        "Data augmentation", "image transformation invariance label preservation train test",
        "Data augmentation generates training variants. A transformation is useful only when its effect on the target matches the task.",
        "An arrow classifier has separate left and right labels. Images are mirrored during training and retain their original label.",
        "Swap left and right labels after a horizontal flip.", "Increase the number of mirrored examples with unchanged labels.",
        "An image of a left arrow becomes a right arrow after the flip. This task requires the output to change predictably with the input. Reusing the old label creates contradictory supervision.",
        "rows-and-labels"),
    "overlap": topic(
        "Intersection over union", "IoU Jaccard segmentation Dice pixel masks overlap",
        "Intersection over union (IoU) measures overlap between predicted and reference masks. It divides shared foreground area by their combined foreground area.",
        "A 1,000-pixel image has 10 foreground pixels. Predicting background everywhere yields 99% pixel accuracy. The team concludes the mask is useful.",
        "Measure foreground IoU and inspect missed objects.", "Add more background pixels to confirm the high accuracy.",
        "The foreground intersection is empty while the union has 10 pixels, giving IoU 0. Adding background changes accuracy but leaves this overlap unchanged. Specify separately how you handle two empty masks.",
        "confusion"),
}

SEQUENCES = {
    "time-windows": topic(
        "Forecast window", "time series lag lookback horizon sliding windows leakage",
        "A forecast window selects historical observations available at an issue time. The forecast horizon says how far ahead the target lies.",
        "An hourly forecast issued at 10:00 uses a centered three-hour average with readings from 09:00, 10:00 and 11:00 to predict 11:00.",
        "Use the latest three available readings at the issue time.", "Keep the centered average but shift the row label.",
        "The average contains the answer. If observations arrive immediately, the three usable times are 08:00, 09:00 and 10:00. With a reporting delay the last available reading may be earlier still.",
        "honest-splits"),
    "seasonality": topic(
        "Seasonal naive forecast", "seasonality lag seasonal baseline periodicity",
        "A seasonal naive forecast repeats the most recent observation from the same phase of a cycle. It is a useful baseline for repeating patterns.",
        "A service has a seven-day pattern. An eight-day forecast made on Sunday uses the observed value from tomorrow to predict the following Monday.",
        "Use the most recent Monday known at issue time.", "Use tomorrow’s reading because it is exactly one week before the target.",
        "A fixed forecast cannot see tomorrow’s value. For a target eight days ahead, step back two full weeks from the target to the preceding observed Monday. Repeated one-day forecasts would have a different information set.",
        "rolling-origin"),
    "frequencies": topic(
        "Aliasing", "sampling theorem Nyquist FFT signal processing Fourier frequency",
        "Aliasing occurs when different continuous signals give the same samples. A sampled spectrum alone cannot separate those original signals.",
        "A device samples a cosine at 10 Hz and records a 3 Hz component. An engineer concludes that the input could not have been a 7 Hz cosine.",
        "Compare the two cosines at the actual sampling times.", "Collect more samples at the same rate to guarantee a distinction.",
        "For integer n, cos(2π × 7n/10) = cos(2πn − 2π × 3n/10) = cos(2π × 3n/10). These zero-phase signals agree at every sample. A higher rate or appropriate filtering before sampling addresses the ambiguity.",
        "stride-padding"),
    "rolling-origin": topic(
        "Rolling-origin evaluation", "backtesting walk forward time series cross validation temporal split",
        "Rolling-origin evaluation repeats a forecast from successive dates. Each run must respect the data and update schedule available on that date.",
        "A deployed model is refitted once a month. Its historical simulation retrains every morning and uses yesterday’s final labels immediately.",
        "Match the monthly refits and actual label delays.", "Keep daily refits because the test dates remain chronological.",
        "A chronological split prevents only some forms of leakage. Daily refits can use information the monthly model lacks. Recreate the deployment calendar and compare more frequent updates as a separate intervention.",
        "reproduction"),
    "recurrent-state": topic(
        "Recurrent neural network", "RNN hidden state recurrence stateful sequence",
        "A recurrent neural network (RNN) updates a hidden state using the current input and previous state. The order and boundaries of sequences matter.",
        "Two independent machines share one running state. After the first stream ends at state 10, the second reports its first input of 0 but starts with an output of 5.",
        "Reset state at the machine boundary.", "Shuffle the two streams before passing them through the same state.",
        "For h = 0.5 × previous + input, the first output is 5 only because a different machine left state behind. Start each independent stream from the intended initial state, or maintain one state per machine.",
        "state-space"),
    "gated-memory": topic(
        "Gated recurrent unit", "GRU update gate reset gate memory sequence model",
        "A gated recurrent unit (GRU) learns how much hidden state to keep and how much candidate information to write at each sequence step.",
        "A derivation defines h = z × previous + (1 − z) × candidate. The implementation treats z = 1 as a command to overwrite memory.",
        "Check the gate at both endpoints against the stated equation.", "Trust the name of the gate regardless of the formula.",
        "With previous 8 and candidate 2, z = 1 gives 8 and z = 0 gives 2. At z = 0.75 the result is 6.5. Some presentations name the complementary coefficient, so match the equation when porting code.",
        "recurrent-state"),
}

LANGUAGE = {
    "tokenization": topic(
        "Byte pair encoding", "BPE subword tokenization vocabulary tokenizer text",
        "Byte pair encoding (BPE) learns a sequence of token merges. At inference, the learned rules and token IDs must match the model’s embedding table.",
        "An updated tokenizer has the same vocabulary size as the previous one. A developer replaces it even though IDs 7 and 9 now represent different subwords.",
        "Restore the original mapping or remap the affected model rows consistently.", "Keep the new IDs because the shapes still match.",
        "Selecting row 7 still works numerically, but it retrieves the embedding learned for the previous token. If output classes also correspond to vocabulary IDs, their rows and biases must stay aligned too.",
        "embeddings"),
    "embeddings": topic(
        "Token embedding", "embedding lookup positional encoding vocabulary vector",
        "A token embedding is a learned vector selected by token ID. Position signals and surrounding context can give repeated tokens different representations.",
        "The same token appears twice. A teammate budgets two stored vocabulary vectors for it because the final hidden states differ.",
        "Separate the shared lookup row from contextual activations.", "Add a new vocabulary ID for each occurrence.",
        "Both occurrences start with the same learned row. At different positions they can receive different position information and attend to different neighbors. The two forward-pass activations do not require a second token parameter.",
        "network-shapes"),
    "attention": topic(
        "Scaled dot-product attention", "self attention QKV softmax query key value transformer",
        "Scaled dot-product attention compares a query with keys, normalizes the scores with softmax and uses the resulting weights to mix value vectors.",
        "Attention assigns weights 0.25 and 0.75 to two tokens. A diagram multiplies these weights by the keys 2 and 6, even though the value stream contains 4 and 12.",
        "Mix the values to obtain 10.", "Mix the keys to obtain 5.",
        "The keys already helped set the weights. The retrieved content is 0.25 × 4 + 0.75 × 12 = 10. In general the value width may even differ from the key width.",
        "dot-product"),
    "causal-mask": topic(
        "Causal attention mask", "autoregressive decoder future token leakage triangular masking",
        "A causal attention mask blocks attention to future tokens. Excluding those scores before softmax lets the visible tokens share all probability mass.",
        "Three scores are equal. A program applies softmax, then replaces the last weight with zero. It uses the two remaining weights without further adjustment.",
        "Exclude the last score before normalizing.", "Keep two weights of one third.",
        "The visible weights should be 0.5 and 0.5. A sum of two thirds would shrink even two identical values. Renormalizing after masking also works if enough positive mass remains. Handle a fully masked row explicitly.",
        "time-windows"),
    "multihead": topic(
        "Multi-head attention", "transformer heads dimensions sequence length quadratic complexity",
        "Multi-head attention computes several attention patterns in parallel. At fixed model width, more equal-sized heads mean narrower vectors per head.",
        "A team halves the sequence length from 1,024 to 512 and expects a materialized self-attention score matrix to need half the storage.",
        "Count query positions times key positions for each head.", "Count only the number of value vectors.",
        "Each head holds 1,024² scores before the cut and 512² afterward, a fourfold reduction. Other activations can scale linearly. Implementations that avoid storing a full score matrix have a different memory profile.",
        "attention"),
    "language-loss": topic(
        "Language model perplexity", "cross entropy negative log likelihood NLL PPL token probability LLM large language models",
        "Perplexity is the exponential of mean token surprise measured in natural log units. Comparisons depend on tokenization and the evaluation protocol.",
        "Two documents contain 2 and 8 scored tokens. Their mean losses are 1 and 3 nats. A report averages these losses equally to compute corpus perplexity per token.",
        "Weight each loss by its scored token count, then exponentiate.", "Average the two document perplexities.",
        "The total loss is 2 × 1 + 8 × 3 = 26 nats. Divide by 10 scored tokens to obtain 2.6 and exponentiate to get about 13.46. Padding and ignored targets should contribute to neither total.",
        "minibatches"),
}
