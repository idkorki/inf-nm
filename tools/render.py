# Отрисовка "скриншотов": текст программы (подсветка как в IDLE) и окно консоли
from PIL import Image, ImageDraw, ImageFont
from pygments import lex
from pygments.lexers import PythonLexer
from pygments.token import Token

MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
IDLE = {Token.Keyword: (255, 119, 0), Token.Name.Builtin: (144, 0, 144),
        Token.Literal.String: (0, 170, 0), Token.Comment: (221, 0, 0),
        Token.Name.Function: (0, 0, 255), Token.Name.Class: (0, 0, 255)}

def _color(tt):
    while tt is not Token:
        if tt in IDLE:
            return IDLE[tt]
        tt = tt.parent
    return (0, 0, 0)

def _window(title, w, h, size):
    title_h = 26
    img = Image.new('RGB', (w, h + title_h), 'white')
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, title_h], fill=(240, 240, 240))
    d.line([0, title_h, w, title_h], fill=(200, 200, 200))
    d.text((10, 5), title, font=ImageFont.truetype(SANS, 13), fill=(0, 0, 0))
    return img, d, title_h

def code_image(path, title, out, size=15, split=1000):
    src = open(path, encoding='utf-8').read().rstrip('\n')
    font = ImageFont.truetype(MONO, size)
    # разбиваем подсвеченный текст на строки [(цвет, текст), ...]
    lines = [[]]
    for tt, val in lex(src, PythonLexer()):
        parts = val.split('\n')
        for k, p in enumerate(parts):
            if k > 0:
                lines.append([])
            if p:
                lines[-1].append((_color(tt), p))
    while lines and not lines[-1]:
        lines.pop()
    ncol = 2 if len(lines) > split else 1
    per = (len(lines) + ncol - 1) // ncol
    cols = [lines[i * per:(i + 1) * per] for i in range(ncol)]
    cw = font.getlength('M'); lh = int(size * 1.35)
    colw = [int(cw * (max(sum(len(t) for _, t in l) for l in c) + 3)) + 16 for c in cols]
    w = max(sum(colw) + 10, 500)
    img, d, top = _window(title, w, lh * per + 20, size)
    x0 = 12
    for c, cwid in zip(cols, colw):
        y = top + 10
        for l in c:
            x = x0
            for col, t in l:
                d.text((x, y), t, font=font, fill=col)
                x += font.getlength(t)
            y += lh
        x0 += cwid
        if x0 < w - 20:
            d.line([x0 - 8, top + 4, x0 - 8, top + lh * per + 16], fill=(170, 170, 170))
    img.save(out)
    return out

def console_image(text, title, out, size=15):
    font = ImageFont.truetype(MONO, size)
    lines = text.rstrip('\n').split('\n')
    cw = font.getlength('M'); lh = int(size * 1.35)
    w = max(int(cw * (max(len(l) for l in lines) + 3)) + 20, 500)
    img, d, top = _window(title, w, lh * len(lines) + 20, size)
    y = top + 10
    for l in lines:
        # введённые пользователем значения - чёрным, вывод программы - синим
        if 'Введите' in l or 'ввести' in l:
            k = l.find('=') if '=' in l else l.find(';')
            k = max(k, l.find(':')) if ':' in l else k
            d.text((12, y), l[:k + 1], font=font, fill=(0, 0, 200))
            d.text((12 + font.getlength(l[:k + 1]), y), l[k + 1:], font=font, fill=(0, 0, 0))
        else:
            d.text((12, y), l, font=font, fill=(0, 0, 200))
        y += lh
    img.save(out)
    return out
