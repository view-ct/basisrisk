"""Terminal picture of the example command in README.md, drawn from its real output: notes/launch/command.png.
Only wrapping is changed. Markers in [ ] say where lines are left out; the title says that the example index is made up.
The text drawn is also stored in the picture, so that tests/test_web.py sees when the command prints something else.
Run: python code/web_picture.py"""
import os, re, shlex, subprocess, sys, textwrap
from pathlib import Path
R = Path(__file__).resolve().parents[1]; OUT = R/'notes/launch/command.png'
COLS, SIZE, STEP, PAD = 52, 32, 44, 40   # few columns, so that it can be read on a phone
TITLE, VERDICT = 'example index is made up', 'Not shown to be better than no insurance.'
def run():
    """The command as README.md gives it, and what it prints."""
    cmd, = re.findall(r'^    (python -m basisrisk test .*)$', (R/'README.md').read_text(encoding='utf8'), re.M)
    r = subprocess.run([sys.executable, *shlex.split(cmd)[1:]], cwd=R, env={**os.environ, 'PYTHONIOENCODING': 'utf8'}, capture_output=True, text=True, encoding='utf8', check=True)
    return cmd, r.stdout.splitlines()
def choose(out):
    """(kind, line) in order: the table around the worst unpaid year, then 'Paid in' to 'Base premium'."""
    head = next(i for i, l in enumerate(out) if l.split()[:2] == ['year', 'index'])
    rows = [i for i, l in enumerate(out) if re.match(r'\s+\d{4}\s', l)]
    unpaid = [i for i in rows if out[i].split()[-1] == 'worst' and float(out[i].split()[3]) == 0]
    bad = max(unpaid, key=lambda i: float(out[i].split()[2]))
    a, b = max(rows[0], bad-2), min(rows[-1], bad+2); first = next(i for i, l in enumerate(out) if l.startswith('Paid in')); last = next(i for i, l in enumerate(out) if l.startswith('Base premium'))
    left = lambda n, what: [('left', f'[{n} {what} left out]')] if n else []
    return [*left(sum(map(bool, map(str.strip, out[:head]))), 'lines'), ('text', out[head].rstrip()), *left(a-rows[0], 'years'),
            *(('bad' if i == bad else 'text', out[i]) for i in range(a, b+1)), *left(rows[-1]-b, 'years'), ('text', ''),
            *(('verdict' if l == VERDICT else 'text', l) for l in out[first:last+1]), ('text', ''), *left(sum(map(bool, map(str.strip, out[last+1:]))), 'lines of notes')]
def wrap(line, end=''):
    pad = ' '*(len(line)-len(line.lstrip())+2)
    p = textwrap.wrap(line, COLS-len(end), subsequent_indent=pad, drop_whitespace=True, break_long_words=False, break_on_hyphens=False) or ['']
    return [q+end for q in p[:-1]]+p[-1:]
def draw(cmd, lines):
    from matplotlib import get_data_path
    from PIL import Image, ImageDraw, ImageFont
    from PIL.PngImagePlugin import PngInfo
    font = lambda bold, size=SIZE: ImageFont.truetype(str(Path(get_data_path())/f"fonts/ttf/DejaVuSansMono{'-Bold' if bold else ''}.ttf"), size)
    style = {'cmd': ('#ffffff', True), 'text': ('#d5dbe3', False), 'left': ('#8f9bab', False), 'bad': ('#ffb454', True), 'verdict': ('#1b1204', True)}
    todo = [('cmd', q) for q in wrap('$ '+cmd, ' \\')]+[('text', '')]+[(k, q) for k, l in lines for q in wrap(l)]
    w = int(PAD*2+COLS*font(False).getlength('0')); bar = 64
    im = Image.new('RGB', (w, bar+PAD*2+STEP*len(todo)), '#12161c'); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, bar), fill='#252c36'); d.text((w/2, bar/2), TITLE, font=font(False, 28), fill='#d5dbe3', anchor='mm')
    for n, (k, t) in enumerate(todo):
        y = bar+PAD+n*STEP; colour, bold = style[k]
        if k == 'verdict': d.rectangle((PAD-14, y-3, w-PAD+14, y+STEP-3), fill='#ffb454')
        d.text((PAD, y+STEP/2-3), t, font=font(bold), fill=colour, anchor='lm')
    info = PngInfo(); info.add_text('drawn', stored(cmd, lines)); im.quantize(32).save(OUT, optimize=True, pnginfo=info)
def stored(cmd, lines): return '\n'.join([TITLE, '$ '+cmd, *(l for _, l in lines)])
if __name__ == '__main__':
    cmd, out = run(); draw(cmd, choose(out)); print(OUT.relative_to(R), OUT.stat().st_size, 'bytes')
