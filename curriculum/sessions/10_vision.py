from . import session, explain, worked, experiment, problem


SESSIONS = {
    "pixel-tensors": session(
        "Track an image through a layout change and normalization, and detect a channel-order error that a shape check would miss.",
        explain(
            "Give each axis a meaning",
            "A color image can be stored as height, width and channels. An image batch adds a leading count. With a channels-first convention, X[n, c, y, x] is the channel c value at row y and column x of example n. A channels-last convention puts c after the two spatial indices. The shape only makes sense together with this axis order.",
            "A transpose moves whole axes and preserves which values belong to each pixel. A reshape reorganizes the same sequence of values into a different shape. If the original sequence alternates red, green and blue within each pixel, a direct reshape to channels first can put different colors into one plane.",
            "Converting an eight-bit value to a float preserves the number but changes the storage type. Scaling by 255 maps the endpoints to zero and one. If a model expects standardized inputs, subtract the training mean and divide by the training scale for each channel. Apply preprocessing in the same units at deployment.",
        ),
        worked(
            "Reorder a two-pixel image",
            "One row contains two RGB pixels, [255, 0, 0] and [0, 128, 255]. Work with the flat sequence [255, 0, 0, 0, 128, 255].",
            [
                "The original shape is (1, 2, 3). A channels-first tensor has shape (3, 1, 2). Its red row is [255, 0], green row [0, 128] and blue row [0, 255].",
                "A direct reshape would group adjacent entries in pairs. It would give [255, 0], [0, 0] and [128, 255]. The first pixel would now have blue 128. The second would lose its green value.",
                "Scale the correct rows by 255. The second pixel becomes [0, 128/255, 1] ≈ [0, 0.502, 1]. For a green training mean of 0.4 and standard deviation 0.2, its standardized green value is about 0.51.",
                "If the model receives raw 128 in place of 128/255, the standardized value becomes 638. This makes a single channel dominate many downstream computations.",
            ],
            "Use a small image with distinct channel values as a fixture. Check a known pixel before and after each transformation. An all-gray image may conceal a red–blue swap.",
        ),
        experiment(
            "Compare two tensors with the same shape",
            "Use three pixels with distinct values. Transpose by selecting every third entry, then inspect what grouping consecutive values would produce.",
            """pixels = [[11, 12, 13], [21, 22, 23], [31, 32, 33]]
flat = [v for pixel in pixels for v in pixel]
for c, name in enumerate(["Red", "Green", "Blue"]):
    transpose = flat[c::3]
    reshape = flat[3*c:3*c+3]
    print(name, str(transpose), str(reshape), sep=" | ")""",
            ("Plane", "Transpose", "Reshape"),
            [("Red", "[11, 21, 31]", "[11, 12, 13]"),
             ("Green", "[12, 22, 32]", "[21, 22, 23]"),
             ("Blue", "[13, 23, 33]", "[31, 32, 33]")],
            "Both methods produce three lists of length three. In the correct version the tens digit identifies the pixel and the ones digit identifies the channel. In the incorrect version each row contains all three channels from just one pixel.",
            "Replace all three pixels with [0, 0, 0] and repeat. Explain why the test becomes useless. Then restore distinct pixels and write a reverse operation that returns the original sequence.",
        ),
        problem(
            "Size an image batch for memory",
            "A batch of eight 64 × 64 RGB images uses eight-bit channels. Find the raw payload and the float32 payload. The preprocessing code keeps both arrays and allocates a second float32 array for normalized values. How much memory do these three arrays occupy together?",
            "Count individual channel values. One byte stores each eight-bit value and four bytes store each float32 value.",
            "The batch contains 8 × 64 × 64 × 3 = 98,304 scalars. The raw array occupies 98,304 bytes, or 96 KiB. A float32 copy occupies 393,216 bytes, or 384 KiB.",
            "Keeping the raw array and two float arrays takes 96 + 384 + 384 = 864 KiB, excluding metadata and allocation overhead. If the normalization can safely reuse the first float array, the two payloads total 480 KiB. Check which arrays still have consumers before modifying them in place.",
        ),
    ),
    "convolution": session(
        "Compute a filter response from a pixel patch, distinguish cross-correlation from convolution and account for channels and shared weights.",
        explain(
            "Turn a local pattern into a response map",
            "A filter compares a small patch with a matrix of weights. Multiply each pixel by its matching weight and add. Reuse the same weights at each valid location. This is why a trained detector can respond to a similar feature in several parts of an image without learning a separate detector per location.",
            "The operation often called convolution in neural networks is cross-correlation with the kernel orientation fixed. Mathematical convolution reverses the kernel along both spatial axes. A symmetric blur filter gives the same answer either way. A signed edge detector can reverse its response.",
            "A filter for a color image has a separate spatial weight array for each input channel. Sum the channel responses and add one bias to get an output value. Multiple filters make multiple output channels. The spatial dimensions affect the number of evaluations. The number of learned weights depends on kernel size and channel counts.",
        ),
        worked(
            "Detect a vertical edge in a small image",
            "Use three identical rows [1, 1, 7, 7]. Take a 3 × 3 kernel with each row [−1, 0, 1]. Use unit stride and no padding.",
            [
                "The first patch has rows [1, 1, 7]. Each row contributes −1 + 7 = 6. The response is 18.",
                "The second patch has rows [1, 7, 7]. The middle column receives zero weight, so each row again contributes 6. The output is a single row [18, 18].",
                "Reverse the image rows to [7, 7, 1, 1]. The same kernel gives [−18, −18]. The sign encodes the direction of the contrast.",
                "Add a constant of 10 to every pixel. Each row’s weights add to zero, so the extra contributions cancel. The edge response is unchanged.",
            ],
            "The kernel detects a horizontal change in intensity, which corresponds to a vertical boundary. A flat bright region and a flat dark region both give zero away from the image edges.",
        ),
        experiment(
            "Separate brightness from contrast",
            "Apply the same horizontal weights to a single row. Compare the signed response with the mean intensity of each patch. Which statistic survives a constant shift?",
            """for name, row in [("Edge", [1, 1, 7]),
                  ("Brighter", [11, 11, 17]),
                  ("Reversed", [7, 7, 1]),
                  ("Flat", [7, 7, 7])]:
    score = sum(v*w for v, w in zip(row, [-1, 0, 1]))
    print(name, score, f"{sum(row)/3:g}", sep=" | ")""",
            ("Patch", "Edge", "Mean"),
            [("Edge", 6, 3), ("Brighter", 6, 13), ("Reversed", -6, 5), ("Flat", 0, 7)],
            "The brightness shift raises the mean by ten and leaves the edge score fixed. Reversing the contrast changes its sign. With the averaging kernel, all three inputs contribute equally and a single number describes local brightness.",
            "Change the weights to [1, 0, −1] in Python. Compare every score. Then use [1, 1, 1] and verify that adding ten to each pixel increases the sum by 30.",
        ),
        problem(
            "Count parameters in a color filter bank",
            "Six filters each have a 3 × 3 kernel over three input channels and one bias. The input image is 8 × 8. With unit stride and no padding, calculate the number of parameters and output values. How many multiplications are needed for the direct computation?",
            "Each filter has 27 channel weights. Count the valid positions along one axis and multiply by both spatial dimensions.",
            "Each filter has 3 × 3 × 3 + 1 = 28 parameters. Six filters have 168. Each axis has 8 − 3 + 1 = 6 positions, so the output contains 6 × 6 × 6 = 216 values.",
            "Each output uses 27 multiplications for a total of 216 × 27 = 5,832. Bias addition is separate. The weight count would stay the same for a larger image, while the number of output locations and the arithmetic cost would grow.",
        ),
    ),
    "stride-padding": session(
        "Enumerate the actual windows of a convolution, calculate output size and identify which original pixels are never read.",
        explain(
            "Count valid starting positions",
            "Let an input have width W, a kernel have width K, and a stride S be the distance between successive starts. Add P zeros on each side. The padded length is W + 2P. The last valid start in padded coordinates is at most W + 2P − K because the whole window must fit.",
            "The starts are 0, S, 2S and so on. Integer division of the last permissible start by S gives the largest step index. Add one for the initial window. If the padded input is shorter than the kernel, there are no complete placements. A framework may reject that configuration.",
            "Subtract the left padding to express window starts in the original coordinates. A negative start uses artificial values. A stride larger than the kernel can leave gaps. Even a stride smaller than the kernel can leave an unused suffix when the final window does not land on the last pixel.",
        ),
        worked(
            "Trace a stride that skips the final pixel",
            "Use width 10, kernel 3, stride 3 and no padding. Original indices run from 0 through 9.",
            [
                "The last permissible start is 10 − 3 = 7. The valid starts are 0, 3 and 6. The output length is floor(7/3) + 1 = 3.",
                "The windows contain [0, 1, 2], [3, 4, 5] and [6, 7, 8]. Pixel 9 has no path to any output.",
                "Add one zero on each side. The padded width is 12, so starts are 0, 3, 6 and 9. In original coordinates they are −1, 2, 5 and 8. The final window sees pixels 8 and 9 and one padded zero.",
                "The first window now uses one artificial value too. Its response to a constant input can differ from the center response. Padding changes what the model sees at a boundary.",
            ],
            "For dilation D, the kernel spans 1 + D(K − 1) positions. Use that span in the size formula. Some locations within the span may remain unsampled.",
        ),
        experiment(
            "Which pixels are covered?",
            "Keep width ten and kernel three. Enumerate each valid window and count distinct original indices that it reaches.",
            """W, K = 10, 3
for stride, pad in [(1, 0), (2, 0), (3, 0), (3, 1), (4, 0)]:
    starts = range(-pad, W + pad - K + 1, stride)
    covered = {x for s in starts for x in range(s, s+K)
               if 0 <= x < W}
    print(stride, pad, len(starts), len(covered), sep=" | ")""",
            ("Stride", "Padding", "Outputs", "Pixels seen"),
            [(1, 0, 8, 10), (2, 0, 4, 9), (3, 0, 3, 9), (3, 1, 4, 10), (4, 0, 2, 6)],
            "Strides two and three cover the same number of distinct input pixels but produce different output lengths. The stride-four case leaves both an interior gap and an unused suffix. Inspect the set of indices when output length alone is insufficient.",
            "Print the missing indices with sorted(set(range(W)) - covered). Try kernel width four and stride three. Find a padding value that covers every pixel and compare the boundary windows.",
        ),
        problem(
            "Plan the spatial shape of a feature map",
            "An input is 7 rows by 10 columns. Use a 3 × 3 filter with stride two and no padding. Find the output shape and the number of original pixels that no window touches. Repeat with one pixel of padding on each side.",
            "Compute valid starts independently along each axis. Every valid row start can pair with every valid column start.",
            "Without padding the starts are 0, 2, 4 along rows and 0, 2, 4, 6 along columns. The output is 3 × 4. All seven rows and the first nine columns are covered. The last column has seven unused pixels.",
            "With padding the output becomes 4 × 5. In original coordinates the starts are −1, 1, 3, 5 and −1, 1, 3, 5, 7 respectively. The final column window reaches index 9. Every original pixel is now covered, with padded zeros at the edges.",
        ),
    ),
    "pooling": session(
        "Compare max and average pooling, then trace how the receptive field and output spacing grow through a network.",
        explain(
            "What information survives downsampling?",
            "Max pooling returns the largest value in a window. Average pooling returns the mean. Both reduce the number of positions when the stride exceeds one. Max pooling can retain a small strong response. Averaging summarizes the local level and can dilute a narrow feature.",
            "A receptive field is the set of input positions that can affect an output. For ordinary contiguous windows, track its width r and the spacing j of output centers in original input units. Initially both are one. A kernel of width k adds (k − 1)j to r. A stride s multiplies j by s after that update.",
            "This calculation counts possible influence. A particular input may send its entire max-pool gradient to just one location. At image edges, some of the theoretical field can contain padding. Tracing an actual window gives more information than a single width.",
        ),
        worked(
            "Follow one pooled value back to the input",
            "A stride-one filter of width three reads a row of pixels. A width-two, stride-two pool follows it. Then a second width-three filter combines the pooled values.",
            [
                "The first two filtered values depend on input indices [0, 1, 2] and [1, 2, 3]. The first pooled value can depend on indices 0 through 3, giving a field width of four.",
                "The next pooled value depends on indices 2 through 5. The third depends on 4 through 7. Pooling has doubled the spacing to two input pixels.",
                "The second filter reads all three pooled values. Their union spans 0 through 7. The field width is 4 + 2 × 2 = 8 and the spacing remains two.",
                "If the first two filtered values are 1 and 5, their maximum is 5 and their average is 3. Raising the first value to 2 changes the average to 3.5 but leaves the maximum unchanged.",
            ],
            "Pooling trades detail for a smaller representation. Its location tolerance is local. Moving a feature across a window boundary can change which output receives it.",
        ),
        experiment(
            "Move a single bright pixel across a pooling boundary",
            "A row of six values has one peak of eight. Pool adjacent pairs without overlap. Predict the effect of moving the peak from index 1 to 2.",
            """for position in [0, 1, 2, 3]:
    row = [0] * 6
    row[position] = 8
    pairs = [row[i:i+2] for i in range(0, 6, 2)]
    peak = [max(pair) for pair in pairs]
    mean = [sum(pair)//2 for pair in pairs]
    print(position, str(peak), str(mean), sep=" | ")""",
            ("Peak index", "Max pool", "Average pool"),
            [(0, "[8, 0, 0]", "[4, 0, 0]"), (1, "[8, 0, 0]", "[4, 0, 0]"),
             (2, "[0, 8, 0]", "[0, 4, 0]"), (3, "[0, 8, 0]", "[0, 4, 0]")],
            "Moving inside a pair preserves both outputs. Crossing from index 1 to 2 moves the peak into a different output cell. The average halves the peak because the other value in its window is zero. Integer division is exact for this example.",
            "Add a second peak at index 1 with height six. Compare max and average when the original peak is at 0 and at 2. Use ordinary division to preserve fractional averages.",
        ),
        problem(
            "Choose an order for two layers",
            "Compare a width-five, stride-one convolution followed by width-two, stride-two pooling with the reversed order. Compute receptive field width and spacing for both. With input length 16 and no padding, find the output lengths too.",
            "Track the spacing before adding each kernel’s contribution. Compute the output length after each layer separately.",
            "Convolution first gives r = 5, j = 1. Pooling gives r = 6, j = 2. The lengths go from 16 to 12 to 6. Pooling first gives r = 2, j = 2. Convolution gives r = 2 + 4 × 2 = 10, with spacing two.",
            "In the reversed order the lengths are 16, 8 and 4. A later convolution sees a wider span of the original image because its inputs are spaced farther apart. These two networks differ in both the field and the available output locations.",
        ),
    ),
    "augmentation": session(
        "Transform an image and its labels together, compute an exact box update and decide whether an augmentation preserves the task.",
        explain(
            "Which parts of the label should move?",
            "Data augmentation creates training examples through transformations. A horizontal flip can preserve a category such as bicycle. For detection it must move the object’s box. For a directional sign it may change the class. First write the relationship between the transformed input and its correct target.",
            "With inclusive pixel indices, a width W image contains columns 0 through W − 1. An interval from left to right maps to [W − 1 − right, W − 1 − left]. The endpoints exchange roles. For continuous box edges in [0, W], use W − right and W − left instead.",
            "Split original examples into training and evaluation groups before generating variants. Otherwise a transformed copy of a test image can enter training. Keep the evaluation set representative of the intended use, and measure performance on meaningful subgroups before deciding that the augmentation helps.",
        ),
        worked(
            "Flip and crop a labeled object",
            "An image is ten pixels wide and six high. An inclusive box is [1, 2, 4, 4] in left, top, right, bottom order. Flip horizontally and then keep columns 3 through 7.",
            [
                "The original box spans four columns and three rows, so its area is 12 pixels. The flip maps the horizontal endpoints to 9 − 4 = 5 and 9 − 1 = 8.",
                "The flipped box is [5, 2, 8, 4]. Intersect it with the crop [3, 7] along the horizontal axis. The surviving columns are 5, 6 and 7.",
                "Subtract the crop origin 3 from the two horizontal coordinates. The new box is [2, 2, 4, 4] in the five-column crop. Its area is nine pixels.",
                "The visible fraction is 9/12 = 75%. A rule that requires at least 80% visibility drops the label. A rule that retains partially visible objects may keep it with the updated box.",
            ],
            "Transformation order matters. Cropping first would keep different original pixels. A box transformation must match the exact sequence applied to its image.",
        ),
        experiment(
            "Check a flip by applying it twice",
            "Test three boxes on a width-ten image, including a one-pixel object. Compare the inclusive rule with the continuous-edge formula applied to the same coordinates.",
            """width = 10
for left, right in [(1, 4), (0, 0), (0, 9)]:
    correct = (width-1-right, width-1-left)
    shifted = (width-right, width-left)
    restored = (width-1-correct[1], width-1-correct[0])
    assert restored == (left, right)
    print(str((left, right)), str(correct), str(shifted),
          sep=" | ")""",
            ("Original", "Inclusive", "Wrong rule"),
            [("(1, 4)", "(5, 8)", "(6, 9)"), ("(0, 0)", "(9, 9)", "(10, 10)"),
             ("(0, 9)", "(0, 9)", "(1, 10)")],
            "The incorrect rule moves the leftmost single pixel outside the image. Applying that same wrong rule twice would still restore the original coordinates. A round-trip test therefore needs a boundary check and at least one known transformed box.",
            "Add the box (8, 9) and verify its new location. Then represent the full width by continuous edges (0, 10). Check which formula now gives the correct endpoints.",
        ),
        problem(
            "Choose a label policy for a road sign",
            "A dataset labels arrows as left or right and supplies inclusive boxes. In a width-12 image a left arrow has box [2, 1, 6, 3]. Give the flipped class and box. Would the same flip be a safe augmentation for recognizing street names printed beneath arrows?",
            "The horizontal coordinate is measured from zero. Decide which labels describe direction and which depend on the appearance of text.",
            "The flipped arrow points right. Its box becomes [11 − 6, 1, 11 − 2, 3] = [5, 1, 9, 3]. The width stays five pixels. Keeping the old class would teach the model contradictory examples.",
            "The street name would appear mirrored. If the deployment data contain ordinary readable text, a horizontal flip can create an unrealistic input for that part of the task. Use a transformation that preserves readability or restrict the flip to a task where mirrored text is appropriate.",
        ),
    ),
    "overlap": session(
        "Compute intersection over union and Dice scores from masks, then compare image-level and pooled evaluation for objects of different sizes.",
        explain(
            "Measure the region where a prediction agrees with a label",
            "For a binary mask, the intersection contains pixels marked positive by both prediction and reference. The union contains pixels marked positive by either. Intersection over union, or IoU, divides the first count by the second. Correctly predicted background pixels do not change it.",
            "The Dice score divides twice the intersection by the sum of the two mask sizes. For a nonempty union, Dice = 2IoU/(1 + IoU). Both metrics rank single masks in the same order, but their averages across images can rank models differently. State the metric and aggregation rule together.",
            "A pair of empty masks has an empty union. The exercise assigns a score of one to this case. Some evaluations exclude such pairs. A dataset with many empty images can reward an always-empty prediction under the first convention. Report results on images with actual objects and the false alarms on empty images.",
        ),
        worked(
            "Account for a shifted segmentation",
            "The true mask contains pixels {1, 2, 3, 4, 5}. The prediction contains {3, 4, 5, 6}. Work in a row of 20 pixels.",
            [
                "The intersection is {3, 4, 5}. The union is {1, 2, 3, 4, 5, 6}. The counts are TP = 3, FP = 1 and FN = 2.",
                "IoU is 3/6 = 0.5. Dice is 2 × 3/(5 + 4) = 2/3. Precision is 3/4 and recall is 3/5. Dice is their harmonic mean.",
                "There are 14 true negatives, so pixel accuracy is (14 + 3)/20 = 85%. Extending the row to 100 pixels with only background raises accuracy to 97%.",
                "IoU and Dice remain fixed because the overlap and union did not change. A large amount of easy background can mask a substantial localization error in pixel accuracy.",
            ],
            "IoU ignores where the disagreements occur. Two masks with equal overlap can have very different boundary errors. If boundary precision matters, inspect the masks or add a distance-based measure.",
        ),
        experiment(
            "How does a one-pixel shift affect objects of different sizes?",
            "Shift a contiguous object one place to the right without cropping. Both masks contain n pixels. Predict how the IoU changes as n grows.",
            """for size in [1, 2, 4, 10, 100]:
    true = set(range(size))
    predicted = set(range(1, size+1))
    common = len(true & predicted)
    iou = common / len(true | predicted)
    dice = 2*common / (len(true) + len(predicted))
    print(size, common, f"{iou:.3f}", f"{dice:.3f}", sep=" | ")""",
            ("Size", "Shared", "IoU", "Dice"),
            [(1, 0, "0.000", "0.000"), (2, 1, "0.333", "0.500"),
             (4, 3, "0.600", "0.750"), (10, 9, "0.818", "0.900"),
             (100, 99, "0.980", "0.990")],
            "The intersection is n − 1 and the union n + 1. The same shift destroys all overlap for the single pixel but leaves almost all of a long object covered. Compare models by object size when small objects matter.",
            "Move the prediction two pixels instead. Find the first size with IoU above one half. Then crop both masks to the original width and explain why the union changes.",
        ),
        problem(
            "Choose how to average over two images",
            "On a small image, a model has intersection 1 and union 4. On a large image, intersection is 81 and union 90. Find the mean image IoU and the pooled IoU. Which measure gives the small image more influence?",
            "Take the mean of the two fractions first. Then add the intersection counts and divide by the sum of the unions.",
            "The image IoUs are 0.25 and 0.9. Their mean is 0.575. The pooled value is (1 + 81)/(4 + 90) = 82/94 ≈ 0.872.",
            "The mean gives the small image half the weight. Pooling gives it just 4/94 of the weight. The average image score is useful for a typical image, while pooling describes the overall marked region. Both summaries should be paired with the object-size distribution.",
        ),
    ),
}
