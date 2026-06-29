# Markdown Parser 

<div align="center">

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue?style=for-the-badge&logo=python)
![License](https://img.shields.io/badge/license-MIT-green?style=for-the-badge)
![Install via Pip](https://img.shields.io/badge/Install-via%20Pip-orange?style=for-the-badge&logo=pip)

![Feature](https://img.shields.io/badge/MD→DOC-lightblue?style=for-the-badge&logo=markdown)
![Feature](https://img.shields.io/badge/HTML-support-yellow?style=for-the-badge&logo=html5)
![Feature](https://img.shields.io/badge/JSON-support-teal?style=for-the-badge&logo=json)


**The ultimate AI-to-Document pipeline for modern developers.**

[Features](#-key-features) • [Installation](#-installation) • [Quick Start](#-quick-start) • [Customization](#-advanced-customization)

</div>

---

`markdown-parser` is a high-performance Python package designed specifically for AI developers. Instead of simple text conversion, it transforms unstructured AI responses into **production-ready**, visually stunning documents and structured data.

If you are building an AI application and need to export responses into a format that looks like it was designed by a professional agency, this is your tool.

---

## ✨ Key Features

### 🌐 Professional HTML Converter
*   **AI-Dashboard Aesthetic:** Generates standalone HTML with a modern, card-based layout.
*   **Dynamic Themes:** Built-in Light and Dark mode toggle.
*   **Syntax Highlighting:** Integrated with Prism.js for beautiful code blocks.
*   **Responsive Design:** Fully mobile-responsive using the "Inter" typography system.

### 📄 Corporate Word (.docx) Converter
*   **High-Fidelity Typography:** Granular control over font families, sizes, and line spacing.
*   **Semantic Heading Control:** Customizable styles for H1 through H6 (including alignment and colors).
*   **Corporate Layout:** Tuned for executive reports with Indigo accents and professional vertical spacing.

### ⚙️ Semantic JSON Converter
*   **Block-Based AST:** Transforms text into a structured array of semantic blocks (`heading`, `paragraph`, `code_block`, `table`, `list`).
*   **Frontend Ready:** Optimized for React, Vue, or Flutter apps to render AI responses via custom UI components.

---

## 📦 Installation

You can install this package directly from GitHub using `pip`. This ensures you always have the latest version.

```bash
# Install directly from GitHub
pip install git+https://github.com/YOUR_USERNAME/markdown-parser.git
```

*Replace `YOUR_USERNAME` with your actual GitHub username.*

---

## 🚀 Quick Start

The package uses a **Facade Design Pattern**, providing a single entry point (`MarkdownConverter`) to access all conversion engines.

```python
import markdown_parser

# 1. Initialize the orchestrator
parser = markdown_parser.MarkdownConverter()

md_text = """
# 🏆 AI Project Report
This is a **professional** response.

## 🛠 Technical Specs
- High Performance
- Low Latency

    ```python
    print("Hello World")
    ```

| Feature | Status |
| :--- | :--- |
| JSON | Ready |
| HTML | Ready |
"""
    # 🚀 Convert to HTML (Web)
    html_output = parser.to_html(md_text, theme="dark", title="Project Analysis")
    with open("index.html", "w") as f:
        f.write(html_output)

    # 🚀 Convert to Word (Corporate)
    parser.to_word(md_text, filename="Report.docx")

    # 🚀 Convert to JSON (API/App)
    json_output = parser.to_json(md_text)
    print(json_output)
```

---

## 🛠 Advanced Customization

### Word Document Styling
You can completely override the document's design by passing a `custom_styles` dictionary:

```python
custom_look = {
    'H1': {'size': 30, 'font': 'Georgia', 'align': 'CENTER', 'color': (0, 0, 0)},
    'Body': {'size': 12, 'font': 'Times New Roman', 'spacing': 1.5}
}
parser.to_word(md_text, filename="custom.docx", custom_styles=custom_look)
```

### HTML Theme Options
The HTML converter supports `theme="light"` and `theme="dark"` as defaults, ensuring your content fits the user's environment.

---

## 📂 Project Structure

```text
markdown-parser/
├── markdown_parser/
│   ├── __init__.py           # Package entry point
│   ├── converter.py          # Main Facade Class (The Orchestrator)
│   └── converters/           # Logic Layer
│       ├── __init__.py       # Engine exports
│       ├── html_converter.py # HTML/CSS Logic
│       ├── doc_converter.py  # DOCX/XML Logic
│       └── json_converter.py # Semantic AST Logic
├── README.md
├── requirements.txt
└── setup.py
```

---

## 📜 License
Distributed under the MIT License. See `LICENSE` for more information.

<div align="center">

**Built for the AI Era. 🚀**

</div>