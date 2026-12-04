from pathlib import Path
from base64 import b64encode
from io import BytesIO
import json
from PIL import Image

root = Path(__file__).parent
assets = {}


def sprites(prefix, pieces):
    path, = (root / "generated_images").glob(f"exec-{prefix}*.png")
    with Image.open(path) as sheet:
        for name, box in pieces.items():
            image = sheet.crop(box) if box else sheet.copy()
            assert image.mode == "RGBA" and image.getchannel("A").getextrema()[0] == 0, name
            image.thumbnail((960, 720), Image.Resampling.LANCZOS)
            out = BytesIO()
            image.save(out, "WEBP", quality=90, method=4)
            assets[name] = "data:image/webp;base64," + b64encode(out.getvalue()).decode()


sprites("caabcddf", {
    "tab": (57, 58, 385, 191), "selected": (392, 58, 722, 191),
    "fist": (97, 197, 340, 439), "grab": (429, 197, 681, 439),
    "guard": (1104, 197, 1354, 439), "kick": (97, 445, 340, 685),
    "jump": (428, 445, 682, 685), "extreme": (769, 445, 1015, 685),
    "full": (1082, 701, 1381, 853), "close": (84, 873, 270, 1051),
    "primary": (1005, 884, 1390, 1045),
})
sprites("ce5d1c4d", {
    "track": (918, 446, 1720, 507), "hp": (926, 102, 1710, 166),
    "heat": (62, 446, 841, 505), "xp": (921, 597, 1727, 636),
})
sprites("6211ed39", {
    "board": (194, 0, 998, 740), "lock": (25, 977, 218, 1163),
    "soul": (227, 977, 413, 1163), "tech": (420, 977, 613, 1163),
    "body": (621, 977, 810, 1163), "next": (816, 977, 1003, 1163),
})
sprites("edbefb29", {"joy": (170, 61, 864, 759), "knob": (1331, 245, 1670, 585)})
sprites("cdbba638", {"mainpanel": (40, 62, 1581, 906)})
sprites("caed1ba0", {"detail": (50, 76, 1039, 1378)})
sprites("5553420b", {"mapframe": (126, 113, 1131, 1134)})
sprites("87b03ed2", {"portrait": None})
sprites("e89f4f92", {"card": (192, 63, 752, 817), "cardSelected": (1024, 63, 1590, 817)})
sprites("e5a51401", {
    "playerMarker": (33, 49, 335, 351), "goalMarker": (410, 50, 675, 328),
    "punkMarker": (749, 33, 1068, 359), "rivalMarker": (1117, 33, 1435, 357),
})

html = (root / "GAIA_RUMBLE_CITY_R32_INTERFACE.html").read_text()


def replace(old, new):
    global html
    assert html.count(old) == 1, old[:100]
    html = html.replace(old, new, 1)


replace("GAIA RUMBLE R32 |", "GAIA RUMBLE R33 |")
variables = ":root{" + "".join(f'--{key}:url("{uri}");' for key, uri in assets.items()) + "}"
replace("</style>", variables + "\n" + (root / "rumble_ui.css").read_text() + "\n</style>")
replace('<div id="panelList"></div>', '<nav class="panelTabs" id="panelTabs" aria-label="메뉴 탭"></nav><div id="panelList"></div>')
replace('<button type="button" id="skills">', '<button type="button" id="statusMenu">상태</button><button type="button" id="skills">')
replace("let previousPanelFocus=null;", (root / "rumble_abilities.js").read_text() + "\nlet previousPanelFocus=null;")
replace("clearControls();panel.hidden=false;", "clearControls();panel.hidden=false;panel.dataset.kind=kind;renderMenuTabs(kind);")
replace("{skill:'능력 강화',shop:", "{status:'상태',skill:'능력 강화',shop:")
start = html.index("    for(const [tree,name,description] of [", html.index("function openPanel("))
end = html.index("    for(const key of styleKeys", start)
html = html[:start] + "    renderAbilityBoard(list);\n" + html[end:]
replace("  }else{\n    products.forEach", """  }else if(kind==='status'){
    renderStatus(list);
  }else{
    const cards=document.createElement('div');cards.className='inventoryGrid';list.append(cards);
    products.forEach""")
replace("copy.append(strong,small);div.append(copy,button);list.append(div);", """copy.append(strong,small);div.append(copy,button);
    const cards=list.querySelector('.inventoryGrid');
    if(cards){div.className='inventoryCard';cards.append(div);}
    else list.append(div);""")
replace("document.getElementById('skills').onclick=", """document.getElementById('statusMenu').onclick=()=>{if(!dialogue&&!result&&art)openPanel('status');};
document.getElementById('skills').onclick=""")
replace("function drawMap(targetCanvas,full){", """const mapSprites=Object.fromEntries(Object.entries(""" + json.dumps({k: v for k, v in assets.items() if k.endswith("Marker")}) + """).map(([key,src])=>{
  const image=new Image();image.src=src;return [key,image];
}));
function mapSprite(ctx,key,x,y,size){
  const image=mapSprites[key];
  if(image.complete&&image.naturalWidth)ctx.drawImage(image,x-size/2,y-size/2,size,size);
}
function drawMap(targetCanvas,full){""")
replace("polygon(c,[[x,y-radius],[x+radius,y],[x,y+radius],[x-radius,y]],color);",
        "mapSprite(c,group.kind==='punks'?'punkMarker':'rivalMarker',x,y,radius*2.8);")
replace("if(goal)paint(c,mx(goal.x)-size/2,my(goal.y)-size/2,size,size,'#ffd495');",
        "if(goal)mapSprite(c,'goalMarker',mx(goal.x),my(goal.y),size*1.55);")
replace("paint(c,mx(hero.x)-size/2,my(hero.y)-size/2,size,size,'#f9d7ed');",
        "mapSprite(c,'playerMarker',mx(hero.x),my(hero.y),size*1.55);")
for key, label in [("punkMarker","◆ 양아치"),("rivalMarker","◆ 야쿠자"),("goalMarker","■ 본편 목표"),("playerMarker","● 내 위치")]:
    replace(label, f'<img alt="" src="{assets[key]}"> {label[2:]}')
(root / "GAIA_RUMBLE_CITY_R33_IMAGE_UI.html").write_text(html)
