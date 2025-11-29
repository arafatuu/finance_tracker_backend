import markdown
import os


def convert_md_to_html():
    """Convert README.md to HTML for viewing in browser"""

    # Read the README.md file
    with open("README.md", "r", encoding="utf-8") as f:
        markdown_content = f.read()

    # Convert to HTML
    html = markdown.markdown(
        markdown_content, extensions=["codehilite", "tables", "toc"]
    )

    # Add basic CSS styling
    html_template = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Personal Finance Tracker - README</title>
        <meta charset="utf-8">
        <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif; 
                   line-height: 1.6; max-width: 900px; margin: 0 auto; padding: 20px; }}
            h1 {{ color: #333; border-bottom: 2px solid #eee; padding-bottom: 10px; }}
            h2 {{ color: #444; border-bottom: 1px solid #eee; padding-bottom: 5px; }}
            h3 {{ color: #666; }}
            code {{ background: #f4f4f4; padding: 2px 5px; border-radius: 3px; }}
            pre {{ background: #f8f8f8; padding: 15px; border-radius: 5px; overflow-x: auto; }}
            blockquote {{ border-left: 4px solid #ddd; margin: 0; padding-left: 20px; color: #666; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px 12px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        {html}
    </body>
    </html>
    """

    # Write HTML file
    with open("README.html", "w", encoding="utf-8") as f:
        f.write(html_template)

    print("✅ README.md converted to README.html")
    print("📄 You can now open README.html in your web browser")
    return os.path.abspath("README.html")


if __name__ == "__main__":
    html_path = convert_md_to_html()
    print(f"📍 File location: {html_path}")
