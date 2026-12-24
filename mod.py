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
    s += '\nactors.buffs.curedsubject.name=Sujeto Curado\nactors.buffs.curedsubject.desc=Reanimado mediante cirugia rudimentaria. Lucha por el Doctor pero pierde salud cada turno hasta colapsar.\nactors.buffs.curedsubject.collapsed=El sujeto curado colapsa y deja de moverse.\n'
    open(fpath, 'w', encoding='utf-8').write(s)

for fpath in glob.glob(assets + 'messages/**/*_es.properties', recursive=True):
    s = open(fpath, encoding='utf-8').read()
    s = s.replace('Clérigo', 'Doctor de la Plaga').replace('clérigo', 'Doctor de la Plaga')
    s = s.replace('Tomo Sagrado', 'Diario de Investigacion').replace('tomo sagrado', 'Diario de Investigacion')
    s = s.replace('Luz Guía', 'Diagnostico').replace('Lanza Sagrada', 'Jeringa Letal')
    s = s.replace('Escudo de Luz', 'Bata Quirurgica').replace('Sacerdote', 'Alquimista de la Peste').replace('Paladín', 'Cirujano de Campo')
    open(fpath, 'w', encoding='utf-8').write(s)

cleric_sprite_path = assets + 'sprites/cleric.png'
for img_file in glob.glob('*.jpg') + glob.glob('*.jpeg') + glob.glob('*.png'):
    im_test = Image.open(img_file)
    w, h = im_test.size
    if w > h * 1.5:
        sp = im_test.convert('RGBA').resize((256, 128), Image.NEAREST)
        px = sp.load()
        for y in range(128):
            for x in range(256):
                if max(px[x, y][:3]) < 15:
                    px[x, y] = (0, 0, 0, 0)
        sp.save(cleric_sprite_path)
    elif h > w:
        nueva_portada = im_test.convert('RGB')
        for splash_path in glob.glob(assets + '**/cleric*', recursive=True):
            if 'splash' in splash_path.lower():
                orig = Image.open(splash_path)
                W, H = orig.size
                ratio_orig = W / H
                ratio_nueva = nueva_portada.width / nueva_portada.height
                if ratio_nueva > ratio_orig:
                    nw = int(nueva_portada.height * ratio_orig)
                    left = (nueva_portada.width - nw) // 2
                    crop = nueva_portada.crop((left, 0, left + nw, nueva_portada.height))
                else:
                    nh = int(nueva_portada.width / ratio_orig)
                    top = (nueva_portada.height - nh) // 2
                    crop = nueva_portada.crop((0, top, nueva_portada.width, top + nh))
                final_splash = crop.resize((W, H), Image.LANCZOS)
                if splash_path.lower().endswith('.png'):
                    final_splash.save(splash_path)
                else:
                    final_splash.save(splash_path, quality=95)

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
print("Doctor de la Plaga completo listo!")
# 4. CAMBIAR TEXTO DE LA VENTANA DEL DIARIO E ICONOS DE HECHIZOS
for fpath in glob.glob(assets + 'messages/**/*_es.properties', recursive=True):
    s = open(fpath, encoding='utf-8').read()
    s = s.replace('Usar un hechizo', 'Consultar el Diario')
    s = s.replace('Selecciona un hechizo para usarlo, mantén presionado para asignar un hechizo a uso rápido, o presiona el botón de información para cambiar al modo de detalles.', 'Selecciona una formula quirurgica para aplicarla, manten presionado para asignarla a acceso rapido, o toca el boton de informacion para ver detalles.')
    s = s.replace('hechizo', 'formula').replace('Hechizo', 'Formula')
    open(fpath, 'w', encoding='utf-8').write(s)

# Cambiar el color del icono del Tomo Sagrado (de dorado a libro oscuro/verde toxico)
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
            if r > 150 and g > 100 and b < 90:
                px[x, y] = (75, 195, 95, a) # Simbolo verde pestilencia
            else:
                lum = (r + g + b) // 3
                px[x, y] = (max(25, lum // 3), max(25, lum // 3), max(32, lum // 2), a) # Pasta oscura
    sh.save(items_img)

# Recolorear los iconos de los hechizos del Clerigo (de azul/amarillo a verde toxico/carmesi oscuro)
for spell_png in glob.glob(assets + 'interfaces/*spell*', recursive=True):
    sp_im = Image.open(spell_png).convert('RGBA')
    px = sp_im.load()
    for y in range(sp_im.height):
        for x in range(sp_im.width):
            r, g, b, a = px[x, y]
            if a == 0: continue
            if r > 180 and g > 160 and b < 80:
                px[x, y] = (90, 220, 100, a) # Bordes y simbolos en verde toxico
            elif b > r + 20:
                px[x, y] = (32, 26, 38, a)   # Fondo oscuro de pestilencia
    sp_im.save(spell_png)

print("Ventana del Diario e iconos de formulas actualizados!")
# 5. ARMA PROPIA EXCLUSIVA: BISTURI DE LA PESTE (sin reemplazar armas existentes)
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
    "        if (Random.Int(4) == 0) {",
    "            Buff.affect(defender, Poison.class).set(2 + buffedLvl());",
    "        }",
    "        return super.proc(attacker, defender, damage);",
    "    }",
    "}"
]
with open(base + 'items/weapon/melee/PlagueScalpel.java', 'w', encoding='utf-8') as f:
    f.write('\n'.join(scalpel_java))

# Asignar el Bisturi de la Peste como arma inicial del Clerigo/Doctor en HeroClass.java
hc_path = base + 'actors/hero/HeroClass.java'
hc = open(hc_path, encoding='utf-8').read()
hc = hc.replace('Cudgel', 'PlagueScalpel')
open(hc_path, 'w', encoding='utf-8').write(hc)

# Agregar nombre y descripcion del Bisturi en items_es.properties y items.properties
for fname in ['items.properties', 'items_es.properties']:
    fpath = assets + 'messages/items/' + fname
    s = open(fpath, encoding='utf-8').read()
    s += '\nitems.weapon.melee.plaguescalpel.name=Bisturi de la Peste\n'
    s += 'items.weapon.melee.plaguescalpel.desc=Un afilado bisturi quirurgico banado en agentes toxicos. Tiene probabilidad de envenenar al enemigo con cada corte.\n'
    open(fpath, 'w', encoding='utf-8').write(s)

# Dibujar el sprite propio del Bisturi en el hueco de SOMETHING en items.png
if 'SOMETHING' in env and os.path.exists(items_img):
    sh = Image.open(items_img).convert('RGBA')
    n = env['SOMETHING']
    ox, oy = (n % 16) * 16, (n // 16) * 16
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Mango oscuro (abajo izquierda)
    d.line((3, 12, 8, 7), fill=(45, 48, 56, 255), width=2)
    # Hoja metalica afilada (arriba derecha)
    d.polygon([(8, 7), (13, 2), (12, 5), (9, 8)], fill=(225, 232, 240, 255))
    # Gota/filo verde toxico en la punta
    d.point((13, 2), fill=(80, 230, 95, 255))
    d.point((12, 3), fill=(80, 230, 95, 255))
    sh.paste(im, (ox, oy))
    sh.save(items_img)

print("Bisturi de la Peste creado y equipado al Doctor!")
# 6. CORREGIR GENERO A "USAR UNA FORMULA" Y RECOLOREAR ICONOS DE FORMULAS
for fpath in glob.glob(assets + 'messages/**/*_es.properties', recursive=True):
    s = open(fpath, encoding='utf-8').read()
    s = s.replace('Usar un formula', 'Usar una fórmula').replace('usar un formula', 'usar una fórmula')
    open(fpath, 'w', encoding='utf-8').write(s)

for png_path in glob.glob(assets + '**/*.png', recursive=True):
    nombre = os.path.basename(png_path).lower()
    if 'spell' in nombre or 'icon' in nombre:
        if 'talent' in nombre or 'buff' in nombre:
            continue
        im = Image.open(png_path).convert('RGBA')
        px = im.load()
        modificado = False
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a == 0:
                    continue
                if r > 180 and g > 150 and b < 80:
                    px[x, y] = (85, 225, 95, a)
                    modificado = True
                elif b > 130 and r < 80 and g < 110:
                    px[x, y] = (34, 28, 42, a)
                    modificado = True
        if modificado:
            im.save(png_path)

print("Texto 'Usar una formula' e iconos verdes listos!")
# 7. MEJORAR SPRITE DEL BISTURI Y REGISTRARLO EN EL DIARIO (Generator.java)
if 'SOMETHING' in env and os.path.exists(items_img):
    sh = Image.open(items_img).convert('RGBA')
    n = env['SOMETHING']
    ox, oy = (n % 16) * 16, (n // 16) * 16
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Contorno oscuro/metálico para que resalte en cualquier fondo
    d.line((2, 13, 8, 7), fill=(160, 170, 185, 255), width=3)
    d.line((3, 12, 7, 8), fill=(55, 60, 70, 255), width=1)
    # Hoja quirúrgica curva bien visible (plateado brillante)
    d.polygon([(8, 7), (13, 2), (14, 3), (12, 6), (9, 8)], fill=(245, 248, 255, 255))
    # Filo verde tóxico brillante
    d.line((11, 5, 13, 2), fill=(70, 245, 95, 255), width=1)
    d.point((14, 3), fill=(70, 245, 95, 255))
    sh.paste(im, (ox, oy))
    sh.save(items_img)

# Registrar PlagueScalpel en Generator.java (WEP_T1) para que aparezca en el Diario
gen_path = base + 'items/Generator.java'
gs = open(gen_path, encoding='utf-8').read()
if 'PlagueScalpel' not in gs:
    gs, n = re.subn(
        r'(Cudgel\.class\s*,)',
        r'\1 com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.PlagueScalpel.class,',
        gs,
        count=1
    )
    if n == 1:
        # Agregar probabilidad 0 junto a Cudgel para que salga en el catalogo pero no en cofres normales
        gs = re.sub(r'(WEP_T1\.probs\s*=\s*new\s*float\[\]\s*\{[^}]*)\}', r'\1, 0 }', gs, count=1)
    open(gen_path, 'w', encoding='utf-8').write(gs)

print("Bisturi mejorado y registrado en el Diario!")
# 8. PARCHE DE ACTUALIZACION (Hotfix): Nuevos iconos, mecanicas de formulas y arreglo de alerta enemiga
import subprocess

# Restaurar icons.png original para que la alerta (!) de los enemigos vuelva a ser amarilla
for ic_path in glob.glob(assets + '**/icons.png', recursive=True):
    subprocess.run(['git', 'checkout', '--', ic_path], check=False)

for fpath in glob.glob(assets + 'messages/**/*_es.properties', recursive=True):
    s = open(fpath, encoding='utf-8').read()
    s = s.replace('Usar un formula', 'Usar una fórmula').replace('usar un formula', 'usar una fórmula')
    s = re.sub(r'(?m)^actors\.hero\.spells\.smite\.desc=.*$', 'actors.hero.spells.smite.desc=Realiza un corte quirurgico que inflige dano adicional y aplica veneno y sangrado al objetivo.', s)
    s = re.sub(r'(?m)^actors\.hero\.spells\.shieldoflight\.desc=.*$', 'actors.hero.spells.shieldoflight.desc=Aplica un tratamiento defensivo que otorga escudo protector e inmunidad temporal a gases toxicos.', s)
    open(fpath, 'w', encoding='utf-8').write(s)

# Dibujar los 3 iconos propios de las formulas en spell_icons.png
spell_sheet_java = open(root + 'com/shatteredpixel/shatteredpixeldungeon/ui/SpellSprite.java', encoding='utf-8').read()
for png_path in glob.glob(assets + '**/*spell*.png', recursive=True):
    im = Image.open(png_path).convert('RGBA')
    cols = im.width // 16
    for idx, sp_name in enumerate(['GUIDING_LIGHT', 'SMITE', 'SHIELD_OF_LIGHT']):
        m = re.search(r'\b' + sp_name + r'\s*=\s*(\d+)', spell_sheet_java)
        if not m:
            continue
        n = int(m.group(1))
        ic = Image.new('RGBA', (16, 16), (26, 22, 34, 255))
        d = ImageDraw.Draw(ic)
        d.rectangle((0, 0, 15, 15), outline=(85, 225, 95, 255))
        if idx == 0:
            # Icono 1: Mascara de pico blanca (Diagnostico)
            d.ellipse((3, 3, 10, 11), fill=(235, 232, 225, 255))
            d.polygon([(8, 6), (14, 11), (6, 11)], fill=(220, 215, 205, 255))
            d.point((6, 6), fill=(60, 235, 85, 255))
        elif idx == 1:
            # Icono 2: Jeringa / Bisturi toxico (Incision)
            d.line((3, 12, 10, 5), fill=(85, 225, 95, 255), width=3)
            d.line((10, 5, 13, 2), fill=(240, 245, 255, 255), width=1)
            d.line((2, 13, 5, 10), fill=(200, 205, 215, 255), width=1)
        else:
            # Icono 3: Frasco de boticario con cruz (Bata Quirurgica)
            d.rectangle((6, 2, 9, 4), fill=(220, 220, 225, 255))
            d.rectangle((4, 5, 11, 13), fill=(55, 155, 75, 255), outline=(210, 220, 215, 255))
            d.line((7, 7, 7, 11), fill=(240, 245, 240, 255), width=1)
            d.line((6, 9, 9, 9), fill=(240, 245, 240, 255), width=1)
        im.paste(ic, ((n % cols) * 16, (n // cols) * 16))
    im.save(png_path)

# Efecto de Incision (Smite.java): Veneno + Sangrado
smite_path = base + 'actors/hero/spells/Smite.java'
if os.path.exists(smite_path):
    ss = open(smite_path, encoding='utf-8').read()
    efecto_smite = (
        "\n        com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff.affect(enemy, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison.class).set(4);"
        "\n        com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff.affect(enemy, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding.class).set(3);\n"
    )
    ss = re.sub(r'(public static int bonusDamage\s*\([^)]*\)\s*\{)', r'\1' + efecto_smite, ss, count=1)
    open(smite_path, 'w', encoding='utf-8').write(ss)

# Efecto de Bata Quirurgica (ShieldOfLight.java): Inmunidad a gases toxicos
shield_path = base + 'actors/hero/spells/ShieldOfLight.java'
if os.path.exists(shield_path):
    shs = open(shield_path, encoding='utf-8').read()
    efecto_shield = (
        "\n        com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff.prolong(hero, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.BlobImmunity.class, 10f);\n"
    )
    shs = re.sub(r'(public void onCast\s*\([^)]*\)\s*\{)', r'\1' + efecto_shield, shs, count=1)
    open(shield_path, 'w', encoding='utf-8').write(shs)

print("Parche 8 aplicado: nuevos iconos, mecanicas y alerta amarilla restaurada!")
# 9. PARCHE COMPLETO DE SUBCLASES, HABILIDADES DE ARMADURA Y TALENTOS RESTANTES
for fpath in glob.glob(assets + 'messages/**/*_es.properties', recursive=True):
    s = open(fpath, encoding='utf-8').read()
    # Arreglar genero de "formula"
    s = s.replace('nuevos formulas', 'nuevas fórmulas').replace('mejorados formulas', 'mejoradas fórmulas')
    s = s.replace('el formula', 'la fórmula').replace('otros formulas', 'otras fórmulas')
    s = s.replace('cualquier formula', 'cualquier fórmula').replace('sus formulas', 'sus fórmulas')
    
    # Subclases: titulos y referencias internas
    s = re.sub(r'(?m)^actors\.hero\.herosubclass\.priest\.name=.*$', 'actors.hero.herosubclass.priest.name=Alquimista de la Peste', s)
    s = re.sub(r'(?m)^actors\.hero\.herosubclass\.paladin\.name=.*$', 'actors.hero.herosubclass.paladin.name=Cirujano de Campo', s)
    s = s.replace('luz guía', 'Diagnóstico').replace('iluminación', 'infección').replace('iluminado', 'infectado')
    s = s.replace('Resplandor', 'Brote Epidémico').replace('Castigo', 'Incisión')
    s = s.replace('Arma Divina', 'Filo Séptico').replace('Protección Divina', 'Blindaje Biológico')
    s = s.replace('protección divina', 'blindaje biológico').replace('energía sagrada', 'miasma oscuro')
    s = s.replace('forma radiante', 'forma pestilente')

    # Habilidades de Armadura (Corona de Rey Enano)
    s = s.replace('Forma ascendida', 'Forma Pestilente').replace('forma ascendida', 'forma pestilente')
    s = s.replace('Trinidad', 'Síntesis Alquímica').replace('trinidad', 'síntesis alquímica')
    s = s.replace('Poder de muchos', 'Legión de Curados').replace('poder de muchos', 'legión de curados')
    open(fpath, 'w', encoding='utf-8').write(s)

# Redibujar los iconos restantes de Nivel 3 y Nivel 4 en talent_icons.png
extras_talentos = {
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
    for t_key, (tit, desc) in extras_talentos.items():
        k = 'actors.hero.talent.' + t_key.lower()
        s = re.sub(r'(?m)^' + re.escape(k + '.title') + r'=.*$', f'{k}.title={tit}', s)
        s = re.sub(r'(?m)^' + re.escape(k + '.desc') + r'=.*$', f'{k}.desc={desc}', s)
    open(fpath, 'w', encoding='utf-8').write(s)

t_icons_path = assets + 'interfaces/talent_icons.png'
talents_java = open(base + 'actors/hero/Talent.java', encoding='utf-8').read()
sheet = Image.open(t_icons_path).convert('RGBA')
cols = sheet.width // 16
bg_t = (26, 34, 36, 255)

for idx, t_key in enumerate(extras_talentos.keys()):
    m = re.search(r'\b' + t_key + r'\s*\(\s*(\d+)', talents_java)
    if not m:
        continue
    n = int(m.group(1))
    im = Image.new('RGBA', (16, 16), bg_t)
    d = ImageDraw.Draw(im)
    if idx == 0:
        d.ellipse((4, 4, 11, 11), outline=(90, 225, 100, 255), width=2)
    elif idx == 1:
        d.polygon([(3, 3), (12, 3), (11, 10), (8, 13), (4, 10)], fill=(220, 225, 230, 255))
    elif idx == 2:
        d.ellipse((4, 3, 11, 10), fill=(235, 232, 225, 255))
        d.polygon([(8, 6), (14, 10), (6, 10)], fill=(220, 215, 205, 255))
    elif idx == 3:
        d.line((3, 12, 12, 3), fill=(220, 50, 60, 255), width=3)
    elif idx == 4:
        d.ellipse((3, 5, 12, 11), fill=(90, 225, 100, 255))
    else:
        d.rectangle((5, 3, 10, 12), fill=(160, 95, 210, 255))
    sheet.paste(im, ((n % cols) * 16, (n // cols) * 16))

sheet.save(t_icons_path)
print("Parche 9 aplicado: subclases, habilidades finales e iconos listos!")
# 10. PARCHE DE FICHA DE INICIO DEL DOCTOR DE LA PLAGA
for fpath in glob.glob(assets + 'messages/**/*_es.properties', recursive=True):
    s = open(fpath, encoding='utf-8').read()
    s = s.replace('varios formulas', 'varias fórmulas')
    s = s.replace('un garrote', 'un Bisturí de la Peste')
    open(fpath, 'w', encoding='utf-8').write(s)

print("Parche 10 aplicado: ficha de inicio corregida!")
