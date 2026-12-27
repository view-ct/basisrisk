"""Plan P11: the example runs from another folder, on made-up data, the same every time."""
import pathlib,subprocess,sys
SCRIPT=pathlib.Path(__file__).parents[1]/'examples/compare_datasets.py'

def test_example_runs_and_repeats(tmp_path):
    runs=[subprocess.run([sys.executable,str(SCRIPT)],cwd=tmp_path,capture_output=True,text=True) for _ in range(2)]
    for r in runs: assert r.returncode==0,r.stderr
    assert runs[0].stdout.splitlines()[0]=='Made-up data. This shows how to run the comparison, not a result.'
    assert runs[0].stdout==runs[1].stdout
