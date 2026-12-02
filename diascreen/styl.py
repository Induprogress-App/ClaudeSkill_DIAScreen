# -*- coding: utf-8 -*-
"""Nowy styl ekranow DIAScreen (granat + szarosci, zaokraglenia, piktogramy) - rozszerzenie dpa_tool.py.

Uzycie (KAT = katalog po `dpa_tool.py decode`):
  python styl.py recolor KAT [--palette=PLIK.json]   kolory wg roli elementu (tlo, panel, pole, tekst, przycisk)
  python styl.py round KAT [--radius=16]              zaokraglenie prostokatow (Style + RoundRadius)
  python styl.py pills KAT [--radius=14] [--icons=PLIK.json]
                                                      przyciski / multistate z tlem: tlo = zaokraglona pigulka (PNG
                                                      z przezroczystoscia, Style=32771) w kolorze stanu; czeste napisy
                                                      (ZAPISZ, POWROT, START ...) zastapione piktogramem
  python styl.py all KAT                              recolor + round + pills
Paleta domyslna: PALETTE nizej (nadpisanie: JSON {"bg": "#0A1F33", ...}).
Ikony: font Segoe Fluent Icons (C:/Windows/Fonts/SegoeIcons.ttf), mapa napis -> kod znaku ICONS (nadpisanie: JSON).
"""
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dpa_tool as d  # noqa: E402

PALETTE = {
    "bg": "#0A1F33", "panel": "#12395A", "surface": "#164B73", "raised": "#2A5C85", "graphite": "#3A4652",
    "gray": "#B4B4B4", "light": "#E4E7EA", "text": "#F2F5F8", "ink": "#0A1F33",
    "accent": "#FF8A1F", "ok": "#2BD39A", "bad": "#FF4D5E", "warn": "#FFB547",
}

# napis (bez znakow nowej linii i polskich liter, wielkie) -> kod znaku Segoe Fluent Icons
ICONS = {
    "ZAPISZ": 0xE74E, "POWROT": 0xE72B, "STOP": 0xE71A, "START PRACY": 0xE768, "START": 0xE768, "PAUZA": 0xE769,
    "WYCZYSC": 0xE894, "CZYSC": 0xE894, "CZYSC PROGRAM": 0xE74D, "ZAKONCZ": 0xE8FB, "KONIEC": 0xE8FB, "OK": 0xE8FB,
    "USTAWIENIA": 0xE713, "DODAJ DO BIEZACEGO PROGRAMU": 0xECC8, "DODAJ DO WSZYSTKICH": 0xE8F4, "DEL": 0xE750,
    "NASTEPNA STRONA": 0xE76C, "POPRZEDNIA STRONA": 0xE76B, "NASTEPNY WIERSZ": 0xE70D, "POPRZEDNI WIERSZ": 0xE70E,
    "ALARM": 0xEA8F, "BAZOWANIE": 0xE80F, "STEROWANIE RECZNE": 0xE7C9, "LASER": 0xE81D,
    "TRYB AUTOMATYCZNY": 0xE8FD, "TRYB CNC": 0xE943, "TRYB MANUALNY": 0xE7C9, "SERWIS": 0xE90F,
    "KRAWEDZIE": 0xEB3C, "WIZUALIZACJA": 0xF158, "PREDKOSC": 0xEC4A, "ZAKONCZ PROGRAM": 0xE7C1,
}
ICON_FONT = r"C:\Windows\Fonts\SegoeIcons.ttf"
TEXT_KEYS = re.compile(r'^@@u16 wTextLen(\d+)="(.*)"$')


# --- kolory -----------------------------------------------------------------------------------------------------
def hex2ref(h):
    h = h.lstrip("#")
    return int(h[0:2], 16) + int(h[2:4], 16) * 256 + int(h[4:6], 16) * 65536


def ref2rgb(n):
    n = int(n)
    return n & 255, (n >> 8) & 255, (n >> 16) & 255


def lum(rgb):
    r, g, b = rgb
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def classify(n):
    """Rola koloru wg odcienia: light, gray, dark, navy, blue, red, green, orange, yellow, pink."""
    import colorsys
    r, g, b = ref2rgb(n)
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    if s < 0.18 or l > 0.93:
        return "light" if l > 0.8 else "gray" if l > 0.45 else "dark"
    deg = h * 360
    if deg < 15 or deg >= 345:
        return "red"
    if deg < 45:
        return "orange"
    if deg < 70:
        return "yellow"
    if deg < 170:
        return "green"
    if deg < 255:
        return "navy" if l < 0.4 else "blue"
    return "pink"


class Styler:
    def __init__(self, proj, palette=None):
        self.proj = proj
        self.P = dict(PALETTE, **(palette or {}))
        self.C = {k: hex2ref(v) for k, v in self.P.items()}

    # kolor wypelnienia przycisku / wskaznika -> (tlo, tekst)
    def button(self, n):
        C, k = self.C, classify(n)
        return {
            "light": (C["light"], C["ink"]), "gray": (C["graphite"], C["text"]), "dark": (C["graphite"], C["text"]),
            "navy": (C["raised"], C["text"]), "blue": (C["raised"], C["text"]), "red": (C["bad"], C["ink"]),
            "green": (C["ok"], C["ink"]), "orange": (C["accent"], C["ink"]) if self._sat(n) else (C["gray"], C["ink"]),
            "yellow": (C["warn"], C["ink"]), "pink": (C["gray"], C["ink"]),
        }[k]

    @staticmethod
    def _sat(n):
        import colorsys
        r, g, b = ref2rgb(n)
        return colorsys.rgb_to_hls(r / 255, g / 255, b / 255)[2] > 0.85 and lum((r, g, b)) < 190

    # wypelnienie panelu / prostokata -> kolor
    def panel(self, n):
        C, k = self.C, classify(n)
        if k == "light":
            return C["panel"]
        if k == "gray":
            return C["bg"]
        if k in ("navy", "blue"):
            return C["surface"]
        return self.button(n)[0]

    def text_on(self, fill):
        return self.C["ink"] if lum(ref2rgb(fill)) > 150 else self.C["text"]

    def text_color(self, n, under):
        """Kolor napisu: wyroznione kolory zostaja (czerwony, zolty ...), zwykly - kontrast do tla pod spodem."""
        k = classify(n)
        if k == "red":
            return self.C["bad"]
        if k in ("yellow", "orange"):
            return self.C["warn"]
        if k == "green":
            return self.C["ok"]
        return self.text_on(under)


# --- pliki ekranow ---------------------------------------------------------------------------------------------
def screen_files(proj):
    return [s.path for s in d.load_screens(proj)]


def split_elements(lines):
    """(naglowek ekranu, lista elementow [linie]) - element od [Element] do nastepnego [Element]/konca."""
    idx = [i for i, l in enumerate(lines) if l == "[Element]"]
    if not idx:
        return lines, []
    els = [lines[a:b] for a, b in zip(idx, idx[1:] + [len(lines)])]
    return lines[:idx[0]], els


def head_states(el):
    st = [i for i, l in enumerate(el) if l == "[State]"]
    head = el[:st[0]] if st else el
    ranges = list(zip(st, st[1:] + [len(el)]))
    return head, ranges


def getv(lines, key):
    for l in lines:
        if l.startswith(key + "="):
            return l[len(key) + 1:]
    return None


def setv(lines, key, value, prefix=True):
    """Zmienia key=..; prefix=True - takze kluczom zaczynajacym sie od key (np. FgFillStopColor0..4)."""
    n = 0
    for i, l in enumerate(lines):
        k = l.split("=", 1)[0]
        if k == key or (prefix and k.startswith(key) and k[len(key):].isdigit()):
            lines[i] = "%s=%s" % (k, value)
            n += 1
    return n


def ttype(el):
    return getv(el, "Type"), getv(el, "SubType")


def box(el):
    return tuple(int(getv(el, k) or 0) for k in ("X", "Y", "Width", "Height"))


def read_screen(path):
    return d._read_text(path).split("\n")


def write_screen(path, lines):
    d._write(path, "\n".join(lines).encode("utf-8"))


def norm_label(t):
    t = t.replace("\\r\\n", " ").replace("\\n", " ")
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().replace("L", "L")
    return re.sub(r"\s+", " ", t).strip().upper()


# --- recolor -----------------------------------------------------------------------------------------------------
def underlay(rects, b):
    """Kolor (po zmianie) najmniejszego prostokata, w ktorym lezy srodek elementu; None - brak."""
    cx, cy = b[0] + b[2] / 2, b[1] + b[3] / 2
    best = None
    for (x, y, w, h), col in rects:
        if x <= cx <= x + w and y <= cy <= y + h and (best is None or w * h < best[0]):
            best = (w * h, col)
    return best[1] if best else None


def recolor_screen(S, path, base_rects=()):
    lines = read_screen(path)
    head, els = split_elements(lines)
    setv(head, "BgColor", S.C["bg"], prefix=False)
    rects = list(base_rects)
    # 1. prostokaty i teksty z tlem - najpierw (sa tlem dla reszty)
    for el in els:
        t = ttype(el)
        h, ranges = head_states(el)
        if t == ("10", "2") or (t == ("10", "6") and (getv(el, "Style") or "0") == "0"):
            for a, b in ranges or [(len(h), len(el))]:
                blk = el[a:b]
                f = getv(blk, "FgFillColor") or getv(blk, "FgColor")
                if f is None:
                    continue
                nf = S.panel(int(f))
                if t == ("10", "2") and getv(blk, "FillStyle") == "0":
                    nf = S.C["raised"]  # ramka bez wypelnienia - cienka obwodka w kolorze granatu
                for k in ("FgColor", "FgFillColor", "FgFillStopColor", "FgFillEndColor"):
                    setv(blk, k, nf)
                setv(blk, "BorderColor", nf, prefix=False)
                el[a:b] = blk
            hl = el[:len(h)]
            bc = getv(hl, "BorderColor")
            if bc is not None and t == ("10", "2"):
                st0 = el[ranges[0][0]:ranges[0][1]] if ranges else hl
                setv(hl, "BorderColor", getv(st0, "FgColor") or S.C["panel"], prefix=False)
                el[:len(h)] = hl
            if (getv(el, "Width") and int(getv(el, "Width")) > 0) and ranges:
                rects.append((box(el), int(getv(el[ranges[0][0]:ranges[0][1]], "FgColor") or S.C["panel"])))
    # 2. reszta
    for el in els:
        t = ttype(el)
        h, ranges = head_states(el)
        style = getv(el, "Style") or "0"
        under = underlay(rects, box(el))
        under = S.C["bg"] if under is None else under
        if t[0] in ("5", "6"):  # wyswietlacze i pola wpisu: jasne pole, granatowa wartosc
            for a, b in ranges:
                blk = el[a:b]
                for k in ("BgColor", "BgFillColor", "BgFillStopColor", "BgFillEndColor"):
                    setv(blk, k, S.C["light"])
                fc = getv(blk, "FontColor")
                setv(blk, "FontColor", S.text_color(int(fc), S.C["light"]) if fc else S.C["ink"], prefix=False)
                if t == ("5", "2") or t[0] == "5":
                    for k in ("FgColor", "FgFillColor", "FgFillStopColor", "FgFillEndColor"):
                        setv(blk, k, S.C["light"])
                el[a:b] = blk
            hl = el[:len(h)]
            setv(hl, "BorderColor", S.C["light"], prefix=False)
            el[:len(h)] = hl
        elif t == ("10", "6"):  # tekst przezroczysty: kontrast do tla pod spodem
            for a, b in ranges:
                blk = el[a:b]
                fc = getv(blk, "FontColor")
                if fc is not None:
                    setv(blk, "FontColor", S.text_color(int(fc), under), prefix=False)
                el[a:b] = blk
        elif t[0] in ("1", "2"):  # przyciski / wskazniki
            for a, b in ranges:
                blk = el[a:b]
                fc = getv(blk, "FontColor")
                if style in ("3", "32768", "32771"):  # bez tla - napis na tle pod spodem
                    if fc is not None:
                        setv(blk, "FontColor", S.text_color(int(fc), under), prefix=False)
                else:
                    f = getv(blk, "FgFillColor") or getv(blk, "FgColor")
                    if f is not None:
                        nf, nt = S.button(int(f))
                        for k in ("FgColor", "FgFillColor", "FgFillStopColor", "FgFillEndColor"):
                            setv(blk, k, nf)
                        if fc is not None:
                            setv(blk, "FontColor", S.text_color(int(fc), nf) if classify(int(fc)) in ("red", "yellow", "green") and lum(ref2rgb(nf)) < 150 else nt, prefix=False)
                setv(blk, "BgColor", under, prefix=False)
                el[a:b] = blk
            hl = el[:len(h)]
            setv(hl, "BorderColor", under, prefix=False)
            el[:len(h)] = hl
        elif t[0] in ("11", "19"):  # tabele, listy: jasne tlo, granatowy tekst
            for a, b in ranges or [(0, len(el))]:
                blk = el[a:b]
                setv(blk, "FontColor", S.C["ink"], prefix=False)
                el[a:b] = blk
    write_screen(path, head + [l for el in els for l in el])
    return rects


def cmd_recolor(proj, palette=None):
    S = Styler(proj, palette)
    screens = d.load_screens(proj)
    by_id = {str(s.id): s for s in screens}
    # ekrany bazowe najpierw - ich prostokaty sa tlem ekranow, ktore z nich korzystaja
    base_rects = {}
    bases = {b for s in screens for b in (s.props.get("BaseScreenID", "") or "").split(",") if b and b != "0"} \
        if hasattr(screens[0], "props") else set()
    for s in screens:
        bid = getv(read_screen(s.path), "BaseScreenID") or ""
        bases |= {b for b in bid.split(",") if b and b != "0"}
    for b in bases:
        if b in by_id:
            base_rects[b] = recolor_screen(S, by_id[b].path)
    n = 0
    for s in screens:
        if str(s.id) in bases:
            continue
        bid = getv(read_screen(s.path), "BaseScreenID") or ""
        inherited = [r for b in bid.split(",") for r in base_rects.get(b, [])]
        recolor_screen(S, s.path, inherited)
        n += 1
    print("recolor: %d ekranow + %d bazowych" % (n, len(bases & set(by_id))))


# --- round -------------------------------------------------------------------------------------------------------
def cmd_round(proj, radius=16):
    n = 0
    for path in screen_files(proj):
        lines = read_screen(path)
        head, els = split_elements(lines)
        for el in els:
            if ttype(el) != ("10", "2"):
                continue
            st = int(getv(el, "Style") or 0)
            if not st & 4:
                st |= 4
            setv(el, "Style", st, prefix=False)
            w, h = box(el)[2:]
            r = min(radius, max(2, min(w, h) // 3))
            if not setv(el, "RoundRadius", r, prefix=False):
                i = next(i for i, l in enumerate(el) if l.startswith("nPartsID="))
                el[i + 1:i + 1] = ["RoundRadius=%d" % r, "EnableCustomRadius=0"]
            n += 1
        write_screen(path, head + [l for el in els for l in el])
    print("round: %d prostokatow" % n)


# --- pills -------------------------------------------------------------------------------------------------------
def pill_rgba(w, h, color, radius, glyph=None, glyph_color=None):
    from PIL import Image, ImageDraw, ImageFont
    sc = 3  # wygladzenie: rysunek 3x wiekszy, potem zmniejszony
    im = Image.new("RGBA", (w * sc, h * sc), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    r, g, b = ref2rgb(color or 0)
    if color is not None:
        dr.rounded_rectangle([0, 0, w * sc - 1, h * sc - 1], radius=min(radius, h // 2, w // 2) * sc, fill=(r, g, b, 255))
    if glyph:
        size = int(min(h * 0.55, w * 0.55, 64) * sc)
        font = ImageFont.truetype(ICON_FONT, size)
        ch = chr(glyph)
        bb = dr.textbbox((0, 0), ch, font=font)
        gx = (w * sc - (bb[2] - bb[0])) / 2 - bb[0]
        gy = (h * sc - (bb[3] - bb[1])) / 2 - bb[1]
        dr.text((gx, gy), ch, font=font, fill=ref2rgb(glyph_color) + (255,))
    im = im.resize((w, h), Image.LANCZOS)
    return im.tobytes()


def cmd_pills(proj, radius=14, icons=None):
    S = Styler(proj)
    icon_map = dict(ICONS, **(icons or {}))
    lines_p, a, b, blob = d._read_picture_block(proj)
    blob = bytearray(blob) if blob else bytearray(d.PIC_HEADER)
    cache = {}
    n_el = n_ic = 0

    def picture(w, h, color, glyph, gcol):
        key = (w, h, color, glyph, gcol)
        if key not in cache:
            off = len(blob)
            blob.extend(d._dib_from_rgba(w, h, pill_rgba(w, h, color, radius, glyph, gcol)))
            cache[key] = off
        return cache[key]

    for path in screen_files(proj):
        lines = read_screen(path)
        head, els = split_elements(lines)
        changed = False
        for el in els:
            t = ttype(el)
            style = getv(el, "Style") or "0"
            if t[0] not in ("1", "2") or style not in ("0", "3"):
                continue
            x, y, w, h = box(el)
            if w < 8 or h < 8:
                continue
            hd, ranges = head_states(el)
            if style == "3":  # niewidoczny przycisk na prostokacie: sam piktogram zamiast napisu (tlo przezroczyste)
                done = False
                for a2, b2 in ranges:
                    blk = el[a2:b2]
                    if any(l.startswith("PictureOffset=") and l != "PictureOffset=0" for l in blk):
                        continue
                    txt = [m.group(2) for m in map(TEXT_KEYS.match, blk) if m]
                    glyph = icon_map.get(norm_label(txt[0])) if txt else None
                    if not glyph:
                        continue
                    gcol = int(getv(blk, "FontColor") or S.C["text"])
                    off = picture(w, h, None, glyph, gcol)
                    for i, l in enumerate(blk):
                        m = TEXT_KEYS.match(l)
                        if m:
                            blk[i] = '@@u16 wTextLen%s=""' % m.group(1)
                    if not any(l.startswith("PictureOffset=") for l in blk):
                        pos = next((i for i, l in enumerate(blk) if l.startswith("UsePictureCoord=")), None)
                        if pos is None:
                            continue
                        blk[pos + 1:pos + 1] = ["PictureCoordX=%d" % x, "PictureCoordY=%d" % y, "PictureWidth=%d" % w,
                                                "PictureHeight=%d" % h, "SvgPropCount=0", "PictureOffset=0",
                                                "PIB Name=", "Picture Name="]
                    for k, v in (("PictureCoordX", x), ("PictureCoordY", y), ("PictureWidth", w), ("PictureHeight", h),
                                 ("PictureOffset", off), ("PIB Name", "NewHMI"), ("Picture Name", "icon_%dx%d" % (w, h)),
                                 ("PictureStretch", 1)):
                        setv(blk, k, v, prefix=False)
                    el[a2:b2] = blk
                    done = True
                    n_ic += 1
                if done:
                    setv(el, "Style", 32771, prefix=False)
                    changed = True
                continue
            for a2, b2 in reversed(ranges):
                blk = el[a2:b2]
                if any(l.startswith("PictureOffset=") and l != "PictureOffset=0" for l in blk):
                    break  # stan z wlasnym obrazkiem - zostawiamy element
                fill = int(getv(blk, "FgFillColor") or getv(blk, "FgColor") or S.C["graphite"])
                txt = [m.group(2) for m in map(TEXT_KEYS.match, blk) if m]
                glyph = icon_map.get(norm_label(txt[0])) if txt else None
                gcol = int(getv(blk, "FontColor") or S.text_on(fill))
                off = picture(w, h, fill, glyph, gcol)
                if glyph:
                    for i, l in enumerate(blk):
                        m = TEXT_KEYS.match(l)
                        if m:
                            blk[i] = '@@u16 wTextLen%s=""' % m.group(1)
                    n_ic += 1
                if not any(l.startswith("PictureOffset=") for l in blk):
                    pos = next((i for i, l in enumerate(blk) if l.startswith("UsePictureCoord=")), None)
                    if pos is None:
                        break
                    blk[pos + 1:pos + 1] = ["PictureCoordX=%d" % x, "PictureCoordY=%d" % y, "PictureWidth=%d" % w,
                                            "PictureHeight=%d" % h, "SvgPropCount=0", "PictureOffset=0",
                                            "PIB Name=", "Picture Name="]
                for k, v in (("PictureCoordX", x), ("PictureCoordY", y), ("PictureWidth", w), ("PictureHeight", h),
                             ("PictureOffset", off), ("PIB Name", "NewHMI"), ("Picture Name", "pill_%dx%d" % (w, h)),
                             ("PictureStretch", 1)):
                    setv(blk, k, v, prefix=False)
                el[a2:b2] = blk
            else:
                setv(el, "Style", 32771, prefix=False)
                n_el += 1
                changed = True
        if changed:
            write_screen(path, head + [l for el in els for l in el])
    d._write_picture_block(proj, lines_p, a, b, bytes(blob))
    print("pills: %d elementow, %d obrazkow, %d napisow zastapionych ikona" % (n_el, len(cache), n_ic))


# --- obrazki: rysunki liniowe jasne na przezroczystym tle, lampki i przyciski 3D plaskie ---------------------------
def _img_kind(im):
    """lineart | lamp | button | other - wg pikseli (RGBA PIL)."""
    import colorsys
    w, h = im.size
    px = list(im.getdata())
    op = [p for p in px if p[3] > 128]
    if not op:
        return "other"
    n = len(op)
    white = sum(1 for r, g, b, a in op if min(r, g, b) > 215)
    black = sum(1 for r, g, b, a in op if max(r, g, b) < 90)
    sat = sum(1 for r, g, b, a in op if colorsys.rgb_to_hls(r / 255, g / 255, b / 255)[2] > 0.45 and max(r, g, b) > 70)
    corners = [im.getpixel((x, y))[3] for x, y in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))]
    if (white + black) / n > 0.9 and sat / n < 0.05:
        return "lineart"
    if 0.8 < w / h < 1.25 and max(corners) < 60 and sat / n > 0.3 and w <= 140:
        return "lamp"
    if sat / n > 0.15 or (white + black) / n < 0.6:
        return "button"
    return "other"


def _dominant(im):
    import colorsys
    best, cnt = None, {}
    for r, g, b, a in im.getdata():
        if a < 128:
            continue
        hh, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        if s < 0.4 or l < 0.15 or l > 0.9:
            continue
        k = (r // 32, g // 32, b // 32)
        cnt[k] = cnt.get(k, 0) + 1
    if not cnt:
        return None
    k = max(cnt, key=cnt.get)
    return k[0] * 32 + 16 + (k[1] * 32 + 16) * 256 + (k[2] * 32 + 16) * 65536


def restyle_image(S, im):
    from PIL import Image, ImageDraw
    kind = _img_kind(im)
    w, h = im.size
    lr, lg, lb = ref2rgb(S.C["light"])
    if kind == "lineart":
        out = Image.new("RGBA", (w, h))
        data = []
        for r, g, b, a in im.getdata():
            dark = 255 - (r + g + b) // 3  # ciemne linie -> jasne, biale tlo -> przezroczyste
            data.append((lr, lg, lb, min(a, dark if dark > 40 else 0)))
        out.putdata(data)
        return out, kind
    if kind == "lamp":
        dom = _dominant(im)
        r_, g_, b_ = ref2rgb(dom) if dom else (90, 90, 90)
        import colorsys
        hh, l, s = colorsys.rgb_to_hls(r_ / 255, g_ / 255, b_ / 255)
        on = l > 0.3
        cls = classify(dom) if dom else "dark"
        col = {"red": S.C["bad"], "green": S.C["ok"], "orange": S.C["accent"], "yellow": S.C["warn"]}.get(cls, S.C["raised"])
        if not on:
            col = S.C["graphite"]
        sc = 3
        out = Image.new("RGBA", (w * sc, h * sc), (0, 0, 0, 0))
        dr = ImageDraw.Draw(out)
        m = int(min(w, h) * sc * 0.1)
        dr.ellipse([m, m, w * sc - m, h * sc - m], fill=ref2rgb(col) + (255,), outline=ref2rgb(S.C["light"]) + (255,), width=max(2, sc * 2))
        return out.resize((w, h), Image.LANCZOS), kind
    if kind == "button":
        dom = _dominant(im)
        fill = S.button(dom)[0] if dom else S.C["graphite"]
        sc = 3
        out = Image.new("RGBA", (w * sc, h * sc), (0, 0, 0, 0))
        dr = ImageDraw.Draw(out)
        rad = min(w, h) * sc // 4
        dr.rounded_rectangle([sc, sc, w * sc - sc, h * sc - sc], radius=rad, fill=ref2rgb(fill) + (255,))
        out = out.resize((w, h), Image.LANCZOS)
        # bialy znak ze srodka (glif na przycisku) - na plaska pigulke
        gl = Image.new("RGBA", (w, h))
        gd = []
        mx, my = w * 0.18, h * 0.18
        for i, (r, g, b, a) in enumerate(im.getdata()):
            x, y = i % w, i // w
            inside = mx < x < w - mx and my < y < h - my
            gd.append((255, 255, 255, a) if inside and a > 128 and min(r, g, b) > 200 else (0, 0, 0, 0))
        gl.putdata(gd)
        out.alpha_composite(gl)
        return out, kind
    return None, kind


def cmd_pictures(proj, keep=()):
    from PIL import Image
    S = Styler(proj)
    lines_p, a, b, blob = d._read_picture_block(proj)
    blob = bytearray(blob)
    uses = d._picture_uses(proj)
    remap, kinds = {}, {}
    for off, sz in d._picture_entries(bytes(blob)):
        if off in keep or not uses.get(off):
            continue
        try:
            w, h, rgba = d._rgba_from_dib(bytes(blob[off + 4:off + 4 + sz]))
        except SystemExit:
            continue
        if w * h > 400 * 400:
            continue  # duze obrazy (tla, zdjecia) zostaja
        out, kind = restyle_image(S, Image.frombytes("RGBA", (w, h), rgba))
        kinds[kind] = kinds.get(kind, 0) + 1
        if out is None:
            continue
        new = len(blob)
        blob.extend(d._dib_from_rgba(w, h, out.tobytes()))
        remap[off] = new
    d._write_picture_block(proj, lines_p, a, b, bytes(blob))
    n = 0
    for s in d.load_screens(proj):
        changed = False
        for i, l in enumerate(s.lines):
            if l.startswith("PictureOffset="):
                o = int(l[14:] or 0)
                if o in remap:
                    s.lines[i] = "PictureOffset=%d" % remap[o]
                    changed = True
                    n += 1
        if changed:
            d._write(s.path, "\n".join(s.lines).encode("utf-8"))
    print("pictures: %d obrazkow przerobionych (%s), %d stanow przepietych" % (len(remap), kinds, n))


# --- usuwanie nieuzywanych ekranow -------------------------------------------------------------------------------
def screen_refs(proj):
    """numer ekranu -> zrodla odwolan: Goto / ekran bazowy / potwierdzenie / klawiatura (ekrany), Lua screen.*(N),
    DefaultScreen, enum T_ScreenType w danych PLC (PLC otwiera ekran przez zmienna)."""
    refs = {}
    for s in d.load_screens(proj):
        t = d._read_text(s.path)
        for m in re.finditer(r"^\w*(?:GoToScreenID|BaseScreenID|ConfirmScreenID|KeypadScreenID|SubScreenID|SubScreenVar)\w*=([\d,]+)", t, re.M):
            for x in m.group(1).split(","):
                if x not in ("", "0", str(s.id)):
                    refs.setdefault(x, set()).add("ekran %s" % s.id)
    lua_dir = os.path.join(proj, "lua")
    for f in os.listdir(lua_dir) if os.path.isdir(lua_dir) else []:
        if f.endswith(".lua"):
            for m in re.finditer(r"screen\.\w+\(\s*(\d+)", d._read_text(os.path.join(lua_dir, f))):
                refs.setdefault(m.group(1), set()).add("lua " + f)
    pt = d._read_text(os.path.join(proj, "project.txt"))
    for m in re.finditer(r"^DefaultScreen=(\d+)", pt, re.M):
        refs.setdefault(m.group(1), set()).add("DefaultScreen")
    i = pt.find('name="T_ScreenType"')
    if i >= 0:
        for m in re.finditer(r'iecname="(\w+)" enumvalue="(\d+)"', pt[i:pt.index("</TypeUserDef>", i)]):
            refs.setdefault(m.group(2), set()).add("PLC T_ScreenType." + m.group(1))
    return refs


def cmd_remove_screen(proj, ids, force=False):
    refs = screen_refs(proj)
    pp = os.path.join(proj, "project.txt")
    lines = d._read_text(pp).split("\n")
    screens = {str(s.id): s for s in d.load_screens(proj)}
    for sid in ids:
        s = screens.get(sid)
        if not s:
            print("brak ekranu", sid)
            continue
        if refs.get(sid) and not force:
            print("ekran %s %s ma odwolania (%s) - pomijam (--force usuwa)" % (sid, s.name, ", ".join(sorted(refs[sid]))))
            continue
        rel = d.SCREEN_FILE_REF + d.SCREEN_DIR + "/" + s.file
        lines = [l for l in lines if l != rel]
        os.remove(s.path)
        print("usuniety ekran %s %s" % (sid, s.name))
    d._write(pp, "\n".join(lines).encode("utf-8"))


# --- podglad ekranu do PNG (przyblizony: prostokaty, teksty, pola, obrazki stanu 0) ------------------------------
def _font(size, bold=False):
    from PIL import ImageFont
    try:
        return ImageFont.truetype(r"C:\Windows\Fonts\%s" % ("arialbd.ttf" if bold else "arial.ttf"), max(8, size))
    except OSError:
        return ImageFont.load_default()


def cmd_render(proj, screen, out, scale=0.5):
    from PIL import Image, ImageDraw
    screens = d.load_screens(proj)
    s = d.find_screen(screens, screen)
    lines = read_screen(s.path)
    W, H = int(getv(lines, "DocSizeX") or 1920), int(getv(lines, "DocSizeY") or 1080)
    bg = ref2rgb(int(getv(lines, "BgColor") or 0))
    im = Image.new("RGB", (W, H), bg)
    dr = ImageDraw.Draw(im)
    _, _, _, blob = d._read_picture_block(proj)
    ents = dict(d._picture_entries(blob))
    pics = {}

    def pic(off, w, h):
        if off not in ents:
            return None
        if off not in pics:
            try:
                pw, ph, rgba = d._rgba_from_dib(blob[off + 4:off + 4 + ents[off]])
                pics[off] = Image.frombytes("RGBA", (pw, ph), rgba)
            except SystemExit:
                pics[off] = None
        p = pics[off]
        return p.resize((max(1, w), max(1, h))) if p else None

    order = [b for b in (getv(lines, "BaseScreenID") or "").split(",") if b and b != "0"]
    layers = [d.find_screen(screens, b) for b in order] + [s]
    for sc in layers:
        _, els = split_elements(read_screen(sc.path))
        for el in els:
            t = ttype(el)
            x, y, w, h = box(el)
            hd, ranges = head_states(el)
            st = el[ranges[0][0]:ranges[0][1]] if ranges else el
            style = int(getv(el, "Style") or 0)
            fill = getv(st, "FgFillColor") or getv(st, "FgColor")
            if t == ("10", "2"):
                if not style & 32768 or True:
                    r = int(getv(el, "RoundRadius") or 0) if style & 4 else 0
                    fs = getv(st, "FillStyle")
                    col = ref2rgb(int(fill)) if fill else None
                    if col and fs != "0":
                        dr.rounded_rectangle([x, y, x + w, y + h], radius=r, fill=col)
                    elif col:
                        dr.rounded_rectangle([x, y, x + w, y + h], radius=r, outline=col, width=2)
                continue
            po = getv(st, "PictureOffset")
            if po and po != "0":
                pw_, ph_ = int(getv(st, "PictureWidth") or 0), int(getv(st, "PictureHeight") or 0)
                if 0 < pw_ < w or 0 < ph_ < h:  # mniejszy obraz: polozenie z PictureCoord (jak w DIAScreen)
                    px, py = int(getv(st, "PictureCoordX") or x), int(getv(st, "PictureCoordY") or y)
                    p = pic(int(po), pw_ or w, ph_ or h)
                    if p:
                        im.paste(p, (px, py), p)
                else:
                    p = pic(int(po), w, h)
                    if p:
                        im.paste(p, (x, y), p)
            elif t[0] in ("1", "2") and style == 0 and fill:
                dr.rectangle([x, y, x + w, y + h], fill=ref2rgb(int(fill)))
            elif t[0] in ("5", "6"):
                bgc = getv(st, "BgFillColor") or getv(st, "BgColor")
                if bgc:
                    dr.rectangle([x, y, x + w, y + h], fill=ref2rgb(int(bgc)))
            elif t == ("10", "6") and style == 0 and fill:
                dr.rectangle([x, y, x + w, y + h], fill=ref2rgb(int(fill)))
            txt = next((m.group(2) for m in map(TEXT_KEYS.match, st) if m and m.group(1) == "0"), None)
            if t[0] in ("5", "6"):
                txt = "123.4"
            if txt:
                txt = txt.replace("\\r\\n", "\n").replace("\\n", "\n")
                fc = ref2rgb(int(getv(st, "FontColor") or 0))
                f = _font(int(getv(st, "FontSize0") or 16), getv(st, "FontBold") == "1")
                bb = dr.multiline_textbbox((0, 0), txt, font=f, align="center")
                fa = int(getv(st, "FontAlign") or 34)  # 1/2/4 lewo/srodek/prawo + 16/32/64 gora/srodek/dol
                tw, th = bb[2] - bb[0], bb[3] - bb[1]
                tx = x + 4 if fa & 1 else x + w - tw - 4 if fa & 4 else x + (w - tw) / 2
                ty = y + 4 if fa & 16 else y + h - th - 6 if fa & 64 else y + (h - th) / 2
                dr.multiline_text((tx, ty), txt, font=f, fill=fc, align="center")
    im = im.resize((int(W * scale), int(H * scale)), Image.LANCZOS)
    im.save(out)
    print("render: %s -> %s" % (s.file, out))


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return
    cmd, proj = argv[0], argv[1]
    if cmd == "remove-screen":
        cmd_remove_screen(proj, [a for a in argv[2:] if not a.startswith("--")], "--force" in argv)
        return
    if cmd == "render":
        cmd_render(proj, argv[2], argv[3], float(dict(a[2:].split("=", 1) for a in argv[4:] if "=" in a).get("scale", 0.5)))
        return
    opts = dict(a[2:].split("=", 1) for a in argv[2:] if a.startswith("--") and "=" in a)
    pal = json.load(open(opts["palette"], encoding="utf-8")) if "palette" in opts else None
    ic = {k: int(v, 16) if isinstance(v, str) else v for k, v in json.load(open(opts["icons"], encoding="utf-8")).items()} \
        if "icons" in opts else None
    if cmd in ("recolor", "all"):
        cmd_recolor(proj, pal)
    if cmd in ("round", "all"):
        cmd_round(proj, int(opts.get("radius", 16)))
    if cmd in ("pictures", "all"):  # przed pills - pigulki nie sa przerabiane drugi raz
        keep = {int(x) for x in opts.get("keep", "").split(",") if x.strip()}
        cmd_pictures(proj, keep)
    if cmd in ("pills", "all"):
        cmd_pills(proj, int(opts.get("radius", 14)), ic)


if __name__ == "__main__":
    main(sys.argv[1:])
