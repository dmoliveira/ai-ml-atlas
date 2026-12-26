from curriculum import L

title = "Computer vision"
summary = "Slide filters across an image and measure where a vision model fails."
libraries = ["PyTorch", "scikit-learn", "NumPy", "Matplotlib"]
requires = [9]
reading = [
    ["Stanford CS231n · Convolutional networks", "https://cs231n.github.io/convolutional-networks/"],
    ["PyTorch · Conv2d", "https://docs.pytorch.org/docs/stable/generated/torch.nn.Conv2d.html"],
    ["Dive into Deep Learning · Computer vision", "https://d2l.ai/chapter_computer-vision/index.html"],
]
project = "Recognize handwritten digits"
brief = "Train a tiny convolutional network on eight by eight digits. Compare a linear model, inspect mistakes and test the effect of shifting an image by one pixel."
milestones = [
    "Check the tensor axes and value range. Display a labeled batch before training the linear baseline.",
    "Train a convolutional classifier and compare accuracy and parameter count on identical images.",
    "Shift held-out images by one column with zero fill. Compare class-specific errors and propose an augmentation experiment."
]
lessons = [
    L("pixel-tensors", "From pixels to tensors",
      "A camera frame becomes a grid of measurements. A color pixel commonly has three channels representing red, green and blue. Models process many images at once, so every dimension needs a name before you reshape anything.",
      "A common image file layout stores height, width and channel. A typical PyTorch convolution expects batch, channel, height and width. Reordering axes moves elements to match their meaning. A reshape alone can silently scramble colors.",
      "N × C × H × W = number of scalar values",
      "Two RGB images of height 4 and width 5 contain 2 × 3 × 4 × 5 = 120 values. The raw 8-bit payload needs 120 bytes. Converted to 32-bit floats, it needs 480 bytes before overhead.",
      """row = [(255, 0, 10), (0, 128, 40)]
channels = list(zip(*row))
print("Channels:", channels)
print("Red scaled:", [round(v/255, 3) for v in channels[0]])""",
      "Add a third pixel and swap the red and blue channels. Reconstruct the original row using zip again. Explain why blindly splitting the flattened list fails.",
      ("A tensor has shape (16, 3, 32, 32) in NCHW order. Which number is the channel count?", "3", "16", "32", "Channels occupy axis one in zero-based NCHW indexing. The first axis indexes examples."),
      [(f"How many scalar entries are in {n} RGB images of size {s} × {s}?", n*3*s*s, f"Multiply batch size {n}, three channels and {s*s} pixels per image.") for n,s in ((2,8),(4,4),(1,16),(8,5))]),

    L("convolution", "Slide an edge filter",
      "A small filter detects local structure by multiplying its weights with a patch and summing the products. Reusing the same weights at every location lets a learned pattern detector work across an entire image.",
      "Deep learning libraries usually call this operation convolution even though the kernel is applied without flipping, technically cross correlation. A filter whose weights sum to zero ignores constant brightness away from boundaries. The sign can encode which way an edge faces.",
      "response(i, j) = Σᵤᵥ Kᵤᵥ Xᵢ₊ᵤ,ⱼ₊ᵥ",
      "In one dimension the filter [−1, 0, 1] on [2, 2, 8] gives −2 + 8 = 6. Applied to [8, 8, 2], it gives −6. A flat patch gives zero.",
      """pixels = [2, 2, 2, 8, 8, 8, 2]
kernel = [-1, 0, 1]
for i in range(len(pixels)-len(kernel)+1):
    patch = pixels[i:i+len(kernel)]
    print(patch, sum(v*w for v,w in zip(patch,kernel)))""",
      "Add 20 to every pixel. Compare edge responses with the output of a three-pixel averaging filter. Then reverse the edge kernel.",
      ("Why does a zero-sum filter ignore a constant patch?", "The constant factors out and multiplies zero", "Every filter ignores brightness", "A patch contains no numbers", "For a constant c the dot product is c times the sum of weights. This only vanishes for a zero sum or zero c."),
      [(f"Apply [−1, 0, 1] to [{a}, 5, {b}] without flipping. What is the response?", b-a, f"The middle weight contributes zero. Subtract the left value {a} from the right value {b}.") for a,b in ((1,9),(6,2),(3,3),(0,7))]),

    L("stride-padding", "Stride, padding and resolution",
      "Stride is the distance a filter moves between outputs. Padding extends the input at the boundary. Together they determine which pixels can influence the result and how much spatial resolution remains after a layer.",
      "For a unit dilation, the first valid window needs space for the full kernel. Remaining slack determines how many more strides fit. Apply the calculation independently to height and width. Large strides can skip fine structure and cause aliasing.",
      "output width = floor((W + 2P − K) / S) + 1",
      "A width of 8 with kernel 3, one pixel of padding per side and stride 2 gives floor(7/2) + 1 = 4. In padded coordinates the window starts at 0, 2, 4 and 6.",
      """W, K, P, S = 8, 3, 1, 2
starts = list(range(0, W+2*P-K+1, S))
print("Starts:", starts)
print("Width:", (W+2*P-K)//S + 1)
assert len(starts) == (W+2*P-K)//S + 1""",
      "Use stride one and choose padding that preserves the original width. Try an even kernel and explain why equal padding on both sides may fail.",
      ("A stride doubles. Which effect is most likely for a large fixed input?", "Fewer output locations", "Twice as many learned kernel weights", "An automatic change of channel count", "The window moves farther at each step. The same weights are reused at a smaller set of positions."),
      [(f"Width {w}, kernel 3, stride 2, symmetric padding {p}, dilation 1. What output width?", (w+2*p-3)//2+1, f"Floor ({w} + {2*p} − 3)/2 and add one for the first valid window.") for w,p in ((10,0),(11,1),(16,1),(7,0))]),

    L("pooling", "Pool and widen the receptive field",
      "A feature map says where a detector fires. Max pooling keeps the strongest response inside each window. Average pooling summarizes the region instead. Both reduce resolution when the stride exceeds one, and both discard information.",
      "An output’s theoretical receptive field is the set of original inputs that can affect it. Each new layer expands this field by its kernel span times the previous spacing. Boundary padding can include positions outside the actual image.",
      "r_new = r_old + (K − 1) × previous spacing",
      "A width-three stride-one convolution sees 3 pixels. A following width-two stride-two pool sees 4 original pixels and doubles spacing. Another width-three convolution then sees 4 + 2 × 2 = 8 pixels.",
      """r, jump = 1, 1
for width, stride in [(3,1), (2,2), (3,1)]:
    r += (width-1)*jump
    jump *= stride
    print("Field:", r, "spacing:", jump)""",
      "Move pooling to the first layer and compare final spacing and field size. Test max pooling on a single bright pixel that crosses a window boundary.",
      ("What is lost by returning only the largest activation in a window?", "Its exact location within that window", "The value of the maximum", "All evidence that a strong activation occurred", "Two windows with the same maximum in different positions have identical max-pooled outputs unless indices are also stored."),
      [(f"A receptive field spans {r} pixels. Adjacent outputs are {j} pixel{'' if j == 1 else 's'} apart. Add a width-three layer. What is the new field size?", r+2*j, f"The new field covers two extra steps of size {j} beyond its original {r} pixels.") for r,j in ((3,1),(4,2),(8,4),(7,2))]),

    L("augmentation", "Augment without changing the answer",
      "Training images rarely cover every camera angle or lighting condition. Augmentation creates controlled variations. The key assumption is that the chosen transformation preserves the label, or that you can transform the label along with the image.",
      "A horizontal flip may preserve a photo’s object category while reversing an arrow. A location label must follow the transformation. Split original examples before creating variants, and use a documented evaluation distribution so that test results remain comparable.",
      "horizontal flip of a pixel index → x′ = W − 1 − x",
      "In a width-eight image the valid indices run from 0 through 7. A point at x = 2 moves to 5. Flipping again returns to 2. Bounding boxes expressed as continuous edges use a different convention.",
      """row = [0, 0, 1, 0, 0, 0, 0, 0]
x = row.index(1)
flipped = row[::-1]
print(x, flipped.index(1))
assert flipped.index(1) == len(row)-1-x
assert flipped[::-1] == row""",
      "Replace the dot with an arrow pointing left. Write down both the new pixel coordinates and the correct direction label after flipping.",
      ("When should you split originals and their augmented copies?", "Split originals first and keep their variants together", "Randomly after producing all variants", "Only after evaluating the model", "Near-duplicate copies across training and testing can exaggerate performance on genuinely unseen images."),
      [(f"A row has {w} pixels indexed from zero. After horizontal flipping, where does pixel {x} land?", w-1-x, f"The last index is {w-1}. Subtract {x} from that index.") for w,x in ((8,1),(10,9),(16,4),(5,2))]),

    L("overlap", "Score a segmentation mask",
      "A segmentation model predicts a label for every pixel. When the target covers a small area, labeling everything as background can look excellent by pixel accuracy. Intersection over union measures how well the predicted foreground overlaps the reference.",
      "The intersection contains pixels marked foreground by both masks. The union counts every pixel marked by either mask once. Report whether you pool counts across images or average image scores. Empty unions require an explicit handling policy.",
      "IoU = TP / (TP + FP + FN)",
      "The reference contains six pixels, the prediction five and four are shared. The union has 6 + 5 − 4 = 7 pixels. IoU is 4/7, about 0.571.",
      """truth = {1, 2, 3, 4, 5, 6}
pred = {3, 4, 5, 6, 7}
union = truth | pred
print("IoU:", len(truth & pred)/len(union) if union else None)
print("Missed pixels:", sorted(truth - pred))""",
      "Add one true pixel and one false pixel separately. Compare their effects. Also test two empty masks and defend how you would report them.",
      ("Why can all-background accuracy be high?", "Background may occupy almost every pixel", "IoU rewards all background predictions", "Every pixel must be foreground", "Accuracy counts correct background pixels. Foreground IoU excludes true negatives, so it exposes a missed object."),
      [(f"Two masks have {a} and {b} foreground pixels with intersection {i}. What is their IoU?", i/(a+b-i), f"The union has {a+b-i} pixels after subtracting the overlap once. Divide {i} by that union.") for a,b,i in ((5,7,4),(8,10,8),(4,6,2),(7,3,0))])
]
