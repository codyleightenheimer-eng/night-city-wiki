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

FOOT = ('\n\n---\nStats are summarized from the R. Talsorian Cyberpunk 2020 books named in the Source column, '
        'for use at our table. Ask the GM before buying anything that isn\'t Core: availability is the GM\'s call.')

# Weapons (drop the non-canon Interface Magazine entries)
w = [r for r in rows('weapons.tsv') if r['source'] != 'Interface Magazine']
wcols = [('Weapon','name'),('Type','type'),('WA','wa'),('Conc','conc'),('Avail','avail'),('Damage','damage'),
         ('Shots','shots'),('ROF','rof'),('Rel','rel'),('Range','range'),('Cost','cost'),('Source','source'),('Notes','note')]
legend = '''Weapon code key:

- **Type**: P pistol, SMG submachinegun, SHT shotgun, RIF rifle, HVY heavy weapon, MEL melee, EX exotic
- **WA**: Weapon Accuracy, added to your attack roll
- **Conc**: P fits a pocket, J a jacket, L a long coat, N can't be hidden
- **Avail**: E excellent (anywhere), C common, P poor (specialty dealers), R rare (stolen, black market)
- **Rel**: VR very reliable, ST standard, UR unreliable (jams or fumbles more often)
- **Range**: the listed figure sets the weapon's reach on the [[Range Bands]] table: up to 30 m Holdout, 31-90 m Short (most pistols and shotguns), 91-250 m Mid (SMGs), 251-700 m Long (rifles), over 700 m Heavy
'''
body = '\n\n'.join(f'## {c}\n\n' + table(wcols, rs) for c, rs in group(w).items())
page('Weapons', 'Weapons', f'{len(w)} weapons, from knives to rocket launchers. Use the search bar (or Ctrl+F) to find one by name.\n\n' + legend, body + FOOT)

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
order = ['Fashionware','Neuralware','Chipware','Implants','Bioware','Cyberweapons (body)','Cyberoptics','Cyberaudio','Cyberlimbs','Cyberhands & feet','Cyberlimb built-ins','Cyberlimb weapons','Linear frames','Body plating','Retro cyberware']
g = group(cy); cats = [c for c in order if c in g] + [c for c in g if c not in order]
ccols = [('Item','name'),('Surgery','surgery'),('Cost','cost'),('HL','hl'),('Source','source'),('What it does','effect')]
ckey = '''- **Surgery**: N negligible (a clinic or mall chop shop), M minor, MA major, CR critical. "–" means it plugs into existing 'ware.
- **HL**: Humanity Loss rolled when installed. Every 10 points of Humanity lost drops your EMP by 1. Hit zero and you're a cyberpsycho.
- Most options need a base item first (an optic needs a cybereye, a hand option needs a cyberhand, chips need a chipware socket).
'''
body = '\n\n'.join(f'## {c}\n\n' + table(ccols, g[c]) for c in cats)
page('Cyberware', 'Cyberware', f'{len(cy)} pieces of chrome. Surgery and installation cost extra on top of the price shown unless the GM says otherwise.\n\n' + ckey, body + FOOT)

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
page('Vehicles and Robots', 'Vehicles and Robots', f'{len(veh)} vehicles, cyberpets, robots and powered armor, priced. Full vehicle stats are with the GM.\n', merged(veh, ['Vehicles','Cyberpets',"Robots, 'borgs & powered armor"]) + FOOT)

hub = f'''Everything your edgerunner can buy, steal or get installed, as stat tables. Type an item's name in the search bar to jump to it.

- [[Weapons]]: {len(w)} entries
- [[Armor]]: {len(a)} entries, plus armored clothing
- [[Cyberware]]: {len(cy)} entries
- [[Gear and Services]]: {len(gear)} entries
- [[Vehicles and Robots]]: {len(veh)} entries

Sources: the core rulebook, Chromebooks 1 to 4, and Blackhand's Street Weapons (which gathers weapons from the core book, the Chromebooks, Solo of Fortune 1 and 2, the Corpbooks, Neo Tribes, Pacific Rim, Home of the Brave and other sourcebooks).

Prices are list prices in eurobucks (eb). Street prices vary, and anything rare needs a fixer.
'''
page('index', 'Gear Catalog', hub, '')
print(len(w), len(a), len(cy), len(gear), len(veh))
