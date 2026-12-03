from flask import Flask,request,jsonify,session,send_from_directory,g
from werkzeug.security import generate_password_hash,check_password_hash
from pathlib import Path
import sqlite3,os,secrets,datetime,math
ROOT=Path(__file__).resolve().parents[1]
app=Flask(__name__,static_folder=None); app.secret_key=os.environ.get('SECRET_KEY') or secrets.token_hex(32);app.config.update(SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Strict')
DB=os.environ.get('DATABASE',str(ROOT/'database/adotapet.db'))
def db():
 if 'db' not in g:
  g.db=sqlite3.connect(DB);g.db.row_factory=sqlite3.Row;g.db.execute('PRAGMA foreign_keys=ON')
 return g.db
@app.teardown_appcontext
def close(e):
 if 'db' in g:g.db.close()
def rows(sql,args=()):return [dict(x) for x in db().execute(sql,args)]
def fail(msg,code=400):return jsonify(erro=msg),code
@app.errorhandler(ValueError)
def invalid(e):return fail(str(e))
@app.errorhandler(sqlite3.IntegrityError)
def conflict(e):db().rollback();return fail('Dados duplicados ou vínculo inválido.',409)
def data():
 x=request.get_json(silent=True)
 if not isinstance(x,dict):raise ValueError('Envie um objeto JSON.')
 return x
def text(x,k):
 v=x.get(k); 
 if not isinstance(v,str) or not v.strip():raise ValueError('Campo obrigatório: '+k)
 return v.strip()
def choice(x,k,opts):
 v=text(x,k)
 if v not in opts:raise ValueError('Valor inválido: '+k)
 return v
def date(x,k):return datetime.date.fromisoformat(text(x,k)).isoformat()
def num(x,k,zero=False):
 try:v=float(x[k])
 except (KeyError,ValueError,TypeError):raise ValueError('Quantidade inválida')
 if not math.isfinite(v) or v<0 or (not zero and v==0) or round(v,3)!=v:raise ValueError('Quantidade inválida')
 return v
def ident(x,k):
 try:v=int(x[k])
 except (KeyError,ValueError,TypeError):raise ValueError('Seleção inválida: '+k)
 if v<=0:raise ValueError('Seleção inválida')
 return v
def insert(t,x):
 cur=db().execute(f'INSERT INTO {t} ({",".join(x)}) VALUES ({",".join("?" for _ in x)})',tuple(x.values()));return cur.lastrowid
def created(i):db().commit();return jsonify(id=i),201
@app.before_request
def auth():
 if request.path.startswith('/api/') and request.path!='/api/auth/login':
  if not session.get('uid'):return fail('Entre no sistema.',401)
  if request.method!='GET' and (request.path.startswith('/api/adocoes') or request.path=='/api/produtos' or request.path=='/api/usuarios') or request.path=='/api/usuarios':
   if session.get('perfil')!='coordenador':return fail('Acesso restrito.',403)
@app.get('/')
def index():return send_from_directory(ROOT/'frontend','index.html')
@app.post('/api/auth/login')
def login():
 x=data();u=db().execute('SELECT * FROM Usuario WHERE email=?',(text(x,'email').lower(),)).fetchone()
 if not u or not check_password_hash(u['senha_hash'],text(x,'senha')):return fail('Credenciais inválidas.',401)
 session.clear();session.update(uid=u['id'],perfil=u['perfil']);return jsonify(nome=u['nome'],perfil=u['perfil'])
@app.post('/api/auth/logout')
def logout():session.clear();return jsonify(ok=True)
@app.route('/api/animais',methods=['GET','POST'])
def animais():
 if request.method=='GET':return jsonify(rows('SELECT * FROM Animal WHERE nome LIKE ? AND (?="" OR situacao=?) ORDER BY nome',('%'+request.args.get('nome','')+'%',request.args.get('situacao',''),request.args.get('situacao',''))))
 x=animal_fields(data());x['usuario_id']=session['uid'];return created(insert('Animal',x))
def animal_fields(x, editing=False):return dict(nome=text(x,'nome'),especie=choice(x,'especie',['canino','felino']),sexo=choice(x,'sexo',['macho','femea','desconhecido']),porte=choice(x,'porte',['pequeno','medio','grande']),idade=x.get('idade',''),resgate=date(x,'resgate'),situacao=choice(x,'situacao',['tratamento','disponivel']+(['adotado'] if editing else [])),observacoes=x.get('observacoes',''))
@app.patch('/api/animais/<int:i>')
def edit(i):
 x=animal_fields(data(),True);db().execute('BEGIN IMMEDIATE');a=db().execute('SELECT situacao FROM Animal WHERE id=?',(i,)).fetchone()
 if not a:return fail('Animal inexistente',404)
 if a['situacao']=='adotado':x['situacao']='adotado'
 elif x['situacao']=='adotado':return fail('Registre a adoção pelo módulo Adoções.',409)
 db().execute('UPDATE Animal SET '+','.join(k+'=?' for k in x)+' WHERE id=?',(*x.values(),i));db().commit();return jsonify(ok=True)
@app.route('/api/contatos',methods=['GET','POST'])
def contatos():
 if request.method=='GET':return jsonify(rows('SELECT * FROM Contato ORDER BY nome'))
 x=data();return created(insert('Contato',dict(nome=text(x,'nome'),telefone=text(x,'telefone'))))
@app.route('/api/adocoes',methods=['GET','POST'])
def adocoes():
 if request.method=='GET':return jsonify(rows('SELECT a.*, n.nome animal,c.nome adotante FROM Adocao a JOIN Animal n ON n.id=a.animal_id JOIN Contato c ON c.id=a.contato_id ORDER BY a.id DESC'))
 x=data();i=ident(x,'animal_id');db().execute('BEGIN IMMEDIATE');a=db().execute('SELECT * FROM Animal WHERE id=?',(i,)).fetchone()
 if not a or a['situacao']!='disponivel':return fail('Animal indisponível.',409)
 dt=date(x,'data')
 if dt<a['resgate']:return fail('Data anterior ao resgate.')
 j=insert('Adocao',dict(animal_id=i,contato_id=ident(x,'contato_id'),usuario_id=session['uid'],data=dt));db().execute('UPDATE Animal SET situacao="adotado" WHERE id=?',(i,));return created(j)
@app.patch('/api/adocoes/<int:i>/devolucao')
def devolver(i):
 dt=date(data(),'data');db().execute('BEGIN IMMEDIATE');a=db().execute('SELECT * FROM Adocao WHERE id=?',(i,)).fetchone()
 if not a or a['devolucao']:return fail('Adoção não ativa.',409)
 if dt<a['data']:return fail('Data anterior à adoção.')
 db().execute('UPDATE Adocao SET devolucao=? WHERE id=?',(dt,i));db().execute('UPDATE Animal SET situacao="disponivel" WHERE id=?',(a['animal_id'],));db().commit();return jsonify(ok=True)
SALDO='SELECT p.*, COALESCE(SUM(CASE WHEN m.tipo="entrada" THEN m.quantidade ELSE -m.quantidade END),0) saldo FROM Produto p LEFT JOIN Movimento m ON p.id=m.produto_id'
@app.route('/api/produtos',methods=['GET','POST'])
def produtos():
 if request.method=='GET':return jsonify([dict(x,saldo=round(x['saldo'],3),alerta=round(x['saldo'],3)<x['minimo']) for x in rows(SALDO+' GROUP BY p.id')])
 x=data();return created(insert('Produto',dict(nome=text(x,'nome'),unidade=choice(x,'unidade',['kg','L','un']),minimo=num(x,'minimo',True))))
@app.post('/api/movimentos/<tipo>')
def movimento(tipo):
 if tipo not in ['entrada','saida']:return fail('Tipo inválido',404)
 x=data();i=ident(x,'produto_id');q=num(x,'quantidade');db().execute('BEGIN IMMEDIATE');a=rows(SALDO+' WHERE p.id=? GROUP BY p.id',(i,))
 if not a:return fail('Produto inexistente',404)
 if tipo=='saida' and round(a[0]['saldo'],3)<q:return fail('Saldo insuficiente.',409)
 return created(insert('Movimento',dict(produto_id=i,contato_id=ident(x,'contato_id') if tipo=='entrada' and x.get('contato_id') else None,usuario_id=session['uid'],tipo=tipo,quantidade=q,data=date(x,'data'),observacao=x.get('observacao',''))))
def periodo():
 a=datetime.date.fromisoformat(request.args.get('inicio') or '0001-01-01').isoformat()
 b=datetime.date.fromisoformat(request.args.get('fim') or '9999-12-31').isoformat()
 if a>b:raise ValueError('Data inicial posterior à data final.')
 return a,b
@app.get('/api/movimentos')
def movimentos():return jsonify(rows('SELECT m.*,p.nome produto,p.unidade,c.nome doador FROM Movimento m JOIN Produto p ON p.id=m.produto_id LEFT JOIN Contato c ON c.id=m.contato_id WHERE m.tipo=? AND m.data BETWEEN ? AND ? ORDER BY m.id DESC',(request.args.get('tipo','entrada'),*periodo())))
@app.get('/api/relatorios')
def relatorios():
 a,b=periodo();return jsonify(resgates=rows('SELECT count(*) total FROM Animal WHERE resgate BETWEEN ? AND ?',(a,b))[0]['total'],adocoes=rows('SELECT count(*) total FROM Adocao WHERE data BETWEEN ? AND ?',(a,b))[0]['total'],acolhidos=rows('SELECT count(*) total FROM Animal WHERE situacao!="adotado"')[0]['total'],disponiveis=rows('SELECT count(*) total FROM Animal WHERE situacao="disponivel"')[0]['total'],entradas=rows('SELECT p.nome,p.unidade,SUM(m.quantidade) total FROM Movimento m JOIN Produto p ON p.id=m.produto_id WHERE m.tipo="entrada" AND m.data BETWEEN ? AND ? GROUP BY p.id',(a,b)))
@app.route('/api/usuarios',methods=['GET','POST'])
def usuarios():
 if request.method=='GET':return jsonify(rows('SELECT id,nome,email,perfil FROM Usuario'))
 x=data();s=text(x,'senha');e=text(x,'email').lower()
 if len(s)<8 or '@' not in e:return fail('E-mail inválido ou senha com menos de 8 caracteres.')
 return created(insert('Usuario',dict(nome=text(x,'nome'),email=e,senha_hash=generate_password_hash(s),perfil=choice(x,'perfil',['coordenador','voluntario']))))
def init():
 with app.app_context():
  db().executescript((ROOT/'database/schema.sql').read_text());
  if not rows('SELECT id FROM Usuario'):insert('Usuario',dict(nome='Coordenação demo',email='admin@adotapet.test',senha_hash=generate_password_hash(os.environ.get('ADMIN_PASSWORD','AdotaPet123!')),perfil='coordenador'));db().commit()
if __name__=='__main__':init();app.run(host='127.0.0.1',port=5000)
