# NoirDot Rendering Engine 🌑

**NoirDot** is a specialized rendering engine designed to transform raster images into high-contrast, screenprint-style dot representations. Optimized for physical reproduction—such as pens, markers, Risograph, and screenprinting—it prioritizes **tonal structure** and **visual clarity** over raw pixel-level color accuracy.

The project follows a **"clarity over cleverness"** philosophy, utilizing a strictly linear, single-pass pipeline composed of small, stateless components to keep data transformations explicit and predictable.

---

## 🚀 Key Features

* **Contrast-First Policy**: Preserves global contrast relationships; tone inversion is strictly prohibited to maintain image legibility.
* **Global Tone Analysis**: Evaluates the relative brightness structure of the entire image rather than making local, isolated decisions.
* **Tone-Constrained Palette Assignment**: Restricts color choices to specific "tone buckets," ensuring dark image tones map only to dark palette options.
* **Temperature Bias**: Preserves the original mood by applying warm/cool color preferences within specific tone buckets.
* **Print-Ready Output**: Generates uniformly sized dots with centered alphanumeric labels for physical reproduction.

---

## 🏗 Architecture & Project Structure

The codebase mirrors the conceptual pipeline one-to-one. All processing revolves around immutable data structures, primarily the **Dot object**, which is progressively enriched as it moves through the pipeline.



### Directory Layout
* `pipeline.py`: Orchestrates the entire pipeline and enforces stage order.
* `config.py`: Handles centralized configuration and unit conversions (e.g., mm to px).
* `palette.py`: Loads palette JSON, parses hex colors, and assigns tone buckets.
* `page.py`: Normalizes aspect ratios and applies margins to the source image.
* `grid.py`: Computes the physical dot layout (hexagonal/staggered).
* `sampling.py`: Converts pixel data into dot samples using neighborhood averaging.
* `tone.py` & `bucketing.py`: Perceived brightness analysis and discrete tone partitioning.
* `mapping.py`: Performs palette label assignment based on tone and temperature constraints.
* `render.py`: Draws the final dot output and labels.

---

## 🛠 The NoirDot Pipeline

The engine operates in **Dot Space**, the primary working domain where normalization and analysis occur before a single pixel is rendered.

1.  **Input Acquisition**: Load image, palette JSON, and configuration.
2.  **Page Preparation**: Normalize the image into a print-aligned layout.
3.  **Dot Grid Generation**: Define fixed dot coordinates in a deterministic layout.
4.  **Dot Sampling**: Compute average color per dot to suppress pixel noise.
5.  **Local Stability**: Remove intra-region noise while preserving high-contrast edges.
6.  **Global Tone Analysis**: Establish a relative ordering of tones across the entire image.
7.  **Tone Bucketing**: Partition dots into tonal roles (e.g., Bold, Balanced, or Detailed).
8.  **Palette Analysis**: Categorize the ink set by brightness and temperature.
9.  **Palette Assignment**: Assign labels based on tone first, then temperature bias.
10. **Final Rendering**: Produce the print-ready image and diagnostic debug maps.

---

## ⚙️ Configuration Parameters

Control the engine's behavior via the `RenderConfig`:

| Parameter | Description |
| :--- | :--- |
| **Bucket Count** | Number of discrete tone buckets (usually 6, 7, or 8). |
| **Dot Diameter** | The physical size of each rendered dot in pixels. |
| **Gap Size** | The space between dots in the grid. |
| **Sampling Radius** | The pixel neighborhood used for color averaging. |
| **Warm/Cool Bias** | The strength of temperature influence on color selection. |

---

## 🔍 Invariants & Validation

To maintain the NoirDot design standard, the following rules are strictly enforced:

* **Tone Before Color**: Tone decisions must always precede color selection.
* **No Tone Inversion**: Palette colors can never cross their assigned tone boundaries.
* **Stateless Flow**: Data only flows forward; there are no silent fallbacks.

### Debug Artifacts
The engine generates diagnostic images for every stage, including **Tone Maps** (visualizing brightness structure) and **Sample Maps** (visualizing dot-space color).

---

> **The Mosaic Analogy:** Think of NoirDot like a professional mosaic artist. Instead of trying to copy a photograph exactly (pixel accuracy), the artist first decides which areas must be dark or light to keep the image readable from a distance (**Tone Analysis**). They then organize their supply of tiles into "dark," "medium," and "light" piles (**Bucketing**). Finally, they pick a tile that fits the required darkness but chooses a "warm" or "cool" version to match the original feel of that spot (**Mapping**).

---