#!/usr/bin/env python3
# The support page's item guide as one picker (MELO 2026-11-30): four drop-downs, the thing and up to three forging
# minerals (any of the fifteen, the same one again too; MELO 2026-11-30), worked out as the furnace does, ranges with a die, and under them its picture, recoloured as the game recolours a forged piece, with its name and what it does.
# A mineral chosen first is forged with the others put in, ore with ore, as the furnace does (MELO 2026-11-30).
# Only the metal is recoloured, as in the game (greys and silvers; wood, gold and gems stay). Things that can't be forged, or take only their own mineral, lock the colour menus and say why.
# usage: python3 tools/mkdex.py   (reads /tmp/cr/dexdata.json, dumped from the game; rewrites deploy/support.html in place)
import json, re, sys
F = 'deploy/support.html'
D = json.load(open(sys.argv[1] if len(sys.argv) > 1 else '/tmp/cr/dexdata.json'))
s = open(F, encoding='utf-8').read()

L = {
  'hant': dict(h2='圖鑑', item='物品', c=['鍛造礦物一', '鍛造礦物二', '鍛造礦物三'], none='無', g=['武器', '飾品', '礦石'],
    mats={'ruby': '紅寶石', 'topaz': '黃寶石', 'sapph': '藍寶石', 'diam': '紫水晶', 'stone': '青石'},
    q=['基礎裝備'], acconly='{n}只認自己的礦石：{m}。', flower='鮮花不能鍛造。',
    mat='礦石是鍛造的材料，本身不能鍛造。', pick='放入礦石，看看會鍛造出什麼。', dice='🎲 是鍛造時擲出的範圍：成品落在其中任意一點。', sure='沒有骰子：結果是確定的。',
    dmg='攻擊傷害{v}', spd='攻速{v}', sep='', end='。', role='{r}{n}', sp='',
    up='🎲{p}%煉成{a}，{q}%得到{b}。', sure100='一定煉成{a}。', top='已經是最大的，煉出來仍是{a}。', mix='🎲五種礦石隨機一種，各20%：{list}。',
    mixname=['隨機一種礦石碎', '隨機一種礦石塊', '隨機一種大礦石'], lsep='、', mdone='放進去的礦石會合成一塊。', mhint='至少再放一塊礦石：同色有機會升一級，混色隨機變成一種。'),
  'hans': dict(h2='图鉴', item='物品', c=['锻造矿物一', '锻造矿物二', '锻造矿物三'], none='无', g=['武器', '饰品', '矿石'],
    mats={'ruby': '红宝石', 'topaz': '黄宝石', 'sapph': '蓝宝石', 'diam': '紫水晶', 'stone': '青石'},
    q=['基础装备'], acconly='{n}只认自己的矿石：{m}。', flower='鲜花不能锻造。',
    mat='矿石是锻造的材料，本身不能锻造。', pick='放入矿石，看看会锻造出什么。', dice='🎲 是锻造时掷出的范围：成品落在其中任意一点。', sure='没有骰子：结果是确定的。',
    dmg='攻击伤害{v}', spd='攻速{v}', sep='', end='。', role='{r}{n}', sp='',
    up='🎲{p}%炼成{a}，{q}%得到{b}。', sure100='一定炼成{a}。', top='已经是最大的，炼出来仍是{a}。', mix='🎲五种矿石随机一种，各20%：{list}。',
    mixname=['随机一种矿石碎', '随机一种矿石块', '随机一种大矿石'], lsep='、', mdone='放进去的矿石会合成一块。', mhint='至少再放一块矿石：同色有机会升一级，混色随机变成一种。'),
  'en': dict(h2='Item guide', item='Item', c=['Forge mineral 1', 'Forge mineral 2', 'Forge mineral 3'], none='None', g=['Weapons', 'Charms', 'Minerals'],
    mats={'ruby': 'Ruby', 'topaz': 'Topaz', 'sapph': 'Sapphire', 'diam': 'Amethyst', 'stone': 'Bluestone'},
    q=['Plain gear'], acconly='The {n} takes only its own mineral: {m}.', flower='A flower can’t be forged.',
    mat='Minerals are what you forge with; they can’t be forged themselves.', pick='Put minerals in to see what comes out.', dice='🎲 marks a roll: the forged piece lands anywhere in that range.', sure='No dice: this comes out the same every time.',
    dmg='attack damage {v}', spd='attack speed {v}', sep=' ', end='.', role="{r}'s {n}", sp=' ',
    up='🎲{p}% to make {a}, {q}% {b}.', sure100='Always makes {a}.', top='Already the largest: it comes out {a} again.', mix='🎲 One of the five at random, 20% each: {list}.',
    mixname=['A random shard', 'A random block', 'A random large stone'], lsep=', ', mdone='All the minerals put in become one.', mhint='Put at least one more mineral in: one colour may go up a grade, mixed colours turn into one at random.'),
}
MATS = ['ruby', 'topaz', 'sapph', 'diam', 'stone']
# the words of the minerals' powers, coloured in a description as in the game (MELO 2026-11-30): names no longer coloured
WORDS = {
  'hans': {'ruby': '火花 烈焰 点燃', 'topaz': '雷霆 雷劈 眩晕', 'sapph': '霜环 寒冰 冰冻', 'diam': '迅捷 疾风 移动速度 速度', 'stone': '强力 守护 格挡'},
  'hant': {'ruby': '火花 烈焰 點燃', 'topaz': '雷霆 雷劈 眩暈', 'sapph': '霜環 寒冰 冰凍', 'diam': '迅捷 疾風 移動速度 速度', 'stone': '強力 守護 格擋'},
  'en': {'ruby': 'Sparking|sparks|Blazing|alight', 'topaz': 'Thundering|lightning|Dazing|daze', 'sapph': 'Frosty|frost ring|Icy|freeze', 'diam': 'Swift-striking|faster|(?<![Aa]ttack )[Ss]peed', 'stone': 'Mighty|Guarding|block'},
}

def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def widget(l):
  T = L[l]; it = D['items'][l]; kinds = D['kind']
  groups = [[i for i in D['ids'] if kinds[i] == 'weapon'], [i for i in D['ids'] if kinds[i] == 'acc'], [i for i in D['ids'] if kinds[i] == 'mat']]
  opts = ''.join(f'<optgroup label="{esc(T["g"][k])}">' + ''.join(f'<option value="{i}">{esc(it[i][0])}</option>' for i in g) + '</optgroup>' for k, g in enumerate(groups))
  sels = f'<label><span>{esc(T["item"])}</span><select class="dx-i">{opts}</select></label>' + ''.join(f'<label><span>{esc(c)}</span><select class="dx-c" data-k="{k}"></select></label>' for k, c in enumerate(T['c']))
  return (f'<!--dex--><div class="dex" data-l="{l}"><div class="dx-sel">{sels}</div>'
          f'<div class="dx-out"><canvas width="192" height="192"></canvas><div class="dx-txt"><div class="dx-name"></div><div class="dx-q"></div><div class="dx-desc"></div><div class="dx-hint"></div></div></div></div><!--/dex-->\n')

for l in L:
  i = s.find(f'<div class="{l}">'); assert i >= 0
  a = s.find(f'<h2>{L[l]["h2"]}</h2>', i); b = s.find('<h2>', a + 4); assert a > 0 and b > a, l      # the whole guide, the forging examples too (MELO 2026-11-30: examples dropped)
  head = a + len(f'<h2>{L[l]["h2"]}</h2>')
  s = s[:head] + '\n' + widget(l) + s[b:]

data = {'kind': D['kind'], 'acc': D['acc'], 'mats': MATS, 'items': D['items'], 'F': D['F'], 'L': {l: {k: v for k, v in L[l].items() if k not in ('h2', 'item', 'c', 'g')} for l in L},
        'words': WORDS, 'tint': {'ruby': [236, 40, 72], 'topaz': [255, 196, 40], 'sapph': [48, 110, 255], 'diam': [150, 70, 230], 'stone': [36, 172, 182]}}
CSS = '''<style id="dexcss">
.dex{margin:12px 0 6px;background:rgba(255,255,255,.06);border-radius:16px;padding:14px}
.dx-sel{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.dx-sel label{display:flex;flex-direction:column;gap:4px;font-size:12px;opacity:.85;transition:opacity .25s}
.dx-sel label.off{opacity:.35}
.dx-sel select{appearance:none;-webkit-appearance:none;font:inherit;font-size:15px;color:#f4ecdc;background:rgba(20,18,50,.7) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6'%3E%3Cpath d='M0 0l5 6 5-6z' fill='%23ffe6aa'/%3E%3C/svg%3E") no-repeat right 10px center;border:1px solid rgba(255,255,255,.22);border-radius:10px;padding:9px 28px 9px 10px}
.dx-sel select:disabled{cursor:not-allowed}
.dx-out{display:flex;gap:14px;align-items:center;margin-top:14px}
.dx-out canvas{width:96px;height:96px;flex:none;background:radial-gradient(circle,rgba(255,255,255,.1),transparent 70%);border-radius:18px;transition:transform .25s}
.dx-out canvas.pop{transform:scale(1.12)}
.dx-name{font-size:18px;font-weight:400}
.dx-q{font-size:12px;opacity:.8;margin:2px 0 6px}
.dx-desc{font-size:14px;opacity:.9}
.dx-hint{font-size:13px;color:#ffe6aa;opacity:.85;margin-top:6px;min-height:1em}
</style>'''
JS = '<script id="dexjs">\n(function(){var D=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ''';
function rgb(c){return 'rgb('+c.join(',')+')'}
function lite(c){return rgb(c.map(function(v){return Math.round(v*.55+255*.45)}))}
function words(el,t,l){var force=[],o='';for(var i0=0;i0<t.length;i0++){if(t[i0]!=='\u000e'){o+=t[i0];continue}var mk=t[i0+1]==='s'?'stone':'diam',j0=t.indexOf('\u000f',i0),seg=Array.from(t.slice(i0+2,j0));seg.forEach(function(ch){for(var q=0;q<ch.length;q++)force[o.length+q]=mk;o+=ch});i0=j0}t=o;var W=D.words[l],ws=[];for(var m in W)W[m].split(l==='en'?'|':' ').forEach(function(w){ws.push([w,m])});ws.sort(function(a,b){return b[0].length-a[0].length});
  var re=new RegExp(ws.map(function(w){return w[0]}).join('|'),'g'),h,out=new Array(t.length).fill(null);
  while((h=re.exec(t))){var w=ws.filter(function(e){return new RegExp('^(?:'+e[0]+')$').test(h[0])})[0];if(w)out.fill(w[1],h.index,h.index+h[0].length)}
  var cr=/(?:[^；;。，,.]|\.(?=\d))+/g,c;while((c=cr.exec(t))){var s0=c.index,col=out.slice(s0,s0+c[0].length).filter(Boolean)[0];if(!col)continue;var nr=/\+?🎲?\d+(?:\.\d+)?(?:~\d+(?:\.\d+)?)?%?/gu,n;while((n=nr.exec(c[0])))out.fill(col,s0+n.index,s0+n.index+n[0].length)}
  force.forEach(function(c,i){if(c)out[i]=c});el.textContent='';for(var i=0;i<t.length;){var j=i+1;while(j<t.length&&out[j]===out[i])j++;var part=t.slice(i,j);if(out[i]){var sp=document.createElement('span');sp.textContent=part;sp.style.color=lite(D.tint[out[i]]);el.appendChild(sp)}else el.appendChild(document.createTextNode(part));i=j}}
var IMG={};
function icon(id,cb){if(IMG[id])return cb(IMG[id]);var e=document.createElement('i');e.className='i-'+id;e.style.display='none';document.body.appendChild(e);var u=getComputedStyle(e).backgroundImage;e.remove();var m=/url\\(["']?(.*?)["']?\\)/.exec(u);if(!m)return;var im=new Image();im.onload=function(){IMG[id]=im;cb(im)};im.src=m[1]}
var TIPS={swift:function(u,v){return u>.72},guard:function(u,v){return u+1-v>1.68}};
function paint(cv,id,cols){var all=D.kind[id]==='acc';icon(id,function(im){var x=cv.getContext('2d'),W=cv.width;x.clearRect(0,0,W,W);var p=W*.1,S=W-2*p;
  if(!cols.length){x.drawImage(im,p,p,S,S);return}
  var a=document.createElement('canvas');a.width=a.height=W;var ac=a.getContext('2d');ac.drawImage(im,p,p,S,S);
  var mk=document.createElement('canvas');mk.width=mk.height=W;var mc=mk.getContext('2d'),dd=ac.getImageData(0,0,W,W),pp=dd.data,bb=[1e9,1e9,-1,-1];var tip=TIPS[id],ab=[1e9,1e9,-1,-1];if(tip)for(var j=3;j<pp.length;j+=4)if(pp[j]>8){var jx=((j-3)/4)%W,jy=((j-3)/4/W)|0;ab=[Math.min(ab[0],jx),Math.min(ab[1],jy),Math.max(ab[2],jx),Math.max(ab[3],jy)]}for(var i=0;i<pp.length;i+=4){var hi=Math.max(pp[i],pp[i+1],pp[i+2]),lo=Math.min(pp[i],pp[i+1],pp[i+2]),sa=hi?(hi-lo)/hi:1;if(!all)pp[i+3]*=Math.max(0,Math.min(1,(.4-sa)/.15));if(tip&&!tip(((i/4)%W-ab[0])/(ab[2]-ab[0]||1),(((i/4/W)|0)-ab[1])/(ab[3]-ab[1]||1)))pp[i+3]=0;if(pp[i+3]>128){var qx=(i/4)%W,qy=(i/4/W)|0;bb=[Math.min(bb[0],qx),Math.min(bb[1],qy),Math.max(bb[2],qx),Math.max(bb[3],qy)]}}mc.putImageData(dd,0,0);if(bb[2]<bb[0])bb=[0,0,W,W];var b=document.createElement('canvas');b.width=b.height=W;var bc=b.getContext('2d');bc.drawImage(a,0,0);bc.globalCompositeOperation=id==='swift'||id==='guard'?'multiply':'color';
  var g=bc.createLinearGradient(bb[0],bb[1],bb[2],bb[3]);cols.forEach(function(c,i){g.addColorStop(i/cols.length,rgb(c));g.addColorStop((i+1)/cols.length,rgb(c))});
  bc.fillStyle=g;bc.fillRect(0,0,W,W);var wh=function(c){return c.join()==='255,255,255'};if(cols.some(wh)){bc.globalCompositeOperation='screen';var w=bc.createLinearGradient(bb[0],bb[1],bb[2],bb[3]);cols.forEach(function(c,i){var s='rgba(255,255,255,'+(wh(c)?.6:0)+')';w.addColorStop(i/cols.length,s);w.addColorStop((i+1)/cols.length,s)});bc.fillStyle=w;bc.fillRect(0,0,W,W)}bc.globalCompositeOperation='destination-in';bc.drawImage(mk,0,0);x.drawImage(a,0,0);x.drawImage(b,0,0)})}
function grade(m){var t=/([12])$/.exec(m);return [m.replace(/[12]$/,''),t?+t[1]:0]}
function forge(id,ms,l){var F=D.F,T=D.L[l],k=D.kind[id],acc=k==='acc'&&D.acc[id],A={},H={},kinds=[],mins=[];
  ms.forEach(function(m){var g=grade(m),mb=g[0];if(acc&&mb!==acc)return;var x=acc?F.AMATFX[mb]:F.MATFX[mb];if(!(x in A)){A[x]=0;kinds.push(x);mins.push(mb)}A[x]+=F.TIERV[x][g[1]];H[x]=Math.max(H[x]==null?-1:H[x],g[1])});
  if(!kinds.length)return null;
  kinds=kinds.map(function(x,i){return [x,i]}).sort(function(a,b){return A[b[0]]/F.TIERV[b[0]][1]-A[a[0]]/F.TIERV[a[0]][1]||a[1]-b[1]}).map(function(e){return e[0]});
  function pP(x,u){return Math.round(100*(1-Math.pow(1-F.PROCQ[x],u)))}function orP(a,b){return Math.round(100*(1-(1-a/100)*(1-b/100)))}
  function rng(x){if(F.PROCQ[x])return [pP(x,A[x]*.5),pP(x,A[x])];var cap=F.CHANCE.indexOf(x)>=0?100:x==='might'?9999:999,lo=Math.max(1,Math.round(A[x]*.5)),hi=Math.max(1,Math.round(A[x]));if(F.AFX[x]<=1)return [Math.min(3,lo),Math.min(3,hi)];return [Math.min(cap,lo),Math.min(cap,hi)]}
  function show(r){return r[0]===r[1]?''+r[0]:'🎲'+r[0]+'~'+r[1]}
  var X=F.afx[l],base=D.items[l][id][0],name,parts=[],dice=false;
  function put(x,r,d){if(r[0]!==r[1])dice=true;if(d&&d[0]!==d[1])dice=true;parts.push(X[x][1].replace('{v}',show(r)).replace('{d}',show(d||[10,10])).replace(/undefined|NaN/,F.MAG[x]&&H[x]!=null?''+F.MAG[x][H[x]]:''))}
  if(acc){var B=F.BASEFX[id]||{},keys=Object.keys(B);kinds.forEach(function(x){if(keys.indexOf(x)<0)keys.push(x)});
    var sd=('sparkd' in A)?rng('sparkd'):[0,0];keys.forEach(function(x){if(x==='sparkd'&&'spark' in B)return;var r=x in A?rng(x):[0,0],b=B[x]||0,cap=F.CHANCE.indexOf(x)>=0?100:999;put(x,F.PROCQ[x]?[orP(b,r[0]),orP(b,r[1])]:[Math.min(cap,b+r[0]),Math.min(cap,b+r[1])],[30,30])});name=base}
  else{var mt=('might' in A)?rng('might'):[0,0],c=F.cut[id]||1,d=[Math.max(1,Math.round(c*(1+mt[0]/100))),Math.max(1,Math.round(c*(1+mt[1]/100)))];if(d[0]!==d[1])dice=true;parts.push(T.dmg.replace('{v}',mt[1]>0?'\u000es'+show(d)+'\u000f':show(d)));
    var hs=('haste' in A)?rng('haste'):[0,0],b0=10*F.KNIFECD/(F.cd[id]||F.KNIFECD),sp=[Math.round(b0*(1+hs[0]/100)),Math.round(b0*(1+hs[1]/100))];if(sp[0]!==sp[1])dice=true;parts.push(T.spd.replace('{v}',(hs[1]>0?'\u000ed'+show(sp)+'\u000f':show(sp))+(F.twin[id]?'×2':'')));
    kinds.forEach(function(x){if(x!=='might'&&x!=='haste')put(x,rng(x))});
    var role=kinds.length>=3&&F.ROLE3[mins.slice(0,3).sort().join()];
    name=role?T.role.replace('{r}',role[l==='hans'?0:l==='hant'?1:2]).replace('{n}',base):kinds.map(function(x){return X[x][0]}).filter(function(w){return base.indexOf(w)<0}).map(function(w){return w+T.sp}).join('')+base}
  return {name:name,desc:parts.map(function(p){return (l==='en'?p.charAt(0).toUpperCase()+p.slice(1):p)+T.end}).join(T.sep),n:kinds.length,mins:mins,dice:dice}}
function pct(x){return ''+Math.round(x*1000)/10}
function alch(id,ms,l){var T=D.L[l],it=D.items[l],all=[id].concat(ms),G=all.map(grade),kinds={};G.forEach(function(g){kinds[g[0]]=1});
  if(!ms.length)return null;
  function nm(b,t){return it[b+(t?t:'')][0]}
  var lo=Math.min.apply(null,G.map(function(g){return g[1]})),hi=Math.max.apply(null,G.map(function(g){return g[1]}));
  if(Object.keys(kinds).length>1)return {name:T.mixname[lo],desc:T.mix.replace('{list}',D.mats.map(function(m){return nm(m,lo)}).join(T.lsep)),icon:id,mins:[]};
  var mb=G[0][0];
  if(hi>=2)return {name:nm(mb,2),desc:T.top.replace('{a}',nm(mb,2)),icon:mb+'2',mins:[]};
  var p=G.reduce(function(n,g){return n+(g[1]===hi?.25:.025*Math.pow(.1,hi-1-g[1]))},0);
  var a=nm(mb,hi+1),b=nm(mb,hi);
  if(p>=1)return {name:a,desc:T.sure100.replace('{a}',a),icon:mb+(hi+1),mins:[]};
  return {name:a,desc:T.up.replace('{p}',pct(p)).replace('{q}',pct(1-p)).replace('{a}',a).replace('{b}',b),icon:mb+(hi+1),mins:[]}}
function setup(box){var l=box.getAttribute('data-l'),T=D.L[l],it=D.items[l],si=box.querySelector('.dx-i'),cs=[].slice.call(box.querySelectorAll('.dx-c')),cv=box.querySelector('canvas'),
  nm=box.querySelector('.dx-name'),q=box.querySelector('.dx-q'),ds=box.querySelector('.dx-desc'),hn=box.querySelector('.dx-hint');
  function fill(sel,mbs,val,on){sel.innerHTML='';var o=document.createElement('option');o.value='';o.textContent=on?T.none:'—';sel.appendChild(o);
    mbs.forEach(function(mb){var g=document.createElement('optgroup');g.label=T.mats[mb];['',1,2].forEach(function(t){var e=document.createElement('option');e.value=mb+t;e.textContent=it[mb+t][0];g.appendChild(e)});sel.appendChild(g)});
    sel.value=val&&mbs.indexOf(grade(val)[0])>=0?val:'';sel.disabled=!on;sel.parentNode.classList.toggle('off',!on)}
  function update(from){var id=si.value,k=D.kind[id],picked=from==='item'?['','','']:cs.map(function(c){return c.value}),hint='',r=null;
    var mbs=k==='weapon'||k==='mat'?D.mats:k==='acc'&&D.acc[id]?[D.acc[id]]:[];
    if(mbs.length){var prev=true;cs.forEach(function(c,i){fill(c,mbs,prev?picked[i]:'',prev);prev=prev&&!!c.value})}
    else cs.forEach(function(c){fill(c,[],'',false)});
    var ms=cs.map(function(c){return c.value}).filter(Boolean);
    if(mbs.length)r=k==='mat'?alch(id,ms,l):forge(id,ms,l);
    if(r&&k==='mat'){nm.textContent=r.name;words(ds,r.desc,l);q.textContent='';hint=T.mdone}
    else if(r){nm.textContent=r.name;words(ds,r.desc,l);q.textContent='';hint=r.dice?T.dice:T.sure}
    else{nm.textContent=it[id][0];words(ds,it[id][1],l);q.textContent=k==='mat'?'':T.q[0];hint=k==='mat'?T.mhint:!mbs.length?T.flower:k==='acc'?T.acconly.replace('{n}',it[id][0]).replace('{m}',T.mats[D.acc[id]]):T.pick}
    hn.textContent=hint;paint(cv,r&&r.icon||id,(r?r.mins:[]).map(function(m){return D.tint[m]}));cv.classList.add('pop');setTimeout(function(){cv.classList.remove('pop')},180)}
  si.addEventListener('change',function(){update('item')});cs.forEach(function(c){c.addEventListener('change',function(){update('c')})});si.value='sword';update('item')}
document.addEventListener('DOMContentLoaded',function(){[].forEach.call(document.querySelectorAll('.dex'),setup)})})();
</script>'''
s = re.sub(r'\s*<style id="dexcss">.*?</style>', '', s, flags=re.S)
s = re.sub(r'\s*<script id="dexjs">.*?</script>', '', s, flags=re.S)
s = s.replace('</body>', CSS + JS + '\n</body>', 1)
open(F, 'w', encoding='utf-8').write(s)
print('ok', len(s))
