## LinPilot

LinPilot is a set of scripts that aims to increase productivity (or increase cognitive retardation) for Linux users. It users ollama as a backend to generate answers for a set of queries. Intitially what started of as a wrapper for ollama and fabric turned to this.

### Features
+ [x] Extract Article Wisdom (inspired by fabric, this feature allows the user to input a pdf, that is processed via leveraging the langchain library, and then ask queries to a local ollama model)
+ [x] Summarize (Summarize any file or any text on your clipboard)
+ [x] Provide Guidance (Helps you out when you find yourself in a ditch)
+ [x] Ollama Model Selector
+ [x] Zenity/Rofi/Markdown output
+ [x] Direct copy to your clipboard

### To-Do List

- [ ] Add support for the entire Wikipedia zim file without vectorising it
- [ ] Integrate it with tesseract
- [ ] Add Archwiki as a data source
- [ ] Polish RAG a bit more

## Dependencies
```
ollama python-langchain-community python-langchain rofi zenity langchain-ollama langchain-core
```
ArchLinux or Archlinux based users can install most of them using ```yay```

## NVIDIA GPU 
 Users with an nvidia graphics card can use the ```ollama-cuda``` package

 ```
yay -S ollama-cuda cuda
```

## AMD GPU

```ollama-rocm``` would be optimal for users with an amd gpu

```
yay -S ollama-rocm
```
