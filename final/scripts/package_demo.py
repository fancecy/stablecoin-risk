import shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];out=ROOT.parent/'demo/final';out.mkdir(exist_ok=True)
for name in ('index.html','style.css','app.js','data.js','report.html'):shutil.copy2(ROOT/'web'/name,out/name)
for name in ('results','figures','configs'):shutil.copytree(ROOT/name,out/name,dirs_exist_ok=True)
(out/'evidence').mkdir(exist_ok=True)
for name in ('parameter_register.csv','parameter_register.json','source_manifest.json'):shutil.copy2(ROOT/'evidence'/name,out/'evidence'/name)
if (ROOT/'history').exists():
 shutil.copytree(ROOT/'history',out/'history',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
for name in ('manifest.json','audit.json'):shutil.copy2(ROOT/name,out/name)
# Midterm rebuild must carry the final experiment entry rather than creating a broken link.
p=ROOT.parent/'midterm/scripts/build_midterm.py';s=p.read_text()
marker="    for source_file in (ROOT/'midterm_web'/'evidence').glob('data-sources.*'):"
replacement="    final_demo = ROOT.parent/'demo'/'final'\n    if final_demo.exists(): shutil.copytree(final_demo, out/'final', dirs_exist_ok=True)\n"+marker
if 'final_demo = ROOT.parent' not in s:s=s.replace(marker,replacement)
p.write_text(s)
print('Final experiment demo assembled at',out)

import subprocess,sys
subprocess.run([sys.executable,str(ROOT/"scripts/embed_in_midterm.py")],check=True)
