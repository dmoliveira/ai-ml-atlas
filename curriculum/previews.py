"""Plain text descriptions of the chapter art, lab activities and actual poster frames."""


def card(cover, experiment, diagram):
    return dict(cover=cover, experiment=experiment, diagram=diagram)


PREVIEWS = {
    1: card(
        "A blue and a golden python weave an infinity sign among small squares.",
        "Move one outlier in a week of counts. Watch the mean and median, then try different forecasts to minimize absolute or squared error.",
        "Seven daily counts appear beside the mean, median and an adjustable forecast.",
    ),
    2: card(
        "An orange sun rises behind a landscape of teal wireframe hills.",
        "Rotate a 3D loss surface and take gradient descent steps. Change the learning rate to see when a coordinate oscillates or diverges.",
        "An orange starting point sits on the side of a blue quadratic loss surface.",
    ),
    3: card(
        "A microscope focuses on a bright sample between green branches.",
        "Move a classification threshold across labeled readings. Use the confusion matrix to compare the cost of a missed fault with a false alarm.",
        "A cutoff separates fault scores into alarms and no alarms above a confusion matrix.",
    ),
    4: card(
        "A coral route connects points across a mountain range to a white flag.",
        "Route a rover with A* on a weighted grid. Adjust the cost of gravel and the Manhattan distance heuristic, then compare route cost and nodes expanded.",
        "A straight route across the gravel strip runs through the explored area of a grid.",
    ),
    5: card(
        "A rising red line passes through a field of white points over a blue sea.",
        "Fit a line to nine points by changing the slope and intercept. Read the residuals and compare mean squared error, RMSE and R².",
        "Dotted vertical residuals connect blue observations to a fitted regression line.",
    ),
    6: card(
        "Red and blue flocks of paper birds fly on opposite sides of a curved boundary.",
        "Move a query between two classes and change k. Count the nearest neighbors and see how each vote alters the k-NN decision boundary.",
        "Teal circles and orange triangles define regions around a movable black query point.",
    ),
    7: card(
        "A branching orange tree stands against low hills and a yellow sky.",
        "Fit a sequence of decision stumps to residuals. Vary the learning rate and number of trees to see how gradient boosting reduces training error.",
        "A horizontal prediction line starts at the mean of a stepped set of blue target values.",
    ),
    8: card(
        "Orange, pink and teal clusters of stars lie inside overlapping ellipses.",
        "Turn a projection axis through a 3D point cloud. Compare captured variation with reconstruction error and relate the best direction to PCA.",
        "An orange axis crosses a 3D point cloud with lines from each point to its projection.",
    ),
    9: card(
        "Three layers of glowing nodes connect across a dark sky.",
        "Build a peak from three ReLU units. Move the input, inspect the hidden activations and trace the weighted sum through a neural network.",
        "Three hidden units feed a single output beside the triangular response curve.",
    ),
    10: card(
        "A camera faces a green leaf whose edge breaks into square pixels.",
        "Slide a 3 × 3 kernel over an 8 × 8 image. Compare edge filters with averaging, multiply the pixel values by hand and inspect the output grid.",
        "A highlighted image patch and a vertical edge kernel produce a signed response map.",
    ),
    11: card(
        "A thin yellow signal follows the shape of a breaking ocean wave.",
        "Sample a cosine wave at different rates. Overlay the alias and compare the signal frequency with the Nyquist frequency to explain identical samples.",
        "Dots mark sample times along the rising and falling sections of a cosine wave.",
    ),
    12: card(
        "An open red book sends curling pages toward a network of connected squares.",
        "Inspect a token’s attention weights in a transformer heatmap. Adjust softmax temperature, hide future keys and check which weights become zero.",
        "A heatmap highlights the attention row for the word sees and shows its six weights as bars.",
    ),
    13: card(
        "A magnifying glass enlarges red and blue books on a library shelf.",
        "Rotate a query among ten document vectors. Switch between cosine similarity and inner product to see when vector length changes the ranking.",
        "An orange query and the three closest matches appear beside a ranked list of ten documents.",
    ),
    14: card(
        "Blue pixels form the left wing of a butterfly with an orange right wing.",
        "Add Gaussian noise to a ring of points. Change the retained signal and the noise estimate to measure how diffusion amplifies reconstruction error.",
        "A noisy ring of samples sits beside a reconstructed circle with tightly clustered points.",
    ),
    15: card(
        "A small robot looks for a path through a green maze to a red flag.",
        "Run value iteration on a grid with a goal, a pit and walls. Adjust the discount factor and count the sweeps needed to change the first move.",
        "A grid marks a starting cell, a goal and a pit before the first value update.",
    ),
    16: card(
        "A red rocket launches beside a row of radio telescopes under the stars.",
        "Stress-test a classifier with a score shift on one device family. Compare overall and subgroup recall, then apply a model release rule.",
        "Two rows show which faults a classifier catches or misses in each device family.",
    ),
}
