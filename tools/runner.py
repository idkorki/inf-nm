# Запуск программы работы с заданным вводом: протокол консоли + графики (PNG)
import builtins, io, sys, contextlib, runpy
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

def run(prog, inputs, figprefix):
    inputs = [str(v) for v in inputs]
    it = iter(inputs)
    buf = io.StringIO()
    figs = []
    def fake_input(prompt=''):
        v = next(it)
        buf.write(prompt + v + '\n')
        return v
    def fake_show(*a, **k):
        for num in plt.get_fignums():
            fn = '%s_%d.png' % (figprefix, len(figs) + 1)
            plt.figure(num).savefig(fn, dpi=110, bbox_inches='tight')
            figs.append(fn)
        plt.close('all')
    old_in, old_show = builtins.input, plt.show
    builtins.input, plt.show = fake_input, fake_show
    np.set_printoptions(precision=4, suppress=True, linewidth=90)
    try:
        with contextlib.redirect_stdout(buf):
            runpy.run_path(prog, run_name='__main__')
    finally:
        builtins.input, plt.show = old_in, old_show
        np.set_printoptions()
    return buf.getvalue(), figs
