"""Embed JSON data directly into JS files for file:// protocol compatibility."""
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
ASSETS = ROOT / "assets"


def embed_glossary():
    glossary_data = (ASSETS / "data" / "glossary.json").read_text()
    js_path = ASSETS / "js" / "glossary.js"
    js_content = js_path.read_text()
    embedded = f"window.__GLOSSARY_DATA__ = {glossary_data};\n"
    js_path.write_text(embedded + js_content)
    size_kb = len(embedded + js_content) / 1024
    print(f"Glossary embedded into glossary.js ({size_kb:.0f} KB)")


def embed_search_index():
    search_data = (ASSETS / "data" / "search_index.json").read_text()
    js_path = ASSETS / "js" / "search.js"
    js_content = js_path.read_text()
    embedded = f"window.__SEARCH_INDEX__ = {search_data};\n"
    js_path.write_text(embedded + js_content)
    size_kb = len(embedded + js_content) / 1024
    print(f"Search index embedded into search.js ({size_kb:.0f} KB)")


def main():
    print("Embedding JSON data into JS files for offline use...")
    embed_glossary()
    embed_search_index()
    total_js = sum(f.stat().st_size for f in (ASSETS / "js").glob("*.js"))
    print(f"\nTotal JS size: {total_js/1024:.0f} KB")


if __name__ == "__main__":
    main()
