import {
  tutorialById,
  pad,
  chapters,
  chapter,
  lessonById,
  byKey,
  site,
} from "./data.js";
import { routes, personal, absolute } from "./urls.js";
import { esc } from "./ui.js";

const pages = {
  tutorials: [
    "Python machine learning tutorials for ten libraries",
    "Practice NumPy, pandas, SciPy, scikit-learn, PyTorch and more. Follow three steps, check the output and download a runnable notebook for each Python library.",
  ],
  "case-studies": [
    "16 AI and machine learning case studies in Python",
    "Run small Python experiments on data leakage, model evaluation, transformer memory and more. Compare results, inspect the evidence and decide what to do.",
  ],
  glossary: [
    "AI and machine learning glossary with examples",
    "Look up 96 AI and machine learning terms, from baseline models to RAG. See a Python example and diagnose a common mistake for each concept.",
  ],
  "": [
    "Free AI & machine learning course with Python",
    "Learn AI from your first Python model to transformers and vector search. Run code, explore visual labs and test your ideas in 16 CPU projects.",
  ],
  curriculum: [
    "Machine learning curriculum from beginner to advanced",
    "Explore 96 Python lessons in four years of AI and machine learning, from data preparation and linear algebra to deep learning and ML systems.",
  ],
  guide: [
    "How to study AI and machine learning in eight semesters",
    "Plan a self-paced AI course with prerequisites, project worksheets, peer review questions and an assessment rubric for each semester.",
  ],
  labs: [
    "Interactive machine learning labs in 2D and 3D",
    "Explore gradient descent, PCA, neural networks, attention and vector search. Change the inputs, trace the math and export your results.",
  ],
  projects: [
    "16 machine learning projects with Python notebooks",
    "Train models on a CPU with scikit-learn, XGBoost, PyTorch, Transformers and FAISS. Download scripts and compare your plots with reference runs.",
  ],
  community: [
    "Study groups and machine learning discussions",
    "Get feedback on a Python experiment, ask a question about an AI lesson or start a study group with classmates on GitHub Discussions.",
  ],
  learning: [
    "My learning",
    "Manage private bookmarks, lesson notes, saved experiments and portable progress backups.",
  ],
  review: [
    "Review practice",
    "Revisit numerical problems from your personal study record.",
  ],
  missing: [
    "Page not found",
    "Return to the course directory and find a lesson, lab or project.",
  ],
};

const titles = [
  [
    "Python for data analysis and prediction",
    "Mean vs median with outliers",
    "Forecast bike demand with pandas",
  ],
  [
    "Linear algebra, probability and gradient descent",
    "Explore gradient descent in 3D",
    "Calibrate a sensor with NumPy and SciPy",
  ],
  [
    "Model evaluation, leakage and calibration",
    "Precision, recall and threshold costs",
    "Detect data leakage with group splits",
  ],
  [
    "AI search, heuristics and game trees",
    "Find a low-cost route with A*",
    "Compare rover routes with Python and NetworkX",
  ],
  [
    "Regression, regularization and logistic models",
    "Fit a line and inspect regression errors",
    "Predict server power draw with regression",
  ],
  [
    "Classification with k-NN, naive Bayes and SVMs",
    "Visualize k-NN decision boundaries",
    "Compare classifiers on two interlocking moons",
  ],
  [
    "Decision trees, random forests and XGBoost",
    "Gradient boosting and residuals",
    "Compare XGBoost, random forests and a tree",
  ],
  [
    "Clustering, PCA and dimensionality reduction",
    "Principal component analysis in 3D",
    "Cluster handwritten digits in scikit-learn",
  ],
  [
    "Neural networks and backpropagation",
    "Visualize a ReLU neural network",
    "Train an XOR neural network in PyTorch",
  ],
  [
    "Computer vision and convolutional networks",
    "Explore convolution filters on pixels",
    "Recognize handwritten digits with PyTorch",
  ],
  [
    "Time series forecasting and recurrent networks",
    "See aliasing by sampling a signal",
    "Forecast hourly demand with a GRU",
  ],
  [
    "Transformers, tokenization and attention",
    "Explore attention and causal masks",
    "Train a tiny BERT model from scratch",
  ],
  [
    "Vector search, FAISS and retrieval-augmented generation",
    "Cosine similarity and vector neighbors in 3D",
    "Build and evaluate a FAISS vector index",
  ],
  [
    "Generative models, sampling and diffusion",
    "Explore diffusion noise schedules",
    "Learn to denoise points with PyTorch",
  ],
  [
    "Reinforcement learning and Q-learning",
    "Value iteration on a grid",
    "Teach a rover a policy with Q-learning",
  ],
  [
    "Responsible ML, data drift and model monitoring",
    "Stress-test a model release",
    "Audit a classifier before deployment",
  ],
];
const author = {
  "@type": "Person",
  name: "Diego Marinho",
  url: "https://github.com/dmoliveira",
};
const courseId = site + "#course";
function describe(key) {
  if (pages[key]) return pages[key];
  const [kind, slug] = key.split("/"),
    c = chapter(byKey.get(key).id);
  if (kind === "tutorial") {
    const t = tutorialById.get(slug);
    return [t.title, t.summary];
  }
  const [name, lab, project] = titles[c.id - 1];
  if (kind === "chapter")
    return [
      name,
      c.summary +
        " Practice with " +
        c.libraries.slice(0, 2).join(" and ") +
        ".",
    ];
  if (kind === "lab") return [lab + " · Lab", c.preview.experiment];
  if (kind === "case")
    return [c.caseStudy.topic + " · Python case study", c.caseStudy.summary];
  if (kind === "project") return [project + " · Project", c.projectDescription];
  const l = lessonById.get(slug);
  return [l.concept.title, l.concept.definition];
}
function trail(key) {
  const item = byKey.get(key);
  const [kind] = key.split("/");
  const path = [["", "Home"]];
  if (kind === "lesson" || kind === "chapter")
    path.push(["curriculum", "Curriculum"]);
  if (kind === "tutorial") path.push(["tutorials", "Python tutorials"]);
  if (kind === "case") path.push(["case-studies", "Case studies"]);
  if (kind === "project") path.push(["projects", "Projects"]);
  if (kind === "lab") path.push(["labs", "Labs"]);
  if (kind === "lab" || kind === "lesson")
    path.push(["chapter/" + item.id, chapter(item.id).title]);
  path.push([key, item?.title ?? pages[key][0]]);
  return path.map(([k, name], j) => ({
    "@type": "ListItem",
    position: j + 1,
    name,
    item: absolute(k),
  }));
}

function schema(key, title, description, url, image) {
  const item = byKey.get(key);
  const info = {
    name: title,
    description,
    url,
    image,
    inLanguage: "en",
    isAccessibleForFree: true,
    author,
  };
  if (!key)
    return {
      "@context": "https://schema.org",
      "@type": "Course",
      "@id": courseId,
      ...info,
      provider: author,
      teaches: chapters.map((c) => c.title),
      educationalLevel: "Undergraduate",
      hasPart: chapters.map((c) => ({
        "@type": "LearningResource",
        name: c.title,
        url: absolute("chapter/" + c.id),
      })),
    };
  const primary = item
    ? {
        "@type": "LearningResource",
        ...info,
        isPartOf: { "@id": courseId },
        educationalLevel: "Undergraduate",
        learningResourceType: item.type,
        teaches: item.type === "Case study" ? item.description : item.title,
      }
    : { "@type": key === "community" ? "WebPage" : "CollectionPage", ...info };
  return {
    "@context": "https://schema.org",
    "@graph": [
      primary,
      { "@type": "BreadcrumbList", itemListElement: trail(key) },
    ],
  };
}

export function metadata(key) {
  const [label, description] = describe(key);
  const title = label + " | AI/ML Atlas";
  if (personal.has(key) || !routes.has(key))
    return { title, description, indexable: false };
  const item = byKey.get(key),
    url = absolute(key);
  const [kind, slug] = key.split("/");
  const c = item && chapter(item.id);
  let image = site + "art/" + (item?.id ?? "atlas") + ".webp";
  let imageAlt =
    c?.preview.cover ?? "A field robot reads a book above an alpine lake.";
  if (kind === "tutorial") {
    image = site + "plots/tutorials/" + slug + ".png";
    imageAlt = tutorialById.get(slug).alt;
  } else if (kind === "lab") {
    image = site + "video/" + c.id + ".webp";
    imageAlt = c.preview.diagram;
  } else if (kind === "project") {
    image = site + "plots/" + pad(c.id) + ".png";
    imageAlt = c.observed;
  }
  return {
    title,
    description,
    indexable: true,
    url,
    image,
    imageAlt,
    type: item ? "article" : "website",
    schema: schema(key, label, description, url, image),
  };
}

export function headMarkup(key) {
  const m = metadata(key);
  const tag = (attr, k, v) =>
    `<meta data-page ${attr}="${k}" content="${esc(v)}">`;
  const tags = [
    `<title data-page>${esc(m.title)}</title>`,
    tag("name", "description", m.description),
  ];
  if (!m.indexable) tags.push(tag("name", "robots", "noindex,follow"));
  else {
    tags.push(`<link data-page rel="canonical" href="${esc(m.url)}">`);
    for (const [k, v] of Object.entries({
      title: m.title,
      description: m.description,
      url: m.url,
      type: m.type,
      site_name: "AI/ML Atlas",
      image: m.image,
      "image:alt": m.imageAlt,
    }))
      tags.push(tag("property", "og:" + k, v));
    tags.push(tag("name", "twitter:card", "summary_large_image"));
    // Prevent authored lesson text from closing a script element.
    tags.push(
      `<script data-page type="application/ld+json">${JSON.stringify(m.schema).replaceAll("<", "\\u003c")}</script>`,
    );
  }
  return tags.join("\n");
}

export function setHead(key) {
  if (document.head.dataset.route === key) return;
  document.head.querySelectorAll("[data-page]").forEach((el) => el.remove());
  document.head.insertAdjacentHTML("beforeend", headMarkup(key));
  document.head.dataset.route = key;
}
