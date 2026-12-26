from . import problem

QUESTIONS = {
    9: problem(
        "Trace a neural network from inputs to loss and back through the gradients. Train on minibatches in PyTorch and compare regularization choices.",
        "backprop",
        "Can a large error produce zero gradient?",
        "A hidden unit computes h = max(0, wx + b). Its prediction is h and the loss is ½(h − 5)². Use x = 2, w = 1 and b = −3. Trace the prediction, loss and gradient with respect to w. Would a larger learning rate help this example?",
        "The input to the activation is 2 − 3 = −1. The output is zero and the loss is 12.5. The derivative of the loss with respect to h is −5, but the local ReLU derivative is zero. Multiplying through gives −5 × 0 × 2 = 0. Increasing the learning rate still gives a zero update from this example.",
        "Keep the weights. Replace ReLU with a leaky version whose negative slope is 0.1. What gradient reaches w now?",
        "The hidden output is −0.1. The derivative is (−0.1 − 5) × 0.1 × 2 = −1.02. A positive step size now increases w. The example isolates the activation. Other training samples could also move an ordinary ReLU back into its active region.",
    ),
    10: problem(
        "Trace image tensors through convolution, padding, stride and pooling. Design a small classifier and evaluate how image transformations affect it.",
        "stride-padding",
        "Do two small filters see as far as one large filter?",
        "A network applies two successive 3 × 3 convolutions with stride one, no dilation and no padding. Starting with a 9 × 9 image, find the final width and the input region that could affect one output. Compare a single 5 × 5 convolution.",
        "The widths go from 9 to 7 to 5. One second-layer pixel reads a 3 × 3 group in the first map. Those overlapping windows span five original rows and columns. The single 5 × 5 filter has the same spatial extent and output width. The two networks can still compute different functions.",
        "Use one input channel, one hidden channel and one output channel. Then widen only the hidden layer to four channels. In each case compare the number of kernel weights, excluding biases.",
        "The one-channel stack has 9 + 9 = 18 weights. Four hidden channels give 9 × 4 + 9 × 4 = 72. The single large filter uses 25. A stack of smaller kernels can have more parameters when its intermediate representation is wide.",
    ),
    11: problem(
        "Construct time series windows and compare seasonal, linear and recurrent forecasts. Check exactly which measurements are available at each decision.",
        "rolling-origin",
        "What can the forecaster know at noon?",
        "At 12:00 you issue a forecast for 15:00. A reading timestamped at an hour arrives 90 minutes later. You need three hourly observations as inputs. Which timestamps can populate the window, and when would the target be available for scoring?",
        "The reading for 10:00 arrives at 11:30. The one for 11:00 arrives at 12:30. The latest usable window is therefore 08:00, 09:00 and 10:00. The target for 15:00 arrives at 16:30. The prediction is three hours ahead of the decision and five hours ahead of the latest usable measurement.",
        "At noon you also refit the model using labels that have already arrived. What is the latest hourly training origin for the same three-hour forecast task?",
        "A training origin at 07:00 needs the 10:00 label, available at 11:30. The 08:00 origin would need the 11:00 label, which has not arrived. Use 07:00 as the last origin and reconstruct every earlier feature window with the same delay rule.",
    ),
    12: problem(
        "Build attention from queries, keys and values. Trace the effect of causal masks and compare a tiny transformer with and without informative context.",
        "causal-mask",
        "Should masking happen before or after softmax?",
        "A query has three attention scores. Their exponentials are 2, 3 and 5. The third position is in the future. A teammate takes softmax, then sets the third weight to zero. What context value results for scalar values 10, 20 and 100?",
        "The unmasked weights are 0.2, 0.3 and 0.5. Zeroing the third leaves a row sum of 0.5. The weighted output is 0.2 × 10 + 0.3 × 20 = 8. A causal mask applied before normalization leaves weights 2/5, 3/5 and 0, giving 16. The missing normalization changes the scale of the representation.",
        "Can a post-softmax implementation ever produce the same result? Describe its failure case.",
        "Renormalizing the surviving weights by their sum gives 0.4 and 0.6 here. That division needs positive surviving mass. If every key is masked, the denominator is zero. Specify how to skip such queries or handle their output explicitly. In finite precision even a tiny surviving mass may round to zero.",
    ),
}
