# Markdown Parser 4 AI

<img width="1376" height="590" alt="banner" src="https://github.com/user-attachments/assets/a6808e15-6e4d-4e0e-b946-cb0997468e23" />


<div align="center">

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue?style=for-the-badge&logo=python)
![License](https://img.shields.io/badge/license-MIT-green?style=for-the-badge)
![Install via Pip](https://img.shields.io/badge/Install-via%20Pip-orange?style=for-the-badge&logo=pip)

![Feature](https://img.shields.io/badge/MD→DOC-lightblue?style=for-the-badge&logo=markdown)
![Feature](https://img.shields.io/badge/HTML-support-yellow?style=for-the-badge&logo=html5)
![Feature](https://img.shields.io/badge/JSON-support-teal?style=for-the-badge&logo=json)

**The ultimate AI-to-Document pipeline for modern developers. Converts unstructured markdown responses into gorgeous HTML, DOCX, and JSON structured data.**

[Features](#-key-features) • [Installation](#-installation) • [Quick Start](#-quick-start) • [Customization](#-advanced-customization) • [Project Structure](#-project-structure)

</div>

---

`markdown-parser` is a high-performance Python package designed specifically for AI developers. Instead of simple text conversion, it transforms unstructured AI responses into **production-ready**, visually stunning documents and structured data without disrupting the semantic meaning.

If you are building an AI application and need to export raw LLM responses into formats that look like they were designed by a professional agency, this is your tool.

---

## ✨ Key Features

### 🌐 Professional HTML Converter
*   **Designer Documentation Layout**: Restructures markdown into a sticky 2-column flex/grid design (280px sidebar, 1fr content card). On wide viewports, the Table of Contents sits locked beside the content card.
*   **TOC Active-Scroll Section Tracking**: Built-in IntersectionObserver automatically highlights and indents TOC links as the user scrolls.
*   **Dynamic Light/Dark Themes**: Floating theme toggle button (Light/Dark) persistent via browser `localStorage`.
*   **Mermaid Dynamic Rendering**: Stores raw diagram code and re-renders SVG nodes in real-time when the theme changes (using a data-attribute re-render strategy).
*   **MathJax integration**: Auto-renders inline math (`$...$`, `\(...\)`) and block math (`$$...$$`, `\[...\]`) dynamically.
*   **Copy-to-Clipboard & Syntax Highlighting**: Auto-loads PrismJS highlights for any language, and adds a copy button to code blocks on hover.
*   **Aesthetic Typography Highlights**: Accent-colored bullets, custom pink/rose inline code (`code`), and highlighted bold text.

### 📄 Corporate Word (.docx) Converter
*   **Beautiful Corporate Color Palette**: Configured with a Midnight Navy `(15, 23, 42)` (H1), Slate Navy `(51, 65, 85)` (H2), Slate Grey `(71, 85, 105)` (minor headings), and Teal `(13, 148, 136)` accents.
*   **DOM-Based HTML Pipeline**: Converts markdown to HTML first and walks the tree with BeautifulSoup, ensuring nested elements and tables never break formatting.
*   **Rich Inline Elements in Tables**: Hyperlinks, bold words, and italics format correctly inside tables, quotes, and lists.
*   **Clickable Hyperlinks**: Inject true, clickable blue/underlined hyperlinks in Word.
*   **Pygments Static Highlighting**: Colorizes python, javascript, sql, etc., code blocks statically inside Word, wrapped in background-shaded panels with a left accent border.
*   **Checklist Bullet Symbols**: Translates raw checkboxes (`- [x]` / `- [ ]`) into neat check symbols (`☑` / `☐`).

### ⚙️ Semantic JSON Converter
*   **DOM-Based Walk**: Converts unstructured text into a clean block array using BeautifulSoup.
*   **Recursive List Nests**: Parses lists hierarchically (preserving children sub-lists) rather than flattening them.
*   **Rich Text Spans (Runs)**: Paragraphs and lists expose a `runs` array detailing character-level properties (`bold`, `italic`, `code`, `link`) per segment for easy rich-text client rendering.
*   **Metadata Statistics**: Provides statistics on word counts, reading time, block type distributions, lists of links, and code languages.

---

## 📦 Installation

You can install this package directly from GitHub using `pip`. 

```bash
# Install directly from GitHub
pip install git+https://github.com/Kalyan9639/Markdown-Parser-4-AI.git
```

---

## 🚀 Quick Start

The package uses a **Facade Design Pattern**, providing a single entry point (`MarkdownConverter`) to access all conversion engines.

```python
import markdown_parser

# 1. Initialize the orchestrator
parser = markdown_parser.MarkdownConverter()

md_text = """
# 🚀 Enterprise Solution Proposal: Next-Gen AI Hub

## 1. Executive Overview
This document specifies the design of a next-generation **AI Analytics Hub**. The goal is to improve operational efficiency by *250%* while retaining strict security protocols. For further details, see our portal at [Google](https://google.com).

```python
def greet():
    print("Code highlighting in Word!")
    ```
    """

    # Convert to HTML (Web)
    html_output = parser.to_html(md_text, theme="dark", title="AI Hub Project")
    with open("output.html", "w", encoding="utf-8") as f:
        f.write(html_output)

    # Convert to Word (Corporate DOCX)
    parser.to_word(md_text, filename="output.docx")

    # Convert to JSON (API/App)
    json_output = parser.to_json(md_text)
    with open("output.json", "w", encoding="utf-8") as f:
        f.write(json_output)
```

---

## 🛠️ Advanced Customization

### Word Document Styling
You can completely override the default document design by passing a `custom_styles` dictionary:

```python
custom_look = {
    'H1': {'size': 26, 'font': 'Georgia', 'align': 'CENTER', 'color': (0, 0, 128)},
    'Bold': {'color': (220, 38, 38)}, # Red color for all bold text
    'Body': {'size': 12, 'font': 'Times New Roman', 'spacing': 1.5}
}
parser.to_word(md_text, filename="custom.docx", custom_styles=custom_look)
```

---

## 📂 Project Structure

```text
Markdown-Parser-4-AI/
├── markdown_parser/
│   ├── __init__.py           # Package entry point
│   ├── converter.py          # Main Facade Class (The Orchestrator)
│   └── converters/           # Logic Layer
│       ├── __init__.py       # Engine exports
│       ├── html_converter.py # HTML/CSS/JS Logic
│       ├── doc_converter.py  # DOCX/XML/Pygments Logic
│       └── json_converter.py # Semantic JSON DOM Logic
├── README.md                 # Project README
├── requirements.txt          # Python requirements
└── setup.py                  # Package installer
```

---

## 📜 License
Distributed under the MIT License. See `LICENSE` for more information.

<div align="center">

**Built for the AI Era. 🚀**

</div>
