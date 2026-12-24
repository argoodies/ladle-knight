#!/usr/bin/env python3
"""Game Center achievements for 拉面怪奇物语 (app 6782641107), in three languages, with their images from assets/sc_achievements/<name>.png
(rendered by the game's own drawing code). Safe to run again: existing achievements are kept, images are replaced.
usage: tools/sc_gc.py [name ...]  (only those, e.g. thicket_story)"""
import sys, os, json, urllib.request
sys.path.insert(0, '/root'); from asc_api import req
APP = '6782641107'; DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'sc_achievements')
L = ['zh-Hant', 'zh-Hans', 'en-US']
# vendor id 'sc.<name>' (the game reports it with scAch('<name>') in index.html), points, names (hant, hans, en), how (hant, hans, en)
A = [('own_ramen', 20, ('給自己做拉麵', '给自己做拉面', 'A Bowl for Me'), ('第一次給自己做一碗拉麵。', '第一次给自己做一碗拉面。', 'Make yourself a bowl of ramen for the first time.')),
     ('iced_coffee', 20, ('買一杯帶走', '买一杯带走', 'One to Go'), ('在咖啡館買一杯冰咖啡帶走。', '在咖啡馆买一杯冰咖啡带走。', 'Buy an iced coffee to go at the coffee house.')),      # bought now, not taken (MELO 2026-11-29)
     ('whirlwind_story', 20, ('迷亂的漩渦一周目', '迷乱的漩涡一周目', 'The Whirlwind, First Run'), ('第一次完成「迷亂的漩渦」。', '第一次完成「迷乱的漩涡」。', 'Complete "The Whirlwind" for the first time.')),
     # one for each large mineral forged, its badge the mineral itself (MELO 2026-11-29; replaced the plain first-forge one)
     ('forge_ruby2', 20, ('鍛造大紅寶石', '锻造大红宝石', 'Forge a Large Ruby'), ('在熔爐裡鍛造出一顆大紅寶石。', '在熔炉里锻造出一颗大红宝石。', 'Forge a large ruby in the furnace.')),
     ('forge_topaz2', 20, ('鍛造大黃寶石', '锻造大黄宝石', 'Forge a Large Topaz'), ('在熔爐裡鍛造出一顆大黃寶石。', '在熔炉里锻造出一颗大黄宝石。', 'Forge a large topaz in the furnace.')),
     ('forge_sapph2', 20, ('鍛造大藍寶石', '锻造大蓝宝石', 'Forge a Large Sapphire'), ('在熔爐裡鍛造出一顆大藍寶石。', '在熔炉里锻造出一颗大蓝宝石。', 'Forge a large sapphire in the furnace.')),
     ('forge_diam2', 20, ('鍛造大紫水晶', '锻造大紫水晶', 'Forge a Large Amethyst'), ('在熔爐裡鍛造出一顆大紫水晶。', '在熔炉里锻造出一颗大紫水晶。', 'Forge a large amethyst in the furnace.')),
     ('forge_stone2', 20, ('鍛造大青石', '锻造大青石', 'Forge a Large Cyanstone'), ('在熔爐裡鍛造出一顆大青石。', '在熔炉里锻造出一颗大青石。', 'Forge a large cyanstone in the furnace.')),
     ('whirlwind_story2', 20, ('迷亂的漩渦二周目', '迷乱的漩涡二周目', 'The Whirlwind, Second Run'), ('第二次完成「迷亂的漩渦」。', '第二次完成「迷乱的漩涡」。', 'Complete "The Whirlwind" a second time.')),
     # chapter two (MELO 2026-12-05), badges the waist of its pillar of fire
     ('thicket_story', 20, ('叢林的螢火一周目', '丛林的萤火一周目', 'Forest Fireflies, First Run'), ('第一次完成「叢林的螢火」。', '第一次完成「丛林的萤火」。', 'Complete "Fireflies of the Forest" for the first time.')),
     ('thicket_story2', 20, ('叢林的螢火二周目', '丛林的萤火二周目', 'Forest Fireflies, Second Run'), ('第二次完成「叢林的螢火」。', '第二次完成「丛林的萤火」。', 'Complete "Fireflies of the Forest" a second time.')),
     # ten forged weapons, a townsfolk's name on each (0.2.17, MELO 2026-12-24); badges the forged weapon in its three minerals' colours
     ('f_ravenkeeper', 20, ('守鴉人雙爪', '守鸦人双爪', "Ravenkeeper's Twin Claws"), ('把雙爪和紅寶石、藍寶石、青石一起放進熔爐，鍛造出守鴉人雙爪。', '把双爪和红宝石、蓝宝石、青石一起放进熔炉，锻造出守鸦人双爪。', "Forge a pair of twin claws with a ruby, a sapphire and a cyanstone into the Ravenkeeper's Twin Claws.")),
     ('f_undertaker', 20, ('送葬者巨斧', '送葬者巨斧', "Undertaker's Great Axe"), ('把巨斧和紫水晶、青石、黃寶石一起放進熔爐，鍛造出送葬者巨斧。', '把巨斧和紫水晶、青石、黄宝石一起放进熔炉，锻造出送葬者巨斧。', "Forge a great axe with an amethyst, a cyanstone and a topaz into the Undertaker's Great Axe.")),
     ('f_dreamer', 20, ('築夢師雙劍', '筑梦师双剑', "Dreamer's Twin Swords"), ('把雙劍和紫水晶、紅寶石、藍寶石一起放進熔爐，鍛造出築夢師雙劍。', '把双剑和紫水晶、红宝石、蓝宝石一起放进熔炉，锻造出筑梦师双剑。', "Forge a pair of twin swords with an amethyst, a ruby and a sapphire into the Dreamer's Twin Swords.")),
     ('f_philosopher', 20, ('哲學家闊劍', '哲学家阔剑', "Philosopher's Broadsword"), ('把闊劍和紫水晶、紅寶石、黃寶石一起放進熔爐，鍛造出哲學家闊劍。', '把阔剑和紫水晶、红宝石、黄宝石一起放进熔炉，锻造出哲学家阔剑。', "Forge a broadsword with an amethyst, a ruby and a topaz into the Philosopher's Broadsword.")),
     ('f_chambermaid', 20, ('侍女雙匕首', '侍女双匕首', "Chambermaid's Twin Daggers"), ('把雙匕首和紅寶石、青石、黃寶石一起放進熔爐，鍛造出侍女雙匕首。', '把双匕首和红宝石、青石、黄宝石一起放进熔炉，锻造出侍女双匕首。', "Forge a pair of twin daggers with a ruby, a cyanstone and a topaz into the Chambermaid's Twin Daggers.")),
     ('f_oracle', 20, ('神諭者長槍', '神谕者长枪', "Oracle's Long Spear"), ('把長槍和紫水晶、藍寶石、黃寶石一起放進熔爐，鍛造出神諭者長槍。', '把长枪和紫水晶、蓝宝石、黄宝石一起放进熔炉，锻造出神谕者长枪。', "Forge a long spear with an amethyst, a sapphire and a topaz into the Oracle's Long Spear.")),
     ('f_monk_twin', 20, ('僧侶雙刀', '僧侣双刀', "Monk's Twin Blades"), ('把雙刀和藍寶石、青石、黃寶石一起放進熔爐，鍛造出僧侶雙刀。', '把双刀和蓝宝石、青石、黄宝石一起放进熔炉，锻造出僧侣双刀。', "Forge a pair of twin blades with a sapphire, a cyanstone and a topaz into the Monk's Twin Blades.")),
     ('f_fortune', 20, ('占卜師湯勺', '占卜师汤勺', "Fortune Teller's Ladle"), ('把湯勺和紫水晶、藍寶石、青石一起放進熔爐，鍛造出占卜師湯勺。', '把汤勺和紫水晶、蓝宝石、青石一起放进熔炉，锻造出占卜师汤勺。', "Forge a ladle with an amethyst, a sapphire and a cyanstone into the Fortune Teller's Ladle.")),
     ('f_exorcist', 20, ('驅魔人雙標槍', '驱魔人双标枪', "Exorcist's Twin Javelins"), ('把雙標槍和紅寶石、藍寶石、黃寶石一起放進熔爐，鍛造出驅魔人雙標槍。', '把双标枪和红宝石、蓝宝石、黄宝石一起放进熔炉，锻造出驱魔人双标枪。', "Forge a pair of twin javelins with a ruby, a sapphire and a topaz into the Exorcist's Twin Javelins.")),
     ('f_tealady', 20, ('茶藝師連弓', '茶艺师连弓', "Tea Lady's Rapid Bow"), ('把連弓和紫水晶、紅寶石、青石一起放進熔爐，鍛造出茶藝師連弓。', '把连弓和紫水晶、红宝石、青石一起放进熔炉，锻造出茶艺师连弓。', "Forge a rapid bow with an amethyst, a ruby and a cyanstone into the Tea Lady's Rapid Bow."))]
ONLY = set(sys.argv[1:])  # names to touch; none = all
def J(m, p, b=None, ok=(200, 201, 204)):
    st, tx = req(m, p, b); d = json.loads(tx) if tx.strip().startswith('{') else {}
    if st not in ok: print('!!', m, p, st, tx[:400].replace('\n', ' '))
    return st, d
st, d = J('GET', f'/v1/apps/{APP}/gameCenterDetail', ok=(200, 404))
GC = (d.get('data') or {}).get('id')
if not GC:
    st, d = J('POST', '/v1/gameCenterDetails', {'data': {'type': 'gameCenterDetails', 'relationships': {'app': {'data': {'type': 'apps', 'id': APP}}}}}); GC = d['data']['id']
print('detail', GC)
st, d = J('GET', f'/v1/gameCenterDetails/{GC}/gameCenterAchievements?limit=100')
have = {a['attributes']['vendorIdentifier']: a['id'] for a in d.get('data', [])}
for vid in [v for v in have if v not in {'sc.' + a[0] for a in A}]:      # dropped ones (the two prophecies, 2026-11-07)
    st, _ = J('DELETE', f'/v1/gameCenterAchievements/{have.pop(vid)}'); print('deleted', vid, st)
for name, pts, names, how in A:
    if ONLY and name not in ONLY: continue
    vid = 'sc.' + name
    if vid not in have:
        st, d = J('POST', '/v1/gameCenterAchievements', {'data': {'type': 'gameCenterAchievements', 'attributes': {'referenceName': vid, 'vendorIdentifier': vid, 'points': pts, 'showBeforeEarned': True, 'repeatable': False}, 'relationships': {'gameCenterDetail': {'data': {'type': 'gameCenterDetails', 'id': GC}}}}})
        if st >= 300: continue
        have[vid] = d['data']['id']
    aid = have[vid]
    st, d = J('GET', f'/v1/gameCenterAchievements/{aid}/localizations?limit=10')
    locs = {x['attributes']['locale']: x['id'] for x in d.get('data', [])}
    for i, loc in enumerate(L):
        if loc not in locs:
            st, r = J('POST', '/v1/gameCenterAchievementLocalizations', {'data': {'type': 'gameCenterAchievementLocalizations', 'attributes': {'locale': loc, 'name': names[i], 'beforeEarnedDescription': how[i], 'afterEarnedDescription': how[i]}, 'relationships': {'gameCenterAchievement': {'data': {'type': 'gameCenterAchievements', 'id': aid}}}}})
            if st >= 300: continue
            locs[loc] = r['data']['id']
        else: J('PATCH', f'/v1/gameCenterAchievementLocalizations/{locs[loc]}', {'data': {'type': 'gameCenterAchievementLocalizations', 'id': locs[loc], 'attributes': {'name': names[i], 'beforeEarnedDescription': how[i], 'afterEarnedDescription': how[i]}}})
        # the badge, in every language
        f = os.path.join(DIR, name + '.png'); data = open(f, 'rb').read(); LID = locs[loc]
        st, old = J('GET', f'/v1/gameCenterAchievementLocalizations/{LID}/gameCenterAchievementImage')
        if old.get('data'): J('DELETE', f"/v1/gameCenterAchievementImages/{old['data']['id']}")
        st, r = J('POST', '/v1/gameCenterAchievementImages', {'data': {'type': 'gameCenterAchievementImages', 'attributes': {'fileName': name + '.png', 'fileSize': len(data)}, 'relationships': {'gameCenterAchievementLocalization': {'data': {'type': 'gameCenterAchievementLocalizations', 'id': LID}}}}})
        if st >= 300: continue
        r = r['data']
        for op in r['attributes']['uploadOperations']:
            q = urllib.request.Request(op['url'], data=data[op['offset']:op['offset'] + op['length']], method=op['method'])
            for h in op['requestHeaders']: q.add_header(h['name'], h['value'])
            urllib.request.urlopen(q).read()
        st, _ = J('PATCH', f"/v1/gameCenterAchievementImages/{r['id']}", {'data': {'type': 'gameCenterAchievementImages', 'id': r['id'], 'attributes': {'uploaded': True}}})
        print(vid, loc, 'image', st, flush=True)
print('achievements', sorted(have))
