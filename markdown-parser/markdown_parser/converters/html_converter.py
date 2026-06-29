import markdown
import textwrap

class MarkdownToHTMLConverter:
    """
    A high-end Markdown to HTML converter designed for AI-generated content.
    Produces a 'Hackathon-ready' standalone HTML file with modern UI/UX.
    """

    def __init__(self, theme="light", title="AI Generated Document"):
        self.theme = theme
        self.title = title
        # 'extra' includes tables, fenced code, and footnotes
        # 'toc' allows for Table of Contents generation
        self.md_extensions = ['extra', 'nl2br', 'sane_lists', 'toc']

    def _get_styles(self):
        """Returns a modern, AI-inspired CSS stylesheet."""
        return """
        :root {
            --bg-color: #f8f9fa;
            --card-bg: #ffffff;
            --text-main: #1a1a1a;
            --text-muted: #666666;
            --accent-color: #4f46e5;
            --border-color: #e5e7eb;
            --code-bg: #f3f4f6;
            --blockquote-border: #d1d5db;
        }

        [data-theme="dark"] {
            --bg-color: #0f172a;
            --card-bg: #1e293b;
            --text-main: #f1f5f9;
            --text-muted: #94a3b8;
            --accent-color: #818cf8;
            --border-color: #334155;
            --code-bg: #0f172a;
            --blockquote-border: #475569;
        }

        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background-color: var(--bg-color);
            color: var(--text-main);
            line-height: 1.7;
            margin: 0;
            padding: 40px 20px;
            transition: background 0.3s ease;
        }

        .container {
            max-width: 900px;
            margin: 0 auto;
            background: var(--card-bg);
            padding: 40px;
            border-radius: 16px;
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1);
            border: 1px solid var(--border-color);
        }

        /* Typography */
        h1, h2, h3, h4 { 
            color: var(--text-main); 
            margin-top: 1.5em; 
            font-weight: 700;
            line-height: 1.2;
        }
        h1 { font-size: 2.25rem; border-bottom: 2px solid var(--accent-color); padding-bottom: 10px; }
        h2 { font-size: 1.5rem; border-bottom: 1px solid var(--border-color); padding-bottom: 5px; }

        a { color: var(--accent-color); text-decoration: none; font-weight: 500; }
        a:hover { text-decoration: underline; }

        /* Lists & Tables */
        ul, ol { padding-left: 20px; }
        li { margin-bottom: 8px; }

        table {
            border-collapse: collapse;
            width: 100%;
            margin: 20px 0;
            font-size: 0.95rem;
        }
        th, td {
            border: 1px solid var(--border-color);
            padding: 12px;
            text-align: left;
        }
        th { background-color: var(--code-bg); font-weight: 600; }
        tr:nth-child(even) { background-color: var(--bg-color); }

        /* Blockquotes */
        blockquote {
            margin: 20px 0;
            padding: 10px 20px;
            border-left: 5px solid var(--accent-color);
            background: var(--bg-color);
            color: var(--text-muted);
            font-style: italic;
            border-radius: 0 8px 8px 0;
        }

        /* Code Blocks (Prism.js Integration) */
        pre {
            border-radius: 12px !important;
            margin: 20px 0 !important;
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
        }
        code {
            font-family: 'Fira Code', 'Cascadia Code', Consolas, monospace !important;
            font-size: 0.9rem !important;
        }

        /* UI Elements */
        .theme-toggle {
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 10px 20px;
            border-radius: 30px;
            border: 1px solid var(--border-color);
            background: var(--card-bg);
            color: var(--text-main);
            cursor: pointer;
            font-weight: 600;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            z-index: 1000;
            transition: transform 0.2s;
        }
        .theme-toggle:active { transform: scale(0.95); }
        """

    def _get_js(self):
        """JS for Theme Toggling and Prism highlighting."""
        return """
        function toggleTheme() {
            const body = document.body;
            const currentTheme = body.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            body.setAttribute('data-theme', newTheme);
            document.getElementById('theme-btn').innerText = 
                    newTheme === 'light' ? '🌙 Dark Mode' : '☀️ Light Mode';
        }
        """

    def convert(self, markdown_text: str) -> str:
        """Converts markdown to a high-end HTML document."""
        # CRITICAL: Remove leading whitespace to prevent Markdown from seeing it as a code block
        dedented_text = textwrap.dedent(markdown_text).strip()
        
        # Convert Markdown to HTML content
        body_content = markdown.markdown(dedented_text, extensions=self.md_extensions)

        # Assemble full HTML with Prism.js for syntax highlighting
        full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{self.title}</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/themes/prism-tomorrow.min.css" rel="stylesheet" />
    <style>
        {self._get_styles()}
    </style>
</head>
<body data-theme="{self.theme}">
    <button id="theme-btn" class="theme-toggle" onclick="toggleTheme()">
        {'🌙 Dark Mode' if self.theme == 'light' else '☀️ Light Mode'}
    </button>
    <div class="container markdown-body">
        {body_content}
    </div>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/prism.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/components/prism-python.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/components/prism-javascript.min.js"></script>
    <script>
        {self._get_js()}
    </script>
</body>
</html>
"""
        return full_html

# ==========================================
# Example Usage
# ==========================================
if __name__ == "__main__":
    # Now we can use indented strings safely!
    md_input = """
        # 🚀 Hackathon AI Project
        Welcome to the **futuristic** markdown renderer. This output is designed to look like a high-end AI response.

        > **Pro Tip:** The blockquote is now highlighted with a subtle accent border and background, making it stand out.

        ## 🛠 Key Features
        - [x] **Automatic Dedenting**: No more accidentally rendering as code blocks.
        - [x] **Prism.js Integration**: Full syntax highlighting for code.
        - [x] **Responsive Design**: Works on mobile and desktop.
        - [x] **Modern Theme**: Using the 'Inter' font family.

        ## 📊 Comparison Table
        | Feature | Regex Parser | This OOP Parser |
        | :--- | :---: | :---: |
        | Table Support | Broken | Perfect |
        | Visuals | Basic | Professional |
        | Nested Elements | Fail | Success |

        ## 💻 Code Implementation
        Here is how we handle Python code:

        ```python
        def greet_user(name):
            # This will be highlighted beautifully by Prism.js
            return f"Hello, {name}! Welcome to the Hackathon."

        print(greet_user("Developer"))
        ```

        ## 🔗 Resources
        Check out the [Python Markdown Docs](https://python-markdown.github.io/) to see more extensions.
    """

    converter = MarkdownToHTMLConverter(theme="light", title="AI Project Docs")
    final_html = converter.convert(md_input)

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(final_html)

    print("🚀 Success! Open index.html to see the magic.")