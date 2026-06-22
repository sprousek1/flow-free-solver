from PIL import Image
import numpy as np
from flowbot import *
from getpuz import *
img = np.array(Image.open("puzzle.png"))

img = np.array(Image.open("puzzle.png"))
if img.shape[2] == 4:
    img = img[:, :, :3]

puzz = find_puzz(img)
print(puzz)
heads = find_heads(puzz)
import matplotlib.pyplot as plt

solution = grow(puzz, heads)

if solution is None:
    print("No solution found")
else:
    plt.figure(figsize=(6, 6))
    plt.imshow(solution, cmap='tab20', vmin=0, vmax=20)
    plt.colorbar()
    plt.title("Solved puzzle")
    plt.show()
