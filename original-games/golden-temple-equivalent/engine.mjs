import { randomInt } from "node:crypto";

export const SYMBOLS = ["scarab","gem","ruby","mask","coin","wild","stone","scatter"];
const WEIGHTS = [22,18,16,14,12,6,8,4];
const PAY = { scarab:0.12, gem:0.16, ruby:0.22, mask:0.3, coin:0.45, wild:0.8 };
const pick = (rng) => { let n=rng()*WEIGHTS.reduce((a,b)=>a+b,0); for(let i=0;i<WEIGHTS.length;i++){n-=WEIGHTS[i];if(n<0)return SYMBOLS[i];} return "scarab"; };
export function makeGrid(rows, rng=Math.random) {
  return Array.from({length:6},()=>Array.from({length:rows},()=>pick(rng)));
}
function evaluate(grid, bet) {
  const rows=grid[0].length, wins=[];
  for(const symbol of Object.keys(PAY)){
    let ways=1, columns=0;
    for(let c=0;c<6;c++){
      const count=grid[c].filter(s=>s===symbol||s==="wild").length;
      if(!count) break;
      ways*=count; columns++;
    }
    if(columns>=3) wins.push({symbol,columns,ways,multiplier:PAY[symbol]*ways});
  }
  const multiplier=wins.reduce((n,w)=>n+w.multiplier,0);
  const scatter=grid.flat().filter(s=>s==="scatter").length;
  const stones=grid.flat().filter(s=>s==="stone").length;
  return {wins, payout:Math.floor(bet*multiplier*100)/100, scatter, stones};
}
export function playRound({bet,rows=3,freeSpins=0,rng=Math.random,maxCascades=8}) {
  if(!Number.isFinite(bet)||bet<=0||bet>10000) throw new Error("Invalid bet");
  let currentRows=Math.max(3,Math.min(6,rows)), grid=makeGrid(currentRows,rng), total=0, cascades=[], bonusStarted=false;
  const multiplier=freeSpins>0?2:1;
  for(let step=0;step<maxCascades;step++){
    const result=evaluate(grid,bet);
    if(!result.wins.length) break;
    const paid=Math.floor(result.payout*multiplier*100)/100;
    total+=paid;
    cascades.push({...result,payout:paid,grid:structuredClone(grid)});
    if(currentRows<6) currentRows++;
    grid=makeGrid(currentRows,rng);
    if(currentRows===6 && !bonusStarted && freeSpins===0){bonusStarted=true;}
  }
  const scatterCount=grid.flat().filter(s=>s==="scatter").length;
  const awardedFreeSpins=freeSpins>0?0:(bonusStarted?8:(scatterCount>=3?8:0));
  return {bet,rows:currentRows,grid,totalWin:Math.floor(total*100)/100,cascades,freeSpinsAwarded:awardedFreeSpins,freeSpinMultiplier:multiplier,waysAtMax:currentRows===6?46656:null};
}
export function createRng(seed) {
  let x=(seed>>>0)||0x9e3779b9;
  return ()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return (x>>>0)/4294967296;};
}
