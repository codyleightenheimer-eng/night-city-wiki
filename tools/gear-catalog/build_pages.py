import csv, os, sys
from collections import OrderedDict
D = sys.argv[1]; OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)

def rows(f):
    with open(os.path.join(D, f), newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))

def esc(s):
    s = (s or '').strip()
    return s.replace('|', '\\|') if s else '–'

def table(cols, data):
    out = ['| ' + ' | '.join(h for h, _ in cols) + ' |', '|' + '|'.join('---' for _ in cols) + '|']
    for r in data:
        out.append('| ' + ' | '.join(esc(r.get(k, '')) for _, k in cols) + ' |')
    return '\n'.join(out)

def group(data, key='category'):
    g = OrderedDict()
    for r in data: g.setdefault(r[key], []).append(r)
    return g

def page(name, title, desc, body):
    fm = f'---\ntitle: {title}\npublish: true\ntags:\n  - gear\n---\n\n'
    with open(os.path.join(OUT, name + '.md'), 'w') as fh:
        fh.write(fm + desc.strip() + '\n\n' + body.strip() + '\n')

def slug(h):
    import re
    return re.sub(r'[^\w\- ]', '', h.lower()).replace(' ', '-')

def jump(cats):
    return '**Jump to:** ' + ' · '.join(f'[{c}](#{slug(c)})' for c in cats) + '\n'

def sections(cols, g, cats, intro=None):
    intro = intro or {}
    return '\n\n'.join(f'## {c}\n\n' + (intro[c] + '\n\n' if c in intro else '') + table(cols, g[c]) for c in cats)

FOOT = ('\n\n---\nStats are summarized from the R. Talsorian Cyberpunk 2020 books named in the Source column, '
        'for use at our table. Ask the GM before buying anything that isn\'t Core: availability is the GM\'s call.')

HITROWS = [(30, '10/20/25/30/–/–'), (90, '10/15/20/25/–/–'), (250, '10/15/15/20/25/–'), (700, '10/15/15/15/20/25'), (float('inf'), '10/15/15/15/15/20')]
def tohit(r):
    '''Number to hit in each range band (house rule), from the listed range.'''
    import re
    t = r['range'].lower()
    if r['category'] == 'Mines & explosives': return ''
    if t.startswith('throw'): return 'by BODY' if r['category'] == 'Grenades' else HITROWS[0][1]
    if r['type'] == 'MEL': return 'both roll'
    m = re.findall(r'\d+(?:\.\d+)?', t)
    if not m: return ''
    far = max(map(float, m)) * (1000 if 'km' in t else 1)
    return next(row for top, row in HITROWS if far <= top)

# Weapons (drop the non-canon Interface Magazine entries)
w = [r for r in rows('weapons.tsv') if r['source'] != 'Interface Magazine']
for r in w: r['tohit'] = tohit(r)
wcols = [('Weapon','name'),('Type','type'),('WA','wa'),('Conc','conc'),('Avail','avail'),('Damage','damage'),
         ('Shots','shots'),('ROF','rof'),('Rel','rel'),('Range','range'),('To hit','tohit'),('Cost','cost'),('Source','source'),('Notes','note')]
legend = '''How to read a weapon line:

- **Type**: P pistol, SMG submachinegun, SHT shotgun, RIF rifle, HVY heavy weapon, MEL melee, EX exotic
- **WA**: Weapon Accuracy, added to your attack roll
- **Conc**: P fits a pocket, J a jacket, L a long coat, N can't be hidden
- **Avail**: E excellent (anywhere), C common, P poor (specialty dealers), R rare (stolen, black market)
- **Damage**: dice rolled on a hit, with the ammo in brackets. AP means armor piercing.
- **Shots**: rounds in a full magazine. **ROF**: shots you can fire in one turn.
- **Rel**: VR very reliable, ST standard, UR unreliable (jams or fumbles more often)
- **Range**: the listed range from the book.
- **To hit**: the number to beat with 1D10 + REF + skill + WA at each of our [[Range Bands]], in order: Engaged / Close / Medium / Far / Long / Extreme. A dash is out of range. Copy these six into the range boxes on your sheet. "Both roll" is hand to hand. "By BODY" (grenades): your range is 10 m × BODY; look that up on the Range Bands page.
- Monoblades (MonoKatana, monoknife and so on) treat soft armor as 1/3 of its SP and hard armor as 2/3.
'''
wintro = {
 'Martial arts weapons': 'Traditional weapons from Pacific Rim. Most use a Martial Arts or Melee skill; ask the GM which.',
 'Vehicle & support weapons': 'Crew-served guns, artillery and missiles from Maximum Metal. These go on vehicles, powered armor or tripods, not in a coat pocket. "Guided" missiles need a lock or a painting laser; the Light ATGM, Spectre ATGM, Scorpion 16 and Red Knight also need at least a HUD-type reality interface to aim (Maximum Metal errata).',
 "'Borg weapons": 'Built for full-body conversions and powered armor.',
 'Mines & explosives': 'Damage for explosives is per charge or per kilogram as noted.',
}
wo = ['Melee','Martial arts weapons','Bows','Crossbows','Light handguns','Medium handguns','Heavy handguns','Very heavy handguns',
      'Submachineguns','Shotguns','Assault rifles','Sniper rifles','Other rifles','Machineguns','Heavy weapons','Grenades',
      'Mines & explosives','Exotic weapons',"'Borg weapons",'Vehicle & support weapons']
g = group(sorted(w, key=lambda r: r['name'].lower()))
wcats = [c for c in wo if c in g] + [c for c in g if c not in wo]
page('Weapons', 'Weapons', f'{len(w)} weapons, from knives to tank guns, sorted A to Z inside each group. Use the search bar, or Ctrl+F on this page, to find one by name.\n\n' + jump(wcats) + '\n' + legend, sections(wcols, g, wcats, wintro) + FOOT)

# Armor
a = rows('armor.tsv'); ac = rows('armor_clothes.tsv')
acols = [('Armor','name'),('Covers','covers'),('SP','sp'),('EV','ev'),('Cost','cost'),('Source','source'),('Notes','note')]
cc = [('SP','sp'),('Light cost','light_cost'),('Light EV','light_ev'),('Medium cost','medium_cost'),('Medium EV','medium_ev'),('Heavy cost','heavy_cost'),('Heavy EV','heavy_ev')]
akey = '''- **SP**: Stopping Power, subtracted from incoming damage. Each penetrating hit wears the armor down by 1 SP.
- **EV**: Encumbrance Value, subtracted from REF while worn
- Layering: you can stack up to three layers, but only one may be hard armor. Total EV adds up.
'''
body = '## Armor\n\n' + table(acols, a) + '\n\n## Armoring your clothes\n\nHave a tailor line ordinary clothes with armor. Multiply the clothing\'s price by the factor for the SP you want and the cloth weight.\n\n' + table(cc, ac)
page('Armor', 'Armor', f'{len(a)} armor pieces, plus the cost of armoring your own clothes.\n\n' + akey, body + FOOT)

# Cyberware
cy = rows('cyber_core.tsv') + rows('cyber_cb.tsv')
order = ['Fashionware','Neuralware','Chipware','Implants','Bioware','Cyberweapons (body)','Cyberoptics','Cyberaudio','Cyberlimbs','Cyberhands & feet','Cyberlimb built-ins','Cyberlimb weapons','Cyberware customization','Linear frames','Body plating','Full-body conversions','Full-body conversion options','Biosculpting','Biosculpting packages','Retro cyberware']
cintro = {'Full-body conversions': "Whole-body 'borg frames from Chromebooks 2 and 3. These replace nearly everything; talk to the GM before going full 'borg.",
          'Biosculpting': 'Cosmetic body reshaping. Humanity Loss is low, but the bill is not.'}
g = group(cy); cats = [c for c in order if c in g] + [c for c in g if c not in order]
ccols = [('Item','name'),('Surgery','surgery'),('Cost','cost'),('HL','hl'),('Source','source'),('What it does','effect')]
ckey = '''- **Surgery**: N negligible (a clinic or mall chop shop), M minor, MA major, CR critical. "CR x2" means two critical surgeries. "–" means it plugs into existing 'ware with no surgery.
- **HL**: Humanity Loss rolled when installed. Every 10 points of Humanity lost drops your EMP by 1. Hit zero and you're a cyberpsycho.
- Most options need a base item first (an optic needs a cybereye, a hand option needs a cyberhand, chips need a chipware socket).
'''
page('Cyberware', 'Cyberware', f'{len(cy)} pieces of chrome. Surgery and installation cost extra on top of the price shown unless the GM says otherwise.\n\n' + jump(cats) + '\n' + ckey, sections(ccols, g, cats, cintro) + FOOT)

# Netrunning programs
sw = rows('software.tsv')
so = ['Intrusion','Decryption','Detection & alarm','Evasion & stealth','Protection','Anti-system','Anti-program (Anti-IC)','Anti-personnel (Black ICE)','Controllers','Utilities','Multi-purpose','Demons (program carriers)','Daemons','Transportation',"Rache Bartmoss's specials",'Specials','Data Walls','Upgraded Data Walls','Code Gates','Systemware','Ambushes','Data fortress construction','ICE upgrades']
sg = group(sw); scats = [c for c in so if c in sg] + [c for c in sg if c not in so]
scols = [('Program','name'),('STR','str'),('MU','mu'),('Cost','cost'),('Source','source'),('What it does','function')]
skey = '''- **STR**: program Strength, added to its rolls in the Net.
- **MU**: Memory Units it takes up in your deck.
- **Cost** is the street price for a copy. Anti-program (Anti-IC) and anti-personnel programs can't be backup-copied.
- The last groups (Data Walls onward) are fortress defenses that systems buy, not runner software.
'''
sintro = {'Anti-personnel (Black ICE)': 'Programs that hurt the netrunner, not the deck. Illegal nearly everywhere.'}
page('Netrunning Programs', 'Netrunning Programs', f'{len(sw)} programs and fortress defenses for netrunners, from the core book, Chromebooks 1 to 4, Brainware Blowout and the Bartmoss guide.\n\n' + jump(scats) + '\n' + skey, sections(scols, sg, scats, sintro) + FOOT)

# Gear & services, vehicles
gc = rows('gear_core.tsv'); gb = rows('gear_cb.tsv')
for r in gc: r['source'] = 'Core'
for r in gb: r.setdefault('note', '')
VEH = {'Vehicles', "Robots, 'borgs & powered armor", 'Cyberpets'}
gear = [r for r in gc + gb if r['category'] not in VEH]
veh = [r for r in gc + gb if r['category'] in VEH]
gcols = [('Item','name'),('Cost','cost'),('Source','source'),('Notes','note')]
def merged(data, first):
    g = group(data); cats = [c for c in first if c in g] + sorted(c for c in g if c not in first)
    return '\n\n'.join(f'## {c}\n\n' + table(gcols, g[c]) for c in cats)
corder = ['Fashion','Tools','Personal electronics','Electronics & misc','Equipment','Data systems','Computers & cyberdecks','Software','Communications','Phone upgrades','Surveillance','Security','Medical','Entertainment','Furnishings','Services','Lifestyle','Groceries','Housing']
page('Gear and Services', 'Gear and Services', f'{len(gear)} everyday items, tools, electronics, services and living costs.\n\n- Clothing prices are multiplied by style (see the Fashion notes).\n- Housing and lifestyle costs are per month.\n', merged(gear, corder) + FOOT)
mv = rows('mm_vehicles.tsv'); vo = rows('vehicle_options.tsv')
mvcols = [('Vehicle','name'),('Type','type'),('Top speed','speed'),('Crew','crew'),('Passengers','passengers'),('Maneuver','maneuver'),('SP','sp'),('SDP','sdp'),('Cost','cost'),('Notes','note')]
vocols = [('Option','name'),('Avail','avail'),('Cost','cost'),('Spaces','spaces'),('Source','source'),('What it does','description')]
vg = group(vo)
vbody = (merged(veh, ['Vehicles','Cyberpets',"Robots, 'borgs & powered armor"])
  + '\n\n## Military and security vehicles\n\nStats from Maximum Metal, with its official errata applied. Military hardware usually sells in lots of 5 or 10; one on the street goes for 2 to 5 times list.\n\n'
  + '- **Maneuver**: added to Driving/Piloting rolls. **SP**: armor. **SDP**: structure points the vehicle can take.\n\n'
  + table(mvcols, mv)
  + '\n\n## Vehicle options\n\nAdd-ons for building or upgrading a vehicle (Maximum Metal unless marked). "Base cost" is the vehicle\'s price before options; "SDP cost" is its structure cost. Spaces are the room the option takes.\n\n'
  + '\n\n'.join(f'### {c}\n\n' + table(vocols, rs) for c, rs in vg.items())
  + '''

## Maximum Metal errata to remember

- Each crew member and each passenger takes one space.
- Collision penetration is 15.5 points per D10 (not 3.5).
- A spotter doing something besides spotting has a -10 Awareness modifier (not +10).
- Rounds over 20mm wear down armor whether or not they get through. SP lost = the round's Penetration x 0.5 for HE, x 0.6 for DPU/AP, x 0.75 for HEAT, x 1 for HESH/HEP, x 0.2 for railguns.
''')
page('Vehicles and Robots', 'Vehicles and Robots', f'{len(veh)} vehicles, cyberpets, robots and powered armor with prices, {len(mv)} military vehicles with full stats, and {len(vo)} vehicle options.\n\n' + jump(['Vehicles','Cyberpets',"Robots, 'borgs & powered armor",'Military and security vehicles','Vehicle options','Maximum Metal errata to remember']), vbody + FOOT)

hub = f'''Everything your edgerunner can buy, steal, run or get installed, as stat tables. Type an item's name in the search bar to jump to it, or open a page and use Ctrl+F. Every page starts with a key that explains its columns.

- [[Weapons]]: {len(w)} entries
- [[Armor]]: {len(a)} entries, plus armored clothing
- [[Cyberware]]: {len(cy)} entries
- [[Netrunning Programs]]: {len(sw)} entries
- [[Gear and Services]]: {len(gear)} entries
- [[Vehicles and Robots]]: {len(veh) + len(mv)} vehicles and robots, plus {len(vo)} vehicle options

Sources: R. Talsorian's own Cyberpunk 2020 books only: the core rulebook, Chromebooks 1 to 4, Blackhand's Street Weapons, Solo of Fortune 1 and 2, Maximum Metal, Brainware Blowout, Rache Bartmoss' Guide to the Net, Pacific Rim, Home of the Brave, Neo Tribes, Eurosource, the Rough Guide to the UK, Listen Up, Live & Direct, Protect & Serve, Deep Space, Wild Side and the Corpbooks. R. Talsorian's official errata are applied (notes say where). Fan-made and third-party material is left out.

Prices are list prices in eurobucks (eb). Street prices vary, and anything rare needs a fixer.
'''
page('index', 'Gear Catalog', hub, '')
print(len(w), len(a), len(cy), len(sw), len(gear), len(veh), len(mv), len(vo))
