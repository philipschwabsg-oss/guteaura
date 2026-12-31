"""Macht aus einem GitHub-Issue von Philip eine Meldung auf guteaura.ch.
Titel des Issues beginnt mit «Meldung:». Bearbeiten korrigiert die Meldung, der Kommentar «zurückziehen» nimmt sie offline."""
import json,os,re,sys,shutil,subprocess,pathlib,io,urllib.request,urllib.parse,datetime as D
from zoneinfo import ZoneInfo
W=pathlib.Path(__file__).parent;R=W.parent.parent;DB=W/'meldungen.json'
class Halt(Exception):pass
slug=lambda s:re.sub('[^a-z0-9]+','-',s.lower().translate(str.maketrans({'ä':'ae','ö':'oe','ü':'ue','ß':'ss','é':'e','è':'e','à':'a','ç':'c'}))).strip('-')[:60].strip('-')
def sauber(t):return re.sub(r'\s*[–—]\s*',lambda m:', ' if ' ' in m[0] else '-',t.replace('ß','ss').replace('\r','')).strip()
def kurz(t,n):return t if len(t)<=n else t[:n-3].rsplit(' ',1)[0].rstrip(',.:;')+'...'
def felder(body):
    f={}
    for name,inhalt in re.findall(r'^###[ \t]+(.+?)[ \t]*\n(.*?)(?=^###[ \t]|\Z)',body.replace('\r','')+'\n',re.S|re.M):
        t=re.sub(r'<!--.*?-->','',inhalt,flags=re.S).strip();f[name.strip().lower()]='' if t in('_No response_','-') else t
    return f
def quelle(t,nr):
    m=re.search(r'https?://[^\s<>"\')]+',t)
    if not m:raise Halt(f'Quelle {nr} hat keinen Link.')
    n=sauber(t.replace(m[0],'')).strip(' |,:()[]\n');return[n or urllib.parse.urlparse(m[0]).hostname.removeprefix('www.'),m[0]]
def foto(t):
    m=re.search(r'https://github\.com/user-attachments/assets/[0-9a-f-]{36}',t) or re.search(r'https://user-images\.githubusercontent\.com/[\w./-]+',t)
    if not m:
        if re.search(r'https?://|!\[',t):raise Halt('Das Bild bitte direkt vom Handy einfügen, kein Link auf eine andere Seite.')
        return None
    from PIL import Image
    try:
        d=urllib.request.urlopen(urllib.request.Request(m[0],headers={'User-Agent':'guteaura'}),timeout=60).read(25_000_001)
        if len(d)>25_000_000:raise Halt('Das Bild ist grösser als 25 MB.')
        im=Image.open(io.BytesIO(d));im.load()
    except Halt:raise
    except Exception:raise Halt('Das Bild konnte nicht gelesen werden. Bitte als JPG oder PNG einfügen.')
    if min(im.size)<600:raise Halt(f'Das Bild ist zu klein ({im.width} x {im.height}). Mindestens 600 Pixel auf jeder Seite.')
    return im
def lies(issue,alt,alle,hol=foto):
    f=felder(issue.get('body') or '');g=lambda k:sauber(f.get(k,''));fehlt=[n for n in('titel','anriss','text','warum das gut ist','quelle 1','quelle 2','ort','stand') if not g(n)]
    if fehlt:raise Halt('Es fehlt noch: '+', '.join(x[0].upper()+x[1:] for x in fehlt)+'.')
    text=[re.sub(r'\s*\n\s*',' ',a).strip() for a in re.split(r'\n\s*\n',g('text')) if a.strip()]
    if sum(len(a.split()) for a in text)<40:raise Halt('Der Text ist sehr kurz. Mindestens 40 Wörter, gut sind 100 und mehr.')
    q=[quelle(f['quelle 1'],1),quelle(f['quelle 2'],2)]
    if q[0][1]==q[1][1]:raise Halt('Beide Quellen sind gleich. Bitte zwei verschiedene.')
    t=g('titel').replace('\n',' ');s=alt['slug'] if alt else slug(g('adresse') or t)
    if not s:raise Halt('Aus dem Titel lässt sich keine Adresse machen.')
    if not alt:
        n,b=2,s
        while any(m['slug']==s for m in alle):s=f'{b}-{n}';n+=1
    reg=g('region') or 'Schweiz';reg=next((r for r in('Ostschweiz','Schweiz','International') if r.lower()==reg.lower()),'Schweiz');rub=g('rubrik') or 'Menschen'
    st=g('stand');mo=re.fullmatch(r'(Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember) (20\d\d)',st)
    if not mo:raise Halt('Stand bitte als Monat und Jahr der Quelle, zum Beispiel «Dezember 2026».')
    im=hol(f.get('bild',''));nach=g('bildnachweis')
    if im is not None and not nach:raise Halt('Zum Foto fehlt der Bildnachweis, zum Beispiel «Foto: Philip Schwab».')
    jetzt=D.datetime.now(ZoneInfo('Europe/Zurich')).isoformat(timespec='seconds')
    m={'id':f'issue-{issue["number"]}','slug':s,'zeit':alt['zeit'] if alt else jetzt,'stand':st,'region':reg,'rubrik':rub,'ort':g('ort'),'titel':t,'seo':kurz(g('google-titel') or t,65),'beschreibung':kurz(g('beschreibung') or g('anriss').replace('\n',' '),155),'vorspann':g('anriss').replace('\n',' '),'teaser':g('anriss').replace('\n',' '),'mehr':g('link-text') or 'Ganze Meldung lesen','text':text,'gut':g('gut zu wissen').replace('\n',' '),'warum':re.sub(r'^warum das gut ist:\s*','',g('warum das gut ist'),flags=re.I).replace('\n',' '),'quellen':q}
    if alt:
        m['geaendert']=jetzt
        if alt.get('video'):m['video']=alt['video']
    art='wasser' if re.search(r'see\b|meer|fluss|wasser|fisch|schiff',(t+' '+rub+' '+m['ort']).lower()) else 'berge' if 'natur' in rub.lower() else 'dorf'
    if im is not None:m['alt']=g('alt-text') or f'Foto zur Meldung: {t}';m['bildnachweis']=nach
    else:m['alt']={'wasser':'Zeichnung: Ein Segelboot auf dem Wasser vor Bergen im Morgenlicht','berge':'Zeichnung: Hügel, Tannen und Berge im Morgenlicht','dorf':'Zeichnung: Häuser und ein Kirchturm vor Bergen im Morgenlicht'}[art]
    return m,im,art
def baue():
    p=subprocess.run([sys.executable,str(W/'build.py')],capture_output=True,text=True);print(p.stdout,p.stderr[-1500:])
    if p.returncode:raise Halt('Die Kontrolle der Seite ist fehlgeschlagen: '+'; '.join(l for l in p.stdout.splitlines() if l.startswith('FEHLER'))[:400])
    shutil.rmtree(R/'meldungen',ignore_errors=True);[f.unlink() for f in R.glob('*.html') if not (W/'fertig'/f.name).exists() and not f.name.startswith('google')];shutil.copytree(W/'fertig',R,dirs_exist_ok=True);shutil.rmtree(W/'fertig')
def main(ev,name,hol=foto):
    d=json.loads(DB.read_text())
    if name not in('issues','issue_comment'):baue();return''
    i=ev['issue'];wer=ev['sender']['login'].lower();chef=ev['repository']['owner']['login'].lower()
    if wer!=chef or i['user']['login'].lower()!=chef or not i['title'].lower().startswith('meldung:'):return''
    L=d['meldungen'];alt=next((m for m in L if m['id']==f'issue-{i["number"]}'),None)
    if name=='issue_comment':
        if not re.match(r'zur(ü|ue)ckziehen\b',ev['comment']['body'].strip().lower()) or not alt:return''
        L.remove(alt)
        for f in(R/'bilder').glob(alt['slug']+'*.jpg'):
            if re.fullmatch(re.escape(alt['slug'])+r'(-4x3|-1x1|-teilen|-klein)?\.jpg',f.name):f.unlink()
        for x in('mp4','jpg'):(R/'videos'/f"{alt['slug']}.{x}").unlink(missing_ok=True)
        DB.write_text(json.dumps(d,ensure_ascii=False,indent=1));baue();return'Die Meldung ist zurückgezogen und in etwa einer Minute nicht mehr auf der Webseite.'
    m,im,art=lies(i,alt,L,hol);import motiv;motiv.speichere(m['slug'],R/'bilder',im,art)
    if alt:L[L.index(alt)]=m
    else:L.append(m)
    DB.write_text(json.dumps(d,ensure_ascii=False,indent=1));baue()
    return f'{"Korrigiert" if alt else "Hochgeladen"}. In etwa einer Minute online: https://guteaura.ch/meldungen/{m["slug"]}.html\n\nKorrigieren: oben den Text bearbeiten und speichern. Wieder löschen: hier «zurückziehen» kommentieren.'
if __name__=='__main__':
    sys.path.insert(0,str(W));ok='ja'
    try:a=main(json.load(open(os.environ['GITHUB_EVENT_PATH'])),os.environ['GITHUB_EVENT_NAME'])
    except Halt as x:a=f'Noch nicht hochgeladen. {x}\n\nBitte oben den Text bearbeiten und speichern, dann versuche ich es automatisch nochmals.';ok='nein'
    pathlib.Path(os.environ.get('ANTWORT','/tmp/antwort.txt')).write_text(a)
    if 'GITHUB_OUTPUT' in os.environ:open(os.environ['GITHUB_OUTPUT'],'a').write(f'ok={ok}\nantwort={"ja" if a else ""}\n')
