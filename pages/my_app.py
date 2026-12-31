import json
import streamlit as st

st.set_page_config(page_title="Nova Rift", page_icon="🚀")
st.html("""<style>
.stApp,header[data-testid="stHeader"]{background:#070918}
.stMainBlockContainer{padding:3.6rem 10px 0;max-width:560px}
</style>""")

# Python에서 3개 스테이지의 적 편대를 만듭니다.
waves = []
for level in range(3):
    fleet = []
    for row in range(3 + level):
        for col in range(-3, 4):
            if abs(col) <= row + 1:
                fleet.append(dict(x=240 + col*55, y=84 + row*42 + abs(col)*6,
                                  kind=row % 3, dive=0, aim=240, hp=1))
    waves.append(fleet)
waves.append([dict(x=240, y=130, kind=0, hp=60, boss=True)])

# 브라우저에서 키 입력과 실시간 화면 갱신을 처리합니다.
game = """
<!doctype html><html lang="ko"><meta charset="utf-8">
<style>
body{margin:0;color:#bbc6ed;text-align:center;font:14px sans-serif}
canvas{width:100%;max-width:480px;border-radius:18px;touch-action:none;
box-shadow:inset 0 0 0 1px #475081;cursor:pointer;outline:none}
p{margin:10px 0;line-height:1.6}
</style>
<canvas width="480" height="640" tabindex="0" aria-label="노바 리프트 슈팅 게임"></canvas>
<p>← → 또는 A D 이동 · 자동 발사 · P 일시정지<br>드래그 이동 · X 또는 NOVA 터치로 필살기<br>◆ 무기 강화 · ♥ 생명 회복</p>
<script>
const c=document.querySelector('canvas'), g=c.getContext('2d')
const waves=WAVES, colors=['#ff648e','#ffc669','#9d8cff']
const keys=new Set(), cyan='#63faff'
const stars=Array.from({length:130},()=>[Math.random()*480,Math.random()*640,Math.random()*2+.5])
let mode='ready', score=0, life=3, level=0, x=240, target=null
let enemies=[], shots=[], sparks=[], t=0, fire=0, attack=0, dive=0, shield=0

let best=0, power=1, bombs=2, flash=0, kills=0, drops=[]
try{best=Number(localStorage.novaBest)||0}catch{}
function load(){
  enemies=waves[level].map(e=>({...e,a:e.x,b:e.y}))
  shots=[]; sparks=[]; t=fire=0; attack=1; dive=2; shield=1
}
function toggle(){
  if(mode==='play') mode='pause'
  else {
    if(mode!=='pause'){
      score=level=0; life=3; x=240; power=1; bombs=2
      flash=kills=0; drops=[]; load()
    }
    mode='play'
  }
  keys.clear(); target=null
}

// 키보드와 터치 조작
c.onkeydown=e=>{
  if(e.code==='Tab')return
  e.preventDefault()
  if(!e.repeat && e.code==='KeyX')nova()
  if(!e.repeat && ['KeyP','Space','Enter'].includes(e.code)) toggle()
  keys.add(e.code)
}
c.onkeyup=e=>keys.delete(e.code)
window.onblur=()=>{if(mode==='play') toggle()}
function pointer(e){
  let r=c.getBoundingClientRect()
  return [(e.clientX-r.left)*480/r.width,(e.clientY-r.top)*640/r.height]
}
c.onpointerdown=e=>{
  c.focus(); c.setPointerCapture(e.pointerId)
  let [px,py]=pointer(e)
  if(mode!=='play'||(px>420&&py<58)) toggle()
  else if(py>592 && px>315)nova()
  else target=px
}
c.onpointermove=e=>{if(e.buttons && mode==='play') target=pointer(e)[0]}
c.onpointerup=c.onpointercancel=()=>target=null

function burst(a,b,color){
  for(let i=0;i<15;i++)
    sparks.push({a,b,color,v:Math.random()*240-120,w:Math.random()*240-120,l:.45})
}
function damage(){
  if(shield>0)return
  burst(x,574,cyan); shield=1.6
  if(--life===0)mode='lost'
}
function pick(){return enemies[Math.floor(Math.random()*enemies.length)]}

// 격추 보상과 최고 점수
function hit(e,n){
  e.hp-=n
  if(e.hp>0)return
  enemies.splice(enemies.indexOf(e),1)
  burst(e.a,e.b,colors[e.kind])
  score+=e.boss?3000:e.dive?250:100
  if(score>best){
    best=score
    try{localStorage.novaBest=best}catch{}
  }
  if(!e.boss && ++kills%5===0)
    drops.push({a:e.a,b:Math.min(400,e.b),heart:kills%15===0})
}
function advance(){
  if(enemies.length||mode!=='play')return
  if(level===waves.length-1)mode='won'
  else {level++;load()}
}
function nova(){
  if(!bombs||mode!=='play')return
  bombs--; shots=[]; flash=.45
  for(let e of [...enemies])hit(e,15)
  advance()
}

// 이동, 자동 발사, 적의 급강하와 충돌 판정
function update(dt){
  t+=dt; shield-=dt; fire-=dt; attack-=dt; dive-=dt
  flash-=dt
  drops=drops.filter(d=>{
    d.b+=140*dt
    if(Math.hypot(d.a-x,d.b-574)<32){
      if(d.heart)life=Math.min(5,life+1)
      else power=Math.min(3,power+1)
      burst(x,574,'#ffdc70')
      return false
    }
    return d.b<640
  })
  let dir=Number(keys.has('ArrowRight')||keys.has('KeyD'))
         -Number(keys.has('ArrowLeft')||keys.has('KeyA'))
  x+=target===null?dir*340*dt:Math.sign(target-x)*Math.min(Math.abs(target-x),420*dt)
  x=Math.max(22,Math.min(458,x))
  if(fire<=0){
    for(let i=0;i<power;i++){
      let offset=i-(power-1)/2
      shots.push({a:x+offset*10,b:552,v:offset*38,w:-570})
    }
    fire=.15
  }
  if(dive<=0&&!enemies[0].boss){
    let e=pick()
    if(!e.dive){e.dive=.001;e.aim=x}
    dive=2.5-level*.45
  }
  for(let e of enemies){
    if(e.boss){
      e.a=240+155*Math.sin(t*1.25)
      e.b=135+30*Math.sin(t*2)
      continue
    }
    if(e.dive)e.dive+=dt*(.42+level*.055)
    if(e.dive>1)e.dive=0
    let s=Math.sin(e.dive*Math.PI)
    e.a=(e.x+38*Math.sin(t*1.6))*(1-s)+e.aim*s
    e.b=e.y+(580-e.y)*s+6*Math.cos(t*3+e.kind)
    if(Math.hypot(e.a-x,e.b-574)<26)damage()
  }
  if(attack<=0){
    let e=pick()
    if(e.boss){
      for(let i=-2;i<=2;i++)
        shots.push({a:e.a,b:e.b,v:i*80+(x-e.a)*.3,w:230})
      attack=e.hp>30?.9:.63
    }else{
      shots.push({a:e.a,b:e.b,v:(x-e.a)*.35,w:165+level*35})
      attack=.93-level*.2
    }
  }
  for(let p of shots){
    p.a+=p.v*dt; p.b+=p.w*dt
    if(p.w<0){
      let e=enemies.find(e=>Math.abs(p.a-e.a)<(e.boss?53:19)
                          &&Math.abs(p.b-e.b)<(e.boss?29:15))
      if(e){hit(e,1);p.b=-50}
    }else if(Math.hypot(p.a-x,p.b-574)<16){damage();p.b=700}
  }
  shots=shots.filter(p=>p.b>0&&p.b<640)
  sparks=sparks.filter(p=>{p.a+=p.v*dt;p.b+=p.w*dt;return (p.l-=dt)>0})
  advance()
}

// 기체와 글자 그리기
function text(msg,a,b,size,color='white'){
  g.fillStyle=color;g.font='bold '+size+'px monospace';g.textAlign='center'
  g.fillText(msg,a,b)
}
function ship(a,b,color,player=false){
  g.save();g.translate(a,b)
  if(!player && level===3 && mode==='play')g.scale(3,2.5)
  g.shadowColor=color;g.shadowBlur=10;g.fillStyle=color
  g.fill(new Path2D(player?'M0 -24L22 15L6 9L0 16L-6 9L-22 15Z':
    'M-19 -10L-6 -5L0 -11L6 -5L19 -10L13 7L6 3L0 13L-6 3L-13 7Z'))
  g.shadowBlur=0;g.fillStyle='#141339';g.fillRect(-6,-4,12,8)
  g.fillStyle='white';g.fillRect(-3,-2,6,4)
  if(player){g.fillStyle='#ffad55';g.fillRect(-3,16,6,9+5*Math.sin(t*40))}
  g.restore()
}
function draw(){
  let bg=g.createLinearGradient(0,0,0,640)
  bg.addColorStop(0,'#101537');bg.addColorStop(.7,'#2c1856');bg.addColorStop(1,'#090e26')
  g.fillStyle=bg;g.fillRect(0,0,480,640)
  g.fillStyle='#acbdff'
  for(let [a,b,r] of stars)g.fillRect(a,(b+t*r*23)%640,r,r)
  g.strokeStyle='#735bb855';g.beginPath()
  for(let i=-10;i<=10;i++){g.moveTo(240+i*19,475);g.lineTo(240+i*74,640)}
  for(let i=0;i<10;i++){g.moveTo(0,475+i*i*2);g.lineTo(480,475+i*i*2)}
  g.stroke()
  if(mode==='play'||mode==='pause'){
    for(let e of enemies)ship(e.a,e.b,colors[e.kind])
    for(let p of shots){
      g.fillStyle=p.w<0?cyan:'#ff7059'
      g.fillRect(p.a-3,p.b-6,6,12)
    }
    for(let p of sparks){g.fillStyle=p.color;g.fillRect(p.a,p.b,4,4)}
    if(shield<=0||Math.sin(t*26)>0)ship(x,574,cyan,true)
    text(String(score).padStart(6,'0'),66,35,22,cyan)
    text(level===3?'BOSS':'WAVE 0'+(level+1),210,34,17)
    if(level===3){
      g.fillStyle='#442044';g.fillRect(40,53,400,7)
      g.fillStyle='#ff648e';g.fillRect(40,53,400*enemies[0].hp/60,7)
    }
    for(let d of drops)text(d.heart?'♥':'◆',d.a,d.b+9,28,d.heart?'#ff719d':'#ffd353')
    text('LV '+power,44,625,17,cyan)
    text('BEST '+best,195,625,16)
    g.fillStyle=bombs?'#6634ac':'#333448';g.fillRect(316,598,158,38)
    text('NOVA × '+bombs,395,624,18)
    if(flash>0){g.fillStyle='rgba(100,240,255,'+flash+')';g.fillRect(0,0,480,640)}
    text('♥'.repeat(life),365,36,24,'#ff719d')
    text('Ⅱ',449,36,24)
    if(mode==='play')return
    g.fillStyle='#080922dd';g.fillRect(0,0,480,640)
  }
  for(let i=-2;i<=2;i++)ship(240+i*54,122+Math.abs(i)*16,colors[Math.abs(i)])
  text('✦   O R B I T A L   /   0 3   ✦',240,216,14,cyan)
  let title={ready:'NOVA RIFT',pause:'PAUSED',won:'ALL CLEAR',lost:'GAME OVER'}[mode]
  text(title,240,300,72,'#bc397c');text(title,240,294,72)
  text(mode==='ready'?'적 편대 3개와 최종 보스를 격파하세요':'점수  '+score,240,348,19)
  g.fillStyle=cyan;g.fillRect(100,394,280,56)
  text(mode==='ready'?'▶  게임 시작':mode==='pause'?'▶  이어 하기':'↻  다시 하기',240,429,20,'#101537')
  text('BEST  '+best,240,497,17,cyan)
  ship(240,551,cyan,true)
}
let last=performance.now()
function frame(now){
  if(mode==='play')update(Math.min(.033,(now-last)/1000))
  last=now;draw();requestAnimationFrame(frame)
}
requestAnimationFrame(frame)
</script></html>
"""
st.iframe(game.replace("WAVES", json.dumps(waves)), height=740)