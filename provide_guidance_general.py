#!/usr/bin/env python3
import sys
import os
import subprocess
from datetime import datetime

def get_input_text():
    src = subprocess.run(
        ["rofi", "-dmenu", "-p", "Input Source:"],
        input="Clipboard\nType\n", text=True, stdout=subprocess.PIPE
    ).stdout.strip()

    if src == "Clipboard":
        return os.popen("wl-paste").read().strip()
    elif src == "Type":
        typed = subprocess.run(
            ["rofi", "-dmenu", "-p", "Enter your question:"],
            stdout=subprocess.PIPE, text=True
        ).stdout.strip()
        return typed
    else:
        subprocess.run(["rofi", "-e", "No input source selected."])
        sys.exit(1)

def provide_general_guidance(model: str, text: str) -> str:
    prompt = (
        "Assume the user is a beginner. Instead of providing a direct answer, lead them to useful paths or learning resources.\n"
        "Provide thoughtful suggestions that help them discover the answer themselves.\n"
        "Only output your guidance as clean Markdown without reasoning or explanations.\n\n"
        f"{text}"
    )
    result = subprocess.run(["ollama", "run", model, prompt], stdout=subprocess.PIPE, text=True)
    return result.stdout.strip()

def main():
    if len(sys.argv) < 2:
        print("Usage: provide_guidance_general.py <model>")
        sys.exit(1)

    model = sys.argv[1]
    text = get_input_text()

    if not text:
        subprocess.run(["rofi", "-e", "Input is empty. Please provide a question."])
        sys.exit(1)

    output = provide_general_guidance(model, text)
    if not output:
        subprocess.run(["rofi", "-e", "Ollama failed to generate output."])
        sys.exit(1)

    output_mode = subprocess.run(
        ["rofi", "-dmenu", "-i", "-p", "Output Mode:"],
        input="Rofi\nZenity\nMarkdown\n", text=True, stdout=subprocess.PIPE
    ).stdout.strip()

    if output_mode == "Rofi":
        subprocess.run(["rofi", "-e", output])
    elif output_mode == "Zenity":
        subprocess.run(["zenity", "--text-info", "--title=Guidance", "--width=700", "--height=500"], input=output, text=True)
    elif output_mode == "Markdown":
        keyword = subprocess.run(
            ["rofi", "-dmenu", "-p", "Enter keyword:"],
            stdout=subprocess.PIPE, text=True
        ).stdout.strip() or "guidance"

        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        save_dir = os.path.expanduser("~/Documents/Logseq/pages/extracted")
        os.makedirs(save_dir, exist_ok=True)
        file_path = os.path.join(save_dir, f"{keyword}-{ts}.md")

        with open(file_path, "w") as f:
            f.write(f"# {keyword} - {ts}\n\n{output}")

        subprocess.run(["notify-send", "Markdown file saved", file_path])
    else:
        subprocess.run(["rofi", "-e", "Invalid output mode selected."])

if __name__ == "__main__":
    main()
