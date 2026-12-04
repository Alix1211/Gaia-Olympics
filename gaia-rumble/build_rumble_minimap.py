from pathlib import Path

root = Path(__file__).parent
html = (root / "GAIA_RUMBLE_CITY_R38_MAP_LAYER.html").read_text()


def edit(old, new):
    global html
    assert html.count(old) == 1, old
    html = html.replace(old, new, 1)


edit("<title>GAIA RUMBLE R38</title>", "<title>GAIA RUMBLE R39</title>")
edit("#mapToggle{width:clamp(62px,9.3cqw,155px)}", "#mapToggle{width:clamp(86px,14.8cqw,300px)}")
edit('id="nav" width="160" height="124"', 'id="nav" width="240" height="186"')
edit("  const mx=x=>6+x/mapW*(w-12),my=y=>6+y/mapH*(h-12);", """  const inset=full?6:9;
  const mx=x=>inset+x/mapW*(w-inset*2),my=y=>inset+y/mapH*(h-inset*2);""")
edit("const marker=full?7:4;", "const marker=full?7:6;")
edit("const radius=full?6:2.8;", "const radius=full?6:4.2;")
edit("const size=full?9:4;", "const size=full?9:6;")
(root / "GAIA_RUMBLE_CITY_R39_LARGER_MINIMAP.html").write_text(html)
