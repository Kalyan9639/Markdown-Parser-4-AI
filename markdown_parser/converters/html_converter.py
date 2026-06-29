import markdown
import textwrap

class MarkdownToHTMLConverter:
    """
    A high-end Markdown to HTML converter designed for AI-generated content.
    Produces a professional, standalone HTML file with modern UI/UX,
    dynamic dark/light themes, LaTeX math rendering, Mermaid diagrams,
    and a sticky responsive Table of Contents.
    """

    def __init__(self, theme="light", title="AI Generated Document"):
        self.theme = theme
        self.title = title
        # 'extra' includes tables, fenced code, and footnotes
        # 'toc' allows for Table of Contents generation
        # 'nl2br' treats newlines as line breaks
        # 'sane_lists' provides predictable list parsing
        self.md_extensions = ['extra', 'nl2br', 'sane_lists', 'toc']

    def _get_styles(self):
        """Returns a modern, AI-inspired CSS stylesheet with responsive design system."""
        return """
        :root {
            --bg-color: #f8fafc;
            --bg-gradient: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
            --card-bg: #ffffff;
            --text-main: #0f172a;
            --text-muted: #475569;
            --strong-color: #4f46e5; /* Beautiful Indigo for emphasized text */
            --accent-color: #6366f1; /* Indigo-blue for primary headings/actions */
            --accent-hover: #4f46e5;
            --border-color: #e2e8f0;
            --code-bg: #f1f5f9;
            --code-text: #db2777; /* MDN-style rose for inline code */
            --blockquote-bg: #f8fafc;
            --shadow: 0 10px 30px -5px rgba(0, 0, 0, 0.03), 0 8px 15px -6px rgba(0, 0, 0, 0.03);
            --glass-border: rgba(255, 255, 255, 0.6);
        }

        [data-theme="dark"] {
            --bg-color: #090d16;
            --bg-gradient: linear-gradient(135deg, #090d16 0%, #0f172a 100%);
            --card-bg: #111827;
            --text-main: #f3f4f6;
            --text-muted: #9ca3af;
            --strong-color: #a5b4fc; /* Light lavender-indigo for dark mode emphasis */
            --accent-color: #818cf8; /* Lavender accent for dark mode */
            --accent-hover: #6366f1;
            --border-color: #374151;
            --code-bg: #1f2937;
            --code-text: #f472b6; /* Soft pink for dark mode inline code */
            --blockquote-bg: #111827;
            --shadow: 0 10px 35px -5px rgba(0, 0, 0, 0.5), 0 8px 15px -6px rgba(0, 0, 0, 0.5);
            --glass-border: rgba(255, 255, 255, 0.03);
        }

        * {
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background-color: var(--bg-color);
            background-image: var(--bg-gradient);
            color: var(--text-main);
            line-height: 1.75;
            margin: 0;
            padding: 40px 20px;
            min-height: 100vh;
            transition: background 0.3s ease, color 0.3s ease;
        }

        /* Responsive Sidebar Wrapper Grid */
        .wrapper {
            max-width: 1200px;
            margin: 0 auto;
            display: grid;
            grid-template-columns: 1fr;
            gap: 30px;
        }

        @media (min-width: 1024px) {
            .wrapper.has-toc {
                grid-template-columns: 280px 1fr;
            }
            .sidebar {
                position: sticky;
                top: 40px;
                height: calc(100vh - 80px);
                overflow-y: auto;
                padding-right: 20px;
                border-right: 1px solid var(--border-color);
            }
        }

        .container {
            width: 100%;
            max-width: 900px;
            margin: 0 auto;
            background: var(--card-bg);
            padding: 45px;
            border-radius: 16px;
            box-shadow: var(--shadow);
            border: 1px solid var(--glass-border);
            backdrop-filter: blur(10px);
            transition: background-color 0.3s ease, border-color 0.3s ease;
        }

        /* Sidebar Table of Contents (TOC) Styles */
        .sidebar .toc {
            background: transparent;
            border: none;
            padding: 0;
            margin: 0;
        }
        .toc-title {
            font-weight: 700;
            font-size: 0.85rem;
            margin-top: 0;
            margin-bottom: 15px;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: var(--accent-color);
        }
        .toc ul {
            list-style-type: none;
            padding-left: 0;
            margin: 0;
        }
        .toc li {
            margin-bottom: 8px;
            font-size: 0.9rem;
        }
        .toc li a {
            color: var(--text-muted);
            text-decoration: none;
            transition: all 0.2s ease;
            font-weight: 500;
            display: inline-block;
            border-left: 2px solid transparent;
            padding-left: 8px;
        }
        .toc li a:hover {
            color: var(--accent-color);
            border-left-color: var(--border-color);
        }
        .toc li a.active {
            color: var(--accent-color);
            font-weight: 600;
            border-left-color: var(--accent-color);
            padding-left: 12px;
        }
        .toc li ul {
            padding-left: 15px;
            margin-top: 6px;
        }

        @media (max-width: 1023px) {
            .sidebar {
                background: var(--blockquote-bg);
                border: 1px solid var(--border-color);
                padding: 20px 24px;
                border-radius: 12px;
                margin-bottom: 10px;
            }
        }

        /* Typography */
        h1, h2, h3, h4, h5, h6 { 
            margin-top: 1.6em; 
            margin-bottom: 0.6em;
            font-weight: 700;
            line-height: 1.25;
            transition: color 0.3s ease;
        }
        h1, h2 {
            color: var(--accent-color);
        }
        h3, h4, h5, h6 {
            color: var(--text-main);
        }
        h1 { font-size: 2.25rem; border-bottom: 2px solid var(--accent-color); padding-bottom: 10px; margin-top: 0.5em; }
        h2 { font-size: 1.65rem; border-bottom: 1px solid var(--border-color); padding-bottom: 6px; }
        h3 { font-size: 1.35rem; }
        h4 { font-size: 1.15rem; }

        p {
            margin-top: 0;
            margin-bottom: 1.25em;
        }

        /* Visually appealing semantic text coloring */
        strong, b {
            color: var(--strong-color);
            font-weight: 700;
            transition: color 0.3s ease;
        }

        a { color: var(--accent-color); text-decoration: none; font-weight: 500; transition: color 0.2s; }
        a:hover { color: var(--accent-hover); text-decoration: underline; }

        /* Lists & Checkboxes */
        ul {
            list-style-type: none;
            padding-left: 20px;
            margin-top: 0;
            margin-bottom: 1.25em;
        }
        ul li {
            position: relative;
            margin-bottom: 8px;
        }
        /* Beautiful colored bullets */
        ul li::before {
            content: "•";
            color: var(--accent-color);
            font-weight: bold;
            font-size: 1.25rem;
            position: absolute;
            left: -15px;
            top: -2px;
            transition: color 0.3s ease;
        }

        ol { padding-left: 20px; margin-top: 0; margin-bottom: 1.25em; }
        ol li { margin-bottom: 8px; }
        
        /* Hide bullet overrides for checklists */
        ul.task-list {
            list-style-type: none;
            padding-left: 5px;
        }
        ul.task-list li::before {
            display: none;
        }
        li input[type="checkbox"] {
            margin-right: 8px;
            transform: scale(1.1);
            vertical-align: middle;
            accent-color: var(--accent-color);
        }

        /* Tables styling */
        .table-wrapper {
            width: 100%;
            overflow-x: auto;
            margin: 25px 0;
            border-radius: 8px;
            border: 1px solid var(--border-color);
        }
        table {
            border-collapse: collapse;
            width: 100%;
            font-size: 0.95rem;
        }
        th, td {
            border: none;
            border-bottom: 1px solid var(--border-color);
            padding: 14px 16px;
            text-align: left;
        }
        th { 
            background-color: var(--blockquote-bg); 
            font-weight: 600; 
            color: var(--text-main);
            border-bottom: 2px solid var(--border-color);
        }
        tr:last-child td { border-bottom: none; }
        tr:nth-child(even) { background-color: rgba(0, 0, 0, 0.02); }
        [data-theme="dark"] tr:nth-child(even) { background-color: rgba(255, 255, 255, 0.02); }

        /* Blockquotes */
        blockquote {
            margin: 25px 0;
            padding: 12px 24px;
            border-left: 4px solid var(--accent-color);
            background: var(--blockquote-bg);
            color: var(--text-muted);
            font-style: italic;
            border-radius: 0 8px 8px 0;
            transition: border-color 0.3s ease, background-color 0.3s ease;
        }
        blockquote p:last-child { margin-bottom: 0; }

        /* Code Blocks */
        pre {
            background-color: var(--code-bg) !important;
            border: 1px solid var(--border-color);
            border-radius: 12px !important;
            margin: 25px 0 !important;
            padding: 16px !important;
            overflow-x: auto;
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);
            position: relative;
        }
        code {
            font-family: 'Fira Code', 'Cascadia Code', Consolas, Monaco, monospace !important;
            font-size: 0.9rem !important;
            padding: 2px 6px;
            background-color: var(--code-bg);
            color: var(--code-text);
            border-radius: 6px;
            border: 1px solid var(--border-color);
            transition: color 0.3s ease, background-color 0.3s ease;
        }
        pre code {
            padding: 0 !important;
            background-color: transparent !important;
            border: none !important;
            color: inherit !important;
        }

        /* Copy Button */
        .copy-btn {
            position: absolute;
            top: 10px;
            right: 10px;
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            color: var(--text-main);
            padding: 6px 10px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 0.8rem;
            opacity: 0;
            transition: opacity 0.2s, background 0.2s;
            z-index: 10;
        }
        pre:hover .copy-btn {
            opacity: 1;
        }
        .copy-btn:hover {
            background: var(--bg-color);
        }

        /* Math and Visualizations */
        .mermaid {
            background: white;
            padding: 20px;
            border-radius: 12px;
            border: 1px solid var(--border-color);
            margin: 25px 0;
            display: flex;
            justify-content: center;
        }
        [data-theme="dark"] .mermaid {
            background: #111827;
        }

        /* Theme Toggle Button */
        .theme-toggle {
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 10px 18px;
            border-radius: 30px;
            border: 1px solid var(--border-color);
            background: var(--card-bg);
            color: var(--text-main);
            cursor: pointer;
            font-weight: 600;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            z-index: 1000;
            transition: transform 0.2s, background-color 0.3s;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .theme-toggle:hover {
            transform: translateY(-2px);
            background: var(--blockquote-bg);
        }
        .theme-toggle:active { transform: scale(0.95); }

        hr {
            border: none;
            border-top: 1px solid var(--border-color);
            margin: 40px 0;
        }
        """

    def _get_js(self):
        """Returns JavaScript logic for theme toggling, active section tracking, clipboard copies, and Mermaid re-rendering."""
        return """
        function setTheme(theme) {
            document.body.setAttribute('data-theme', theme);
            const btn = document.getElementById('theme-btn');
            btn.innerHTML = theme === 'light' ? '🌙 Dark' : '☀️ Light';
            localStorage.setItem('theme', theme);
        }

        function toggleTheme() {
            const currentTheme = document.body.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            setTheme(newTheme);
            
            // Re-render Mermaid Diagrams dynamically with new theme config
            if (typeof mermaid !== 'undefined') {
                document.querySelectorAll(".mermaid").forEach(div => {
                    if (div.hasAttribute("data-original-code")) {
                        div.textContent = div.getAttribute("data-original-code");
                        div.removeAttribute("data-processed");
                        div.removeAttribute("id");
                    }
                });
                
                mermaid.initialize({
                    startOnLoad: false,
                    theme: newTheme === 'dark' ? 'dark' : 'neutral',
                    securityLevel: 'loose'
                });
                mermaid.run();
            }
        }

        // Initialize Theme
        (function() {
            const savedTheme = localStorage.getItem('theme');
            const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
            const initialTheme = savedTheme || (systemPrefersDark ? 'dark' : 'light');
            document.body.setAttribute('data-theme', initialTheme);
        })();

        document.addEventListener("DOMContentLoaded", () => {
            const currentTheme = document.body.getAttribute('data-theme');
            const btn = document.getElementById('theme-btn');
            btn.innerHTML = currentTheme === 'light' ? '🌙 Dark' : '☀️ Light';

            // Add Copy Buttons to Code Blocks
            document.querySelectorAll("pre").forEach(pre => {
                const button = document.createElement("button");
                button.className = "copy-btn";
                button.innerHTML = "📋";
                button.title = "Copy Code";
                pre.appendChild(button);

                button.addEventListener("click", () => {
                    const code = pre.querySelector("code").innerText;
                    navigator.clipboard.writeText(code).then(() => {
                        button.innerHTML = "✅";
                        setTimeout(() => {
                            button.innerHTML = "📋";
                        }, 2000);
                    });
                });
            });

            // Convert <pre><code class="language-mermaid"> to <div class="mermaid">
            document.querySelectorAll("pre code.language-mermaid").forEach(codeBlock => {
                const pre = codeBlock.parentNode;
                const div = document.createElement("div");
                div.className = "mermaid";
                div.textContent = codeBlock.textContent;
                div.setAttribute("data-original-code", codeBlock.textContent); // Save original code for dynamic toggles
                pre.parentNode.replaceChild(div, pre);
            });

            // Initialize Mermaid
            if (typeof mermaid !== 'undefined') {
                mermaid.initialize({
                    startOnLoad: false,
                    theme: currentTheme === 'dark' ? 'dark' : 'neutral',
                    securityLevel: 'loose'
                });
                mermaid.run();
            }

            // Table of Contents Active Link Tracker
            const observer = new IntersectionObserver((entries) => {
                entries.forEach(entry => {
                    const id = entry.target.getAttribute('id');
                    if (!id) return;
                    
                    const tocLink = document.querySelector(`.toc a[href="#${id}"]`);
                    if (!tocLink) return;
                    
                    if (entry.isIntersecting) {
                        document.querySelectorAll('.toc a').forEach(a => a.classList.remove('active'));
                        tocLink.classList.add('active');
                    }
                });
            }, {
                rootMargin: '0px 0px -60% 0px',
                threshold: 0.1
            });

            // Track headings in TOC
            document.querySelectorAll('h1, h2, h3').forEach(heading => {
                observer.observe(heading);
            });
        });
        """

    def convert(self, markdown_text: str) -> str:
        """Converts markdown to a high-end HTML document with dynamic TOC support."""
        dedented_text = textwrap.dedent(markdown_text).strip()
        
        # 1. Convert Markdown to HTML
        md = markdown.Markdown(extensions=self.md_extensions)
        body_content = md.convert(dedented_text)
        
        # 2. Extract TOC
        toc_content = getattr(md, 'toc', '')
        has_toc = '<li>' in toc_content

        # Post-process tables to wrap them in responsive div.table-wrapper
        body_content = body_content.replace("<table>", '<div class="table-wrapper"><table>')
        body_content = body_content.replace("</table>", '</table></div>')
        
        # Identify task checklist tags to style list class
        body_content = body_content.replace("<li>[x]", '<li class="task-list-item"><input type="checkbox" checked disabled>')
        body_content = body_content.replace("<li>[ ]", '<li class="task-list-item"><input type="checkbox" disabled>')
        if '<li class="task-list-item">' in body_content:
            body_content = body_content.replace("<ul>", '<ul class="task-list">', 1)

        # Assemble layout
        sidebar_html = f"""
        <aside class="sidebar">
            <div class="toc-title">Table of Contents</div>
            {toc_content}
        </aside>
        """ if has_toc else ""

        full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{self.title}</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    
    <!-- Prism.js with Autoloader CDN -->
    <link href="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/themes/prism-tomorrow.min.css" rel="stylesheet" />
    
    <style>
        {self._get_styles()}
    </style>

    <!-- MathJax for LaTeX Equations -->
    <script>
        window.MathJax = {{
            tex: {{
                inlineMath: [['$', '$'], ['\\\\(', '\\\\)']],
                displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']],
                processEscapes: true
            }}
        }};
    </script>
    <script id="MathJax-script" async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>

    <!-- MermaidJS for Diagrams -->
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
</head>
<body data-theme="{self.theme}">
    <button id="theme-btn" class="theme-toggle" onclick="toggleTheme()">
        🌙 Dark
    </button>
    <div class="wrapper {'has-toc' if has_toc else ''}">
        {sidebar_html}
        <div class="container markdown-body">
            {body_content}
        </div>
    </div>

    <!-- Prism JS libraries -->
    <script src="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/components/prism-core.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/plugins/autoloader/prism-autoloader.min.js"></script>
    <script>
        {self._get_js()}
    </script>
</body>
</html>
"""
        return full_html