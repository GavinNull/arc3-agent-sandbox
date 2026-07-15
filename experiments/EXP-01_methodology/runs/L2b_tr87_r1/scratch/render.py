import numpy as np
from PIL import Image

PALETTE = {0:(0,0,0),1:(0,116,217),2:(255,65,54),3:(46,204,64),4:(255,220,0),
5:(170,170,170),6:(240,18,190),7:(255,133,27),8:(127,219,255),
9:(135,12,37),10:(0,31,63),11:(57,204,204),12:(226,220,220),
13:(139,0,139),14:(210,105,30),15:(255,255,255)}


def save(grid, path, scale=8):
    g = np.array(grid)
    img = Image.new('RGB', (64*scale, 64*scale))
    px = img.load()
    for r in range(64):
        for c in range(64):
            color = PALETTE.get(g[r][c], (255,0,255))
            for dr in range(scale):
                for dc in range(scale):
                    px[c*scale+dc, r*scale+dr] = color
    img.save(path)
