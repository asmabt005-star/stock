import os,secrets,sqlite3,io
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI,Request,HTTPException
from fastapi.responses import HTMLResponse,RedirectResponse,StreamingResponse,FileResponse
from starlette.middleware.sessions import SessionMiddleware
from jinja2 import Environment,FileSystemLoader,select_autoescape
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
import db
BASE=Path(__file__).parent
# Personnalisation (variables d'environnement) : aucune mention d'une faculté précise par défaut.
ORG={
    'pays':os.getenv('ORG_PAYS','République algérienne démocratique et populaire'),
    'universite':os.getenv('ORG_UNIVERSITE','Université'),
    'faculte':os.getenv('ORG_FACULTE','Faculté'),
    'app':os.getenv('APP_NAME','Stock Manager'),
}
@asynccontextmanager
async def lifespan(app):
    db.init(); yield
app=FastAPI(title=ORG['app'],lifespan=lifespan,docs_url=None,redoc_url=None,openapi_url=None)
app.add_middleware(SessionMiddleware,secret_key=os.getenv('FSEI_SECRET') or secrets.token_hex(32),https_only=os.getenv('FSEI_HTTPS')=='1',same_site='lax',max_age=28800)
env=Environment(loader=FileSystemLoader(BASE),autoescape=select_autoescape(['html']))
ASSETS={'style.css':'text/css','app.js':'application/javascript'}
@app.get('/static/{filename}')
def static_asset(filename:str):
    if filename not in ASSETS: raise HTTPException(404)
    return FileResponse(BASE/filename,media_type=ASSETS[filename])
env.globals.update(numero=db.numero,org=ORG)
LABELS={'entree':'Bon d’entrée','sortie':'Bon de sortie','decharge':'Fiche de décharge','reintegration':'Bon de réintégration'}
NAV={'dashboard':'Tableau de bord','magasins':'Magasins','articles':'Articles','stocks':'État des stocks','entree':'Entrées','sortie':'Sorties / Bons','decharge':'Décharges','reintegration':'Réintégrations','equipements':'Patrimoine','alertes':'Alertes','journal':'Journal des mouvements','comptes':'Utilisateurs','audit':'Audit','demandes':'Demandes','validations':'Validations','inventaire':'Inventaire','rapports':'Rapports','transferts':'Transferts','fournisseurs':'Fournisseurs'}
GROUPS=[('Pilotage',['dashboard','alertes','rapports']),('Référentiels',['magasins','articles','fournisseurs']),('Stock',['stocks','entree','sortie','transferts']),('Patrimoine',['equipements','decharge','reintegration','inventaire']),('Circuit',['demandes','validations']),('Traçabilité',['journal','audit']),('Administration',['comptes'])]
ICONS={
 'dashboard':'<rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/>',
 'alertes':'<path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/>',
 'rapports':'<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 5-6"/>',
 'magasins':'<path d="M3 9l1-5h16l1 5"/><path d="M4 9v11h16V9"/><path d="M9 20v-6h6v6"/>',
 'articles':'<path d="M21 8l-9-5-9 5 9 5 9-5z"/><path d="M3 8v8l9 5 9-5V8"/>',
 'fournisseurs':'<rect x="1" y="6" width="14" height="10" rx="1"/><path d="M15 9h4l3 3v4h-7"/><circle cx="6" cy="18" r="2"/><circle cx="18" cy="18" r="2"/>',
 'stocks':'<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v6c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 11v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6"/>',
 'entree':'<path d="M12 3v12"/><path d="M7 10l5 5 5-5"/><path d="M4 21h16"/>',
 'sortie':'<path d="M12 15V3"/><path d="M7 8l5-5 5 5"/><path d="M4 21h16"/>',
 'transferts':'<path d="M4 8h14l-3-3"/><path d="M20 16H6l3 3"/>',
 'equipements':'<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>',
 'decharge':'<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 14l2 2 4-4"/>',
 'reintegration':'<path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/>',
 'inventaire':'<path d="M9 11l3 3 8-8"/><path d="M20 12v7a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h9"/>',
 'demandes':'<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
 'validations':'<path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="M22 4L12 14l-3-3"/>',
 'journal':'<path d="M4 4h12a4 4 0 0 1 4 4v12H8a4 4 0 0 1-4-4z"/><path d="M8 9h8M8 13h8"/>',
 'audit':'<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
 'comptes':'<circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0"/><path d="M17 11a3 3 0 1 0 0-6M22 21a6 6 0 0 0-4-5.6"/>',
}
env.globals.update(groups=GROUPS,icons=ICONS)
def user(request):
    uid=request.session.get('uid'); rows=db.query('SELECT id,username,role FROM users WHERE id=?',(uid,)) if uid else []
    return rows[0] if rows else None
def token(request):
    if 'csrf' not in request.session: request.session['csrf']=secrets.token_urlsafe(32)
    return request.session['csrf']
def render(request,page,**kw):
    return HTMLResponse(env.get_template('index.html').render(user=user(request),page=page,nav=NAV,csrf=token(request),cle=secrets.token_urlsafe(24),labels=LABELS,flash=request.session.pop('flash',None),**kw))
def redir(url): return RedirectResponse(url,status_code=303)
def check(request,form):
    if not secrets.compare_digest(str(form.get('csrf','')),str(request.session.get('csrf','!'))): raise HTTPException(403,'Jeton de sécurité invalide.')
def access(request,roles=None):
    u=user(request)
    if not u: raise HTTPException(401,'Authentification requise.')
    if roles and u['role'] not in roles: raise HTTPException(403,'Accès interdit.')
    return u
@app.get('/')
def home(request:Request): return redir('/dashboard' if user(request) else '/login')
@app.get('/login')
def login_get(request:Request): return render(request,'login')
@app.post('/login')
async def login_post(request:Request):
    f=await request.form(); check(request,f)
    rows=db.query('SELECT * FROM users WHERE username=?',(str(f.get('username','')),))
    if not rows or not db.verify(str(f.get('password','')),rows[0]['password']):
        request.session['flash']='Identifiants incorrects.'; return redir('/login')
    request.session.clear(); request.session['uid']=rows[0]['id']; token(request); return redir('/dashboard')
@app.post('/logout')
async def logout(request:Request):
    f=await request.form(); check(request,f); request.session.clear(); return redir('/login')
@app.get('/document/{oid}.pdf')
def document(request:Request,oid:int):
    access(request); rows=db.query(db.OP_SQL+' WHERE o.id=?',(oid,))
    if not rows: raise HTTPException(404)
    r=rows[0]; buf=io.BytesIO(); c=canvas.Canvas(buf,pagesize=A4); w,h=A4
    c.setTitle(LABELS[r['type']]+' '+db.numero(r))
    c.setFont('Helvetica',9); c.drawCentredString(w/2,h-49,ORG['pays']); c.drawCentredString(w/2,h-64,ORG['universite']); c.drawCentredString(w/2,h-79,ORG['faculte'])
    c.setStrokeColorRGB(.03,.48,.58); c.setLineWidth(1.5); c.line(42,h-95,w-42,h-95)
    c.setFillColorRGB(.04,.19,.32); c.setFont('Helvetica-Bold',21); c.drawCentredString(w/2,h-137,LABELS[r['type']].upper()); c.setFont('Helvetica',12); c.drawCentredString(w/2,h-158,db.numero(r)); c.setFillColorRGB(0,0,0)
    fields=[('Date (UTC)',r['date_op']),('Magasin',r['magasin']),('Article',r['ref']+' — '+r['article']),('Quantité',str(r['qte'])+' '+r['unite']),('Variation du stock disponible',str(r['delta'])),('Inventaire',r['inventaire']),('Série',r['serie']),('Bénéficiaire',r['beneficiaire']),('Structure',r['structure']),('Justificatif / autorisation',r['justificatif']),('État constaté',r['etat']),('Échéance',r['echeance']),('Agent de saisie',r['agent']),('Observations',r['notes'])]
    if r['type']=='entree': fields.extend([('Prix unitaire (DA)',f"{r['prix_centimes']/100:.2f}"),('Total (DA)',f"{r['prix_centimes']*r['qte']/100:.2f}")])
    if r['origine_id']:
        origin=db.query('SELECT * FROM operations WHERE id=?',(r['origine_id'],))[0]; fields.append(('Décharge initiale',db.numero(origin)))
    y=h-191
    for k,v in fields:
        if v is None or v=='': continue
        c.setFont('Helvetica-Bold',9); c.drawString(44,y,k); c.setFont('Helvetica',10)
        for line in simpleSplit(str(v),'Helvetica',10,w-248):
            if y<90: c.showPage(); y=h-50; c.setFont('Helvetica',10)
            c.drawString(205,y,line); y-=13
        y-=9
    if y<145: c.showPage(); y=h-70
    c.setFont('Helvetica-Bold',10)
    for i,s in enumerate(('Magasinier','Bénéficiaire / réceptionnaire','Responsable habilité')): c.drawCentredString(105+190*i,y-23,s)
    c.setFont('Helvetica-Oblique',9); c.drawCentredString(w/2,45,'Document généré par '+ORG['app']+'. Signatures manuscrites requises.')
    c.save(); buf.seek(0); return StreamingResponse(buf,media_type='application/pdf',headers={'Content-Disposition':f'inline; filename="{db.numero(r)}.pdf"'})
@app.get('/{page}')
def get_page(request:Request,page:str):
    if not user(request): return redir('/login')
    if page not in NAV: raise HTTPException(404)
    u=access(request,('admin',) if page in ('comptes','audit') else None)
    data={}; m=db.query('SELECT * FROM magasins ORDER BY nom'); a=db.query('SELECT * FROM articles ORDER BY nom')
    if page=='dashboard':
        data.update(stocks=db.query(db.STOCK_SQL), operations=db.query(db.OP_SQL+' ORDER BY o.id DESC LIMIT 8'), alert_data=db.alerts(), counts=db.query("SELECT (SELECT count(*) FROM articles) articles,(SELECT count(*) FROM magasins) magasins,(SELECT coalesce(sum(qte),0) FROM stocks) qte,(SELECT count(*) FROM affectations WHERE active=1) affectations,(SELECT count(*) FROM operations WHERE type='entree' AND substr(date_op,1,7)=strftime('%Y-%m','now')) entrees,(SELECT count(*) FROM operations WHERE type IN ('sortie','decharge') AND substr(date_op,1,7)=strftime('%Y-%m','now')) sorties")[0])
    if page in ('magasins','articles','stocks','entree','sortie'): data.update(magasins=m,articles=a)
    if page=='stocks': data['stocks']=db.query(db.STOCK_SQL+' ORDER BY m.nom,a.nom')
    if page in LABELS:
        data['operations']=db.query(db.OP_SQL+' WHERE o.type=? ORDER BY o.id DESC',(page,))
    if page=='decharge': data['equipements']=db.query(db.EQ_SQL+" WHERE e.statut='disponible' ORDER BY e.inventaire")
    if page=='reintegration': data.update(affectations=db.query(db.AFF_SQL+' WHERE f.active=1'),magasins=m)
    if page=='equipements': data.update(equipements=db.query(db.EQ_SQL+' ORDER BY e.inventaire'),affectations=db.query(db.AFF_SQL+' WHERE f.active=1'))
    if page=='alertes': data['alert_data']=db.alerts()
    if page=='journal': data['operations']=db.query(db.OP_SQL+' ORDER BY o.id DESC')
    if page=='comptes': data['comptes']=db.query('SELECT id,username,role FROM users ORDER BY username')
    if page=='audit': data['audit']=db.query('SELECT a.*,u.username FROM audit a JOIN users u ON u.id=a.user_id ORDER BY a.id DESC')
    if page=='inventaire': data['equipements']=db.query(db.EQ_SQL+' ORDER BY e.inventaire')
    if page=='rapports': data.update(stocks=db.query(db.STOCK_SQL+' ORDER BY m.nom,a.nom'),operations=db.query(db.OP_SQL+' ORDER BY o.id DESC LIMIT 20'))
    return render(request,page,**data)
@app.post('/{page}')
async def post_page(request:Request,page:str):
    u=access(request); f=await request.form(); check(request,f); d=dict(f); uid=u['id']
    try:
        if page=='magasins': db.add_magasin(uid,d.get('code'),d.get('nom'),d.get('localisation'))
        elif page=='articles': db.add_article(uid,d.get('ref'),d.get('nom'),d.get('categorie'),d.get('unite'),d.get('type'))
        elif page=='stocks': db.set_seuil(uid,db.integer(d.get('magasin_id'),'Magasin'),db.integer(d.get('article_id'),'Article'),d.get('seuil'))
        elif page=='comptes': db.add_user(d.get('username'),str(d.get('password','')),d.get('role'),uid)
        elif page in LABELS:
            oid=db.op(uid,page,d); request.session['flash']='Opération enregistrée et document disponible.'; return redir('/'+page+'#op-'+str(oid))
        else: raise HTTPException(404)
        request.session['flash']='Enregistrement réussi.'
    except (db.RuleError,sqlite3.IntegrityError) as e:
        request.session['flash']='Erreur : '+(str(e) if isinstance(e,db.RuleError) else 'Référence en double ou donnée incompatible.')
    return redir('/'+page)
