from pathlib import Path

root = Path(__file__).parent
game = (root / "GAIA_RUMBLE_CITY_R37_INTERFACE_OVERHAUL.html").read_text()


def edit(old, new):
    global game
    assert game.count(old) == 1, old
    game = game.replace(old, new, 1)


edit("<title>GAIA RUMBLE R37</title>", "<title>GAIA RUMBLE R38</title>")
edit("</style>", """
#cityMap{container-type:size}
#cityMapCard{
  position:relative;isolation:isolate;display:block;overflow:visible;
  width:min(92cqw,102cqh);height:min(90cqh,81.18cqw);max-width:none;
  border:0;border-radius:0;padding:0;background:none
}
#cityMapCard::after{
  content:"";position:absolute;inset:0;z-index:2;
  background:var(--mapframe) center/100% 100% no-repeat;pointer-events:none
}
#mapInterior{
  position:absolute;inset:4.5% 4.7% 4.6% 4.7%;z-index:0;background:#201525;
}
#mapMat{
  position:absolute;inset:14.5% 7.7% 12.2%;z-index:1;
  display:grid;place-items:center;container-type:size;overflow:hidden
}
#cityMapCanvas{
  display:block;width:min(100cqw,121.9136cqh);height:auto;aspect-ratio:790 / 648;
  max-width:100%;max-height:100%;min-width:0;min-height:0;object-fit:contain
}
#cityMapCard .mapHead{
  position:absolute;inset:8.3% 15% auto;z-index:3;display:block;
  padding:0;text-align:center;line-height:1.2;color:#fff1dc;
  font-size:clamp(12px,2.55cqh,26px);letter-spacing:.055em
}
#mapClose{
  top:-.2%;right:-.2%;z-index:4;width:max(32px,9%);height:max(32px,10%);
  border-radius:0;touch-action:manipulation
}
#mapLegend{
  position:absolute;inset:auto 8% 6.4%;z-index:3;padding:0;
  background:none;display:flex;flex-wrap:nowrap;justify-content:center;align-items:center;
  gap:clamp(5px,1.45cqh,16px);font-size:clamp(8px,1.72cqh,18px);
  line-height:1.1;white-space:nowrap
}
#mapLegend span{display:inline-flex;gap:.28em;align-items:center}
#mapLegend img{width:1em;height:1em}
</style>""")
edit("""  <div class="mapHead"><strong id="mapTitle">도시 지도</strong><button id="mapClose" type="button" aria-label="지도 닫기">×</button></div>
  <canvas id="cityMapCanvas" width="790" height="648" aria-label="현재 구역 지도"></canvas>""",
     """  <div id="mapInterior" aria-hidden="true"></div>
  <div id="mapMat"><canvas id="cityMapCanvas" width="790" height="648" aria-label="현재 구역 지도"></canvas></div>
  <div class="mapHead"><strong id="mapTitle">도시 지도</strong></div>
  <button id="mapClose" type="button" aria-label="지도 닫기">×</button>""")
edit("document.getElementById('mapClose').focus();", "document.getElementById('mapClose').focus({preventScroll:true,focusVisible:false});")
(root / "GAIA_RUMBLE_CITY_R38_MAP_LAYER.html").write_text(game)
