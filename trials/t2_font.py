# 从 TTC 取出简体中文字面，存为 OTF（satori 不收 TTC）
import sys, pathlib
from fontTools.ttLib import TTCollection
out = pathlib.Path(__file__).resolve().parent/'fonts'; out.mkdir(exist_ok=True)
for w in ('Regular', 'Bold'):
    c = TTCollection(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{w}.ttc')
    for f in c.fonts:
        if f['name'].getDebugName(1) == 'Noto Sans CJK SC':
            f.save(out/f'NotoSansCJKsc-{w}.otf'); print(w, 'ok'); break
