export const SYMBOLS = ["scarab","gem","ruby","mask","coin","wild","stone","scatter"];
const WEIGHTS = [22,18,16,14,12,6,8,4];
export const PAYTABLE = Object.freeze({ scarab:0.12, gem:0.16, ruby:0.22, mask:0.3, coin:0.45, wild:0.8 });
const pick = (rng) => {
  let n=rng()*WEIGHTS.reduce((a,b)=>a+b,0);
  for(let i=0;i<WEIGHTS.length;i++){n-=WEIGHTS[i];if(n<0)return SYMBOLS[i];}
  return "scarab";
};
export function makeGrid(rows, rng=Math.random) {
  if(!Number.isInteger(rows)||rows<3||rows>6) throw new Error("Rows must be 3–6");
  return Array.from({length:6},()=>Array.from({length:rows},()=>pick(rng)));
}
export function evaluateGrid(grid, bet) {
  if(!Array.isArray(grid)||grid.length!==6||!grid.every(c=>Array.isArray(c)&&c.length===grid[0].length)) throw new Error("Invalid grid");
  const wins=[], winningCells=new Set();
  for(const symbol of Object.keys(PAYTABLE)){
    let ways=1, columns=0, counts=[];
    for(let c=0;c<6;c++){
      const matching=[];
      for(let r=0;r<grid[c].length;r++) if(grid[c][r]===symbol||grid[c][r]==="wild") matching.push(r);
      if(!matching.length) break;
      counts.push(matching); ways*=matching.length; columns++;
    }
    if(columns>=3){
      for(let c=0;c<columns;c++) for(const r of counts[c]) winningCells.add(c+":"+r);
      wins.push({symbol,columns,ways,multiplier:PAYTABLE[symbol]*ways});
    }
  }
  const scatter=grid.flat().filter(s=>s==="scatter").length;
  return {wins,winningCells:[...winningCells],payout:Math.floor(bet*wins.reduce((n,w)=>n+w.multiplier,0)*100)/100,scatter};
}
export function playRound({bet,rows=3,freeSpins=0,rng=Math.random,maxCascades=8}) {
  if(!Number.isFinite(bet)||bet<=0||bet>10000) throw new Error("Invalid bet");
  if(!Number.isInteger(maxCascades)||maxCascades<1||maxCascades>20) throw new Error("Invalid cascade limit");
  let currentRows=Math.max(3,Math.min(6,Math.trunc(rows))), grid=makeGrid(currentRows,rng), total=0, cascades=[];
  const multiplier=freeSpins>0?2:1;
  for(let step=0;step<maxCascades;step++){
    const result=evaluateGrid(grid,bet);
    if(!result.wins.length) break;
    const paid=Math.floor(result.payout*multiplier*100)/100;
    total=Math.round((total+paid)*100)/100;
    cascades.push({...result,payout:paid,grid:structuredClone(grid)});
    const cleared=new Set(result.winningCells);
    const nextRows=Math.min(6,currentRows+1);
    const next=Array.from({length:6},(_,c)=>{
      const survivors=grid[c].filter((_,r)=>!cleared.has(c+":"+r));
      const refill=Array.from({length:nextRows-survivors.length},()=>pick(rng));
      return [...refill,...survivors];
    });
    currentRows=nextRows; grid=next;
  }
  const scatterCount=grid.flat().filter(s=>s==="scatter").length;
  const awardedFreeSpins=freeSpins>0?0:(scatterCount>=3?8:0);
  return {bet,rows:currentRows,grid,totalWin:total,cascades,freeSpinsAwarded:awardedFreeSpins,freeSpinMultiplier:multiplier,waysAtMax:currentRows===6?46656:null};
}
export function createRng(seed) {
  let x=(seed>>>0)||0x9e3779b9;
  return ()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return (x>>>0)/4294967296;};
}
