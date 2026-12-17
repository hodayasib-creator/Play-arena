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
import random
import hashlib
from urllib.parse import quote
PHOTO_BANK=json.loads("[[\"מפורסמים\",\"גל גדות\",\"Gal Gadot (43759226631).jpg\",640,\"Gage Skidmore\",\"by-sa/2.0\"],[\"מפורסמים\",\"נועה קירל\",\"1 Noa Kirel.jpg\",400,\"Tal Abudi\",\"by-sa/3.0\"],[\"מפורסמים\",\"טיילור סוויפט\",\"Taylor Swift 2013.jpg\",0,\"Georges Biard\",\"by-sa/3.0\"],[\"מפורסמים\",\"ליאו מסי\",\"Lionel Messi 2018.jpg\",0,\"Екатерина Лаут / soccer.ru\",\"by-sa/3.0\"],[\"מפורסמים\",\"ליאור רז\",\"Lior Raz 1.jpg\",500,\"Ofer Hajayov\",\"by-sa/3.0\"],[\"מדינות\",\"צרפת\",\"Eiffel Tower Paris.jpg\",0,\"Adam Andrzejewski\",\"by/3.0\"],[\"מדינות\",\"מצרים\",\"Giza-pyramids.JPG\",0,\"Robster1983\",\"zero/1.0\"],[\"מדינות\",\"איטליה\",\"Colosseum Rome .jpg\",0,\"Michael LoCascio\",\"by-sa/3.0\"],[\"מדינות\",\"הודו\",\"Taj Mahal 01.JPG\",0,\"Prakrit25\",\"by-sa/3.0\"],[\"מדינות\",\"אוסטרליה\",\"SydneyOperaHouse.jpg\",0,\"Bjarte Sorensen\",\"by-sa/3.0\"]]")
def visual_questions(rng):
 result=[]
 for category in ['מפורסמים','מדינות']:
  pool=[x for x in PHOTO_BANK if x[0]==category]
  for cat,answer,name,width,author,license in rng.sample(pool,2):
   name=name.replace(' ','_'); h=hashlib.md5(name.encode()).hexdigest(); path=h[0]+'/'+h[:2]+'/'+quote(name,safe=''); original='https://upload.wikimedia.org/wikipedia/commons/'+path
   thumb='https://upload.wikimedia.org/wikipedia/commons/thumb/'+path+'/'+str(width)+'px-'+quote(name,safe='') if width else original
   opts=[answer]+rng.sample([x[1] for x in pool if x[1]!=answer],3);rng.shuffle(opts)
   credit={'url':'https://commons.wikimedia.org/wiki/File:'+quote(name,safe=''),'author':author,'license':'https://creativecommons.org/'+('publicdomain/' if license.startswith('zero') else 'licenses/')+license+'/','title':name.replace('_',' ')}
   result.append([cat,'מי בתמונה?' if cat=='מפורסמים' else 'באיזו מדינה צולמה התמונה?',opts,opts.index(answer),{'src':thumb,'fallback':original,'blur':cat=='מפורסמים','credit':credit}])
 rng.shuffle(result)
 return result
def make_questions(level):
 rng=random.SystemRandom()
 base=BANK[level] if level in BANK else Q
 capitals=[('צרפת','פריז'),('איטליה','רומא'),('ספרד','מדריד'),('יוון','אתונה'),('פורטוגל','ליסבון'),('גרמניה','ברלין'),('אוסטריה','וינה'),('פולין','ורשה'),('יפן','טוקיו'),('קנדה','אוטווה'),('אוסטרליה','קנברה'),('מצרים','קהיר'),('בריטניה','לונדון'),('נורווגיה','אוסלו'),('שוודיה','סטוקהולם'),('פינלנד','הלסינקי'),('דנמרק','קופנהגן'),('אירלנד','דבלין'),('הונגריה','בודפשט'),('צ׳כיה','פראג'),('ברזיל','ברזיליה'),('ארגנטינה','בואנוס איירס'),('מקסיקו','מקסיקו סיטי'),('הודו','ניו דלהי'),('תאילנד','בנגקוק'),('דרום קוריאה','סיאול'),('סין','בייג׳ינג'),('ניו זילנד','ולינגטון'),('קניה','ניירובי'),('מרוקו','רבאט')]
 people=[('ליאו מסי','כדורגל'),('כריסטיאנו רונאלדו','כדורגל'),('מייקל ג׳ורדן','כדורסל'),('סרינה ויליאמס','טניס'),('יוסיין בולט','אתלטיקה'),('מייקל פלפס','שחייה'),('גל גדות','משחק'),('נועה קירל','מוזיקה'),('עומר אדם','מוזיקה'),('ליאור רז','משחק'),('דני אבדיה','כדורסל'),('ערן זהבי','כדורגל'),('לינוי אשרם','התעמלות אמנותית'),('ארטיום דולגופיאט','התעמלות מכשירים'),('טיילור סוויפט','מוזיקה'),('ביונסה','מוזיקה'),('טום קרוז','משחק'),('רוג׳ר פדרר','טניס')]
 def item(cat,q,ans,wrong):
  opts=[ans]+rng.sample(list(dict.fromkeys(x for x in wrong if x!=ans)),3);rng.shuffle(opts);return [cat,q,opts,opts.index(ans)]
 trivia=base[:4]+[item('טריוויה','מהי בירת '+a+'?',b,[v for _,v in capitals]) for a,b in capitals]
 words=[('א','אריה'),('ב','ברווז'),('ג','גמל'),('ד','דוב'),('ז','זברה'),('ח','חתול'),('ט','טווס'),('י','יען'),('כ','כלב'),('נ','נמר'),('ס','סוס'),('ע','עז'),('פ','פיל'),('צ','צב'),('ק','קוף'),('ש','שועל'),('ת','תנין')]
 city=base[4:8]+[item('ארץ עיר','איזו חיה מתחילה באות '+a+'?',b,[v for _,v in words]) for a,b in words]
 celeb=base[8:12]+[item('מפורסמים וספורט','באיזה תחום מוכר/ת '+a+'?',b,[v for _,v in people]) for a,b in people]
 math=base[12:16]
 scale={'קל':1,'בינוני':2,'קשה':4,'מאוד קשה':8}.get(level,1)
 for a in range(2,22):
  for b in range(2,16):
   x=a*scale;y=b;z=x*y
   math.append(item('מתמטיקה',f'{x} × {y} = ?',str(z),[str(z+k) for k in [-y,-1,1,y,2*y] if z+k>=0]))
 return rng.sample(trivia,4)+[['ארץ עיר','האות: '+l,FIELDS,None] for l in rng.sample(list(CITY),4)]+visual_questions(rng)+rng.sample(math,4)
CITY=json.loads("{\"א\":[[\"איטליה\",\"אוסטריה\",\"אוסטרליה\",\"ארגנטינה\",\"אירלנד\",\"איסלנד\",\"אוקראינה\"],[\"אשדוד\",\"אשקלון\",\"אילת\",\"אור עקיבא\",\"אתונה\"],[\"אריה\",\"ארנב\",\"אוגר\",\"אייל\"],[\"אורן\",\"אלון\",\"אקליפטוס\",\"אבטיח\"],[\"ארון\",\"אבן\",\"אגרטל\",\"אופניים\"],[\"אורי\",\"אדם\",\"איתי\",\"אלון\"],[\"אור\",\"איילת\",\"אפרת\",\"אנה\"],[\"אופה\",\"אדריכל\",\"אחות\",\"אמן\"]],\"ב\":[[\"ברזיל\",\"בלגיה\",\"בולגריה\",\"בחריין\"],[\"בת ים\",\"באר שבע\",\"ברלין\",\"בוסטון\"],[\"ברווז\",\"בונה\",\"בואש\"],[\"בננה\",\"ברוש\",\"בצל\"],[\"בקבוק\",\"בית\",\"בגד\"],[\"בן\",\"ברק\",\"בועז\"],[\"בת אל\",\"בר\",\"בלה\"],[\"בנאי\",\"בלש\",\"בנקאי\"]],\"ג\":[[\"גרמניה\",\"גאורגיה\",\"גאנה\",\"גואטמלה\"],[\"גבעתיים\",\"גדרה\",\"גלזגו\"],[\"גמל\",\"גירית\",\"ג׳ירפה\"],[\"גפן\",\"גזר\",\"גרניום\"],[\"גיטרה\",\"גלגל\",\"גביע\"],[\"גיא\",\"גל\",\"גיל\"],[\"גל\",\"גילי\",\"גאיה\"],[\"גנן\",\"גרפיקאי\",\"גאולוג\"]],\"ד\":[[\"דנמרק\",\"דומיניקה\"],[\"דימונה\",\"דבלין\",\"דובאי\"],[\"דוב\",\"דולפין\",\"דג\"],[\"דקל\",\"דובדבן\",\"דליה\"],[\"דלת\",\"דגל\",\"דלי\"],[\"דוד\",\"דן\",\"דניאל\"],[\"דנה\",\"דפנה\",\"דניאלה\"],[\"דייג\",\"דייל\",\"דוגמן\"]],\"מ\":[[\"מצרים\",\"מרוקו\",\"מקסיקו\",\"מלטה\"],[\"מודיעין\",\"מדריד\",\"מילאנו\"],[\"ממותה\",\"מדוזה\",\"מכרסם\"],[\"מנגו\",\"מלון\",\"מנטה\"],[\"מיטה\",\"מזלג\",\"מחשב\"],[\"משה\",\"מאור\",\"מיכאל\"],[\"מיכל\",\"מיה\",\"מאיה\"],[\"מורה\",\"מהנדס\",\"מנהל\"]],\"ש\":[[\"שוודיה\",\"שוויץ\",\"שווייץ\"],[\"שדרות\",\"שיקגו\",\"שכם\"],[\"שועל\",\"שבלול\",\"שימפנזה\"],[\"שקד\",\"שושנה\",\"שיבולת שועל\"],[\"שולחן\",\"שעון\",\"שטיח\"],[\"שי\",\"שחר\",\"שלומי\"],[\"שירה\",\"שני\",\"שרון\"],[\"שוטר\",\"שחקן\",\"שף\"]],\"ק\":[[\"קנדה\",\"קניה\",\"קובה\",\"קפריסין\"],[\"קריית גת\",\"קהיר\",\"קופנהגן\"],[\"קוף\",\"קרנף\",\"קיפוד\"],[\"קקטוס\",\"קיווי\",\"קנה\"],[\"כיסא\",\"קערה\",\"קלמר\",\"קופסה\"],[\"קובי\",\"קאי\"],[\"קורל\",\"קרן\"],[\"קצב\",\"קופאי\",\"קונדיטור\"]],\"ס\":[[\"ספרד\",\"סין\",\"סינגפור\",\"סרביה\"],[\"סיאול\",\"סכנין\",\"סידני\"],[\"סוס\",\"סנאי\",\"סרטן\"],[\"סביון\",\"סלק\",\"סחלב\"],[\"ספר\",\"ספה\",\"סיר\"],[\"סער\",\"סהר\",\"סמי\"],[\"סיון\",\"ספיר\",\"סופי\"],[\"ספר\",\"סופר\",\"סנדלר\"]]}")
FIELDS=['ארץ','עיר','חי','צומח','דומם','ילד','ילדה','מקצוע']
def points(q,a):
 if q[0]=='ארץ עיר':
  if not isinstance(a,list):return 0
  letter=q[1][-1]
  return sum(12.5 for i,v in enumerate(a[:8]) if isinstance(v,str) and v.strip() in CITY[letter][i] and v.strip().startswith(letter))
 return 100 if a==q[3] else 0
rooms={}; lock=threading.Lock()
def advance(r):
 if r['i']>=0 and r['i']<16 and time.time()>=r['end']:
  for p in r['players'].values():
   if not p['done']:p['score']+=points(r['questions'][r['i']],p.get('answer'))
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
     code=secrets.token_hex(3).upper();pid=secrets.token_hex(12);rooms[code]={'questions':make_questions(d.get('level','קל')),'practice':bool(d.get('practice')),'mode':d.get('mode','solo'),'level':d.get('level','קל'),'i':-1,'end':0,'host':pid,'players':{pid:{'name':str(d['name'])[:24],'avatar':max(0,min(5,int(d.get('avatar',0)))),'lips':max(0,min(3,int(d.get('lips',0)))),'hair':max(0,min(5,int(d.get('hair',0)))),'skin':max(0,min(4,int(d.get('skin',0)))),'team':1 if d.get('team')==1 else 2,'ready':False,'score':0,'answer':None,'done':False}}}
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
    if a=='skip' and r.get('practice') and pid==r['host'] and 0<=r['i']<16:
     r['end']=time.time();advance(r)
    if a=='answer' and 0<=r['i']<16 and d.get('i')==r['i'] and not p['done']:
     if r['questions'][r['i']][0]=='ארץ עיר' and isinstance(d.get('answer'),list):p['answer']=[str(v)[:80] for v in d['answer'][:8]]
     elif d.get('answer') in range(4):p['answer']=d['answer']
     if d.get('done'):
      p['done']=True
      p['score']+=points(r['questions'][r['i']],p.get('answer'))
    i=r['i'];self.send({'room':code,'pid':pid,'host':pid==r['host'],'practice':r.get('practice',False),'mode':r['mode'],'level':r['level'],'i':i,'left':max(0,r['end']-time.time()),'q':r['questions'][i][:3] if 0<=i<16 else None,'image':{k:v for k,v in r['questions'][i][4].items() if k!='credit'} if 0<=i<16 and len(r['questions'][i])>4 else None,'credits':[q[4]['credit'] for q in r['questions'] if len(q)>4] if i>=16 else [],'ready':p.get('ready',False),'allReady':all(v.get('ready',False) for v in r['players'].values()),'answer':p['answer'],'done':p['done'],'players':sorted([{'name':v['name'],'avatar':v.get('avatar',0),'lips':v.get('lips',0),'hair':v.get('hair',0),'skin':v.get('skin',0),'team':v.get('team',1),'score':v['score'],'ready':v.get('ready',False),'done':v['done']} for v in r['players'].values()],key=lambda v:-v['score'])})
  except Exception:self.send({'error':'שגיאה, נסו שוב'})
ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','10000'))),H).serve_forever()
