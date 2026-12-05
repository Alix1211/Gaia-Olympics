const chapterScreen=document.getElementById('chapterPresentation');
const chapterVisual=document.getElementById('chapterVisual');
const chapterBackdrop=document.getElementById('chapterBackdrop');
const chapterLook=document.getElementById('chapterLook');
const chapterCopy=document.getElementById('chapterCopy');
const chapterTrack=document.getElementById('chapterTrack');
const chapterWindow=document.getElementById('chapterWindow');
const chapterLabel=document.getElementById('chapterLabel');
const chapterCard=document.getElementById('chapterCard');
const chapterCardLabel=document.getElementById('chapterCardLabel');
const chapterCardTitle=document.getElementById('chapterCardTitle');
const chapterTattoo=document.getElementById('chapterTattoo');
const chapterNext=document.getElementById('chapterNext');
const chapterSkip=document.getElementById('chapterSkip');
const chapterMeter=document.getElementById('chapterMeter');
const chapterReduce=window.matchMedia('(prefers-reduced-motion: reduce)');
let chapterPlayback=null;

function chapterFlags(){
  return progress.storyFlags.chapterPresentation??={seen:{}};
}
function chapterTitleFrame(chapter){
  const title=chapterStory.flow[chapter].title;
  return {title,kicker:'제 '+chapter+' 장',seconds:2.45};
}
function chapterPanels(keys){
  return keys.map(key=>chapterStory.panels[key]);
}
function chapterPortrait(id){
  return resolveCastPortrait('',Number(id))?.src;
}
function drawChapterFrame(){
  const player=chapterPlayback;
  const frame=player.frames[player.index];
  player.elapsed=0;
  player.lastFrame=null;
  chapterMeter.style.transform='scaleX(0)';
  chapterCard.hidden=!frame.title;
  chapterCopy.hidden=Boolean(frame.title);
  chapterVisual.hidden=Boolean(frame.title);
  chapterScreen.style.setProperty('--chapter-accent',frame.accent||'#ffbf77');
  chapterNext.textContent=player.index===player.frames.length-1?'플레이':'계속';
  if(frame.title){
    chapterCardLabel.textContent=frame.kicker;
    chapterCardTitle.textContent=frame.title;
    chapterTattoo.src=document.querySelector('#titleScreen .titleArt').src;
    return;
  }
  const art=chapterStory.art[frame.image];
  const backdrop=art||storyAssets[frame.background]?.bg;
  chapterBackdrop.hidden=!backdrop;
  if(backdrop)chapterBackdrop.src=backdrop;
  chapterLook.replaceChildren();
  const portraits=art?[]:(frame.cast||'').split(',').filter(Boolean).map(chapterPortrait).filter(Boolean);
  for(const source of portraits){
    const img=document.createElement('img');
    img.alt='';img.src=source;chapterLook.append(img);
  }
  chapterLook.hidden=!portraits.length;
  chapterLook.dataset.count=portraits.length;
  chapterScreen.dataset.side=chapterVisual.dataset.side=frame.side||'left';
  chapterVisual.removeAttribute('data-panel');
  void chapterVisual.offsetWidth;
  chapterVisual.dataset.panel=player.index;
  chapterLabel.textContent=frame.label;
  const lines=frame.paragraphs.map(line=>{
    const p=document.createElement('p');p.textContent=line;return p;
  });
  chapterTrack.replaceChildren(...lines);
  chapterTrack.style.transform='translateY(0)';
  chapterWindow.scrollTop=0;
}
function tickChapterFrame(now){
  const player=chapterPlayback;
  if(!player)return;
  const frame=player.frames[player.index];
  if(document.hidden)player.lastFrame=null;
  else{
    if(player.lastFrame!==null)player.elapsed+=Math.min(.1,(now-player.lastFrame)/1000);
    player.lastFrame=now;
    const ratio=Math.min(1,player.elapsed/frame.seconds);
    chapterMeter.style.transform='scaleX('+ratio+')';
    if(!frame.title&&!chapterReduce.matches){
      const height=chapterWindow.clientHeight;
      const overflow=Math.max(0,chapterTrack.scrollHeight-height+height*.12);
      const start=height*.29,end=-overflow-height*.08;
      const scroll=Math.min(1,Math.max(0,(ratio-.05)/.9));
      chapterTrack.style.transform='translateY('+Math.round(start+(end-start)*scroll)+'px)';
    }
    if(ratio===1&&(frame.title||!chapterReduce.matches)){
      nextChapterFrame();
      if(chapterPlayback!==player)return;
    }
  }
  player.request=requestAnimationFrame(tickChapterFrame);
}
function finishChapterPresentation(){
  const player=chapterPlayback;
  if(!player)return;
  chapterPlayback=null;
  cancelAnimationFrame(player.request);
  chapterScreen.hidden=true;
  for(const [layer,wasInert] of player.layers)layer.inert=wasInert;
  clearControls();
  priorFrame=undefined;
  if(player.focus?.isConnected)player.focus.focus({preventScroll:true});
  player.done();
}
function nextChapterFrame(){
  if(!chapterPlayback)return;
  if(chapterPlayback.index+1>=chapterPlayback.frames.length)finishChapterPresentation();
  else{
    chapterPlayback.index++;
    drawChapterFrame();
  }
}
function presentChapterFrames(frames,done){
  if(!frames.length){done();return;}
  if(chapterPlayback)return;
  const layers=gameplayLayers.map(layer=>[layer,layer.inert]);
  const focus=document.activeElement;
  clearControls();
  for(const [layer] of layers)layer.inert=true;
  chapterPlayback={frames,done,layers,focus,index:0,elapsed:0,lastFrame:null,request:0};
  chapterScreen.hidden=false;
  drawChapterFrame();
  chapterNext.focus({preventScroll:true});
  chapterPlayback.request=requestAnimationFrame(tickChapterFrame);
}
chapterNext.onclick=nextChapterFrame;
chapterSkip.onclick=finishChapterPresentation;
window.addEventListener('keydown',event=>{
  if(!chapterPlayback||event.key==='Tab')return;
  event.preventDefault();
  event.stopImmediatePropagation();
  if(event.repeat)return;
  if(event.key==='Escape')finishChapterPresentation();
  else if(event.key==='Enter'||event.code==='Space'){
    if(document.activeElement===chapterSkip)finishChapterPresentation();
    else nextChapterFrame();
  }
},{capture:true});
function playChapterOpening(done){
  const frames=[
    ...chapterPanels(['openingA','openingB']),
    {title:'10년 전, 1995년',kicker:'10월 1일 · 카무로쵸',seconds:2.15},
    chapterTitleFrame(1),
    ...chapterPanels(chapterStory.flow[1].enter)
  ];
  presentChapterFrames(frames,()=>{
    chapterFlags().seen['chapter-1']=true;
    done();
  });
}
function recordChapterBoundary(scene,next){
  if(next?.chapter===scene.chapter)return;
  chapterFlags().pending={from:scene.chapter,to:next?.chapter??0};
}
function playPendingChapter(done){
  const flags=chapterFlags();
  const scene=currentStory();
  const pending=flags.pending;
  const chapter=scene?.chapter??0;
  const arriving=Boolean(chapter&&scene.order===1&&!flags.seen['chapter-'+chapter]);
  const exiting=pending?.to===chapter;
  const frames=[];
  if(exiting)frames.push(...chapterPanels(chapterStory.flow[pending.from]?.exit||[]));
  if(arriving){
    const entry=chapterStory.flow[chapter];
    frames.push(chapterTitleFrame(chapter),...chapterPanels(entry.enter));
  }
  presentChapterFrames(frames,()=>{
    if(arriving)flags.seen['chapter-'+chapter]=true;
    if(exiting)delete flags.pending;
    if(arriving||exiting)persist();
    done();
  });
}
function playChapterSceneCard(scene,resume){
  const key=storyKey(scene);
  const art=chapterStory.scenes[key];
  if(!art||chapterFlags().seen[key])return false;
  presentChapterFrames(chapterPanels([art]),()=>{
    chapterFlags().seen[key]=true;
    persist();
    if(currentStory()===scene)resume();
  });
  return true;
}
