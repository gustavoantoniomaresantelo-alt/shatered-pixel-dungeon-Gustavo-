import re, glob, os
from PIL import Image, ImageDraw

root = 'core/src/main/java/'
base = root + 'com/shatteredpixel/shatteredpixeldungeon/'
assets = 'core/src/main/assets/'

# 1. BUFF: SUJETO CURADO (Aliado temporal que pierde vida)
cured_lines = [
    "package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;",
    "import com.shatteredpixel.shatteredpixeldungeon.actors.Char;",
    "import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;",
    "import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;",
    "import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;",
    "import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;",
    "import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;",
    "public class CuredSubject extends Buff {",
    "    { type = buffType.NEGATIVE; announced = true; }",
    "    @Override public boolean attachTo(Char target) {",
    "        if (super.attachTo(target)) {",
    "            target.alignment = Char.Alignment.ALLY;",
    "            if (target instanceof Mob) ((Mob) target).state = ((Mob) target).HUNTING;",
    "            return true;",
    "        }",
    "        return false;",
    "    }",
    "    @Override public boolean act() {",
    "        if (target.isAlive()) {",
    "            int decay = Math.max(1, target.HT / 8);",
    "            target.damage(decay, this);",
    "            if (!target.isAlive()) GLog.n(Messages.get(this, \"collapsed\"));",
    "        }",
    "        spend(TICK); return true;",
    "    }",
    "    @Override public void fx(boolean on) {",
    "        if (on) target.sprite.add(CharSprite.State.DARKENED);",
    "        else target.sprite.remove(CharSprite.State.DARKENED);",
    "    }",
    "    @Override public int icon() { return BuffIndicator.CORRUPT; }",
    "}"
]
with open(base + 'actors/buffs/CuredSubject.java', 'w', encoding='utf-8') as f:
    f.write('\n'.join(cured_lines))

# 2. REANIMAR ENEMIGOS MARCADOS CON DIAGNOSTICO
mob_path = base + 'actors/mobs/Mob.java'
s = open(mob_path, encoding='utf-8').read()
revive_code = (
    "\n        if (buff(com.shatteredpixel.shatteredpixeldungeon.actors.hero.spells.GuidingLight.Illuminated.class) != null"
    " && !properties().contains(Property.BOSS) && !properties().contains(Property.MINIBOSS) && alignment != Alignment.ALLY) {"
    " buff(com.shatteredpixel.shatteredpixeldungeon.actors.hero.spells.GuidingLight.Illuminated.class).detach();"
    " HP = HT;"
    " com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff.affect(this, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CuredSubject.class);"
    " sprite.showStatus(CharSprite.POSITIVE, \"Curado!\");"
    " com.shatteredpixel.shatteredpixeldungeon.utils.GLog.p(\"El Doctor ha reanimado al sujeto.\");"
    " return; }\n"
)
s, n = re.subn(r'(public void die\s*\(\s*Object cause\s*\)\s*\{)', r'\1' + revive_code, s, count=1)
assert n == 1
open(mob_path, 'w', encoding='utf-8').write(s)

# 3. TALENTOS EN HERO.JAVA
hero_path = base + 'actors/hero/Hero.java'
s = open(hero_path, encoding='utf-8').read()
atk_code = (
    "\n        int san = pointsInTalent(Talent.SATIATED_SPELLS);"
    " if (san > 0 && com.watabou.utils.Random.Int(4) == 0) HP = Math.min(HT, HP + san);"
    " int mia = pointsInTalent(Talent.DIVINE_SENSE);"
    " if (mia > 0 && com.watabou.utils.Random.Int(4) == 0) {"
    " for (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob m : com.shatteredpixel.shatteredpixeldungeon.Dungeon.level.mobs.toArray(new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob[0])) {"
    " if (m.alignment == Char.Alignment.ENEMY && com.shatteredpixel.shatteredpixeldungeon.Dungeon.level.adjacent(m.pos, enemy.pos))"
    " com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff.affect(m, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison.class).set(2 + 2 * mia);"
    " } }\n"
)
s, n = re.subn(r'(public int attackProc\s*\([^)]*\)\s*\{)', r'\1' + atk_code, s, count=1)
assert n == 1

dmg_code = (
    "\n        if (src instanceof com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison"
    " || src instanceof com.shatteredpixel.shatteredpixeldungeon.actors.blobs.ToxicGas"
    " || src instanceof com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corrosion)"
    " dmg = dmg * (4 - pointsInTalent(Talent.RECALL_INSCRIPTION)) / 4;\n"
)
s, n = re.subn(r'(public void damage\s*\(\s*int dmg\s*,\s*Object src\s*\)\s*\{)', r'\1' + dmg_code, s, count=1)
assert n == 1
open(hero_path, 'w', encoding='utf-8').write(s)

# 4. ARMA EXCLUSIVA: BISTURI DE LA PESTE + REGISTRO EN DIARIO
scalpel_java = [
    "package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;",
    "import com.shatteredpixel.shatteredpixeldungeon.actors.Char;",
    "import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;",
    "import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison;",
    "import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;",
    "import com.watabou.utils.Random;",
    "public class PlagueScalpel extends MeleeWeapon {",
    "    { image = ItemSpriteSheet.SOMETHING; tier = 1; bones = false; }",
    "    @Override public int max(int lvl) { return 8 + lvl * 2; }",
    "    @Override public int proc(Char attacker, Char defender, int damage) {",
    "        if (Random.Int(4) == 0) Buff.affect(defender, Poison.class).set(2 + buffedLvl());",
    "        return super.proc(attacker, defender, damage);",
    "    }",
    "}"
]
with open(base + 'items/weapon/melee/PlagueScalpel.java', 'w', encoding='utf-8') as f:
    f.write('\n'.join(scalpel_java))

hc_path = base + 'actors/hero/HeroClass.java'
hcs = open(hc_path, encoding='utf-8').read()
hcs = hcs.replace('new Cudgel()', 'new com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.PlagueScalpel()')
open(hc_path, 'w', encoding='utf-8').write(hcs)

gen_path = base + 'items/Generator.java'
gs = open(gen_path, encoding='utf-8').read()
if 'PlagueScalpel' not in gs:
    gs, n = re.subn(r'(Cudgel\.class\s*,)', r'\1 com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.PlagueScalpel.class,', gs, count=1)
    if n == 1:
        gs = re.sub(r'(WEP_T1\.probs\s*=\s*new\s*float\[\]\s*\{[^}]*)\}', r'\1, 0 }', gs, count=1)
    open(gen_path, 'w', encoding='utf-8').write(gs)
# 5. TEXTOS COMPLETOS DEL DOCTOR, SUBCLASES, HABILIDADES Y TALENTOS (EN UTF-8 PURO)
talentos_txt = {
    'SATIATED_SPELLS': ('Sanguijuelas', 'Al golpear cuerpo a cuerpo tienes probabilidad de drenar 1 de salud por punto.'),
    'HOLY_INTUITION': ('Diagnostico Clinico', 'Identifica objetos equipados y detecta debilidades al analizar enemigos.'),
    'SEARING_LIGHT': ('Bisturi Caustico', 'Tus ataques tras usar Diagnostico infligen dano quirurgico adicional.'),
    'SHIELD_OF_LIGHT': ('Bata Quirurgica', 'Genera un escudo protector que absorbe dano fisico y magico.'),
    'ENLIGHTENING_MEAL': ('Racion de Boticario', 'Comer recupera cargas adicionales de tu Diario de Investigacion.'),
    'DIVINE_SENSE': ('Miasma Toxico', 'Al atacar tienes probabilidad de envenenar a los enemigos adyacentes al objetivo.'),
    'BLESS': ('Tonico Estimulante', 'Aumenta temporalmente la precision y evasion del Doctor o un sujeto curado.'),
    'RECALL_INSCRIPTION': ('Mascara Filtrante', 'Reduce un 25% por punto el dano recibido por veneno, gas toxico y corrosion.'),
    'SUNRAY': ('Vapor Cegador', 'Libera una nube de gas medicinal que ciega y paraliza brevemente al enemigo.'),
    'BODY_FORM': ('Anatomia Reforzada', 'Aumenta la resistencia fisica y potencia el combate cercano del Cirujano.'),
    'MIND_FORM': ('Mente Analitica', 'Aumenta la capacidad y velocidad de carga del Diario de Investigacion.'),
    'SPIRIT_FORM': ('Aura de Pestilencia', 'Potencia la duracion y fuerza de tus sujetos curados y toxinas.'),
    'CLEANSE': ('Amputacion Limpia', 'Elimina efectos negativos y sangrados aplicando primeros auxilios.'),
    'HOLY_LANCE': ('Jeringa Letal', 'Dispara un proyectil cargado con toxina concentrada a larga distancia.'),
    'HALLOWED_GROUND': ('Zona de Cuarentena', 'Contamina el suelo creando un area nociva para enemigos y segura para aliados.'),
    'MNEMONIC_PRAYER': ('Notas de Campo', 'Extiende la duracion de los efectos activos de tus formulas.'),
    'LAY_ON_HANDS': ('Sutura de Emergencia', 'Cura una gran cantidad de salud mediante cirugia rapida.'),
    'AURA_OF_PROTECTION': ('Inmunidad Colectiva', 'Otorga resistencia al dano a ti y a tus sujetos curados cercanos.'),
    'WALL_OF_LIGHT': ('Barrera de Gas', 'Levanta una cortina densa que bloquea la vision y el paso enemigo.'),
    'TRINITY': ('Sintesis Maestra', 'Permite replicar el efecto de artefactos o anillos identificados.'),
    'POWER_OF_MANY': ('Horda de Curados', 'Fortalece a tus sujetos reanimados otorgandoles escudo y velocidad.'),
    'BEAMING_RAY': ('Pulverizador', 'Amplia el alcance y radio de dispersion de tus formulas.'),
    'LIFE_LINK': ('Transfusion Vital', 'Comparte dano y regeneracion entre el Doctor y su sujeto curado.'),
    'STASIS': ('Criopreservacion', 'Suspende temporalmente a un sujeto curado para evitar que pierda salud.'),
    'ENHANCED_RINGS': ('Anillos Catalizadores', 'Potencia los efectos de los anillos equipados mediante compuestos quimicos.'),
    'DIVINE_PROTECTION': ('Inmunidad Quirurgica', 'Otorga absorcion de dano adicional al aplicar formulas defensivas.'),
    'DIVINE_INTERVENTION': ('Reanimacion Masiva', 'Estabiliza y fortalece a todos los sujetos curados en la sala.'),
    'JUDGEMENT': ('Veredicto Letal', 'Libera una descarga toxica devastadora contra los enemigos infectados.'),
    'FLASH': ('Paso de Miasma', 'Te desplazas rapidamente envuelto en una nube oscura de pestilencia.'),
    'HEROIC_ENERGY': ('Reserva de Boticario', 'Reduce el coste de energia de tus tecnicas maestras de armadura.')
}

for fname in ['actors.properties', 'actors_es.properties']:
    fpath = assets + 'messages/actors/' + fname
    s = open(fpath, encoding='utf-8').read()
    for t_key, (tit, desc) in talentos_txt.items():
        k = 'actors.hero.talent.' + t_key.lower()
        s = re.sub(r'(?m)^' + re.escape(k + '.title') + r'=.*$', f'{k}.title={tit}', s)
        s = re.sub(r'(?m)^' + re.escape(k + '.desc') + r'=.*$', f'{k}.desc={desc}', s)
    s += '\nactors.buffs.curedsubject.name=Sujeto Curado\nactors.buffs.curedsubject.desc=Reanimado mediante cirugia rudimentaria. Lucha por el Doctor pero pierde salud cada turno hasta colapsar.\nactors.buffs.curedsubject.collapsed=El sujeto curado colapsa y deja de moverse.\n'
    open(fpath, 'w', encoding='utf-8').write(s)

for fpath in glob.glob(assets + 'messages/**/*_es.properties', recursive=True):
    s = open(fpath, encoding='utf-8').read()
    s = s.replace('Clérigo', 'Doctor de la Plaga').replace('clérigo', 'Doctor de la Plaga')
    s = s.replace('Tomo Sagrado', 'Diario de Investigacion').replace('tomo sagrado', 'Diario de Investigacion')
    s = s.replace('Luz Guía', 'Diagnostico').replace('luz guía', 'Diagnóstico')
    s = s.replace('Lanza Sagrada', 'Jeringa Letal').replace('Escudo de Luz', 'Bata Quirurgica')
    s = s.replace('Sacerdote', 'Alquimista de la Peste').replace('Paladín', 'Cirujano de Campo')
    s = s.replace('Usar un hechizo', 'Usar una fórmula').replace('usar un hechizo', 'usar una fórmula')
    s = s.replace('varios hechizos', 'varias fórmulas').replace('nuevos hechizos', 'nuevas fórmulas')
    s = s.replace('mejorados hechizos', 'mejoradas fórmulas').replace('el hechizo', 'la fórmula')
    s = s.replace('otros hechizos', 'otras fórmulas').replace('cualquier hechizo', 'cualquier fórmula')
    s = s.replace('sus hechizos', 'sus fórmulas').replace('hechizo', 'fórmula').replace('Hechizo', 'Fórmula')
    s = s.replace('un garrote', 'un Bisturí de la Peste').replace('iluminación', 'infección').replace('iluminado', 'infectado')
    s = s.replace('Resplandor', 'Brote Epidémico').replace('Castigo', 'Incisión')
    s = s.replace('Arma Divina', 'Filo Séptico').replace('Protección Divina', 'Blindaje Biológico')
    s = s.replace('protección divina', 'blindaje biológico').replace('energía sagrada', 'miasma oscuro')
    s = s.replace('forma radiante', 'forma pestilente').replace('Forma ascendida', 'Forma Pestilente')
    s = s.replace('Trinidad', 'Síntesis Alquímica').replace('Poder de muchos', 'Legión de Curados')
    s = re.sub(r'(?m)^actors\.hero\.spells\.smite\.desc=.*$', 'actors.hero.spells.smite.desc=Realiza un corte quirurgico que inflige dano adicional y aplica veneno y sangrado al objetivo.', s)
    s = re.sub(r'(?m)^actors\.hero\.spells\.shieldoflight\.desc=.*$', 'actors.hero.spells.shieldoflight.desc=Aplica un tratamiento defensivo que otorga escudo protector e inmunidad temporal a gases toxicos.', s)
    open(fpath, 'w', encoding='utf-8').write(s)

for fname in ['items.properties', 'items_es.properties']:
    fpath = assets + 'messages/items/' + fname
    s = open(fpath, encoding='utf-8').read()
    s += '\nitems.weapon.melee.plaguescalpel.name=Bisturi de la Peste\nitems.weapon.melee.plaguescalpel.desc=Un afilado bisturi quirurgico banado en agentes toxicos. Tiene probabilidad de envenenar al enemigo con cada corte.\n'
    if fname.endswith('_es.properties'):
        s = re.sub(r'(?m)^items\.artifacts\.holytome\.name=.*$', 'items.artifacts.holytome.name=Diario de Investigacion', s)
        s = re.sub(r'(?m)^items\.artifacts\.holytome\.desc=.*$', 'items.artifacts.holytome.desc=Un cuaderno de cuero oscuro lleno de diagramas anatomicos y formulas para curar la Pestilencia.', s)
    open(fpath, 'w', encoding='utf-8').write(s)
# 6. NUEVAS MECANICAS DE FORMULAS (Smite y ShieldOfLight)
smite_path = base + 'actors/hero/spells/Smite.java'
if os.path.exists(smite_path):
    ss = open(smite_path, encoding='utf-8').read()
    efecto_smite = "\n        com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff.affect(enemy, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison.class).set(4);\n        com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff.affect(enemy, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding.class).set(3);\n"
    ss = re.sub(r'(public static int bonusDamage\s*\([^)]*\)\s*\{)', r'\1' + efecto_smite, ss, count=1)
    open(smite_path, 'w', encoding='utf-8').write(ss)

shield_path = base + 'actors/hero/spells/ShieldOfLight.java'
if os.path.exists(shield_path):
    shs = open(shield_path, encoding='utf-8').read()
    efecto_shield = "\n        com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff.prolong(hero, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.BlobImmunity.class, 10f);\n"
    shs = re.sub(r'(public void onCast\s*\([^)]*\)\s*\{)', r'\1' + efecto_shield, shs, count=1)
    open(shield_path, 'w', encoding='utf-8').write(shs)

# 7. SPRITES, PORTADA OSCURA E ICONOS DEL DOCTOR DE LA PLAGA
cleric_sprite_path = assets + 'sprites/cleric.png'
for img_file in glob.glob('*.jpg') + glob.glob('*.jpeg') + glob.glob('*.png'):
    im_test = Image.open(img_file)
    w, h = im_test.size
    if w > h * 1.5:
        sp = im_test.convert('RGBA').resize((256, 128), Image.NEAREST)
        px = sp.load()
        for y in range(128):
            for x in range(256):
                if max(px[x, y][:3]) < 15: px[x, y] = (0, 0, 0, 0)
        sp.save(cleric_sprite_path)

for splash_path in glob.glob(assets + '**/cleric*', recursive=True):
    if 'splash' in splash_path.lower():
        im = Image.open(splash_path).convert('RGB')
        p = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b = p[x, y]
                lum = (r + g + b) // 3
                p[x, y] = (int(lum * 0.35), int(lum * 0.45), int(lum * 0.40))
        im.save(splash_path, quality=95)

items_img = assets + 'sprites/items.png'
item_sheet = open(root + 'com/shatteredpixel/shatteredpixeldungeon/sprites/ItemSpriteSheet.java', encoding='utf-8').read()
env = {'xy': lambda x, y: (x - 1) + 16 * (y - 1)}
for k, v in re.findall(r'\b(\w+)\s*=\s*([^;=]+);', item_sheet):
    try: env[k] = eval(v, {}, env)
    except Exception: pass

if 'ARTIFACT_TOME' in env and os.path.exists(items_img):
    sh = Image.open(items_img).convert('RGBA')
    px = sh.load()
    n = env['ARTIFACT_TOME']
    ox, oy = (n % 16) * 16, (n // 16) * 16
    for y in range(oy, oy + 16):
        for x in range(ox, ox + 16):
            r, g, b, a = px[x, y]
            if a == 0: continue
            if r > 150 and g > 100 and b < 90: px[x, y] = (75, 195, 95, a)
            else:
                lum = (r + g + b) // 3
                px[x, y] = (max(25, lum // 3), max(25, lum // 3), max(32, lum // 2), a)
    if 'SOMETHING' in env:
        n2 = env['SOMETHING']
        im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.line((2, 13, 8, 7), fill=(160, 170, 185, 255), width=3)
        d.line((3, 12, 7, 8), fill=(55, 60, 70, 255), width=1)
        d.polygon([(8, 7), (13, 2), (14, 3), (12, 6), (9, 8)], fill=(245, 248, 255, 255))
        d.line((11, 5, 13, 2), fill=(70, 245, 95, 255), width=1)
        sh.paste(im, ((n2 % 16) * 16, (n2 // 16) * 16))
    sh.save(items_img)
spell_java_list = glob.glob(root + '**/SpellSprite.java', recursive=True)
if spell_java_list:
    spell_sheet_java = open(spell_java_list[0], encoding='utf-8').read()
    for png_path in glob.glob(assets + '**/*spell*.png', recursive=True):
        im = Image.open(png_path).convert('RGBA')
        cols = im.width // 16
        for idx, sp_name in enumerate(['GUIDING_LIGHT', 'SMITE', 'SHIELD_OF_LIGHT']):
            m = re.search(r'\b' + sp_name + r'\s*=\s*(\d+)', spell_sheet_java)
            if not m: continue
            n = int(m.group(1))
            ic = Image.new('RGBA', (16, 16), (26, 22, 34, 255))
            d = ImageDraw.Draw(ic)
            d.rectangle((0, 0, 15, 15), outline=(85, 225, 95, 255))
            if idx == 0:
                d.ellipse((3, 3, 10, 11), fill=(235, 232, 225, 255))
                d.polygon([(8, 6), (14, 11), (6, 11)], fill=(220, 215, 205, 255))
                d.point((6, 6), fill=(60, 235, 85, 255))
            elif idx == 1:
                d.line((3, 12, 10, 5), fill=(85, 225, 95, 255), width=3)
                d.line((10, 5, 13, 2), fill=(240, 245, 255, 255), width=1)
                d.line((2, 13, 5, 10), fill=(200, 205, 215, 255), width=1)
            else:
                d.rectangle((6, 2, 9, 4), fill=(220, 220, 225, 255))
                d.rectangle((4, 5, 11, 13), fill=(55, 155, 75, 255), outline=(210, 220, 215, 255))
                d.line((7, 7, 7, 11), fill=(240, 245, 240, 255), width=1)
                d.line((6, 9, 9, 9), fill=(240, 245, 240, 255), width=1)
            im.paste(ic, ((n % cols) * 16, (n // cols) * 16))
        im.save(png_path)

t_icons_path = assets + 'interfaces/talent_icons.png'
talents_java = open(base + 'actors/hero/Talent.java', encoding='utf-8').read()
sheet = Image.open(t_icons_path).convert('RGBA')
cols = sheet.width // 16
pal = [(220, 50, 60, 255), (100, 210, 90, 255), (230, 230, 235, 255), (150, 90, 200, 255), (240, 210, 110, 255)]
bg_t = (26, 34, 36, 255)
for idx, t_key in enumerate(talentos_txt.keys()):
    m = re.search(r'\b' + t_key + r'\s*\(\s*(\d+)', talents_java)
    if not m: continue
    n = int(m.group(1))
    im = Image.new('RGBA', (16, 16), bg_t)
    d = ImageDraw.Draw(im)
    col = pal[idx % len(pal)]
    if idx % 4 == 0: d.rectangle((6, 3, 9, 12), fill=col); d.rectangle((3, 6, 12, 9), fill=col)
    elif idx % 4 == 1: d.polygon([(3, 5), (13, 8), (3, 11)], fill=(230, 225, 215, 255)); d.point((6, 7), fill=(20, 20, 20, 255))
    elif idx % 4 == 2: d.rectangle((6, 2, 9, 5), fill=(220, 220, 220, 255)); d.ellipse((4, 5, 11, 13), fill=col)
    else: d.ellipse((4, 3, 11, 10), fill=col); d.rectangle((5, 10, 10, 13), fill=col)
    sheet.paste(im, ((n % cols) * 16, (n // cols) * 16))
sheet.save(t_icons_path)

# 8. JEFE PISO 5: NOSK (Sprite 11 frames, Bestiario y Dialogos)
goo_path = assets + 'sprites/goo.png'
if os.path.exists(goo_path):
    orig_goo = Image.open(goo_path).convert('RGBA')
    fw, fh = orig_goo.width // 11, orig_goo.height
    nosk_sheet = Image.new('RGBA', (fw * 11, fh), (0, 0, 0, 0))
    K, W, G, O1, O2 = (15, 15, 20, 255), (240, 240, 245, 255), (185, 190, 200, 255), (255, 130, 20, 255), (255, 210, 60, 255)
    for i in range(11):
        fr = Image.new('RGBA', (fw, fh), (0, 0, 0, 0))
        d = ImageDraw.Draw(fr)
        cx, cy = fw // 2, fh // 2 + 2
        if i == 0:
            d.ellipse((cx - 4, cy - 3, cx + 4, cy + 4), fill=W, outline=K)
            d.line((cx - 3, cy - 3, cx - 3, cy - 6), fill=W, width=1)
            d.line((cx + 3, cy - 3, cx + 3, cy - 6), fill=W, width=1)
            d.point([(cx - 2, cy), (cx + 2, cy)], fill=K)
            d.rectangle((cx - 3, cy + 4, cx + 3, cy + 7), fill=K)
        elif i in (1, 2, 3, 4, 5):
            swell = i - 1
            for sx in (-1, 1):
                d.line((cx + 5*sx, cy + 2, cx + (8 + i%2)*sx, cy + 7), fill=K, width=1)
                d.line((cx + 4*sx, cy + 3, cx + 6*sx, cy + 7), fill=K, width=1)
            d.ellipse((cx - 3 - swell, cy - 4 - swell, cx + 6 + swell, cy + 4), fill=O1, outline=K)
            d.ellipse((cx - 1, cy - 2 - swell//2, cx + 3 + swell//2, cy + 1), fill=O2)
            d.ellipse((cx - 7, cy - 1, cx - 1, cy + 5), fill=W, outline=K)
            d.line((cx - 6, cy - 1, cx - 7, cy - 4), fill=W, width=1)
            d.line((cx - 3, cy - 1, cx - 3, cy - 4), fill=W, width=1)
            d.point([(cx - 5, cy + 2), (cx - 3, cy + 2)], fill=K)
        elif i in (6, 7):
            d.ellipse((cx - 7, cy + 3, cx + 7, cy + 7), fill=O1)
            d.line((cx - 6, cy + 4, cx - 8, cy + 1), fill=K, width=1)
            d.line((cx + 6, cy + 4, cx + 8, cy + 1), fill=K, width=1)
            d.rectangle((cx - 5, cy + 3, cx - 1, cy + 6), fill=G)
        else:
            dy = -2 if i == 9 else 0
            for sx in (-1, 1): d.line((cx + 5*sx, cy + 2 + dy, cx + 8*sx, cy + 6 + dy), fill=K, width=1)
            d.ellipse((cx - 2, cy - 3 + dy, cx + 6, cy + 4 + dy), fill=O1, outline=K)
            d.ellipse((cx - 7, cy - 1 + dy, cx - 1, cy + 5 + dy), fill=W, outline=K)
            d.point([(cx - 5, cy + 2 + dy), (cx - 3, cy + 2 + dy)], fill=K)
        nosk_sheet.paste(fr, (i * fw, 0))
    nosk_sheet.save(goo_path)

nosk_txt = {
    'name': 'Nosk',
    'desc': 'Una aberracion cambiaformas surgida de las profundidades mas oscuras. En la penumbra de las alcantarillas adopta la silueta de un viajero perdido para atraer a sus presas antes de quebrar sus extremidades y revelar su monstruosa forma aracnida.\\n\\nSu abdomen palpita con una infeccion naranja incandescente. Si ves que empieza a hincharse y brillar con furia, alejate de inmediato antes de que libere una explosion corrosiva.',
    'notice': 'Una figura familiar con mascara blanca te observa en silencio desde la oscuridad... ¡de pronto sus extremidades se quiebran con un crujido!',
    'pumpup': '¡El abdomen naranja de Nosk palpita con furia y amenaza con estallar!',
    'defeated': 'Las patas aracnidas se pliegan sin vida mientras la infeccion naranja se derrama por las piedras...'
}
for fname in ['actors.properties', 'actors_es.properties']:
    fpath = assets + 'messages/actors/' + fname
    s = open(fpath, encoding='utf-8').read()
    for k, v in nosk_txt.items():
        s = re.sub(r'(?m)^actors\.mobs\.goo\.' + k + r'=.*$', f'actors.mobs.goo.{k}={v}', s)
    open(fpath, 'w', encoding='utf-8').write(s)

for fpath in glob.glob(assets + 'messages/**/*_es.properties', recursive=True):
    open(fpath, 'w', encoding='utf-8').write(open(fpath, encoding='utf-8').read().replace('gota de Gú', 'gota de infección').replace('Gota de Gú', 'Gota de infección'))

print("Mod completo del Doctor de la Plaga y Nosk aplicado con exito!")
# 9. GARANTIZAR TEXTOS DEL MOD EN ESPANOL (Tanto en _es.properties como en base .properties)
mapa_claves = {
    'actors.hero.heroclass.cleric.name': 'Doctor de la Plaga',
    'actors.hero.herosubclass.priest.name': 'Alquimista de la Peste',
    'actors.hero.herosubclass.paladin.name': 'Cirujano de Campo',
    'actors.hero.spells.guidinglight.name': 'Diagnostico',
    'actors.hero.spells.guidinglight.desc': 'Marca a un enemigo con la Pestilencia. Si muere marcado, se levantara como un Sujeto Curado temporal que pierde salud cada turno.',
    'actors.hero.spells.smite.name': 'Incision',
    'actors.hero.spells.smite.desc': 'Realiza un corte quirurgico que inflige dano adicional y aplica veneno y sangrado al objetivo.',
    'actors.hero.spells.shieldoflight.name': 'Bata Quirurgica',
    'actors.hero.spells.shieldoflight.desc': 'Aplica un tratamiento defensivo que otorga escudo protector e inmunidad temporal a gases toxicos.',
    'actors.hero.spells.holylance.name': 'Jeringa Letal',
    'actors.hero.armorability.ascendedform.name': 'Forma Pestilente',
    'actors.hero.armorability.trinity.name': 'Sintesis Alquimica',
    'actors.hero.armorability.powerofmany.name': 'Legion de Curados',
    'actors.buffs.curedsubject.name': 'Sujeto Curado',
    'actors.buffs.curedsubject.desc': 'Reanimado mediante cirugia rudimentaria. Lucha por el Doctor pero pierde salud cada turno hasta colapsar.',
    'actors.buffs.curedsubject.collapsed': 'El sujeto curado colapsa y deja de moverse.'
}

for t_key, (tit, desc) in talentos_txt.items():
    k = 'actors.hero.talent.' + t_key.lower()
    mapa_claves[k + '.title'] = tit
    mapa_claves[k + '.desc'] = desc

for k, v in nosk_txt.items():
    mapa_claves['actors.mobs.goo.' + k] = v

for fname in ['actors.properties', 'actors_es.properties']:
    fpath = assets + 'messages/actors/' + fname
    if not os.path.exists(fpath):
        continue
    lineas = open(fpath, encoding='utf-8', errors='replace').read().splitlines()
    nuevas = []
    vistas = set()
    for l in lineas:
        clave, sep, val = l.partition('=')
        if sep and clave in mapa_claves:
            nuevas.append(f'{clave}={mapa_claves[clave]}')
            vistas.add(clave)
        else:
            nuevas.append(l)
    for clave, val in mapa_claves.items():
        if clave not in vistas:
            nuevas.append(f'{clave}={val}')
    open(fpath, 'w', encoding='utf-8').write('\n'.join(nuevas) + '\n')

mapa_items = {
    'items.artifacts.holytome.name': 'Diario de Investigacion',
    'items.artifacts.holytome.desc': 'Un cuaderno de cuero oscuro lleno de diagramas anatomicos y formulas para curar la Pestilencia.',
    'items.weapon.melee.plaguescalpel.name': 'Bisturi de la Peste',
    'items.weapon.melee.plaguescalpel.desc': 'Un afilado bisturi quirurgico banado en agentes toxicos. Tiene probabilidad de envenenar al enemigo con cada corte.'
}

for fname in ['items.properties', 'items_es.properties']:
    fpath = assets + 'messages/items/' + fname
    if not os.path.exists(fpath):
        continue
    lineas = open(fpath, encoding='utf-8', errors='replace').read().splitlines()
    nuevas = []
    vistas = set()
    for l in lineas:
        clave, sep, val = l.partition('=')
        if sep and clave in mapa_items:
            nuevas.append(f'{clave}={mapa_items[clave]}')
            vistas.add(clave)
        else:
            nuevas.append(l)
    for clave, val in mapa_items.items():
        if clave not in vistas:
            nuevas.append(f'{clave}={val}')
    open(fpath, 'w', encoding='utf-8').write('\n'.join(nuevas) + '\n')

print("Parche 9 aplicado: todos los textos del mod garantizados!")
