from . import workshop


WORKSHOPS = {
    "pixel-tensors": workshop(
        "PyTorch", "Check a camera’s channel order with a color reference",
        (
            "A camera delivers two pixels in blue, green, red order. A red reference patch gives the triplet (0, 0, 255). A blue patch gives (255, 0, 0). The model expects red, green, blue channels in a batch with shape (1, 3, 1, 2).",
            "First permute the channel dimension into the position expected by the model. Next reverse the channel order. Finally cast the byte values to floating point and divide by 255. Layout, color order and numeric scale are three independent checks.",
            "Inspect the value seen by the model’s red channel at the reference patch and the largest value anywhere in the batch. All three candidate tensors have the expected shape.",
        ),
        ("Conversion", "Red at red patch", "Largest value"),
        [("Layout only", 0, 255), ("Layout + reorder", 255, 255), ("All three", 1, 1)],
        (
            "Which conversion gives the reference patch a red value of one and keeps every channel in the unit interval?",
            "The camera’s last channel must become the model’s first. Dividing by 255 changes scale without changing channel order.",
            "All three",
            "Permuting the tensor moves the channel axis, but the first channel still contains blue. Reversing that axis brings red to the front. Dividing the red value 255 by 255 then gives one.",
            "A shape assertion would accept all three batches. Add an input with known colors to a preprocessing test. A pure red patch must have zero blue, and a pure blue patch must have zero red.",
        ),
        (
            "Replace the red patch with a gray patch containing (128, 128, 128). Can this patch alone reveal a channel reversal?",
            "No. Reversing three equal channel values has no visible effect. Each normalized value becomes 128/255 ≈ 0.502. Use a reference with distinct red and blue intensities to detect the order.",
        ),
        """import torch

camera = torch.tensor([[[0, 0, 255], [255, 0, 0]]], dtype=torch.uint8)
layout = camera.permute(2, 0, 1).unsqueeze(0)
rgb = layout.flip(1)
rows = []
for name, image in [
    ("Layout only", layout), ("Layout + reorder", rgb), ("All three", rgb.float() / 255),
]:
    assert image.shape == (1, 3, 1, 2)
    rows.append((name, image[0, 0, 0, 0].item(), image.max().item()))""",
    ),
    "convolution": workshop(
        "PyTorch", "Trace which input channels reach a grouped convolution",
        (
            "A feature map contains four constant channels with values 1, 2, 3 and 4. Each channel spans a three-by-three patch. Feed the patch to a convolution with four outputs, a three-by-three kernel and no bias. Set every kernel coefficient to one.",
            "With one group each output sees all four inputs. With two groups the first two output channels see only the first two inputs. Four groups give each output its own input channel. This last arrangement is a depthwise convolution with one output per input.",
            "Use the weight tensor’s numel to count coefficients. Inspect the first output at the only spatial location. The output reveals which inputs can influence that location when all weights are one.",
        ),
        ("Grouping", "Weights", "First output"),
        [("1 group", 144, 90), ("2 groups", 72, 27), ("4 groups", 36, 9)],
        (
            "Which layer allows the first output to combine the first two inputs and excludes the other two?",
            "Each spatial patch supplies nine copies of its channel value. Look for a response of 9 × (1 + 2).",
            "2 groups",
            "Each of the four output channels has two input channels and nine spatial coefficients, giving 4 × 2 × 9 = 72 weights. The first output is 9 + 18 = 27.",
            "The dense layer can combine all four inputs at the cost of twice as many weights. The depthwise variant reduces that count again, but its first output is restricted to the first input.",
        ),
        (
            "Follow the four-group layer with a dense one-by-one convolution having four outputs and unit weights. How many coefficients do the two layers have together?",
            "The second layer has 4 × 4 = 16 weights, bringing the total to 52. Its first output sums 9, 18, 27 and 36 to recover 90. This factorization restores channel mixing with fewer weights than a dense three-by-three layer. Arbitrary dense filters need not admit this factorization.",
        ),
        """import torch
from torch import nn

x = torch.arange(1, 5, dtype=torch.float32).view(1, 4, 1, 1).expand(1, 4, 3, 3)
rows = []
for groups in (1, 2, 4):
    layer = nn.Conv2d(4, 4, kernel_size=3, groups=groups, bias=False)
    with torch.no_grad():
        layer.weight.fill_(1)
        output = layer(x)
    label = "1 group" if groups == 1 else f"{groups} groups"
    rows.append((label, layer.weight.numel(), output[0, 0, 0, 0].item()))""",
    ),
    "stride-padding": workshop(
        "PyTorch", "Find input positions skipped by a dilated filter",
        (
            "A sensor stream contains nine samples numbered one through nine. Slide a three-tap filter with unit weights across the stream at stride two, with no padding. Dilation controls the spacing between taps within the filter.",
            "With dilation d the filter spans 1 + 2d positions. Its first output uses positions 1, 1 + d and 1 + 2d. Later outputs begin two positions farther along. A wide span can still leave gaps inside the signal.",
            "Backpropagate the sum of the outputs to the input. With positive unit coefficients the gradient at each sample counts how many windows use it. A zero gradient indicates a skipped input for this filter.",
        ),
        ("Dilation", "Outputs", "Inputs covered"),
        [("Dilation 1", 4, 9), ("Dilation 2", 3, 5), ("Dilation 3", 2, 6)],
        (
            "Which dilation produces fewer than four outputs and still covers more than half of the nine samples by the widest margin?",
            "At dilation two the taps always land on odd sample numbers. At dilation three the windows begin at one and three.",
            "Dilation 3",
            "The two windows use (1, 4, 7) and (3, 6, 9). These are six distinct positions. The missing samples are two, five and eight.",
            "At dilation two the three windows cover only positions 1, 3, 5, 7 and 9. Although the layer produces more outputs, neighboring windows overlap heavily. Output length alone cannot tell you how much of the input was read.",
        ),
        (
            "Keep dilation two and reduce the stride to one. How many samples are covered now?",
            "The filter spans five positions and has five valid starting points. The first window reads 1, 3, 5 and the second reads 2, 4, 6. Their successors bring in 7, 8 and 9, so all nine positions are covered.",
        ),
        """import torch
from torch.nn.functional import conv1d

kernel = torch.ones(1, 1, 3)
rows = []
for dilation in (1, 2, 3):
    samples = torch.arange(1.0, 10.0, requires_grad=True)
    result = conv1d(samples.view(1, 1, -1), kernel, stride=2, dilation=dilation)
    result.sum().backward()
    covered = torch.count_nonzero(samples.grad).item()
    rows.append((f"Dilation {dilation}", result.numel(), covered))""",
    ),
    "pooling": workshop(
        "PyTorch", "Track how padding changes a pooled boundary value",
        (
            "A feature map contains a two-by-two patch of ones. Pool it using a three-by-three window, stride one and one pixel of padding. The output has the same spatial size as the input. Each output window contains all four real pixels and five padded positions.",
            "Compare average pooling with and without count_include_pad. The flag determines whether the denominator counts the padded positions. Max pooling instead selects the strongest response in the window.",
            "Inspect the top-left output and the sum over all four output positions. Backpropagate that sum to see how much each real pixel contributes under either averaging rule.",
        ),
        ("Pooling rule", "Corner output", "Sum of outputs"),
        [("Average with pad", 0.4444, 1.7778), ("Average without pad", 1, 4), ("Maximum", 1, 4)],
        (
            "Which averaging rule preserves a constant feature at the boundary?",
            "Every window has a real sum of four. Decide whether to divide by four or nine.",
            "Average without pad",
            "With padding excluded the average is 4/4 = 1. The four windows all return one. With padding included the average is 4/9 ≈ 0.4444 and the total is 16/9 ≈ 1.7778.",
            "Each real pixel participates in four windows. The gradient of the summed average with respect to one pixel is 4/4 = 1 without padding and 4/9 with padding. A change in the denominator affects both the signal and its gradient.",
        ),
        (
            "Set just the top-left input to five. What happens to the three corner outputs?",
            "The real sum becomes eight. The averages are 8/9 and 8/4 = 2. Max pooling gives five. The constant input hid the difference between the unpadded average and the maximum.",
        ),
        """import torch
from torch.nn import functional as F

x = torch.ones(1, 1, 2, 2, requires_grad=True)
rows = []
for name, output in [
    ("Average with pad", F.avg_pool2d(x, 3, stride=1, padding=1, count_include_pad=True)),
    ("Average without pad", F.avg_pool2d(x, 3, stride=1, padding=1, count_include_pad=False)),
    ("Maximum", F.max_pool2d(x, 3, stride=1, padding=1)),
]:
    total = output.sum()
    if name != "Maximum":
        gradient, = torch.autograd.grad(total, x)
        assert torch.allclose(gradient[0, 0, 0, 0], output[0, 0, 0, 0])
    rows.append((name, output[0, 0, 0, 0].item(), total.item()))""",
    ),
    "augmentation": workshop(
        "PyTorch", "Resize a segmentation mask without inventing class labels",
        (
            "A two-by-two binary mask has one foreground pixel at its upper left. An augmentation doubles both spatial dimensions. The label map should describe the same region as the resized image.",
            "Compare nearest-neighbor resizing with bilinear interpolation under two coordinate conventions. Bilinear interpolation blends neighboring values. Aligning corners places the outermost sample centers at the endpoints of the input grid.",
            "Count pixels strictly between zero and one. Then count foreground pixels after thresholding at 0.5. Identical foreground counts can hide differences in the values supplied to a loss function.",
        ),
        ("Resize rule", "Fractional pixels", "Pixels at least 0.5"),
        [("Nearest", 0, 4), ("Bilinear, centers", 8, 4), ("Bilinear, corners", 8, 3)],
        (
            "Which rule preserves the original class IDs and expands the one foreground pixel to a two-by-two block without thresholding?",
            "A class label is an identifier. Look for a rule that copies an input value to every output location.",
            "Nearest",
            "Nearest-neighbor resizing copies the original foreground label into four locations. The other twelve labels stay zero. No new values appear.",
            "Bilinear interpolation with aligned corners gives the inner foreground corner a value of (2/3)² ≈ 0.4444. With the default center convention it is 0.75² = 0.5625. These values land on opposite sides of the cutoff.",
        ),
        (
            "Raise the cutoff to 0.75. How many foreground pixels survive for each resize rule?",
            "Nearest still has four. The center convention retains the corner value of one and its two neighbors at 0.75. The aligned-corner version retains only the corner, since its adjacent values are 2/3. Use nearest for class IDs and choose a separate interpolation rule for images.",
        ),
        """import torch
from torch.nn.functional import interpolate

mask = torch.tensor([[[[1.0, 0.0], [0.0, 0.0]]]])
rows = []
for name, mode, corners in [
    ("Nearest", "nearest", None), ("Bilinear, centers", "bilinear", False),
    ("Bilinear, corners", "bilinear", True),
]:
    resized = interpolate(mask, size=(4, 4), mode=mode, align_corners=corners)
    fractional = ((resized > 0) & (resized < 1)).sum().item()
    rows.append((name, fractional, (resized >= 0.5).sum().item()))""",
    ),
    "overlap": workshop(
        "PyTorch", "Choose a segmentation threshold with a false-alarm budget",
        (
            "Six pixels have foreground scores of 0.9, 0.7, 0.6, 0.4, 0.3 and 0.1. The true object occupies the first, third and fourth pixels. A reviewer can inspect at most one false alarm per image.",
            "Convert scores to a binary mask with a greater-than-or-equal comparison. Compute the intersection as the number of pixels in both masks and the union as the number present in either. Their ratio is intersection over union, or IoU.",
            "Count false positives separately. A high IoU can still exceed a reviewer’s budget. Use this example to compare candidate cutoffs, then test the chosen rule on fresh images.",
        ),
        ("Threshold", "IoU", "False positives"),
        [("0.2", 0.6, 2), ("0.5", 0.5, 1), ("0.8", 0.3333, 0)],
        (
            "Which cutoff gives the highest IoU subject to the one-false-positive limit?",
            "The middle cutoff selects the first three pixels. Two are correct and the fourth pixel is missed.",
            "0.5",
            "At 0.5 the intersection has size two. The union includes the first four pixels, giving IoU 2/4 = 0.5. There is one false positive. At 0.8 the union has size three and only the first pixel is recovered.",
            "A cutoff of 0.2 recovers all three object pixels but adds two false positives. The unconstrained optimum among the candidates is therefore infeasible under this review limit.",
        ),
        (
            "Try a cutoff of 0.4. Can you improve on all three tested cutoffs while respecting the same limit?",
            "The first four pixels pass. All three true pixels are included along with one false alarm. The union has size four and the IoU rises to 3/4 = 0.75. Including a cutoff at each distinct score can find an operating point missed by a coarse grid.",
        ),
        """import torch

scores = torch.tensor([0.9, 0.7, 0.6, 0.4, 0.3, 0.1])
truth = torch.tensor([1, 0, 1, 1, 0, 0], dtype=torch.bool)
rows = []
for threshold in (0.2, 0.5, 0.8):
    pred = scores >= threshold
    intersection = (pred & truth).sum().item()
    union = (pred | truth).sum().item()
    false_alarms = (pred & ~truth).sum().item()
    rows.append((str(threshold), intersection / union, false_alarms))""",
    ),
}
