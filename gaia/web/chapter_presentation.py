from base64 import b64encode
from pathlib import Path
import json


ROOT = Path(__file__).resolve().parent


def replace_once(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f"Expected one chapter hook for {before[:84]!r}")
    return source.replace(before, after, 1)


def build_art(data):
    art = {}
    directory = ROOT / "chapter_art"
    for panel in data["panels"].values():
        if "image" not in panel:
            continue
        image_id = panel["image"]
        paths = (directory / f"{image_id}.webp", directory / panel["filename"])
        for path in paths:
            if not path.is_file():
                continue
            content = path.read_bytes()
            if content.startswith(b"\x89PNG\r\n\x1a\n"):
                mime = "image/png"
            elif content[:4] == b"RIFF" and content[8:12] == b"WEBP":
                mime = "image/webp"
            else:
                raise ValueError(f"Invalid chapter illustration: {path.name}")
            art[image_id] = f"data:{mime};base64,{b64encode(content).decode('ascii')}"
            break
    return art


MARKUP = """<section id="chapterPresentation" role="dialog" aria-modal="true" aria-label="장면 전환" hidden>
  <div id="chapterVisual" class="chapter-visual" aria-hidden="true">
    <img id="chapterBackdrop" class="chapter-backdrop" alt="">
    <div id="chapterLook" class="chapter-look"></div>
    <div class="chapter-shade"></div>
    <div class="chapter-rail"></div>
  </div>
  <div id="chapterCopy" class="chapter-copy">
    <span id="chapterLabel" class="chapter-label"></span>
    <div id="chapterWindow" class="chapter-window" aria-label="내레이션">
      <div id="chapterTrack" class="chapter-track"></div>
    </div>
  </div>
  <div id="chapterCard" class="chapter-title" hidden>
    <img id="chapterTattoo" alt="">
    <div class="chapter-title-copy"><span id="chapterCardLabel"></span><strong id="chapterCardTitle"></strong></div>
  </div>
  <div class="chapter-controls">
    <button type="button" id="chapterSkip">건너뛰기</button>
    <button type="button" id="chapterNext">계속</button>
  </div>
  <div class="chapter-meter" aria-hidden="true"><i id="chapterMeter"></i></div>
</section>
"""


def update_chapter_presentation(source):
    data = json.loads((ROOT / "chapter_scenes.json").read_text(encoding="utf-8"))
    data["art"] = build_art(data)
    css = (ROOT / "chapter_presentation.css").read_text(encoding="utf-8")
    script = (ROOT / "chapter_presentation.js").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    source = replace_once(source, "</main>", MARKUP + "</main>")
    source = replace_once(source, "</style>", css + "\n</style>")
    edits = [
        (
            "const gameplayLayers=[...gameFrame.children].filter(layer=>layer!==titleScreen);",
            "const gameplayLayers=[...gameFrame.children].filter(layer=>layer!==titleScreen&&layer.id!=='chapterPresentation');",
        ),
        (
            "  else announceStoryPhone();\n}\ntitleEnter.onclick",
            "  else playPendingChapter(announceStoryPhone);\n}\ntitleEnter.onclick",
        ),
        (
            "  const dt=priorFrame===undefined?0:Math.min(.05,(now-priorFrame)/1000);\n"
            "  priorFrame=now;syncMusic();",
            "  const dt=priorFrame===undefined?0:Math.min(.05,(now-priorFrame)/1000);\n"
            "  priorFrame=now;syncMusic();\n"
            "  if(chapterPlayback){requestAnimationFrame(frame);return;}",
        ),
        (
            "const volume=(dialogue||!phoneModal.hidden||extremeCut||audio.currentTime<voiceUntil)",
            "const volume=(dialogue||!phoneModal.hidden||extremeCut||chapterPlayback||audio.currentTime<voiceUntil)",
        ),
        (
            """  persist();showProgress();updateHud();
  if(!currentStory())message('본편 클리어 · 자유 탐색');
  else if(currentStory().chapter!==scene.chapter)message('제'+currentStory().chapter+'장 · '+currentStory().chapterTitle);
  announceStoryPhone();
}
function encounterLooks""",
            """  const next=currentStory();
  recordChapterBoundary(scene,next);
  persist();showProgress();updateHud();
  if(next?.chapter===scene.chapter){announceStoryPhone();return;}
  playPendingChapter(()=>{
    if(!next)message('본편 클리어 · 자유 탐색');
    announceStoryPhone();
  });
}
function encounterLooks""",
        ),
        (
            "function runStoryScene(scene,point){\n  if(scene.event==='chase')",
            "function runStoryScene(scene,point){\n"
            "  if(playChapterSceneCard(scene,()=>runStoryScene(scene,point)))return;\n"
            "  if(scene.event==='chase')",
        ),
        (
            """  narrative([
    ['', '1995년 10월 1일. 비 내리는 카무로쵸, 텐카이치 입구.'],
    ['카즈하', '이 입구로 들어오는 건 십 년 만이네. 많이 변했군. 비 냄새는 그대로인데.'],
    ['카즈하', '약국이 어디였지… 아치 지나 첫 모퉁이였던가. 거기서부턴 세레나까지 길을 알겠어.']
  ],()=>{
    progress.storyFlags.gateIntro=true;persist();refreshQuest();
    gameFrame.setAttribute('data-gate-reveal','');
    document.querySelector('main').focus({preventScroll:true});
  },'gaia-entry-gate');""",
            """  playChapterOpening(()=>{
    progress.storyFlags.gateIntro=true;persist();refreshQuest();
    gameFrame.setAttribute('data-gate-reveal','');
    gameFrame.focus({preventScroll:true});
  });""",
        ),
        (
            "window.gaiaHandleBack=()=>{\n  if(!phoneModal.hidden){",
            "window.gaiaHandleBack=()=>{\n  if(chapterPlayback){finishChapterPresentation();return;}\n  if(!phoneModal.hidden){",
        ),
    ]
    for before, after in edits:
        source = replace_once(source, before, after)
    before_end, tag, after_end = source.rpartition("</script>")
    if not tag:
        raise ValueError("Expected the R60 game script")
    return before_end + "\nconst chapterStory=" + payload + ";\n" + script + "\n" + tag + after_end
