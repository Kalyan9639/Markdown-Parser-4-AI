import textwrap
from bs4 import BeautifulSoup
import markdown
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.text.run import Run

from pygments import lex
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound
from pygments.token import Keyword, Name, Comment, String, Number, Operator

# Define standard color palette for Pygments syntax tokens in Word (light background friendly)
TOKEN_COLORS = {
    Keyword: (0, 0, 255),                  # Blue
    Keyword.Declaration: (0, 0, 255),
    Keyword.Namespace: (0, 0, 255),
    Keyword.Pseudo: (0, 0, 255),
    Keyword.Type: (43, 145, 175),          # Teal
    Name.Function: (163, 21, 21),          # Dark Red
    Name.Class: (43, 145, 175),            # Teal
    Name.Builtin: (0, 0, 255),             # Blue
    String: (163, 21, 21),                 # Dark Red
    String.Doc: (128, 128, 128),           # Grey
    Comment: (0, 128, 0),                  # Green
    Number: (9, 134, 115),                 # Teal-Green
    Operator: (0, 0, 0),                   # Black
}

def set_cell_background_color(cell, color_hex):
    """Sets the background color (shading) of a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), color_hex)
    tcPr.append(shd)

def add_hyperlink_run(paragraph, url, text, bold=False, italic=False, font_name='Calibri', font_size=11):
    """Adds a clickable hyperlink run to a paragraph using OXML relationships."""
    part = paragraph.part
    r_id = part.relate_to(url, RT.HYPERLINK, is_external=True)
    
    # Create the w:hyperlink tag
    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('r:id'), r_id)
    
    # Create the run and style it
    run = paragraph.add_run(text)
    run.font.underline = True
    run.font.color.rgb = RGBColor(13, 148, 136)  # Teal accent color for links
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = font_name
    run.font.size = Pt(font_size)
    
    # Move the run element inside the hyperlink element
    hyperlink.append(run._element)
    
    # Append the hyperlink to the paragraph
    paragraph._p.append(hyperlink)
    return run

class MarkdownToWordConverter:
    """
    A high-end Markdown to DOCX converter designed for AI responses.
    Features BeautifulSoup-based HTML-DOM parsing, robust inline formatting 
    (bold/italic/links inside tables & blockquotes), custom margins, 
    Pygments static syntax highlighting, and nested lists.
    """

    def __init__(self, custom_styles=None):
        # Default Professional Design Palette
        self.defaults = {
            'H1': {'size': 22, 'font': 'Arial', 'color': (15, 23, 42), 'align': 'CENTER', 'bold': True, 'space_after': 18},
            'H2': {'size': 16, 'font': 'Arial', 'color': (51, 65, 85), 'align': 'LEFT', 'bold': True, 'space_after': 12},
            'H3': {'size': 13, 'font': 'Arial', 'color': (71, 85, 105), 'align': 'LEFT', 'bold': True, 'space_after': 10},
            'H4': {'size': 11.5, 'font': 'Arial', 'color': (71, 85, 105), 'align': 'LEFT', 'bold': True, 'space_after': 8},
            'H5': {'size': 11, 'font': 'Arial', 'color': (100, 116, 139), 'align': 'LEFT', 'bold': True, 'space_after': 8},
            'H6': {'size': 11, 'font': 'Arial', 'color': (100, 116, 139), 'align': 'LEFT', 'bold': True, 'space_after': 8},
            'Body': {'size': 11, 'font': 'Calibri', 'color': (31, 41, 55), 'align': 'LEFT', 'bold': False, 'spacing': 1.15, 'space_after': 10},
            'Bold': {'size': 11, 'font': 'Calibri', 'color': (13, 148, 136), 'align': 'LEFT', 'bold': True}, # Professional Teal bold
            'Quote': {'size': 11, 'font': 'Calibri', 'color': (71, 85, 105), 'align': 'LEFT', 'italic': True, 'space_after': 12},
            'Code': {'size': 9.5, 'font': 'Consolas', 'color': (31, 41, 55), 'align': 'LEFT', 'space_after': 12},
        }
        
        self.styles = self.defaults.copy()
        if custom_styles:
            # Deep merge custom styles
            for key, value in custom_styles.items():
                if key in self.styles:
                    self.styles[key].update(value)
                else:
                    self.styles[key] = value

        self.align_map = {
            'LEFT': WD_ALIGN_PARAGRAPH.LEFT,
            'CENTER': WD_ALIGN_PARAGRAPH.CENTER,
            'RIGHT': WD_ALIGN_PARAGRAPH.RIGHT,
        }

    def _apply_paragraph_spacing(self, paragraph, style_key):
        """Applies paragraph alignment and spacing rules."""
        config = self.styles.get(style_key, self.styles['Body'])
        paragraph.alignment = self.align_map.get(config.get('align', 'LEFT'), WD_ALIGN_PARAGRAPH.LEFT)
        
        if 'spacing' in config:
            paragraph.paragraph_format.line_spacing = config['spacing']
        
        if 'space_after' in config:
            paragraph.paragraph_format.space_after = Pt(config['space_after'])

    def _apply_inline_formatting(self, paragraph, bs4_element, is_code_block=False, bold_inherited=False, italic_inherited=False):
        """Recursively parses HTML children of an element and adds formatted runs to paragraph."""
        for child in bs4_element.contents:
            if isinstance(child, str):
                if child == "\n" and len(bs4_element.contents) > 1:
                    continue
                
                run = paragraph.add_run(child)
                config = self.styles['Body']
                
                if is_code_block:
                    run.font.name = self.styles['Code']['font']
                    run.font.size = Pt(self.styles['Code']['size'])
                    run.font.color.rgb = RGBColor(*self.styles['Code']['color'])
                else:
                    run.font.name = config.get('font', 'Calibri')
                    run.font.size = Pt(config.get('size', 11))
                    run.font.bold = bold_inherited
                    run.font.italic = italic_inherited
                    if bold_inherited:
                        bold_config = self.styles.get('Bold', {'color': (13, 148, 136)})
                        run.font.color.rgb = RGBColor(*bold_config.get('color', (13, 148, 136)))
                    else:
                        if 'color' in config:
                            run.font.color.rgb = RGBColor(*config['color'])
            else:
                tag = child.name
                if tag in ('strong', 'b'):
                    self._apply_inline_formatting(paragraph, child, is_code_block, bold_inherited=True, italic_inherited=italic_inherited)
                elif tag in ('em', 'i'):
                    self._apply_inline_formatting(paragraph, child, is_code_block, bold_inherited=bold_inherited, italic_inherited=True)
                elif tag in ('code', 'kbd'):
                    code_text = child.get_text()
                    run = paragraph.add_run(code_text)
                    run.font.name = self.styles['Code']['font']
                    run.font.size = Pt(self.styles['Code']['size'] + 0.5)
                    run.font.color.rgb = RGBColor(199, 37, 78)  # Beautiful accent red for inline code
                elif tag == 'a':
                    url = child.get('href', '')
                    text = child.get_text()
                    add_hyperlink_run(
                        paragraph, 
                        url, 
                        text, 
                        bold=bold_inherited, 
                        italic=italic_inherited, 
                        font_name=self.styles['Body']['font'],
                        font_size=self.styles['Body']['size']
                    )
                elif tag == 'br':
                    paragraph.add_run('\n')
                elif tag == 'input' and child.get('type') == 'checkbox':
                    checked = 'checked' in child.attrs
                    symbol = "☑ " if checked else "☐ "
                    run = paragraph.add_run(symbol)
                    run.font.bold = True
                    run.font.name = self.styles['Body']['font']
                else:
                    # Traversal for other formatting tags (e.g. span, del, u)
                    self._apply_inline_formatting(paragraph, child, is_code_block, bold_inherited, italic_inherited)

    def _add_highlighted_code_block(self, doc, code_text, language):
        """Creates a shaded paragraph with Pygments static syntax coloring and a left accent border."""
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Pt(18)
        p.paragraph_format.right_indent = Pt(18)
        
        # Shade code background
        pPr = p._p.get_or_add_pPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:fill'), 'F9FAF9')  # Off-white / light grey
        pPr.append(shd)
        
        # Add thick left accent border (3pt width, indigo color)
        pBdr = OxmlElement('w:pBdr')
        left = OxmlElement('w:left')
        left.set(qn('w:val'), 'single')
        left.set(qn('w:sz'), '24')
        left.set(qn('w:space'), '12')
        left.set(qn('w:color'), '0D9488')
        pBdr.append(left)
        pPr.append(pBdr)
        
        p.paragraph_format.space_after = Pt(self.styles['Code']['space_after'])

        # Resolve Lexer
        try:
            lexer = get_lexer_by_name(language) if language else get_lexer_by_name("text")
        except ClassNotFound:
            lexer = get_lexer_by_name("text")
            
        tokens = lex(code_text, lexer)
        
        for ttype, value in tokens:
            run = p.add_run(value)
            run.font.name = self.styles['Code']['font']
            run.font.size = Pt(self.styles['Code']['size'])
            
            # Map pygments tokens hierarchy to colors
            color = None
            current_type = ttype
            while current_type is not None:
                if current_type in TOKEN_COLORS:
                    color = TOKEN_COLORS[current_type]
                    break
                current_type = current_type.parent
                
            if color:
                run.font.color.rgb = RGBColor(*color)
            else:
                run.font.color.rgb = RGBColor(*self.styles['Code']['color'])

    def _process_list(self, doc, list_element, list_type='ul', depth=1):
        """Recursively parses HTML nested list elements and maps them to Word paragraph list styles."""
        for child in list_element.contents:
            if child.name == 'li':
                p = doc.add_paragraph()
                
                # Check built-in list styles
                style_name = ('List Bullet' if list_type == 'ul' else 'List Number')
                if depth > 1:
                    style_name = f"{style_name} {depth}"
                
                # Apply style dynamically with fallback indentation
                try:
                    p.style = style_name
                except KeyError:
                    # Fallback to level-1 list style with custom margins
                    try:
                        p.style = 'List Bullet' if list_type == 'ul' else 'List Number'
                    except KeyError:
                        p.style = 'Normal'
                        # Manual bullet prefix
                        bullet_prefix = '• ' if list_type == 'ul' else f'{depth}. '
                        p.add_run(bullet_prefix).font.bold = True
                    p.paragraph_format.left_indent = Pt(18 * depth)
                
                self._apply_paragraph_spacing(p, 'Body')
                
                # Check for checklist prefix
                li_text = child.get_text().strip()
                is_checkbox = False
                checked = False
                if li_text.startswith('[x]'):
                    is_checkbox = True
                    checked = True
                elif li_text.startswith('[ ]'):
                    is_checkbox = True
                    checked = False
                    
                if is_checkbox:
                    # Add checkbox symbol run
                    symbol = "☑  " if checked else "☐  "
                    run = p.add_run(symbol)
                    run.font.bold = True
                    run.font.name = self.styles['Body']['font']
                    
                    # Strip prefix from child element's NavigableString
                    import copy
                    from bs4 import NavigableString
                    child_copy = copy.copy(child)
                    for idx, sub_node in enumerate(list(child_copy.contents)):
                        if isinstance(sub_node, str):
                            sub_text = sub_node.strip()
                            if sub_text.startswith('[x]') or sub_text.startswith('[ ]'):
                                new_str = sub_node.replace('[x]', '', 1).replace('[ ]', '', 1).lstrip()
                                child_copy.contents[idx] = NavigableString(new_str)
                                break
                    self._apply_inline_formatting(p, child_copy)
                else:
                    self._apply_inline_formatting(p, child)
                
                # Process nested lists inside list items
                for sub_child in child.contents:
                    if sub_child.name in ('ul', 'ol'):
                        sub_type = 'ul' if sub_child.name == 'ul' else 'ol'
                        self._process_list(doc, sub_child, list_type=sub_type, depth=depth+1)
            elif child.name in ('ul', 'ol'):
                sub_type = 'ul' if child.name == 'ul' else 'ol'
                self._process_list(doc, child, list_type=sub_type, depth=depth)

    def _process_table(self, doc, table_element):
        """Renders standard markdown tables inside Word, with centered layout, header shading, cell padding."""
        tr_elements = table_element.find_all('tr')
        if not tr_elements:
            return
            
        rows_count = len(tr_elements)
        cols_count = len(tr_elements[0].find_all(['th', 'td']))
        
        table = doc.add_table(rows=rows_count, cols=cols_count)
        table.style = 'Table Grid'
        table.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        for r_idx, tr in enumerate(tr_elements):
            cells = tr.find_all(['th', 'td'])
            row = table.rows[r_idx]
            
            is_header = tr.parent.name == 'thead' or any(c.name == 'th' for c in cells)
            
            for c_idx, cell_element in enumerate(cells[:cols_count]):
                cell = row.cells[c_idx]
                p = cell.paragraphs[0]
                
                # Retrieve alignment styling from Markdown parser
                align_str = cell_element.get('style', '')
                if 'text-align: center' in align_str or 'text-align:center' in align_str:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                elif 'text-align: right' in align_str or 'text-align:right' in align_str:
                    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                else:
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                
                p.paragraph_format.space_after = Pt(2)
                
                # Apply inline styles to cell paragraphs, solving "bold/italic/links in table cells"
                self._apply_inline_formatting(p, cell_element, bold_inherited=is_header)
                
                # Shading for table headers
                if is_header:
                    set_cell_background_color(cell, 'E2E8F0')
                
                # Apply spacious cell padding (120 dxa top/bottom, 180 dxa left/right)
                tcPr = cell._tc.get_or_add_tcPr()
                tcMar = OxmlElement('w:tcMar')
                for side in ('top', 'bottom'):
                    m = OxmlElement(f'w:{side}')
                    m.set(qn('w:w'), '120')
                    m.set(qn('w:type'), 'dxa')
                    tcMar.append(m)
                for side in ('left', 'right'):
                    m = OxmlElement(f'w:{side}')
                    m.set(qn('w:w'), '180')
                    m.set(qn('w:type'), 'dxa')
                    tcMar.append(m)
                tcPr.append(tcMar)
        
        # Add buffer paragraph for layout breathing room
        doc.add_paragraph()

    def convert(self, markdown_text: str, output_filename: str = "output.docx"):
        """Converts AI markdown responses to a professional Word document using intermediate HTML DOM parsing."""
        dedented_text = textwrap.dedent(markdown_text).strip()
        doc = Document()
        
        # 1. Convert Markdown to structured HTML via markdown library
        html_content = markdown.markdown(dedented_text, extensions=['extra', 'sane_lists'])
        
        # 2. Parse HTML using BeautifulSoup DOM tree
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Walk immediate blocks in HTML body
        for element in soup.contents:
            if isinstance(element, str):
                continue
                
            tag = element.name
            
            # --- HEADINGS (h1 to h6) ---
            if tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
                level = int(tag[1])
                style_key = f'H{level}'
                p = doc.add_paragraph()
                self._apply_paragraph_spacing(p, style_key)
                
                # Style heading characters
                config = self.styles[style_key]
                run = p.add_run(element.get_text())
                run.font.name = config.get('font', 'Arial')
                run.font.size = Pt(config.get('size', 14))
                run.font.bold = config.get('bold', True)
                if 'color' in config:
                    run.font.color.rgb = RGBColor(*config['color'])
                    
            # --- BLOCKQUOTES ---
            elif tag == 'blockquote':
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Pt(24)
                p.paragraph_format.right_indent = Pt(12)
                self._apply_paragraph_spacing(p, 'Quote')
                
                # Apply shading to blockquote
                pPr = p._p.get_or_add_pPr()
                shd = OxmlElement('w:shd')
                shd.set(qn('w:fill'), 'F9FAF9')
                pPr.append(shd)
                
                # Left border line
                pBdr = OxmlElement('w:pBdr')
                left = OxmlElement('w:left')
                left.set(qn('w:val'), 'single')
                left.set(qn('w:sz'), '18')
                left.set(qn('w:space'), '10')
                left.set(qn('w:color'), 'C7C7CC')
                pBdr.append(left)
                pPr.append(pBdr)
                
                self._apply_inline_formatting(p, element)
                
            # --- CODE BLOCKS ---
            elif tag == 'pre':
                # Code blocks render as <pre><code>...</code></pre> in python-markdown
                code_elem = element.find('code')
                if code_elem:
                    # Retrieve language class if present (e.g. class="language-python")
                    lang_classes = code_elem.get('class', [])
                    lang = ""
                    for cls in lang_classes:
                        if cls.startswith('language-'):
                            lang = cls.replace('language-', '')
                            break
                    self._add_highlighted_code_block(doc, code_elem.get_text(), lang)
                    
            # --- TABLES ---
            elif tag == 'table':
                self._process_table(doc, element)
                
            # --- LISTS (ul and ol) ---
            elif tag in ('ul', 'ol'):
                self._process_list(doc, element, list_type=tag)
                # Spacing after lists
                doc.add_paragraph().paragraph_format.space_after = Pt(2)
                
            # --- DIVIDERS (hr) ---
            elif tag == 'hr':
                p = doc.add_paragraph()
                pPr = p._p.get_or_add_pPr()
                pBdr = OxmlElement('w:pBdr')
                bottom = OxmlElement('w:bottom')
                bottom.set(qn('w:val'), 'single')
                bottom.set(qn('w:sz'), '6')  # 0.75 pt line width
                bottom.set(qn('w:space'), '1')
                bottom.set(qn('w:color'), 'E5E7EB')
                pBdr.append(bottom)
                pPr.append(pBdr)
                p.paragraph_format.space_after = Pt(12)
                
            # --- BODY PARAGRAPHS ---
            elif tag == 'p':
                p = doc.add_paragraph()
                self._apply_paragraph_spacing(p, 'Body')
                self._apply_inline_formatting(p, element)
                
            # --- OTHER FALLBACK ---
            else:
                p = doc.add_paragraph()
                self._apply_paragraph_spacing(p, 'Body')
                self._apply_inline_formatting(p, element)
                
        doc.save(output_filename)
        print(f"Professional Document saved as {output_filename}")