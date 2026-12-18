import os,json,time,secrets,threading
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.parse import urlparse
import random
import hashlib
from urllib.parse import quote
PHOTO_BANK=json.loads("[[\"מפורסמים\",\"גל גדות\",\"Gal Gadot (43759226631).jpg\",640,\"Gage Skidmore\",\"by-sa/2.0\"],[\"מפורסמים\",\"נועה קירל\",\"1 Noa Kirel.jpg\",400,\"Tal Abudi\",\"by-sa/3.0\"],[\"מפורסמים\",\"טיילור סוויפט\",\"Taylor Swift 2013.jpg\",0,\"Georges Biard\",\"by-sa/3.0\"],[\"מפורסמים\",\"ליאו מסי\",\"Lionel Messi 2018.jpg\",0,\"Екатерина Лаут / soccer.ru\",\"by-sa/3.0\"],[\"מפורסמים\",\"ליאור רז\",\"Lior Raz 1.jpg\",500,\"Ofer Hajayov\",\"by-sa/3.0\"],[\"מדינות\",\"צרפת\",\"Eiffel Tower Paris.jpg\",0,\"Adam Andrzejewski\",\"by/3.0\"],[\"מדינות\",\"מצרים\",\"Giza-pyramids.JPG\",0,\"Robster1983\",\"zero/1.0\"],[\"מדינות\",\"איטליה\",\"Colosseum Rome .jpg\",0,\"Michael LoCascio\",\"by-sa/3.0\"],[\"מדינות\",\"הודו\",\"Taj Mahal 01.JPG\",0,\"Prakrit25\",\"by-sa/3.0\"],[\"מדינות\",\"אוסטרליה\",\"SydneyOperaHouse.jpg\",0,\"Bjarte Sorensen\",\"by-sa/3.0\"]]")
CITY=json.loads("{\"א\":[[\"איטליה\",\"אוסטריה\",\"אוסטרליה\",\"ארגנטינה\",\"אירלנד\",\"איסלנד\",\"אוקראינה\"],[\"אשדוד\",\"אשקלון\",\"אילת\",\"אור עקיבא\",\"אתונה\"],[\"אריה\",\"ארנב\",\"אוגר\",\"אייל\"],[\"אורן\",\"אלון\",\"אקליפטוס\",\"אבטיח\"],[\"ארון\",\"אבן\",\"אגרטל\",\"אופניים\"],[\"אורי\",\"אדם\",\"איתי\",\"אלון\"],[\"אור\",\"איילת\",\"אפרת\",\"אנה\"],[\"אופה\",\"אדריכל\",\"אחות\",\"אמן\"]],\"ב\":[[\"ברזיל\",\"בלגיה\",\"בולגריה\",\"בחריין\"],[\"בת ים\",\"באר שבע\",\"ברלין\",\"בוסטון\"],[\"ברווז\",\"בונה\",\"בואש\"],[\"בננה\",\"ברוש\",\"בצל\"],[\"בקבוק\",\"בית\",\"בגד\"],[\"בן\",\"ברק\",\"בועז\"],[\"בת אל\",\"בר\",\"בלה\"],[\"בנאי\",\"בלש\",\"בנקאי\"]],\"ג\":[[\"גרמניה\",\"גאורגיה\",\"גאנה\",\"גואטמלה\"],[\"גבעתיים\",\"גדרה\",\"גלזגו\"],[\"גמל\",\"גירית\",\"ג׳ירפה\"],[\"גפן\",\"גזר\",\"גרניום\"],[\"גיטרה\",\"גלגל\",\"גביע\"],[\"גיא\",\"גל\",\"גיל\"],[\"גל\",\"גילי\",\"גאיה\"],[\"גנן\",\"גרפיקאי\",\"גאולוג\"]],\"ד\":[[\"דנמרק\",\"דומיניקה\"],[\"דימונה\",\"דבלין\",\"דובאי\"],[\"דוב\",\"דולפין\",\"דג\"],[\"דקל\",\"דובדבן\",\"דליה\"],[\"דלת\",\"דגל\",\"דלי\"],[\"דוד\",\"דן\",\"דניאל\"],[\"דנה\",\"דפנה\",\"דניאלה\"],[\"דייג\",\"דייל\",\"דוגמן\"]],\"מ\":[[\"מצרים\",\"מרוקו\",\"מקסיקו\",\"מלטה\"],[\"מודיעין\",\"מדריד\",\"מילאנו\"],[\"ממותה\",\"מדוזה\",\"מכרסם\"],[\"מנגו\",\"מלון\",\"מנטה\"],[\"מיטה\",\"מזלג\",\"מחשב\"],[\"משה\",\"מאור\",\"מיכאל\"],[\"מיכל\",\"מיה\",\"מאיה\"],[\"מורה\",\"מהנדס\",\"מנהל\"]],\"ש\":[[\"שוודיה\",\"שוויץ\",\"שווייץ\"],[\"שדרות\",\"שיקגו\",\"שכם\"],[\"שועל\",\"שבלול\",\"שימפנזה\"],[\"שקד\",\"שושנה\",\"שיבולת שועל\"],[\"שולחן\",\"שעון\",\"שטיח\"],[\"שי\",\"שחר\",\"שלומי\"],[\"שירה\",\"שני\",\"שרון\"],[\"שוטר\",\"שחקן\",\"שף\"]],\"ק\":[[\"קנדה\",\"קניה\",\"קובה\",\"קפריסין\"],[\"קריית גת\",\"קהיר\",\"קופנהגן\"],[\"קוף\",\"קרנף\",\"קיפוד\"],[\"קקטוס\",\"קיווי\",\"קנה\"],[\"כיסא\",\"קערה\",\"קלמר\",\"קופסה\"],[\"קובי\",\"קאי\"],[\"קורל\",\"קרן\"],[\"קצב\",\"קופאי\",\"קונדיטור\"]],\"ס\":[[\"ספרד\",\"סין\",\"סינגפור\",\"סרביה\"],[\"סיאול\",\"סכנין\",\"סידני\"],[\"סוס\",\"סנאי\",\"סרטן\"],[\"סביון\",\"סלק\",\"סחלב\"],[\"ספר\",\"ספה\",\"סיר\"],[\"סער\",\"סהר\",\"סמי\"],[\"סיון\",\"ספיר\",\"סופי\"],[\"ספר\",\"סופר\",\"סנדלר\"]]}")

import random, re, unicodedata
FIELDS=['ארץ','עיר','חי','צומח','דומם','מקצוע']
GAMES=['מתמטיקה','ידע כללי','דגלים','אותיות הפוכות','מפורסמים','נכון או לא נכון','ארץ עיר','מילה מקשרת','לינגו']
TEXT_GAMES={'אותיות הפוכות','מפורסמים','מילה מקשרת'}
def norm(s):
 return ''.join(c for c in unicodedata.normalize('NFKD',str(s)).casefold() if c.isalnum()).translate(str.maketrans('ךםןףץ','כמנפצ'))
def choices(cat,q,ans,wrong,rng):
 opts=[ans]+list(wrong);rng.shuffle(opts);return [cat,q,opts,opts.index(ans)]
TRIVIA=[
('מהו היסוד הכימי שסמלו Au?','זהב','כסף','נחושת','אלומיניום'),
('איזו מדינה העניקה לארה״ב את פסל החירות?','צרפת','בריטניה','איטליה','ספרד'),
('באיזה איבר בגוף מיוצר אינסולין?','לבלב','כבד','כליה','טחול'),
('איזה אוקיינוס הוא הגדול בעולם?','השקט','האטלנטי','ההודי','הארקטי'),
('מי כתב את הנסיך הקטן?','אנטואן דה סנט־אכזופרי','ז׳ול ורן','ויקטור הוגו','מארק טוויין'),
('באיזו שנה נחת האדם הראשון על הירח?','1969','1965','1972','1959'),
('מהי יחידת המידה להתנגדות חשמלית?','אוהם','ואט','וולט','אמפר'),
('איזו שפה מדברים בעיקר בברזיל?','פורטוגזית','ספרדית','צרפתית','איטלקית'),
('באיזו מדינה נמצאת העיר פטרה?','ירדן','מצרים','יוון','טורקיה'),
('איזה גז מהווה את רוב האטמוספרה של כדור הארץ?','חנקן','חמצן','מימן','פחמן דו־חמצני'),
('מי חיבר את ארבע העונות?','ויוואלדי','מוצרט','באך','בטהובן'),
('איזה חומר נמצא במרכז כדור הארץ בכמות גדולה במיוחד?','ברזל','סידן','פחמן','הליום'),
('מהו המטבע של דרום קוריאה?','וון','ין','יואן','באט'),
('איזה ים מפריד בין אירופה לאפריקה?','הים התיכון','הים הבלטי','הים הכספי','הים השחור'),
('מהו העצם הארוכה ביותר בגוף האדם?','עצם הירך','עצם הזרוע','עצם השוק','עמוד השדרה'),
('איזה כוכב לכת משלים הקפה סביב השמש בזמן הקצר ביותר?','כוכב חמה','נוגה','מאדים','צדק'),
('איזה מכשיר מודד לחץ אטמוספרי?','ברומטר','מד חום','מד לחות','סייסמוגרף'),
('מי כתבה את הספר גאווה ודעה קדומה?','ג׳יין אוסטן','שרלוט ברונטה','וירג׳יניה וולף','אגתה כריסטי'),
('מהו ההר הגבוה ביותר באפריקה?','קילימנג׳רו','קניה','אטלס','אלגון'),
('מהי בירת אוסטרליה?','קנברה','סידני','מלבורן','פרת׳'),
('מהו החלק בתא שבו נמצא רוב ה-DNA בתאי אדם?','גרעין','קרום התא','ריבוזום','גולג׳י'),
('באיזו מדינה הומצא הנייר לפי המקובל בהיסטוריה?','סין','יפן','הודו','יוון'),
('מה מסמל המספר האטומי של יסוד?','מספר הפרוטונים','מספר הנייטרונים','מספר המולקולות','מספר האיזוטופים'),
('מי כתב את המחזה המלט?','שייקספיר','דיקנס','מולייר','טולסטוי'),
('איזה בעל חיים הוא יונק מטיל ביצים?','ברווזן','פינגווין','תנין','דולפין'),
('מהו החומר הקשה ביותר בסולם מוס?','יהלום','קוורץ','טופז','קורונדום'),
('באיזה ענף ספורט משתמשים במונח איפון?','ג׳ודו','טניס','כדוריד','סיף'),
('באיזו מדינה נמצא מאצ׳ו פיצ׳ו?','פרו','צ׳ילה','מקסיקו','קולומביה'),
('מי פיתח את תורת היחסות הכללית?','אלברט איינשטיין','אייזק ניוטון','נילס בוהר','גלילאו גליליי'),
('מהי העיר שבה נמצא מוזיאון הלובר?','פריז','רומא','מדריד','לונדון'),
('איזה ויטמין נוצר בעור בחשיפה לקרינת UVB?','D','C','B12','K'),
('מהו האיבר הגדול ביותר בגוף האדם?','עור','כבד','לב','ריאות')]
FACTS=[
('לתמנון יש שלושה לבבות',True),('השמש היא כוכב לכת',False),('צליל אינו יכול להתפשט בריק',True),('כל העטלפים עיוורים',False),('דבש מיוצר על ידי דבורים',True),('ונוס הוא כוכב הלכת הקרוב ביותר לשמש',False),('גוף האדם הבוגר מכיל בדרך כלל 206 עצמות',True),('בירת קנדה היא טורונטו',False),('אור נע מהר יותר מקול באוויר',True),('פינגווינים חיים בטבע בקוטב הצפוני',False),('בכדור הארץ יש יותר מים משטח יבשה',True),('כל המתכות נמשכות למגנט',False),('עגבנייה היא פרי מבחינה בוטנית',True),('שנת 1900 הייתה שנה מעוברת בלוח הגרגוריאני',False),('לווייתנים הם יונקים',True),('המספר 1 הוא מספר ראשוני',False),('לירח אין אור נראה שהוא מייצר בעצמו',True),('האדם הראשון על הירח היה יורי גגארין',False),('מים טהורים קופאים ב-0 מעלות צלזיוס בלחץ אטמוספרי רגיל',True),('מדגסקר נמצאת באוקיינוס האטלנטי',False),('כל החרקים הבוגרים הם בעלי שש רגליים',True),('הדם בעורקים תמיד עשיר בחמצן',False),('צדק גדול מכדור הארץ',True),('ביפן משתמשים באירו כמטבע הרשמי',False)]
FLAGS=[('🇯🇵','יפן'),('🇨🇦','קנדה'),('🇧🇷','ברזיל'),('🇦🇷','ארגנטינה'),('🇲🇽','מקסיקו'),('🇰🇷','דרום קוריאה'),('🇻🇳','וייטנאם'),('🇹🇭','תאילנד'),('🇵🇭','פיליפינים'),('🇮🇳','הודו'),('🇿🇦','דרום אפריקה'),('🇰🇪','קניה'),('🇲🇦','מרוקו'),('🇪🇬','מצרים'),('🇵🇹','פורטוגל'),('🇪🇸','ספרד'),('🇬🇷','יוון'),('🇨🇿','צ׳כיה'),('🇵🇱','פולין'),('🇳🇴','נורווגיה'),('🇸🇪','שוודיה'),('🇫🇮','פינלנד'),('🇩🇰','דנמרק'),('🇮🇸','איסלנד'),('🇨🇭','שווייץ'),('🇦🇹','אוסטריה'),('🇳🇱','הולנד'),('🇧🇪','בלגיה'),('🇦🇺','אוסטרליה'),('🇳🇿','ניו זילנד'),('🇨🇱','צ׳ילה'),('🇵🇪','פרו')]
WORDS='מחשבון אבטיח רכבת מצלמה משקפיים ספרייה תזמורת שוקולד אוניברסיטה גלידה מיקרופון מדפסת אוטובוס משאית מנורה פסנתר מצפן כדורגל אוזניות חללית מטוס גיטרה מלפפון חביתה מדינה תרמיל מטרייה אופניים כרית שולחן'.split()
LINKS=[
('שחמט · כתר · ארמון','מלך'),('מחשב · פסנתר · דלת','מפתח'),('ים · גיטרה · קול','גל'),('קפה · חלב · שוקולד','חם'),('ספר · עץ · דלת','כריכה'),('אף · פיל · רכבת','חדק'),('עוגה · עוגייה · שוקולד','מתוק'),('כדורגל · כדורסל · טניס','כדור'),('חתונה · שבת · יום הולדת','חגיגה'),('מטוס · ציפור · פרפר','כנף'),('נעל · גיטרה · חבילה','שרוך'),('אצבע · שבתאי · חתונה','טבעת'),('שמש · מנורה · ירח','אור'),('כסף · נהר · דם','זרימה'),('שעון · מצפן · מד מהירות','מחוג'),('תפוח · אדמה · עץ','תפוח'),('חיטה · שיפון · שעורה','דגן'),('קנדה · דגל · סירופ','מייפל'),('סרט · חוט · קשר','קשירה'),('אריה · שן · זהב','כתר')]
# Keep only clear, defensible links.
LINKS=[LINKS[i] for i in [0,1,2,3,6,7,8,9,11,12,13,14,16,17]]
LINGO='אבטיח מצלמה מנורה מדפסת חללית משאית פסנתר חביתה מדינה תרמיל שולחן גיטרה גלידה מצפן מלפפון רכבת כוכב תפוז סוכר כרית'.split()
LINGO=[w for w in LINGO if len(w)==5]+['פרחים','ספרים','חלמון','אבנים','מגדל','עננים','עכבר','כסאות','בקבוק','נמרים','תפוחים','כפפות','מגבות','מזלג','שעונים','מפתחות','חלונות','תמרים','קלפים','חולצה','שרשרת']
LINGO=list(dict.fromkeys(w for w in LINGO if len(w)==5))
ALIASES={'גל גדות':['gal gadot'],'נועה קירל':['noa kirel'],'טיילור סוויפט':['taylor swift'],'ליאו מסי':['lionel messi','מסי'],'ליאור רז':['lior raz'],'מפתח':['מפתחות'],'כדור':['כדורים'],'כנף':['כנפיים'],'טבעת':['טבעות'],'מחוג':['מחוגים'],'דגן':['דגנים'],'חגיגה':['מסיבה','אירוע'],'אור':['תאורה'],'זרימה':['זרם']}
# Expand original six-category bank without removing established entries.
CITY_EXTRA={
'ה':[['הודו','הונגריה','הולנד','האיטי'],['הרצליה','הוד השרון','האג'],['היפופוטם'],['הדס','הרדוף'],['הגה','הדום','הארנק'],['הנדסאי','הנדסאית']],
'ח':[['חוף השנהב'],['חיפה','חדרה','חולון','חצור'],['חתול','חמור','חולד','חסידה'],['חמנייה','חסה','חיטה'],['חלון','חבל','חולצה'],['חשמלאי','חוקר','חקלאי']],
'י':[['ישראל','יוון','יפן','ירדן','יאמן'],['ירושלים','יבנה','יפו','ירוחם'],['יען','ינשוף','יחמור'],['יסמין','יערית','ירק'],['ילקוט','ידית'],['יועץ','ימאי','יהלומן']],
'ל':[['ליטא','לטביה','לבנון','לוב','לאוס'],['לונדון','לוד','ליסבון','ליון'],['לווייתן','לטאה','למה'],['לימון','לוטוס','לבנדר'],['לוח','לבנה','לפטופ'],['לוחם','ליצן','לבורנט']],
'נ':[['נורווגיה','ניגריה','נפאל','ניו זילנד'],['נצרת','נתניה','נהריה','נוף הגליל'],['נמר','נחש','נשר','נמלה'],['נענע','נרקיס','נורית'],['נעל','נר','נייר'],['נגר','נהג','נפח']],
'פ':[['פולין','פורטוגל','פינלנד','פרו','פנמה'],['פריז','פתח תקווה','פראג'],['פיל','פרפר','פרה'],['פלפל','פטל','פטרוזיליה'],['פטיש','פנס','פח'],['פסיכולוג','פרמדיק','פקיד']],
'צ':[['צרפת','צ׳כיה','צ׳ילה','צ׳אד'],['צפת','ציריך','צידון'],['צב','צבי','צבוע','צרצר'],['צבר','ציפורן','צנון'],['צלחת','צעיף','צמיד'],['צלם','צייר','צורף']],
'ת':[['תאילנד','תוניסיה','תימן','תורכיה'],['תל אביב','תבריה','תל מונד'],['תנין','תוכי','תרנגול','תן'],['תמר','תפוח','תירס','תאנה'],['תיק','תנור','תוף'],['תופר','תכנת','תכשיטן']],
'ר':[['רומניה','רוסיה','רואנדה'],['רמת גן','רעננה','רחובות','רומא'],['ראם','רקון','רמש'],['רימון','רקפת','רוזמרין'],['רדיו','ראי','רמקול'],['רופא','רוקח','רתך']],
'כ':[['כווית','כף ורדה'],['כפר סבא','כרמיאל','כפר יונה'],['כלב','כבשה','כריש'],['כרוב','כרובית','כוסברה'],['כיסא','כדור','כוס'],['כבאי','כנר','כוריאוגרף']],
'ט':[['טורקיה','טנזניה','טוגו','טייוואן'],['טבריה','טוקיו','טירה'],['טווס','טיגריס','טלה'],['טבק','טימין','טיון'],['טלפון','טבעת','טוש'],['טבח','טייס','טכנאי']],
'ו':[['ונצואלה','וייטנאם','ונואטו'],['ורשה','וינה','ונציה'],['וומבט','וולבי'],['ורד','ורבנה'],['וילון','וסת'],['וטרינר','ורבליסט']],
'א':[['ארצות הברית','אלבניה','אזרבייג׳ן','אתיופיה','אלג׳יריה'],['אופקים','אריאל','אום אל פחם','אמסטרדם'],['אווז','אנטילופה','ארנבת'],['אפרסק','אגס','אורז'],['אוזניות','אוטובוס','אולר'],['אח','אדריכלית','אופה','אומנית']],
'ב':[['בהוטן','בנגלדש','בוליביה'],['בית שמש','בני ברק','בייג׳ינג'],['ברבור','ברדלס'],['במבוק','ברוקולי'],['בובה','בלון'],['ביולוג','בדרן']],
'מ':[['מונגוליה','מולדובה','מונטנגרו'],['מגדל העמק','מטולה','מוסקבה'],['מכרסם','מורנה','מקוק'],['מרווה','משמש','מישמש'],['מפתח','מגבת','מראה'],['מוכר','מזכיר','מכונאי']],
'ש':[['שווייץ','שוודיה'],['שוהם','שפרעם','שטוקהולם'],['שפן','שחף','שרקן'],['שמיר','שום','שזיף'],['שמיכה','שידה','שקית'],['שומר','שרברב','שיננית']],
'ק':[['קוסטה ריקה','קולומביה','קזחסטן','קטר'],['קריית שמונה','קריית ביאליק','קיסריה'],['קנגורו','קואלה','קוקייה'],['קינמון','קישוא','קמומיל'],['קופסה','קיר','קערה'],['קופירייטר','קצין','קוסם']],
'ס':[['סלובניה','סלובקיה','סנגל','סוריה'],['סופיה','סן פרנסיסקו','סח׳נין'],['סלמנדרה','סרדין'],['סלרי','סיגלית'],['סכין','סולם'],['ספרית','סוהר','סוכן']]
}
for letter,rows in list(CITY.items()):
 CITY[letter]=rows[:5]+[rows[7]]
for letter,rows in CITY_EXTRA.items():
 if letter not in CITY:CITY[letter]=[[] for _ in FIELDS]
 for i,row in enumerate(rows):CITY[letter][i]+=row
CITY.pop('ו',None)
def duration(q):
 return {'ארץ עיר':60,'לינגו':60,'מפורסמים':35,'אותיות הפוכות':30,'מילה מקשרת':30,'מתמטיקה':20}.get(q[0],20)
def lingo_feedback(secret,guess):
 secret=list(norm(secret));guess=list(norm(guess));out=['absent']*5
 for i,c in enumerate(guess):
  if c==secret[i]:out[i]='exact';secret[i]=None
 for i,c in enumerate(guess):
  if out[i]=='absent' and c in secret:out[i]='present';secret[secret.index(c)]=None
 return out
def make_game(level,game):
 rng=random.SystemRandom()
 trivia=[choices('ידע כללי',q,a,w,rng) for q,a,*w in TRIVIA]
 truefalse=[['נכון או לא נכון',q,['נכון','לא נכון'],0 if a else 1] for q,a in FACTS]
 flags=[choices('דגלים',f+'  לאיזו מדינה שייך הדגל?',a,rng.sample([x[1] for x in FLAGS if x[1]!=a],3),rng) for f,a in FLAGS]
 scrambled=[]
 for w in WORDS:
  letters=list(w);rng.shuffle(letters)
  if letters==list(w):letters=letters[1:]+letters[:1]
  scrambled.append(['אותיות הפוכות','סדרו את האותיות: '+ ' · '.join(letters),[],w])
 # Existing licensed photo metadata. Reuse each distinct celebrity, not country photos.
 photos=[]
 for cat,answer,name,width,author,license in PHOTO_BANK:
  if cat!='מפורסמים':continue
  name=name.replace(' ','_');h=hashlib.md5(name.encode()).hexdigest();path=h[0]+'/'+h[:2]+'/'+quote(name,safe='');original='https://upload.wikimedia.org/wikipedia/commons/'+path
  thumb='https://upload.wikimedia.org/wikipedia/commons/thumb/'+path+'/'+str(width)+'px-'+quote(name,safe='') if width else original
  credit={'url':'https://commons.wikimedia.org/wiki/File:'+quote(name,safe=''),'author':author,'license':'https://creativecommons.org/licenses/'+license+'/','title':name.replace('_',' ')}
  photos.append([cat,'מי מסתתר בתמונה?',[],answer,{'src':thumb,'fallback':original,'blur':False,'tiles':True,'credit':credit}])
 math=[]
 difficulty={'קל':1,'בינוני':2,'קשה':3,'מאוד קשה':4}.get(level,1)
 for i in range(48):
  x=rng.randint(3,10*difficulty+5);y=rng.randint(2,8*difficulty+3)
  kind=i%4
  if kind==0:q=f'{x} × {y} = ?';a=x*y
  elif kind==1:q=f'{x*y} ÷ {y} = ?';a=x
  elif kind==2:q=f'{x} + {y} × 2 = ?';a=x+y*2
  else:
   p=rng.choice([10,20,25,50]);n=x*20;q=f'כמה הם {p}% מתוך {n}?';a=n*p//100
  math.append(choices('מתמטיקה',q,str(a),[str(a+v) for v in rng.sample([-3,-2,-1,1,2,3,5,10],3)],rng))
 city=[['ארץ עיר',l,FIELDS,None] for l in CITY]
 link=[['מילה מקשרת','מה המילה המקשרת?\n'+q,[],a] for q,a in LINKS]
 lingo=[['לינגו','נחשו את המילה בת 5 אותיות',[w[0]],w] for w in LINGO]
 pools=dict(zip(GAMES,[math,trivia,flags,scrambled,photos,truefalse,city,link,lingo]))
 for pool in pools.values():rng.shuffle(pool)
 if game in pools:return pools[game][:8]
 result=[]
 for _ in range(2):
  for g in GAMES:result.append(pools[g].pop())
 return result
def is_correct(q,a):
 if q[0] in TEXT_GAMES or (q[0] in {'ידע כללי','מתמטיקה','דגלים'} and not q[2]):
  return isinstance(a,str) and norm(a) in {norm(v) for v in [q[3]]+ALIASES.get(q[3],[])}
 if q[0]=='לינגו':return bool(a and a[-1].get('correct'))
 return a==q[3]
def city_valid(q,a,i):
 return bool(isinstance(a,list) and i<len(a) and norm(a[i]) and norm(a[i]).startswith(norm(q[1])) and norm(a[i]) in {norm(v) for v in CITY[q[1]][i]})
def duel_questions(level,game):
 questions=make_game(level,game)
 for q in questions:
  if q[0] in {'ידע כללי','מתמטיקה','דגלים'} and q[2]:
   q[3]=q[2][q[3]];q[2]=[]
 return questions
def duel_text(q):
 return q[0] in TEXT_GAMES or (q[0] in {'ידע כללי','מתמטיקה','דגלים'} and not q[2])
def duel_state(r,pid,q):
 if r['mode']!='duel':return None
 slots=[]
 for key,v in sorted(r['players'].items(),key=lambda item:item[1]['team']):
  reveal=key==pid or r['phase']=='review'
  attempts=v.get('attempts',[])
  if q and q[0]=='לינגו':attempts=[{'answer':a['word'],'correct':a['correct']} for a in v.get('answer') or []]
  if q and q[0]=='נכון או לא נכון' and v['done'] and type(v.get('answer')) is int:attempts=[{'answer':q[2][v['answer']],'correct':is_correct(q,v['answer'])}]
  slots.append({'name':v['name'],'team':v['team'],'score':v['score'],'wins':v.get('wins',0),'self':key==pid,'done':v['done'],'ready':v['ready'],'avatar':v['avatar'],'hair':v['hair'],'skin':v['skin'],'lips':v['lips'],'style':v['style'],'count':len(attempts),'attempts':attempts if reveal else [],'result':v.get('result') if r['phase']=='review' else None})
 return {'players':slots,'roundWinner':r.get('roundWinner') if r['phase']=='review' else None}
def score_round(r):
 q=r['questions'][r['i']];players=list(r['players'].values())
 for p in players:
  a=p.get('answer')
  if q[0]=='ארץ עיר':
   cells=[]
   for i in range(6):
    valid=city_valid(q,a,i)
    shared=valid and any(other is not p and city_valid(q,other.get('answer'),i) and norm(other['answer'][i])==norm(a[i]) for other in players)
    cells.append(5 if shared else 10 if valid else 0)
   pts=sum(cells);p['result']={'points':pts,'cells':cells}
  else:
   pts=100 if is_correct(q,a) else 0
   if q[0]=='לינגו' and pts:pts=max(20,120-20*len(a))
   p['result']={'points':pts,'correct':bool(pts)}
  full=all(c>0 for c in p['result']['cells']) if q[0]=='ארץ עיר' else pts>0
  p['streak']=p.get('streak',0)+1 if full else 0
  p['bestStreak']=max(p.get('bestStreak',0),p['streak'])
  p['correctRounds']=p.get('correctRounds',0)+int(full)
  bonus=25 if full and p['streak']%3==0 and r['mode']!='duel' else 0
  p['result'].update(bonus=bonus,streak=p['streak'])
  p['score']+=pts+bonus;p['done']=True
 if r['mode']=='duel':
  r['roundWinner']=None
  eligible=[p for p in players if p['result']['points']>0]
  if eligible:
   # Highest round score wins; equally correct answers are ranked by submission time.
   eligible.sort(key=lambda p:(-p['result']['points'],p.get('submitted') or float('inf')))
   top=eligible[0]
   if len(eligible)==1 or (top['result']['points'],top.get('submitted') or float('inf'))!=(eligible[1]['result']['points'],eligible[1].get('submitted') or float('inf')):
    top['wins']=top.get('wins',0)+1;r['roundWinner']=top['team']
 r['phase']='review';r['end']=time.time()+5
rooms={};lock=threading.Lock()
def advance(r):
 if r['i']<0 or r['i']>=len(r['questions']):return
 if r['phase']=='intro':
  if time.time()>=r['end']:
   r['phase']='play';r['end']=time.time()+duration(r['questions'][r['i']])
  return
 if r['phase']=='play' and (time.time()>=r['end'] or all(p['done'] for p in r['players'].values())):score_round(r)
 elif r['phase']=='review' and time.time()>=r['end']:
  r['i']+=1
  for p in r['players'].values():p.update(answer=None,done=False,result=None,attempts=[],submitted=None)
  if r['i']<len(r['questions']):r['phase']='play';r['end']=time.time()+duration(r['questions'][r['i']])
  else:r['phase']='finish'
def player(d):
 def clamp(k,m):
  try:return max(0,min(m,int(d.get(k,0))))
  except:return 0
 return {'name':str(d.get('name',''))[:24].strip() or 'שחקן','avatar':clamp('avatar',3),'hair':clamp('hair',5),'skin':clamp('skin',4),'lips':clamp('lips',3),'style':clamp('style',5),'team':1 if d.get('team')==1 else 2,'ready':False,'score':0,'answer':None,'done':False,'result':None,'attempts':[],'wins':0,'submitted':None,'streak':0,'bestStreak':0,'correctRounds':0}
class H(BaseHTTPRequestHandler):
 def send(self,obj):
  b=json.dumps(obj,ensure_ascii=False).encode();self.send_response(200);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b)
 def do_GET(self):
  b=open('index.html','rb').read();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Cache-Control','no-cache');self.end_headers();self.wfile.write(b)
 def do_POST(self):
  try:
   d=json.loads(self.rfile.read(int(self.headers['Content-Length'])));a=d['action'];code=d.get('room','');pid=d.get('pid','')
   with lock:
    if a=='create':
     code=secrets.token_hex(3).upper();pid=secrets.token_hex(12);game=d.get('game','מעורב');level=d.get('level','קל');mode=d.get('mode','solo');mode=mode if mode in ('solo','teams','duel') else 'solo';host=player(d)
     if mode=='duel':host['team']=1
     rooms[code]={'questions':duel_questions(level,game) if mode=='duel' else make_game(level,game),'game':game,'mode':mode,'level':level,'i':-1,'phase':'lobby','end':0,'match':1,'host':pid,'players':{pid:host}}
    r=rooms.get(code)
    if not r:return self.send({'error':'החדר לא נמצא'})
    advance(r)
    if a=='join':
     if r['i']!=-1:return self.send({'error':'המשחק כבר התחיל'})
     if r['mode']=='duel' and len(r['players'])>=2:return self.send({'error':'חדר ראש בראש מלא — אפשר לשחק רק שני מתחרים'})
     pid=secrets.token_hex(12);r['players'][pid]=player(d)
     if r['mode']=='duel':r['players'][pid]['team']=2
    p=r['players'].get(pid)
    if not p:return self.send({'error':'יש להצטרף לחדר'})
    if a=='rematch' and pid==r['host'] and r['phase']=='finish':
     r['questions']=duel_questions(r['level'],r['game']) if r['mode']=='duel' else make_game(r['level'],r['game'])
     r.update(i=-1,phase='lobby',end=0,roundWinner=None,match=r.get('match',1)+1)
     for v in r['players'].values():v.update(ready=False,score=0,answer=None,done=False,result=None,attempts=[],wins=0,submitted=None,streak=0,bestStreak=0,correctRounds=0)
    if a=='ready' and r['i']==-1:p['ready']=bool(d.get('ready'))
    if a=='start' and pid==r['host'] and r['i']==-1:
     if r['mode']=='duel' and len(r['players'])!=2:return self.send({'error':'צריך שני שחקנים כדי להתחיל ראש בראש'})
     if not all(v['ready'] for v in r['players'].values()):return self.send({'error':'ממתינים שכל השחקנים יהיו מוכנים'})
     r['i']=0;r['phase']='intro';r['end']=time.time()+3.5
    i=r['i'];total=len(r['questions']);q=r['questions'][i] if 0<=i<total else None
    if a=='answer' and q and r['phase']=='play' and d.get('i')==i and d.get('match',r.get('match',1))==r.get('match',1) and not p['done']:
     v=d.get('answer');cat=q[0]
     if r['mode']=='duel' and duel_text(q):
      if d.get('done') and isinstance(v,str) and v.strip():
       v=v.strip()[:100];correct=is_correct(q,v);p['answer']=v
       p['attempts'].append({'answer':v,'correct':correct})
       p['done']=correct or len(p['attempts'])>=3
     elif cat=='ארץ עיר' and isinstance(v,list):
      p['answer']=[str(x)[:80] for x in v[:6]]
      if d.get('done'):
       p['done']=True
       if len(v)>=6 and all(str(x).strip() for x in v[:6]):r['end']=min(r['end'],time.time()+8)
     elif cat=='לינגו':
      if d.get('done') and isinstance(v,str) and len(v.strip())==5 and re.fullmatch('[א-ת]{5}',v.strip()):
       v=v.strip();history=p['answer'] or [];correct=norm(v)==norm(q[3]);history.append({'word':v,'colors':lingo_feedback(q[3],v),'correct':correct});p['answer']=history;p['done']=correct or len(history)>=6
     elif cat in TEXT_GAMES and isinstance(v,str):
      p['answer']=v[:100]
      if d.get('done'):p['done']=True
     elif type(v) is int and 0<=v<len(q[2]):
      p['answer']=v
      if d.get('done'):p['done']=True
     if p['done'] and p.get('submitted') is None:p['submitted']=time.monotonic()
    advance(r)
    i=r['i'];q=r['questions'][i] if 0<=i<total else None
    review=None
    if q and r['phase']=='review':
     answer=q[3] if duel_text(q) or q[0]=='לינגו' else q[2][q[3]] if q[0]!='ארץ עיר' else None
     review={'answer':answer,**(p.get('result') or {})}
    self.send({'room':code,'pid':pid,'host':pid==r['host'],'practice':False,'game':r['game'],'mode':r['mode'],'level':r['level'],'i':i,'total':total,'phase':r['phase'],'match':r.get('match',1),'stats':{k:p.get(k,0) for k in ['streak','bestStreak','correctRounds']},'duration':duration(q) if q else 0,'left':max(0,r['end']-time.time()),'q':q[:3] if q and r['phase']!='intro' else None,'image':{k:v for k,v in q[4].items() if k!='credit'} if q and len(q)>4 and r['phase']!='intro' else None,'credits':[q[4]['credit'] for q in r['questions'] if len(q)>4] if i>=total else [],'review':review,'duel':duel_state(r,pid,q),'ready':p['ready'],'allReady':all(v['ready'] for v in r['players'].values()) and (r['mode']!='duel' or len(r['players'])==2),'answer':p['answer'],'done':p['done'],'players':sorted([{k:v[k] for k in ['name','avatar','lips','hair','skin','style','team','score','ready','done']} for v in r['players'].values()],key=lambda v:-v['score'])})
  except Exception as e:
   print(repr(e),flush=True);self.send({'error':'שגיאה, נסו שוב'})
if __name__=='__main__':
 ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','10000'))),H).serve_forever()
