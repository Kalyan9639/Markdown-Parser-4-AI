import json
import textwrap
import copy
import hashlib
import re
from bs4 import BeautifulSoup
import markdown

def generate_block_id(block_type, content_string):
    """Generates a stable, content-derived unique identifier for a block."""
    h = hashlib.md5(content_string.encode('utf-8')).hexdigest()[:10]
    return f"blk_{block_type}_{h}"

def process_math_runs(runs):
    """
    Scans runs for inline math ($...$) and splits them into distinct math runs.
    """
    processed_runs = []
    for run in runs:
        if run.get("code") or run.get("link"):
            # Skip inline math logic inside explicit code tags or links
            processed_runs.append(run)
            continue
            
        text = run["text"]
        # Split text by unescaped $ signs
        parts = re.split(r'(?<!\\)\$(.*?)(?<!\\)\$', text)
        
        if len(parts) == 1:
            processed_runs.append(run)
        else:
            for idx, part in enumerate(parts):
                if not part:
                    continue
                is_math = idx % 2 == 1
                
                new_run = run.copy()
                new_run["text"] = part
                if is_math:
                    new_run["math"] = True
                processed_runs.append(new_run)
    return processed_runs

def get_inline_runs(element):
    """
    Recursively parses the children of an HTML element to build a rich-text spans array.
    Formatting properties (bold, italic, code, link) are inherited from parent elements.
    """
    runs = []
    for child in element.contents:
        if isinstance(child, str):
            if child == "\n" and len(element.contents) > 1:
                continue
            runs.append({
                "text": child,
                "bold": False,
                "italic": False,
                "code": False
            })
        else:
            tag = child.name
            bold = tag in ('strong', 'b')
            italic = tag in ('em', 'i')
            code = tag in ('code', 'kbd')
            link = child.get('href') if tag == 'a' else None
            
            # Detect checkbox state
            is_checkbox = tag == 'input' and child.get('type') == 'checkbox'
            if is_checkbox:
                runs.append({
                    "text": "[x] " if 'checked' in child.attrs else "[ ] ",
                    "bold": True,
                    "italic": False,
                    "code": False,
                    "type": "checkbox",
                    "checked": 'checked' in child.attrs
                })
                continue
                
            # Recursive traversal to preserve styling inheritance
            child_runs = get_inline_runs(child)
            for r in child_runs:
                if bold:
                    r["bold"] = True
                if italic:
                    r["italic"] = True
                if code:
                    r["code"] = True
                if link:
                    r["link"] = link
            runs.extend(child_runs)
            
    # Post-process inline runs to extract inline LaTeX math ($...$)
    return process_math_runs(runs)

class MarkdownToJSONConverter:
    """
    A professional Markdown to JSON converter.
    Transforms unstructured Markdown into a structured, semantic Block Array using intermediate HTML DOM.
    Conforms to open block rich-text standards (like Portable Text) for easy ingestion by frontends, AIs, and DBs.
    """

    def _parse_list(self, list_element, list_type):
        """Recursively parses HTML lists into hierarchical trees."""
        items = []
        for child in list_element.contents:
            if child.name == 'li':
                # Check for checklist state
                checked = None
                input_elem = child.find('input', attrs={'type': 'checkbox'})
                if input_elem:
                    checked = 'checked' in input_elem.attrs
                else:
                    # Fallback for text checkboxes
                    li_text = child.get_text().strip()
                    if li_text.startswith('[x]'):
                        checked = True
                    elif li_text.startswith('[ ]'):
                        checked = False
                
                # Check for nested sub-lists
                nested = None
                nested_ul = child.find('ul')
                nested_ol = child.find('ol')
                if nested_ul:
                    nested = self._parse_list(nested_ul, 'unordered')
                elif nested_ol:
                    nested = self._parse_list(nested_ol, 'ordered')
                
                # Clean nested elements from item copy to isolate current item content
                child_copy = copy.copy(child)
                for sub in child_copy.find_all(['ul', 'ol']):
                    sub.decompose()
                
                # If fallback checkbox, strip prefix from copy text to keep runs clean
                if checked is not None and not input_elem:
                    from bs4 import NavigableString
                    for idx, sub_node in enumerate(list(child_copy.contents)):
                        if isinstance(sub_node, str):
                            sub_text = sub_node.strip()
                            if sub_text.startswith('[x]') or sub_text.startswith('[ ]'):
                                new_str = sub_node.replace('[x]', '', 1).replace('[ ]', '', 1).lstrip()
                                child_copy.contents[idx] = NavigableString(new_str)
                                break
                
                item_runs = get_inline_runs(child_copy)
                item_text = "".join(r["text"] for r in item_runs).strip()
                item_html = "".join(str(c) for c in child_copy.contents).strip()
                
                item_data = {
                    "content": item_text,
                    "html": item_html,
                    "runs": item_runs
                }
                if checked is not None:
                    item_data["checked"] = checked
                if nested:
                    item_data["nested_list"] = nested
                items.append(item_data)
        
        return {
            "type": "list",
            "list_type": list_type,
            "items": items
        }

    def _parse_table(self, table_element):
        """Extracts structured tables with headers, body rows, and cell alignments."""
        headers = []
        rows = []
        alignments = []
        
        # Parse thead headers
        thead = table_element.find('thead')
        if thead:
            tr = thead.find('tr')
            if tr:
                for th in tr.find_all(['th', 'td']):
                    headers.append({
                        "content": th.get_text().strip(),
                        "html": "".join(str(c) for c in th.contents).strip(),
                        "runs": get_inline_runs(th)
                    })
                    
                    style_str = th.get('style', '')
                    if 'text-align: center' in style_str or 'text-align:center' in style_str:
                        alignments.append('center')
                    elif 'text-align: right' in style_str or 'text-align:right' in style_str:
                        alignments.append('right')
                    else:
                        alignments.append('left')
                        
        # Fallback to first row headers if no formal thead
        start_row = 0
        if not headers:
            tr_elements = table_element.find_all('tr')
            if tr_elements:
                first_tr = tr_elements[0]
                for th in first_tr.find_all(['th', 'td']):
                    headers.append({
                        "content": th.get_text().strip(),
                        "html": "".join(str(c) for c in th.contents).strip(),
                        "runs": get_inline_runs(th)
                    })
                    alignments.append('left')
                start_row = 1
                
        # Parse body rows
        tbody = table_element.find('tbody')
        tr_rows = tbody.find_all('tr') if tbody else table_element.find_all('tr')[start_row:]
        for tr in tr_rows:
            if not tbody and tr == table_element.find_all('tr')[0] and start_row == 1:
                continue
            row_cells = []
            for td in tr.find_all(['td', 'th']):
                row_cells.append({
                    "content": td.get_text().strip(),
                    "html": "".join(str(c) for c in td.contents).strip(),
                    "runs": get_inline_runs(td)
                })
            if row_cells:
                rows.append(row_cells)
                
        col_count = max(len(headers), max((len(r) for r in rows), default=0))
        while len(alignments) < col_count:
            alignments.append('left')
            
        return {
            "type": "table",
            "headers": headers,
            "rows": rows,
            "alignments": alignments
        }

    def _prune_list_items(self, items):
        """Prunes runs and html tags from list items for simple mode output."""
        pruned_items = []
        for item in items:
            has_checked = "checked" in item
            has_nested = "nested_list" in item
            
            if not has_checked and not has_nested:
                pruned_items.append(item.get("content"))
            else:
                new_item = {
                    "content": item.get("content")
                }
                if has_checked:
                    new_item["checked"] = item.get("checked")
                if has_nested:
                    # Recursively prune nested lists
                    new_item["nested_list"] = self._prune_blocks_for_simple_mode([item.get("nested_list")])[0]
                pruned_items.append(new_item)
        return pruned_items

    def _prune_blocks_for_simple_mode(self, blocks):
        """Helper to remove runs, html snippets, and unique IDs from block lists."""
        pruned = []
        for block in blocks:
            b_type = block.get("type")
            new_block = {
                "type": b_type
            }
            
            if b_type in ("heading", "paragraph", "blockquote"):
                new_block["content"] = block.get("content")
                if b_type == "heading":
                    new_block["level"] = block.get("level")
            elif b_type == "math_block":
                new_block["content"] = block.get("raw_content")
            elif b_type == "divider":
                pass
            elif b_type == "image_block":
                new_block["url"] = block.get("url")
                new_block["alt"] = block.get("alt")
                if block.get("title"):
                    new_block["title"] = block.get("title")
            elif b_type == "diagram_block":
                new_block["format"] = block.get("format")
                new_block["content"] = block.get("content")
            elif b_type == "code_block":
                new_block["language"] = block.get("language")
                new_block["content"] = block.get("content")
            elif b_type == "list":
                new_block["list_type"] = block.get("list_type")
                new_block["items"] = self._prune_list_items(block.get("items", []))
            elif b_type == "table":
                new_block["headers"] = [h.get("content") for h in block.get("headers", [])]
                new_block["rows"] = [[cell.get("content") for cell in row] for row in block.get("rows", [])]
                new_block["alignments"] = block.get("alignments", [])
                
            pruned.append(new_block)
        return pruned

    def convert(self, markdown_text: str, indent: int = 4, rich: bool = False) -> str:
        """Converts Markdown text to a structured JSON string with metadata statistics."""
        dedented_text = textwrap.dedent(markdown_text).strip()
        
        # 1. Convert Markdown to HTML
        html_content = markdown.markdown(dedented_text, extensions=['extra', 'sane_lists'])
        
        # 2. Parse via BeautifulSoup
        soup = BeautifulSoup(html_content, 'html.parser')
        
        structured_data = []
        
        for element in soup.contents:
            if isinstance(element, str):
                continue
                
            tag = element.name
            
            # --- STANDALONE MATH BLOCKS ---
            if tag == 'p':
                text_content = element.get_text().strip()
                if (text_content.startswith('$$') and text_content.endswith('$$')) or \
                   (text_content.startswith('\\[') and text_content.endswith('\\]')):
                    raw_math = text_content[2:-2].strip()
                    structured_data.append({
                        "id": generate_block_id("math", raw_math),
                        "type": "math_block",
                        "raw_content": raw_math
                    })
                    continue
                # Detect image-only paragraphs
                elif len(element.contents) == 1 and element.contents[0].name == 'img':
                    img = element.contents[0]
                    img_src = img.get('src', '')
                    structured_data.append({
                        "id": generate_block_id("image", img_src),
                        "type": "image_block",
                        "url": img_src,
                        "alt": img.get('alt', ''),
                        "title": img.get('title', '') or ''
                    })
                    continue
            
            # --- HEADINGS ---
            if tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
                level = int(tag[1])
                content_text = element.get_text().strip()
                structured_data.append({
                    "id": generate_block_id(f"h{level}", content_text),
                    "type": "heading",
                    "level": level,
                    "content": content_text,
                    "html": "".join(str(c) for c in element.contents).strip(),
                    "runs": get_inline_runs(element)
                })
                
            # --- BLOCKQUOTES ---
            elif tag == 'blockquote':
                content_text = element.get_text().strip()
                structured_data.append({
                    "id": generate_block_id("quote", content_text),
                    "type": "blockquote",
                    "content": content_text,
                    "html": "".join(str(c) for c in element.contents).strip(),
                    "runs": get_inline_runs(element)
                })
                
            # --- CODE BLOCKS & DIAGRAMS ---
            elif tag == 'pre':
                code_elem = element.find('code')
                if code_elem:
                    lang_classes = code_elem.get('class', [])
                    lang = "text"
                    for cls in lang_classes:
                        if cls.startswith('language-'):
                            lang = cls.replace('language-', '')
                            break
                    
                    code_text = code_elem.get_text()
                    if lang == 'mermaid':
                        structured_data.append({
                            "id": generate_block_id("diagram", code_text),
                            "type": "diagram_block",
                            "format": "mermaid",
                            "content": code_text.strip()
                        })
                    else:
                        structured_data.append({
                            "id": generate_block_id("code", code_text),
                            "type": "code_block",
                            "language": lang,
                            "content": code_text,
                            "lines": code_text.split('\n')
                        })
                    
            # --- TABLES ---
            elif tag == 'table':
                table_data = self._parse_table(element)
                table_data["id"] = generate_block_id("table", json.dumps(table_data.get("headers", [])))
                structured_data.append(table_data)
                
            # --- LISTS ---
            elif tag in ('ul', 'ol'):
                list_type = 'unordered' if tag == 'ul' else 'ordered'
                list_data = self._parse_list(element, list_type)
                list_data["id"] = generate_block_id("list", json.dumps(list_data.get("items", [])[:1]))
                structured_data.append(list_data)
                
            # --- DIVIDERS ---
            elif tag == 'hr':
                structured_data.append({
                    "id": generate_block_id("divider", "hr"),
                    "type": "divider"
                })
                
            # --- PARAGRAPHS ---
            elif tag == 'p':
                content_text = element.get_text().strip()
                structured_data.append({
                    "id": generate_block_id("paragraph", content_text),
                    "type": "paragraph",
                    "content": content_text,
                    "html": "".join(str(c) for c in element.contents).strip(),
                    "runs": get_inline_runs(element)
                })
                
            # --- FALLBACK ---
            else:
                content_text = element.get_text().strip()
                structured_data.append({
                    "id": generate_block_id("paragraph", content_text),
                    "type": "paragraph",
                    "content": content_text,
                    "html": "".join(str(c) for c in element.contents).strip(),
                    "runs": get_inline_runs(element)
                })

        # Calculate Statistics Metadata
        total_words = 0
        total_chars = 0
        links = []
        code_block_languages = []
        block_types = {}
        headings_hierarchy = []
        
        def walk_items(block):
            nonlocal total_words, total_chars
            b_type = block.get("type", "unknown")
            block_types[b_type] = block_types.get(b_type, 0) + 1
            
            if b_type == "list":
                for item in block.get("items", []):
                    content_str = item.get("content", "")
                    total_words += len(content_str.split())
                    total_chars += len(content_str.replace(" ", ""))
                    for run in item.get("runs", []):
                        if run.get("link"):
                            links.append({"text": run["text"], "url": run["link"]})
                    if "nested_list" in item:
                        walk_items(item["nested_list"])
            elif b_type == "table":
                for header in block.get("headers", []):
                    content_str = header.get("content", "")
                    total_words += len(content_str.split())
                    total_chars += len(content_str.replace(" ", ""))
                    for r in header.get("runs", []):
                        if r.get("link"):
                            links.append({"text": r["text"], "url": r["link"]})
                for row in block.get("rows", []):
                    for cell in row:
                        content_str = cell.get("content", "")
                        total_words += len(content_str.split())
                        total_chars += len(content_str.replace(" ", ""))
                        for r in cell.get("runs", []):
                            if r.get("link"):
                                links.append({"text": r["text"], "url": r["link"]})
            elif b_type == "code_block":
                code_block_languages.append(block.get("language", "text"))
            elif b_type == "diagram_block":
                code_block_languages.append(block.get("format", "mermaid"))
            elif b_type in ("paragraph", "heading", "blockquote"):
                content_str = block.get("content", "")
                total_words += len(content_str.split())
                total_chars += len(content_str.replace(" ", ""))
                for r in block.get("runs", []):
                    if r.get("link"):
                        links.append({"text": r["text"], "url": r["link"]})
                
                if b_type == "heading":
                    headings_hierarchy.append({
                        "id": block.get("id"),
                        "level": block.get("level"),
                        "content": content_str
                    })
                        
        for block in structured_data:
            walk_items(block)
            
        # If not rich mode, prune blocks to simple flat elements
        if not rich:
            structured_data = self._prune_blocks_for_simple_mode(structured_data)
            # Remove IDs from headings outline for cleaner metadata
            headings_hierarchy = [
                {"level": h["level"], "content": h["content"]}
                for h in headings_hierarchy
            ]
            
        final_output = {
            "document_metadata": {
                "version": "2.1",
                "total_blocks": len(structured_data),
                "word_count": total_words,
                "character_count_no_spaces": total_chars,
                "estimated_reading_time_minutes": round(total_words / 200, 1),
                "block_types_distribution": block_types,
                "headings_hierarchy": headings_hierarchy,
                "hyperlinks": links,
                "code_languages": list(set(code_block_languages))
            },
            "blocks": structured_data
        }

        return json.dumps(final_output, indent=indent)