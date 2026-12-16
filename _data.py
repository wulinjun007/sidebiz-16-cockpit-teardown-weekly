# 生成 teardown-data.js（页面与试验共用）
import json, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent
TITLES = {"nhtsa2013":"NHTSA Visual-Manual Driver Distraction Guidelines（Federal Register 2013-04-26）","euroncap_buttons":"Euro NCAP：Buttons are back for basic functions（2026-10-12）","euroncap_2026":"Euro NCAP：2026 protocol changes（2025-11-26）","miit_ota2025":"工业和信息化部 市场监管总局关于进一步加强智能网联汽车产品准入、召回及软件在线升级管理的通知（2025-02-25）","xinhua_physical2026":"新华社：新国标拟增加汽车实体操纵件相关要求（2026-02-15）","volvo_ex30_dest":"Volvo EX30 支持页：Finding and selecting a navigation destination","volvo_ex30_climate":"Volvo EX30 支持页：Activating manual climate mode","volvo_ex30_voice":"Volvo EX30 支持页：Using voice control","volvo_ex30_park":"Volvo EX30 支持页：Parking view","volvo_ex30_ota":"Volvo EX30 支持页：Over-the-air updates","volvo_ex30_display":"Volvo EX30 支持页：Display views","polestar2_dest":"Polestar 2（2025）手册：Getting directions with Google Maps","polestar2_display":"Polestar 2（2025）手册：Handling the center display","polestar2_climate":"Polestar 2（2025）手册：Climate controls for passenger compartment","polestar2_voice":"Polestar 2（2025）手册：Voice control with Google Gemini","polestar2_park":"Polestar 2（2025）手册：Activating Park Assist Camera","polestar2_ota":"Polestar 2（2025）手册：Software updates over-the-air (OTA)"}
def build():
    d = json.loads((ROOT/'samples/teardown-data.json').read_text())
    src = {}
    for f in sorted((ROOT/'sources').glob('*.md')):
        head = f.read_text().split('\n', 1)[0]
        m = re.search(r'<!-- (\S+) \| 访问 ([^（]+)（上海时间）', head)
        src[f.stem] = dict(url=m.group(1), access=m.group(2).strip()+'（上海时间）', title=TITLES.get(f.stem, f.stem))
    d['sources'] = src
    (ROOT/'teardown-data.js').write_text('window.TD_DATA=' + json.dumps(d, ensure_ascii=False) + ';\n')
    return d
if __name__ == '__main__':
    d = build(); print(len(d['records']), len(d['sources']))
