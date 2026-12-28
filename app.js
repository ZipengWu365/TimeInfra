'use strict';
const el = id => document.getElementById(id);
const vector = (v,n=64) => Array.isArray(v) && v.length === n && v.every(Number.isFinite);
const valid = a => a && vector(a.history,512) && ['p10','p50','p90'].every(k=>vector(a[k])) &&
  a.p50.every((v,i)=>v>=a.p10[i] && v<=a.p90[i]);
const examples = (window.TIMEINFRA_EXAMPLES?.examples || []).filter(a=>valid(a)&&vector(a.actual)&&vector(a.naive));
const live = !!window.TIMEINFRA_API;
let selected = 0, current, request;
const num = v => Number(v.toPrecision(5)).toLocaleString('en-US',{maximumSignificantDigits:5});
const colors={history:'#4a5fa8',p50:'#e0603c',actual:'#171f3c',naive:'#7d6bbd'};
const revealed = () => el('reveal').getAttribute('aria-pressed') === 'true';
const mae = name => current.actual.reduce((acc,v,i)=>acc+Math.abs(v-current[name][i]),0)/64;

function drawChart() {
  if(!current || el('forecast').hidden) return;
  const {width:W,height:H}=el('chart').getBoundingClientRect();
  if(!W) return;
  const n=Number(el('lookback').value), hist=current.history.slice(-n);
  const values=[...hist,...current.p10,...current.p90];
  const showBase=current.naive && el('baseline').checked;
  const showTruth=current.actual && revealed();
  el('actualKey').hidden=!showTruth;
  el('baseKey').hidden=!showBase;
  if(showBase) values.push(...current.naive);
  if(showTruth) values.push(...current.actual);
  const max=Math.max(...values), min=Math.min(...values), pad=(max-min||1)*.08;
  const left=W<480?44:62,right=W-12,top=27,bot=H-32;
  const x=i=>left+(i+n-1)*(right-left)/(n+63);
  const y=v=>top+(max+pad-v)*(bot-top)/(max-min+2*pad);
  const cut=x(0);
  const line=(arr,start=1)=>arr.map((v,i)=>x(i+start).toFixed(2)+','+y(v).toFixed(2)).join(' ');
  const curve=(key,points,dash='')=>'<polyline fill="none" stroke="'+colors[key]+'" stroke-width="'+(key==='history'?1.8:2.35)+'" stroke-linecap="round" stroke-linejoin="round" '+dash+' points="'+points+'"/>';
  const label=(txt,xx,yy,anchor='middle',color='#505d76')=>'<text x="'+xx+'" y="'+yy+'" font-family="system-ui,sans-serif" font-size="11" text-anchor="'+anchor+'" fill="'+color+'">'+txt+'</text>';
  const f = v => (Math.abs(v)>99999 || (v && Math.abs(v)<.001))?v.toExponential(1):Number(v.toPrecision(4)).toString();
  let svg='<rect fill="#fdf5f1" x="'+cut+'" y="'+top+'" width="'+(right-cut)+'" height="'+(bot-top)+'"/>';
  for(let i=0;i<=4;i++){
    const yy=top+(bot-top)*i/4,v=max+pad-(max-min+2*pad)*i/4;
    svg+='<path stroke="#dce1ef" d="M'+left+' '+yy+'H'+right+'"/>'+label(f(v),left-7,yy+4,'end');
  }
  svg+=label('HISTORY',left,15,'start')+label('FORECAST',right,15,'end','#b8431f');
  svg+='<path stroke="#171f3c" stroke-dasharray="4 4" d="M'+cut+' '+top+'V'+bot+'"/>';
  svg+=label('−'+(n-1),left,bot+20,'start')+label('0',cut,bot+20)+label('+64',right,bot+20,'end');
  if(cut-left>200) svg+=label('−'+n/2,x(-n/2),bot+20);
  if(right-cut>130) svg+=label('+32',x(32),bot+20);
  svg+='<polygon fill="#f2ab93" fill-opacity=".45" points="'+line(current.p10)+' '+line(current.p90).split(' ').reverse().join(' ')+'"/>';
  svg+=curve('history',line(hist,1-n));
  if(showBase) svg+=curve('naive',line(current.naive),'stroke-dasharray="5 5"');
  svg+=curve('p50',line([hist.at(-1),...current.p50],0));
  if(showTruth) svg+=curve('actual',line([hist.at(-1),...current.actual],0));
  el('chart').innerHTML=svg+'<line id="marker" stroke="#7484b1" y1="'+top+'" y2="'+bot+'" opacity="0"/>';
  el('tip').hidden=true;
  let cursor=1;
  function inspect(i){
    cursor=i;
    const t=el('tip');
    t.textContent=i<=0?'Step '+i+'\nHistory '+num(hist[n-1+i]):'Step +'+i+'\nMedian '+num(current.p50[i-1])+
      '\nP10    '+num(current.p10[i-1])+'\nP90    '+num(current.p90[i-1])+
      (showTruth?'\nActual '+num(current.actual[i-1]):'')+(showBase?'\nNaive  '+num(current.naive[i-1]):'');
    t.hidden=false;
    t.style.left=Math.max(0,x(i)>W/2?x(i)-t.offsetWidth-10:Math.min(W-t.offsetWidth,x(i)+10))+'px';
    for(const key of ['x1','x2'])el('marker').setAttribute(key,x(i));
    el('marker').setAttribute('opacity',1);
  };
  const hideTip=()=>{el('tip').hidden=true;el('marker').setAttribute('opacity',0)};
  el('chart').onpointermove=e=>inspect(Math.max(1-n,Math.min(64,Math.round((e.clientX-el('chart').getBoundingClientRect().left-cut)/(right-left)*(n+63)))));
  el('chart').onpointerleave=el('chart').onblur=hideTip;
  el('chart').onkeydown=e=>{
    if(e.key==='Escape')hideTip();
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
      e.preventDefault();
      el('tip').setAttribute('aria-live','polite');
      inspect(Math.max(1-n,Math.min(64,cursor+(e.key==='ArrowLeft'?-1:1))));
    }
  };
  el('chart').onfocus=()=>inspect(cursor);
}

function display(result) {
  current=result;
  el('download').hidden=el('results').hidden=!result;
  if(!result)return;
  el('actions').hidden=!current.actual;
  el('mode').textContent=current.actual?'Precomputed replay':'API forecast';
  el('chartTitle').textContent=current.title+(current.unit?' · '+current.unit:'');
  el('chartDesc').textContent=current.source.replace(/\.?$/,'.')+' The forecast uses all 512 observations up to step 0.'+(current.actual?' Seasonal naive repeats the last 24 hours.':'')+' Use the arrow keys on the chart to inspect values.';
  el('baseline').checked=false;
  el('reveal').setAttribute('aria-pressed','false');
  el('reveal').textContent='Reveal actuals';
  el('score').hidden=true;
  drawChart();
}
function choose(index) {
  selected=index;
  if(request)request.abort();
  [...el('cases').children].forEach((button,i)=>button.setAttribute('aria-pressed',String(index===i)));
  el('custom').hidden=index<examples.length;
  el('message').textContent='';
  display(examples[index]);
}
function initForecast(){
  const choices=examples.map(a=>a.title);
  if(live) choices.push('Your data');
  choices.forEach((name,i)=>{
    const button=document.createElement('button');
    button.textContent=name;
    button.onclick=()=>choose(i);
    el('cases').append(button);
  });
  choose(0);
  el('lookback').onchange=el('baseline').onchange=drawChart;
  el('reveal').onclick=()=>{
    const show=!revealed();
    el('reveal').setAttribute('aria-pressed',String(show));
    el('reveal').textContent=show?'Hide actuals':'Reveal actuals';
    el('score').hidden=!show;
    el('score').textContent=show?'Mean absolute error over 64 steps  ·  Zip-5M median '+num(mae('p50'))+'  ·  Seasonal naive '+num(mae('naive')):'';
    drawChart();
  };
  el('download').onclick=()=>{
    const keys=['p10','p50','p90'];
    if(current.naive)keys.push('naive');
    if(current.actual&&revealed())keys.push('actual');
    const csv=['step,history,'+keys.join(','),
      ...current.history.map((v,i)=>[i-511,v,...keys.map(()=>'')].join(',')),
      ...current.p50.map((_,i)=>[i+1,'',...keys.map(k=>current[k][i])].join(','))].join('\r\n');
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));
    a.download='Zip-5M-v0.1-'+(current.actual?'replay-'+(selected+1):'forecast')+'.csv';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),5000);
  };
  el('history').oninput=()=>{
    request?.abort();
    display(null);
    el('message').textContent='';
  };
  el('custom').onsubmit=async e=>{
    e.preventDefault();
    if(!live||selected!==examples.length)return;
    const parts=el('history').value.trim().split(/\s*,\s*|\s+/);
    const history=parts.map(Number);
    if(!vector(history,512)||parts.some(t=>!/^[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[-+]?\d+)?$/i.test(t))){
      el('message').textContent='Enter exactly 512 finite numbers without headers or gaps.';
      return;
    }
    const task=request=new AbortController();
    const timer=setTimeout(()=>task.abort('timeout'),60000);
    el('send').disabled=true;
    el('message').textContent='Requesting forecast…';
    display(null);
    try{
      const res=await fetch(window.TIMEINFRA_API,{method:'POST',signal:task.signal,headers:{'Content-Type':'application/json'},body:JSON.stringify({history})});
      if(!res.ok)throw Error();
      const {p10,p50,p90}=await res.json();
      const result={history,p10,p50,p90,title:'Your series',source:'User-provided data.'};
      if(!valid(result))throw Error();
      if(!task.signal.aborted){display(result);el('message').textContent='Forecast ready.'}
    }catch{
      if(!task.signal.aborted||task.signal.reason==='timeout')el('message').textContent='Could not complete this forecast. Try again later.';
    }finally{clearTimeout(timer);el('send').disabled=false}
  };
  new ResizeObserver(drawChart).observe(el('plot'));
}

if (examples.length || live) {
  initForecast();
} else {
  el('download').hidden = true;
  el('cases').textContent = 'Forecast examples could not be loaded. Please reload the page.';
}
