from . import checkpoint, investigation, trace


STUDIES = {
    "pixel-tensors": investigation(
        "Trace a color error through a tensor reshape",
        (
            "A camera returns a two-by-two RGB image. A preprocessing script changes the shape from height, width, channels to channels, height, width. The tensor passes the shape check, but the colors look wrong when the image is reconstructed.",
            "A reshape changes how the same linear sequence is grouped. A transpose changes which original axis supplies each new index. For a row-major RGB image, consecutive values are the red, green and blue components of one pixel.",
            "All coordinates below start at zero. Read the pixels row by row. Use the first pixel as index zero in the flat buffer. Check both the shape and the actual channel contents.",
        ),
        ("Row", "Column", "Red", "Green", "Blue"),
        [(0, 0, 10, 20, 30), (0, 1, 40, 50, 60),
         (1, 0, 70, 80, 90), (1, 1, 100, 110, 120)],
        [
            checkpoint(
                "Locate a channel value in the original buffer",
                "For row r, column c and channel k, the flat RGB offset is (r × width + c) × 3 + k. The channel indices for red, green and blue are zero, one and two.",
                "What is the zero-based offset of the red value at row one, column zero?",
                6,
                "Two complete pixels precede this one. Each has three components.",
                "The offset is (1 × 2 + 0) × 3 + 0 = 6. The value stored there is 70. This is the first component in the third pixel.",
                "The original shape is (2, 2, 3). Its index strides in scalar elements are six, three and one. Increasing the row index skips six elements.",
            ),
            checkpoint(
                "Diagnose a reshape that keeps the wrong order",
                "The faulty code simply groups the flat values into three consecutive planes of four numbers each. It treats the first four values as the red plane, with the row index varying more slowly than the column index.",
                "What value does the faulty red plane report at row one, column zero?",
                30,
                "Within a plane of width two the requested element is at offset two.",
                "The first plane contains 10, 20, 30 and 40. Its third entry is 30, the blue value of the first pixel. The shape now looks right even though the elements are misplaced.",
                "A shape assertion alone cannot catch this bug. A tiny test image with distinct values at every pixel and channel can expose an incorrect mapping immediately.",
            ),
            checkpoint(
                "Read the correctly transposed green plane",
                "A correct channel-first view maps new index (k, r, c) to original index (r, c, k). The green plane collects one component from every pixel.",
                "What is the mean of the four green values in the correct tensor?",
                65,
                "Use the original offsets 1, 4, 7 and 10.",
                "The green plane contains 20, 50, 80 and 110. Its mean is 260/4 = 65. The faulty reshape would give the second plane values 50, 60, 70 and 80.",
                "The faulty plane also has mean 65 in this example. Matching averages can hide a layout error. Compare specific coordinates or recover the original RGB image to verify the transformation.",
            ),
        ],
        (
            "Check the layout of a batch",
            "A NumPy array has shape (N, H, W, C). Which axis order gives (N, C, H, W)? How would you test the inverse?",
            "Use images.transpose(0, 3, 1, 2). The equivalent PyTorch operation is images.permute(0, 3, 1, 2). The batch stays first and the channel axis moves ahead of height and width.",
            "The inverse order is (0, 2, 3, 1). Check both the selected pixel values in the channel-first representation and the round trip. A round trip by itself can pass when the same incorrect reshape is undone.",
        ),
        """from statistics import mean

pixels = [(10, 20, 30), (40, 50, 60), (70, 80, 90), (100, 110, 120)]
flat = [value for pixel in pixels for value in pixel]
width, row, col = 2, 1, 0
index = row*width + col
red_offset = 3*index
wrong_red = flat[:len(pixels)]
channels = list(zip(*pixels))
answers = red_offset, wrong_red[index], mean(channels[1])""",
        trace(
            "Channels: [(255, 0), (0, 128), (10, 40)]\nRed scaled: [1.0, 0.0]",
            "Append (20, 30, 40) and swap channels zero and two. Repacking with list(zip(*channels)) now gives (10, 0, 255), (40, 128, 0) and (40, 30, 20). Swap the channels back to recover the original pixels. Merely cutting a flat RGB list into three pieces would mix components from different pixels.",
            (2, "The starred argument passes each pixel as a separate sequence to zip. The first tuple contains both red values, the second contains both green values and the third contains both blue values."),
            (3, "The printed representation exposes the new grouping. The first two original pixels had different red and green values, so it is easy to check their order."),
            (4, "Dividing by 255 maps the red intensities to the interval from zero to one. The channel order is unchanged by this scaling step."),
        ),
    ),
    "convolution": investigation(
        "Factor a two-dimensional edge filter into two passes",
        (
            "A vision system looks for a vertical boundary in a noisy image. The filter should average evidence across neighboring rows while taking a horizontal difference. You can implement the operation with a single two-dimensional filter or two smaller passes.",
            "Use the cross-correlation convention, which applies the filter weights in their listed order. The horizontal weights are (−1, 0, 1) and the vertical weights are (1, 2, 1)/4. Their outer product gives a separable three-by-three filter.",
            "The table is one image patch. Use valid operations without padding, so a single number remains after both passes. The large value in the center tests whether the implementation uses the correct weights.",
        ),
        ("Row", "Left", "Center", "Right"),
        [(1, 2, 3, 6), (2, 1, 30, 9), (3, 4, 5, 8)],
        [
            checkpoint(
                "Apply the horizontal difference",
                "The horizontal pass subtracts the left pixel from the right pixel in each row. The center pixel gets coefficient zero. Each row now produces one scalar response.",
                "What is the horizontal response of the middle row?",
                8,
                "Subtract one from nine. The large central value has weight zero.",
                "The result is −1 × 1 + 0 × 30 + 1 × 9 = 8. The first and last row responses are both four.",
                "The sign records the direction of the change. A bright region to the right produces a positive response. Swapping left and right reverses the sign.",
            ),
            checkpoint(
                "Pool evidence across rows with a weighted filter",
                "Apply the vertical weights to the three horizontal responses. The middle row receives twice the weight of each neighboring row. The weights sum to one.",
                "What is the final response for this patch?",
                6,
                "Compute (4 + 2 × 8 + 4)/4.",
                "The result is 24/4 = 6. The full filter has rows (−1, 0, 1)/4, (−2, 0, 2)/4 and (−1, 0, 1)/4. Applying these weights directly to the nine pixels gives the same value.",
                "The equivalent passes work because each filter entry factors into a vertical weight times a horizontal weight. A general three-by-three filter may lack this factorization.",
            ),
            checkpoint(
                "Estimate the arithmetic cost on a larger image",
                "Consider a 100 × 100 image. A valid three-by-three operation produces 98 × 98 outputs. Count all scalar multiplications, including products with explicit zeros. The horizontal pass produces 100 × 98 values before the vertical pass.",
                "How many multiplications do the two passes require together?",
                3 * (100 * 98 + 98 * 98),
                "Each intermediate value uses three multiplications. Each final value uses three more.",
                "The first pass uses 29,400 multiplications. The second uses 28,812. The total is 58,212. A direct nine-weight implementation uses 9 × 98² = 86,436.",
                "The calculation counts operations for a simple implementation. Real runtimes also depend on memory traffic, batching and whether a library exploits zero weights or fuses the passes.",
            ),
        ],
        (
            "Reverse the filter convention",
            "A mathematical convolution reverses the kernel along both axes before evaluating this patch. What happens to the response?",
            "Reversing the vertical weights changes nothing because they are symmetric. Reversing the horizontal weights gives (1, 0, −1), the negative of the original weights.",
            "The response becomes −6. A learned filter can absorb a convention change during training. When copying a hand-designed filter between libraries, check the convention with a patch whose expected sign is known.",
        ),
        """patch = [[2, 3, 6], [1, 30, 9], [4, 5, 8]]
horizontal = [-1, 0, 1]
vertical = [0.25, 0.5, 0.25]
responses = [sum(x*w for x, w in zip(row, horizontal)) for row in patch]
edge = sum(v*w for v, w in zip(responses, vertical))
size = 100
width = size - len(horizontal) + 1
height = size - len(vertical) + 1
work = size*width*len(horizontal) + height*width*len(vertical)
answers = responses[1], edge, work""",
        trace(
            "[2, 2, 2] 0\n[2, 2, 8] 6\n[2, 8, 8] 6\n[8, 8, 8] 0\n[8, 8, 2] -6",
            "Adding 20 to every pixel leaves each edge response unchanged because the edge weights sum to zero. A three-pixel mean increases by exactly 20 in every window. Reversing the edge weights changes each response to its negative.",
            (2, "The signal has a low plateau, a high plateau and a final low value. The filter subtracts the first item of each three-pixel patch from the last."),
            (4, "The loop visits five valid starting positions. Each slice contains exactly three pixels, so the last window ends at the last input value."),
            (5, "The upward step appears in two windows and produces two responses of six. The last patch crosses a downward step, producing −6."),
        ),
    ),
    "stride-padding": investigation(
        "Explain a repeating pattern in an upsampled signal",
        (
            "A decoder expands a short feature map with a transposed convolution. A constant input should produce a smooth interior, but the output alternates between bright and dark positions. The alternating pattern can arise from uneven overlap.",
            "In one dimension, a transposed convolution scatters a weighted copy of the kernel at each input position. Adjacent copies start stride positions apart, and overlapping values add. This is the transpose of the linear operator for the forward convolution.",
            "Use four input values of one, stride two, no padding and no output padding. The three kernel weights are all one. Trace the contributions before considering any learned weights.",
        ),
        ("Input index", "Input value", "Output positions receiving its contribution"),
        [(0, 1, "0, 1, 2"), (1, 1, "2, 3, 4"),
         (2, 1, "4, 5, 6"), (3, 1, "6, 7, 8")],
        [
            checkpoint(
                "Find the output width",
                "The last input begins its copy at index (N − 1) × stride. The kernel spans three output positions from that starting point. There is no cropping on either side.",
                "How many output positions does this operation produce?",
                9,
                "The last copy starts at six and reaches index eight. Count index zero as well.",
                "The output width is (4 − 1) × 2 + 3 = 9. The valid indices are zero through eight.",
                "This operation expands the spatial size. A transposed convolution generally cannot recover information discarded by the original strided operation, even when the resulting shape matches the original input.",
            ),
            checkpoint(
                "Count overlaps in the interior",
                "At an interior even index, contributions can arrive from the first coefficient of one kernel copy and the last coefficient of the previous copy. The middle coefficient covers an odd index.",
                "What is the output value at index four?",
                2,
                "Identify the copies that start at two and four.",
                "The copy from input one contributes one at index four. The copy from input two contributes another one. The value is two.",
                "The full output is [1, 1, 2, 1, 2, 1, 2, 1, 1]. The uneven interior survives even though every input value and kernel coefficient is identical.",
            ),
            checkpoint(
                "Predict the two-dimensional artifact",
                "Now use a four-by-four input of ones and a three-by-three kernel of ones. The stride is two along each axis. The number of overlapping patches equals the product of the two one-dimensional overlap counts.",
                "What value appears at the interior output coordinate (4, 4)?",
                4,
                "Two copies overlap along the row direction and two along the column direction.",
                "There are 2 × 2 = 4 contributing patches. At (4, 5) there are two and at (5, 5) there is one. The repeating pattern resembles a checkerboard.",
                "In a learned decoder the coefficients also affect the pattern. Counting overlap on a constant input isolates one geometric source of the artifact.",
            ),
        ],
        (
            "Change the kernel width to four",
            "With the same stride and unit coefficients, how does the one-dimensional output change if the kernel has four entries?",
            "The starts remain 0, 2, 4 and 6. Each copy covers four positions. The output becomes [1, 1, 2, 2, 2, 2, 2, 2, 1, 1]. Interior positions have uniform overlap.",
            "A kernel width divisible by the stride removes this particular imbalance. Different learned coefficients can still produce periodic differences. Compare a constant-input test with results on representative images.",
        ),
        """signal = [1, 1, 1, 1]
kernel = [1, 1, 1]
stride = 2
width = (len(signal)-1)*stride + len(kernel)
output = [0] * width
for i, value in enumerate(signal):
    for j, weight in enumerate(kernel):
        output[i*stride + j] += value * weight

answers = width, output[4], output[4] * output[4]""",
        trace(
            "Starts: [0, 2, 4, 6]\nWidth: 4",
            "Set stride to one and keep width eight. A three-entry kernel needs one padded position on each side. A four-entry kernel needs three total padded positions. One left and two right give the original width, while equal integer padding cannot sum to three.",
            (2, "The padded width is ten. The last valid start is seven because a three-element window must end by index nine. Stride two visits just the even starts through six."),
            (4, "The formula divides the available travel distance of seven by two, rounds down to three moves and includes the starting position. That gives four outputs."),
            (5, "The assertion compares enumeration with the formula. A failed assertion would reveal a disagreement between the computed width and the list of actual window starts."),
        ),
    ),
    "pooling": investigation(
        "Backpropagate through overlapping pooling windows",
        (
            "A vision model downsamples a feature row with max pooling. The same bright pixel wins several windows. During backpropagation a custom implementation writes a gradient to that pixel three times. Should it add those values or keep the last one?",
            "Each max-pooled output depends on the input that won its window. For a unique maximum the local derivative is one for the winner and zero for the other inputs. Overlapping windows can send several contributions to the same input.",
            "Use a window of width three and stride one. The input row is [1, 5, 9, 4, 2]. The table gives the derivative of the loss with respect to each pooled output, in order from left to right.",
        ),
        ("Window", "Input indices", "Incoming gradient"),
        [(0, "0, 1, 2", 2), (1, "1, 2, 3", -1), (2, "2, 3, 4", 3)],
        [
            checkpoint(
                "Record the winning index",
                "The first window contains [1, 5, 9]. The second contains [5, 9, 4]. The third contains [9, 4, 2]. Record indices in the original input row.",
                "Which zero-based input index wins the middle window?",
                2,
                "The largest value in the window is nine. Its local position and its original index differ.",
                "Nine occupies input index two. It wins every window, even though its local position changes from two to one to zero.",
                "The forward pass returns [9, 9, 9]. The backward pass needs the winning positions, which can be stored during the forward pass or recomputed from the original inputs.",
            ),
            checkpoint(
                "Sum the incoming gradients",
                "The derivative of the loss with respect to a pixel is the sum of its contributions through all the windows that use it. The three incoming gradients have different signs.",
                "What is the gradient at input index two for max pooling?",
                4,
                "All three outgoing values depend on the same input. Add 2, −1 and 3.",
                "The total is 2 − 1 + 3 = 4. The input gradient is [0, 0, 4, 0, 0]. Overwriting the previous contributions would incorrectly leave a value of three.",
                "A small increase of 0.01 at the winning pixel increases all three pooled outputs by 0.01. For the supplied upstream derivatives the first-order change in loss is 0.04.",
            ),
            checkpoint(
                "Compare the same backward pass with average pooling",
                "Hold the three upstream gradients fixed. Average pooling sends one third of each incoming gradient to each of its three inputs. Input index one occurs in the first two windows.",
                "What gradient does input index one receive under average pooling?",
                1 / 3,
                "Add the contributions 2/3 and −1/3.",
                "The result is 1/3. The full average-pooling gradient is [2/3, 1/3, 4/3, 2/3, 1]. Its entries sum to four, the total incoming gradient.",
                "Average pooling spreads each window’s gradient across its inputs. The calculation holds the incoming values fixed to isolate the pooling operation. A real downstream loss could also change with the new forward outputs.",
            ),
        ],
        (
            "Create a tie for the maximum",
            "Raise the value at index one to nine. If a max implementation chooses the first maximum in each window, which gradient reaches index one?",
            "The first two windows now choose index one. The last window still chooses index two. The contributions to index one are two and −1, giving a total of one.",
            "At a tie the max function has no unique ordinary derivative. A library can specify a tie policy. Check that policy before comparing a custom backward pass with numerical differences at equal values.",
        ),
        """row = [1, 5, 9, 4, 2]
incoming = [2, -1, 3]
width = 3
max_grad = [0] * len(row)
avg_grad = [0] * len(row)
winners = []
for start, grad in enumerate(incoming):
    indices = range(start, start+width)
    winner = max(indices, key=row.__getitem__)
    winners.append(winner)
    max_grad[winner] += grad
    for i in indices:
        avg_grad[i] += grad / width

answers = winners[1], max_grad[2], avg_grad[1]""",
        trace(
            "Field: 3 spacing: 1\nField: 4 spacing: 2\nField: 8 spacing: 2",
            "Move the width-two, stride-two layer first. The receptive fields become 2, 6 and 10, and final spacing is still two. With nonoverlapping width-two pooling, a bright pixel moved from index one to two switches from output zero to output one.",
            (2, "At the input a single value covers one position, and adjacent values are one input step apart. The layer list gives width and stride in order."),
            (4, "The new field grows by the number of additional window positions times the previous spacing. The stride then multiplies the spacing for the next layer."),
            (5, "The last layer sees three positions spaced two input steps apart. It extends the previous field by four, giving a field of eight with spacing two."),
        ),
    ),
    "augmentation": investigation(
        "Transform a detection box through resize and padding",
        (
            "An object detector takes square images. The source camera produces a rectangular frame. A preprocessing step scales the image uniformly and pads the shorter side. A second step flips the result horizontally. The bounding boxes must follow both operations.",
            "Use continuous box edges with the origin at the top left. A box is [left, top, right, bottom], with width right minus left. Under a horizontal reflection of a canvas of width W the two horizontal edges become W − right and W − left.",
            "The original frame is 640 × 360 pixels. Resize it to fit within 320 × 320 without distortion, center it on the square canvas and then flip. The table gives two original boxes in pixel coordinates.",
        ),
        ("Object", "Left", "Top", "Right", "Bottom"),
        [("A", 80, 40, 240, 140), ("B", 500, 180, 620, 300)],
        [
            checkpoint(
                "Determine the vertical padding",
                "The scale is the smaller of 320/640 and 320/360. The scaled image fills the canvas horizontally. Divide the remaining vertical space equally between the top and bottom.",
                "How many pixels of padding go above the image?",
                70,
                "The resized height is 360 × 0.5 = 180 pixels.",
                "The unused height is 320 − 180 = 140 pixels. Centering places 70 pixels above the image and 70 below it.",
                "The transformation sends (x, y) to (0.5x, 0.5y + 70). Scaling both axes by the same factor preserves the aspect ratio of each object.",
            ),
            checkpoint(
                "Move the first box to the padded image",
                "Scale each edge of box A and add the relevant padding. There is no horizontal padding. The top and bottom both move downward by 70 pixels.",
                "What is the new top edge of box A before the flip?",
                90,
                "Scale the original top coordinate of 40, then add the top padding.",
                "The new top is 40 × 0.5 + 70 = 90. The full box is [40, 90, 120, 140]. Its width is 80 and its height is 50.",
                "The area falls from 16,000 to 4,000 square pixels, a factor of 0.5². The padding changes the location without changing the area.",
            ),
            checkpoint(
                "Reflect the second box using edge coordinates",
                "Before the flip, box B has horizontal edges at 250 and 310. Reflection reverses their order. Use the right edge of the original box to compute the new left edge.",
                "What is the left edge of box B after the flip?",
                10,
                "Subtract the pre-flip right edge of 310 from the canvas width of 320.",
                "The new horizontal edges are 320 − 310 = 10 and 320 − 250 = 70. The full box becomes [10, 160, 70, 220]. Its width is still 60.",
                "A discrete pixel index reflects as W − 1 − x. A continuous box edge reflects as W − x. Applying the pixel formula to both edges would shift this box by one pixel.",
            ),
        ],
        (
            "Map a prediction back to the camera frame",
            "The model predicts [200, 90, 280, 140] in the flipped square. Undo both transformations and identify which original object it matches.",
            "First undo the reflection. The horizontal edges become 40 and 120. The vertical edges stay at 90 and 140. Subtract 70 from each vertical edge to remove the padding.",
            "Divide every resulting coordinate by 0.5. The original box is [80, 40, 240, 140], matching A. A useful preprocessing test maps each annotation forward, then applies the inverse and checks every coordinate.",
        ),
        """boxes = [(80, 40, 240, 140), (500, 180, 620, 300)]
width, height, canvas = 640, 360, 320
scale = min(canvas/width, canvas/height)
top = (canvas - height*scale) / 2

def resize(box):
    l, t, r, b = box
    return l*scale, t*scale+top, r*scale, b*scale+top

def flip(box):
    l, t, r, b = box
    return canvas-r, t, canvas-l, b

a, b = map(resize, boxes)
answers = top, a[1], flip(b)[0]""",
        trace(
            "2 5",
            "Represent a left arrow by a head at index two and a tail at index four. The head moves to five and the tail to three. The new arrow points right. If the class describes direction, update the label as well as the pixels.",
            (2, "The list contains one marked pixel at zero-based index two. The index call finds the first occurrence of one."),
            (4, "The reverse slice reflects the entire row. In a row of eight pixels the original index two maps to seven minus two, or five."),
            (6, "The assertions check the coordinate formula and the double-flip identity. These checks validate pixel placement. The direction label needs its own check."),
        ),
    ),
    "overlap": investigation(
        "Match detections to objects without counting duplicates",
        (
            "An object detector returns three candidate regions for two objects. Two candidates overlap the same object strongly. A report that counts each large overlap as a true positive gives the detector credit twice for one object.",
            "For this exercise, sort predictions by confidence. Match each prediction to the unmatched true object with the highest intersection over union, provided that IoU is at least 0.5. Each object can be matched once.",
            "The table gives the IoUs already computed for one image. Assume every prediction and true object has the same class. Keep all three predictions, including any duplicates, when computing precision.",
        ),
        ("Prediction", "Confidence", "IoU with A", "IoU with B"),
        [("P", 0.95, 0.8, 0.1), ("Q", 0.85, 0.7, 0.2), ("R", 0.6, 0.1, 0.55)],
        [
            checkpoint(
                "Process the first two predictions",
                "The highest-confidence prediction P matches object A. When Q is processed, A is no longer available. The remaining object is B, with IoU 0.2.",
                "How many true positives are there after processing P and Q?",
                1,
                "Q would need an overlap of at least 0.5 with the unmatched object.",
                "There is one true positive. P matches A and Q is a false positive. The overlap of 0.7 with A cannot earn another match.",
                "The precision at this point is 1/2. Recall is also 1/2 because only one of the two true objects has been detected. Both totals depend on the matching rule.",
            ),
            checkpoint(
                "Include the lower-confidence prediction",
                "The final prediction R overlaps B by 0.55. B is still unmatched, so this prediction is eligible. Count all three predictions in the precision denominator.",
                "What is the final precision at IoU threshold 0.5?",
                2 / 3,
                "The final tally contains two matches and one duplicate false alarm.",
                "Precision is 2/3 ≈ 0.667. Recall is 2/2 = 1 because both objects are matched. The low-confidence prediction is responsible for the second recovered object.",
                "Raising the confidence cutoff above 0.6 would remove R and leave precision and recall at 0.5. Confidence determines which predictions are considered, while IoU determines whether a candidate is spatially accurate enough.",
            ),
            checkpoint(
                "Tighten the localization requirement",
                "Keep all three predictions. Increase the IoU threshold to 0.75. Restart matching with both objects available and process the predictions in the original confidence order.",
                "What is the recall at the stricter IoU threshold?",
                0.5,
                "Only P has overlap at least 0.75 with either object.",
                "P matches A. Q cannot match B, and R’s overlap of 0.55 is insufficient. The resulting recall is 1/2 = 0.5. Precision falls to 1/3.",
                "The change isolates localization quality under a fixed set of predictions. Reporting performance at several IoU thresholds can reveal a detector that tends to find objects but draws imprecise boxes.",
            ),
        ],
        (
            "Ask what a duplicate filter needs to know",
            "Could you decide whether to suppress Q with non-maximum suppression using only the table? What extra overlap would you need?",
            "The table contains overlaps between predictions and true objects. Suppression at inference time compares predicted boxes with each other. You need the IoU between P and Q, together with a suppression threshold.",
            "If that overlap exceeds the suppression threshold, a confidence-ordered rule can keep P and remove Q. The two predictions could also cover different portions of A, so their mutual overlap cannot be read directly from the table.",
        ),
        """detections = [(0.95, [0.8, 0.1]), (0.85, [0.7, 0.2]), (0.6, [0.1, 0.55])]
objects = 2

def matches(threshold, count):
    remaining = set(range(objects))
    for _, overlaps in sorted(detections, reverse=True)[:count]:
        if not remaining:
            break
        best = max(remaining, key=overlaps.__getitem__)
        if overlaps[best] >= threshold:
            remaining.remove(best)
    return objects - len(remaining)

answers = matches(0.5, 2), matches(0.5, 3)/len(detections), matches(0.75, 3)/objects""",
        trace(
            "IoU: 0.5714285714285714\nMissed pixels: [1, 2]",
            "Add pixel one to the prediction. The intersection grows to five and the union stays seven, so IoU becomes 5/7. Instead add a new false pixel eight to the original prediction. The score becomes 4/8. With two empty masks the code returns None. Report how often this occurs and specify whether empty cases are excluded from the mean.",
            (2, "The sets represent foreground pixels. Four positions belong to both masks. Pixel seven appears only in the prediction."),
            (4, "The union contains seven distinct pixels. The intersection contains four. Dividing gives 4/7, and the conditional handles the case with no foreground pixels in either mask."),
            (5, "The set difference keeps true pixels missing from the prediction. Sorting them gives a stable list of the two missed positions."),
        ),
    ),
}
