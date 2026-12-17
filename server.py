import os,json,time,secrets,threading
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.parse import urlparse
Q=[
["טריוויה","מהי בירת יפן?",["טוקיו","קיוטו","סיאול","בייג׳ינג"],0],["טריוויה","כמה לבבות לתמנון?",["1","2","3","4"],2],["טריוויה","איזה כוכב לכת הגדול ביותר?",["מאדים","צדק","שבתאי","נוגה"],1],["טריוויה","מי צייר את המונה ליזה?",["פיקאסו","ואן גוך","מונה","דה וינצ׳י"],3],
["ארץ עיר","מדינה באות י",["יוון","ספרד","צרפת","קנדה"],0],["ארץ עיר","עיר באות ח",["עכו","חיפה","נתניה","רעננה"],1],["ארץ עיר","חיה באות ג",["אריה","נמר","גמל","פיל"],2],["ארץ עיר","צומח באות ת",["ורד","אלון","נענע","תמר"],3],
["תמונות","🇯🇵 איזה דגל?",["סין","יפן","קוריאה","תאילנד"],1],["תמונות","🗼 מה מופיע בתמונה?",["ביג בן","פירמידה","מגדל טוקיו","קולוסיאום"],2],["תמונות","🦩 איזו חיה?",["פלמינגו","חסידה","טווס","ברווז"],0],["תמונות","🪐 איזה כוכב מזוהה עם הטבעות?",["ארץ","מאדים","נוגה","שבתאי"],3],
["אתגר המוח","2, 4, 8, 16, ?",["20","32","24","30"],1],["אתגר המוח","כמה חודשים מכילים 28 ימים?",["1","2","12","6"],2],["אתגר המוח","מה כבד יותר: קילו ברזל או קילו נוצות?",["שווים","ברזל","נוצות","תלוי"],0],["אתגר המוח","אם עקפת את המקום השני, באיזה מקום את?",["ראשון","שלישי","רביעי","שני"],3]]
rooms={}; lock=threading.Lock()
def advance(r):
 if r['i']>=0 and r['i']<16 and time.time()>=r['end']:
  for p in r['players'].values():
   if p.get('answer')==Q[r['i']][3] and not p['done']:p['score']+=100
   p['answer']=None;p['done']=False
  r['i']+=1;r['end']+=20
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
     code=secrets.token_hex(3).upper();pid=secrets.token_hex(12);rooms[code]={'i':-1,'end':0,'host':pid,'players':{pid:{'name':str(d['name'])[:24],'avatar':max(0,min(5,int(d.get('avatar',0)))),'score':0,'answer':None,'done':False}}}
    r=rooms.get(code)
    if not r:return self.send({'error':'החדר לא נמצא'})
    advance(r)
    if a=='join':
     if r['i']!=-1:return self.send({'error':'המשחק כבר התחיל'})
     pid=secrets.token_hex(12);r['players'][pid]={'name':str(d['name'])[:24],'avatar':max(0,min(5,int(d.get('avatar',0)))),'score':0,'answer':None,'done':False}
    p=r['players'].get(pid)
    if not p:return self.send({'error':'יש להצטרף לחדר'})
    if a=='start' and pid==r['host'] and r['i']==-1:r['i']=0;r['end']=time.time()+20
    if a=='answer' and 0<=r['i']<16 and d.get('i')==r['i'] and not p['done']:
     if d.get('answer') in range(4):p['answer']=d['answer']
     if d.get('done'):
      p['done']=True
      if p.get('answer')==Q[r['i']][3]:p['score']+=100
    i=r['i'];self.send({'room':code,'pid':pid,'host':pid==r['host'],'i':i,'left':max(0,r['end']-time.time()),'q':Q[i][:3] if 0<=i<16 else None,'answer':p['answer'],'done':p['done'],'players':sorted([{'name':v['name'],'avatar':v.get('avatar',0),'score':v['score'],'done':v['done']} for v in r['players'].values()],key=lambda v:-v['score'])})
  except Exception:self.send({'error':'שגיאה, נסו שוב'})
ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','10000'))),H).serve_forever()
