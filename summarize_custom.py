#!/usr/bin/env python3
import sys
import os
import subprocess
from datetime import datetime

def get_text_input():
    src = subprocess.run(
        ["rofi", "-dmenu", "-i", "-p", "Input Source:"],
        input="Clipboard\nFile\n", text=True, stdout=subprocess.PIPE
    ).stdout.strip()

    if src == "Clipboard":
        return os.popen("wl-paste").read().strip()
    elif src == "File":
        file_path = subprocess.run(
            ["zenity", "--file-selection", "--title=Select file", "--file-filter=*.pdf *.txt"],
            stdout=subprocess.PIPE, text=True
        ).stdout.strip()
        if not file_path:
            sys.exit(0)
        if file_path.endswith(".pdf"):
            from langchain_community.document_loaders import PyPDFLoader
            loader = PyPDFLoader(file_path)
            pages = loader.load()
            return "\n\n".join([p.page_content for p in pages])
        else:
            with open(file_path, "r") as f:
                return f.read()
    else:
        subprocess.run(["rofi", "-e", "No input source selected."])
        sys.exit(1)

def summarize(model: str, text: str) -> str:
    prompt = (
        "Summarize the following content in exactly 400-500 words.\n"
        "Only output the summary as well-formatted Markdown (headers, lists, etc.).\n"
        "Do NOT include any reasoning or explanation.\n\n"
        f"{text}"
    )
    result = subprocess.run(["ollama", "run", model, prompt], stdout=subprocess.PIPE, text=True)
    return result.stdout.strip()

def main():
    if len(sys.argv) < 2:
        print("Usage: summarize_custom.py <model>")
        sys.exit(1)

    model = sys.argv[1]
    text = get_text_input()
    if not text.strip():
        subprocess.run(["rofi", "-e", "Input is empty. Please provide content."])
        sys.exit(1)

    output = summarize(model, text)
    if not output:
        subprocess.run(["rofi", "-e", "Ollama failed to generate summary."])
        sys.exit(1)

    output_mode = subprocess.run(
        ["rofi", "-dmenu", "-i", "-p", "Output Mode:"],
        input="Rofi\nZenity\nMarkdown\n", text=True, stdout=subprocess.PIPE
    ).stdout.strip()

    if output_mode == "Rofi":
        subprocess.run(["rofi", "-e", output])
    elif output_mode == "Zenity":
        subprocess.run(["zenity", "--text-info", "--title=Summary", "--width=700", "--height=500"], input=output, text=True)
    elif output_mode == "Markdown":
        keyword = subprocess.run(
            ["rofi", "-dmenu", "-p", "Enter keyword:"],
            stdout=subprocess.PIPE, text=True
        ).stdout.strip() or "summary"

        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        save_dir = os.path.expanduser("~/Documents/Logseq/pages/extracted")
        os.makedirs(save_dir, exist_ok=True)
        file_path = os.path.join(save_dir, f"{keyword}-{ts}.md")

        with open(file_path, "w") as f:
            f.write(f"# {keyword} - {ts}\n\n{output}")

        subprocess.run(["notify-send", "Markdown file saved", file_path])
    else:
        subprocess.run(["rofi", "-e", "Invalid output mode selected."])

    print(output)

if __name__ == "__main__":
    main()
