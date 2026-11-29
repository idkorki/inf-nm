# coding: utf-8
# Генератор заполненных рабочих тетрадей (практические работы 1-7) по вариантам.
import os, sys, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from runner import run
from render import code_image, console_image

G = 2
STUDENTS = [
    ('Джураев Даниэль Рустамович', 'Джураев Д.Р.', 16),
    ('Карпенко Николай Максимович', 'Карпенко Н.М.', 15),
    ('Овчинников Денис Евгеньевич', 'Овчинников Д.Е.', 20),
]


def f(x, d=4):
    """Число с d знаками после точки без лишних нулей."""
    if isinstance(x, (int, np.integer)) or float(x).is_integer():
        return str(int(round(float(x)))).replace('-', '−')
    s = ('%.' + str(d) + 'f') % x
    s = s.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s.replace('-', '−')


def fs(x, d=4):
    """Число со знаком для записи в сумме: ' + 3' / ' − 3'."""
    return (' − ' + f(-x, d)) if x < 0 else (' + ' + f(x, d))


def par(x, d=4):
    return '(' + f(x, d) + ')' if x < 0 else f(x, d)


class Doc:
    def __init__(self):
        self.d = Document()
        st = self.d.styles['Normal']
        st.font.name = 'Times New Roman'
        st.font.size = Pt(13)
        st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
        sec = self.d.sections[0]
        sec.left_margin = sec.right_margin = Cm(1.8)
        sec.top_margin = sec.bottom_margin = Cm(1.5)
        self.width = Cm(17.4)

    def p(self, text='', bold=False, italic=False, center=False, size=None, color=None):
        para = self.d.add_paragraph()
        para.paragraph_format.space_after = Pt(2)
        if center:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = para.add_run(text)
        r.bold, r.italic = bold, italic
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = RGBColor(*color)
        return para

    def h(self, text, size=15):
        return self.p(text, bold=True, center=True, size=size)

    def eq(self, text):
        para = self.p(text, center=True)
        for r in para.runs:
            r.font.name = 'Cambria Math'
        return para

    def box(self, title, img=None, imgs=None, width=None, maxh=Cm(22)):
        """Заголовок 'скриншота' + картинки (заголовок не отрывается от картинки)."""
        from PIL import Image as _I
        ims = ([img] if img else []) + (imgs or [])
        if title:
            pp = self.p(title, bold=True, italic=True, center=True, size=13)
            pp.paragraph_format.keep_with_next = True
            pp.paragraph_format.space_before = Pt(6)
        for im in ims:
            w = width or Cm(16.5)
            pw, ph = _I.open(im).size
            if w * ph / pw > maxh:
                w = int(maxh * pw / ph)
            w = min(w, self.width)
            q = self.d.add_paragraph()
            q.alignment = WD_ALIGN_PARAGRAPH.CENTER
            q.add_run().add_picture(im, width=int(w))
        self.p()

    def img(self, path, width=Cm(14)):
        para = self.d.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.add_run().add_picture(path, width=width)

    def mat(self, rows, aug=None, d=4, label=None):
        """Матрица (и расширенный столбец) в виде таблицы."""
        ncol = len(rows[0]) + (1 if aug is not None else 0) + (1 if label else 0)
        t = self.d.add_table(rows=len(rows), cols=ncol)
        t.style = 'Table Grid'
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, row in enumerate(rows):
            k = 0
            if label:
                t.cell(i, 0).text = label if i == len(rows) // 2 else ''
                k = 1
            for j, v in enumerate(row):
                t.cell(i, k + j).text = v if isinstance(v, str) else f(v, d)
            if aug is not None:
                v = aug[i]
                cell = t.cell(i, ncol - 1)
                cell.text = v if isinstance(v, str) else f(v, d)
                for r in cell.paragraphs[0].runs:
                    r.bold = True
        for row in t.rows:
            for cell in row.cells:
                cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        self.p()

    def table(self, header, rows, d=4):
        t = self.d.add_table(rows=1 + len(rows), cols=len(header))
        t.style = 'Table Grid'
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for j, v in enumerate(header):
            t.cell(0, j).text = v
            t.cell(0, j).paragraphs[0].runs[0].bold = True
        for i, row in enumerate(rows):
            for j, v in enumerate(row):
                t.cell(i + 1, j).text = v if isinstance(v, str) else f(v, d)
        for row in t.rows:
            for cell in row.cells:
                cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        self.p()

    def sign(self, k, fio):
        t = self.d.add_table(rows=6, cols=4)
        t.style = 'Table Grid'
        hdr = ['Практическая работа №%d' % k, 'Фамилия И.О.', 'Дата', 'Подпись']
        rows = ['Работу выполнил', 'Выполнение на ЭВМ:', 'Выполнение в Excel:', 'Ручной счёт:', 'Защита работы']
        for j, v in enumerate(hdr):
            t.cell(0, j).text = v
            t.cell(0, j).paragraphs[0].runs[0].italic = True
        for i, v in enumerate(rows):
            t.cell(i + 1, 0).text = v
            t.cell(i + 1, 0).paragraphs[0].runs[0].italic = True
        t.cell(1, 1).text = fio
        self.p()

    def br(self):
        self.d.add_page_break()

    def save(self, path):
        self.d.save(path)


# ----------------------------------------------------------------------------
class Work:
    def __init__(self, name, short, s, outdir):
        self.name, self.short, self.s, self.g = name, short, s, G
        self.S = G + s
        self.out = outdir
        self.img = os.path.join(outdir, 'img')
        os.makedirs(self.img, exist_ok=True)
        self.doc = Doc()
        self.log = []

    def path(self, n):
        return os.path.join(self.img, n)

    def program(self, k, inputs, tag):
        prog = os.path.join(ROOT, 'programs', 'Rab%d.py' % k)
        out, figs = run(prog, inputs, self.path('rab%d_%s' % (k, tag)))
        con = console_image(out, 'IDLE Shell - Rab%d.py' % k, self.path('rab%d_%s_con.png' % (k, tag)))
        self.log.append(('Rab%d %s' % (k, tag), out))
        return out, con, figs

    def code(self, k):
        prog = os.path.join(ROOT, 'programs', 'Rab%d.py' % k)
        return code_image(prog, 'Rab%d.py - C:/Informatika/Rab%d.py' % (k, k), self.path('rab%d_code.png' % k))

    def header(self, k):
        D = self.doc
        D.h('Выполнение практической работы №%d' % k)
        D.h('Вариант № %d' % self.s)

    # ----------------------------------------------------------- титульный лист
    def title(self):
        D = self.doc
        for t in ['Федеральное государственное бюджетное образовательное учреждение высшего образования',
                  '«НАЦИОНАЛЬНЫЙ ИССЛЕДОВАТЕЛЬСКИЙ МОСКОВСКИЙ ГОСУДАРСТВЕННЫЙ СТРОИТЕЛЬНЫЙ УНИВЕРСИТЕТ»']:
            D.p(t, bold=True, center=True)
        D.p()
        D.p('Кафедра Информатики и прикладной математики', bold=True, center=True)
        D.p()
        D.p('РАБОЧАЯ ТЕТРАДЬ', bold=True, center=True, size=20)
        D.p('для выполнения работ компьютерного практикума по дисциплине', center=True)
        D.p('ИНФОРМАТИКА', bold=True, center=True)
        D.p('Часть 2', center=True)
        D.p('«Численные методы, расчетные схемы и компьютерные модели решения прикладных задач '
            'в области строительства»', bold=True, center=True)
        for _ in range(3):
            D.p()
        for t in ['Студент: ' + self.name, 'Институт: ____________________', 'Курс: ____________________',
                  'Группа: ____________________ (номер группы g = %d)' % self.g,
                  'Вариант: s = %d' % self.s, '', 'Преподаватель: ____________________']:
            pp = D.p(t)
            pp.paragraph_format.left_indent = Cm(8)
        for _ in range(6):
            D.p()
        D.p('Москва 2026', center=True)
        D.br()
        D.p('Результаты сдачи контрольных мероприятий студентом ' + self.short, bold=True)
        D.table(['Контрольное мероприятие', 'Преподаватель', 'Отметка о зачете работы', 'Подпись'],
                [['Практическая работа %d' % i, '', '', ''] for i in range(1, 8)] +
                [['Контрольная работа', '', '', ''], ['Домашнее задание', '', '', '']])
        D.br()

    # ------------------------------------------------------------------ Работа 1
    def rab1(self):
        D, g, s = self.doc, self.g, self.s
        l = self.S % 4 + 1
        N = self.S % 4 + 9
        c = (s + g) / 25
        D.p('Практическая работа № 1', italic=True, center=True)
        D.h('РЕШЕНИЕ КРАЕВОЙ ЗАДАЧИ МЕТОДОМ КОНЕЧНЫХ РАЗНОСТЕЙ', 14)
        D.p('Задание. Решить краевую задачу методом конечных разностей.')
        D.eq('y″ + p(x)·y = f(x),  x ∈ (0, l);   y(0) = g₁,  y(l) = g₂')
        D.p('g₁ = g₂ = 0;  l = (g+s)%4+1;  n = (g+s)%4+9;  p(x) = −s / (l² + 4x(l−x));  '
            'f(x) = −c·[2 − p(x)·x·(l−x)];  c = (s+g)/25')
        self.header(1)
        D.p('g = %d;   s = %d' % (g, s), bold=True)
        D.p('l = %d,  g₁ = 0,  g₂ = 0,  c = (%d+%d)/25 = %s,  n = %d' % (l, s, g, f(c), N), bold=True)
        D.p('p(x) = −%d / (%d + 4x(%d − x))' % (s, l * l, l), bold=True)
        D.p('f(x) = −%s·[2 − p(x)·x·(%d − x)]' % (f(c), l), bold=True)
        D.box('Скриншот текста программы', self.code(1), width=Cm(14))

        # ручной счёт n=5
        n = 5
        h = l / (n - 1)
        D.p('Ручной счёт и проверка программы для n=5', bold=True)
        D.p('Разностная схема: отрезок [0, %d] делим на 4 части, N = 5 точек, h = %d/4 = %s.' % (l, l, f(h)))
        D.eq('x₁=0   x₂=%s   x₃=%s   x₄=%s   x₅=%s' % (f(h), f(2 * h), f(3 * h), f(4 * h)))
        D.eq('y₁=0        y₂             y₃             y₄          y₅=0')
        xs, ps, fsv = [], [], []
        for i in (2, 3, 4):
            x = (i - 1) * h
            q = x * (l - x)
            p = -s / (l * l + 4 * q)
            fv = -c * (2 - p * q)
            xs.append(x); ps.append(p); fsv.append(fv)
            D.p('i=%d   x%d = %s;   p%d = −%d/(%d + 4·%s·%s) = %s;   f%d = −%s·[2 − (%s)·%s·%s] = %s'
                % (i, i, f(x), i, s, l * l, f(x), f(l - x), f(p), i, f(c), f(p), f(x), f(l - x), f(fv)))
        D.p('Система конечно-разностных уравнений (для всех точек):')
        D.eq('y₁ = 0')
        for k, i in enumerate((2, 3, 4)):
            D.eq('(y%d − 2y%d + y%d)/%s² %s·y%d = %s' % (i - 1, i, i + 1, f(h), fs(ps[k]), i, f(fsv[k])))
        D.eq('y₅ = 0')
        D.p('Умножив уравнения на h² = %s и исключая y₁ = y₅ = 0, получим:' % f(h * h))
        a = [-2 + h * h * p for p in ps]
        b = [h * h * v for v in fsv]
        D.eq('%s·y₂ + y₃ = %s' % (f(a[0]), f(b[0])))
        D.eq('y₂ %s·y₃ + y₄ = %s' % (fs(a[1]), f(b[1])))
        D.eq('y₃ %s·y₄ = %s' % (fs(a[2]), f(b[2])))
        D.p('Решение методом Гаусса. Расширенная матрица:', bold=True)
        M = np.array([[a[0], 1, 0, b[0]], [1, a[1], 1, b[1]], [0, 1, a[2], b[2]]], float)
        D.mat([list(r[:3]) for r in M], aug=list(M[:, 3]))
        D.p('Прямой ход. 1-й шаг: из 2-й строки вычитаем 1-ю, умноженную на m₂₁ = 1/(%s) = %s:'
            % (f(M[0, 0]), f(1 / M[0, 0])))
        M[1] = M[1] - M[1, 0] / M[0, 0] * M[0]
        D.mat([list(r[:3]) for r in M], aug=list(M[:, 3]))
        D.p('2-й шаг: из 3-й строки вычитаем 2-ю, умноженную на m₃₂ = 1/(%s) = %s:'
            % (f(M[1, 1]), f(1 / M[1, 1])))
        M[2] = M[2] - M[2, 1] / M[1, 1] * M[1]
        D.mat([list(r[:3]) for r in M], aug=list(M[:, 3]))
        D.p('Обратный ход. Система с треугольной матрицей:')
        D.eq('%s·y₂ + y₃ = %s' % (f(M[0, 0]), f(M[0, 3])))
        D.eq('%s·y₃ + y₄ = %s' % (f(M[1, 1]), f(M[1, 3])))
        D.eq('%s·y₄ = %s' % (f(M[2, 2]), f(M[2, 3])))
        y4 = M[2, 3] / M[2, 2]
        y3 = (M[1, 3] - y4) / M[1, 1]
        y2 = (M[0, 3] - y3) / M[0, 0]
        D.table(['Вычисление неизвестных', ''], [
            ['Из 3-го уравнения:', 'y₄ = %s / (%s) = %s' % (f(M[2, 3]), f(M[2, 2]), f(y4, 3))],
            ['Из 2-го уравнения:', 'y₃ = (%s − %s) / (%s) = %s' % (f(M[1, 3]), f(y4), f(M[1, 1]), f(y3, 3))],
            ['Из 1-го уравнения:', 'y₂ = (%s − %s) / (%s) = %s' % (f(M[0, 3]), f(y3), f(M[0, 0]), f(y2, 3))]])
        D.p('Ответ:  y₁ = 0,  y₂ = %s,  y₃ = %s,  y₄ = %s,  y₅ = 0' % (f(y2, 3), f(y3, 3), f(y4, 3)), bold=True)
        out, con, figs = self.program(1, [s, g, 0, 0, l, 5], 'n5')
        D.p('График полученной функции (прогиб откладывается вниз):')
        D.img(figs[0], Cm(13))
        D.box('Скриншот результатов счёта программы по варианту для n=5', con, width=Cm(11))
        out, con, figs = self.program(1, [s, g, 0, 0, l, N], 'n%d' % N)
        D.box('Результаты счёта на ЭВМ варианта  n=%d' % N, con, width=Cm(16))
        D.box('Скриншот результатов счёта программы по варианту', figs[0], width=Cm(14))
        D.sign(1, self.short)
        D.br()

    # ------------------------------------------------------------------ Работа 2
    def rab2(self):
        D, g, s = self.doc, self.g, self.s
        l = self.S % 4 + 1
        k2 = (g + s) / 2
        D.p('Практическая работа № 2', italic=True, center=True)
        D.h('УСТОЙЧИВОСТЬ СЖАТОГО СТЕРЖНЯ', 14)
        D.p('Задание: Решить задачу определения критической силы и формы потери устойчивости '
            'для сжатого стержня методом конечных разностей.')
        D.eq('−R(x)·y″ = P·y,  x ∈ (0, l);   y(0) = 0,  y(l) = 0;    R(x) = (g+s)/2 · x(l−x)')
        self.header(2)
        D.p('g = %d;  s = %d;  l = %d;  n = 3 (ручной счёт);  n = 7 (счёт на ЭВМ);' % (g, s, l), bold=True)
        D.p('R(x) = (%d+%d)/2 · x(%d − x) = %s·x(%d − x)   (l = (g+s)%%4+1 — как в работах 1, 4, 7)'
            % (g, s, l, f(k2), l))
        D.p('Решение задачи на ЭВМ (N = 7): h = l/(n+1) = %d/8 = %s; узлы x₀=0, x₁, …, x₇, x₈=%d; y₀ = y₈ = 0.'
            % (l, f(l / 8), l))
        D.box('Скриншот текста программы', self.code(2), width=Cm(14))

        D.p('Ручной счёт и проверка программы для n=3', bold=True)
        h = l / 4
        D.p('Разностная схема: [0, %d] делим на 4 части, h = %s.' % (l, f(h)))
        D.eq('y₀=0 (x₀=0)    y₁ (x₁=%s)    y₂ (x₂=%s)    y₃ (x₃=%s)    y₄=0 (x₄=%d)' % (f(h), f(2 * h), f(3 * h), l))
        R = []
        for i in (1, 2, 3):
            x = i * h
            R.append(k2 * x * (l - x))
            D.p('x%d = %s,   R%d = %s·%s·(%d − %s) = %s' % (i, f(x), i, f(k2), f(x), l, f(x), f(R[-1])))
        D.p('Конечно-разностные уравнения для точек i = 1, 2, 3:')
        D.eq('−%s·(y₂ − 2y₁)/%s² = P·y₁' % (f(R[0]), f(h)))
        D.eq('−%s·(y₃ − 2y₂ + y₁)/%s² = P·y₂' % (f(R[1]), f(h)))
        D.eq('−%s·(−2y₃ + y₂)/%s² = P·y₃' % (f(R[2]), f(h)))
        Bd = [h * h / r for r in R]
        D.p('Умножая каждое уравнение на h²/Rᵢ, получим:')
        D.eq('2y₁ − y₂ = %s·P·y₁' % f(Bd[0], 5))
        D.eq('−y₁ + 2y₂ − y₃ = %s·P·y₂' % f(Bd[1], 5))
        D.eq('−y₂ + 2y₃ = %s·P·y₃' % f(Bd[2], 5))
        D.p('Матричный вид  A·ȳ = P·B·ȳ:')
        A = np.array([[2, -1, 0], [-1, 2, -1], [0, -1, 2]], float)
        B = np.diag(Bd)
        D.mat(A.tolist(), label='A =')
        D.mat(B.tolist(), d=5, label='B =')
        D.p('Итерационный процесс (степенной метод) для  Ã = A⁻¹B,  λ = 1/P:')
        Ai = np.linalg.inv(A)
        D.mat((Ai).tolist(), label='A⁻¹ =')
        At = Ai @ B
        D.mat(At.tolist(), d=5, label='Ã = A⁻¹B =')
        v = np.ones(3)
        D.p('v̄⁽⁰⁾ = (1, 1, 1);')
        for k in range(4):
            lam = np.linalg.norm(v)
            y = v / lam
            D.p('k=%d:  λ⁽%d⁾ = |v̄⁽%d⁾| = √(%s² + %s² + %s²) = %s;   ȳ⁽%d⁾ = v̄⁽%d⁾/λ⁽%d⁾ = (%s, %s, %s)'
                % (k, k, k, f(v[0], 5), f(v[1], 5), f(v[2], 5), f(lam, 5), k, k, k, f(y[0]), f(y[1]), f(y[2])))
            if k < 3:
                v = At @ y
                D.p('      v̄⁽%d⁾ = Ã·ȳ⁽%d⁾ = (%s, %s, %s)' % (k + 1, k, f(v[0], 5), f(v[1], 5), f(v[2], 5)))
        Pmin = 1 / lam
        D.p('Ответ: Pmin = 1/λ = 1/%s ≈ %s;   ȳ ≈ (0, %s, %s, %s, 0)'
            % (f(lam, 5), f(Pmin, 3), f(y[0], 3), f(y[1], 3), f(y[2], 3)), bold=True)
        D.p('(точное собственное значение разностной задачи: Pmin = %s)' % f(min(np.linalg.eigvals(np.linalg.inv(B) @ A).real), 3))
        out, con, figs = self.program(2, [g, s, l, 3, 0, 0], 'n3')
        D.p('График формы потери устойчивости при минимальной критической силе:')
        D.img(figs[0], Cm(13))
        D.box('Скриншот результатов счёта программы по варианту для n=3', con, width=Cm(10))
        out, con, figs = self.program(2, [g, s, l, 7, 0, 0], 'n7')
        D.box('Результаты счёта на ЭВМ варианта n=7', con, width=Cm(15))
        lmin = [ln for ln in out.split('\n') if ln.startswith('(')][0]
        D.box('График формы потери устойчивости при минимальной критической силе  Pmin = %s'
              % f(float(lmin.split(',')[1].strip(' )')), 3), figs[0], width=Cm(14))
        D.sign(2, self.short)
        D.br()

    # ------------------------------------------------------------------ Работа 3
    def rab3(self):
        D, g, s = self.doc, self.g, self.s
        l1, l2 = 1 + s % 2, 1 + s % 3
        N1, N2 = 8 + self.S % 3, 6 + self.S % 3
        V = [(3 * (self.S + vt)) % 4 for vt in (1, 2, 3)]
        c = -8 * (s / l1 + g / l2)
        D.p('Практическая работа № 3', italic=True, center=True)
        D.h('КРАЕВАЯ ЗАДАЧА ДИРИХЛЕ ДЛЯ УРАВНЕНИЯ ПУАССОНА', 14)
        D.p('Задание. Решить задачу Дирихле для уравнения Пуассона в прямоугольной области методом '
            'конечных разностей. Постановка задачи (вариант G=%d, S=%d):' % (g, s))
        D.eq('∇²U = F(x,y),   Ω = (0 < x < l₁, 0 < y < l₂)')
        D.eq('F(x,y) = −8(s/l₁ + g/l₂) = −8(%d/%d + %d/%d) = %s' % (s, l1, g, l2, f(c)))
        D.p('Краевые условия: при x=0 и x=l₁:  U = φ₁(y) = φ₂(y) = 4·(g/l₂)·y(l₂−y) = %s·y(%d − y)'
            % (f(4 * g / l2), l2))
        D.p('при y=0 и y=l₂:  U = φ₃(x) = φ₄(x) = 4·(s/l₁)·x(l₁−x) = %s·x(%d − x)' % (f(4 * s / l1), l1))
        D.p('l₁ = 1 + s%%2 = %d,  l₂ = 1 + s%%3 = %d;   V₁, V₂, V₃ = (3(g+s+vt))%%4' % (l1, l2))
        self.header(3)
        D.p('g = %d;  s = %d;  l₁ = %d;  l₂ = %d;  n₁ = %d;  n₂ = %d;  V₁ = %d;  V₂ = %d;  V₃ = %d.'
            % (g, s, l1, l2, N1, N2, V[0], V[1], V[2]), bold=True)
        D.p('(V₁ — точки, V₂ — каркас, V₃ — поверхность; V=0 — вид из (0,0), V=1 — из (l₁,0), '
            'V=2 — из (l₁,l₂), V=3 — из (0,l₂))', italic=True, size=11)
        D.box('Скриншот текста программы', self.code(3), width=Cm(16))

        D.p('Ручной счёт и проверка программы для N₁=4 и N₂=2', bold=True)
        n1, n2 = 4, 2
        h1, h2 = l1 / n1, l2 / n2
        a1, a2 = 1 / h1 ** 2, 1 / h2 ** 2
        den = 2 * a1 + 2 * a2
        D.p('h₁ = l₁/4 = %s,  h₂ = l₂/2 = %s;  1/h₁² = %s,  1/h₂² = %s,  2/h₁² + 2/h₂² = %s.'
            % (f(h1), f(h2), f(a1), f(a2), f(den)))
        U = np.zeros((n2 + 1, n1 + 1))
        rows = []
        for i in range(n2 + 1):
            y = h2 * i
            for j in range(n1 + 1):
                x = h1 * j
                if j in (0, n1):
                    U[i, j] = 4 * g / l2 * y * (l2 - y)
                if i in (0, n2):
                    U[i, j] = 4 * s / l1 * x * (l1 - x)
        D.p('Вычисление краевых условий (i — номер строки по y, j — номер столбца по x):')
        rows = [['u₀%d = u₂%d = φ₃(%s) = %s' % (j, j, f(h1 * j), f(U[0, j])) for j in range(5)],
                ['u₀₀ = u₀₄ = φ₁(0) = 0', 'u₁₀ = u₁₄ = φ₁(%s) = %s' % (f(h2), f(U[1, 0])),
                 'u₂₀ = u₂₄ = φ₁(%s) = 0' % f(l2), '', '']]
        D.table(['x = 0', 'x = h₁', 'x = 2h₁', 'x = 3h₁', 'x = l₁'], rows)
        D.p('Итерационная формула метода Зейделя:')
        D.eq('u⁽ᵏ⁾ᵢⱼ = [ (u⁽ᵏ⁾ᵢ₋₁,ⱼ + u⁽ᵏ⁻¹⁾ᵢ₊₁,ⱼ)/h₂² + (u⁽ᵏ⁾ᵢ,ⱼ₋₁ + u⁽ᵏ⁻¹⁾ᵢ,ⱼ₊₁)/h₁² − F ] / (2/h₁² + 2/h₂²)')
        D.eq('u⁽ᵏ⁾₁ⱼ = [ %s·(u₀ⱼ + u₂ⱼ) + %s·(u₁,ⱼ₋₁ + u₁,ⱼ₊₁) + %s ] / %s' % (f(a2), f(a1), f(-c), f(den)))
        D.p('k=0:  u₁₁⁽⁰⁾ = u₁₂⁽⁰⁾ = u₁₃⁽⁰⁾ = 0 — начальные значения.')
        hist = {1: [0], 2: [0], 3: [0]}
        for k in (1, 2, 3):
            D.p('k=%d:' % k, bold=True)
            for j in (1, 2, 3):
                num = a2 * (U[0, j] + U[2, j]) + a1 * (U[1, j - 1] + U[1, j + 1]) - c
                D.eq('u₁%d⁽%d⁾ = [%s·(%s + %s) + %s·(%s + %s) + %s] / %s = %s'
                     % (j, k, f(a2), f(U[0, j]), f(U[2, j]), f(a1), f(U[1, j - 1], 3), f(U[1, j + 1], 3),
                        f(-c), f(den), f(num / den, 3)))
                U[1, j] = num / den
                hist[j].append(U[1, j])
        D.p('Ответ: u₁₁ ≈ %s,  u₁₂ ≈ %s,  u₁₃ ≈ %s' % (f(U[1, 1], 3), f(U[1, 2], 3), f(U[1, 3], 3)), bold=True)
        # сетка с результатами
        fig, ax = plt.subplots(figsize=(10, 5))
        for j in range(5):
            ax.plot([j * h1, j * h1], [0, l2], 'k-', lw=0.8)
        for i in range(3):
            ax.plot([0, l1], [i * h2, i * h2], 'k-', lw=0.8)
        for i in range(3):
            for j in range(5):
                inner = (i == 1 and 0 < j < 4)
                ax.plot(j * h1, i * h2, 'o', color='red' if inner else 'black', ms=8 if inner else 4)
                ax.text(j * h1 + 0.01 * l1, i * h2 - 0.06 * l2, '(%d,%d)' % (i, j), fontsize=8, style='italic')
                if inner:
                    ax.text(j * h1 + 0.02 * l1, i * h2 - 0.04 * l2, '\n'.join('k=%d: %s' % (q, f(v, 3)) for q, v in enumerate(hist[j])),
                            fontsize=8, va='bottom', color='darkred')
                else:
                    ax.text(j * h1 - 0.03 * l1, i * h2 + 0.03 * l2, f(U[i, j], 2), fontsize=9, color='blue')
        ax.set_xlim(-0.08 * l1, 1.1 * l1); ax.set_ylim(l2 * 1.12, -0.12 * l2)
        ax.set_xlabel('x (j)'); ax.set_ylabel('y (i)')
        ax.set_title('Конечно-разностная сетка N1=4, N2=2 и результаты итераций k=0,1,2,3')
        fig.savefig(self.path('rab3_grid.png'), dpi=110, bbox_inches='tight'); plt.close(fig)
        D.img(self.path('rab3_grid.png'), Cm(16))
        out, con, figs = self.program(3, [s, g, 4, 2, l1, l2, 3, 0.001] + V, 'n4')
        D.box('Скриншот результатов счёта программы по варианту для N₁=4 и N₂=2 с выводом графиков',
              imgs=[con, figs[0]], width=Cm(16))
        out, con, figs = self.program(3, [s, g, N1, N2, l1, l2, 1000, 0.001] + V, 'n%d' % N1)
        D.box('Скриншот результатов счёта программы по варианту (N₁=%d, N₂=%d) с выводом графиков' % (N1, N2),
              imgs=[con, figs[0]], width=Cm(16))
        D.sign(3, self.short)
        D.br()

    # ------------------------------------------------------------------ Работа 4
    def rab4(self):
        D, g, s = self.doc, self.g, self.s
        l = self.S % 4 + 1
        N = self.S % 4 + 10
        c = 0.02 * (g + s)
        D.p('Практическая работа № 4', italic=True, center=True)
        D.h('ЗАДАЧА ОБ ИЗГИБЕ КОНСОЛИ (задача Коши)', 14)
        D.p('Задание. Определить прогиб консоли (решить задачу Коши) методом Эйлера.')
        D.eq('y″(x) = M(x)/EJ(x) · √[1 + (y′(x))²]³,  x > 0;   y(0) = 0,  y′(0) = 0')
        D.p('Система 1-го порядка:  z′ = f(x,z),  y′ = z,  y(0)=0,  z(0)=0,  f(x,z) = M(x)/EJ · √(1+z²)³.')
        D.p('Схема:  zᵢ₊₁ = zᵢ + h·f(xᵢ, zᵢ),   yᵢ₊₁ = yᵢ + h/2·(zᵢ + zᵢ₊₁),   i = 0, 1, …, N−1.')
        self.header(4)
        D.p('g = %d;  s = %d;  l = (g+s)%%4+1 = %d;  N = (g+s)%%4+10 = %d' % (g, s, l, N), bold=True)
        D.p('M(x) = 1/√[1 + (cx)²]³ = 1/√[1 + (%s·x)²]³,   EJ = c⁻¹ = %s,   c = 0.02(g+s) = %s'
            % (f(c), f(1 / c), f(c)), bold=True)
        D.p('f(x, z) = c·M(x)·√(1+z²)³ = %s·M(x)·(1+z²)^1.5' % f(c))
        D.box('Скриншот текста программы', self.code(4), width=Cm(14))
        n = 4
        h = l / n
        D.p('Ручной счёт (N=4)', bold=True)
        D.p('Отрезок [0, %d] делим на 4 части: h = %s;  x₀=0, x₁=%s, x₂=%s, x₃=%s, x₄=%s.'
            % (l, f(h), f(h), f(2 * h), f(3 * h), f(4 * h)))
        x, y, z = 0.0, 0.0, 0.0
        rows = []
        for i in range(n + 1):
            Mv = 1 / (1 + (c * x) ** 2) ** 1.5
            fv = c * Mv * (1 + z * z) ** 1.5
            line = 'i=%d:  x%d = %s,  z%d = %s,  y%d = %s' % (i, i, f(x), i, f(z, 6), i, f(y, 6))
            D.p(line, bold=True)
            if i < n:
                D.p('      M%d = (1 + (%s·%s)²)^(−1.5) = %s;   f%d = %s·%s·(1 + %s²)^1.5 = %s'
                    % (i, f(c), f(x), f(Mv, 6), i, f(c), f(Mv, 6), f(z, 6), f(fv, 6)))
                zn = z + h * fv
                yn = y + h / 2 * (z + zn)
                D.p('      z%d = %s + %s·%s = %s;   y%d = %s + %s·(%s + %s) = %s'
                    % (i + 1, f(z, 6), f(h), f(fv, 6), f(zn, 6), i + 1, f(y, 6), f(h / 2), f(z, 6), f(zn, 6), f(yn, 6)))
            rows.append([str(i), f(x), f(z, 6), f(y, 6)])
            if i < n:
                x, y, z = x + h, yn, zn
        D.p('Ответ: прогиб y = [%s]' % ',  '.join(r[3] for r in rows), bold=True)
        out, con, figs = self.program(4, [g, s, l, 4, 0, 0, 0], 'n4')
        D.p('График полученной функции:')
        D.img(figs[0], Cm(13))
        D.box('Скриншот результатов счёта программы по варианту для N=4', con, width=Cm(11))
        out, con, figs = self.program(4, [g, s, l, N, 0, 0, 0], 'n%d' % N)
        D.box('Результаты счёта на ЭВМ варианта  N=%d' % N, con, width=Cm(11))
        D.box('Скриншот результатов счёта программы по варианту', figs[0], width=Cm(14))
        D.sign(4, self.short)
        D.br()

    # ------------------------------------------------------------------ Работа 5
    def rab5(self):
        D, g, s = self.doc, self.g, self.s
        n = 8 + self.S % 3
        kmax = 100 + s % 10
        D.p('Практическая работа № 5', italic=True, center=True)
        D.h('ЗАДАЧА ТЕПЛОПРОВОДНОСТИ', 14)
        D.p('Задание. Вычислить методом конечных разностей по явной схеме распределение температуры по толщине стены.')
        D.eq('∂u/∂t = α·∂²u/∂x² + f(x,t),  0 < x < l,  t > 0;   u(0,t) = φ₀(t),  u(l,t) = φₗ(t),  u(x,0) = ψ(x)')
        D.p('f(x,t) = 0;  α = 1;  φ₀(t) = g = %d;  φₗ(t) = s = %d;  l = 1;' % (g, s))
        D.p('ψ(x) = g + (g+3s)x − 2(g+s)x² = %d + %dx − %dx²' % (g, g + 3 * s, 2 * (g + s)))
        D.p('Шаг по времени из условия устойчивости τ = h²/(2α). Явная схема:')
        D.eq('uᵢᵏ⁺¹ = uᵢᵏ + τα/h²·(uᵢ₋₁ᵏ − 2uᵢᵏ + uᵢ₊₁ᵏ),   i = 1,…,n−1,   k = 0,1,2,…')
        self.header(5)
        D.p('g = %d;  s = %d;  l = 1;  α = 1;  n = 8+(g+s)%%3 = %d;  kmax = 100+s%%10 = %d;' % (g, s, n, kmax), bold=True)
        D.p('Решение на ЭВМ: h = 1/%d = %s, τ = h²/2 = %s; печать при k = 0, 1, 2, 10, 20, …, %d.'
            % (n, f(1 / n, 5), f(1 / n / n / 2, 6), kmax))
        D.box('Скриншот текста программы', self.code(5), width=Cm(15))
        D.p('Ручной счёт (n = 4, k = 0, 1, 2)', bold=True)
        D.p('h = 1/4 = 0.25;  τ = h²/(2α) = 1/32 = 0.03125;  τα/h² = 0.5, поэтому для внутренних точек:')
        D.eq('uᵢᵏ⁺¹ = 0.5·(uᵢ₋₁ᵏ + uᵢ₊₁ᵏ),   i = 1, 2, 3')
        D.p('Начальные значения: uᵢ⁰ = %d + %d·xᵢ − %d·xᵢ²,  xᵢ = i/4;   граничные: u₀ᵏ = %d,  u₄ᵏ = %d.'
            % (g, g + 3 * s, 2 * (g + s), g, s))
        u = np.array([g + (g + 3 * s) * x - 2 * (g + s) * x * x for x in np.arange(5) / 4])
        for i in range(5):
            x = i / 4
            D.p('   u%d⁰ = %d + %d·%s − %d·%s² = %s' % (i, g, g + 3 * s, f(x), 2 * (g + s), f(x), f(u[i])))
        rows = [['0', '0'] + [f(v) for v in u]]
        for k in (1, 2, 3):
            un = u.copy()
            for i in (1, 2, 3):
                un[i] = 0.5 * (u[i - 1] + u[i + 1])
            D.p('k=%d:  u₁ = 0.5(%s + %s) = %s;  u₂ = 0.5(%s + %s) = %s;  u₃ = 0.5(%s + %s) = %s'
                % (k, f(u[0]), f(u[2]), f(un[1]), f(u[1]), f(u[3]), f(un[2]), f(u[2]), f(u[4]), f(un[3])))
            u = un
            rows.append([str(k), '%d/32' % k] + [f(v) for v in u])
        D.p('Результаты счёта:')
        D.table(['k', 't', 'u₀', 'u₁', 'u₂', 'u₃', 'u₄'], rows)
        out, con, figs = self.program(5, [s, g, 4, 1, 3, 1], 'n4')
        D.box('Скриншот результатов счёта программы по варианту для n=4 и kmax=3', imgs=[con, figs[0]], width=Cm(13))
        out, con, figs = self.program(5, [s, g, n, 10, 20, 30, kmax, 1], 'n%d' % n)
        D.box('Результаты счёта на ЭВМ варианта  n=%d  kmax=%d' % (n, kmax), con, width=Cm(16))
        D.box('Скриншот результатов счёта программы по варианту', figs[0], width=Cm(14))
        D.sign(5, self.short)
        D.br()

    # ------------------------------------------------------------------ Работа 6
    def rab6(self):
        D, g, s = self.doc, self.g, self.s
        D.p('Практическая работа № 6', italic=True, center=True)
        D.h('ЗАДАЧА ЛИНЕЙНОГО ПРОГРАММИРОВАНИЯ', 14)
        D.p('Задание: Решить задачу линейного программирования (вариант G=%d, S=%d).' % (g, s))
        D.p('Найти максимум и точку максимума функции  Z = s·x₁ + g·x₂ = %d·x₁ + %d·x₂  при ограничениях:' % (s, g))
        cons = [('−x₁/g − x₂/s + 0.25 ≤ 0', '−x₁/%d − x₂/%d + 0.25 ≤ 0' % (g, s)),
                ('−s·x₁ + 2g·x₂ − g·s ≤ 0', '−%d·x₁ + %d·x₂ − %d ≤ 0' % (s, 2 * g, g * s)),
                ('2s·x₁ − g·x₂ − g·s ≤ 0', '%d·x₁ − %d·x₂ − %d ≤ 0' % (2 * s, g, g * s)),
                ('x₁ ≥ 0', 'x₁ ≥ 0'), ('x₂ ≥ 0', 'x₂ ≥ 0')]
        D.table(['Общий вид', 'Вариант %d' % s], [list(c) for c in cons])
        self.header(6)
        D.p('Решение задачи на ЭВМ. Матричная формулировка: найти max z = (c̄, x̄) при A·x̄ ≤ b̄, x̄ ≥ 0, где', bold=True)
        D.mat([[s], [g]], label='c̄ =')
        D.mat([[f(-1 / g, 4), f(-1 / s, 4)], [f(-s), f(2 * g)], [f(2 * s), f(-g)]], label='A =')
        D.mat([['−0.25'], [str(g * s)], [str(g * s)]], label='b̄ =')
        D.p('Так как linprog ищет минимум, передаём вектор −c̄ (max Z = −min(−Z)).')
        D.box('Скриншот текста программы', self.code(6), width=Cm(14))

        D.p('Ручной счёт', bold=True)
        D.p('Графическое решение задачи (построение многоугольника ограничений, прямой z=0 и определение точки максимума).')
        D.p('а) Граничные прямые:')
        D.p('   l₁:  x₁/%d + x₂/%d = 0.25   — проходит через точки (%s; 0) и (0; %s);' % (g, s, f(g / 4), f(s / 4)))
        D.p('   l₂:  −%d·x₁ + %d·x₂ = %d  ⇔  x₂ = %s·x₁ + %s   — через (0; %s) и (%d; %d);'
            % (s, 2 * g, g * s, f(s / (2 * g)), f(s / 2), f(s / 2), g, s))
        D.p('   l₃:  %d·x₁ − %d·x₂ = %d  ⇔  x₂ = %s·x₁ − %d   — через (%s; 0) и (%d; %d).'
            % (2 * s, g, g * s, f(2 * s / g), s, f(g / 2), g, s))
        D.p('б) Пробная точка O(0;0): для l₁: 0.25 ≤ 0 — неверно, значит допустима полуплоскость, не содержащая O; '
            'для l₂ и l₃: −%d ≤ 0 — верно, допустимы полуплоскости, содержащие O.' % (g * s))
        P = [(g / 4, 0), (g / 2, 0), (g, s), (0, s / 2), (0, s / 4)]
        D.p('в) ОДР — пятиугольник с вершинами  A(%s; 0),  B(%s; 0),  C(%d; %d),  D(0; %s),  E(0; %s).'
            % (f(g / 4), f(g / 2), g, s, f(s / 2), f(s / 4)))
        D.p('г) Градиент целевой функции  n̄ = (%d; %d), линия уровня z = 0:  %d·x₁ + %d·x₂ = 0.' % (s, g, s, g))
        D.p('д) Перемещая линию уровня в направлении градиента, последней точкой ОДР будет вершина C — '
            'пересечение прямых l₂ и l₃:')
        D.eq('−%d·x₁ + %d·x₂ = %d,   %d·x₁ − %d·x₂ = %d   ⇒   x₁ = %d,  x₂ = %d' % (s, 2 * g, g * s, 2 * s, g, g * s, g, s))
        vals = ['Z(%s) = %s' % (n, f(s * p[0] + g * p[1])) for n, p in zip('ABCDE', P)]
        D.p('Проверка по вершинам:  ' + ';  '.join(vals) + '.')
        D.p('Ответ:  max Z = Z(%d; %d) = %d·%d + %d·%d = %d,   x₁ = %d,  x₂ = %d.' % (g, s, s, g, g, s, 2 * g * s, g, s), bold=True)
        # рисунок
        fig, ax = plt.subplots(figsize=(7, 7))
        X = np.linspace(-0.5, g * 1.4, 200)
        ax.plot(X, s * (0.25 - X / g), 'r', label='l₁: x₁/%d + x₂/%d = 0.25' % (g, s))
        ax.plot(X, (g * s + s * X) / (2 * g), 'g', label='l₂: −%dx₁ + %dx₂ = %d' % (s, 2 * g, g * s))
        ax.plot(X, (2 * s * X - g * s) / g, 'b', label='l₃: %dx₁ − %dx₂ = %d' % (2 * s, g, g * s))
        ax.plot(X, -s * X / g, 'k--', label='z = 0: %dx₁ + %dx₂ = 0' % (s, g))
        ax.fill([p[0] for p in P], [p[1] for p in P], color='yellow', alpha=0.5, label='ОДР')
        for n_, p in zip('ABCDE', P):
            ax.plot(*p, 'ko', ms=4)
            ax.annotate(n_, p, textcoords='offset points', xytext=(5, 5))
        sc = 0.5 * g / s
        ax.annotate('', xy=(s * sc * 1.0, g * sc * 1.0), xytext=(0, 0),
                    arrowprops=dict(arrowstyle='->', color='m', lw=2))
        ax.text(s * sc, g * sc, '  n̄=(%d;%d)' % (s, g), color='m')
        ax.plot(X, (2 * g * s - s * X) / g, 'k:', label='z = %d (через C)' % (2 * g * s))
        ax.plot(g, s, 'r*', ms=15)
        ax.axhline(0, color='gray', lw=0.8); ax.axvline(0, color='gray', lw=0.8)
        ax.set_xlim(-0.3 * g, 1.3 * g); ax.set_ylim(-0.3 * s, 1.3 * s)
        ax.set_xlabel('x₁'); ax.set_ylabel('x₂'); ax.grid(alpha=0.3); ax.legend(fontsize=8, loc='upper left')
        ax.set_title('Вариант № %d: max Z = %d в точке C(%d; %d)' % (s, 2 * g * s, g, s))
        fig.savefig(self.path('rab6_geom.png'), dpi=110, bbox_inches='tight'); plt.close(fig)
        D.img(self.path('rab6_geom.png'), Cm(13))
        out, con, figs = self.program(6, [g, s], 'run')
        D.box('Результаты счёта на ЭВМ варианта. Скриншот результатов счёта программы по варианту', con, width=Cm(14))
        D.sign(6, self.short)
        D.br()

    # ------------------------------------------------------------------ Работа 7
    def rab7(self):
        D, g, s = self.doc, self.g, self.s
        l = self.S % 4 + 1
        N = self.S % 4 + 9
        EJ, P = g / 8, 48 * s
        kk = (g + s) / 25
        Mf = lambda x: kk * (2 * EJ + P * x * (l - x))
        D.p('Практическая работа № 7', italic=True, center=True)
        D.h('МЕТОД КОНЕЧНЫХ ЭЛЕМЕНТОВ (МКЭ)', 14)
        D.p('Задание: Решить задачу об изгибе растянуто-изогнутой балки методом конечных элементов '
            '(вариант G=%d, S=%d). Найти функцию y(x), при которой функционал' % (g, s))
        D.eq('Φ(y) = ½∫₀ˡ (EJ·(y′)² + P·y²) dx − ∫₀ˡ M(x)·y dx')
        D.p('принимает минимальное значение;  y(0) = y(l) = 0.')
        D.p('EJ = G/8 = %s;   P = 48S = %d;   l = (G+S)%%4+1 = %d;   N = (G+S)%%4+9 = %d' % (f(EJ), P, l, N), bold=True)
        D.p('M(x) = (g+s)/25·[2EJ + P·x(l−x)] = %s·[%s + %d·x(%d − x)]' % (f(kk), f(2 * EJ), P, l), bold=True)
        self.header(7)
        D.p('Решение задачи на ЭВМ для N = %d точек (%d конечных элементов), h = %d/%d = %s.' % (N, N - 1, l, N - 1, f(l / (N - 1))))
        D.p('Конечно-элементная схема: узлы 1, 2, …, %d;  элемент e соединяет узлы e и e+1;  y₁ = y%d = 0.' % (N, N))
        D.box('Скриншот текста программы', self.code(7), width=Cm(14))

        D.p('Ручной счёт (N=4)', bold=True)
        h = l / 3
        D.p('N = 4 узла — 3 конечных элемента, h = l/3 = %s;   x₁=0, x₂=%s, x₃=%s, x₄=%d.' % (f(h), f(h), f(2 * h), l))
        a, b = EJ / h, P * h / 6
        K = np.array([[a + 2 * b, -a + b], [-a + b, a + 2 * b]])
        D.p('Локальные матрицы жёсткости (i = 1, 2, 3):')
        D.eq('Kⁱ = EJ/h·[1 −1; −1 1] + P·h/6·[2 1; 1 2] = %s·[1 −1; −1 1] + %s·[2 1; 1 2]' % (f(a), f(b)))
        D.mat(K.tolist(), label='Kⁱ =')
        D.p('Локальные векторы нагрузки  Rⁱ = Mᵢ·h/2·(1; 1),  Mᵢ = M(xᵢ + h/2):')
        Rl = []
        for i in (1, 2, 3):
            xm = (i - 0.5) * h
            Mi = Mf(xm)
            Rl.append(Mi * h / 2)
            D.p('M%d = %s·[%s + %d·%s·(%d − %s)] = %s;    R%d = %s·%s/2·(1; 1) = (%s; %s)'
                % (i, f(kk), f(2 * EJ), P, f(xm), l, f(xm), f(Mi), i, f(Mi), f(h), f(Rl[-1]), f(Rl[-1])))
        Kt = np.zeros((4, 4)); Rt = np.zeros(4)
        for e in range(3):
            Kt[e:e + 2, e:e + 2] += K
            Rt[e:e + 2] += Rl[e]
        D.p('Общие матрица жёсткости и вектор нагрузки без учёта закреплений:')
        D.mat(Kt.tolist(), aug=list(Rt), label='K̃ | R̃ =')
        Kc = Kt.copy(); Rc = Rt.copy()
        for i in (0, 3):
            Kc[i, :] = 0; Kc[:, i] = 0; Kc[i, i] = 1; Rc[i] = 0
        D.p('С учётом закреплений (y₁ = y₄ = 0):')
        D.mat(Kc.tolist(), aug=list(Rc), label='K | R̄ =')
        D.p('Решение системы K·ȳ = R̄. Из симметрии задачи y₂ = y₃, тогда из 2-го уравнения:')
        y2 = Rc[1] / (Kc[1, 1] + Kc[1, 2])
        D.eq('%s·y₂ + %s·y₂ = %s   ⇒   y₂ = %s' % (f(Kc[1, 1]), f(Kc[1, 2]), f(Rc[1]), f(y2)))
        D.p('Ответ: y₁ = 0,  y₂ = %s,  y₃ = %s,  y₄ = 0.' % (f(y2), f(y2)), bold=True)
        out, con, figs = self.program(7, [s, g, l, 4], 'n4')
        D.p('График полученной функции:')
        D.img(figs[0], Cm(13))
        D.box('Проверка программы для N=4', con, width=Cm(11))
        out, con, figs = self.program(7, [s, g, l, N], 'n%d' % N)
        D.box('Результаты счёта на ЭВМ варианта N=%d. Скриншот результатов счёта программы по варианту' % N,
              imgs=[con, figs[0]], width=Cm(16))
        D.sign(7, self.short)

    def build(self, fname):
        self.title()
        for k in range(1, 8):
            getattr(self, 'rab%d' % k)()
        path = os.path.join(self.out, fname)
        self.doc.save(path)
        with open(os.path.join(self.out, 'protocol.txt'), 'w', encoding='utf-8') as fo:
            for tag, txt in self.log:
                fo.write('=' * 20 + ' ' + tag + '\n' + txt + '\n')
        return path


if __name__ == '__main__':
    for name, short, s in STUDENTS:
        surname = short.split()[0]
        outdir = os.path.join(ROOT, 'out', 'v%02d_%s' % (s, surname))
        w = Work(name, short, s, outdir)
        print(w.build('Рабочая_тетрадь_вариант_%d_%s.docx' % (s, surname)))
