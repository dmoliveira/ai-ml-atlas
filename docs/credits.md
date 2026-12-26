# Media and third-party notices

The original course materials are published by Diego Marinho under the [MIT license](../LICENSE). Third-party software, fonts and source data retain their own licenses.

## Course materials

- [Illustrations](art.md) includes the generation prompts. The banner and 16 chapter covers are original GPT Image generations, compressed to WebP. The icons for the Atlas itself were drawn as SVG. The [smaller WebP files](../public/art/small) are resized encodings of the same originals for cards and small screens.
- The Python projects generate the [reference plots](../public/plots). The digit experiments use a subset of the [UCI Optical Recognition of Handwritten Digits dataset](https://doi.org/10.24432/C50P49) by E. Alpaydin and C. Kaynak, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [data attribution and transformations](../public/plots/CREDITS.md).
- The ten [illustrated Python tutorials](../public/plots/tutorials) use original diagrams drawn with [Matplotlib](../scripts/tutorial_figures.py). The examples and their calculated values come from [the tutorial scripts](../public/python/tutorials).
- Lesson audio and video narration use synthetic English speech generated locally with [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) and [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx). The voice is `af_heart`. Model and voice weights are external build inputs. The narration reads the two introductory paragraphs immediately after the lesson’s audio player. Lab transcripts are available under the videos and as [WebVTT files](../public/video).
- The movies use [the lab renderer](../src/labs/draw.js) and the same model calculations as the live controls. Playwright, Canvas, FFmpeg and WebP tools produce the media. There is no background music.
- Readings link directly to their authors, institutions, primary papers and software manuals. Each chapter lists its sources. Links are for further study and imply no endorsement.

## Files served by the website

| Component | Source | License |
| --- | --- | --- |
| Pyodide 314.0.8 | [Source at the distributed release](https://github.com/pyodide/pyodide/tree/314.0.8) | [MPL 2.0](../public/licenses/pyodide.txt) |
| CPython 3.14.2, including the standard library | [Upstream release](https://github.com/python/cpython/tree/v3.14.2) | [Python license](../public/licenses/cpython.txt) |
| Lucide icons | [Lucide](https://github.com/lucide-icons/lucide) | [Icon licenses](../public/licenses/lucide.txt) |
| DM Sans | [Google Fonts](https://fonts.google.com/specimen/DM+Sans) | [SIL OFL](../public/licenses/dm-sans.txt) |
| Manrope | [Google Fonts](https://fonts.google.com/specimen/Manrope) | [SIL OFL](../public/licenses/manrope.txt) |
| JetBrains Mono | [JetBrains](https://www.jetbrains.com/lp/mono/) | [SIL OFL](../public/licenses/jetbrains-mono.txt) |

The runtime files are copied unmodified from the locked npm package by [scripts/runtime.js](../scripts/runtime.js). Fonts, icons, Python, lesson media and illustrations are served with the site. A normal lesson does not depend on a remote model, a font CDN or an analytics service.
