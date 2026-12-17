import os,json,time,secrets,threading
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.parse import urlparse
Q=[
["טריוויה","מהי בירת יפן?",["טוקיו","קיוטו","סיאול","בייג׳ינג"],0],["טריוויה","כמה לבבות לתמנון?",["1","2","3","4"],2],["טריוויה","איזה כוכב לכת הגדול ביותר?",["מאדים","צדק","שבתאי","נוגה"],1],["טריוויה","מי צייר את המונה ליזה?",["פיקאסו","ואן גוך","מונה","דה וינצ׳י"],3],
["ארץ עיר","מדינה באות י",["יוון","ספרד","צרפת","קנדה"],0],["ארץ עיר","עיר באות ח",["עכו","חיפה","נתניה","רעננה"],1],["ארץ עיר","חיה באות ג",["אריה","נמר","גמל","פיל"],2],["ארץ עיר","צומח באות ת",["ורד","אלון","נענע","תמר"],3],
["תמונות","🇯🇵 איזה דגל?",["סין","יפן","קוריאה","תאילנד"],1],["תמונות","🗼 מה מופיע בתמונה?",["ביג בן","פירמידה","מגדל טוקיו","קולוסיאום"],2],["תמונות","🦩 איזו חיה?",["פלמינגו","חסידה","טווס","ברווז"],0],["תמונות","🪐 איזה כוכב מזוהה עם הטבעות?",["ארץ","מאדים","נוגה","שבתאי"],3],
["אתגר המוח","2, 4, 8, 16, ?",["20","32","24","30"],1],["אתגר המוח","כמה חודשים מכילים 28 ימים?",["1","2","12","6"],2],["אתגר המוח","מה כבד יותר: קילו ברזל או קילו נוצות?",["שווים","ברזל","נוצות","תלוי"],0],["אתגר המוח","אם עקפת את המקום השני, באיזה מקום את?",["ראשון","שלישי","רביעי","שני"],3]]
Q[12:16]=[["מתמטיקה","כמה זה 12 כפול 8?",["84","96","108","88"],1],["מתמטיקה","מהם 25% מתוך 240?",["40","50","60","80"],2],["היגיון","מה המספר הבא: 3, 6, 12, 24?",["48","36","30","42"],0],["מתמטיקה","מהו השורש של 169?",["11","12","14","13"],3]]
BANK={
'קל':Q,
'בינוני':Q[:12]+[["מתמטיקה","17 × 6",["92","102","112","96"],1],["מתמטיקה","15% מתוך 200",["15","20","30","35"],2],["היגיון","1, 4, 9, 16, ?",["25","24","32","20"],0],["מתמטיקה","144 ÷ 12",["10","11","13","12"],3]],
'קשה':Q[:12]+[["מתמטיקה","7² + 8²",["111","113","115","121"],1],["מתמטיקה","3x + 7 = 28",["5","6","7","8"],2],["היגיון","2, 6, 12, 20, ?",["30","28","32","26"],0],["מתמטיקה","√225 + 9",["21","22","23","24"],3]],
'מאוד קשה':Q[:12]+[["מתמטיקה","2⁸ − 3⁴",["165","175","185","195"],1],["מתמטיקה","ממוצע 12, 19, 26, 35",["21","22","23","24"],2],["היגיון","1, 1, 2, 3, 5, 8, ?",["13","11","15","16"],0],["מתמטיקה","כמה דרכים לסדר 5 עצמים שונים?",["25","60","100","120"],3]]}
rooms={}; lock=threading.Lock()
def advance(r):
 if r['i']>=0 and r['i']<16 and time.time()>=r['end']:
  for p in r['players'].values():
   if p.get('answer')==r['questions'][r['i']][3] and not p['done']:p['score']+=100
   p['answer']=None;p['done']=False
  r['i']+=1;r['end']+=10 if r['i']<4 else 20
  if r['i']<16:advance(r)
class H(BaseHTTPRequestHandler):
 def send(self,obj):
  b=json.dumps(obj,ensure_ascii=False).encode();self.send_response(200);self.send_header('Content-Type','application/json; charset=utf-8');self.end_headers();self.wfile.write(b)
 def do_GET(self):
  b=open('index.html','rb').read();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write(b)
 def do_POST(self):
  try:
   d=json.loads(self.rfile.read(int(self.headers['Content-Length'])));a=d['action'];code=d.get('room','');pid=d.get('pid','')
   with lock:
    if a=='create':
     code=secrets.token_hex(3).upper();pid=secrets.token_hex(12);rooms[code]={'questions':BANK.get(d.get('level'),Q),'mode':d.get('mode','solo'),'level':d.get('level','קל'),'i':-1,'end':0,'host':pid,'players':{pid:{'name':str(d['name'])[:24],'avatar':max(0,min(5,int(d.get('avatar',0)))),'lips':max(0,min(3,int(d.get('lips',0)))),'hair':max(0,min(5,int(d.get('hair',0)))),'skin':max(0,min(4,int(d.get('skin',0)))),'team':1 if d.get('team')==1 else 2,'ready':False,'score':0,'answer':None,'done':False}}}
    r=rooms.get(code)
    if not r:return self.send({'error':'החדר לא נמצא'})
    advance(r)
    if a=='join':
     if r['i']!=-1:return self.send({'error':'המשחק כבר התחיל'})
     pid=secrets.token_hex(12);r['players'][pid]={'name':str(d['name'])[:24],'avatar':max(0,min(5,int(d.get('avatar',0)))),'lips':max(0,min(3,int(d.get('lips',0)))),'hair':max(0,min(5,int(d.get('hair',0)))),'skin':max(0,min(4,int(d.get('skin',0)))),'team':1 if d.get('team')==1 else 2,'ready':False,'score':0,'answer':None,'done':False}
    p=r['players'].get(pid)
    if not p:return self.send({'error':'יש להצטרף לחדר'})
    if a=='ready' and r['i']==-1:p['ready']=bool(d.get('ready'))
    if a=='start' and pid==r['host'] and r['i']==-1:
     if not all(v.get('ready',False) for v in r['players'].values()):return self.send({'error':'ממתינים שכל השחקנים יהיו מוכנים'})
     r['i']=0;r['end']=time.time()+10
    if a=='answer' and 0<=r['i']<16 and d.get('i')==r['i'] and not p['done']:
     if d.get('answer') in range(4):p['answer']=d['answer']
     if d.get('done'):
      p['done']=True
      if p.get('answer')==r['questions'][r['i']][3]:p['score']+=100
    i=r['i'];self.send({'room':code,'pid':pid,'host':pid==r['host'],'mode':r['mode'],'level':r['level'],'i':i,'left':max(0,r['end']-time.time()),'q':r['questions'][i][:3] if 0<=i<16 else None,'ready':p.get('ready',False),'allReady':all(v.get('ready',False) for v in r['players'].values()),'answer':p['answer'],'done':p['done'],'players':sorted([{'name':v['name'],'avatar':v.get('avatar',0),'lips':v.get('lips',0),'hair':v.get('hair',0),'skin':v.get('skin',0),'team':v.get('team',1),'score':v['score'],'ready':v.get('ready',False),'done':v['done']} for v in r['players'].values()],key=lambda v:-v['score'])})
  except Exception:self.send({'error':'שגיאה, נסו שוב'})
ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','10000'))),H).serve_forever()
