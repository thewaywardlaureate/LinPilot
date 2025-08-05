#!/bin/bash

# Enforce Ollama cleanup on any exit
trap 'pkill -f "ollama" &>/dev/null' EXIT

# Check if Ollama is running
check_ollama_status() {
    if ! pgrep -f "ollama" > /dev/null; then
        answer=$(echo -e "Yes\nNo" | rofi -dmenu -p "Ollama not running. Start it?")
        if [[ "$answer" == "Yes" ]]; then
            kitty -e sudo systemctl start ollama.service
        else
            notify-send "Ollama required" "Ollama service not started."
            exit 1
        fi
    fi
}

# Choose task
task=$(echo -e "Summarize\nGuidance (Technical)\nGuidance (General)\nExtract Article Wisdom" | rofi -dmenu -p "Select Task")
[[ -z "$task" ]] && exit 1

check_ollama_status

# Choose model
model=$(ollama list | awk '{print $1}' | tail -n +2 | rofi -dmenu -p "Choose model")
[[ -z "$model" ]] && exit 1

case "$task" in
    "Summarize")
        output=$(python3 summarize_custom.py "$model")
        ;;
    "Guidance (Technical)")
        output=$(python3 provide_guidance_technical.py "$model")
        ;;
    "Guidance (General)")
        output=$(python3 provide_guidance_general.py "$model")
        ;;
    "Extract Article Wisdom")
        pdf_file=$(zenity --file-selection --title="Select PDF file")
        [[ -z "$pdf_file" ]] && exit 1

        query=$(rofi -dmenu -p "Query:")
        [[ -z "$query" ]] && exit 1

        output_mode=$(echo -e "Rofi\nZenity\nMarkdown" | rofi -dmenu -p "Output Mode:")
        [[ -z "$output_mode" ]] && exit 1

        output=$(python3 extract_article_wisdom-wis.py "$pdf_file" "$model" "$query")

        if [[ "$output_mode" == "Rofi" ]]; then
            rofi -e "$output"
        elif [[ "$output_mode" == "Zenity" ]]; then
            zenity --text-info --title="Wisdom" --width=700 --height=500 <<< "$output"
        elif [[ "$output_mode" == "Markdown" ]]; then
            keyword=$(rofi -dmenu -p "Enter keyword:")
            keyword=${keyword:-wisdom}
            ts=$(date +"%Y%m%d-%H%M%S")
            save_dir=~/Documents/Logseq/pages/extracted
            mkdir -p "$save_dir"
            file_path="$save_dir/${keyword}-${ts}.md"
            echo -e "# $keyword - $ts\n\n$output" > "$file_path"
            notify-send "Markdown file saved" "$file_path"
        fi
        ;;
    *)
        rofi -e "Invalid task selected."
        exit 1
        ;;
esac

# Copy result to clipboard if not empty
if [[ -n "$output" ]]; then
    echo "$output" | wl-copy
    notify-send "Result copied to clipboard"
fi

