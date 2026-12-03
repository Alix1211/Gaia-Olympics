// Gaia Futsal R06 src/match.js, lines 710-747. Reference only; requires original game context.
function part(key){
 const sprite=image[key];
 return sprite?.complete&&sprite.naturalWidth?sprite:null;
}
function kitPart(team,keeper,key){
 const variant=keeper?'keeper':'field';
 const code=keeper?team.keeperKit:team.code;
 return part(variant+'/'+code+'/'+key)??part(key);
}
function drawPart(src,x,y,w,h,angle=0,ax=.5,ay=.5){
 if(!src)return;ctx.save();ctx.translate(x,y);ctx.rotate(angle);ctx.drawImage(src,-w*ax,-h*ay,w,h);ctx.restore();
}

const HEAD_SC=56/182;                       // 얼굴 폭(피부) 182px → 몸통 폭 62
const HEAD_AX=327/516,HEAD_AY=427/654;      // 머리 PNG의 턱 위치(비율)
function drawRig(p,size){
 const team=cfg.teams[p.team],keeper=p.id===GOALIE,head=part('head'+p.head);
 const torso=kitPart(team,keeper,'torso'),shoeL=kitPart(team,keeper,'shoeL'),shoeR=kitPart(team,keeper,'shoeR');
 const handL=part('handL'),handR=part('handR');
 if(!torso||!head||!head.naturalWidth||!shoeL||!shoeR||!handL||!handR)return false;
 const mov=clamp(hypot(p.vx,p.vy)/200,0,1),stride=Math.sin(p.bobPhase)*mov,air=Math.abs(stride);
 const flip=p.dirX<-.12?-1:1,lean=mov*.10+stride*.07,scale=size/150;
 const k=p.v2Kick,elapsed=k?simT-k.time:99,shoot=elapsed>=0&&elapsed<.32?Math.sin(Math.PI*elapsed/.32):0;
 const extend=shoot*(k?.kind==='shot'?44:30),kx=k?k.x*flip:0,ky=k?k.y:0;
 const tackle=p.tackle&&p.dashTime>0?1:0,sq=1-.10*tackle+.06*air;
 ctx.save();ctx.scale(scale*flip,scale);
 const y=2-air*5,handY=14-air*5;
 drawPart(shoeL,-24+stride*14,68-14*Math.max(0,stride),58,44,stride*.34);
 drawPart(shoeR,24-stride*14+extend*kx,68-14*Math.max(0,-stride)+extend*ky-8*shoot,58,44,-stride*.34+shoot*.34);
 drawPart(handL,-55-stride*9,handY+stride*11,40,40,-stride*.28);
 ctx.save();ctx.translate(0,y);ctx.rotate(lean);ctx.scale(1/Math.sqrt(sq),sq);
 drawPart(torso,0,0,80,80*(torso.naturalHeight||torso.height)/(torso.naturalWidth||torso.width));
 ctx.restore();
 drawPart(handR,55+stride*9,handY-stride*11,40,40,stride*.28);
 const hw=head.naturalWidth*HEAD_SC,hh=head.naturalHeight*HEAD_SC;
 drawPart(head,lean*12,-46-air*5+y*.5,hw,hh,-lean*.40,HEAD_AX,HEAD_AY);
 ctx.restore();return true;
}
