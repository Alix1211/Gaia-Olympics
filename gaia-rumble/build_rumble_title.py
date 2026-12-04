from base64 import b64encode
from pathlib import Path

root = Path(__file__).parent
html = (root / "GAIA_RUMBLE_CITY_R33_IMAGE_UI.html").read_text()
source = (root / "upload/1000130569.jpg").read_bytes()
assert source[:4] == b"RIFF" and source[8:12] == b"WEBP"
art = "data:image/webp;base64," + b64encode(source).decode()


def insert(old, new):
    global html
    assert html.count(old) == 1, old[:100]
    html = html.replace(old, new, 1)


insert("<title>GAIA RUMBLE R33 | 네 구역</title>", "<title>GAIA RUMBLE R34</title>")
insert("</style>", """
#titleScreen{position:absolute;inset:0;z-index:20;display:grid;align-items:center;background:#110403;overflow:hidden;isolation:isolate}
#titleScreen .titleArt{position:absolute;right:-8%;top:0;height:100%;width:auto;max-width:none;z-index:-2}
#titleScreen::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(90deg,#0d0304 4%,#100304 16%,#100304dc 23%,#10030435 40%,transparent 51%)}
#titleScreen .titleMenu{margin-left:8cqw;width:33cqw}
#titleScreen h1{font:700 clamp(29px,7.2cqw,126px)/.87 Georgia,serif;letter-spacing:-.045em;margin:0 0 4cqw;color:#fff0da;text-shadow:0 .2cqw 1.5cqw #150504}
#titleScreen h1 span{display:block}
#titleEnter{display:block;min-width:min(100%,18cqw);min-height:44px;padding:1cqw 2.2cqw;border:0;color:#ffead9;background:var(--tab) center/100% 100% no-repeat;font-size:clamp(13px,1.55cqw,24px);font-weight:750}
#titleEnter:active{background-image:var(--selected);color:#2c1019}
</style>""")
insert("</main>", f"""
<section id="titleScreen" aria-labelledby="titleLogo">
  <img class="titleArt" src="{art}" alt="" fetchpriority="high">
  <div class="titleMenu">
    <h1 id="titleLogo"><span>GAIA</span><span>RUMBLE</span></h1>
    <button id="titleEnter" type="button">게임 시작</button>
  </div>
</section>
</main>""")
insert("function frame(now){", """function frame(now){
  if(!titleScreen.hidden){requestAnimationFrame(frame);return;}""")
insert("document.addEventListener('keydown',event=>{", """document.addEventListener('keydown',event=>{
  if(!titleScreen.hidden)return;""")
insert("reset();load();loadCityArt()", """const titleScreen=document.getElementById('titleScreen');
const titleEnter=document.getElementById('titleEnter');
const gameplayLayers=[...gameFrame.children].filter(layer=>layer!==titleScreen);
for(const layer of gameplayLayers)layer.inert=true;
let hasSavedGame=false;
try{
  const saved=JSON.parse(localStorage.getItem(storageKey));
  hasSavedGame=!!saved&&Number.isInteger(saved.stage)&&Array.isArray(saved.bag);
}catch{}
titleEnter.textContent=hasSavedGame?'이어하기':'게임 시작';
titleEnter.onclick=()=>{
  if(titleScreen.hidden)return;
  clearControls();
  for(const layer of gameplayLayers)layer.inert=false;
  priorFrame=undefined;
  titleScreen.hidden=true;
  wakeAudio();
};
reset();load();loadCityArt()""")

output = root / "GAIA_RUMBLE_CITY_R34_MAIN_SCREEN.html"
output.write_text(html)
