"""Genereaza site/index.html (dashboard-ul laboratorului) din state/pipeline.json, state/research.json si state/lab_trades.csv.
Publicat pe GitHub Pages; in Safari: File > Add to Dock il face aplicatie pe Mac."""
import json, os, csv, datetime as dt
import engine
from engine import load

OUT = os.environ.get('SITE_DIR', 'site')


def build():
    P = load('pipeline.json', {}); R = load('research.json', {}); demo = load('demo_state.json', {})
    fw = {}
    p = os.path.join(engine.STATE_DIR, 'lab_trades.csv')
    if os.path.exists(p):
        with open(p) as f:
            for r in csv.DictReader(f):
                try: fw.setdefault(r['strategie'], []).append(float(r['net_pct']))
                except Exception: pass
    rows = []
    for sid, v in P.items():
        if v.get('scoasa'): continue
        acc, eq = 0.0, []
        for x in fw.get(sid, []): acc += x; eq.append(round(acc, 2))
        rows.append(dict(id=sid, m=v.get('m'), tf=v.get('tf'), fam=v.get('fam'), stage=v.get('stage'), why=v.get('why', ''),
                         rej=bool(v.get('respinsa')), demo=bool(v.get('demo')), bt=v.get('backtest') or {}, oos=v.get('oos') or {},
                         fw=v.get('forward') or {}, mc=v.get('mc_dd95_bt'), per=v.get('perioada'), hist=v.get('istoric', [])[-6:],
                         curve=(R.get('bt', {}).get(sid) or {}).get('curba', []), fwc=eq))
    data = dict(gen=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), bt_t=R.get('t'), rows=rows,
                demo=dict(eq=demo.get('equity_pct'), closed=len(demo.get('closed', []))), gates=json.load(open('gates.json')))
    os.makedirs(OUT, exist_ok=True)
    html = TEMPLATE.replace('/*DATA*/null', json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))
    with open(os.path.join(OUT, 'index.html'), 'w') as f: f.write(html)
    with open(os.path.join(OUT, 'manifest.json'), 'w') as f:
        json.dump(dict(name='Trading Lab', short_name='Trading Lab', display='standalone', background_color='#ffffff', theme_color='#0e1116', start_url='./'), f)
    return len(rows)


TEMPLATE = r'''<!DOCTYPE html>
<html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Trading Lab</title><link rel="manifest" href="manifest.json"><meta name="apple-mobile-web-app-capable" content="yes">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;800&display=swap" rel="stylesheet">
<style>
/* VOICE: sobru, de lucru. IDEA: o linie de metrou cu statii = stadiile pipeline-ului. PICTURE: linia groasa cu numarul de strategii la fiecare statie.
   COLOUR: alb, rosu/albastru/galben/verde de linie, negru; noapte #0e1116. TYPE: Figtree 800 + Figtree. LAYOUT: linia sus, coloane pe stadii, tabel, detaliu. */
:root{color-scheme:light dark;--bg:light-dark(#fff,#0e1116);--ink:light-dark(#111,#eef1f5);--mute:light-dark(#5b6470,#9aa4b2);--rule:light-dark(#e6e8ec,#262b33);
--card:light-dark(#f6f7f9,#161a21);--red:#e6261f;--blue:#0a5cff;--amber:#ffb400;--green:#00a05a}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Figtree,system-ui,sans-serif;overflow-x:clip}
.band{padding:clamp(20px,3vw,40px) max(4vw,16px)}h1{font-weight:800;font-size:clamp(28px,4vw,44px);line-height:1.05;margin:0 0 6px;text-wrap:balance}
h2{font-size:20px;margin:0 0 12px}.mute{color:var(--mute)}.scroll{overflow-x:auto}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
</style></head><body>
<style>.top{display:flex;flex-wrap:wrap;gap:12px 32px;align-items:end;justify-content:space-between}.kpi{display:flex;gap:28px;flex-wrap:wrap}
.kpi b{display:block;font-size:28px;font-weight:800;white-space:nowrap}.kpi span{font-size:13px;color:var(--mute)}
.metro{position:relative;margin-top:22px}.metro svg{width:100%;height:120px;display:block}</style>
<section class="band"><div class="top"><div><h1 id="title">Laboratorul de strategii</h1>
<div class="mute" id="sub"></div></div><div class="kpi" id="kpi"></div></div>
<div class="metro"><svg id="line" role="img" aria-label="Pipeline-ul strategiilor"></svg></div></section>
<style>.dk{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}@media(max-width:700px){.dk{grid-template-columns:repeat(2,minmax(0,1fr))}}
.dk div{background:var(--card);border-radius:10px;padding:12px}.dk b{display:block;font-size:24px;font-weight:800;white-space:nowrap}.dk span{font-size:13px;color:var(--mute)}
.openp{margin-top:10px;background:var(--card);border-radius:10px;padding:12px;font-size:15px}.est{color:var(--mute);font-size:12px}</style>
<style>.fg{display:flex;gap:10px;flex-wrap:wrap;margin:0 0 10px}.fg div{background:var(--card);border-radius:10px;padding:8px 12px;font-size:14px}.fg b{font-size:18px}
.up{color:var(--green)}.dn{color:var(--red)}td.l{text-align:left}</style>
<section class="band" id="scan"><h2>Scanner piețe <span class="mute" style="font-size:13px;font-weight:400" id="supd">se încarcă…</span></h2>
<div class="fg" id="fg"></div><div class="scroll"><table id="stb"></table></div>
<div class="mute" style="font-size:12px;margin-top:6px">Trend: prețul față de mediile de 50 și 200 de ore. Volatilitate: unde e ATR-ul de acum față de ultimele 300 de ore (100 = cea mai mare). Sentiment: cât la sută din clienții Capital.com sunt pe long. Perspectiva 24h e statistică, nu o predicție sigură: din ~3 ani de istoric, în toate momentele cu aceeași stare (trend + zona RSI2), cât de des a crescut prețul în următoarele 24h, randamentul median și intervalul în care au căzut 80% din cazuri. Se actualizează la o oră.</div></section>
<section class="band" id="demo"><h2>Cont DEMO <span class="mute" style="font-size:13px;font-weight:400" id="dupd">se încarcă…</span></h2>
<div class="dk" id="dk"></div><div class="openp" id="dopen"></div>
<h3 style="font-size:15px;margin:18px 0 8px">Ultimele tranzacții</h3><div class="scroll"><table id="dtr"></table></div>
<div class="mute" style="font-size:12px;margin-top:6px">Rezultat în % din preț. La pozițiile închise de stopul de pe Capital.com, ieșirea e estimată la nivelul stopului (marcat cu *). Se actualizează singur la 5 minute.</div></section>
<style>.cols{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px}@media(max-width:900px){.cols{grid-template-columns:repeat(2,minmax(0,1fr))}}
.col{background:var(--card);border-radius:10px;padding:10px;min-height:80px}.col h3{font-size:13px;margin:0 0 8px;display:flex;justify-content:space-between}
.chip{display:block;width:100%;text-align:left;border:1px solid var(--rule);background:var(--bg);color:var(--ink);border-radius:8px;padding:6px 8px;margin-bottom:6px;font:13px/1.3 Figtree,sans-serif;cursor:pointer;min-height:44px}
.chip:focus-visible{outline:2px solid var(--blue)}.chip.rej{opacity:.55}.chip small{display:block;color:var(--mute)}.tag{font-size:11px;font-weight:600;border-radius:4px;padding:0 4px;margin-left:4px}
.tag.d{background:var(--amber);color:#111}</style>
<section class="band"><h2>Pe stadii</h2><label class="mute" style="font-size:14px"><input type="checkbox" id="showrej"> arată și respinsele</label><div class="cols" id="cols" style="margin-top:10px"></div></section>
<style>table{border-collapse:collapse;width:100%;font-size:14px}th,td{padding:7px 8px;border-bottom:1px solid var(--rule);text-align:right;white-space:nowrap}
th:first-child,td:first-child{text-align:left}th{font-size:12px;color:var(--mute);font-weight:600;cursor:pointer}tr.sel td{background:var(--card)}
.pos{color:var(--green)}.neg{color:var(--red)}</style>
<section class="band"><h2>Toate strategiile</h2><div class="scroll"><table id="tbl"></table></div></section>
<style>.det{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px}@media(max-width:800px){.det{grid-template-columns:1fr}}
.fig{position:relative;min-height:220px}.fig>svg{position:absolute;inset:0;width:100%;height:100%}.why{background:var(--card);border-radius:10px;padding:12px;font-size:14px}</style>
<section class="band" id="detail"><h2 id="dt">Detaliu</h2><div class="det"><div><div class="mute" style="font-size:13px">Curba de câștig: backtest (gri) și forward live (albastru), % cumulat după costuri</div><div class="fig"><svg id="eq"></svg></div></div>
<div><div class="why" id="why"></div><div id="hist" style="margin-top:12px;font-size:13px"></div></div></div></section>
<section class="band mute" style="font-size:13px" id="gates"></section>
<script>
{
const D=/*DATA*/null;
const ST=['IDEE','BACKTEST','OUT_OF_SAMPLE','FORWARD','CANDIDAT','LIVE'],NM={IDEE:'Idee',BACKTEST:'Backtest',OUT_OF_SAMPLE:'Out of sample',FORWARD:'Forward (paper)',CANDIDAT:'Candidat',LIVE:'Live'};
const COL=['#9aa4b2','#e6261f','#ffb400','#0a5cff','#00a05a','#111'];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const f=(x,d=2)=>x==null||x===''?'–':(+x).toFixed(d);const sg=x=>x==null?'':(x>0?'pos':x<0?'neg':'');
let showRej=false,sel=null,sortK='stage';
const rows=D.rows;
document.getElementById('sub').textContent=`Actualizat ${D.gen} · ${rows.length} strategii · praguri fixate dinainte`;
const live=rows.filter(r=>!r.rej),cand=rows.filter(r=>r.stage==='CANDIDAT'),fwd=rows.filter(r=>r.stage==='FORWARD'&&!r.rej);
document.getElementById('kpi').innerHTML=[[fwd.length,'în forward'],[cand.length,'candidate'],[rows.filter(r=>r.rej).length,'respinse'],[D.demo.eq==null?'–':(D.demo.eq>0?'+':'')+f(D.demo.eq)+'%','cont DEMO']].map(([a,b])=>`<div><b>${esc(a)}</b><span>${esc(b)}</span></div>`).join('');
function metro(){const s=document.getElementById('line'),W=s.clientWidth||800,H=120,x0=40,x1=W-40,dx=(x1-x0)/5,y=48;
 let h=`<line x1="${x0}" y1="${y}" x2="${x1}" y2="${y}" stroke="currentColor" stroke-width="10" stroke-linecap="round" opacity=".12"/>`;
 ST.forEach((k,i)=>{if(i<5)h+=`<line x1="${x0+i*dx}" y1="${y}" x2="${x0+(i+1)*dx}" y2="${y}" stroke="${COL[i+1]}" stroke-width="10"/>`});
 ST.forEach((k,i)=>{const n=rows.filter(r=>r.stage===k&&!r.rej).length,x=x0+i*dx;
  h+=`<circle cx="${x}" cy="${y}" r="16" fill="var(--bg)" stroke="${COL[i]}" stroke-width="5"/><text x="${x}" y="${y+5}" text-anchor="middle" font-weight="800" font-size="14" fill="currentColor">${n}</text>
  <text x="${x}" y="${y+42}" text-anchor="middle" font-size="${W<520?10:13}" fill="currentColor">${esc(W<520?NM[k].split(' ')[0]:NM[k])}</text>`});
 s.setAttribute('viewBox',`0 0 ${W} ${H}`);s.innerHTML=h;}
const ro=new ResizeObserver(()=>{metro();eqc()});ro.observe(document.body);
function cols(){document.getElementById('cols').innerHTML=ST.map(k=>{const L=rows.filter(r=>r.stage===k&&(showRej||!r.rej));
 return `<div class="col"><h3><span>${esc(NM[k])}</span><span class="mute">${L.length}</span></h3>${L.map(r=>`<button class="chip ${r.rej?'rej':''}" data-id="${esc(r.id)}">${esc(r.m)} ${esc(r.tf)} ${esc(r.fam)}${r.demo?'<span class="tag d">DEMO</span>':''}<small>${esc(r.id.split('_').slice(3).join(' '))}</small></button>`).join('')||'<div class="mute" style="font-size:13px">—</div>'}</div>`}).join('')}
document.getElementById('showrej').addEventListener('change',e=>{showRej=e.target.checked;cols()});
document.getElementById('cols').addEventListener('click',e=>{const b=e.target.closest('.chip');if(b)pick(b.dataset.id,true)});
const C=[['Strategie',r=>r.id,'l'],['Stadiu',r=>NM[r.stage]+(r.rej?' ✕':'')],['BT tr.',r=>r.bt.n],['BT câșt. %',r=>r.bt.win],['BT PF',r=>r.bt.pf],['BT net %',r=>r.bt.net,1],['BT cădere %',r=>r.bt.dd],['OOS tr.',r=>r.oos.n],['OOS câșt. %',r=>r.oos.win],['OOS PF',r=>r.oos.pf],['OOS net %',r=>r.oos.net,1],['Fwd tr.',r=>r.fw.n],['Fwd câșt. %',r=>r.fw.win],['Fwd net %',r=>r.fw.net,1],['MC cădere 95%',r=>r.mc]];
function tbl(){const L=[...rows].sort((a,b)=>sortK==='stage'?(ST.indexOf(b.stage)-ST.indexOf(a.stage))||(a.rej-b.rej):((b.oos.net??-1e9)-(a.oos.net??-1e9)));
 document.getElementById('tbl').innerHTML='<thead><tr>'+C.map((c,i)=>`<th data-i="${i}">${esc(c[0])}</th>`).join('')+'</tr></thead><tbody>'+L.map(r=>`<tr data-id="${esc(r.id)}" class="${r.id===sel?'sel':''}">`+C.map(c=>{const v=c[1](r);return `<td class="${c[2]===1?sg(v):''}">${typeof v==='number'?f(v,c[0].includes('tr.')?0:2):esc(v??'–')}</td>`}).join('')+'</tr>').join('')+'</tbody>'}
document.getElementById('tbl').addEventListener('click',e=>{const th=e.target.closest('th');if(th){sortK=sortK==='stage'?'oos':'stage';tbl();return}const tr=e.target.closest('tr[data-id]');if(tr)pick(tr.dataset.id,false)});
function eqc(){const s=document.getElementById('eq'),r=rows.find(x=>x.id===sel);if(!r){s.innerHTML='';return}
 const W=s.clientWidth||600,H=s.clientHeight||220,a=r.curve||[],b=r.fwc||[],all=[0,...a,...b.map(x=>x+(a.at(-1)||0))],lo=Math.min(...all),hi=Math.max(...all),n=a.length+b.length||1;
 const X=i=>20+i/(n)*(W-40),Y=v=>H-20-(v-lo)/((hi-lo)||1)*(H-40);
 const pa=a.map((v,i)=>`${X(i+1)},${Y(v)}`).join(' '),pb=b.map((v,i)=>`${X(a.length+i+1)},${Y(v+(a.at(-1)||0))}`).join(' ');
 s.setAttribute('viewBox',`0 0 ${W} ${H}`);
 s.innerHTML=`<line x1="20" x2="${W-20}" y1="${Y(0)}" y2="${Y(0)}" stroke="currentColor" opacity=".2"/>${pa?`<polyline points="20,${Y(0)} ${pa}" fill="none" stroke="#9aa4b2" stroke-width="2"/>`:''}${pb?`<polyline points="${X(a.length)},${Y(a.at(-1)||0)} ${pb}" fill="none" stroke="#0a5cff" stroke-width="2.5"/>`:''}<text x="20" y="14" font-size="12" fill="currentColor" opacity=".7">${f(hi,1)}%</text><text x="20" y="${H-4}" font-size="12" fill="currentColor" opacity=".7">${f(lo,1)}%</text>`}
function pick(id,scroll){sel=id;const r=rows.find(x=>x.id===id);tbl();eqc();
 document.getElementById('dt').textContent=r.id;
 document.getElementById('why').innerHTML=`<b>${esc(NM[r.stage])}${r.rej?' · respinsă':''}</b><br>${esc(r.why)}${r.per?`<br><span class="mute">Antrenament ${esc(r.per[0])} → ${esc(r.per[1])}, out of sample ${esc(r.per[1])} → ${esc(r.per[2])}</span>`:''}${r.bt.hold!=null?`<br><span class="mute">Hold în antrenament: ${f(r.bt.hold)}% (cădere ${f(r.bt.hold_dd)}%)</span>`:''}`;
 document.getElementById('hist').innerHTML=(r.hist||[]).map(h=>`<div class="mute">${esc(h.t)}: ${esc(NM[h.din]||'nou')} → ${esc(NM[h.in_])}</div>`).join('');
 if(scroll)document.getElementById('detail').scrollIntoView({behavior:'smooth'})}
const G=D.gates;document.getElementById('gates').innerHTML=`<b>Praguri.</b> Backtest: min ${G.backtest.min_trades} tranzacții, profit factor ≥ ${G.backtest.min_pf}, cădere ≤ ${G.backtest.max_dd}%, Sortino ≥ ${G.backtest.min_sortino}, bate hold-ul la același risc, fără tranzacție norocoasă. Out of sample (ultimele ${Math.round((1-G.is_share)*100)}% din date): min ${G.oos.min_trades} tranzacții, PF ≥ ${G.oos.min_pf}, net pozitiv. Forward: min ${G.forward.min_trades} tranzacții și ${G.forward.min_days} zile, PF ≥ ${G.forward.min_pf}, cădere ≤ ${G.forward.max_dd}%, Monte Carlo ≤ ${G.forward.max_mc_dd}%. LIVE se pornește doar manual. Backtest pe ~3 ani de istoric Capital.com (indici, aur, EUR/USD) și Binance (crypto); laboratorul live folosește prețurile Capital.com.`;
const RAW='https://raw.githubusercontent.com/ssgunther365/trading-lab/main/state/';
const MRN={r3:'RSI3',cum:'RSI2 cumulat',pb:'Bollinger %b'};
const NMD=new Proxy({'US100_15m_EMA_9-21':'US100 trend 15m','US100_5m_BRK_48-3':'US100 breakout 5m'},{get:(o,k)=>o[k]||(typeof k==='string'&&k.includes('_')?(()=>{const p=k.split('_');return p[0]+' '+(p[2]==='MR'?(MRN[p[3].split('-')[0]]||'MR'):p[2])+' '+p[1]})():undefined)});
const ro2=x=>new Date(x*1000).toLocaleString('ro-RO',{timeZone:'Europe/Bucharest',day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'});
async function demo(){try{
 const d=await fetch(RAW+'demo_state.json?t='+Date.now(),{cache:'no-store'}).then(r=>{if(!r.ok)throw 0;return r.json()});
 const cl=(d.closed||[]).map(c=>{const ex=c.exit||c.stop||0,est=!c.exit&&!!c.stop;return {...c,ex,est,p:c.pnl!=null?c.pnl:(ex&&c.level?c.dir*(ex/c.level-1)*100:null)}});
 const kn=cl.filter(c=>c.p!=null),w=kn.filter(c=>c.p>0).length,op=Object.entries(d.deals||{}).filter(([k,v])=>v);
 document.getElementById('dk').innerHTML=[[(d.equity_pct>0?'+':'')+f(d.equity_pct)+'%','cont de la start'],[cl.length,'tranzacții închise'],[kn.length?Math.round(100*w/kn.length)+'%':'–','tranzacții pe plus'],[op.length?'da':'nu','poziție deschisă']].map(([a,b])=>`<div><b>${esc(a)}</b><span>${esc(b)}</span></div>`).join('');
 document.getElementById('dopen').innerHTML=op.length?op.map(([k,v])=>`<b>${esc(v.dir_txt)} ${esc(v.epic||'US100')}</b> · ${esc(NMD[k]||k)} · intrare ${f(v.level,v.level<50?5:1)} · stop ${v.stop?f(v.stop,v.stop<50?5:1):'–'} · ${esc(v.size)} contracte · din ${esc(ro2(v.t))}`).join('<br>'):'<span class="mute">Nicio poziție deschisă acum. Strategii active pe demo: '+esc((d.armed_ids||[]).filter(k=>!['US100_15m_EMA_9-21','US100_5m_BRK_48-3'].includes(k)).map(k=>NMD[k]||k).join(', '))+'</span>';
 document.getElementById('dtr').innerHTML='<thead><tr><th>Închisă</th><th>Strategie</th><th>Dir.</th><th>Intrare</th><th>Ieșire</th><th>Rezultat</th></tr></thead><tbody>'+cl.slice(-15).reverse().map(c=>`<tr><td>${esc(ro2(c.t_exit))}</td><td>${esc(NMD[c.sid]||c.sid)}</td><td>${esc(c.dir_txt)}</td><td>${f(c.level,c.level<50?5:1)}</td><td>${c.ex?f(c.ex,c.ex<50?5:1):'–'}${c.est?'<span class="est">*</span>':''}</td><td class="${sg(c.p)}">${c.p==null?'–':(c.p>0?'+':'')+f(c.p)+'%'}</td></tr>`).join('')+'</tbody>';
 const k=document.querySelector('#kpi div:last-child b');if(k)k.textContent=(d.equity_pct>0?'+':'')+f(d.equity_pct)+'%';
 document.getElementById('dupd').textContent='actualizat '+new Date().toLocaleTimeString('ro-RO',{hour:'2-digit',minute:'2-digit'});
}catch(e){document.getElementById('dupd').textContent='nu pot citi datele acum, reîncerc în 5 minute'}}
async function scan(){try{
 const S=await fetch(RAW+'scanner.json?t='+Date.now(),{cache:'no-store'}).then(r=>{if(!r.ok)throw 0;return r.json()});
 const g=S.fear_greed||{};document.getElementById('fg').innerHTML=[['Fear & Greed acțiuni (CNN)',g.actiuni],['Fear & Greed crypto',g.crypto]].map(([n,v])=>`<div>${esc(n)}: <b>${v?esc(v.v):'–'}</b> <span class="mute">${v?esc(v.txt):'indisponibil'}</span></div>`).join('');
 const TR={sus:'↑ crescător',jos:'↓ descrescător',mixt:'↔ mixt'};
 document.getElementById('stb').innerHTML='<thead><tr><th>Piață</th><th>Preț</th><th>Trend</th><th>RSI2</th><th>RSI14</th><th>Volatilitate</th><th>24h</th><th>5 zile</th><th>Clienți long</th><th>Perspectiva 24h: P(sus)</th><th>median</th><th>80% între</th></tr></thead><tbody>'+
 (S.randuri||[]).map(r=>{const o=r.perspectiva;return `<tr><td>${esc(r.epic)}</td><td>${f(r.pret,r.pret<50?5:1)}</td><td class="l ${r.trend==='sus'?'up':r.trend==='jos'?'dn':''}">${esc(TR[r.trend]||r.trend)}</td><td>${f(r.rsi2,0)}</td><td>${f(r.rsi14,0)}</td><td>${esc(r.atr_perc)}</td><td class="${sg(r.ch24)}">${f(r.ch24)}%</td><td class="${sg(r.ch120)}">${f(r.ch120)}%</td><td>${r.sentiment?f(r.sentiment.long,0)+'%':'–'}</td><td class="${o&&o.p_sus>=55?'up':o&&o.p_sus<=45?'dn':''}">${o?f(o.p_sus,0)+'%':'–'}</td><td class="${o?sg(o.med):''}">${o?f(o.med)+'%':'–'}</td><td>${o?f(o.p10)+'% … '+f(o.p90)+'%':'–'}</td></tr>`}).join('')+'</tbody>';
 document.getElementById('supd').textContent='actualizat '+new Date(S.t*1000).toLocaleTimeString('ro-RO',{hour:'2-digit',minute:'2-digit'});
}catch(e){document.getElementById('supd').textContent='încă nu sunt date (prima rulare vine în maximum o oră)'}}
demo();scan();setInterval(()=>{demo();scan()},300000);document.addEventListener('visibilitychange',()=>{if(!document.hidden){demo();scan()}});
metro();cols();tbl();const first=rows.find(r=>r.stage==='CANDIDAT')||rows.find(r=>r.stage==='FORWARD'&&!r.rej);if(first)pick(first.id,false);
}
</script></body></html>'''

if __name__ == '__main__':
    print('strategii in dashboard:', build())
