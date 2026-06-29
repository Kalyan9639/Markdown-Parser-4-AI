from markdown_parser import MarkdownConverter
import os

def main():
    # 1. Define the input file
    input_file = "sample-test.md"
    
    # Check if the file exists first
    if not os.path.exists(input_file):
        print(f"❌ Error: {input_file} not found! Please create it first.")
        return

    # 2. Read the markdown content
    with open(input_file, "r", encoding="utf-8") as f:
        md_content = f.read()

    print("🚀 Starting Conversion Tests...\n")

    # 3. Initialize the Package Orchestrator
    parser = MarkdownConverter()

    try:
        # --- Test 1: HTML Conversion ---
        print("Testing HTML Conversion...", end=" ")
        html_result = parser.to_html(md_content, theme="dark", title="Test AI Document")
        with open("test_output.html", "w", encoding="utf-8") as f:
            f.write(html_result)
        print("✅ SUCCESS (Created test_output.html)")

        # --- Test 2: Word Conversion ---
        print("Testing Word Conversion...", end=" ")
        # You can pass custom styles here to test the H1-H6 customization
        custom_style = {'H1': {'color': (255, 0, 0), 'align': 'CENTER'}} 
        parser.to_word(md_content, filename="test_output.docx", custom_styles=custom_style)
        print("✅ SUCCESS (Created test_output.docx)")

        # --- Test 3: JSON Conversion ---
        print("Testing JSON Conversion...", end=" ")
        json_result = parser.to_json(md_content)
        with open("test_output.json", "w", encoding="utf-8") as f:
            f.write(json_result)
        print("✅ SUCCESS (Created test_output.json)")

        print("\n" + "="*30)
        print("🎉 ALL TESTS PASSED SUCCESSFULLY!")
        print("="*30)
        print("Files created: \n- test_output.html\n- test_output.docx\n- test_output.json")

    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")

if __name__ == "__main__":
    main()