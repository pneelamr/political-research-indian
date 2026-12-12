"""Check only named, generated files via temporary copies. Invoke with the same Python as build.py."""
import subprocess,sys,hashlib,json,shutil
from pathlib import Path
from build import SUBJECTS,ROOT,dump
BASE=Path('/private/tmp/india1950s-qa')
BASE.mkdir(exist_ok=True)
tools=ROOT/'research'/'murli-manohar-joshi'
for slug in sys.argv[1:]:
    original=ROOT/(SUBJECTS[slug]+'_Political_Research.xlsx')
    report=ROOT/'research'/slug/'validation.json'
    data=json.loads(report.read_text())
    assert data['workbook_sha256']==hashlib.sha256(original.read_bytes()).hexdigest()
    folder=BASE/slug/data['workbook_sha256'][:10]
    folder.mkdir(parents=True,exist_ok=True)
    temp,export,pdf=[folder/f for f in ['input.xlsx','export.xlsx','render.pdf']]
    print('Checking',slug,folder,flush=True)
    try:
        if not (pdf.is_file() and export.is_file()):
            shutil.copyfile(original,temp)
            subprocess.run(['osascript',tools/'numbers_qa.applescript',temp,export,pdf],check=True,timeout=210)
        subprocess.run([sys.executable,tools/'check_recalculation.py',report,original,export,'--engine','Numbers Creator Studio'],check=True)
    except Exception as exc:print('Review required',slug,exc,flush=True)
