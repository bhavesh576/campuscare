import os, re, hashlib, json
import httpx
from datetime import datetime, timezone
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, Header, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, Column, Integer, String, Boolean, Float, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from dotenv import load_dotenv

load_dotenv()
DB_URL=os.getenv('DATABASE_URL','sqlite:///./campuscare.db')
engine=create_engine(DB_URL, connect_args={'check_same_thread':False} if DB_URL.startswith('sqlite') else {})
SessionLocal=sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base=declarative_base()
class User(Base):
    __tablename__='users'; id=Column(Integer,primary_key=True); name=Column(String); student_id=Column(String,unique=True); email=Column(String,unique=True); password=Column(String); role=Column(String)
class Complaint(Base):
    __tablename__='complaints'; id=Column(Integer,primary_key=True); student_id=Column(String); title=Column(String); description=Column(Text); location=Column(String); floor=Column(String); room=Column(String); severity=Column(String); category=Column(String); department=Column(String); priority=Column(String); hazard=Column(Boolean,default=False); is_duplicate=Column(Boolean,default=False); similarity=Column(Float,default=0); related_issue_id=Column(Integer,nullable=True); keywords=Column(Text,default=''); status=Column(String,default='open'); analysis_source=Column(String,default='Local Smart Analysis'); duplicate_group_id=Column(Integer,nullable=True); prevalence_count=Column(Integer,default=1); latitude=Column(Float); longitude=Column(Float); created_at=Column(DateTime,default=lambda:datetime.now(timezone.utc)); updated_at=Column(DateTime,default=lambda:datetime.now(timezone.utc))
class StatusHistory(Base):
    __tablename__='complaint_status_history'; id=Column(Integer,primary_key=True); complaint_id=Column(Integer); old_status=Column(String); new_status=Column(String); changed_by=Column(String); note=Column(String,default=''); created_at=Column(DateTime,default=lambda:datetime.now(timezone.utc))
class Notification(Base):
    __tablename__='notifications'; id=Column(Integer,primary_key=True); user_id=Column(Integer); complaint_id=Column(Integer,nullable=True); message=Column(String); read=Column(Boolean,default=False); created_at=Column(DateTime,default=lambda:datetime.now(timezone.utc))
class ComplaintMedia(Base):
    __tablename__='complaint_media'; id=Column(Integer,primary_key=True); complaint_id=Column(Integer); filename=Column(String); stored_path=Column(String); content_type=Column(String); created_at=Column(DateTime,default=lambda:datetime.now(timezone.utc))
Base.metadata.create_all(engine)

def db():
    s=SessionLocal()
    try: yield s
    finally: s.close()
def seed(s):
    if s.query(User).count(): return
    s.add_all([User(name='Bhavesh Tarale',student_id='STU001',email='student@gsmcoe.ac.in',password='student123',role='student'),User(name='Campus Admin',student_id='ADMIN001',email='admin@gsmcoe.ac.in',password='admin123',role='admin')])
    seed=[('Water leakage in classroom C204','Water is leaking from the ceiling in classroom C204.','C Wing','2','C204','high','Plumbing','Facilities','high',False,'open'),('WiFi not working in the library','The campus WiFi connection is unavailable in the library.','Library','','','medium','IT / Network','IT Department','medium',False,'in_progress'),('Garbage overflowing near the canteen','The garbage bin is overflowing near the canteen entrance.','Canteen','','','medium','Cleaning','Housekeeping','medium',False,'resolved'),('Broken fan in classroom B302','The ceiling fan is not working in classroom B302.','B Wing','3','B302','medium','Electrical','Electrical Maintenance','medium',False,'open'),('Electric sparking near the laboratory','There is dangerous electric sparking near the laboratory.','A Wing','','','critical','Safety','Security / Safety','critical',True,'open'),('Toilet in D Wing washroom is clogged','The toilet drain is clogged in the D Wing washroom.','D Wing','','','high','Sanitation','Sanitation','high',False,'in_progress')]
    for title,desc,loc,floor,room,sev,cat,dept,pri,haz,status in seed:
        s.add(Complaint(title=title,description=desc,location=loc,floor=floor,room=room,severity=sev,category=cat,department=dept,priority=pri,hazard=haz,status=status,student_id='STU001',keywords=','.join(re.findall(r'[a-z]{4,}',desc.lower())),analysis_source='Local Smart Analysis',latitude=18.62,longitude=73.80))
    s.commit()
with SessionLocal() as s: seed(s)

def token(u): return hashlib.sha256(f'{u.email}:{u.role}:campuscare'.encode()).hexdigest()
def current(authorization:Optional[str]=Header(None),s:Session=Depends(db)):
    if not authorization: raise HTTPException(401,'Please log in')
    t=authorization.replace('Bearer ',''); u=next((x for x in s.query(User).all() if token(x)==t),None)
    if not u: raise HTTPException(401,'Session expired')
    return u
def analyze(text, severity):
    t=text.lower(); rules=[(['water','leak','pipe','tap','plumbing','drip','overflow'],'Plumbing','Facilities'),(['light','bulb','fan','switch','electric','power','wiring','spark'],'Electrical','Electrical Maintenance'),(['wifi','internet','network','router','connection','lan'],'IT / Network','IT Department'),(['garbage','dustbin','waste','dirty','cleaning','trash'],'Cleaning','Housekeeping'),(['toilet','washroom','sewage','drain','clogged','bathroom'],'Sanitation','Sanitation'),(['road','bench','chair','wall','ceiling','door','window','building','furniture','classroom'],'Infrastructure','Maintenance'),(['fire','smoke','spark','sparking','danger','unsafe','injury','accident','hazard','burn','electrocution','shock'],'Safety','Security / Safety')]
    category,dept='Other','General Administration'
    for words,c,d in rules:
        if any(w in t for w in words): category,dept=c,d; break
    hazard=any(w in t for w in ['fire','smoke','sparking','spark','injury','accident','danger','unsafe','hazard','burn','electrocution','shock','gas leak'])
    sev=str(severity).lower(); priority='critical' if hazard or sev=='critical' else sev if sev in ['low','medium','high'] else 'medium'
    keywords=sorted({w for w in re.findall(r'[a-z]{3,}',t) if any(w in r[0] for r in rules) or w in ['ceiling','classroom','laboratory']})[:10]
    return category,dept,priority,hazard,keywords

def sim(a,b):
    A=set(re.findall(r'[a-z]{4,}',a.lower())); B=set(re.findall(r'[a-z]{4,}',b.lower())); return len(A&B)/len(A|B) if A and B else 0
def out(c,s):
    u=s.query(User).filter_by(student_id=c.student_id).first()
    return {'id':c.id,'student_id':c.student_id,'student':u.name if u else c.student_id,'title':c.title,'description':c.description,'location':c.location,'floor':c.floor,'room':c.room,'severity':c.severity,'category':c.category,'department':c.department,'priority':c.priority,'hazard':c.hazard,'is_duplicate':c.is_duplicate,'similarity':round(c.similarity*100),'related_issue_id':c.related_issue_id,'prevalence_count':c.prevalence_count or 1,'keywords':[x for x in (c.keywords or '').split(',') if x],'status':c.status,'analysis_source':c.analysis_source,'latitude':c.latitude,'longitude':c.longitude,'created_at':c.created_at.isoformat(),'updated_at':c.updated_at.isoformat()}
class Login(BaseModel): email:str; password:str=''
class NewComplaint(BaseModel): description:str=Field(min_length=5); location:str; floor:str=''; room:str=''; severity:str='medium'
class StatusUpdate(BaseModel): status:str
app=FastAPI(title='CampusCare API')
UPLOAD_DIR=os.path.join(os.path.dirname(__file__),'uploads'); os.makedirs(UPLOAD_DIR,exist_ok=True)
AI_RUNTIME={'enabled':False,'api_url':'','model':'','api_key':''}
origins=os.getenv('FRONTEND_ORIGINS','http://localhost:5500,http://127.0.0.1:5500').split(',')
_extra = os.getenv('EXTRA_ORIGINS','')
if _extra:
    origins += [o.strip() for o in _extra.split(',') if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r'https://.*\.(vercel\.app|onrender\.com|e2b\.app)|https?://localhost(:\d+)?',
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)
# Look for frontend in multiple locations so it works in local dev AND on Render
_HERE = os.path.dirname(os.path.abspath(__file__))
_FRONTEND_CANDIDATES = [
    os.path.join(_HERE, 'static'),                   # build-time copied (render-build.sh)
    os.path.join(_HERE, '..', 'frontend'),           # direct from repo (fallback)
]
FRONTEND_DIR = next((p for p in _FRONTEND_CANDIDATES if os.path.isdir(os.path.join(p, 'css'))), None)

@app.get('/')
def root():
    if FRONTEND_DIR:
        return FileResponse(os.path.join(FRONTEND_DIR, 'index.html'))
    return {'service':'CampusCare API','status':'running','docs':'/docs','note':'Frontend not found. Place static files in backend/static or ../frontend'}

# Serve static assets (css/js/assets) and sibling HTML pages
if FRONTEND_DIR:
    for _sub in ('css','js','assets'):
        _p = os.path.join(FRONTEND_DIR, _sub)
        if os.path.isdir(_p):
            app.mount('/' + _sub, StaticFiles(directory=_p, html=True), name='static_' + _sub)
    @app.get('/{page}.html')
    def _html_page(page: str):
        f = os.path.join(FRONTEND_DIR, page + '.html')
        if os.path.isfile(f):
            return FileResponse(f)
        raise HTTPException(404, 'Not found')
@app.get('/api/health')
def health(): return {'ok':True,'service':'CampusCare'}
@app.post('/api/auth/login')
def login(x:Login,s:Session=Depends(db)):
    u=s.query(User).filter(User.email.ilike(x.email)).first()
    if not u or (x.password and x.password!=u.password): raise HTTPException(401,'Invalid email or password')
    return {'token':token(u),'user':{'id':u.id,'name':u.name,'student_id':u.student_id,'email':u.email,'role':u.role}}
@app.get('/api/auth/me')
def me(u=Depends(current)): return {'id':u.id,'name':u.name,'student_id':u.student_id,'email':u.email,'role':u.role}
@app.get('/api/complaints')
def complaints(u=Depends(current),s:Session=Depends(db)):
    q=s.query(Complaint); q=q.filter(Complaint.student_id==u.student_id) if u.role=='student' else q; return [out(c,s) for c in q.order_by(Complaint.created_at.desc()).all()]
@app.get('/api/complaints/{cid}')
def complaint(cid:int,u=Depends(current),s:Session=Depends(db)):
    c=s.get(Complaint,cid)
    if not c or (u.role=='student' and c.student_id!=u.student_id): raise HTTPException(404,'Complaint not found')
    return out(c,s)
@app.post('/api/complaints')
def create(x:NewComplaint,u=Depends(current),s:Session=Depends(db)):
    cat,dept,pri,haz,kw=analyze(x.description+' '+x.location+' '+x.room,x.severity); source='Local Smart Analysis'
    ai=ai_try(x.description,x.severity) if ((AI_RUNTIME.get('enabled') and AI_RUNTIME.get('api_key')) or os.getenv('AI_API_KEY')) else None
    if ai: cat,dept,pri,haz,kw=ai; source='AI'
    best=None; score=0
    for c in s.query(Complaint).filter(Complaint.status!='resolved').all():
        z=sim(x.description+' '+x.location+' '+x.room,c.description+' '+c.location+' '+(c.room or ''))
        if z>score: score,best=z,c
    locations={'A Wing':(18.6205,73.7995),'B Wing':(18.6210,73.7998),'C Wing':(18.6210,73.8006),'D Wing':(18.6202,73.8005),'Library':(18.6207,73.8001),'Canteen':(18.6200,73.8008),'Admin Block':(18.6203,73.8000),'Sports':(18.6195,73.8002),'Parking':(18.6197,73.7994)}; lat,lon=locations.get(x.location,(18.6204,73.8002))
    threshold=float(os.getenv('DUPLICATE_THRESHOLD','0.42')); duplicate=bool(best and score>=threshold)
    group=(best.duplicate_group_id if best and best.duplicate_group_id else (best.id if duplicate else None))
    prevalence=(best.prevalence_count or 1)+1 if duplicate else 1
    if duplicate: best.duplicate_group_id=group; best.prevalence_count=prevalence; best.priority='high' if best.priority=='medium' and prevalence>=3 else best.priority
    c=Complaint(student_id=u.student_id,title=x.description.strip()[:70],description=x.description.strip(),location=x.location,floor=x.floor,room=x.room,severity=x.severity,category=cat,department=dept,priority='high' if pri=='medium' and prevalence>=3 else pri,hazard=haz,is_duplicate=duplicate,similarity=score if best else 0,related_issue_id=best.id if duplicate else None,duplicate_group_id=group,prevalence_count=prevalence,keywords=','.join(kw),status='open',analysis_source=source,latitude=lat,longitude=lon)
    s.add(c); s.commit(); s.refresh(c); return out(c,s)
@app.patch('/api/complaints/{cid}/status')
def status(cid:int,x:StatusUpdate,u=Depends(current),s:Session=Depends(db)):
    if u.role!='admin': raise HTTPException(403,'Admin access required')
    if x.status not in ['open','in_progress','resolved']: raise HTTPException(400,'Invalid status')
    c=s.get(Complaint,cid)
    if not c: raise HTTPException(404,'Complaint not found')
    old=c.status; c.status=x.status; c.updated_at=datetime.now(timezone.utc); s.add(StatusHistory(complaint_id=c.id,old_status=old,new_status=x.status,changed_by=u.email,note=f'Status changed by {u.name}')); owner=s.query(User).filter_by(student_id=c.student_id).first(); s.add(Notification(user_id=owner.id if owner else 0,complaint_id=c.id,message=f'Complaint #{c.id} is now {x.status.replace("_"," ")}')); s.commit(); s.refresh(c); return out(c,s)
@app.get('/api/admin/dashboard')
def dashboard(u=Depends(current),s:Session=Depends(db)):
    if u.role!='admin': raise HTTPException(403,'Admin access required')
    cs=s.query(Complaint).all(); return {'total':len(cs),'open':sum(c.status=='open' for c in cs),'in_progress':sum(c.status=='in_progress' for c in cs),'resolved':sum(c.status=='resolved' for c in cs),'high_critical':sum(c.priority in ['high','critical'] for c in cs),'hazards':sum(c.hazard for c in cs),'duplicates':sum(c.is_duplicate for c in cs),'by_department':{d:sum(c.department==d and c.status!='resolved' for c in cs) for d in sorted({c.department for c in cs})}}
@app.get('/api/map/issues')
def mapissues(u=Depends(current),s:Session=Depends(db)): return [out(c,s) for c in s.query(Complaint).all()]

@app.get('/api/complaints/{cid}/history')
def history(cid:int,u=Depends(current),s:Session=Depends(db)):
    c=s.get(Complaint,cid)
    if not c or (u.role=='student' and c.student_id!=u.student_id): raise HTTPException(404,'Complaint not found')
    rows=s.query(StatusHistory).filter_by(complaint_id=cid).order_by(StatusHistory.created_at).all()
    if not rows: return [{'old_status':None,'new_status':'submitted','changed_by':'CampusCare','note':'Complaint submitted','created_at':c.created_at.isoformat()}]
    return [{'old_status':r.old_status,'new_status':r.new_status,'changed_by':r.changed_by,'note':r.note,'created_at':r.created_at.isoformat()} for r in rows]

@app.get('/api/notifications')
def notifications(u=Depends(current),s:Session=Depends(db)):
    return [{'id':n.id,'complaint_id':n.complaint_id,'message':n.message,'read':n.read,'created_at':n.created_at.isoformat()} for n in s.query(Notification).filter_by(user_id=u.id).order_by(Notification.created_at.desc()).limit(20).all()]

@app.patch('/api/notifications/{nid}/read')
def notification_read(nid:int,u=Depends(current),s:Session=Depends(db)):
    n=s.query(Notification).filter_by(id=nid,user_id=u.id).first()
    if not n: raise HTTPException(404,'Notification not found')
    n.read=True; s.commit(); return {'ok':True}

@app.get('/api/departments')
def departments(u=Depends(current),s:Session=Depends(db)):
    names=sorted({c.department for c in s.query(Complaint).all()})
    return [{'name':n,'open_count':sum(c.department==n and c.status!='resolved' for c in s.query(Complaint).all())} for n in names]

@app.patch('/api/complaints/{cid}/department')
def reassign(cid:int, payload:dict, u=Depends(current), s:Session=Depends(db)):
    if u.role!='admin': raise HTTPException(403,'Admin access required')
    department=str(payload.get('department','')).strip()
    if not department: raise HTTPException(400,'Department is required')
    c=s.get(Complaint,cid)
    if not c: raise HTTPException(404,'Complaint not found')
    c.department=department; c.updated_at=datetime.now(timezone.utc); owner=s.query(User).filter_by(student_id=c.student_id).first(); s.add(Notification(user_id=owner.id if owner else 0,complaint_id=c.id,message=f'Complaint #{c.id} was routed to {department}')); s.commit(); return out(c,s)

@app.get('/api/dashboard/analytics')
def analytics(u=Depends(current),s:Session=Depends(db)):
    if u.role!='admin': raise HTTPException(403,'Admin access required')
    cs=s.query(Complaint).all()
    def counts(attr):
        vals=sorted({getattr(c,attr) for c in cs}); return [{'label':v,'count':sum(getattr(c,attr)==v for c in cs)} for v in vals]
    return {'status':counts('status'),'priority':counts('priority'),'category':counts('category'),'department':counts('department')}

@app.post('/api/ai/analyze')
def ai_analyze(payload:dict,u=Depends(current)):
    # Safe prototype fallback: a provider can be wired server-side through .env later.
    text=str(payload.get('description','')); severity=str(payload.get('severity','medium'))
    cat,dept,pri,haz,kw=analyze(text,severity)
    return {'category':cat,'department':dept,'priority':pri,'hazard':haz,'keywords':kw,'confidence':0.82,'analysis_source':'Local Smart Analysis','fallback':True}

def ai_try(description,severity):
    try:
        url=AI_RUNTIME.get('api_url') or os.getenv('AI_API_URL','https://api.openai.com/v1/chat/completions'); key=AI_RUNTIME.get('api_key') or os.getenv('AI_API_KEY',''); model=AI_RUNTIME.get('model') or os.getenv('AI_MODEL','gpt-4o-mini')
        prompt='Return JSON only with category, department, priority, hazard, keywords. Complaint: '+description+' Severity: '+severity
        with httpx.Client(timeout=float(os.getenv('AI_TIMEOUT','10'))) as client:
            r=client.post(url,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'},json={'model':model,'temperature':0,'messages':[{'role':'system','content':'You classify campus complaints. Valid priority: low, medium, high, critical. hazard is boolean.'},{'role':'user','content':prompt}]})
            r.raise_for_status(); raw=r.json()['choices'][0]['message']['content']; raw=re.sub(r'^```json|```$','',raw.strip()).strip(); d=json.loads(raw)
        cat=str(d['category']); dept=str(d['department']); pri=str(d['priority']).lower(); haz=bool(d['hazard']); kw=[str(x) for x in d.get('keywords',[])][:10]
        if pri not in ['low','medium','high','critical'] or not cat or not dept: return None
        return cat,dept,pri,haz,kw
    except Exception:
        return None

@app.get('/api/dashboard/student')
def student_dashboard(u=Depends(current),s:Session=Depends(db)):
    cs=s.query(Complaint).filter_by(student_id=u.student_id).all()
    return {'total':len(cs),'open':sum(c.status=='open' for c in cs),'in_progress':sum(c.status=='in_progress' for c in cs),'resolved':sum(c.status=='resolved' for c in cs),'high_critical':sum(c.priority in ['high','critical'] for c in cs)}

@app.get('/api/map/buildings')
def buildings(u=Depends(current),s:Session=Depends(db)):
    names=['A Wing','B Wing','C Wing','D Wing','Library','Canteen','Admin Block','Sports','Parking']
    cs=s.query(Complaint).all()
    return [{'name':n,'active_issues':sum(c.location==n and c.status!='resolved' for c in cs),'critical':sum(c.location==n and c.priority=='critical' for c in cs)} for n in names]

@app.get('/api/map/floors')
def floors(u=Depends(current)):
    return [{'id':'ground','label':'Ground Floor'},{'id':'1','label':'1st Floor'},{'id':'2','label':'2nd Floor'},{'id':'3','label':'3rd Floor'}]

@app.get('/api/ai/status')
def ai_status(u=Depends(current)):
    return {'enabled':bool(os.getenv('AI_API_KEY')),'provider':'OpenAI-compatible','model':os.getenv('AI_MODEL','gpt-4o-mini'),'mode':'AI with local fallback' if os.getenv('AI_API_KEY') else 'Local Smart Analysis'}

@app.post('/api/ai/test')
def ai_test(u=Depends(current)):
    return {'ok':bool(os.getenv('AI_API_KEY')),'message':'AI provider is configured.' if os.getenv('AI_API_KEY') else 'No AI key configured. Local analysis remains active.'}

@app.post('/api/complaints/{cid}/media')
async def upload_media(cid:int, file:UploadFile=File(...), u=Depends(current), s:Session=Depends(db)):
    c=s.get(Complaint,cid)
    if not c or (u.role=='student' and c.student_id!=u.student_id): raise HTTPException(404,'Complaint not found')
    allowed={'image/jpeg','.jpg','image/png','.png','image/webp','.webp'}
    suffix=os.path.splitext(file.filename or '')[1].lower()
    if file.content_type not in {'image/jpeg','image/png','image/webp'} or suffix not in {'.jpg','.jpeg','.png','.webp'}: raise HTTPException(400,'Only JPG, PNG and WEBP images are supported')
    data=await file.read()
    if len(data)>5*1024*1024: raise HTTPException(400,'Image must be smaller than 5 MB')
    safe=f'{cid}_{int(datetime.now().timestamp())}{suffix}'
    path=os.path.join(UPLOAD_DIR,safe)
    with open(path,'wb') as f: f.write(data)
    m=ComplaintMedia(complaint_id=cid,filename=file.filename or safe,stored_path=safe,content_type=file.content_type); s.add(m); s.commit()
    return {'id':m.id,'filename':m.filename,'url':'/uploads/'+safe}

@app.get('/api/complaints/{cid}/media')
def media(cid:int,u=Depends(current),s:Session=Depends(db)):
    c=s.get(Complaint,cid)
    if not c or (u.role=='student' and c.student_id!=u.student_id): raise HTTPException(404,'Complaint not found')
    return [{'id':m.id,'filename':m.filename,'url':'/uploads/'+m.stored_path,'content_type':m.content_type} for m in s.query(ComplaintMedia).filter_by(complaint_id=cid).all()]

@app.post('/api/complaints/{cid}/verify')
def verify(cid:int,u=Depends(current),s:Session=Depends(db)):
    c=s.get(Complaint,cid)
    if not c or c.student_id!=u.student_id: raise HTTPException(404,'Complaint not found')
    if c.status!='resolved': raise HTTPException(400,'Complaint must be resolved before verification')
    c.status='closed'; c.updated_at=datetime.now(timezone.utc); s.add(StatusHistory(complaint_id=cid,old_status='resolved',new_status='closed',changed_by=u.email,note='Resolution verified by student')); s.commit(); return out(c,s)

@app.post('/api/complaints/{cid}/reopen')
def reopen(cid:int,u=Depends(current),s:Session=Depends(db)):
    c=s.get(Complaint,cid)
    if not c or (u.role=='student' and c.student_id!=u.student_id): raise HTTPException(404,'Complaint not found')
    old=c.status; c.status='open'; c.updated_at=datetime.now(timezone.utc); s.add(StatusHistory(complaint_id=cid,old_status=old,new_status='open',changed_by=u.email,note='Complaint reopened')); s.commit(); return out(c,s)

app.mount('/uploads', StaticFiles(directory=UPLOAD_DIR), name='uploads')

@app.get('/api/settings/ai')
def get_ai_settings(u=Depends(current)):
    if u.role!='admin': raise HTTPException(403,'Admin access required')
    return {'enabled':AI_RUNTIME['enabled'],'api_url':AI_RUNTIME['api_url'] or os.getenv('AI_API_URL',''),'model':AI_RUNTIME['model'] or os.getenv('AI_MODEL','gpt-4o-mini'),'configured':bool(AI_RUNTIME['api_key'] or os.getenv('AI_API_KEY')),'analysis_mode':'AI with Local Smart fallback' if (AI_RUNTIME['enabled'] and (AI_RUNTIME['api_key'] or os.getenv('AI_API_KEY'))) else 'Local Smart Analysis'}

@app.put('/api/settings/ai')
def save_ai_settings(payload:dict,u=Depends(current)):
    if u.role!='admin': raise HTTPException(403,'Admin access required')
    AI_RUNTIME['enabled']=bool(payload.get('enabled',False)); AI_RUNTIME['api_url']=str(payload.get('api_url','')).strip(); AI_RUNTIME['model']=str(payload.get('model','')).strip();
    if payload.get('api_key'): AI_RUNTIME['api_key']=str(payload['api_key']).strip()
    return get_ai_settings(u)

if __name__ == '__main__':
    import uvicorn
    uvicorn.run('main:app', host='0.0.0.0', port=int(os.getenv('PORT', '8000')))
