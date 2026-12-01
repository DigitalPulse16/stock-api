"""Run this once: python write_html.py — writes index.html to static/"""
import pathlib

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1.0"/>
<title>NSE AI — Indian Stock Analysis</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#0d1117;--sf:#161b22;--sf2:#21262d;--bd:#30363d;--tx:#e6edf3;--mu:#8b949e;
--bull:#3fb950;--bear:#f85149;--neu:#d29922;--ac:#58a6ff;--ac2:#bc8cff;--r:12px}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:var(--bg);color:var(--tx);min-height:100vh}
header{background:var(--sf);border-bottom:1px solid var(--bd);padding:14px 28px;display:flex;align-items:center;gap:10px;position:sticky;top:0;z-index:100}
.logo{font-size:20px;font-weight:800;color:var(--ac)}.logo span{color:var(--ac2)}
.logo-s{font-size:12px;color:var(--mu)}
.hbg{margin-left:auto;background:rgba(63,185,80,.12);color:var(--bull);border:1px solid var(--bull);border-radius:20px;padding:3px 12px;font-size:12px;font-weight:600}
.pg{max-width:900px;margin:40px auto 0;padding:0 20px}
h1{font-size:28px;font-weight:800;background:linear-gradient(135deg,var(--ac),var(--ac2));-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin-bottom:6px}
.sub{color:var(--mu);font-size:14px;margin-bottom:20px}
.mtabs{display:flex;border-bottom:1px solid var(--bd);margin-bottom:18px}
.mt{padding:10px 20px;font-size:14px;font-weight:600;cursor:pointer;border:none;background:none;color:var(--mu);border-bottom:2px solid transparent}
.mt.on{color:var(--ac);border-bottom-color:var(--ac)}
.sbox{display:flex;gap:8px;background:var(--sf);border:1px solid var(--bd);border-radius:var(--r);padding:6px 6px 6px 14px;align-items:center}
.sbox:focus-within{border-color:var(--ac)}
.sbox input{flex:1;background:none;border:none;outline:none;color:var(--tx);font-size:15px}
.sbox input::placeholder{color:var(--mu)}
.tts{display:flex;gap:3px;background:var(--sf2);border-radius:8px;padding:3px}
.tt{padding:5px 11px;font-size:12px;border:none;border-radius:6px;cursor:pointer;background:none;color:var(--mu);font-weight:600}
.tt.on{background:var(--ac);color:#fff}
.btn{padding:10px 20px;background:var(--ac);color:#fff;border:none;border-radius:8px;font-size:14px;font-weight:700;cursor:pointer;white-space:nowrap}
.btn:hover{opacity:.85}.btn:disabled{opacity:.4;cursor:not-allowed}
.qps{display:flex;gap:7px;flex-wrap:wrap;margin-top:12px;align-items:center}
.qp{padding:4px 12px;background:var(--sf2);border:1px solid var(--bd);border-radius:20px;font-size:12px;cursor:pointer;color:var(--mu)}
.qp:hover{border-color:var(--ac);color:var(--ac)}
.hint{font-size:12px;color:var(--mu);margin-top:8px}
#upMode{display:none}
.drop{border:2px dashed var(--bd);border-radius:var(--r);padding:30px 20px;text-align:center;cursor:pointer;position:relative;transition:all .2s}
.drop:hover,.drop.dg{border-color:var(--ac);background:rgba(88,166,255,.04)}
.drop input[type=file]{position:absolute;inset:0;opacity:0;cursor:pointer;width:100%;height:100%}
.dico{font-size:34px;margin-bottom:8px}.dtit{font-size:15px;font-weight:600;margin-bottom:4px}
.dhi{font-size:13px;color:var(--mu)}
.pw{display:none;position:relative;margin-top:10px;text-align:center}
.pw img{max-height:200px;border-radius:8px;border:1px solid var(--bd);max-width:100%}
.prm{position:absolute;top:6px;right:6px;background:var(--bear);color:#fff;border:none;border-radius:50%;width:24px;height:24px;cursor:pointer;font-size:12px}
.usr{display:flex;gap:8px;margin-top:12px;align-items:center}
.usr input{flex:1;background:var(--sf);border:1px solid var(--bd);border-radius:8px;padding:9px 14px;color:var(--tx);font-size:14px;outline:none}
.usr input:focus{border-color:var(--ac)}
.onote{font-size:12px;color:var(--neu);margin-top:8px;padding:8px 12px;background:rgba(210,153,34,.08);border-radius:6px;border-left:3px solid var(--neu)}
.ldg{display:none;flex-direction:column;align-items:center;gap:14px;padding:50px 0;color:var(--mu)}
.sp{width:40px;height:40px;border:3px solid var(--bd);border-top-color:var(--ac);border-radius:50%;animation:sp .7s linear infinite}
@keyframes sp{to{transform:rotate(360deg)}}
#eb{display:none;max-width:860px;margin:0 auto 18px;padding:14px 18px;background:rgba(248,81,73,.1);border:1px solid var(--bear);border-radius:var(--r);color:var(--bear);font-size:14px}
#res{display:none;max-width:1140px;margin:24px auto 60px;padding:0 20px}
.hero{background:var(--sf);border:1px solid var(--bd);border-radius:var(--r);padding:22px 26px;margin-bottom:16px;display:grid;grid-template-columns:1fr auto;gap:20px;align-items:center}
@media(max-width:640px){.hero,.g2{grid-template-columns:1fr!important}}
.hs{font-size:26px;font-weight:800}.hex{font-size:12px;color:var(--mu);margin-left:8px;font-weight:400}
.hp{font-size:22px;font-weight:700;margin-top:4px}
.hc{font-size:14px;margin-top:3px}.hc.up{color:var(--bull)}.hc.dn{color:var(--bear)}
.hm{font-size:12px;color:var(--mu);margin-top:6px}
.hr{display:flex;flex-direction:column;align-items:center;gap:10px}
.bp{padding:6px 16px;border-radius:30px;font-size:14px;font-weight:800;text-transform:uppercase;letter-spacing:1px}
.bp.bullish{background:rgba(63,185,80,.12);color:var(--bull);border:1px solid var(--bull)}
.bp.bearish{background:rgba(248,81,73,.12);color:var(--bear);border:1px solid var(--bear)}
.bp.neutral{background:rgba(210,153,34,.12);color:var(--neu);border:1px solid var(--neu)}
.cr{position:relative;width:84px;height:84px}
.cr canvas{position:absolute;top:0;left:0}
.cl{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);text-align:center;font-size:15px;font-weight:700}
.cl small{display:block;font-size:10px;color:var(--mu);font-weight:400}
.rp{display:inline-block;padding:3px 11px;border-radius:20px;font-size:11px;font-weight:700;text-transform:uppercase}
.rp.low{background:rgba(63,185,80,.1);color:var(--bull)}.rp.medium{background:rgba(210,153,34,.1);color:var(--neu)}.rp.high{background:rgba(248,81,73,.1);color:var(--bear)}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:16px}
.card{background:var(--sf);border:1px solid var(--bd);border-radius:var(--r);padding:18px 22px}
.ct{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.8px;color:var(--mu);margin-bottom:12px}
.ir{display:flex;justify-content:space-between;align-items:center;padding:7px 0;border-bottom:1px solid var(--bd)}
.ir:last-child{border-bottom:none}
.il{font-size:13px;color:var(--mu)}.iv{font-size:13px;font-weight:700}
.iv.b{color:var(--bull)}.iv.r{color:var(--bear)}.iv.n{color:var(--neu)}
.rt{height:7px;background:var(--sf2);border-radius:4px;margin-top:4px;position:relative}
.rf{height:100%;border-radius:4px}
.rth{position:absolute;top:-4px;width:14px;height:14px;border-radius:50%;transform:translateX(-50%);border:2px solid var(--bg)}
.rtk{position:absolute;top:0;width:2px;height:100%}
.rl{display:flex;justify-content:space-between;font-size:10px;color:var(--mu);margin-top:3px}
.srow{display:flex;align-items:center;gap:8px;padding:6px 0;border-bottom:1px solid var(--bd);font-size:13px}
.srow:last-child{border-bottom:none}
.dot{width:9px;height:9px;border-radius:50%;flex-shrink:0}
.dot.b{background:var(--bull)}.dot.r{background:var(--bear)}.dot.g{background:var(--mu)}
.sv{color:var(--mu);margin-left:4px}.ss{font-size:11px;margin-left:auto}
.bds{display:flex;flex-wrap:wrap;gap:7px}
.bd{padding:4px 11px;border-radius:20px;font-size:12px;font-weight:600}
.bd.up{background:rgba(63,185,80,.12);color:var(--bull)}.bd.dn{background:rgba(248,81,73,.12);color:var(--bear)}
.bd.sd{background:rgba(210,153,34,.12);color:var(--neu)}.bd.in{background:rgba(88,166,255,.1);color:var(--ac)}
.pt{padding:4px 11px;border-radius:6px;font-size:12px;background:var(--sf2);border:1px solid var(--bd)}
.ohlcv{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.oi{text-align:center}.ol{font-size:11px;color:var(--mu);text-transform:uppercase}
.ov{font-size:14px;font-weight:700;margin-top:2px}
.srr{display:flex;justify-content:space-between;margin-bottom:12px}
.srs{flex:1}.srsl{font-size:11px;color:var(--mu);text-transform:uppercase;margin-bottom:6px}
.srl{font-size:14px;font-weight:700;padding:2px 0}
.srl.s{color:var(--bull)}.srl.rs{color:var(--bear)}
.src{text-align:center;flex:0 0 auto;padding:0 12px}
.scc{background:var(--sf2);border-radius:10px;padding:14px;margin-bottom:10px}
.scc:last-child{margin-bottom:0}
.scl{font-size:13px;font-weight:700;margin-bottom:6px}
.scl.b{color:var(--bull)}.scl.r{color:var(--bear)}.scl.n{color:var(--ac)}
.scd{font-size:13px;color:var(--mu);margin-bottom:8px;line-height:1.5}
.scp{display:flex;gap:12px}
.spl{font-size:11px;color:var(--mu)}.spv{font-size:13px;font-weight:700}
.rli{list-style:none;display:flex;flex-direction:column;gap:7px}
.rli li{display:flex;gap:8px;font-size:13px;line-height:1.5;color:var(--mu)}
.rli li::before{content:'›';color:var(--ac);font-size:15px;flex-shrink:0}
.wli li{color:var(--neu)}.wli li::before{content:'⚠'}
.vc{background:linear-gradient(135deg,rgba(88,166,255,.05),rgba(188,140,255,.05));border:1px solid rgba(88,166,255,.18);border-radius:var(--r);padding:18px 22px;margin-bottom:16px}
.vt{font-size:14px;font-weight:700;color:var(--ac);margin-bottom:12px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.vg{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.vsl{font-size:11px;color:var(--mu);text-transform:uppercase;letter-spacing:.6px;margin-bottom:7px}
.vtg{display:inline-block;padding:3px 9px;border-radius:5px;font-size:12px;background:rgba(88,166,255,.1);color:var(--ac);border:1px solid rgba(88,166,255,.18);margin:2px}
.vo{font-size:13px;color:var(--mu);padding:3px 0;line-height:1.5;display:flex;gap:7px}
.vo::before{content:'•';color:var(--ac2);flex-shrink:0}
.vnote{font-size:13px;color:var(--neu);padding:10px 12px;background:rgba(210,153,34,.08);border-radius:7px;border-left:3px solid var(--neu)}
.disc{margin-top:18px;padding:12px 16px;background:var(--sf2);border-left:3px solid var(--mu);border-radius:4px;font-size:12px;color:var(--mu);line-height:1.6}
</style>
</head>
<body>
<header>
  <div><div class="logo">NSE<span>AI</span></div><div class="logo-s">Indian Stock Market Analysis</div></div>
  <div class="hbg">&#x1F1EE;&#x1F1F3; NSE / BSE</div>
</header>
<div class="pg">
  <h1>Stock Market Analysis</h1>
  <p class="sub">Search by company name or NSE ticker &middot; Intraday &middot; Swing &middot; Long-term &middot; AI Chart Analysis</p>
  <div class="mtabs">
    <button class="mt on" id="t1" onclick="setM('sym')">&#x1F4CA; Ticker / Company Name</button>
    <button class="mt" id="t2" onclick="setM('up')">&#x1F5BC;&#xFE0F; Upload Chart Image</button>
  </div>
  <div id="symMode">
    <div class="sbox">
      <input id="sIn" type="text" placeholder="RVNL, Rail Vikas Nigam, Reliance, TCS, HDFC Bank..." autocomplete="off"/>
      <div class="tts" id="tt1">
        <button class="tt" data-t="intraday">Intraday</button>
        <button class="tt on" data-t="swing">Swing</button>
        <button class="tt" data-t="longterm">Long-term</button>
      </div>
      <button class="btn" id="ab" onclick="doAna()">Analyze</button>
    </div>
    <div class="qps">
      <span style="font-size:11px;color:var(--mu)">Popular:</span>
      <span class="qp" onclick="qp('RELIANCE')">Reliance</span>
      <span class="qp" onclick="qp('TCS')">TCS</span>
      <span class="qp" onclick="qp('HDFCBANK')">HDFC Bank</span>
      <span class="qp" onclick="qp('INFY')">Infosys</span>
      <span class="qp" onclick="qp('RVNL')">RVNL</span>
      <span class="qp" onclick="qp('IRCTC')">IRCTC</span>
      <span class="qp" onclick="qp('ADANIENT')">Adani Ent</span>
      <span class="qp" onclick="qp('ZOMATO')">Zomato</span>
      <span class="qp" onclick="qp('TATAMOTORS')">Tata Motors</span>
      <span class="qp" onclick="qp('SBIN')">SBI</span>
      <span class="qp" onclick="qp('NTPC')">NTPC</span>
      <span class="qp" onclick="qp('WIPRO')">Wipro</span>
    </div>
    <div class="hint">&#x1F4A1; Type full company name or NSE ticker &mdash; "Rail Vikas Nigam", "RVNL", "Bajaj Finance"</div>
  </div>
  <div id="upMode">
    <div class="drop" id="dz">
      <input type="file" id="fi" accept="image/png,image/jpeg,image/webp"/>
      <div class="dico">&#x1F4C8;</div>
      <div class="dtit">Drop your chart screenshot here</div>
      <div class="dhi">PNG &middot; JPG &middot; WEBP &middot; Max 10 MB &middot; Click or drag</div>
    </div>
    <div class="pw" id="pw"><img id="pi" src="" alt="preview"/><button class="prm" onclick="clrImg()">&#x2715;</button></div>
    <div class="usr">
      <input id="uSym" type="text" placeholder="Optional: NSE symbol for combined analysis (e.g. RVNL)"/>
      <div class="tts" id="tt2">
        <button class="tt" data-t="intraday">Intraday</button>
        <button class="tt on" data-t="swing">Swing</button>
        <button class="tt" data-t="longterm">Long-term</button>
      </div>
      <button class="btn" id="ub" onclick="doImg()">Analyze Chart</button>
    </div>
    <div class="onote">&#x26A0; AI chart vision requires <b>OPENAI_API_KEY</b> in .env. Without it, only technical analysis (if symbol provided) runs.</div>
  </div>
</div>
<div style="max-width:900px;margin:22px auto 0;padding:0 20px">
  <div class="ldg" id="ld"><div class="sp"></div><div id="lm">Analyzing...</div></div>
  <div id="eb"></div>
</div>
<div id="res"></div>
<script>
var aType='swing',cChart=null;
function setM(m){
  document.getElementById('t1').classList.toggle('on',m==='sym');
  document.getElementById('t2').classList.toggle('on',m==='up');
  document.getElementById('symMode').style.display=m==='sym'?'':'none';
  document.getElementById('upMode').style.display=m==='up'?'':'none';
}
document.querySelectorAll('.tt').forEach(function(b){
  b.addEventListener('click',function(){
    b.closest('.tts').querySelectorAll('.tt').forEach(function(x){x.classList.remove('on');});
    b.classList.add('on');aType=b.getAttribute('data-t');
  });
});
document.getElementById('sIn').addEventListener('keydown',function(e){if(e.key==='Enter')doAna();});
function qp(s){document.getElementById('sIn').value=s;doAna();}
var dz=document.getElementById('dz'),fi=document.getElementById('fi');
fi.addEventListener('change',function(){if(fi.files[0])showPv(fi.files[0]);});
dz.addEventListener('dragover',function(e){e.preventDefault();dz.classList.add('dg');});
dz.addEventListener('dragleave',function(){dz.classList.remove('dg');});
dz.addEventListener('drop',function(e){e.preventDefault();dz.classList.remove('dg');var f=e.dataTransfer.files[0];if(f&&f.type.startsWith('image/'))showPv(f);});
dz.addEventListener('click',function(e){if(e.target!==fi)fi.click();});
fi.addEventListener('click',function(e){e.stopPropagation();});
function showPv(f){document.getElementById('pi').src=URL.createObjectURL(f);document.getElementById('pw').style.display='block';}
function clrImg(){fi.value='';document.getElementById('pi').src='';document.getElementById('pw').style.display='none';}
function busy(on,msg){document.getElementById('ld').style.display=on?'flex':'none';if(msg)document.getElementById('lm').textContent=msg;document.getElementById('eb').style.display='none';if(on)document.getElementById('res').style.display='none';}
function err(m){var b=document.getElementById('eb');b.innerHTML='&#x26A0; '+m;b.style.display='block';}
function f2(n,d){if(n==null||isNaN(n))return'&#x2014;';d=d==null?2:d;return Number(n).toLocaleString('en-IN',{minimumFractionDigits:d,maximumFractionDigits:d});}
function fV(n){if(n==null)return'&#x2014;';if(n>=1e7)return(n/1e7).toFixed(2)+'Cr';if(n>=1e5)return(n/1e5).toFixed(2)+'L';if(n>=1e3)return(n/1e3).toFixed(0)+'K';return Number(n).toFixed(0);}
function tBd(t){if(!t)return'';var l=t.toLowerCase();if(l.indexOf('up')>=0)return'<span class="bd up">&#x2191; '+t+'</span>';if(l.indexOf('down')>=0)return'<span class="bd dn">&#x2193; '+t+'</span>';return'<span class="bd sd">&#x2192; '+t+'</span>';}
async function doAna(){
  var sym=document.getElementById('sIn').value.trim();if(!sym)return;
  var btn=document.getElementById('ab');btn.disabled=true;btn.textContent='Analyzing...';
  busy(true,'Fetching market data...');
  try{
    var r=await fetch('/api/v1/analysis/technical',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({symbol:sym,analysis_type:aType})});
    var d=await r.json();if(!r.ok)throw new Error(d.detail||'HTTP '+r.status);
    busy(false);render(d,null);
  }catch(e){busy(false);err(e.message);}
  finally{btn.disabled=false;btn.textContent='Analyze';}
}
async function doImg(){
  var file=fi.files[0];if(!file){err('Please select a chart image first.');return;}
  var btn=document.getElementById('ub');btn.disabled=true;btn.textContent='Analyzing...';
  busy(true,'Uploading chart...');
  var form=new FormData();form.append('file',file);
  var uSym=document.getElementById('uSym').value.trim();
  if(uSym){form.append('symbol',uSym);form.append('analysis_type',aType);}
  try{
    var r=await fetch('/api/v1/analysis/chart-image',{method:'POST',body:form});
    var d=await r.json();if(!r.ok)throw new Error(d.detail||'HTTP '+r.status);
    busy(false);render(d.technical_analysis,d.vision_analysis);
  }catch(e){busy(false);err(e.message);}
  finally{btn.disabled=false;btn.textContent='Analyze Chart';}
}
function visionH(v){
  if(!v)return'';
  if(v.status==='unavailable'||v.status==='error')return'<div class="vc"><div class="vt">&#x1F916; AI Chart Analysis</div><div class="vnote">'+(v.message||'Unavailable.')+'</div></div>';
  var pt=(v.patterns||[]).map(function(p){return'<span class="vtg">'+p+'</span>';}).join('')||'None';
  var su=(v.support_zones||[]).map(function(z){return'<span class="vtg" style="color:var(--bull)">'+z+'</span>';}).join('')||'&#x2014;';
  var re=(v.resistance_zones||[]).map(function(z){return'<span class="vtg" style="color:var(--bear)">'+z+'</span>';}).join('')||'&#x2014;';
  var ob=(v.observations||[]).map(function(o){return'<div class="vo">'+o+'</div>';}).join('')||'None';
  var bc=(v.bias||'').toLowerCase().indexOf('bull')>=0?'bullish':(v.bias||'').toLowerCase().indexOf('bear')>=0?'bearish':'neutral';
  return'<div class="vc"><div class="vt">&#x1F916; AI Chart Vision'+(v.bias?' <span class="bp '+bc+'" style="font-size:12px;padding:4px 12px">'+v.bias+'</span>':'')+(v.trend?' <span class="bd in">'+v.trend+'</span>':'')+'</div><div class="vg"><div><div class="vsl">Patterns</div>'+pt+'</div><div><div class="vsl">Support Zones</div>'+su+'</div><div><div class="vsl">Resistance Zones</div>'+re+'</div><div><div class="vsl">Observations</div>'+ob+'</div></div></div>';
}
function render(d,vision){
  var el=document.getElementById('res');var h='';
  if(vision)h+=visionH(vision);
  if(!d){el.innerHTML=h;el.style.display='block';el.scrollIntoView({behavior:'smooth',block:'start'});return;}
  var md=d.market_data,ind=d.indicators,tr=d.trend,sr=d.support_resistance;
  var up=md.change_pct>=0,sym=d.symbol||'';
  var exch=sym.endsWith('.NS')?'NSE':sym.endsWith('.BO')?'BSE':'';
  var sD=sym.replace('.NS','').replace('.BO','');
  var cc=d.bias==='bullish'?'#3fb950':d.bias==='bearish'?'#f85149':'#d29922';
  var rsi=ind.rsi,rC='n',rK='#d29922';
  if(rsi!=null){if(rsi<30){rC='b';rK='#3fb950';}else if(rsi>70){rC='r';rK='#f85149';}}
  var mH=ind.macd_histogram,mB=mH!=null&&mH>0;
  var bbP='&#x2014;',bbC='n';
  if(ind.bb_upper&&ind.bb_lower){var p=md.current_price;if(p>=ind.bb_upper){bbP='Above Upper';bbC='r';}else if(p<=ind.bb_lower){bbP='Below Lower';bbC='b';}else bbP=p>(ind.bb_upper+ind.bb_lower)/2?'Upper Half':'Lower Half';}
  var vC='n',vL='&#x2014;';
  if(ind.volume_ratio!=null){if(ind.volume_ratio>=1.5){vC='b';vL=f2(ind.volume_ratio,1)+'x High';}else if(ind.volume_ratio<=0.5){vC='r';vL=f2(ind.volume_ratio,1)+'x Low';}else vL=f2(ind.volume_ratio,1)+'x Normal';}
  var smaH=[['EMA 9',ind.ema_9],['EMA 21',ind.ema_21],['SMA 20',ind.sma_20],['SMA 50',ind.sma_50],['SMA 200',ind.sma_200]].map(function(x){
    if(x[1]==null)return'<div class="srow"><div class="dot g"></div>'+x[0]+' &#x2014; N/A</div>';
    var ab=md.current_price>x[1];
    return'<div class="srow"><div class="dot '+(ab?'b':'r')+'"></div><span>'+x[0]+'</span><span class="sv">&#x20B9;'+f2(x[1])+'</span><span class="ss" style="color:'+(ab?'var(--bull)':'var(--bear)')+'">'+( ab?'&#x25B2; above':'&#x25BC; below')+'</span></div>';
  }).join('');
  var cross=tr.golden_cross?'<span class="bd up">&#x2756; Golden Cross</span>':tr.death_cross?'<span class="bd dn">&#x2756; Death Cross</span>':'';
  var brk=tr.breakout_detected?'<span class="bd '+(tr.breakout_direction==='bullish'?'up':'dn')+'">'+(tr.breakout_direction==='bullish'?'&#x2191; Breakout':'&#x2193; Breakdown')+'</span>':'';
  var pats=(tr.detected_patterns||[]).length?(tr.detected_patterns||[]).map(function(p){return'<span class="pt">'+p+'</span>';}).join(''):'<span style="color:var(--mu);font-size:13px">None</span>';
  var scens=(d.scenarios||[]).map(function(s){var l=s.label.toLowerCase(),c=l.indexOf('bull')>=0?'b':l.indexOf('bear')>=0?'r':'n';return'<div class="scc"><div class="scl '+c+'">'+s.label+'</div><div class="scd">'+s.description+'</div><div class="scp">'+(s.target_price!=null?'<div><div class="spl">Target</div><div class="spv">&#x20B9;'+f2(s.target_price)+'</div></div>':'')+(s.stop_loss!=null?'<div><div class="spl">Stop-loss</div><div class="spv">&#x20B9;'+f2(s.stop_loss)+'</div></div>':'')+'</div></div>';}).join('');
  h+='<div class="hero"><div><div class="hs">'+sD+'<span class="hex">'+exch+'</span></div><div class="hp">&#x20B9;'+f2(md.current_price)+'</div><div class="hc '+(up?'up':'dn')+'">'+(up?'&#x25B2;':'&#x25BC;')+' '+Math.abs(md.change_pct).toFixed(2)+'% over period</div><div class="hm">'+md.period+' &middot; '+md.data_points+' bars &middot; <span class="rp '+d.risk_level+'">'+d.risk_level+' risk</span></div></div><div class="hr"><div class="bp '+d.bias+'">'+d.bias+'</div><div class="cr"><canvas id="cc" width="84" height="84"></canvas><div class="cl">'+d.confidence_score.toFixed(0)+'%<small>confidence</small></div></div></div></div>';
  h+='<div class="card" style="margin-bottom:16px"><div class="ct">Last Bar</div><div class="ohlcv"><div class="oi"><div class="ol">Open</div><div class="ov">&#x20B9;'+f2(md.open)+'</div></div><div class="oi"><div class="ol">High</div><div class="ov" style="color:var(--bull)">&#x20B9;'+f2(md.high)+'</div></div><div class="oi"><div class="ol">Low</div><div class="ov" style="color:var(--bear)">&#x20B9;'+f2(md.low)+'</div></div><div class="oi"><div class="ol">Volume</div><div class="ov">'+fV(md.volume)+'</div></div></div></div>';
  h+='<div class="g2"><div class="card"><div class="ct">Technical Indicators</div><div style="margin-bottom:12px"><div class="ir" style="border:none;padding-bottom:2px"><span class="il">RSI (14)</span><span class="iv '+rC+'">'+f2(rsi,1)+'</span></div><div class="rt"><div class="rf" style="width:'+(rsi||50)+'%;background:'+rK+'"></div><div class="rth" style="left:'+(rsi||50)+'%;background:'+rK+'"></div><div class="rtk" style="left:30%;background:rgba(63,185,80,.3)"></div><div class="rtk" style="left:70%;background:rgba(248,81,73,.3)"></div></div><div class="rl"><span>Oversold 30</span><span>Overbought 70</span></div></div><div class="ir"><span class="il">MACD Histogram</span><span class="iv '+(mB?'b':'r')+'">'+(mH!=null?f2(mH,3):'&#x2014;')+' ('+(mB?'Bullish':'Bearish')+')</span></div><div class="ir"><span class="il">MACD / Signal</span><span class="iv">'+f2(ind.macd,3)+' / '+f2(ind.macd_signal,3)+'</span></div><div class="ir"><span class="il">ATR (14)</span><span class="iv">&#x20B9;'+f2(ind.atr)+'</span></div><div class="ir"><span class="il">VWAP</span><span class="iv '+(md.current_price>(ind.vwap||0)?'b':'r')+'">'+(ind.vwap?'&#x20B9;'+f2(ind.vwap):'&#x2014;')+'</span></div><div class="ir"><span class="il">Volume vs Avg</span><span class="iv '+vC+'">'+vL+'</span></div><div class="ir"><span class="il">Bollinger Position</span><span class="iv '+bbC+'">'+bbP+'</span></div><div class="ir"><span class="il">BB Upper/Lower</span><span class="iv">&#x20B9;'+f2(ind.bb_upper)+' / &#x20B9;'+f2(ind.bb_lower)+'</span></div></div><div class="card"><div class="ct">Moving Averages</div>'+smaH+'<div style="margin-top:14px"><div class="ct" style="margin-bottom:10px">Bollinger Bands</div><div class="ir"><span class="il">Upper</span><span class="iv r">&#x20B9;'+f2(ind.bb_upper)+'</span></div><div class="ir"><span class="il">Middle</span><span class="iv">&#x20B9;'+f2(ind.bb_middle)+'</span></div><div class="ir"><span class="il">Lower</span><span class="iv b">&#x20B9;'+f2(ind.bb_lower)+'</span></div><div class="ir"><span class="il">BB Width</span><span class="iv">'+(ind.bb_width!=null?f2(ind.bb_width,2)+'%':'&#x2014;')+'</span></div></div></div></div>';
  h+='<div class="g2"><div class="card"><div class="ct">Trend Analysis</div><div class="bds" style="margin-bottom:12px">'+tBd(tr.primary_trend)+tBd(tr.short_term_trend)+'<span class="bd in">'+tr.trend_strength+' strength</span>'+cross+brk+'</div><div class="ct" style="margin-bottom:8px">Patterns</div><div style="display:flex;flex-wrap:wrap;gap:7px">'+pats+'</div></div><div class="card"><div class="ct">Support &amp; Resistance</div><div class="srr"><div class="srs"><div class="srsl">Support</div>'+((sr.support_levels||[]).map(function(l){return'<div class="srl s">&#x20B9;'+f2(l)+'</div>';}).join('')||'<div style="color:var(--mu);font-size:13px">None</div>')+'</div><div class="src"><div style="font-size:11px;color:var(--mu)">Current</div><div style="font-size:15px;font-weight:800;color:var(--ac)">&#x20B9;'+f2(md.current_price)+'</div></div><div class="srs" style="text-align:right"><div class="srsl">Resistance</div>'+((sr.resistance_levels||[]).map(function(l){return'<div class="srl rs">&#x20B9;'+f2(l)+'</div>';}).join('')||'<div style="color:var(--mu);font-size:13px">None</div>')+'</div></div><div class="ir"><span class="il">Key Support</span><span class="iv b">'+(sr.key_support?'&#x20B9;'+f2(sr.key_support):'&#x2014;')+'</span></div><div class="ir"><span class="il">Key Resistance</span><span class="iv r">'+(sr.key_resistance?'&#x20B9;'+f2(sr.key_resistance):'&#x2014;')+'</span></div></div></div>';
  h+='<div class="g2"><div class="card"><div class="ct">Scenarios</div>'+(scens||'<p style="color:var(--mu);font-size:13px">None.</p>')+'</div><div class="card"><div class="ct">Reasons</div><ul class="rli">'+((d.reasons||[]).map(function(r){return'<li>'+r+'</li>';})).join('')+'</ul>'+((d.warnings||[]).length?'<div style="margin-top:12px"><div class="ct">Warnings</div><ul class="rli wli">'+d.warnings.map(function(w){return'<li>'+w+'</li>';}).join('')+'</ul></div>':'')+'</div></div>';
  h+='<div class="disc">'+d.disclaimer+'</div>';
  el.innerHTML=h;el.style.display='block';el.scrollIntoView({behavior:'smooth',block:'start'});
  if(cChart)cChart.destroy();
  var cv=document.getElementById('cc');
  if(cv){cChart=new Chart(cv.getContext('2d'),{type:'doughnut',data:{datasets:[{data:[d.confidence_score,100-d.confidence_score],backgroundColor:[cc,'#21262d'],borderWidth:0,borderRadius:4}]},options:{cutout:'72%',responsive:false,plugins:{tooltip:{enabled:false},legend:{display:false}},animation:{duration:600}}});}
}
</script>
</body>
</html>"""

out = pathlib.Path(__file__).parent / "static" / "index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(HTML, encoding="utf-8")
print(f"Written {out.stat().st_size} bytes to {out}")
