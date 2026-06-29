import textwrap
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

class MarkdownToWordConverter:
    """
    A high-end Markdown to DOCX converter designed for AI responses.
    Features granular control over H1-H6, professional spacing, 
    and high-end typography.
    """

    def __init__(self, custom_styles=None):
        """
        :param custom_styles: Dictionary to override defaults.
        Example: {'H3': {'size': 12, 'color': (0,0,0)}, 'Body': {'spacing': 1.5}}
        """
        # Default Professional Design Palette
        # We define every level from H1 to H6 explicitly.
        self.defaults = {
            'H1': {'size': 26, 'font': 'Arial', 'color': (79, 70, 229), 'align': 'CENTER', 'bold': True, 'space_after': 18},
            'H2': {'size': 20, 'font': 'Arial', 'color': (79, 70, 229), 'align': 'LEFT', 'bold': True, 'space_after': 12},
            'H3': {'size': 16, 'font': 'Arial', 'color': (148, 163, 184), 'align': 'LEFT', 'bold': True, 'space_after': 10},
            'H4': {'size': 14, 'font': 'Arial', 'color': (148, 163, 184), 'align': 'LEFT', 'bold': True, 'space_after': 8},
            'H5': {'size': 12, 'font': 'Arial', 'color': (148, 163, 184), 'align': 'LEFT', 'bold': True, 'space_after': 8},
            'H6': {'size': 12, 'font': 'Arial', 'color': (148, 163, 184), 'align': 'LEFT', 'bold': True, 'space_after': 8},
            'Body': {'size': 12, 'font': 'Calibri', 'color': (31, 41, 55), 'align': 'LEFT', 'bold': False, 'spacing': 1.15, 'space_after': 10},
            'Quote': {'size': 12, 'font': 'Calibri', 'color': (107, 114, 128), 'align': 'LEFT', 'italic': True, 'space_after': 12},
            'Code': {'size': 9, 'font': 'Consolas', 'color': (31, 41, 55), 'align': 'LEFT', 'space_after': 15},
        }
        
        self.styles = self.defaults.copy()
        if custom_styles:
            # Deep merge custom styles into defaults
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

    def _apply_formatting(self, paragraph, text, style_key):
        """Applies design settings to a paragraph and its internal text run."""
        config = self.styles.get(style_key, self.styles['Body'])
        
        # 1. Paragraph-level formatting (Orientation & Spacing)
        paragraph.alignment = self.align_map.get(config.get('align', 'LEFT'), WD_ALIGN_PARAGRAPH.LEFT)
        
        if 'spacing' in config:
            paragraph.paragraph_format.line_spacing = config['spacing']
        
        if 'space_after' in config:
            paragraph.paragraph_format.space_after = Pt(config['space_after'])

        # 2. Character-level formatting
        run = paragraph.add_run(text)
        run.font.name = config.get('font', 'Calibri')
        run._element.rPr.rFonts.set(qn('w:eastAsia'), config.get('font', 'Calibri'))
        
        run.font.size = Pt(config.get('size', 11))
        run.font.bold = config.get('bold', False)
        run.font.italic = config.get('italic', False)
        
        if 'color' in config:
            run.font.color.rgb = RGBColor(*config['color'])
            
        return run

    def convert(self, markdown_text: str, output_filename: str = "output.docx"):
        """Converts AI markdown responses to a visually catching Word document."""
        dedented_text = textwrap.dedent(markdown_text).strip()
        doc = Document()
        
        lines = dedented_text.split('\n')
        i = 0
        while i < len(lines):
            line = lines[i].strip()

            if not line:
                i += 1
                continue

            # --- HEADINGS (H1 to H6) ---
            if line.startswith('#'):
                level = 0
                for char in line:
                    if char == '#': level += 1
                    else: break
                
                clean_text = line.lstrip('#').strip()
                # Support H1 through H6, fallback to H6 if more than 6 hashes
                style_key = f'H{level}' if level <= 6 else 'H6'
                
                p = doc.add_paragraph()
                self._apply_formatting(p, clean_text, style_key)
                i += 1

            # --- BLOCKQUOTES ---
            elif line.startswith('>'):
                clean_text = line.lstrip('>').strip()
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Pt(30)
                self._apply_formatting(p, f"“ {clean_text} ”", 'Quote')
                i += 1

            # --- CODE BLOCKS ---
            elif line.startswith('```'):
                i += 1 
                code_content = []
                while i < len(lines) and not lines[i].strip().startswith('```'):
                    code_content.append(lines[i])
                    i += 1
                
                full_code = "\n".join(code_content)
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Pt(15)
                # Apply code style which includes significant space_after
                self._apply_formatting(p, full_code, 'Code')
                
                # Add an explicit empty line after code block for extra breathability
                doc.add_paragraph() 
                i += 1

            # --- TABLES ---
            elif '|' in line:
                table_data = []
                while i < len(lines) and '|' in lines[i]:
                    if not any(c.isalnum() for c in lines[i]): 
                        i += 1
                        continue
                    table_data.append([c.strip() for c in lines[i].split('|') if c.strip()])
                    i += 1
                
                if table_data:
                    table = doc.add_table(rows=len(table_data), cols=len(table_data[0]))
                    table.style = 'Table Grid'
                    for r_idx, row_data in enumerate(table_data):
                        for c_idx, cell_val in enumerate(row_data):
                            cell = table.rows[r_idx].cells[c_idx]
                            run = cell.paragraphs[0].add_run(cell_val)
                            run.font.name = self.styles['Body']['font']
                            run.font.size = Pt(self.styles['Body']['size'])
                    
                    # CRITICAL: Add a new line after the table object
                    doc.add_paragraph() 
            
            # --- BODY PARAGRAPHS ---
            else:
                p = doc.add_paragraph()
                self._apply_formatting(p, line, 'Body')
                i += 1

        doc.save(output_filename)
        print(f"🚀 Professional Document saved as {output_filename}")

# ==========================================
# Example Usage: Testing H1-H6 and Spacing
# ==========================================
if __name__ == "__main__":
    # Customizing only H4 to show that it works!
    my_custom_styles = {
        'H1': {
            'size': 18, 
            'align': 'LEFT'      
        },
        'H2': {
            'size': 16, 
            'align': 'LEFT'      
        },
        'H3': {
            'size': 14, 
            'align': 'LEFT'      
        },
        'H4': {
            'size': 14, 
            'color': (255, 0, 0), # Red H4 for testing
            'align': 'LEFT'      # Right aligned H4 for testing
        },
        'Body': {
            'size': 12,
            'spacing': 1.5, # Wide line spacing
            'font': 'Times New Roman'
        }
    }

    md_input = """
    # 🏆 Level 1: Main Title
    This is the main title, usually centered and large.

    ## 📊 Level 2: Section Header
    This is a section header. Note the spacing below this line.

    ### 📈 Level 3: Sub-section
    Details about the sub-section.

    #### 📝 Level 4: Minor Detail
    This should be red and right-aligned based on our custom styles.

    ##### 📎 Level 5: Small Header
    Even smaller heading.

    ###### 🔍 Level 6: Tiny Header
    The smallest possible heading level.

    This is a body paragraph. It has custom line spacing (1.5) and font (Georgia).

    > "This is a quote. It should have a clear gap before the next element."

    Here is a table. Note that there will be a clear new-line after it.
    | Feature | Support | Priority |
    | :--- | :--- | :--- |
    | H1-H6 | Full | High |
    | Spacing | Added | High |
    | OOP | Yes | High |

    And here is some code. There will be a clear new-line after this block.
    ```python
    def hello_world():
        print("Hello Professional World!")
        return True
    ```

    This final paragraph proves that the spacing after the code block worked.
    """

    converter = MarkdownToWordConverter(custom_styles=my_custom_styles)
    converter.convert(md_input, "Professional_Response.docx")