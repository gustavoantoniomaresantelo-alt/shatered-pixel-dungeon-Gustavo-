import re, glob, os
from PIL import Image, ImageDraw

root = 'core/src/main/java/'
base = root + 'com/shatteredpixel/shatteredpixeldungeon/'
assets = 'core/src/main/assets/'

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
    'STASIS': ('Criopreservacion', 'Suspende temporalmente a un sujeto curado para evitar que pierda salud.')
}

for fname in ['actors.properties', 'actors_es.properties']:
    fpath = assets + 'messages/actors/' + fname
    s = open(fpath, encoding='utf-8').read()
    for t_key, (tit, desc) in talentos_txt.items():
        k = 'actors.hero.talent.' + t_key.lower()
        s = re.sub(r'(?m)^' + re.escape(k + '.title') + r'=.*$', f'{k}.title={tit}', s)
        s = re.sub(r'(?m)^' + re.escape(k + '.desc') + r'=.*$', f'{k}.desc={desc}', s)
    if fname.endswith('_es.properties'):
        reemplazos = [
            (r'(?m)^actors\.hero\.heroclass\.cleric\.name=.*$', 'actors.hero.heroclass.cleric.name=Doctor de la Plaga'),
            (r'(?m)^actors\.hero\.heroclass\.cleric\.desc=.*$', 'actors.hero.heroclass.cleric.desc=Un misterioso cirujano envuelto en tunicas oscuras que descendio a la mazmorra para erradicar La Gran Pestilencia.\\n\\nUsa su Diario de Investigacion para diagnosticar enemigos, envenenar salas y reanimar sujetos derrotados como aliados temporales.'),
            (r'(?m)^actors\.hero\.herosubclass\.priest\.name=.*$', 'actors.hero.herosubclass.priest.name=Alquimista de la Peste'),
            (r'(?m)^actors\.hero\.herosubclass\.paladin\.name=.*$', 'actors.hero.herosubclass.paladin.name=Cirujano de Campo'),
            (r'(?m)^actors\.hero\.spells\.guidinglight\.name=.*$', 'actors.hero.spells.guidinglight.name=Diagnostico'),
            (r'(?m)^actors\.hero\.spells\.guidinglight\.desc=.*$', 'actors.hero.spells.guidinglight.desc=Marca a un enemigo con la Pestilencia. Si muere marcado, se levantara como un Sujeto Curado temporal que pierde salud cada turno.'),
            (r'(?m)^actors\.hero\.spells\.holylance\.name=.*$', 'actors.hero.spells.holylance.name=Jeringa Letal'),
            (r'(?m)^actors\.hero\.spells\.smite\.name=.*$', 'actors.hero.spells.smite.name=Incision'),
            (r'(?m)^actors\.hero\.spells\.shieldoflight\.name=.*$', 'actors.hero.spells.shieldoflight.name=Bata Quirurgica')
        ]
        for pat, rep in reemplazos:
            s = re.sub(pat, rep, s)
    open(fpath, 'w', encoding='utf-8').write(s)

for fname in ['buffs.properties', 'buffs_es.properties']:
    fpath = assets + 'messages/buffs/' + fname
    s = open(fpath, encoding='utf-8').read()
    s += '\nactors.buffs.curedsubject.name=Sujeto Curado\nactors.buffs.curedsubject.desc=Reanimado mediante cirugia rudimentaria. Lucha por el Doctor pero pierde salud cada turno hasta colapsar.\nactors.buffs.curedsubject.collapsed=El sujeto curado colapsa y deja de moverse.\n'
    open(fpath, 'w', encoding='utf-8').write(s)

for fname in ['items.properties', 'items_es.properties']:
    fpath = assets + 'messages/items/' + fname
    s = open(fpath, encoding='utf-8').read()
    if fname.endswith('_es.properties'):
        s = re.sub(r'(?m)^items\.artifacts\.holytome\.name=.*$', 'items.artifacts.holytome.name=Diario de Investigacion', s)
        s = re.sub(r'(?m)^items\.artifacts\.holytome\.desc=.*$', 'items.artifacts.holytome.desc=Un cuaderno de cuero oscuro lleno de diagramas anatomicos y formulas para curar la Pestilencia.', s)
    open(fpath, 'w', encoding='utf-8').write(s)

cleric_sprite_path = assets + 'sprites/cleric.png'
if os.path.exists(cleric_sprite_path):
    sp = Image.open(cleric_sprite_path).convert('RGBA')
    px = sp.load()
    for y in range(sp.height):
        for x in range(sp.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if r > 140 and g > 90 and b < 130 and (y % 15) < 7:
                if (x % 12) >= 5 and (y % 15) >= 3:
                    px[x, y] = (235, 232, 225, a)
                else:
                    px[x, y] = (28, 30, 36, a)
            elif b > r + 15 or (r > 180 and g > 180 and b > 180):
                lum = (r + g + b) // 3
                px[x, y] = (max(22, lum // 4), max(24, lum // 4), max(28, lum // 3), a)
            elif r > 160 and g > 120 and b < 80:
                px[x, y] = (60, 145, 85, a)
    sp.save(cleric_sprite_path)

for splash_path in glob.glob(assets + '**/cleric*', recursive=True):
    if 'splash' in splash_path.lower():
        im = Image.open(splash_path).convert('RGB')
        p = im.load()
        W, H = im.size
        for y in range(H):
            for x in range(W):
                r, g, b = p[x, y]
                g_val = int((r + g + b) / 3)
                p[x, y] = (int(g_val * 0.25), int(g_val * 0.35), int(g_val * 0.32))
        d = ImageDraw.Draw(im)
        cx, cy = W // 2, int(H * 0.35)
        rad = int(min(W, H) * 0.16)
        d.ellipse((cx - rad, cy - rad, cx + rad, cy + int(rad * 1.2)), fill=(22, 24, 30), outline=(10, 10, 12))
        d.ellipse((cx - int(rad * 0.7), cy - int(rad * 0.6), cx + int(rad * 0.7), cy + int(rad * 0.7)), fill=(225, 220, 205))
        d.polygon([(cx, cy), (cx + int(rad * 1.25), cy + int(rad * 0.6)), (cx - int(rad * 0.1), cy + int(rad * 0.55))], fill=(210, 205, 190), outline=(15, 15, 18))
        d.ellipse((cx - int(rad * 0.4), cy - int(rad * 0.2), cx - int(rad * 0.15), cy + int(rad * 0.05)), fill=(20, 20, 20))
        d.ellipse((cx + int(rad * 0.1), cy - int(rad * 0.2), cx + int(rad * 0.35), cy + int(rad * 0.05)), fill=(20, 20, 20))
        im.save(splash_path, quality=95)

t_icons_path = assets + 'interfaces/talent_icons.png'
talents_java = open(base + 'actors/hero/Talent.java', encoding='utf-8').read()
sheet = Image.open(t_icons_path).convert('RGBA')
cols = sheet.width // 16
pal = [(220, 50, 60, 255), (100, 210, 90, 255), (230, 230, 235, 255), (150, 90, 200, 255), (240, 210, 110, 255)]
bg_t = (26, 34, 36, 255)

for idx, t_key in enumerate(talentos_txt.keys()):
    m = re.search(r'\b' + t_key + r'\s*\(\s*(\d+)', talents_java)
    if not m:
        continue
    n = int(m.group(1))
    im = Image.new('RGBA', (16, 16), bg_t)
    d = ImageDraw.Draw(im)
    col = pal[idx % len(pal)]
    if idx % 4 == 0:
        d.rectangle((6, 3, 9, 12), fill=col)
        d.rectangle((3, 6, 12, 9), fill=col)
    elif idx % 4 == 1:
        d.polygon([(3, 5), (13, 8), (3, 11)], fill=(230, 225, 215, 255))
        d.point((6, 7), fill=(20, 20, 20, 255))
    elif idx % 4 == 2:
        d.rectangle((6, 2, 9, 5), fill=(220, 220, 220, 255))
        d.ellipse((4, 5, 11, 13), fill=col)
    else:
        d.ellipse((4, 3, 11, 10), fill=col)
        d.rectangle((5, 10, 10, 13), fill=col)
    sheet.paste(im, ((n % cols) * 16, (n // cols) * 16))

sheet.save(t_icons_path)
print("Parche del Doctor de la Plaga aplicado con exito!")
