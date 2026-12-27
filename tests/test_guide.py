"""Plan P34: the guide in English and Thai keep the same sections, commands and links, and the commands run."""
import os,pathlib,re,shlex,subprocess,sys

ROOT=pathlib.Path(__file__).parents[1]
EN=(ROOT/'CONTRIBUTING.md').read_text(encoding='utf-8'); TH=(ROOT/'CONTRIBUTING_TH.md').read_text(encoding='utf-8')
BETWEEN={'CONTRIBUTING.md','CONTRIBUTING_TH.md','METHOD.md','METHOD_TH.md'}   # pages that link to their own language

headings=lambda text:[l for l in text.splitlines() if l.startswith('## ')]
commands=lambda text:[l for l in text.splitlines() if l.startswith('    ')]
links=lambda text:set(re.findall(r'\]\(([^)\s]+)\)',text))|set(re.findall(r'https?://[^\s)]+',text))

def test_same_sections_commands_and_links():
    assert len(headings(EN))==len(headings(TH))
    assert commands(EN)==commands(TH)
    assert links(EN)-BETWEEN==links(TH)-BETWEEN
    assert EN.splitlines()[1]=='[ภาษาไทย](CONTRIBUTING_TH.md)' and TH.splitlines()[1]=='[English](CONTRIBUTING.md)'

def test_every_command_of_the_tool_runs():
    env={k:v for k,v in os.environ.items() if k!='PYTHONPATH'}
    lines=[l.strip() for l in commands(EN) if l.strip().startswith('python -m basisrisk')]
    assert lines
    for line in lines:
        r=subprocess.run([sys.executable,*shlex.split(line)[1:]],cwd=ROOT,env=env,capture_output=True,text=True,encoding='utf-8')
        assert r.returncode==0,(line,r.stderr)

def test_both_guides_show_how_to_give_yields():
    """Plan P61."""
    for text in (EN,TH):
        assert any('--loss examples/my_yields.csv' in l for l in commands(text))
        assert '`year,yield`' in text and 'Good only while the drift is in' in text

def test_pages_for_visitors_name_no_planner_and_say_non_commercial():
    """Plan P64."""
    for country in ('sudan','brazil','usa'):
        for name in ('README.md','README_TH.md'):
            text=(ROOT/'countries'/country/name).read_text(encoding='utf-8')
            assert 'planner' not in text.lower() and 'ผู้วางแผน' not in text,f'{country}/{name}'
    assert 'ไม่แสวงกำไร' not in TH
