#!/usr/bin/env python3
# The support page's item guide as one picker (MELO 2026-11-30): four drop-downs, the thing and up to three forging
# colours, and under them its picture, recoloured as the game recolours a forged piece, with its name and what it does.
# Things that can't be forged, or take only their own mineral, lock the colour menus and say why.
# usage: python3 tools/mkdex.py   (reads /tmp/cr/dexdata.json, dumped from the game; rewrites deploy/support.html in place)
import json, re, sys
F = 'deploy/support.html'
D = json.load(open(sys.argv[1] if len(sys.argv) > 1 else '/tmp/cr/dexdata.json'))
s = open(F, encoding='utf-8').read()

L = {
  'hant': dict(h2='圖鑑', ex='鍛造範例', item='物品', c=['鍛造色一', '鍛造色二', '鍛造色三'], none='無', g=['武器', '飾品', '礦石'],
    mats={'ruby': '紅寶石', 'topaz': '黃寶石', 'sapph': '藍寶石', 'diam': '鑽石', 'stone': '鐵石'},
    fx={'ruby': '彈刀時有機率點燃敵人。', 'topaz': '彈刀時有機率雷劈。', 'sapph': '彈刀時有機率冰凍敵人。', 'diam': '攻速增加。', 'stone': '傷害增加。'},
    q=['白色', '藍色', '金色', '綠色'], accfx='本身的效果加強。', acconly='只認自己的礦石：{m}。', flower='鮮花放進熔爐會被燒掉，不能鍛造。',
    mat='礦石是鍛造的材料，本身不能鍛造。', pick='選一種顏色的礦石。', more='還可以再加一種顏色。', full='三種顏色已滿。', same='每種顏色只算一次。'),
  'hans': dict(h2='图鉴', ex='锻造范例', item='物品', c=['锻造色一', '锻造色二', '锻造色三'], none='无', g=['武器', '饰品', '矿石'],
    mats={'ruby': '红宝石', 'topaz': '黄宝石', 'sapph': '蓝宝石', 'diam': '钻石', 'stone': '铁石'},
    fx={'ruby': '弹刀时有概率点燃敌人。', 'topaz': '弹刀时有概率雷劈。', 'sapph': '弹刀时有概率冰冻敌人。', 'diam': '攻速增加。', 'stone': '伤害增加。'},
    q=['白色', '蓝色', '金色', '绿色'], accfx='本身的效果加强。', acconly='只认自己的矿石：{m}。', flower='鲜花放进熔炉会被烧掉，不能锻造。',
    mat='矿石是锻造的材料，本身不能锻造。', pick='选一种颜色的矿石。', more='还可以再加一种颜色。', full='三种颜色已满。', same='每种颜色只算一次。'),
  'en': dict(h2='Item guide', ex='Forging examples', item='Item', c=['Forge colour 1', 'Forge colour 2', 'Forge colour 3'], none='None', g=['Weapons', 'Charms', 'Minerals'],
    mats={'ruby': 'Ruby', 'topaz': 'Topaz', 'sapph': 'Sapphire', 'diam': 'Diamond', 'stone': 'Ironstone'},
    fx={'ruby': 'a chance to set the foe alight when you parry.', 'topaz': 'a chance to call lightning when you parry.', 'sapph': 'a chance to freeze the foe when you parry.', 'diam': 'faster attacks.', 'stone': 'more damage.'},
    q=['White', 'Blue', 'Gold', 'Green'], accfx='its own power grows.', acconly='takes only its own mineral: {m}.', flower='A flower in the furnace just burns: it can’t be forged.',
    mat='Minerals are what you forge with; they can’t be forged themselves.', pick='Pick a mineral colour.', more='One more colour can go in.', full='Three colours: that’s the most.', same='Each colour counts once.'),
}
MATS = ['ruby', 'topaz', 'sapph', 'diam', 'stone']

def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def widget(l):
  T = L[l]; it = D['items'][l]; kinds = D['kind']
  groups = [[i for i in D['ids'] if kinds[i] == 'weapon'], [i for i in D['ids'] if kinds[i] == 'acc'], [i for i in D['ids'] if kinds[i] == 'mat']]
  opts = ''.join(f'<optgroup label="{esc(T["g"][k])}">' + ''.join(f'<option value="{i}">{esc(it[i][0])}</option>' for i in g) + '</optgroup>' for k, g in enumerate(groups))
  sels = f'<label><span>{esc(T["item"])}</span><select class="dx-i">{opts}</select></label>' + ''.join(f'<label><span>{esc(c)}</span><select class="dx-c" data-k="{k}"></select></label>' for k, c in enumerate(T['c']))
  return (f'<!--dex--><div class="dex" data-l="{l}"><div class="dx-sel">{sels}</div>'
          f'<div class="dx-out"><canvas width="192" height="192"></canvas><div class="dx-txt"><div class="dx-name"></div><div class="dx-q"></div><div class="dx-desc"></div><ul class="dx-fx"></ul><div class="dx-hint"></div></div></div></div><!--/dex-->\n')

for l in L:
  i = s.find(f'<div class="{l}">'); assert i >= 0
  a = s.find(f'<h2>{L[l]["h2"]}</h2>', i); b = s.find('<h2>', a + 4); assert a > 0 and b > a, l      # the whole guide, the forging examples too (MELO 2026-11-30: examples dropped)
  head = a + len(f'<h2>{L[l]["h2"]}</h2>')
  s = s[:head] + '\n' + widget(l) + s[b:]

data = {'kind': D['kind'], 'acc': D['acc'], 'mats': MATS, 'items': D['items'], 'L': {l: {k: v for k, v in L[l].items() if k not in ('h2', 'ex', 'item', 'c', 'g')} for l in L},
        'tint': {'ruby': [236, 40, 72], 'topaz': [255, 196, 40], 'sapph': [48, 110, 255], 'diam': [150, 225, 255], 'stone': [120, 112, 104]}}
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
.dx-fx{margin:6px 0 0;padding-left:18px;font-size:14px}
.dx-fx li{margin:2px 0}
.dx-hint{font-size:13px;color:#ffe6aa;opacity:.85;margin-top:6px;min-height:1em}
.dx-w{color:#f4ecdc}.dx-b{color:#8cb8ff}.dx-gd{color:#ffd36a}.dx-gr{color:#8ee6a0}
</style>'''
JS = '<script id="dexjs">\n(function(){var D=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ''';
function rgb(c){return 'rgb('+c.join(',')+')'}
var IMG={};
function icon(id,cb){if(IMG[id])return cb(IMG[id]);var e=document.createElement('i');e.className='i-'+id;e.style.display='none';document.body.appendChild(e);var u=getComputedStyle(e).backgroundImage;e.remove();var m=/url\\(["']?(.*?)["']?\\)/.exec(u);if(!m)return;var im=new Image();im.onload=function(){IMG[id]=im;cb(im)};im.src=m[1]}
function paint(cv,id,cols){icon(id,function(im){var x=cv.getContext('2d'),W=cv.width;x.clearRect(0,0,W,W);var p=W*.1,S=W-2*p;
  if(!cols.length){x.drawImage(im,p,p,S,S);return}
  var a=document.createElement('canvas');a.width=a.height=W;var ac=a.getContext('2d');ac.drawImage(im,p,p,S,S);
  var b=document.createElement('canvas');b.width=b.height=W;var bc=b.getContext('2d');bc.drawImage(a,0,0);bc.globalCompositeOperation='color';
  var g=bc.createLinearGradient(W*.2,W*.2,W*.8,W*.8);cols.forEach(function(c,i){g.addColorStop(i/cols.length,rgb(c));g.addColorStop((i+1)/cols.length,rgb(c))});
  bc.fillStyle=g;bc.fillRect(0,0,W,W);bc.globalCompositeOperation='destination-in';bc.drawImage(a,0,0);x.drawImage(b,0,0)})}
function setup(box){var l=box.getAttribute('data-l'),T=D.L[l],it=D.items[l],si=box.querySelector('.dx-i'),cs=[].slice.call(box.querySelectorAll('.dx-c')),cv=box.querySelector('canvas'),
  nm=box.querySelector('.dx-name'),q=box.querySelector('.dx-q'),ds=box.querySelector('.dx-desc'),fx=box.querySelector('.dx-fx'),hn=box.querySelector('.dx-hint');
  function fill(sel,list,val,on){sel.innerHTML='';[''].concat(list).forEach(function(m){var o=document.createElement('option');o.value=m;o.textContent=m?T.mats[m]:(on?T.none:'—');sel.appendChild(o)});sel.value=list.indexOf(val)>=0?val:'';sel.disabled=!on;sel.parentNode.classList.toggle('off',!on)}
  function update(from){var id=si.value,k=D.kind[id],picked=cs.map(function(c){return c.value});
    if(from==='item')picked=['','',''];
    var hint='';
    if(k==='weapon'){var used=[];cs.forEach(function(c,i){var on=i===0||!!used[i-1];var list=D.mats.filter(function(m){return used.indexOf(m)<0});var v=on&&list.indexOf(picked[i])>=0?picked[i]:'';fill(c,list,v,on);used.push(v)});
      var n=cs.filter(function(c){return c.value}).length;hint=n===0?T.pick:n<3?T.more:T.full}
    else if(k==='acc'&&D.acc[id]){var m=D.acc[id];fill(cs[0],[m],picked[0]===m?m:'',true);fill(cs[1],[],'',false);fill(cs[2],[],'',false);hint=it[id][0]+(l==='en'?' ':'')+T.acconly.replace('{m}',T.mats[m])}
    else{cs.forEach(function(c){fill(c,[],'',false)});hint=k==='mat'?T.mat:T.flower}
    var cols=cs.map(function(c){return c.value}).filter(Boolean),qq=k==='acc'?(cols.length?1:0):cols.length;
    nm.textContent=it[id][0];nm.className='dx-name '+['dx-w','dx-b','dx-gd','dx-gr'][qq];q.textContent=k==='mat'?'':T.q[qq];ds.textContent=it[id][1];
    fx.innerHTML='';cols.forEach(function(m){var li=document.createElement('li');li.textContent=k==='acc'?T.mats[m]+(l==='en'?': ':'：')+T.accfx:T.mats[m]+(l==='en'?': ':'：')+T.fx[m];li.style.color=rgb(D.tint[m].map(function(v){return Math.round(v*.55+255*.45)}));fx.appendChild(li)});
    hn.textContent=hint;paint(cv,id,cols.map(function(m){return D.tint[m]}));cv.classList.add('pop');setTimeout(function(){cv.classList.remove('pop')},180)}
  si.addEventListener('change',function(){update('item')});cs.forEach(function(c){c.addEventListener('change',function(){update('c')})});si.value='sword';update('item')}
document.addEventListener('DOMContentLoaded',function(){[].forEach.call(document.querySelectorAll('.dex'),setup)})})();
</script>'''
s = re.sub(r'\s*<style id="dexcss">.*?</style>', '', s, flags=re.S)
s = re.sub(r'\s*<script id="dexjs">.*?</script>', '', s, flags=re.S)
s = s.replace('</body>', CSS + JS + '\n</body>', 1)
open(F, 'w', encoding='utf-8').write(s)
print('ok', len(s))
