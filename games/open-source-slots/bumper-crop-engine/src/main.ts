import { playRound, mulberry32, randomSeed, ACTIVE_RTP, LINE_PAY, SCAT_PAY, SYMBOL_ORDER, type Grid, type BonusResult } from './engine';
import './style.css';
const icons:Record<string,string>={SCARECROW:'🧑‍🌾',COW:'🐄',RAM:'🐏',PIG:'🐖',RABBIT:'🐇',ROOSTER:'🐓',ACE:'🂡',KING:'👑',QUEEN:'👸',JACK:'🃏',TEN:'🔟',NINE:'9️⃣',TRACTOR:'🚜'};
const names:Record<string,string>={SCARECROW:'Scarecrow · Wild',COW:'Cow',RAM:'Ram',PIG:'Pig',RABBIT:'Rabbit',ROOSTER:'Rooster',ACE:'Ace',KING:'King',QUEEN:'Queen',JACK:'Jack',TEN:'Ten',NINE:'Nine',TRACTOR:'Tractor · Scatter'};
const bets=[0.1,0.2,0.4,0.6,0.8,1,1.2,1.4,1.6,1.8,2,3,4,5,6,7,8,9,10,15,20,25,30,35,40,45,50,75,100];
let betIndex=bets.indexOf(1),balance=1000,busy=false;
const $=<T extends HTMLElement>(id:string)=>document.getElementById(id) as T;
const board=$('board'),balanceEl=$('balance'),betEl=$('bet'),winEl=$('win'),msg=$('message'),spinBtn=$('spin') as HTMLButtonElement;
const money=(n:number)=>n.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
const sleep=(ms:number)=>new Promise(r=>setTimeout(r,ms));
function renderGrid(grid:Grid,cleared:[number,number][]=[]){
 const hits=new Set(cleared.map(([x,y])=>x+':'+y));board.innerHTML='';
 for(let y=0;y<3;y++)for(let x=0;x<5;x++){const sym=grid[x][y],cell=document.createElement('div');cell.className='cell'+(hits.has(x+':'+y)?' hit':'')+(sym==='SCARECROW'?' wild':'')+(sym==='TRACTOR'?' scatter':'');cell.innerHTML='<span>'+icons[sym]+'</span><small>'+sym+'</small>';board.appendChild(cell);}
}
function refresh(){balanceEl.textContent=money(balance);betEl.textContent=money(bets[betIndex]);($('bet-down') as HTMLButtonElement).disabled=busy||betIndex===0;($('bet-up') as HTMLButtonElement).disabled=busy||betIndex===bets.length-1;spinBtn.disabled=busy;}
async function showBonus(b:BonusResult,stake:number){
 const overlay=$('bonus'),floors=$('floors'),total=$('bonus-total');floors.innerHTML='';total.textContent='';
 b.levels.forEach((level,i)=>{const row=document.createElement('div');row.className='floor'+(i>=b.levelsReached?' dim':'');row.innerHTML='<b>FLOOR '+(i+1)+'</b>'+level.cells.map((c,j)=>'<span class="crate" id="crate-'+i+'-'+j+'">?</span>').join('');floors.appendChild(row);});
 overlay.hidden=false;
 for(let i=0;i<b.levelsReached;i++){const level=b.levels[i];for(let j=0;j<level.revealed;j++){const c=level.cells[j],el=$('crate-'+i+'-'+j);el.className='crate open';if(c.kind==='bucket'){el.textContent='🪣';el.classList.add('bucket');}else if(c.kind==='mult'){el.textContent='+1×';el.classList.add('gold');}else{el.textContent=money(c.value*stake);if(c.climbs)el.classList.add('gold');}await sleep(420);}}
 total.textContent='BONUS WIN  '+money(b.totalWin*stake);await sleep(1300);overlay.hidden=true;
}
async function spin(){
 if(busy)return;const stake=bets[betIndex];if(balance<stake){msg.textContent='Not enough demo credits. Lower your bet.';return;}
 busy=true;balance-=stake;winEl.textContent='0.00';msg.textContent='Reels spinning…';refresh();
 try{const round=playRound(mulberry32(randomSeed()));
  for(let i=0;i<round.falls.length;i++){const f=round.falls[i];renderGrid(f.grid,f.cleared);const scat=f.scatterWin?.count??0;msg.textContent='HARVEST '+(i+1)+' · '+f.lineWins.length+' line(s)'+(scat?' · '+scat+' tractors':'');if(f.bonus)await showBonus(f.bonus,stake);await sleep(480);}
  renderGrid(round.finalGrid);const won=round.totalWin*stake;balance+=won;winEl.textContent=money(won);msg.textContent=won>0?'ROUND WIN '+money(won)+' · '+round.cascades+' avalanche(s)':'No win this round. Try again.';
 }catch(e){balance+=stake;msg.textContent='Round stopped safely. Demo stake returned.';console.error(e);}finally{busy=false;refresh();}
}
$('bet-down').addEventListener('click',()=>{if(!busy){betIndex=Math.max(0,betIndex-1);refresh();}});
$('bet-up').addEventListener('click',()=>{if(!busy){betIndex=Math.min(bets.length-1,betIndex+1);refresh();}});
spinBtn.addEventListener('click',()=>void spin());
$('sound').addEventListener('click',()=>{$('sound').textContent=$('sound').textContent==='SOUND ON'?'SOUND OFF':'SOUND ON';});
$('info').addEventListener('click',()=>{$('modal').hidden=false;});
$('close').addEventListener('click',()=>{$('modal').hidden=true;});
$('modal').addEventListener('click',e=>{if(e.target===$('modal'))$('modal').hidden=true;});
window.addEventListener('keydown',e=>{if(e.code==='Space'&&!busy&&$('modal').hidden&&$('bonus').hidden){e.preventDefault();void spin();}});
$('paytable').innerHTML=SYMBOL_ORDER.map(s=>'<div><span>'+icons[s]+' '+names[s]+'</span><b>'+(s==='TRACTOR'?'3: '+SCAT_PAY[2]+'× · 4: '+SCAT_PAY[3]+'× · 5: '+SCAT_PAY[4]+'×':LINE_PAY[s as keyof typeof LINE_PAY].slice(2).map((v,i)=>(i+3)+': '+v).join(' · '))+'</b></div>').join('');
renderGrid(playRound(mulberry32(7)).falls[0].grid);refresh();console.info('Practice-only engine. Upstream reference par:',ACTIVE_RTP,'%');
