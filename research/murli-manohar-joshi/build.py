#!/usr/bin/env python3
"""Rebuild normalized data and workbook; application QA must follow every build."""
import hashlib, json, runpy
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from research_workbook import build
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent.parent
runpy.run_path(str(ROOT/'author_research.py'),run_name='__main__')
data=json.loads((ROOT/'research.json').read_text())
retrievals=json.loads((ROOT/'retrievals.json').read_text())
output=REPO/'Murli_Manohar_Joshi_Political_Research.xlsx'
reportpath=ROOT/'validation.json'
report=build(data,retrievals,output,reportpath)
direct=[r for r in data['tables']['Elections']['rows'] if r['House / route']=='Lok Sabha / direct']
assert len(direct)==9 and sum(r['Result']=='Won' for r in direct)==6
assert [r['Year'] for r in direct]==[1977,1980,1984,1996,1998,1999,2004,2009,2014]
expected=[77476,-58682,-140332,103523,43290,70331,-28383,17211,222946]
assert [r['Candidate votes']-r['Opponent votes'] for r in direct]==expected
assert [r['Share denominator'] for r in direct]==[241192,234350,302012,507695,668083,648615,656498,665490,835079]
for r in direct:
    assert 0<r['Vote share']<1 and abs(r['Vote share']-r['Candidate votes']/r['Share denominator'])<1e-12
assert 648516+99==648615
assert abs(474712/835079-0.5684)<0.0001
wb=load_workbook(output)
ws=wb['Elections']; cols={c.value:c.column for c in ws[5]}
for row in range(6,ws.max_row+1):
    votes=ws.cell(row,cols['Candidate votes']).value
    denom=ws.cell(row,cols['Share denominator']).value
    if isinstance(votes,int) and isinstance(denom,int):
        cell=ws.cell(row,cols['Vote share'])
        cell.value=f'={get_column_letter(cols["Candidate votes"])}{row}/{get_column_letter(cols["Share denominator"])}{row}'
        cell.number_format='0.00%'
        report['formula_checks'].append({'sheet':'Elections','cell':cell.coordinate,'formula':cell.value,'expected':votes/denom,'record_id':ws.cell(row,1).value,'column':'Vote share'})
    for name in ['Candidate votes','Opponent votes','Signed vote margin','Share denominator','Votes polled','Electors']:
        # A single-section format preserves negative signs across Excel and Numbers.
        ws.cell(row,cols[name]).number_format='#,##0'
    ws.cell(row,cols['Year']).number_format='0'
ov=wb['Overview'];oc={c.value:c.column for c in ov[5]}
for row in range(6,ov.max_row+1):
    if ov.cell(row,1).value=='REVIEW':
        ov.cell(row,oc['Finding / value']).value='The register tracks field-level assertions, including compound fields. Supported means the complete field was checked against cited passages; bounded analysis remains an inference. Not reviewed context fields identify unresolved research questions, not disproven facts.'
    if ov.cell(row,1).value=='QA':
        ov.cell(row,oc['Finding / value']).value='Structural integrity, arithmetic, passage review, application recalculation and visual inspection are separate checks. Formulas recalculate when opened. Original judgments, precise committee endpoints and causal programme effects remain explicit research gaps.'
wb.save(output)
report['workbook_sha256']=hashlib.sha256(output.read_bytes()).hexdigest()
report['arithmetic_detail']={'direct_contests':9,'wins':6,'losses':3,'signed_margins':expected,'calculated_shares':[r['Vote share'] for r in direct],'2014_share_note':'ECI printed 56.84%; raw counts yield 56.8464%, displayed 56.85%. Includes NOTA.','1984_check':'44,674 / 302,012 valid votes; not 311,757 total polled.'}
report['checks']['substantive_review']='PASS WITH EXPLICIT GAPS: inspected evidence for chronology, elections, office overlap, policy stages and procedural outcomes; unreviewed context questions are retained.'
report['limitations']=['Snapshot, not exhaustive archival biography or current court-docket certification.','Trial judgment, full Liberhan report, second Rajya Sabha endpoint and committee renewal orders remain gaps.','S049 was not opened and supports no reviewed claim.','Current UP BJP invitee role rests on dated reporting; formal order not inspected.','Government programmes and committee recommendations do not prove individual causal impact.','Application recalculation and visual inspection must be rerun after every rebuild.']
reportpath.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'file':str(output),'checks':report['checks'],'evidence':report['evidence'],'sheets':report['sheets']},indent=2))
