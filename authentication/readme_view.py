from django.http import HttpResponse
from django.shortcuts import render
import markdown
import os


def readme_view(request):
    """Serve the README.md file as HTML"""
    readme_path = os.path.join(os.path.dirname(__file__), "..", "..", "README.md")

    try:
        with open(readme_path, "r", encoding="utf-8") as f:
            markdown_content = f.read()

        html = markdown.markdown(
            markdown_content, extensions=["codehilite", "tables", "toc"]
        )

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
                code {{ background: #f4f4f4; padding: 2px 5px; border-radius: 3px; font-family: 'Consolas', 'Monaco', monospace; }}
                pre {{ background: #f8f8f8; padding: 15px; border-radius: 5px; overflow-x: auto; }}
                pre code {{ background: none; padding: 0; }}
                blockquote {{ border-left: 4px solid #ddd; margin: 0; padding-left: 20px; color: #666; }}
                table {{ border-collapse: collapse; width: 100%; margin: 10px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 8px 12px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
                .back-link {{ display: inline-block; margin-bottom: 20px; padding: 8px 16px; 
                           background: #007cba; color: white; text-decoration: none; border-radius: 4px; }}
                .back-link:hover {{ background: #005a87; }}
            </style>
        </head>
        <body>
            <a href="/api/docs/" class="back-link">← Back to API Docs</a>
            {html}
        </body>
        </html>
        """

        return HttpResponse(html_template)

    except FileNotFoundError:
        return HttpResponse("<h1>README.md not found</h1>", status=404)
