from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import ColorScaleRule
from datetime import date
import hashlib, json, os

OUT='Priyanka_Gandhi_Vadra_Political_Research.xlsx'
sources=[
('S01','Lok Sabha member biography','Lok Sabha','Institutional profile; search-indexed excerpt; live page did not expose readable text','https://sansad.in/ls/members/biography/5836?from=members','Index excerpt: birth 12 Jan 1972, Wayanad, bye-election and committee'),
('S02','Election results: Wayanad bypoll','ElectionsofIndia.org','Secondary result table; not official consolidated result','https://www.electionsofindia.org/by-elections/lok-sabha/2024/kerala/wayanad/','Candidate totals and margin; its vote share differs from other reporting'),
('S03','Priyanka wins Wayanad on debut','The News Minute','Independent journalism','https://www.thenewsminute.com/kerala/priyanka-gandhi-wins-wayanad-with-41-lakh-votes-margin-in-her-poll-debut','Reported winning margin and contrast with earlier election'),
('S04','Official candidate list, Wayanad','Election Commission of India / CEO Kerala','Institutional gazette','https://www.ceo.kerala.gov.in/ceokerala/pdf/BYEELECTION2024/contesting-candidates-4-wayanad.pdf','Candidate and constituency; not consolidated result'),
('S05','Priyanka appointed for UP East','Indian Express','Contemporaneous reporting; inspected search excerpt; original page inaccessible','https://indianexpress.com/article/india/priyanka-gandhi-forays-into-active-politics-appointed-congress-in-charge-of-up-east-5551819/','23 January 2019 appointment'),
('S06','Congress to reserve 40% tickets for women in UP','Indian Express','Contemporaneous reporting','https://indianexpress.com/article/cities/lucknow/congress-to-reserve-40-party-tickets-for-women-in-2022-uttar-pradesh-polls-7579824/','19 October 2021 announcement'),
('S07','Congress plunges to lowest tally in UP','Indian Express','Independent reporting; nominee counts conflict with S08','https://indianexpress.com/elections/congress-plunges-to-lowest-tally-vote-share-in-up-7814363/','Two of 403 seats; reports 159 women nominees'),
('S08','1 out of 148 Congress women candidates wins','New Indian Express','Independent journalism; nominee count conflicts with S07','https://www.newindianexpress.com/india/2022/Mar/12/1-out-of-148-uttar-pradesh-congress-women-candidates-fail-to-make-mark-forfeit-deposits-2429337.html','148 women candidates and one winner reported'),
('S09','Is just fielding more women enough?','Indian Express','Independent retrospective; anonymous party source is attributed','https://indianexpress.com/article/political-pulse/is-just-fielding-more-women-enough-a-congress-lesson-from-up-2022-8949806/lite/','Retrospective criticism of local consultation and nominations'),
('S10','Interview: women and politics','Al Jazeera','Interview; her statements are attributed views','https://www.aljazeera.com/news/2022/3/1/india-congress-priyanka-gandhi-bjp-uttar-pradesh-election-women-candidates','Interview, 1 March 2022: women candidates, manifesto, political framing'),
('S11','Campaigning in family constituencies','TIME','Independent contemporaneous reportage; examples are not representative polling','https://time.com/87439/priyanka-gandhi-vadra-india-elections/','2014 campaign, local impressions and Indira comparisons'),
('S12','Detained en route to Lakhimpur Kheri','Indian Express','Contemporaneous reporting','https://indianexpress.com/article/india/priyanka-gandhi-vadra-detained-on-her-way-to-lakhimpur-kheri-7550785/','Detained while seeking to meet families'),
('S13','Congress leaders meet victims’ families','Indian Express','Contemporaneous reporting','https://indianexpress.com/article/cities/lucknow/lakhimpur-kheri-incident-2-congress-cms-announce-relief-rahul-gandhi-priyanka-meet-farmers-families-7556761/','6 October 2021 visit after detention'),
('S14','Lok Sabha Constitution debate','Indian National Congress','Party source; records event, not independent validation of remarks','https://inc.in/media/speeches/smt-priyanka-gandhi-vadra-mp-lok-sabha-and-general-secretary-aicc-addressed-lok-sabha','13 December 2024 speech participation'),
('S15','Wayanad disaster parliamentary answer','Ministry of Home Affairs / Lok Sabha','Primary document; do not assume question is hers without checking names','https://sansad.in/getFile/loksabhaquestions/annex/187/AU1664_vokFM3.pdf?source=pqals','10 February 2026 answer; rehabilitation financing context'),
('S16','Election petition maintainability reserved','LiveLaw','Court reporting; later disposition may exist; article misstates poll day as 23 Nov','https://www.livelaw.in/high-court/kerala-high-court/kerala-high-court-election-petition-priyanka-gandhi-congress-561238','4 December 2026: court reserved maintainability decision; parties and allegations'),
('S17','Election petition court order','Kerala High Court via LiveLaw','Primary judicial document, reproduced PDF','https://www.livelaw.in/pdf_upload/2026/04/08/20590000001202512-666338.pdf','2026 interlocutory record; consult full order for procedural detail'),
('S18','Kerala High Court issues summons','PTI via ThePrint','Independent wire report','https://theprint.in/india/kerala-hc-issues-summons-to-priyanka-gandhi-on-plea-challenging-her-election-from-wayanad/2654444/','11 June 2025 notice on election petition'),
('S19','Congress MP in Wayanad','Indian National Congress','Party publication; identification of office only','https://inc.in/media/press-releases/smt-priyanka-gandhi-vadra-addressed-the-media-in-wayanad-kerala-2','25 July 2026 describes her as Wayanad MP and AICC general secretary'),
('S20','2024 successful candidates','Election Commission of India','Official general election data, prior to by-election','https://www.eci.gov.in/eci-backend/public/all_files/GE-2024-statistical-report/4-List-Of-Successful-Candidate.pdf','Wayanad 2024 general election: Rahul Gandhi, margin 364422'),
('S21','Opposition comeback in 2024','Associated Press','Independent analysis; broader electoral context','https://apnews.com/article/0fdadcf9aaa0d80072c3f15b6759969c','Congress and allies gained seats; BJP-led coalition returned'),
('S22','Priyanka on Wayanad services','Indian National Congress / YouTube','Party primary account; video description inspected, not independent outcome evidence','https://www.youtube.com/watch?v=nVXGs062dZ8','8 February 2025 priorities: medical college, tribal health, landslide tourism'),
('S23','Priyanka Gandhi profile','Indian Express','Secondary biographical profile','https://indianexpress.com/about/priyanka-gandhi/','Name, birth in New Delhi and political family'),
('S24','Kerala HC recusal on election petition','Times of India','Independent journalism; interlocutory procedural history','https://timesofindia.indiatimes.com/city/kochi/kerala-hc-bench-recuses-from-hearing-election-petitions-against-priyanka-gandhi-k-c-venugopal/amp_articleshow/131248552.cms','June 2026 report on recusal and identity of petitioner'),
('S25','Party rivalry and family attacks','TIME','Independent 2014 reportage; party response attributed','https://time.com/79033/priyanka-gandhi-india-congress-bjp/','BJP attacks, her response and party denial in 2014'),
('S26','Kerala CEO booth result index','Chief Electoral Officer Kerala','Official election source; no consolidated constituency total inspected','https://www.ceo.kerala.gov.in/content/byeelection2024-boothwise-result-wayanad','Boothwise result index; constituency-wide aggregation not reviewed'),
]
# Entries: ID, topic, finding, evidence status, source IDs, caution
sheets={
'Overview':[
('O01','Identity','Priyanka Gandhi Vadra; also Priyanka Gandhi. Born 12 January 1972, New Delhi. Indian National Congress.','Partially supported','S01; S23','Parliament site excerpt accessible through index; direct page text unavailable.'),
('O02','Current role','Lok Sabha member for Wayanad, Kerala, elected at the November 2024 by-election; AICC general secretary. As of 11 December 2026.','Supported','S01; S19; S16','July and December 2026 sources support status; this is not an uninterrupted daily verification.'),
('O03','Career in brief','Family constituency campaigner in 2014; party general secretary with UP East charge in 2019; UP campaign leader in 2022; Wayanad MP from 2024.','Supported','S11; S05; S07; S01','Formal party office and elected office are distinct.'),
('O04','Main finding','Her most visible organizational initiative here is the 2022 women-candidate push; Congress won only two UP assembly seats. The Wayanad win was a separate personal electoral victory.','Supported','S06; S07; S02','Ticket totals are disputed in reporting; electoral causation is not established.'),
('O05','Open questions','Official consolidated by-election totals and share were not inspected; women candidate counts conflict; later disposition of the election petition and measurable constituency outcomes require follow-up.','Supported','S02; S07; S08; S16; S26','See Elections, Controversies and Sources for limits.'),
('O06','Method','Research date: 11 December 2026. Each source ID links through the Citations sheet. Supported means the stated passage was inspected, except where explicitly labelled snippet or limited; interpretation and allegation remain attributed.','Method / scope','','No formula-derived performance score; gaps are not proof of absence.'),
],
'Career Timeline':[
('T01','1972','Born 12 January in New Delhi.','Partially supported','S01; S23','Official profile search excerpt; direct page inaccessible.'),
('T02','2014','Campaigned in Amethi and Rae Bareli for Rahul and Sonia Gandhi.','Supported','S11','Campaigner, not candidate.'),
('T03','2019','Appointed Congress general secretary for eastern Uttar Pradesh on 23 January.','Partially supported','S05','Source excerpt inspected; direct article inaccessible.'),
('T04','2021','Detained while travelling to Lakhimpur Kheri; later visited victims’ families.','Supported','S12; S13','Detention is not a conviction.'),
('T05','2021–22','Launched women-oriented UP campaign and announced a 40% women ticket target.','Supported','S06; S10','The target is a party nomination policy, not a statutory quota.'),
('T06','2024','Won Wayanad by-election; entered Lok Sabha.','Supported','S01; S02; S03','Official profile records election 23 November; 13 November was voting day.'),
('T07','2024','Participated in the Lok Sabha Constitution debate on 13 December.','Supported','S14','Party source identifies event.'),
('T08','2026','High Court reserved decision on maintainability of challenge to election, as reported 4 December.','Supported','S16','No finding on merits established by this report.'),
],
'Elections':[
('E01','2024 Wayanad by-election','Direct Lok Sabha contest, INC: won 622,338 votes; runner-up Sathyan Mokeri (CPI) 211,407; margin 410,931 votes.','Partially supported','S02; S03; S04; S26','Secondary tally; arithmetic 622338 − 211407 = 410931. Official consolidated tally not inspected; vote share omitted due to denominator disagreement.'),
('E02','2022 Uttar Pradesh assembly','Congress won 2 of 403 assembly seats; Gandhi Vadra led a campaign, did not personally contest this assembly election.','Supported','S07','Party result is not her personal result; reports differ on women nominee totals.'),
('E03','2014 Amethi and Rae Bareli','Campaigning for other candidates; no personal result should be attributed to her.','Supported','S11','Campaign reporting describes specific constituencies.'),
],
'Offices & Party':[
('P01','2019 appointment','AICC general secretary in charge of eastern UP; appointment announced 23 January 2019.','Partially supported','S05','Search excerpt; precise end of East charge and later UP-wide dates not established.'),
('P02','2021–22','Congress general secretary and campaign organizer in UP.','Supported','S06; S07','Party office; not a state government executive role.'),
('P03','2024–present','Member of the 18th Lok Sabha, Wayanad, Kerala.','Supported','S01; S19','As of 11 December 2026; direct profile text unavailable; indexed details and party page used.'),
('P04','2024 committee','Member of joint committee on Constitution (129th Amendment) Bill and Union Territories Laws (Amendment) Bill, 2024, from 20 December 2024, per parliamentary indexed profile.','Partially supported','S01','Current committee status not independently established.'),
],
'Policy & Governance':[
('G01','Women’s candidate access','Announced Congress target of 40% women candidates for UP 2022. This is a party nomination commitment.','Supported','S06; S10','Not evidence of a government law or implementation across other parties.'),
('G02','Women’s safety','In 2022 interview, proposed 25% female police recruitment and other measures if Congress formed UP government.','Supported','S10','Proposal, not enacted policy; Congress did not win the assembly.'),
('G03','Wayanad health and recovery','Party account records advocacy for a medical college, tribal health and tourism recovery.','Partially supported','S22','Description of remarks, not proof of funding, completion or a causal effect.'),
('G04','Disaster assistance','Central government’s 2026 parliamentary answer discusses Wayanad recovery assistance and grant versus loan.','Partially supported','S15','Context only: individual authorship and program outcomes not established here.'),
('G05','Constitutional debate','Spoke in 2024 Lok Sabha debate on the Constitution.','Supported','S14','Participation is not evidence a bill passed or changed because of the speech.'),
],
'Ideas & Political Method':[
('I01','Women’s political agency','She described female nominations and a separate women’s manifesto as a challenge to patriarchal political practices.','Supported','S10','Attributed self-description; effects need independent research.'),
('I02','Jobs, welfare, polarization','She criticized the BJP’s religious and caste polarization and argued for jobs, development, education and health in the political agenda.','Supported','S10','Her political allegations and analysis are not adopted as independent findings.'),
('I03','Campaign method','2014 reporting describes constituency visits and conversational contact in Amethi and Rae Bareli.','Supported','S11','A journalistic observation, not measured causal effect.'),
('I04','Constitutional politics','In 2024 she participated in the Constitution debate as a Congress opposition MP.','Supported','S14','Speech event established; full text not inspected in party page.'),
],
'Controversies':[
('C01','Election petition, Wayanad','BJP candidate Navya Haridas challenged the election, alleging nondisclosure and corrupt practices; on 4 December 2026 the High Court reserved its decision on maintainability. Gandhi Vadra was represented by counsel; details of her response were not available in the inspected passage.','Supported','S16; S18; S24','Allegations are contested claims, not findings. Latest source describes a reserved procedural decision, not a decision on merits. Later order not located; do not equate notice with guilt.'),
('C02','Dynastic access','Her campaigning in family-held constituencies and public comparisons with Indira Gandhi produced scrutiny of family influence in politics.','Supported','S11; S25','Family access is observable; no direct measurement of its electoral contribution.'),
('C03','UP candidate strategy','An unnamed senior Congress figure criticized local consultation and selection of outsiders in an Indian Express retrospective.','Supported','S09','Attributed political criticism; no independent finding that these factors caused the result.'),
('C04','Lakhimpur detention','Police detained her in October 2021 as she attempted to reach victims’ families; she subsequently visited after permission was granted.','Supported','S12; S13','Political and procedural episode; ultimate disposition of any proceedings was not established.'),
],
'Legacy & Assessments':[
('L01','Mobilization','TIME’s 2014 reporting recorded supportive local reactions and compared her public style with Indira Gandhi.','Supported','S11','Selected interviews and media framing cannot establish population-wide popularity.'),
('L02','Limits of strategy','The women’s nomination campaign expanded the visibility of women candidates, but Congress won two assembly seats and only one woman winner was reported in one account.','Supported','S07; S08','Nominee totals conflict across sources; no controlled causal evaluation.'),
('L03','Parliamentary significance','Her entry brought a long-standing campaigner into a directly elected national office; too early to assess legislative or constituency outcomes conclusively.','Partially supported','S11; S01; S19','Assessment; longitudinal records and direct outcome evidence needed.'),
]}
phases=['2014–2018 campaigner','2019–2023 UP organizer','2024–2026 MP and national campaigner']
gender=[('Entry and advancement','Family campaigning and subsequent formal party appointment are documented.','S11; S05'),('Milestones','Entry to Lok Sabha in 2024 is documented; no defensible gender first identified.','S01'),('Networks and pathways','Family political networks and campaigns in family constituencies are visible; independent effects not quantified.','S11'),('Role and portfolio allocation','Evidence not found that gender determined assignments; general secretary and later MP roles are documented.','S05; S01'),('Campaign and media treatment','2014 coverage compared her appearance and style to Indira Gandhi; systematic comparison with male peers not established.','S11'),('Threats and security','Detention en route to Lakhimpur was documented in 2021; a specifically gendered security mechanism was not established.','S12'),('Gender policy and organizations','Women candidate target and safety proposals documented for UP; implementation and durable organization require further study.','S06; S10'),('Political use of identity','She explicitly framed the 2022 campaign around women’s political agency.','S10'),('Representation and effects','Women nominees increased visibility; one report identified one elected woman Congress candidate, but wider effects remain unmeasured.','S08; S09'),('Assessment over time','2014 reception and 2023 retrospective criticism are different kinds of evidence; no longitudinal feminist assessment reviewed.','S11; S09')]
era=[('Party system','Congress faced BJP and regional rivals in UP; 2024 national competition brought gains for Congress and its allies.','S10; S21'),('Institutions','An opposition party organizer or MP does not control executive implementation.','S07; S01'),('Electoral environment','Direct Lok Sabha constituency election and UP assembly contests are separate contests and geographies.','S02; S07'),('Economic regime','Jobs, education and health were central themes in her account of the 2022 campaign; outcomes not assessed.','S10'),('International system','Specific international constraints on the career phase were not researched sufficiently.',''),('Media and campaign environment','Journalistic reports and interviews document constituency contact and national media framing; reach not measured.','S11; S10'),('Political organization','Family constituency campaigning preceded an AICC general secretary assignment.','S11; S05'),('Social environment','In 2022 she discussed gender, caste and religious polarization; these are attributed interpretations.','S10'),('State structure and political geography','UP state politics and Wayanad parliamentary politics involve different constituencies and state institutions.','S07; S01'),('Evidence environment','Party sources state positions; independent reporting and official sources vary in access and support.','S14; S19; S26')]
context=[]
for p in phases:
 for typ,items in [('Gender',gender),('Era',era)]:
  for dim, finding, refs in items:
   # Findings are phase-specific only where supported; otherwise explicitly mark gap.
   relevant=(p.startswith('2014') and (refs in ['S11','S11; S05','S11; S10','S14; S19; S26'] or dim in ['Institutions','International system','Role and portfolio allocation','Milestones','Threats and security','Gender policy and organizations','Political use of identity','Representation and effects','Assessment over time','Economic regime','Social environment','State structure and political geography','Electoral environment','Party system'])) or p.startswith('2019') or p.startswith('2024')
   phase_specific=(p.startswith('2014') and dim in ['Entry and advancement','Networks and pathways','Campaign and media treatment','Political organization','Media and campaign environment','Evidence environment']) or (p.startswith('2019') and dim in ['Entry and advancement','Role and portfolio allocation','Threats and security','Gender policy and organizations','Political use of identity','Representation and effects','Assessment over time','Party system','Institutions','Electoral environment','Economic regime','Media and campaign environment','Political organization','Social environment','Evidence environment']) or (p.startswith('2024') and dim in ['Milestones','Role and portfolio allocation','Party system','Institutions','Electoral environment','State structure and political geography','Evidence environment'])
   if phase_specific and refs: disposition='Material finding' if 'Evidence not found' not in finding else 'Evidence not found'; detail=finding
   else: disposition='Research limitation'; detail='Phase-specific evidence not established in the reviewed material; further research required.'
   context.append((f'X{len(context)+1:03}',p+' | '+typ+' | '+dim,detail,disposition,refs if phase_specific else '', 'Compare contemporaries in similar offices and jurisdictions; do not project later conditions backward.'))
sheets={'Overview':sheets['Overview'],'Context & Constraints':context,**{k:v for k,v in sheets.items() if k!='Overview'}}
w=Workbook();w.remove(w.active)
headers=['ID','Topic / phase','Finding / recorded disposition','Review status','Source IDs','Caution / research gap']
for index,(name,rows) in enumerate(sheets.items()):
 ws=w.create_sheet(name);ws.append(headers)
 for row in rows: ws.append(list(row))
 ws.freeze_panes='C2';ws.sheet_view.showGridLines=False
 for c in ws[1]:c.fill=PatternFill('solid',fgColor='17324D');c.font=Font(color='FFFFFF',bold=True);c.alignment=Alignment(wrap_text=True,vertical='center')
 for row in ws.iter_rows(min_row=2):
  for c in row: c.alignment=Alignment(vertical='top',wrap_text=True);c.font=Font(name='Aptos',size=10,color='1E293B')
  row[0].font=Font(name='Aptos',bold=True,color='146C82',size=10)
  ws.row_dimensions[row[0].row].height=62 if name!='Context & Constraints' else 52
  if row[4].value:
   row[4].hyperlink=f"#'Citations'!A1"; row[4].font=Font(color='0563C1',underline='single',size=10)
 for col,width in zip('ABCDEF',[12,30,68,22,19,58]):ws.column_dimensions[col].width=width
 ws.row_dimensions[1].height=30
 tab=Table(displayName='Table'+str(index+1),ref=f'A1:F{ws.max_row}');tab.tableStyleInfo=TableStyleInfo(name='TableStyleMedium2',showRowStripes=True,showColumnStripes=False,showFirstColumn=False,showLastColumn=False);ws.add_table(tab)
 ws.sheet_properties.pageSetUpPr.fitToPage=True;ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0
ws=w.create_sheet('Sources');ws.append(['Source ID','Title','Publisher / origin','Class and limitations','URL','Inspected locator / passage'])
for s in sources:ws.append(list(s))
ws.freeze_panes='C2';ws.sheet_view.showGridLines=False
for c in ws[1]:c.fill=PatternFill('solid',fgColor='17324D');c.font=Font(color='FFFFFF',bold=True);c.alignment=Alignment(wrap_text=True)
for row in ws.iter_rows(min_row=2):
 for c in row:c.alignment=Alignment(wrap_text=True,vertical='top');c.font=Font(name='Aptos',size=10)
 row[4].hyperlink=row[4].value;row[4].font=Font(color='0563C1',underline='single',size=10);ws.row_dimensions[row[0].row].height=58
for col,width in zip('ABCDEF',[12,36,25,48,30,60]):ws.column_dimensions[col].width=width
t=Table(displayName='SourcesTable',ref=f'A1:F{ws.max_row}');t.tableStyleInfo=TableStyleInfo(name='TableStyleMedium2',showRowStripes=True);ws.add_table(t)
ws=w.create_sheet('Citations');ws.append(['Record ID','Sheet','Source ID','Source title','Open source'])
smap={s[0]:s for s in sources}
for sheet,rows in sheets.items():
 for row in rows:
  for sid in row[4].split('; '):
   if sid:
    s=smap[sid];ws.append([row[0],sheet,sid,s[1],s[4]])
    c=ws.cell(ws.max_row,5);c.hyperlink=s[4];c.font=Font(color='0563C1',underline='single')
ws.freeze_panes='C2';ws.sheet_view.showGridLines=False
for c in ws[1]:c.fill=PatternFill('solid',fgColor='17324D');c.font=Font(color='FFFFFF',bold=True)
for col,width in zip('ABCDE',[15,27,14,55,65]):ws.column_dimensions[col].width=width
t=Table(displayName='CitationsTable',ref=f'A1:E{ws.max_row}');t.tableStyleInfo=TableStyleInfo(name='TableStyleMedium2',showRowStripes=True);ws.add_table(t)
w.save(OUT)
check=load_workbook(OUT); assert 622338-211407==410931
assert set(check.sheetnames)==set(list(sheets)+['Sources','Citations'])
for sheet,rows in sheets.items():
 for row in rows:
  assert all(i in smap for i in row[4].split('; ') if i)
print(json.dumps({'file':OUT,'sha256':hashlib.sha256(open(OUT,'rb').read()).hexdigest(),'sheets':check.sheetnames,'context_rows':len(context),'sources':len(sources),'arithmetic':'pass','structural':'pass','passage_review':'partial; source-specific limitations in Sources','application_recalculation':'not run; no formulas','visual_inspection':'not run'},indent=2))
