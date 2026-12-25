"""本物の写真を、主役がまん中に大きく入る真四角に切る。python _dev/real.py → image/real/*.webp
元は image/creatures/（横1227px）。数字は左上の x・y と、四角の大きさ。右下には、ねんどの子の丸が乗る"""
from pathlib import Path
from PIL import Image
S = Path(__file__).resolve().parent.parent; (S / 'image/real').mkdir(exist_ok=True)
CUT = dict(aoumiushi=(546, 90, 640), hanahaze=(150, 90, 760), kaeruankou=(0, 110, 800), kingyohanadai=(400, 70, 720), kokeginpo=(335, 150, 740), kurohoshiishimochi=(760, 330, 460), nekozame=(120, 20, 900), nijiginpo=(90, 200, 720), otohimeebi=(0, 160, 690), shiroumiushi=(0, 10, 880), tatsunoitoko=(390, 140, 780), tatsunootoshigo=(220, 50, 740), utsubo=(430, 120, 780))
for k, (x, y, w) in CUT.items():
    im = Image.open(S / f'image/creatures/{k}.webp').convert('RGB'); assert x + w <= im.width and y + w <= im.height, k
    im.crop((x, y, x + w, y + w)).resize((560, 560), Image.LANCZOS).save(S / f'image/real/{k}.webp', quality=80, method=6)
print(len(CUT), sum(f.stat().st_size for f in (S / 'image/real').glob('*.webp')) // 1024, 'KB')
