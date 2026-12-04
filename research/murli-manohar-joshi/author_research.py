"""Reproducible political research snapshot, 4 December 2026."""
import hashlib, json
from pathlib import Path
from author_sources import ASOF, sources, retrievals

tables, claims, evidence, gaps = {}, [], [], []
R={r['source_id']:r for r in retrievals if r['access_status']=='Passage inspected'}
P1='P1 | Formation, Emergency and Janata (1944–1980)'
P2='P2 | BJP building and opposition (1980–March 1998)'
P3='P3 | Education and science ministries (March 1998–May 2004)'
P4='P4 | Opposition and parliamentary oversight (May 2004–May 2014)'
P5='P5 | Senior parliamentarian and party elder (May 2014–2026)'
phases=[P1,P2,P3,P4,P5]

def table(name,lead,dates=()):
    tables[name]={'lead_columns':lead,'date_columns':list(dates),'rows':[]}

def add(name,rid,fields,nums,typ='Recorded fact',phase=None,context='',checked=None,note='',status='Supported',priority='Normal'):
    ids=[f'S{n:03d}' if isinstance(n,int) else n for n in nums]
    idcol={'Overview':'Overview ID','Context & Constraints':'Context ID','Career Timeline':'Timeline ID','Elections':'Election ID','Offices & Party':'Position ID','Controversies':'Matter ID','Legacy & Assessments':'Assessment ID'}.get(name,'Record ID')
    row={idcol:rid,**fields,'Claim type':typ,'Source IDs':'; '.join(ids)}
    if phase: row['Career phase']=phase
    if context: row['Context IDs']=context
    if note: row['Research note']=note
    tables[name]['rows'].append(row)
    if typ=='Method / scope': return row
    if checked is None:
        checked={k:ids for k in fields if k in ['Finding / value','Finding','Description','Assessment','Documented role','Stage','Start date','End date','Election date','Candidate votes','Response','Procedural status'] and fields[k] is not None}
    for field,support in checked.items():
        support=[f'S{n:03d}' if isinstance(n,int) else n for n in support]
        val=row[field]; cid=f'C-{rid}-{sum(c['record_id']==rid for c in claims)+1:02d}'
        evs=[]
        if status in ('Supported','Partially supported','Disputed'):
            for sid in support:
                eid=f'EV-{len(evidence)+1:04d}'; evs.append(eid)
                evidence.append({'id':eid,'claim_id':cid,'source_id':sid,'retrieval_id':R[sid]['id'],'locator':R[sid]['locator'],'passage_paraphrase':R[sid]['passage_paraphrase'],'relation':'Supports','reviewed_by':'Codex: inspected-passage review','reviewed_at':ASOF,'note':'Support is collective when several passages are cited. Analysis and attributed positions are not causal proof.'})
        claims.append({'id':cid,'sheet':name,'record_id':rid,'field':field,'statement':val,'fingerprint':hashlib.sha256(json.dumps(val,ensure_ascii=False,sort_keys=True).encode()).hexdigest(),'claim_type':typ,'status':status,'priority':priority,'candidate_source_ids':support,'evidence_ids':evs,'contradictions':[],'review_note':note or ('Bounded synthesis of cited records.' if typ=='Analysis' else 'Whole field checked; attribution and qualifications retained.')})
    return row

table('Overview',['Overview ID','Topic','Finding / value'])
table('Context & Constraints',['Context ID','Career phase','Coverage item','Finding'])
table('Career Timeline',['Timeline ID','Period','Event','Description'],['Start date'])
table('Elections',['Election ID','Year','Constituency','Result','Candidate votes','Signed vote margin','Vote share'],['Election date'])
table('Offices & Party',['Position ID','Position / institution','Period','Finding'],['Start date','End date'])
table('Policy & Governance',['Record ID','Initiative / decision','Finding','Stage'])
table('Ideas & Political Method',['Record ID','Topic','Finding'])
table('Controversies',['Matter ID','Matter','Finding','Procedural status'])
table('Legacy & Assessments',['Assessment ID','Theme','Assessment'])

def ov(n,topic,finding,ids,typ='Recorded fact',**kw):
    return add('Overview',f'OV{n:02d}',{'Topic':topic,'Finding / value':finding},ids,typ,**kw)

ov(1,'Identity and name variants','Murli Manohar Joshi (also Murali Manohar Joshi; Dr. M. M. Joshi), born 5 January 1934 in Delhi. BJP politician and former physics professor; age 92 at this snapshot.',[1,2,45],priority='High')
ov(2,'Current public status','Former Union minister and former Lok Sabha member. January 2026 birthday reporting confirms continuing public recognition; an October 2026 report lists him as a permanent invitee to the Uttar Pradesh BJP executive.',[45,46],note='Latest role is reported by Hindusthan Samachar, not checked against the signed party order. No claim of Cabinet office or restored executive control.',priority='High')
ov(3,'Formation','His parliamentary biography records MSc and DPhil in Physics at Allahabad, RSS involvement from 1944, ABVP from 1949, and later Jana Sangh organisation. These early dates are member-supplied biography, not an independently audited membership history.',[1,2])
ov(4,'Career outline','A movement organiser and professor became an Almora MP in 1977, BJP president in 1991–93, Home Minister briefly in 1996, and HRD and Science Minister in 1998–2004. Parliamentary committee leadership followed his Cabinet career.',[1,4,51,3,32],'Analysis')
ov(5,'Electoral record','Nine documented Lok Sabha contests: six victories (1977, 1996, 1998, 1999, 2009, 2014) and three defeats (1980, 1984, 2004). Two Rajya Sabha entries, in 1992 and 2004, provided a separate parliamentary route.',[2,3,5,6,54,7,8,9,10,11,12],'Analysis',priority='High')
ov(6,'Political geography','Moved from Almora in then Uttar Pradesh to Allahabad, Varanasi and Kanpur. The record shows adaptation across seats; vote shares across different boundaries and electorates are not a continuous measure of one local base.',[5,7,10,11,12],'Analysis')
ov(7,'Party leadership and mobilisation','BJP president in 1991–93; led the Ekta Yatra culminating in the Lal Chowk flag-hoisting on 26 January 1992. Party celebration and independent accounts of security restrictions offer different assessments of the event.',[1,34,35],'Analysis')
ov(8,'Education and science record','His tenure included SSA rollout, the constitutional education amendment, REC-to-NIT conversion and Science and Technology Policy 2003. Ministerial responsibility is documented; independent gains in learning or research cannot be assigned to him alone.',[13,14,17,19,47],'Analysis')
ov(9,'Constitutional change versus implementation','The 86th Amendment was enacted in December 2002 during his HRD tenure. The later Right to Education Act was enacted in 2009 and came into force on 1 April 2010; it is not a Joshi-era statute.',[14,16,51],'Analysis')
ov(10,'Contested education agenda','NCERT curriculum and history changes, university astrology courses and the IIM fee order generated disputes over secularism, scholarship, access and autonomy. Court decisions addressed legal questions; they did not settle every academic criticism.',[21,22,23,24,26,27],'Analysis')
ov(11,'Babri Masjid: distinguish forums','Liberhan Commission excerpts attribute political responsibility to senior leaders including Joshi. A criminal court acquitted him and 31 others in September 2020. A residents’ appeal was dismissed for lack of standing in November 2022, not after a new merits trial.',[36,37,39],'Analysis',priority='High',note='Original full commission report, trial judgment and latest exhaustive docket remain gaps; reported outcomes and institutional distinctions are retained.')
ov(12,'Parliamentary oversight','Chaired major financial committees. His disputed 2011 PAC draft on 2G was returned; the 2018 Estimates report on defence preparedness was an adopted collective report. The two have different parliamentary standing.',[28,50,32],'Analysis')
ov(13,'Political ideas','His own statements combine Hindutva, cultural nationalism and Swadeshi with acceptance of some WTO obligations and competition. Education and scientific capacity were central themes, though particular curricular choices attracted serious criticism.',[1,48,19,23],'Analysis')
ov(14,'Gender and social effects','Girls’ education appears in the policy record through NPEGEL under SSA. Evidence does not establish that his gender caused access to office or that these programmes measurably empowered girls because of his individual intervention.',[20,51],'Analysis',context='G07; G09')
ov(15,'Later standing and assessment','Margdarshak Mandal membership, veterans’ dissent after the 2015 Bihar defeat and non-selection for the 2019 election mark a shift from central leadership to elder status. His 2020 JNU intervention shows continued public engagement.',[40,41,42,53],'Analysis')
ov(16,'Research date and scope','Historical and current-source snapshot: 4 December 2026. Thematic research, not a full archival biography or continuous court-docket service. Blank numerical fields mean unavailable or inapplicable, never zero.',[],'Method / scope')
ov(17,'Reading the workbook','All citations opens a source-by-source index; Claim details opens the reviewed fields. Expand grouped columns for dates, role, response and cautions. Supported describes passage review of a field, not certainty about policy causation.',[],'Method / scope')

timeline=[
('1934','Birth','Born in Delhi on 5 January 1934; later academic and political career centred on Allahabad and Uttar Pradesh.',[1],P1,'1934-01-05'),
('1944–1956','RSS and student organisation','His biography dates RSS involvement to 1944, ABVP association to 1949 and Uttar Pradesh ABVP secretaryship to 1953–56.',[1],P1,None),
('1957–1975','Jana Sangh organisation','Biography lists Allahabad organising secretary in 1957, regional organisational work in 1959–67 and state secretary from 1967; subsequent treasurer and vice-president roles are also recorded.',[1],P1,None),
('June 1975–March 1977','Emergency detention','Member-supplied biography records MISA detention from 26 June 1975 to March 1977. A detention order or prison record was not obtained.',[1],P1,'1975-06-26'),
('1977','First Lok Sabha victory','Won Almora on the BLD electoral label used in the Janata alliance; became a Janata parliamentary-party office-holder.',[1,5],P1,'1977-03-16'),
('1980','Defeat and BJP formation','Lost Almora as a JNP candidate; parliamentary biography records him as a founding BJP general secretary later in 1980.',[1,6],P1,None),
('1981–1990','BJP organisational leadership','Served as BJP treasurer in 1981–83 and general secretary in 1986–90 according to his parliamentary biography.',[1],P2,None),
('1984','Second Almora defeat','Lost Almora as BJP candidate with 44,674 votes against Harish Chandra Singh’s 185,006.',[54],P2,'1984-12-24'),
('1991–1993','BJP president','Led the party during the Ekta Yatra and the December 1992 Babri Masjid demolition crisis.',[1,34,37],P2,None),
('26 January 1992','Ekta Yatra culmination','Hoisted the national flag at Lal Chowk; reporting describes heavy security and an airlift after the road journey was curtailed. BJP presented it as an assertion of national unity.',[34,35],P2,'1992-01-26'),
('July 1992–May 1996','First Rajya Sabha term','Represented Uttar Pradesh from 5 July 1992 to 11 May 1996.',[2],P2,'1992-07-05'),
('January 1994','Retirement from academic service','Parliamentary biography records retirement as professor and head of Allahabad University Physics Department in January 1994.',[1],P2,None),
('May–June 1996','Allahabad victory and Home Ministry','Won Allahabad and served as Home Minister from 16 May to 1 June 1996 in Vajpayee’s first ministry.',[7,4,51],P2,'1996-05-16'),
('March 1998','Education and science Cabinet roles','Took HRD and Science & Technology portfolios on 19 March 1998 following re-election from Allahabad.',[8,51],P3,'1998-03-19'),
('1999','Re-election and renewed Cabinet tenure','Retained Allahabad; HRD and Science appointments continued in the new Council from 13 October. Ocean Development has separate, non-continuous dates in the official ministerial register.',[9,51],P3,'1999-10-13'),
('2000–2003','Education and science initiatives','NCFSE 2000, SSA, the 86th Amendment, NIT conversion and Science and Technology Policy 2003 became major parts of the ministerial record.',[18,13,14,17,19],P3,None),
('September 2003','Resignation offered and returned','After movement toward Babri charges, he offered resignation. Vajpayee returned it on 30 September and asked him to resume work; this was not an accepted resignation ending his tenure.',[52,51],P3,'2003-09-30'),
('February–June 2004','IIM fee decision and reversal','His February fee-reduction order was challenged; the incoming HRD minister announced restoration of the old fee arrangement in June, with scholarships.',[26,27],P3,None),
('May–July 2004','Defeat, Cabinet exit and upper-house return','Lost Allahabad; ministerial register ends his portfolios on 22 May 2004. Returned to Parliament through Uttar Pradesh’s Rajya Sabha route in July.',[10,51,3],P4,None),
('2009–2014','Varanasi and financial oversight','Won Varanasi in 2009; chaired Finance and then PAC. The 2011 2G draft became a procedural and political dispute.',[11,3,28,50],P4,None),
('2014','Kanpur and Estimates Committee','Moved to Kanpur as Modi became BJP’s Varanasi candidate; won Kanpur and later chaired Estimates. Party appointed him to Margdarshak Mandal in August 2014.',[12,3,40,55],P5,None),
('2015','Veterans’ criticism','Joined Advani, Yashwant Sinha and Shanta Kumar in calling for accountability after the Bihar defeat; party respondents defended collective responsibility.',[41],P5,None),
('2017–2018','Award and defence scrutiny','Padma Vibhushan announced in January 2017; his Estimates Committee issued its defence-preparedness report in July 2018.',[43,32],P5,None),
('2019','No Lok Sabha candidacy','His public communication said the party asked him not to contest. This is a non-contest, not an electoral defeat.',[42],P5,None),
('January–September 2020','JNU intervention and Babri acquittal','Called for removal of JNU’s vice-chancellor in January; acquitted in the Babri criminal case on 30 September and welcomed the verdict.',[53,37,38],P5,None),
('2022','Appeal dismissed on standing','Allahabad High Court dismissed a residents’ appeal against the Babri acquittal because the appellants lacked victim standing.',[39],P5,'2022-11-09'),
('2026','Public recognition and reported party role','Birthday greetings in January and reported inclusion among permanent invitees to the UP BJP executive in October document continuing elder status.',[45,46],P5,None),
]
for n,(period,event,desc,ids,phase,start) in enumerate(timeline,1):
    add('Career Timeline',f'TL{n:02d}',{'Period':period,'Event':event,'Description':desc,'Start date':start},ids,phase=phase,context={P1:'E101',P2:'E201',P3:'E302',P4:'E402',P5:'E501'}[phase])

elections=[
(1977,'Almora',3,'Uttar Pradesh','BLD','Won',153409,'Narendra Singh Bisht','INC',75933,241192,250422,571452,'1977-03-16',5,P1),
(1980,'Almora',3,'Uttar Pradesh','JNP','Lost',49848,'Harish Chandra Singh','INC(I)',108530,234350,242488,611124,'1980-01-03',6,P1),
(1984,'Almora',3,'Uttar Pradesh','BJP','Lost',44674,'Harish Chandra Singh','INC',185006,302012,311757,670370,'1984-12-24',54,P2),
(1996,'Allahabad',56,'Uttar Pradesh','BJP','Won',216844,'Saroj Dubey','JD',113321,507695,516276,None,'1996-05-07',7,P2),
(1998,'Allahabad',56,'Uttar Pradesh','BJP','Won',265232,'Shayama Charan Gupta','SP',221942,668083,676551,None,'1998-02-16',8,P2),
(1999,'Allahabad',56,'Uttar Pradesh','BJP','Won',219114,'Kunwar Rewati Raman Singh','SP',148783,648615,None,None,None,9,P3),
(2004,'Allahabad',52,'Uttar Pradesh','BJP','Lost',205625,'Kunwar Rewati Raman Singh','SP',234008,656498,None,None,None,10,P3),
(2009,'Varanasi',77,'Uttar Pradesh','BJP','Won',203122,'Mukhtar Ansari','BSP',185911,665490,None,None,None,11,P4),
(2014,'Kanpur',43,'Uttar Pradesh','BJP','Won',474712,'Sriprakash Jaiswal','INC',251766,835079,835079,1611248,None,12,P5),
]
election_notes={1977:'BLD is the official ballot label; the political alliance was Janata. Almora was then in Uttar Pradesh, not today’s Uttarakhand.',1980:'Preserve the official result’s opponent spelling. The contest predates the BJP’s formation; label is JNP.',1984:'Valid-vote denominator is 302,012; 311,757 votes were polled. Original opponent name retained.',1996:'Use 507,695 valid votes for share and 516,276 votes polled for turnout; these are different denominators.',1998:'Official 676,551 polled votes preferred to the 676,408 in the copied biography.',1999:'Total includes five assembly segments (648,516) and 99 postal ballots. Candidate count is 219,114.',2004:'Complete candidate table sums to 656,498. Constituency number changed; use historical Allahabad label.',2009:'Post-delimitation Varanasi is not directly comparable to Allahabad. Candidate age in ECI table is inconsistent with biography and is not used.',2014:'Share shown is calculated: 56.8464% (56.85% rounded); ECI prints 56.84%. Denominator includes 2,278 NOTA votes. Counts and printed percentage are preserved without forcing equality.'}
for n,(year,seat,pc,state,party,result,votes,opp,oparty,ovotes,denom,polled,electors,date,sid,phase) in enumerate(elections,1):
    fields={'Year':year,'Constituency':seat,'Result':result,'Candidate votes':votes,'House / route':'Lok Sabha / direct','State at election':state,'Constituency number':pc,'Party / ballot label':party,'Election date':date,'Principal opponent':opp,'Opponent party':oparty,'Opponent votes':ovotes,'Signed vote margin':votes-ovotes,'Vote share':votes/denom,'Share denominator':denom,'Denominator definition':'All votes including NOTA' if year==2014 else 'Valid candidate votes','Votes polled':polled,'Electors':electors,'Finding':f'{result} {seat} in {year}: {votes:,} votes against {opp} ({oparty}), {ovotes:,}. Signed margin {votes-ovotes:+,}.','Comparability / caution':election_notes[year]}
    checked={k:[sid] for k in ['Finding','Candidate votes','Opponent votes','Share denominator','Vote share','Party / ballot label','Constituency']}
    if date: checked['Election date']=[sid]
    add('Elections',f'EL{n:02d}',fields,[sid],phase=phase,context={P1:'E103; E109',P2:'E203',P3:'E303',P4:'E403',P5:'E503'}[phase],checked=checked,note='Vote share recomputed from cited counts; margin is a workbook formula. '+election_notes[year],priority='High')
for n,year,period,sid,phase in [(10,1992,'5 July 1992–11 May 1996',2,P2),(11,2004,'July 2004–May 2009',3,P4)]:
    add('Elections',f'EL{n:02d}',{'Year':year,'Constituency':'Uttar Pradesh','Result':'Elected','Candidate votes':None,'House / route':'Rajya Sabha / indirect','State at election':'Uttar Pradesh','Constituency number':None,'Party / ballot label':'BJP','Election date':None,'Principal opponent':None,'Opponent party':None,'Opponent votes':None,'Signed vote margin':None,'Vote share':None,'Share denominator':None,'Denominator definition':'Not applicable: indirect election','Votes polled':None,'Electors':None,'Finding':f'Entered the Rajya Sabha in {year}; documented tenure {period}.','Comparability / caution':'Original election return and legislator vote tally not retrieved. Tenure start is not necessarily polling date.'},[sid],phase=phase,context='E203' if year==1992 else 'E403',note='No popular vote share or single-opponent margin is imputed.')

positions=[
('ABVP, Uttar Pradesh secretary','1953–1956','Student organisation; member-supplied biography.',[1],P1,None,None,'Movement / party'),
('Bharatiya Jana Sangh, organisational roles','1957–1977','Allahabad organiser, regional and state roles; continued until Jana Sangh’s merger into Janata. Exact endpoints for every subordinate office not established.',[1],P1,None,None,'Party'),
('Janata parliamentary party, general secretary','1977–1979','Parliamentary-party post after first Lok Sabha election; distinct from government ministry.',[1],P1,None,None,'Parliamentary party'),
('BJP, founding general secretary','1980','Listed among founding office-holders in the parliamentary biography.',[1],P2,None,None,'Party'),
('BJP, treasurer','1981–1983','National organisational finance role; does not establish personal control of all party resources.',[1],P2,None,None,'Party'),
('BJP, general secretary','1986–1990','National party organisational role.',[1],P2,None,None,'Party'),
('BJP, president','1991–1993','National party presidency; Ekta Yatra and Babri crisis occurred in this period.',[1],P2,None,None,'Party'),
('Lok Sabha, Almora','1977–1979','First Lok Sabha term; defeat followed in the January 1980 election.',[1,5,6],P1,None,None,'Legislature'),
('Rajya Sabha, Uttar Pradesh','5 July 1992–11 May 1996','First upper-house term overlaps party presidency and ends on election to Lok Sabha.',[2],P2,'1992-07-05','1996-05-11','Legislature'),
('Lok Sabha, Allahabad','1996–2004','Three consecutive election victories, followed by defeat in 2004; these are three terms, not one uninterrupted electoral mandate.',[7,8,9,10],P3,None,None,'Legislature'),
('Union Home Minister','16 May–1 June 1996','Short first Vajpayee-government tenure, confirmed by MHA and Parliament’s ministerial register.',[4,51],P2,'1996-05-16','1996-06-01','Union Cabinet'),
('Public Accounts Committee, chair','1996–1997','Earlier PAC chairmanship recorded in parliamentary biography; distinct from the later 2G-era chairmanship.',[1],P2,None,None,'Parliamentary committee'),
('Union HRD Minister','19 March 1998–13 October 1999','First period of education Cabinet responsibility.',[51],P3,'1998-03-19','1999-10-13','Union Cabinet'),
('Union Science & Technology Minister','19 March 1998–13 October 1999','Concurrent portfolio; date checked against ministerial register.',[51],P3,'1998-03-19','1999-10-13','Union Cabinet'),
('Union Ocean Development Minister','3 February–13 October 1999','Separate additional portfolio began in February 1999, not March 1998.',[51],P3,'1999-02-03','1999-10-13','Union Cabinet'),
('Union HRD Minister','13 October 1999–22 May 2004','Second Vajpayee Council term. Official register ends on Council dissolution, 22 May 2004.',[51],P3,'1999-10-13','2004-05-22','Union Cabinet'),
('Union Science & Technology Minister','13 October 1999–22 May 2004','Concurrent second-term Cabinet portfolio; STP 2003 belongs to this period.',[51,19],P3,'1999-10-13','2004-05-22','Union Cabinet'),
('Union Ocean Development Minister','22 November 1999–22 May 2004','Resumed on 22 November, leaving a gap after 13 October. No continuous 1998–2004 ocean tenure is imputed.',[51],P3,'1999-11-22','2004-05-22','Union Cabinet'),
('Rajya Sabha, Uttar Pradesh','July 2004–May 2009','Second upper-house tenure after Allahabad defeat. Copied biography gives 15 May endpoint; exact exit notification remains unverified.',[3,10],P4,None,None,'Legislature'),
('Commerce standing committee, chair','2004–2009','Copied parliamentary profile lists chairmanship; detailed appointment orders remain a research gap.',[3],P4,None,None,'Parliamentary committee'),
('Lok Sabha, Varanasi','2009–2014','Fifth Lok Sabha term after the Varanasi victory.',[11,30],P4,None,None,'Legislature'),
('Finance standing committee, chair','2009–2010','Listed from August 2009; source endpoints differ by a day in May 2010, so period is deliberately coarser.',[3],P4,None,None,'Parliamentary committee'),
('Public Accounts Committee, chair','From May 2010; 2011 draft documented','Appointment from 1 May 2010 in copied profile; contemporary reporting establishes chairmanship during the 2011 2G dispute. Full sequence of annual renewals not retrieved.',[3,28,50],P4,None,None,'Parliamentary committee'),
('Lok Sabha, Kanpur','2014–2019','Sixth Lok Sabha term; not selected to contest in 2019.',[12,31,42],P5,None,None,'Legislature'),
('Estimates Committee, chair','From August 2014; 2018 report documented','Copied profile starts 14 August 2014; primary 2018 report confirms chairmanship. Annual appointment orders not exhaustively collected.',[3,32],P5,None,None,'Parliamentary committee'),
('BJP Margdarshak Mandal, member','Appointed 26 August 2014','Party guiding group named Joshi alongside Vajpayee, Advani, Modi and Rajnath Singh. Appointment does not establish operational authority or current meeting frequency.',[40],P5,'2014-08-26',None,'Party advisory'),
('UP BJP executive, permanent invitee','Reported 26 October 2026','Hindusthan Samachar report includes Joshi among permanent invitees; formal party order not retrieved.',[46],P5,None,None,'Party advisory'),
]
for n,(position,period,finding,ids,phase,start,end,kind) in enumerate(positions,1):
    add('Offices & Party',f'OP{n:02d}',{'Position / institution':position,'Period':period,'Finding':finding,'Office type':kind,'Start date':start,'End date':end},ids,phase=phase,context={P1:'E102',P2:'E202',P3:'E302',P4:'E402',P5:'E502'}[phase])

policies=[
('Sarva Shiksha Abhiyan','2000–2001 rollout','Joshi’s March 2001 parliamentary answer describes Cabinet approval, district planning and proposed allocations for universal elementary schooling. The programme consolidated earlier approaches rather than starting from no institutional base.','HRD minister; presented programme and implementation detail to Parliament.','Approved programme and early rollout documented',[13,47],P3,'No personal causal estimate of enrolment or learning gains; budget proposals are not disbursements.'),
('86th Constitutional Amendment','2001 bill; 2002 enactment','Introduced a constitutional right to education for ages 6–14, revised the under-six directive and added parental duty. His ministerial advocacy is documented; Parliament enacted the amendment.','Steered and defended education amendment as HRD minister.','Constitutional enactment, 12 December 2002',[14,15,51],P3,'Do not backdate the 2009 RTE Act or its 2010 commencement to Joshi’s tenure.'),
('Girls’ education: NPEGEL','July 2003','SSA component targeted hard-to-reach girls through cluster schools, community work and gender-sensitive teaching resources. Programme timing overlaps his HRD tenure.','Ministerial responsibility; personal authorship not established.','Programme design and launch documented',[20,51],P3,'No inspected independent evaluation isolates his contribution to girls’ learning or agency.'),
('REC conversion to NITs','2003','HRD memorandum records central administrative and financial control of 17 converted institutions and common service conditions. This is a concrete institutional change.','Held responsible ministry; original memorandum provides administrative mechanism.','Conversion and service rules in force',[17,51],P3,'Conversion is not proof of improved research quality; distinguish later statutory developments.'),
('Roorkee and technology institutions','2001–2004','Government retrospective lists conversion of Roorkee to IIT and expansion of technology-education institutions. Institutional action is documented; minister-specific design decisions require additional records.','HRD tenure overlaps reported changes.','Government-reported institutional output',[18,51],P3,'Promotional account, not independent institution-level outcome assessment.'),
('NCFSE 2000 and NCERT books','2000–2003','Curriculum reform foregrounded values and national culture. The legal challenge failed in 2002; professional historical criticism and acknowledged textbook errors remained separate issues.','Political head of HRD; publicly defended changes and answered Parliament.','Curriculum adoption and revised books; contested quality',[18,21,22,23],P3,'Court decision on legality does not certify all historical statements in textbooks.'),
('Science and Technology Policy','2003','Vajpayee launched the policy at the Science Congress on 3 January and credited Joshi and the scientific community with preparation. It placed research capacity and development within a national policy framework.','Science & Technology minister credited by the PM.','Policy adoption and public launch',[19,51],P3,'Speech establishes role and objectives; productivity effects require subsequent expenditure and research data.'),
('University Jyotir Vigyan courses','2001–2004','UGC approved degree programmes in 20 universities. Scientists challenged the decision; Supreme Court declined intervention in 2004. UGC’s formal decision must be distinguished from personal ministerial direction.','HRD minister during UGC action; UGC made the formal academic decision.','UGC approval; legal challenge dismissed',[24,51],P3,'Legal deference to academic decision-making is not empirical validation of astrology.'),
('IIM annual fee order','February–June 2004','Order sought to reduce annual fees from Rs150,000 to Rs30,000. Joshi defended access and public accountability; incoming minister Arjun Singh announced restoration of the earlier fee level with scholarships.','Issued and defended the February order.','Order announced; reversal agreement after government change',[26,27],P3,'Do not count an enduring fee reduction or measured gain in access as achieved.'),
('Ocean Development portfolio','1999–2004, with gap','Official ministerial register establishes charge in two separate periods. This research did not identify a major programme whose personal design or measured outcome can confidently be assigned to him.','Responsible minister for the dated periods in Offices & Party.','Office attribution established; programme impact gap',[51],P3,'Absence of a verified programme in this review is not proof of inactivity.'),
('PAC scrutiny of 2G','2010–2011','Chair submitted a contested draft to the Speaker; she returned it. Members disputed whether the committee had rejected it; Joshi said the meeting had been adjourned.','PAC chair; directed scrutiny and submitted disputed draft.','Returned draft, not an adopted committee conclusion',[28,29,50],P4,'No guilt determination follows from a disputed committee draft. Return confirmed by Joshi; anonymous explanations remain attributed.'),
('Defence preparedness oversight','2018','Estimates Committee recommended attention to resources, procurement and indigenous production. The adopted report records dissatisfaction with ministry responses.','Chair of a collective parliamentary committee during BJP government.','Adopted report, presented 25 July 2018',[32,33],P5,'Recommendations are not implementation. Expenditure definitions differ from total military spending including pensions.'),
('Parliamentary floor activity','2009–2019','PRS records 84% attendance, 29 debates and 577 questions in its 15th Lok Sabha window, versus 90%, zero recorded debates and two questions in its 16th Lok Sabha window. Committee work is not captured by these counts.','Member for Varanasi, then Kanpur.','Observed floor-activity dataset',[30,31,32],P5,'Coverage windows differ from full constitutional terms; low floor counts do not establish absence of parliamentary work.'),
]
for n,(title,period,finding,role,stage,ids,phase,caution) in enumerate(policies,1):
    add('Policy & Governance',f'PG{n:02d}',{'Initiative / decision':title,'Finding':finding,'Stage':stage,'Period':period,'Documented role':role,'Attribution / outcome limit':caution},ids,'Analysis',phase,'G07' if n==3 else {P3:'E302; E304',P4:'E402',P5:'E502'}[phase])

ideas=[
('Cultural nationalism','Parliamentary biography identifies Hindutva and Swadeshi as commitments; his 2002 interview framed history reform as correcting a Left narrative. These are his positions, not validation of his historical claims.',[1,48],P3),
('Swadeshi and competition','His interview defended Indian brands and domestic interests while accepting WTO obligations and competition. That supports a selective, nationally oriented economic position rather than a blanket rejection of international exchange.',[48],P3),
('Academic identity and political authority','Physics training and a university career supplied an intellectual public identity. They do not settle the scientific merits of every curricular proposal associated with his ministry.',[1,24],P3),
('Symbolic national integration','The Ekta Yatra used travel and flag-hoisting to assert territorial unity. BJP praised success; independent accounts emphasised security constraints. The symbolism is established, popular reception is not quantified.',[34,35],P2),
('Organisation before Cabinet','Student and party posts preceded national ministry; long organisational service is a documented pathway to prominence. Precise internal selection and factional bargains remain less visible.',[1,51],P2),
('Public accountability in education','His IIM defence linked public funding with ministerial accountability and lower fees. Opposing emphasis on institutional autonomy raises a genuine governance trade-off, not a resolved causal claim.',[26,27],P3),
('Parliamentary scrutiny','PAC and Estimates roles show use of committees for executive accountability. Procedural authority matters: the 2011 draft and adopted 2018 report should not receive identical evidentiary weight.',[28,50,32],P5),
('Dissent within party affiliation','Veterans’ 2015 criticism addressed leadership accountability after defeat. This records an internal dispute; it does not establish party departure or a different ideological affiliation.',[41],P5),
('Later university intervention','In January 2020 he sought removal of JNU’s vice-chancellor over an alleged failure to implement a fee-dispute solution. This demonstrates intervention in institutional conduct; it does not prove a general ideological reversal.',[53],P5),
('Published and ceremonial intellectual record','Parliamentary biography lists Hindi works Vikalp and Pragya Pravah. The 2009 parliamentary award citation praised scientific temper and Indian values; these are bibliographic and ceremonial evidence, not independent assessment of the books.',[1,44],P5),
]
for n,(topic,finding,ids,phase) in enumerate(ideas,1):
    add('Ideas & Political Method',f'IM{n:02d}',{'Topic':topic,'Finding':finding},ids,'Analysis',phase,{P2:'E207',P3:'E305',P5:'E507'}[phase])

controversies=[
('Babri: political responsibility and commission','Liberhan excerpts attribute political and ideological responsibility to senior leaders including Joshi. This is a commission assessment, distinct from proof under criminal evidentiary standards.','Joshi welcomed the later criminal acquittal and argued it vindicated the absence of conspiracy.','Commission attribution; later criminal outcome recorded separately.',[36,37,38],P2,'Original full commission report not inspected; advocacy-hosted excerpts have editorial corrections.'),
('Babri: criminal trial and acquittal','Special CBI court acquitted all 32 surviving accused, including Joshi, on 30 September 2020. Reporting identifies failure to prove conspiracy and shortcomings in evidentiary authentication.','He called the verdict historic and sought closure of the controversy.','Acquitted; no conviction is asserted.',[37,38],P5,'Full trial judgment not retrieved; two independently authored accounts inspected. Acquittal does not settle every political or historical interpretation.'),
('Babri: residents’ appeal','Allahabad High Court dismissed two residents’ appeal against the acquittal on 9 November 2022 for lack of victim standing.','No separate Joshi response to the standing order found; his 2020 response concerns the acquittal.','Appeal dismissed on maintainability; not a new merits acquittal.',[39,38],P5,'Signed order and exhaustive later docket remain open; this is the latest inspected procedural outcome.'),
('2003 resignation offer','Joshi offered resignation after the Rae Bareli court moved toward charges. Vajpayee returned it on 30 September after High Court relief; ministerial register shows no tenure break.','He resumed work after the Prime Minister declined the offer.','Resignation offered, not accepted; intermediate legal procedure.',[52,51],P3,'Do not equate charge-stage proceedings with conviction or infer a fresh Cabinet appointment.'),
('NCFSE secularism and consultation','Petitioners challenged curriculum and lack of CABE consultation. Supreme Court dismissed the petition in September 2002, distinguishing education about religions from indoctrination.','Government defended the framework as value-oriented education; court treated CABE as non-statutory for this issue.','Aruna Roy petition dismissed; interim relief vacated.',[21,18],P3,'Constitutional legality is narrower than scholarly accuracy of every textbook.'),
('Textbook accuracy and ideological criticism','Indian History Congress criticised the replacement history texts as sectarian. In Parliament, Joshi acknowledged specified errors and described corrections.','He also accused Left historians of distortion in an interview; that defence does not independently establish the accusation.','Political and scholarly dispute; errors acknowledged and corrections reported.',[23,22,48],P3,'Criticism is attributed to IHC; full 2003 error catalogue was not independently adjudicated here.'),
('Astrology in universities','Scientists challenged UGC’s Jyotir Vigyan courses as unscientific and sectarian. In May 2004 Supreme Court deferred to the academic decision where no statutory breach was shown.','Joshi denied directing the UGC decision.','Appeal dismissed; judicial deference, not empirical proof.',[24,25],P3,'The judgment discusses BA/MA/PhD courses. Do not relabel the approved courses as BSc programmes.'),
('IIM fees and autonomy','February 2004 order sharply reduced fees; the dispute concerned access, resources and institutional autonomy. Successor announced withdrawal and continuation of old fees with scholarships.','Joshi defended consultation, affordability and public accountability.','Policy reversal announced after government transition.',[26,27],P3,'Original withdrawal notification not retrieved. Alleged motive is not established by timing before the election.'),
('PAC 2G draft procedure','Members disagreed about the April 2011 meeting and whether the draft had committee assent. Joshi submitted it, and the Speaker returned it.','Joshi maintained he had adjourned the meeting and later said no reason had been provided for return.','Contested and returned draft; not adopted PAC findings.',[28,29,50],P4,'Return is corroborated; the reported majority-assent explanation was anonymous and is not treated as the Speaker’s published ruling.'),
('Later party leadership dispute','Removal from the parliamentary board in 2014, the veterans’ 2015 statement and the 2019 non-candidacy document reduced centrality and internal dissent.','Veterans demanded responsibility for Bihar defeat; party leaders defended collective responsibility. Joshi’s 2019 letter said the party asked him not to stand.','Political and organisational decisions; no party expulsion established.',[40,41,42],P5,'Marginalisation is an interpretation of decisions, not a formal office category or evidence of retirement from all public life.'),
]
for n,(matter,finding,response,stage,ids,phase,caution) in enumerate(controversies,1):
    add('Controversies',f'CV{n:02d}',{'Matter':matter,'Finding':finding,'Procedural status':stage,'Response':response,'Limit / unresolved issue':caution},ids,'Analysis',phase,{P2:'E210',P3:'E302; E310',P4:'E410',P5:'E510'}[phase],priority='High' if n in [1,2,3,5,6,7,9] else 'Normal')

legacy=[
('BJP institution-builder','His presidency and earlier organisational posts place him among BJP’s founding generation. Later advisory status illustrates leadership succession; it does not erase earlier office or prove continuing control.',[1,40,42],'Workbook synthesis','E207; E507'),
('Education expansion and continuity','SSA consolidation, education-right enactment and NIT changes are substantial institutional records. The RISE study locates SSA in a longer reform history; individual authorship and learning impact need separate evidence.',[13,14,17,47],'Institutional record and independent research','E304'),
('Curriculum and secularism dispute','Government promoted cultural and value education; IHC criticised sectarian history and Parliament recorded corrections. Lasting assessment turns on both legality and scholarly standards, which are different tests.',[18,21,22,23],'Competing government and professional assessments','E310'),
('Science and contested knowledge','STP 2003 supplies a formal scientific-policy contribution. University astrology litigation makes the relationship between scientific identity, cultural commitments and academic standards a central tension in his record.',[19,24],'Workbook synthesis','E305'),
('Babri legacy','Criminal acquittal is a recorded legal outcome. Commission attribution and broader responsibility remain separate historical questions; neither forum should be misrepresented as the other.',[36,37,39],'Distinguished legal and historical assessments','E510'),
('Parliamentary contribution','The 2009 Outstanding Parliamentarian citation honours his contribution; the 2018 Estimates report documents scrutiny of executive policy. Awards are praise, while committee outputs establish particular work.',[44,32],'Award citation and parliamentary record','E502'),
('Honours and public remembrance','Padma Vibhushan was announced in 2017. Modi’s 2026 birthday message praised education and cultural contributions; this is an attributed contemporary political assessment.',[43,45],'Government honour and PM’s assessment','E506'),
('Electoral reach and limits','Victories across four constituencies coexist with defeats in Almora and Allahabad. The record supports electoral adaptability, not uninterrupted dominance or a single permanent constituency base.',[5,6,7,10,11,12],'Workbook synthesis','E503'),
('Gender-policy assessment','NPEGEL documents targeted provision for disadvantaged girls during his tenure. Personal leadership, programme delivery and changes in women’s power are distinct propositions; the last two require stronger outcome evidence.',[20,51],'Bounded assessment','G07; G09'),
('Unfinished assessment','Living former leader at the cutoff, with a reported 2026 party-invitee role. Durable outcomes of education and scientific reforms require institutional evidence beyond official retrospectives or personal tributes.',[45,46,47],'Workbook synthesis','E510'),
]
for n,(theme,assessment,ids,voice,ctx) in enumerate(legacy,1):
    add('Legacy & Assessments',f'LA{n:02d}',{'Theme':theme,'Assessment':assessment,'Assessment voice':voice},ids,'Analysis',context=ctx)

exec(Path(__file__).with_name('author_context.py').read_text())

for n,(priority,question,status,detail,ids,action) in enumerate([
('High','Original Babri trial judgment and later docket','Open','2020 acquittal and 2022 standing dismissal are supported by inspected reporting; original full trial judgment and exhaustive later docket remain unavailable.',[37,38,39],'Retrieve signed trial judgment and HC order, then check subsequent docket before claiming final procedural exhaustion.'),
('High','Complete Liberhan report','Open','Inspected excerpt reproduction is advocacy-hosted and editorially corrected. Commission responsibility remains distinct from criminal conviction.',[36],'Obtain authenticated full report and compare quoted context.'),
('Normal','Second Rajya Sabha exit and committee renewals','Open','Copied profile supports July 2004–May 2009 and committee roles; exact endpoints and every annual chair renewal not inspected.',[3,32],'Retrieve Rajya Sabha cessation notification and annual committee appointment bulletins.'),
('Normal','Early organisational and detention records','Open','Member-supplied biography is the main source for RSS/ABVP entry, Jana Sangh subordinate roles and MISA detention.',[1],'Consult contemporary party records, university service file and detention archive.'),
('Normal','Latest UP BJP permanent-invitee order','Open','October 2026 Hindi reporting identifies role; formal party circular not collected.',[46],'Compare signed party executive list and any later amendment.'),
('Normal','Education and science causal outcomes','Open','Adoption and administrative outputs established; independent Joshi-specific impact on learning, research productivity or gender equality not established.',[13,17,19,20,47],'Use programme evaluations, spending series and defensible comparison groups.'),
('Normal','Gender-specific opportunity and treatment','Open','No matched evidence isolating gender in recruitment, promotion, media treatment or family constraints was located.',[1,34,20],'Seek contemporaneous comparative accounts; do not infer absence or causation.'),
('Normal','IIM withdrawal order','Open','June 2004 ministerial agreement reported; original withdrawal notification not inspected.',[26,27],'Retrieve formal order and contemporary institutional minutes.'),
('Normal','Rajya Sabha election returns','Open','Entries and tenures are documented; polling dates, unopposed status and legislator counts remain unverified.',[2,3],'Retrieve 1992 and 2004 official returns; never invent popular margins.'),
('Normal','Ocean Development programme attribution','Open','Office dates verified but personal programme leadership or impact not established.',[51],'Inspect ministry annual reports, decisions and programme evaluations.'),
('Resolved','Ministerial endpoints and Ocean overlap','Resolved','Official Council of Ministers register specifies 22 May 2004 and two Ocean periods; copied profile’s 21 May endpoint and broad combined range are superseded.',[3,51],'Retain primary register chronology; no further equivalent search needed.'),
('Resolved','Election denominators and printed shares','Resolved','Use valid votes for earlier shares; total including NOTA in 2014. Preserve 56.84% printed versus 56.8464% calculated, and valid versus polled distinction.',[5,6,54,7,8,9,10,11,12],'Keep raw counts and denominator labels; arithmetic check with explicit 2014 reporting difference.'),
],1):
    gaps.append({'id':f'Q{n:02d}','priority':'Normal' if priority=='Resolved' else priority,'topic':question,'status':status,'gap':detail,'source_ids':[f'S{x:03d}' for x in ids],'next_action':action,'record_ids':[]})

data={'schema_version':1,'subject':'Murli Manohar Joshi','as_of':ASOF,'guidance':'Snapshot dated 4 December 2026. Claims distinguish facts, attributed positions and bounded analysis. Open gaps are explicit. Expand grouped columns for detail.','tables':tables,'sources':sources,'claims':claims,'evidence':evidence,'coverage':coverage,'phases':phases,'gaps':gaps}
root=Path(__file__).resolve().parent
(root/'research.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
(root/'retrievals.json').write_text(json.dumps(retrievals,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'records':sum(len(t['rows']) for t in tables.values()),'claims':len(claims),'evidence':len(evidence),'sources':len(sources)},indent=2))
