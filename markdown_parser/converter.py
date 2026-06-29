from .converters import MarkdownToHTMLConverter, MarkdownToWordConverter, MarkdownToJSONConverter

class MarkdownConverter:
    """
    The main Facade class for the markdown_parser package.
    Provides a single interface to access all available converters.
    """

    def __init__(self):
        # We initialize the converters here for easy access
        self.html_engine = MarkdownToHTMLConverter()
        self.doc_engine = MarkdownToWordConverter()
        self.json_engine = MarkdownToJSONConverter()

    def to_html(self, text: str, theme="light", title="AI Document") -> str:
        """Converts Markdown to a professional HTML string."""
        # Re-init with custom params if needed
        engine = MarkdownToHTMLConverter(theme=theme, title=title)
        return engine.convert(text)

    def to_word(self, text: str, filename="output.docx", custom_styles=None) -> None:
        """Converts Markdown to a professional Word Document."""
        engine = MarkdownToWordConverter(custom_styles=custom_styles)
        engine.convert(text, filename)

    def to_json(self, text: str, rich: bool = False) -> str:
        """Converts Markdown to a structured JSON string."""
        return self.json_engine.convert(text, rich=rich)