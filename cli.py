import os
import sys
import argparse
import webbrowser
from rag import run_rag_query

def format_console_output(query, response):
    print("=" * 80)
    print(f"QUERY: {query}")
    print("=" * 80)
    
    if not response.get("answerable", False):
        print("\n[UNANSWERABLE] The manual does not contain instructions to answer this question.")
        print("=" * 80)
        return

    print("\n--- ILLUSTRATED PROCEDURE ---")
    for step in response.get("steps", []):
        num = step.get("step_number")
        text = step.get("text")
        citation = step.get("citation", "N/A")
        img_path = step.get("image_path")
        
        print(f"\nStep {num}: {text}")
        print(f"  [Citation]: {citation}")
        if img_path:
            print(f"  [Image Reference]: {img_path} (exists: {os.path.exists(img_path)})")
        else:
            print(f"  [Image Reference]: None")
            
    print("\n" + "=" * 80)

def generate_html_report(query, response, filename="answer.html"):
    if not response.get("answerable", False):
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>RAG Answer: Unanswerable</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    background-color: #0f172a;
                    color: #e2e8f0;
                    margin: 0;
                    padding: 40px;
                }}
                .card {{
                    background-color: #1e293b;
                    border-radius: 12px;
                    padding: 30px;
                    max-width: 800px;
                    margin: 0 auto;
                    box-shadow: 0 10px 15px -3px rgba(0,0,0,0.3);
                    border: 1px solid #334155;
                }}
                h1 {{ color: #f43f5e; font-size: 24px; margin-top: 0; }}
                p {{ line-height: 1.6; font-size: 16px; }}
            </style>
        </head>
        <body>
            <div class="card">
                <h1>Unanswerable Question</h1>
                <p><strong>Query:</strong> {query}</p>
                <p>The system has determined that the operating manual does not contain instructions to answer this question.</p>
            </div>
        </body>
        </html>
        """
    else:
        steps_html = []
        for step in response.get("steps", []):
            num = step.get("step_number")
            text = step.get("text")
            citation = step.get("citation", "N/A")
            img_path = step.get("image_path")
            
            img_element = ""
            if img_path and os.path.exists(img_path):
                # Using relative path for the HTML file
                img_element = f"""
                <div class="image-container">
                    <img src="{img_path}" alt="Step {num} Illustration">
                </div>
                """
            
            steps_html.append(f"""
            <div class="step-card">
                <div class="step-header">
                    <span class="step-num">Step {num}</span>
                    <span class="step-citation">{citation}</span>
                </div>
                <div class="step-body">
                    <p class="step-text">{text}</p>
                    {img_element}
                </div>
            </div>
            """)
            
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>Illustrated Step-by-Step Answer</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    background-color: #0f172a;
                    color: #e2e8f0;
                    margin: 0;
                    padding: 40px;
                }}
                .container {{
                    max-width: 900px;
                    margin: 0 auto;
                }}
                .header {{
                    background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
                    border-radius: 12px;
                    padding: 24px;
                    margin-bottom: 30px;
                    box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
                }}
                .header h1 {{ margin: 0 0 10px 0; font-size: 24px; }}
                .header p {{ margin: 0; font-size: 16px; opacity: 0.9; }}
                .step-card {{
                    background-color: #1e293b;
                    border: 1px solid #334155;
                    border-radius: 12px;
                    margin-bottom: 24px;
                    overflow: hidden;
                    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
                }}
                .step-header {{
                    background-color: #1e293b;
                    border-bottom: 1px solid #334155;
                    padding: 12px 20px;
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                }}
                .step-num {{
                    font-weight: bold;
                    font-size: 18px;
                    color: #3b82f6;
                }}
                .step-citation {{
                    font-size: 12px;
                    color: #94a3b8;
                    background-color: #0f172a;
                    padding: 4px 10px;
                    border-radius: 20px;
                }}
                .step-body {{
                    padding: 20px;
                }}
                .step-text {{
                    font-size: 16px;
                    line-height: 1.6;
                    margin: 0 0 15px 0;
                }}
                .image-container {{
                    background-color: #0f172a;
                    border: 1px solid #334155;
                    border-radius: 8px;
                    padding: 15px;
                    text-align: center;
                }}
                .image-container img {{
                    max-width: 100%;
                    max-height: 400px;
                    border-radius: 4px;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Illustrated Procedure</h1>
                    <p><strong>Question:</strong> {query}</p>
                </div>
                {"".join(steps_html)}
            </div>
        </body>
        </html>
        """
        
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    print(f"\n[SUCCESS] Generated illustrated HTML report at:")
    print(f"  file:///{os.path.abspath(filename).replace(os.sep, '/')}")

def main():
    parser = argparse.ArgumentParser(description="Illustrated Step-by-Step RAG CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # Query subcommand
    query_parser = subparsers.add_parser("query", help="Query the RAG system")
    query_parser.add_argument("question", type=str, help="How-to question to ask")
    query_parser.add_argument("--api-key", type=str, help="Optional Gemini API key")
    query_parser.add_argument("--open", action="store_true", help="Automatically open HTML result in browser")
    
    args = parser.parse_args()
    
    if args.command == "query":
        # Check if index exists
        if not os.path.exists(".rag_cache/metadata.json"):
            print("Error: Ingestion cache not found. Please run 'python ingest.py' first.")
            sys.exit(1)
            
        print(f"Querying system: '{args.question}'...")
        response = run_rag_query(args.question, api_key=args.api_key)
        
        # Display to console
        format_console_output(args.question, response)
        
        # Generate HTML report
        generate_html_report(args.question, response)
        
        if args.open:
            webbrowser.open(f"file:///{os.path.abspath('answer.html').replace(os.sep, '/')}")

if __name__ == "__main__":
    main()
