import requests
import re
import random

url = "https://tier2.ess-dive.lbl.gov/doi-10-15485-3013527/data/mosaic/reflectance/"
tiles = re.findall(r'href="([^"]+\.nc)"', requests.get(url).text)

tiles = random.sample(tiles, 10)
print(tiles)
