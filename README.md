## LinPilot

LinPilot is a set of scripts that aims to increase productivity (or increase cognitive retardation) for Linux users. It users ollama as a backend to generate answers for a set of queries. Intitially what started of as a wrapper for ollama and fabric turned to this.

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
