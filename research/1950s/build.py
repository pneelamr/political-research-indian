"""Build decade profiles from the reviewed, pipe-delimited notes.

Pass named slugs or --1960s. The default build covers the 1950s.
Use --check to validate records without resetting application checks.
"""
import sys, json, re, hashlib, textwrap, collections, datetime, zipfile
from pathlib import Path
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
sys.path.insert(0,str(ROOT/'workflow'/'indian-political-figure-research'/'scripts'))
import research_workbook as rw
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as letter
from openpyxl.worksheet.hyperlink import Hyperlink
from openpyxl.worksheet.table import TableStyleInfo
DATE="2026-12-12"
SUBJECTS=dict(zip("jawaharlal-nehru rajendra-prasad br-ambedkar c-rajagopalachari syama-prasad-mookerjee k-kamaraj ems-namboodiripad jayaprakash-narayan rajkumari-amrit-kaur vijaya-lakshmi-pandit".split(),
    "Jawaharlal_Nehru Rajendra_Prasad B_R_Ambedkar C_Rajagopalachari Syama_Prasad_Mookerjee K_Kamaraj E_M_S_Namboodiripad Jayaprakash_Narayan Rajkumari_Amrit_Kaur Vijaya_Lakshmi_Pandit".split()))
BATCH2={
    'abul-kalam-azad':'Maulana_Abul_Kalam_Azad',
    'govind-ballabh-pant':'Govind_Ballabh_Pant',
    'lal-bahadur-shastri':'Lal_Bahadur_Shastri',
    'jagjivan-ram':'Jagjivan_Ram',
    'ram-manohar-lohia':'Ram_Manohar_Lohia',
    'sheikh-mohammad-abdullah':'Sheikh_Mohammad_Abdullah',
    'cn-annadurai':'C_N_Annadurai',
    'jaipal-singh-munda':'Jaipal_Singh_Munda',
    'sucheta-kripalani':'Sucheta_Kripalani',
    'durgabai-deshmukh':'Durgabai_Deshmukh',
}
SUBJECTS.update(BATCH2)
BATCH3={
    'sarvepalli-radhakrishnan':'Sarvepalli_Radhakrishnan',
    'morarji-desai':'Morarji_Desai',
    'vk-krishna-menon':'V_K_Krishna_Menon',
    'indira-gandhi':'Indira_Gandhi',
    'jb-kripalani':'J_B_Kripalani',
    'aruna-asaf-ali':'Aruna_Asaf_Ali',
    'bidhan-chandra-roy':'Bidhan_Chandra_Roy',
    'tanguturi-prakasam':'Tanguturi_Prakasam',
    'bishnuram-medhi':'Bishnuram_Medhi',
    'ajoy-ghosh':'Ajoy_Ghosh',
}
SUBJECTS.update(BATCH3)
BATCH4={
    'vallabhbhai-patel':'Sardar_Vallabhbhai_Patel',
    'purushottam-das-tandon':'Purushottam_Das_Tandon',
    'gv-mavalankar':'G_V_Mavalankar',
    'ak-gopalan':'A_K_Gopalan',
    'renu-chakravartty':'Renu_Chakravartty',
    'yashwantrao-chavan':'Yashwantrao_Chavan',
    'neelam-sanjiva-reddy':'Neelam_Sanjiva_Reddy',
    'pratap-singh-kairon':'Pratap_Singh_Kairon',
    'lakshmi-menon':'Lakshmi_Menon',
    'feroze-gandhi':'Feroze_Gandhi',
}
SUBJECTS.update(BATCH4)
SERIES_1950S=SUBJECTS.copy()
FIRST_1960S={
    'gulzarilal-nanda':'Gulzarilal_Nanda',
    'zakir-husain':'Zakir_Husain',
    'vv-giri':'V_V_Giri',
    'c-subramaniam':'C_Subramaniam',
    's-nijalingappa':'S_Nijalingappa',
    'charan-singh':'Chaudhary_Charan_Singh',
    'jyoti-basu':'Jyoti_Basu',
    'deendayal-upadhyaya':'Deendayal_Upadhyaya',
    'gayatri-devi':'Gayatri_Devi',
    'biju-patnaik':'Biju_Patnaik',
}
SECOND_1960S={
    'swaran-singh':'Swaran_Singh',
    'fakhruddin-ali-ahmed':'Fakhruddin_Ali_Ahmed',
    'atulya-ghosh':'Atulya_Ghosh',
    'sk-patil':'S_K_Patil',
    'george-fernandes':'George_Fernandes',
    'minoo-masani':'Minoo_Masani',
    'vijaya-raje-scindia':'Vijaya_Raje_Scindia',
    'p-sundarayya':'P_Sundarayya',
    'karpoori-thakur':'Karpoori_Thakur',
    'nandini-satpathy':'Nandini_Satpathy',
}
THIRD_1960S={
    'tt-krishnamachari':'T_T_Krishnamachari',
    'hukam-singh':'Hukam_Singh',
    'tarkeshwari-sinha':'Tarkeshwari_Sinha',
    'renuka-ray':'Renuka_Ray',
    'madhu-limaye':'Madhu_Limaye',
    'vasantrao-naik':'Vasantrao_Naik',
    'kasu-brahmananda-reddy':'Kasu_Brahmananda_Reddy',
    'c-achutha-menon':'C_Achutha_Menon',
    'ajoy-mukherjee':'Ajoy_Mukherjee',
    'bimala-prasad-chaliha':'Bimala_Prasad_Chaliha',
}
FOURTH_1960S={
    'mc-chagla':'M_C_Chagla',
    'asoka-mehta':'Asoka_Mehta',
    'sa-dange':'S_A_Dange',
    'violet-alva':'Violet_Alva',
    'sushila-nayar':'Sushila_Nayar',
    'damodaram-sanjivayya':'Damodaram_Sanjivayya',
    'm-bhaktavatsalam':'M_Bhaktavatsalam',
    'kr-gouri-amma':'K_R_Gouri_Amma',
    'mohan-lal-sukhadia':'Mohan_Lal_Sukhadia',
    'ghulam-mohammed-sadiq':'Ghulam_Mohammed_Sadiq',
}
FIFTH_1960S={
    'karan-singh':'Karan_Singh',
    'r-venkataraman':'R_Venkataraman',
    'ng-ranga':'N_G_Ranga',
    'humayun-kabir':'Humayun_Kabir',
    'subhadra-joshi':'Subhadra_Joshi',
    'asoke-kumar-sen':'Asoke_Kumar_Sen',
    'dwarka-prasad-mishra':'Dwarka_Prasad_Mishra',
    'chandra-bhanu-gupta':'Chandra_Bhanu_Gupta',
    'pattom-thanu-pillai':'Pattom_Thanu_Pillai',
    'prafulla-chandra-sen':'Prafulla_Chandra_Sen',
}
SIXTH_1960S={
    'raj-narain':'Raj_Narain',
    'bal-thackeray':'Bal_Thackeray',
    'maragatham-chandrasekar':'Maragatham_Chandrasekar',
    'dinesh-singh':'Dinesh_Singh',
    'satya-narayan-sinha':'Satya_Narayan_Sinha',
    'bd-jatti':'B_D_Jatti',
    'gurnam-singh':'Gurnam_Singh',
    'ys-parmar':'Y_S_Parmar',
    'r-sankar':'R_Sankar',
    'ch-mohammed-koya':'C_H_Mohammed_Koya',
}
# Rebuild each batch with its original research date.
BATCHES_1960S=(FIRST_1960S, SECOND_1960S, THIRD_1960S, FOURTH_1960S, FIFTH_1960S, SIXTH_1960S)
SERIES_1960S={slug:stem for group in BATCHES_1960S for slug,stem in group.items()}
BATCH_NUMBER={slug:i for i,group in enumerate(BATCHES_1960S,1) for slug in group}
RESEARCH_DATES={
    **{slug:"2026-12-13" for slug in FOURTH_1960S},
    **{slug:"2026-12-14" for slug in (*FIFTH_1960S, *SIXTH_1960S)},
}
SUBJECTS.update(SERIES_1960S)

def series_label(slug):
    if slug in SERIES_1960S:
        number=list(SERIES_1960S).index(slug)+1
        batch=BATCH_NUMBER[slug]
        return f'1960s   •   BATCH {batch}   /   {number:02d}'
    number=list(SERIES_1950S).index(slug)+1
    batch=4 if slug in BATCH4 else 3 if slug in BATCH3 else 2 if slug in BATCH2 else 1
    return f'1950s   •   BATCH {batch}   /   {number:02d}' if batch>1 else f'1950s SERIES      •      {number:02d} OF 10'

NAMES=dict(zip("VXTEOPICL",['Overview','Context & Constraints','Career Timeline','Elections','Offices & Party','Policy & Governance','Ideas & Political Method','Controversies','Legacy & Assessments']))
LABEL=dict(zip(NAMES, ['Topic','Coverage item','Event','Constituency','Position / institution','Initiative / decision','Topic','Matter','Theme']))
CHECKS={'Era':['Party system','Constitutional and institutional environment','Electoral environment','Economic regime','International system','Media and campaign environment','Political organization','Social environment','State structure and political geography','Evidence environment'],
        'Gender':['Entry and advancement','Milestones','Networks and pathways','Role and portfolio allocation','Campaign and media treatment','Threats and security','Gender-related policy and organizations','Political use of identity','Representation and effects','Assessment over time']}
TYPES={'f':'Recorded fact','p':'Attributed position','a':'Analysis','g':'Evidence gap','u':'Disputed / uncertain'}
def dump(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def parse(slug):
    directory=D.parent/'1960s' if slug in SERIES_1960S else D
    return parse_notes(directory/(slug+'.txt'))

def parse_notes(file):
    """Read reviewed notes for either a series member or a standalone profile."""
    research_date=RESEARCH_DATES.get(file.stem, DATE)
    parts=[[s.strip() for s in x.split('|')] for x in file.read_text().splitlines() if x.strip() and not x.strip().startswith('#')]
    _,subject,*phases=next(p for p in parts if p[0]=='M')
    sources={}; retrievals=[]; evs=[]; claims=[]; gaps=[]; tables={}
    for code,name in NAMES.items():
        lead=['Context ID' if code=='X' else 'ID']
        if code=='E': lead+=['Year','House / route','Constituency','Result','Finding']
        elif code=='X': lead+=['Career phase','Coverage item','Finding','Disposition']
        else: lead+=[LABEL[code], 'Finding / value' if code=='V' else 'Finding','Claim type']
        tables[name]=dict(lead_columns=lead,rows=[],date_columns=['Event date'])
    for row in parts:
        if row[0]=='S':
            _,n,title,publisher,scope,url,loc,passage=row
            sid=f'S{int(n):02d}'
            assert sid not in sources and url.startswith(('https://','http://')) and loc and passage, row
            origin=publisher
            for token,group in [('Election Commission of India','ECI'),('V. Srinivas','V. Srinivas'),('Nehru Archive','Nehru writings'),('Selected Works','Nehru writings')]:
                if token.lower() in publisher.lower(): origin=group;break
            limited=bool(re.search(r'(?i)(snippet|search (?:index|excerpt)|abstract only|index excerpt|indexed excerpt|metadata only)',scope))
            access='Limited excerpt' if limited else 'Passage inspected'
            sources[sid]={'Source ID':sid,'Title':title,'Institution / author':publisher,'Locator':loc,'Source class and limits':scope,'Access date':research_date,'URL':url,'Access status':access,'Origin ID':origin,'Passage paraphrase':passage}
            retrievals.append(dict(id='R'+sid[1:],source_id=sid,origin_id=origin,url=url,access_date=research_date,route='Web research',method='Selected text',access_status=access,locator=loc,passage_paraphrase=passage,result=scope,next_action='See research queue for open items.'))
        elif row[0]=='F':
            retrievals.append(dict(id='F%02d'%(len(retrievals)+1),source_id=None,url=row[1],access_date=research_date,route='Web research',access_status='Limited or unsuccessful',result=row[2]))
        elif row[0]=='Q':
            _,topic,gap,action=row
            gaps.append(dict(id='Q%02d'%(1+len(gaps)),priority='High' if not gaps else 'Normal',topic=topic,gap=gap,next_action=action,status='Open',record_ids=[]))
    def add(code,phase,label,statement,kind,refs,extras=None,dim=None,index=None):
        section=NAMES[code]; table=tables[section]; data=table['rows']
        phase=int(phase); ph=phases[phase-1] if phase else 'Across phases'
        rid=(('X'+str(phase) if dim=='Era' else 'G')+f'{index:02d}') if dim else code+f'{len(data)+1:02d}'
        ids=list(dict.fromkeys('S%02d'%int(n.strip().lstrip('S')) for n in refs.split(',')))
        assert set(ids)<=set(sources),(rid,ids)
        flag=kind.rstrip('?'); ctype=TYPES[flag]
        field='Finding / value' if code=='V' else 'Finding'
        info={table['lead_columns'][0]:rid,LABEL[code]:label,field:statement,'Claim type':ctype,'Career phase':ph}
        if extras: info.update(extras)
        if dim:
            info.update({'Coverage dimension':dim,'Disposition':{'g':'Evidence not found','u':'Research limitation'}.get(flag,'Material finding')})
        else:
            info['Context IDs']='; '.join('X%d02'%j for j in ([phase] if phase else range(1,len(phases)+1)))
        if code=='T':
            m=re.match(r'^(\d{1,2} [A-Za-z]+ \d{4})(?:\b|$)',label)
            if m:
                for fmt in ['%d %B %Y','%d %b %Y']:
                    try: info['Event date']=datetime.datetime.strptime(m[1],fmt).date().isoformat();break
                    except ValueError: pass
            match=re.match(r'^(\d{4})(?!\d)',label)
            if match: info['Start year']=int(match[1])
        info['Source IDs']='; '.join(ids)
        data.append(info)
        focus='High' if code in 'VEOC' and flag!='g' else 'Normal'
        status={'g':'Not reviewed','u':'Partially supported'}.get(flag,'Supported')
        if kind.endswith('?') or any(sources[i]['Access status']!='Passage inspected' for i in ids): status='Partially supported'
        note={'f':'Check the event and its historical scope against the cited passages.','p':'Evidence concerns the attributed account or position.','a':'Interpretation based on the cited passages. Other readings remain possible.','g':'No positive assertion about the missing evidence. See the limits in the finding.','u':'The evidence leaves part of the account unresolved.'}[flag]
        fields=[field]
        if code=='E':
            fields+= [k for k in ['Candidate votes','Vote share','Opponent votes'] if info.get(k)!=None]
        for col in fields:
            cid='C-'+rid+('' if col==field else {'Candidate votes':'-V','Vote share':'-S','Opponent votes':'-O'}[col])
            eids=[]
            for sid in ids:
                s=sources[sid]
                if s['Access status']!='Passage inspected': continue
                if col!=field and len(ids)>1 and col!='Vote share' and str(info[col]) not in re.sub(r'[,\s]','',s['Passage paraphrase']) and any(str(info[col]) in re.sub(r'[,\s]','',sources[k]['Passage paraphrase']) for k in ids): continue
                eid=rid+'-'+sid+('' if col==field else cid[-2:])
                eids.append(eid)
                evs.append(dict(id=eid,claim_id=cid,source_id=sid,retrieval_id='R'+sid[1:],locator=s['Locator'],passage_paraphrase=s['Passage paraphrase'],relation='Supports' if status=='Supported' else 'Context',reviewed_by='Codex',reviewed_at=research_date,note=note))
            claims.append(dict(id=cid,sheet=section,record_id=rid,field=col,statement=info[col],fingerprint=rw.fingerprint(info[col]),claim_type=ctype,status=status,priority=focus,candidate_source_ids=ids,evidence_ids=eids,contradictions=[statement] if flag=='u' else [],review_note=note))
    for row in parts:
        tag=row[0]
        if tag in ['S','M','Q','F']:continue
        if tag in ['X','G']:
            assert len(row)==12,(file,row)
            dim='Gender' if tag=='G' else 'Era'
            for n,(key,value) in enumerate(zip(CHECKS[dim],row[2:]),1):
                kind,refs,statement=value.split(':',2)
                add('X',row[1],key,statement,kind,refs,dim=dim,index=n)
        elif tag=='E':
            _,phase,yr,route,seat,result,statement,kind,refs,votes,share,rival,opvotes=row
            num=lambda s:int(s.replace(',','')) if s else None
            extra={'Year':int(yr) if yr.isdecimal() else yr,'House / route':route,'Result':result,'Candidate votes':num(votes),'Vote share':float(share.rstrip('%'))/100 if share else None,'Opponent':rival or None,'Opponent votes':num(opvotes),'Signed vote margin':None}
            if share: assert 0<=extra['Vote share']<=1
            if opvotes: assert votes and rival and (result!='Won' or num(votes)>num(opvotes)),row
            add('E',phase,seat,statement,kind,refs,extra)
        else: add(*row)
    assert all(t['rows'] for t in tables.values()) and gaps
    guidance='Read each career in its own institutional setting. Gender gaps flag limits in the inspected sources. Blank election values mean unavailable or inapplicable. Signed margins use the named comparator in the stated ballot.'
    obj=dict(schema_version=1,subject=subject,as_of=research_date,phases=phases,coverage=CHECKS,guidance=guidance,tables=tables,claims=claims,evidence=evs,gaps=gaps,sources=list(sources.values()))
    return obj,retrievals

NAVY='163148'; TEAL='07665F'; INK='213847'; GOLD='A95D14'
GUIDES={
'Overview':'Start here. Follow All citations for sources or Claims for the evidence behind a finding.',
'Context & Constraints':'Read each period separately. The final ten entries address gender across the career.',
'Career Timeline':'Dates preserve the precision of the source. Expand the column group for the career phase.',
'Elections':'Expand the column group for vote totals. Check the route before comparing counts. Blanks mean unavailable or inapplicable.',
'Offices & Party':'Separate mandates and concurrent appointments can overlap. Dates reflect the precision of the records.',
'Policy & Governance':'Distinguish the figure’s role, the action taken and the evidence of results.',
'Ideas & Political Method':'Read stated positions alongside the organizational choices and events that give them context.',
'Controversies':'Distinguish political criticisms, recorded decisions and unresolved historical questions.',
'Legacy & Assessments':'These interpretations weigh the sources and identify limits on what they can establish.',
'Sources':'Select Open source to read the original. Expand the group for provenance, date, limitations and use.',
'Claims':'Each register entry covers a finding or a numeric election field. Evidence opens the first linked passage.',
'Evidence':'Passages are paraphrased. Read linked sources together for compound statements. Expand for notes and reviewer.',
'Citations':'Use the record ID to return to the finding. Each row opens one cited source.',
'Research Queue':'Open questions and the next records to consult. Priority indicates where additional evidence would help most.'}
def style_workbook(path,report,slug,obj,*,profile_label=None):
    research_date=datetime.date.fromisoformat(obj["as_of"])
    wb=load_workbook(path)
    wmap={'ID':10,'Topic':29,'Claim type':18,'Career phase':26,'Coverage item':26,'Disposition':21,'Finding / value':68,'Finding':65,'Statement':65,'Title':47,'Passage paraphrase':68,'URL':18,'Locator':38,'Institution / author':31,'Source class and limits':44,'Claim ID':18,'Evidence ID':19,'Review status':22,'Evidence review':20,'All citations':17,'Claim details':16,'Evidence':23,'Context IDs':24,'House / route':24,'Opponent':23,'Constituency':25,'Year':13,'Result':16,'Vote share':14,'Gap':46,'Next action':48,'Event':30,'Position / institution':31,'Matter':30,'Theme':30,'Initiative / decision':32,'Candidate votes':17,'Signed vote margin':18,'Review note':46}
    for no,ws in enumerate(wb,1):
        name=ws.title
        headers={c.value:c.column for c in ws[5]}
        lead=max(i for i in headers.values() if not ws.column_dimensions[letter(i)].hidden)
        for h,i in headers.items():
            col=ws.column_dimensions[letter(i)]
            col.width=wmap.get(h,17 if h.endswith(' ID') else rw.cell_width(h))
            cell=ws.cell(5,i)
            cell.fill=PatternFill('solid',fgColor=TEAL)
            cell.font=Font(name='Arial',size=10,bold=True,color='FFFFFF')
            cell.alignment=Alignment(vertical='center',wrap_text=True,indent=1)
        ws.sheet_view.zoomScale=80
        ws.sheet_properties.pageSetUpPr.fitToPage=True
        ws.sheet_properties.tabColor=TEAL if no<=2 else ('366680' if no<10 else ('C07E39' if no==14 else '718993'))
        ws.auto_filter.ref=None
        tab=next(iter(ws.tables.values()))
        tab.tableStyleInfo=TableStyleInfo(name='TableStyleLight1',showRowStripes=False)
        for ln in (1,2,3):
            ws.unmerge_cells(start_row=ln,start_column=1,end_row=ln,end_column=lead)
        def band(ln,start,end,content,bg,fg,size,ht,link=None):
            if end>start: ws.merge_cells(start_row=ln,start_column=start,end_row=ln,end_column=end)
            c=ws.cell(ln,start);c.value=content
            if link: c.hyperlink=Hyperlink(ref=c.coordinate,location=link,display=content)
            c.fill=PatternFill('solid',fgColor=bg)
            c.font=Font(name='Arial',size=size,bold=ln==1 or bool(link),color=fg,underline='single' if link else None)
            c.alignment=Alignment(vertical='center',horizontal='left',wrap_text=True,indent=1)
            ws.row_dimensions[ln].height=ht
        band(1,1,lead,f'{obj["subject"]}    /    {name}',NAVY,'FFFFFF',18,39)
        series=profile_label or series_label(slug)
        band(2,1,lead-1,f'INDIAN POLITICS     /     {series}      /      RESEARCHED {research_date.strftime("%d %b %Y").upper()}      /      SHEET {no:02d}', 'D8EDE8',TEAL,10,25)
        to='Career Timeline' if no==1 else 'Overview'
        band(2,lead,lead,'Timeline' if no==1 else 'Overview','D8EDE8',TEAL,10,25,"'"+to+"'!A1")
        band(3,1,lead,GUIDES[name],'ECF3F5','38556A',10,30)
        ws.row_dimensions[4].height=6;ws.row_dimensions[5].height=39
        for r in range(6,ws.max_row+1):
            lines=1
            def cell(h): return ws.cell(r,headers[h])
            key=ws.cell(r,1).value
            if name=='Overview' and key in ['REVIEW','QA']:
                cell('Finding / value').value={'REVIEW':'A supported finding rests on the cited passages read together. For analysis, this describes the evidence behind the interpretation. A gap indicates that the reviewed material cannot settle the question.','QA':'Counts cover registered findings and selected vote fields. Expand grouped columns for detail. Formulas recalculate when opened in a spreadsheet application. See Research Queue for unresolved issues.'}[key]
            if name=='Citations': cell('Meaning').value='See the linked finding, Claims and Evidence for the role of this reference.'
            if name=='Claims' and cell('Field').value=='Vote share': cell('Statement').number_format='0.00%'
            if name in ['Claims','Evidence'] and 'Evidence' in headers and cell('Evidence').value:
                cell('Evidence').value=str(cell('Evidence').value).split(';')[0]+'  ('+str(len(str(cell('Evidence').value).split(';')))+')'
            if name=='Sources':
                cell('Access date').value=research_date;cell('Access date').number_format='d mmm yyyy'
            if name=='Evidence':
                cell('Reviewed at').value=research_date;cell('Reviewed at').number_format='d mmm yyyy'
            if name=='Context & Constraints' and cell('Disposition').value=='Evidence not found':
                cell('Evidence review').value='Evidence gap'
            if 'Evidence review' in headers and cell('Evidence review').value=='Review incomplete':
                cell('Evidence review').value='Partial support'
            for h,i in headers.items():
                c=ws.cell(r,i);v=c.value
                if h=='URL' and c.hyperlink:
                    c.value='Open source';v=c.value
                if c.hyperlink and c.hyperlink.target and c.hyperlink.target.startswith('#'):
                    c.hyperlink=Hyperlink(ref=c.coordinate,location=c.hyperlink.target[1:],display=str(v))
                strong=(i==2 and name not in ['Citations','Evidence','Claims']) or (name=='Context & Constraints' and i==3)
                bg='F1F6F8' if r%2==0 else 'FFFFFF'
                color=TEAL if c.hyperlink else (NAVY if strong else INK)
                if h in ('Evidence review','Review status','Disposition'):
                    if v in ('Supported','Material finding'): bg='E2F3EC';color='1C634E'
                    elif v in ('Evidence gap','Evidence not found','Partial support','Not reviewed','Partially supported','Research limitation','Disputed'): bg='FFF0D8';color='8B4C10'
                if name=='Overview' and str(key).startswith('QA') and key!='QA': bg='E8F1F5';strong=i<=3
                c.font=Font(name='Arial',size=10 if h not in ('Finding','Statement','Finding / value') else 11,color=color,bold=strong,underline='single' if c.hyperlink else None)
                c.fill=PatternFill('solid',fgColor=bg)
                c.alignment=Alignment(horizontal='right' if isinstance(v,(float,int)) or c.data_type=='f' else 'left',vertical='center',indent=1,wrap_text=True)
                if h in ('Year','Start year') and isinstance(v,int): c.number_format='0'
                if v is not None and c.data_type!='f':
                    width=ws.column_dimensions[letter(i)].width
                    n=sum(max(1,len(textwrap.wrap(s,width=max(6,int((width-3)*.90)),break_long_words=True))) for s in str(v).splitlines())
                    lines=max(lines,n)
            ws.row_dimensions[r].height=min(400,max(36,lines*16+13))
        ws.oddFooter.left.text=obj['subject']+'    /    '+name.replace('&','&&')
        ws.oddFooter.right.text='&P'
    wb.save(path)
    check=load_workbook(path)
    assert len(check.sheetnames)==14 and zipfile.ZipFile(path).testzip() is None
    urls={s['URL'] for s in obj['sources']}
    visited=set();counts=collections.Counter()
    for ws in check:
        assert len(ws.tables)==1 and ws.freeze_panes=='C6'
        assert ws.max_row==report['sheets'][ws.title]+5
        for row in ws:
            for c in row:
                assert c.data_type!='e'
                if not c.hyperlink:continue
                if c.hyperlink.location:
                    tab,addr=c.hyperlink.location.rsplit('!',1)
                    assert check[tab.strip("'")][addr].value is not None
                    counts['internal']+=1
                else:
                    assert c.hyperlink.target in urls
                    counts['external']+=1
                    visited.add(c.hyperlink.target)
    assert urls==visited
    for item in report['formula_checks']:
        assert check[item['sheet']][item['cell']].value==item['formula']
    report.update(workbook_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),hyperlinks_checked=sum(counts.values()),link_types=dict(counts),limitations=['External URL destinations match the source register. Availability can change.','Formulas recalculate on opening.','A citation can support one part of a compound finding. Evidence is considered jointly.'])
    report['checks'].update(application_recalculation='NOT RUN',visual_inspection='NOT RUN')
    report['sources']=len(obj['sources'])
    report['open_questions']=len(obj['gaps'])
    return report

def main(slug):
    obj,retr=parse(slug)
    out=ROOT/(SUBJECTS[slug]+'_Political_Research.xlsx')
    folder=ROOT/'research'/slug
    folder.mkdir(exist_ok=True)
    dump(folder/'research.json',obj);dump(folder/'retrievals.json',retr)
    report=rw.build(obj,retr,out,folder/'validation.json')
    report=style_workbook(out,report,slug,obj)
    report['file']=out.name
    dump(folder/'validation.json',report)
    print(slug,report['evidence']['status_counts'],len(report['formula_checks']),'formulas',out.stat().st_size,'bytes',flush=True)
if __name__=='__main__':
    check='--check' in sys.argv
    args=[a for a in sys.argv[1:] if a!='--check']
    groups={'--batch2':BATCH2,'--batch3':BATCH3,'--batch4':BATCH4,'--1960s':SERIES_1960S}
    groups.update({f'--1960s-batch{i}':group for i,group in enumerate(BATCHES_1960S,1)})
    targets=groups.get(args[0],args) if len(args)==1 else args
    targets=targets or (SUBJECTS if check else SERIES_1950S)
    unknown=set(targets)-set(SUBJECTS)
    if unknown:
        sys.exit('Unknown profile or option: '+', '.join(sorted(unknown)))
    for slug in targets:
        if check:
            o,r=parse(slug)
            print(slug,len(rw.validate_data(o,r)),collections.Counter(c['status'] for c in o['claims']))
        else:
            main(slug)
