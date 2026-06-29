import json
import re
import textwrap

class MarkdownToJSONConverter:
    """
    A professional Markdown to JSON converter.
    Transforms unstructured Markdown into a structured Semantic Block Array.
    Preserves the original meaning and sequence for frontend rendering.
    """

    def __init__(self):
        # Regex patterns for block detection
        self.patterns = {
            'heading': r'^(#{1,6})\s+(.*)$',
            'blockquote': r'^>\s+(.*)$',
            'unordered_list': r'^[-*+]\s+(.*)$',
            'ordered_list': r'^\d+\.\s+(.*)$',
            'table': r'^\|(.*)\|$',
            'horizontal_rule': r'^(\s*[-*_]{3,}\s*)$'
        }

    def convert(self, markdown_text: str, indent: int = 4) -> str:
        """
        Converts markdown text to a structured JSON string.
        """
        dedented_text = textwrap.dedent(markdown_text).strip()
        lines = dedented_text.split('\n')
        
        structured_data = []
        i = 0
        
        while i < len(lines):
            line = lines[i].strip()
            
            if not line:
                i += 1
                continue

            # 1. CODE BLOCKS (Fenced)
            if line.startswith('```'):
                lang = line.lstrip('```').strip()
                code_content = []
                i += 1
                while i < len(lines) and not lines[i].strip().startswith('```'):
                    code_content.append(lines[i])
                    i += 1
                
                structured_data.append({
                    "type": "code_block",
                    "language": lang if lang else "text",
                    "content": "\n".join(code_content)
                })
                i += 1
                continue

            # 2. HEADINGS
            heading_match = re.match(self.patterns['heading'], line)
            if heading_match:
                hashes, text = heading_match.groups()
                structured_data.append({
                    "type": "heading",
                    "level": len(hashes),
                    "content": text
                })
                i += 1
                continue

            # 3. TABLES
            if '|' in line:
                table_rows = []
                while i < len(lines) and '|' in lines[i]:
                    # Skip the separator line (|---|---|)
                    if not any(c.isalnum() for c in lines[i]):
                        i += 1
                        continue
                    
                    # Extract cells
                    cells = [c.strip() for c in lines[i].strip('|').split('|')]
                    table_rows.append(cells)
                    i += 1
                
                if table_rows:
                    structured_data.append({
                        "type": "table",
                        "headers": table_rows[0] if table_rows else [],
                        "rows": table_rows[1:] if len(table_rows) > 1 else []
                    })
                continue

            # 4. LISTS (Ordered and Unordered)
            is_ul = re.match(self.patterns['unordered_list'], line)
            is_ol = re.match(self.patterns['ordered_list'], line)
            
            if is_ul or is_ol:
                list_type = "unordered_list" if is_ul else "ordered_list"
                list_items = []
                
                while i < len(lines):
                    curr_line = lines[i].strip()
                    ul_match = re.match(self.patterns['unordered_list'], curr_line)
                    ol_match = re.match(self.patterns['ordered_list'], curr_line)
                    
                    if (list_type == "unordered_list" and ul_match) or \
                       (list_type == "ordered_list" and ol_match):
                        content = ul_match.group(1) if ul_match else ol_match.group(1)
                        list_items.append(content)
                        i += 1
                    else:
                        break
                
                structured_data.append({
                    "type": list_type,
                    "items": list_items
                })
                continue

            # 5. BLOCKQUOTES
            bq_match = re.match(self.patterns['blockquote'], line)
            if bq_match:
                structured_data.append({
                    "type": "blockquote",
                    "content": bq_match.group(1)
                })
                i += 1
                continue

            # 6. PARAGRAPHS (Fallback)
            # Group consecutive non-empty lines into a single paragraph
            para_content = []
            while i < len(lines):
                curr_line = lines[i].strip()
                if not curr_line or any(re.match(p, curr_line) for p in self.patterns.values()) or curr_line.startswith('```'):
                    break
                para_content.append(curr_line)
                i += 1
            
            structured_data.append({
                "type": "paragraph",
                "content": " ".join(para_content)
            })

        # Wrap everything in a root object to maintain overall meaning/context
        final_output = {
            "document_metadata": {
                "version": "1.0",
                "total_blocks": len(structured_data)
            },
            "blocks": structured_data
        }

        return json.dumps(final_output, indent=indent)

# ==========================================
# Example Usage
# ==========================================
if __name__ == "__main__":
    md_input = """
    # 🚀 AI Project Analysis
    This is a professional report generated by an AI.

    ## 🛠 Core Specifications
    The system uses a block-based JSON structure.

    - [x] Fast Parsing
    - [x] High Fidelity
    - [ ] PDF Export

    > "Structured data is the backbone of modern AI applications."

    | Feature | Status |
    | :--- | :--- |
    | JSON | Active |
    | XML | Deprecated |

    ```python
    def hello():
        print("JSON is powerful")
    ```

    This final paragraph explains the result.
    """

    converter = MarkdownToWordConverter = MarkdownToJSONConverter()
    json_result = converter.convert(md_input)
    
    print(json_result)
    
    # Save to file
    with open("output.json", "w") as f:
        f.write(json_result)