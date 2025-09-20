# Scribe ✨ - Dynamic Handwriting Document Generator

Scribe is a full-stack web application designed to transform user-typed text into authentic-looking handwritten documents. It provides a simple, intuitive interface for generating multi-page documents in various styles.

## Core Features

* **Multi-Page Document Creation:** Dynamically add and edit multiple pages of text.
* **Style Customization:**
    * **Font Selection:** Choose from a curated list of handwriting fonts.
    * **Ink Color:** Select from multiple ink colors (e.g., black, blue, red).
    * **Page Backgrounds:** Apply different page textures like plain white or ruled paper.
* **Dual-Format Output:** Download the final document as a multi-page **PDF** or a single preview **PNG** image.
* **Dual-Mode Generation (Planned):**
    * **Basic Mode:** A precise, font-based rendering engine.
    * **Advanced Mode (WIP):** A planned generative AI model (Pix2Pix GAN) to synthesize highly realistic and variable handwriting.

---

## Tech Stack

* **Backend:** Python 3.10 with **Flask**
* **Image Processing:** Pillow (PIL)
* **PDF Generation:** fpdf2
* **Frontend:** HTML, CSS, JavaScript
* **ML Framework (for Advanced Mode):** TensorFlow 2.10

---

## Setup and Installation

Follow these steps to run the project locally.

### Prerequisites

* Python 3.10.11
* Git
