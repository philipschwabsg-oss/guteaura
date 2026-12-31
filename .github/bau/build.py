"""Baut guteaura.ch aus meldungen.json und szenen/. Aufruf: python3 build.py  ->  Ordner fertig/
Neue Meldung: Eintrag in meldungen.json, Text in szenen/<id>.html, Bild in szenen/bilder.py, dann bauen."""
import json,re,html,shutil,pathlib,datetime as D
W=pathlib.Path(__file__).parent;R=W.parent.parent;Z=W/'fertig'
d=json.loads((W/'meldungen.json').read_text());S=d['seite'];U=S['url'];M=sorted(d['meldungen'],key=lambda m:m['zeit'],reverse=True)
if Z.exists():shutil.rmtree(Z)
Z.mkdir();(Z/'meldungen').mkdir()
for o in('fonts','bilder','videos'):
    if (R/o).exists():shutil.copytree(R/o,Z/o)
shutil.copy(W/'stil.css',Z);shutil.copy(W/'film.js',Z)
e=lambda s:html.escape(s,quote=True);MON='Januar Februar März April Mai Juni Juli August September Oktober November Dezember'.split()
dat=lambda z:(lambda t:f'{t.day}. {MON[t.month-1]} {t.year}')(D.datetime.fromisoformat(z))
ld=lambda o:'<script type="application/ld+json">'+json.dumps(o,ensure_ascii=False).replace('<','\\u003c')+'</script>'
REG=[('Ostschweiz','aus der Ostschweiz'),('Schweiz','aus der Schweiz'),('International','aus der Welt')]
def reihe(ms):return f'<div class="liste{" eins" if len(ms)==1 else " zwei"}">'+''.join(karte(m,'','h3') for m in ms)+'</div>'
ORG={'@type':'NewsMediaOrganization','@id':U+'/#gute-aura','name':S['name'],'url':U+'/','logo':{'@type':'ImageObject','url':U+'/icon-512.png','width':512,'height':512},'email':'info@guteaura.ch','slogan':'Das Gegengewicht zu den schlechten Nachrichten','founder':{'@type':'Person','name':'Philip Schwab'},'publishingPrinciples':U+'/ueber-uns.html','correctionsPolicy':U+'/impressum.html',**({'sameAs':S['profile']} if S['profile'] else {})}
def kopf(t,b,pfad,p='',bild=None,alt='',art='website',extra='',index=True):
    k=U+'/'+pfad;bild=bild or 'bilder/'+M[0]['slug']+'-teilen.jpg';alt=alt or M[0]['alt'];g=''
    if S['google']:g+=f'<meta name="google-site-verification" content="{e(S["google"])}">\n'
    if S['bing']:g+=f'<meta name="msvalidate.01" content="{e(S["bing"])}">\n'
    seo=f'''<link rel="canonical" href="{k}">
<meta property="og:site_name" content="{S['name']}"><meta property="og:locale" content="de_CH"><meta property="og:type" content="{art}"><meta property="og:title" content="{e(t)}"><meta property="og:description" content="{e(b)}"><meta property="og:url" content="{k}"><meta property="og:image" content="{U}/{bild}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
''' if index else '<meta name="robots" content="noindex">\n'
    return f'''<!DOCTYPE html>
<html lang="de-CH"><head><meta charset="utf-8">
<title>{e(t)}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{e(b)}">
{seo}{g}<link rel="icon" href="{p}icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{p}icon-180.png">
<link rel="alternate" type="application/rss+xml" title="{S['name']}" href="{p}feed.xml">
<link rel="preload" href="{p}fonts/gabarito-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{p}stil.css">
{extra}</head><body>
'''
def nav(p='',akt=''):
    rl=''.join(f'<a href="{p}{n.lower()}.html"{" aria-current=page" if n==akt else ""}>{n}</a>' for n,_ in REG)
    return f'''<nav aria-label="Hauptnavigation"><a class="logo" href="{p}index.html">Gute Aura<small>Das Gegengewicht zu den schlechten Nachrichten</small></a><span class="reg">{rl}</span><a href="{p}archiv.html"{" aria-current=page" if akt=="alle" else ""}>Alle Meldungen</a><a href="{p}videos.html"{" aria-current=page" if akt=="videos" else ""}>Videos</a><a href="{p}ueber-uns.html">So prüfen wir</a></nav>'''
GA=f'<script src="%sstatistik.js" data-id="{e(S["ga4"])}" defer></script>' if S['ga4'] else ''
def fuss(p=''):
    s='<a href="#" id="statwahl">Statistik erlauben oder ablehnen</a>' if S['ga4'] else ''
    return f'''<footer><div class="in" style="padding-block:32px"><p class="logo" style="margin-bottom:8px">Gute Aura</p><p>Gute, geprüfte Nachrichten aus der Schweiz und der Welt.</p><a href="{p}archiv.html">Alle Meldungen</a><a href="{p}videos.html">Videos</a><a href="{p}ueber-uns.html">Über uns</a><a href="{p}feed.xml">RSS-Feed</a><a href="{p}impressum.html">Impressum und Datenschutz</a>{s}</div></footer>
<script>document.querySelectorAll('[data-link]').forEach(b=>b.addEventListener('click',async()=>{{const o=b.textContent;try{{await navigator.clipboard.writeText(b.dataset.link);b.textContent='Kopiert'}}catch{{b.textContent='Kopieren ging nicht'}}setTimeout(()=>b.textContent=o,2000)}}))</script><script src="{p}film.js" defer></script>{GA%p if GA else ''}</body></html>'''
krume=lambda *x:{'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':U+'/'+l} for i,(n,l) in enumerate(x)]}
def teile(m):
    if 'text' in m:
        q=' und '.join(f'<a href="{e(u)}">{e(n)}</a>' for n,u in m['quellen'])
        h='<div>'+''.join(f'<p>{e(a)}</p>' for a in m['text'])+(f'<p class="note">Gut zu wissen: {e(m["gut"])}</p>' if m.get('gut') else '')+f'</div><div><p class="why">Warum das gut ist: {e(m["warum"])}</p><p class="src">Quellen: {q}</p><button></button></div>'
    else:h=(W/'szenen'/(m['id']+'.html')).read_text()
    knopf=f'<button type="button" data-link="{e(m["titel"])}\n{U}/meldungen/{m["slug"]}.html">Text und Link kopieren</button>'
    return re.sub(r'<button.*?</button>',lambda _:knopf,h,flags=re.S)
zeit=lambda m:max(1,round(len(re.sub('<[^>]+>',' ',teile(m)).split())/200))
PLAY='<svg viewBox="0 0 13 14" aria-hidden="true"><path d="M1 1.4v11.2a.7.7 0 0 0 1.1.6l9-5.6a.7.7 0 0 0 0-1.2l-9-5.6A.7.7 0 0 0 1 1.4z"/></svg>'
uhr=lambda s:f'{s//60}:{s%60:02d}'
# "ab" (Datum) hält ein Video bis zu diesem Tag zurück, der nächtliche Bau schaltet es frei
def film(m):
    v=m.get('video');return v if v and v.get('ab','')<=D.date.today().isoformat() and (R/'videos'/(m['slug']+'.mp4')).exists() else None
def spiel(m,p,innen,ziel=True,extra=''):
    v=film(m);return f'''<a class="spiel" data-film href="{p}videos/{m["slug"]}.mp4" data-titel="{e(m["titel"])}" data-stand="{e(m["ort"])}. Stand {e(m["stand"])}"{f' data-meldung="{p}meldungen/{m["slug"]}.html"' if ziel else ''}{extra}><span class="po"><img src="{p}videos/{m["slug"]}.jpg" width="540" height="960" loading="lazy" alt="Standbild aus dem Video: {e(v["titel"])}"><span class="play">{PLAY}<span>{uhr(v["sek"])}</span></span></span>{innen}</a>'''
def regal(ms,art,p='',id=''):return f'<ul class="regal {art}"{f' id="{id}"' if id else ''}>'+''.join(f'<li data-region="{m["region"]}" data-video="1">'+spiel(m,p,f'<h3>{e(m["titel"])}</h3><p class="meta">{e(m["ort"])}<br>{dat(m["zeit"])}</p>')+'</li>' for m in ms)+'</ul>'
def karte(m,p='',h='h2'):
    v=film(m);return f'<a href="{p}meldungen/{m["slug"]}.html" data-region="{m["region"]}"{' data-video="1"' if v else ''}><span class="kbild"><img src="{p}bilder/{m["slug"]}.jpg" width="1600" height="900" loading="lazy" alt="{e(m["alt"])}">{f'<span class="play">{PLAY}<span>Mit Video</span></span>' if v else ''}</span><p class="meta">{e(m["rubrik"])}, {e(m["ort"])}<br><span>Stand {e(m["stand"])}</span></p><{h}>{e(m["titel"])}</{h}><p>{e(m["teaser"])}</p><p class="weiter">{e(m["mehr"])}</p></a>'
# Meldungen, je eine Seite
for m in M:
    pf=f'meldungen/{m["slug"]}.html';h=teile(m);raus=lambda r:(re.search(r,h,re.S) or [''])[0]
    text=''.join(x for x in re.findall(r'<p>.*?</p>',h.split('<div class="big">')[0],re.S));gut=raus(r'<p class="note">.*?</p>');why=raus(r'<p class="why">.*?</p>');src=raus(r'<p class="src">.*?</p>');btn=raus(r'<button.*?</button>')
    zusatz=raus(r'<div class="big">.*?</ol>')
    q=re.findall(r'href="(https?://[^"]+)"',src);worte=len(re.sub('<[^>]+>',' ',text+gut+why).split())
    bilder=[f'{U}/bilder/{m["slug"]}{x}.jpg' for x in('','-4x3','-1x1')]
    J={'@context':'https://schema.org','@graph':[{'@type':'NewsArticle','@id':f'{U}/{pf}#meldung','mainEntityOfPage':f'{U}/{pf}','headline':m['titel'],'description':m['beschreibung'],'image':bilder,'datePublished':m['zeit'],'dateModified':m.get('geaendert',m['zeit']),'inLanguage':'de-CH','articleSection':m['rubrik'],'contentLocation':{'@type':'Place','name':m['ort']},'author':{'@type':'Organization','name':'Redaktion Gute Aura','url':U+'/ueber-uns.html'},'publisher':{'@id':ORG['@id']},'isBasedOn':q,'isAccessibleForFree':True,'wordCount':worte},ORG,krume(('Startseite',''),(m['region'],m['region'].lower()+'.html'),(m['titel'],pf))]}
    v=film(m)
    if v:J['@graph'].append({'@type':'VideoObject','name':m['titel'],'description':m['beschreibung'],'thumbnailUrl':[f'{U}/videos/{m["slug"]}.jpg'],'uploadDate':(v['ab']+'T06:00:00+01:00') if v.get('ab') else m['zeit'],'duration':f'PT{v["sek"]}S','contentUrl':f'{U}/videos/{m["slug"]}.mp4','inLanguage':'de-CH','publisher':{'@id':ORG['@id']}})
    fi='<div class="film" id="video">'+spiel(m,'../',f'<span class="text2"><span class="was">Video zur Meldung</span><span class="dauer">{v["sek"]} Sekunden, mit Untertiteln</span></span><svg class="pfeil" viewBox="0 0 24 24" aria-hidden="true"><path d="m5 9 7 7 7-7"/></svg>',False)+'<div class="klapp"><div></div></div></div>' if v else ''
    ex=f'<meta property="article:published_time" content="{m["zeit"]}"><meta property="article:section" content="{e(m["rubrik"])}">\n'+ld(J)+'\n'
    andere=[x for x in M if x is not m];andere=(sorted(andere,key=lambda x:(x['region']!=m['region'])*2+(x['rubrik']!=m['rubrik'])))[:3]
    (Z/pf).write_text(kopf(m['seo'],m['beschreibung'],pf,'../',f'bilder/{m["slug"]}-teilen.jpg',m['alt'],'article',ex)+f'''<header class="kopf"><div class="in">{nav('../',m['region'])}</div></header>
<main><article class="in band" style="padding-top:0"><p class="crumb"><a href="../index.html">Startseite</a> / <a href="../{m['region'].lower()}.html">{e(m['region'])}</a></p>
<div class="text"><p class="meta" style="margin-top:22px!important">{e(m['rubrik'])}, {e(m['ort'])}. Stand {e(m['stand'])}. Veröffentlicht am <time datetime="{m['zeit']}">{dat(m['zeit'])}</time>. Lesezeit rund {zeit(m)} Minute{'' if zeit(m)==1 else 'n'}</p><h1>{e(m['titel'])}</h1><p class="vor">{e(m['vorspann'])}</p></div>
<div class="buehne{' mit' if v else ''}"><img class="bild" src="../bilder/{m['slug']}.jpg" width="1600" height="900" fetchpriority="high" alt="{e(m['alt'])}">{fi}</div><p class="note" style="margin-bottom:28px">{e(m.get('bildnachweis','Zeichnung: Gute Aura, mit KI erstellt'))}{'. Stimme im Video: KI von <a href="https://elevenlabs.io" rel="nofollow">elevenlabs.io</a>' if v else ''}</p>
<div class="two"><div>{text}{gut}</div><div>{why}{src}{btn}</div></div>{'<div class="text" style="margin-top:40px">'+zusatz+'</div>' if zusatz else ''}</article>
<section class="pink band"><div class="in"><h2>Noch eine gute Nachricht?</h2><div class="liste">{''.join(karte(x,'../','h3') for x in andere)}</div></div></section></main>
'''+fuss('../'))
# Startseite
T='Gute Nachrichten aus der Schweiz und der Welt | Gute Aura';B='Jeden Tag gute Nachrichten, die stimmen: aus der Ostschweiz, der Schweiz und der Welt. Mit echten Quellen, kurz erzählt und ohne Schönfärberei.'
a=M[0];sz=a.get('bild');held=(W/'szenen'/sz).read_text() if sz else f'<img class="art" src="bilder/{a["slug"]}.jpg" width="1600" height="900" fetchpriority="high" alt="{e(a["alt"])}">'
if sz and sz!='held.svg':held=held.replace('<svg ',f'<svg class="art" role="img" aria-label="{e(a["alt"])}" ',1)
hjs='<script>{'+(W/'szenen/held.js').read_text().split("q('#turtles')")[0]+'}</script>' if sz=='held.svg' else ''
VM=[m for m in M if film(m)]
PF='<div class="pfeile"><a class="mehr" href="videos.html" style="margin-right:10px">Alle Videos</a><button type="button" aria-label="Zurück blättern"><svg viewBox="0 0 24 24"><path d="m15 4-8 8 8 8"/></svg></button><button type="button" aria-label="Weiter blättern"><svg viewBox="0 0 24 24"><path d="m9 4 8 8-8 8"/></svg></button></div>'
shelf=f'<section class="nacht band regalz" id="videos"><div class="in"><div class="kopfz"><h2>Gute Nachrichten als Kurzvideo</h2>{PF}</div>{regal(VM[:10],"quer")}</div></section>' if VM else ''
bloecke='';streif=0
for n,wo in REG:
    ms=[m for m in M if m['region']==n and m is not a][:3]
    if ms:
        bloecke+=f'''<section class="band{' hell' if streif%2 else ''}"><div class="in"><div class="kopfz"><h2>Gute Nachrichten {wo}</h2><a class="mehr" href="{n.lower()}.html">Alle {wo}</a></div>{reihe(ms)}</div></section>''';streif+=1
J={'@context':'https://schema.org','@graph':[{'@type':'WebSite','@id':U+'/#seite','url':U+'/','name':S['name'],'alternateName':'guteaura.ch','inLanguage':'de-CH','publisher':{'@id':ORG['@id']}},ORG,{'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i+1,'url':f'{U}/meldungen/{m["slug"]}.html'} for i,m in enumerate(M)]}]}
regeln='''<div class="rules">
<div><h3>Echte Quellen</h3><p>Jede Meldung hat einen Link. Was wir nicht belegen können, bringen wir nicht.</p></div>
<div><h3>Nichts schöner machen</h3><p>Bei Medizin schreiben wir nur «geheilt», wenn die Quelle das auch sagt.</p></div>
<div><h3>Auch das Aber</h3><p>Ist etwas noch offen, steht es unter «Gut zu wissen».</p></div>
<div><h3>Offen über KI</h3><p>Texte, Zeichnungen und Videos entstehen mit KI. Vor dem Veröffentlichen schaut ein Mensch drüber.</p></div></div>'''
(Z/'index.html').write_text(kopf(T,B,'',extra=ld(J)+'\n')+f'''<header class="top" id="start"><div class="in">{nav()}
<div class="intro"><h1>Genug Schlechtes gehört? Hier sind die guten Nachrichten.</h1><p>Aus der Schweiz und der Welt: von Menschen, Tieren und Ideen, die etwas besser machen. Geprüft und in rund einer Minute gelesen.</p></div></div></header>
<main><article class="tag"><div class="in"><p class="meta">Gute Nachricht des Tages, <time datetime="{a['zeit']}">{dat(a['zeit'])}</time></p>
<h2><a href="meldungen/{a['slug']}.html">{e(a['titel'])}</a></h2><p>{e(a['teaser'])}</p><a class="knopf" href="meldungen/{a['slug']}.html">{e(a['mehr'])}</a></div>
{held}</article>
{shelf}
{bloecke}
<section class="green band" id="regeln"><div class="in"><h2>So prüfen wir</h2>{regeln}</div></section></main>
{hjs}
'''+fuss())
# Archiv, Rubriken erst ab drei Meldungen (sonst dünne Seiten)
def liste(pf,t,h1,b,ms,akt='',index=True):(Z/pf).write_text(kopf(t,b,pf,index=index,extra=ld({'@context':'https://schema.org','@graph':[{'@type':'CollectionPage','name':h1,'url':U+'/'+pf,'inLanguage':'de-CH'},krume(('Startseite',''),(h1,pf))]})+'\n')+f'''<header class="kopf"><div class="in">{nav(akt='alle' if pf=='archiv.html' else akt)}<div class="lead" style="padding-bottom:44px"><h1>{e(h1)}</h1><p>{e(b)}</p></div></div></header><main class="in band">{gruppen if pf=='archiv.html' else reihe(ms).replace('<h3','<h2').replace('</h3','</h2')}{'<p style="margin-top:40px">'+' '.join(f'<a href="{x}" style="margin-right:18px">{e(n)}</a>' for x,n in RUB)+'</p>' if pf=='archiv.html' and RUB else ''}</main>'''+fuss())
RUB=[];SEITEN=[];slug=lambda s:re.sub('[^a-z0-9]+','-',s.lower().translate(str.maketrans({'ä':'ae','ö':'oe','ü':'ue'}))).strip('-')
WAHL=lambda ziel,vid:f'<div class="wahl" data-ziel="{ziel}" role="group" aria-label="Nach Region filtern" hidden>'+''.join(f'<button type="button" data-f="{f}" aria-pressed="{"true" if f=="alle" else "false"}">{n}</button>' for f,n in [('alle','Alle')]+[(n,n) for n,_ in REG]+([('video','Mit Video')] if vid else []))+'</div>'
tage=list(dict.fromkeys(m['zeit'][:10] for m in M))
gruppen=WAHL('tage',True)+f'<p class="anzahl" aria-live="polite">{len(M)} Meldungen, neuste zuerst</p><div id="tage">'+''.join(f'<section class="tagblock"><div class="kopfz"><h2><time datetime="{t}">{dat(t)}</time></h2></div>{reihe([m for m in M if m["zeit"][:10]==t]).replace(" eins","")}</section>' for t in tage)+'</div>'
for n,wo in REG:
    ms=[m for m in M if m['region']==n]
    if 1:
        if len(ms)>=3:SEITEN.append((n.lower()+'.html',n,ms))
        liste(n.lower()+'.html',f'Gute Nachrichten {wo} | Gute Aura',f'Gute Nachrichten {wo}',f'Geprüfte gute Nachrichten {wo}, jede mit verlinkten Quellen und Datum.',ms,n,len(ms)>=3)
for feld in('rubrik',):
    for w in dict.fromkeys(m[feld] for m in M):
        ms=[m for m in M if m[feld]==w]
        if len(ms)>=3:RUB.append((slug(w)+'.html','Gute Nachrichten: '+w));SEITEN.append((slug(w)+'.html',w,ms))
for pf,w,ms in SEITEN:
  if w not in dict(REG):liste(pf,f'Gute Nachrichten: {w} | Gute Aura',f'Gute Nachrichten: {w}',f'Geprüfte gute Nachrichten zum Thema {w}, jede mit Quellen.',ms)
liste('archiv.html','Alle guten Nachrichten im Archiv | Gute Aura','Alle guten Nachrichten','Das Archiv von Gute Aura: positive Meldungen aus der Schweiz und der Welt, jede mit verlinkten Quellen.',M)
# Videoseite
(Z/'videos.html').write_text(kopf('Gute Nachrichten als Kurzvideo | Gute Aura','Gute Nachrichten als kurze Videos: aus der Ostschweiz, der Schweiz und der Welt. Mit Quellen, Datum und Untertiteln.','videos.html',extra=ld({'@context':'https://schema.org','@graph':[{'@type':'CollectionPage','name':'Videos','url':U+'/videos.html','inLanguage':'de-CH'},krume(('Startseite',''),('Videos','videos.html'))]})+'\n')+f'''<header class="kopf"><div class="in">{nav(akt='videos')}<div class="lead" style="padding-bottom:44px"><h1>Gute Nachrichten als Video</h1><p>Weniger als eine Minute pro Geschichte, mit Untertiteln. Die Quellen stehen im Bild und in der Meldung.</p></div></div></header><main class="nacht band"><div class="in nw">{WAHL('wand',False)}<p class="anzahl" aria-live="polite">{len(VM)} Videos, neuste zuerst</p>{regal(VM,'wand','','wand').replace('<h3','<h2').replace('</h3','</h2')}<p class="klein" style="margin-top:40px">Bilder und Stimme entstehen mit KI. Stimme: <a href="https://elevenlabs.io" rel="nofollow">elevenlabs.io</a></p></div></main>'''+fuss())
# Über uns
(Z/'ueber-uns.html').write_text(kopf('Über Gute Aura: So prüfen wir gute Nachrichten','Wer hinter Gute Aura steht, wie wir gute Nachrichten auswählen und prüfen und wie wir mit künstlicher Intelligenz umgehen.','ueber-uns.html',extra=ld({'@context':'https://schema.org','@graph':[{'@type':'AboutPage','url':U+'/ueber-uns.html','mainEntity':{'@id':ORG['@id']}},ORG]})+'\n')+f'''<header class="kopf"><div class="in">{nav()}<div class="lead" style="padding-bottom:44px"><h1>Über Gute Aura</h1><p>Das Gegengewicht zu den schlechten Nachrichten, gemacht in St. Gallen.</p></div></div></header>
<main><section class="in band"><div class="text"><h2>Warum es Gute Aura gibt</h2><p style="margin-top:14px">Krieg, Mord, Hunger: Schlechte Nachrichten erreichen uns den ganzen Tag. Es passiert aber auch viel Gutes, man hört nur weniger davon. Hier bekommt es seinen Platz.</p><h2 style="margin-top:40px">Wer dahinter steht</h2><p style="margin-top:14px">Gute Aura ist ein Projekt von Philip Schwab aus St. Gallen. Er gibt jede Meldung frei, bevor sie erscheint.</p><h2 style="margin-top:40px">Wie wir auswählen</h2><p style="margin-top:14px">Wir suchen Meldungen aus der Ostschweiz, der Schweiz und der Welt, die wirklich jemandem helfen: Menschen, Tieren oder der Natur. Wir prüfen jede Meldung an zwei Quellen und verlinken sie.</p><h2 style="margin-top:40px">So prüfen wir</h2></div>{regeln}<div class="text" style="margin-top:44px"><h2>Fehler gefunden?</h2><p style="margin-top:14px">Schreib uns an <a href="mailto:info@guteaura.ch">info@guteaura.ch</a>. Wir korrigieren sie.</p></div></section></main>'''+fuss())
# Impressum
if S['ga4']:ds='''<p>Wir möchten wissen, welche Meldungen gelesen werden. Dafür benutzen wir Google Analytics, aber nur, wenn du zustimmst. Ohne dein Ja wird nichts von Google geladen und es werden keine Statistik-Cookies gesetzt.</p>
<p>Sagst du Ja, verarbeitet Google unter anderem Angaben zu Gerät, ungefährem Standort und besuchten Seiten. Die Daten können in die USA und andere Länder gelangen. Anbieterin ist die Google Ireland Limited. Mehr dazu in der <a href="https://policies.google.com/privacy?hl=de">Datenschutzerklärung von Google</a>. Deine Wahl kannst du jederzeit unten auf jeder Seite ändern.</p>'''
else:ds='<p>Diese Seite setzt selber keine Cookies und benutzt keine Statistikprogramme.</p>'
(Z/'impressum.html').write_text(kopf('Impressum und Datenschutz | Gute Aura','Impressum, Kontakt und Datenschutz von Gute Aura, St. Gallen.','impressum.html')+f'''<header class="kopf"><div class="in">{nav()}</div></header><main class="in band"><div class="text"><h1>Impressum und Datenschutz</h1>
<h2>Verantwortlich</h2><p>Philip Schwab<br>St. Gallen, Schweiz<br><a href="mailto:info@guteaura.ch">info@guteaura.ch</a></p>
<h2>Inhalte</h2><p>Texte, Zeichnungen und Videos entstehen mit Hilfe von KI. Die Stimme in den Videos ist künstlich und kommt von <a href="https://elevenlabs.io" rel="nofollow">elevenlabs.io</a>. Vor dem Veröffentlichen gibt sie ein Mensch frei. Fehler entdeckt? Bitte melden, wir korrigieren sie.</p>
<h2>Datenschutz</h2>{ds}<p>Schriften und Videos liegen direkt auf der Seite. Beim Abspielen geht nichts an YouTube oder andere Plattformen.</p>
<p>Die Seite läuft bei GitHub Pages. GitHub speichert dabei die IP-Adressen der Besucherinnen und Besucher aus Sicherheitsgründen. Mehr dazu steht in der <a href="https://docs.github.com/site-policy/privacy-policies/github-privacy-statement">Datenschutzerklärung von GitHub</a>.</p></div></main>'''+fuss())
(Z/'404.html').write_text(re.sub(r'(href|src)="(?!https?:|/|#|mailto)',r'\1="/',kopf('Seite nicht gefunden | Gute Aura','Diese Seite gibt es nicht.','404.html',index=False)+f'<header class="kopf"><div class="in">{nav()}</div></header><main class="in band"><h1>Diese Seite gibt es nicht</h1><p style="margin-top:16px">Die gute Nachricht: <a href="index.html">Die Startseite schon</a>.</p></main>'+fuss()))
# Statistik, nur mit Zustimmung
if S['ga4']:(Z/'statistik.js').write_text('''{const id=document.currentScript.dataset.id,K='statistik',lies=()=>{try{return localStorage.getItem(K)}catch{return null}},merk=v=>{try{localStorage.setItem(K,v)}catch{}};
const start=()=>{window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};gtag('consent','default',{analytics_storage:'granted',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});gtag('js',new Date());gtag('config',id,{allow_google_signals:false});const s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+id;document.head.append(s)};
const frag=()=>{document.getElementById('frage')?.remove();const d=document.createElement('div');d.id='frage';d.setAttribute('role','region');d.setAttribute('aria-label','Statistik');d.innerHTML='<p>Dürfen wir mit Google Analytics zählen, welche Meldungen gelesen werden? Dabei werden Cookies gesetzt. Ohne dein Ja passiert nichts.</p><button type="button">Nein</button><button type="button">Ja</button>';const[n,j]=d.querySelectorAll('button');
n.onclick=()=>{const an=lies()==='ja';merk('nein');document.cookie.split('; ').map(c=>c.split('=')[0]).filter(c=>/^_ga/.test(c)).forEach(c=>{for(const o of['','; domain=.'+location.hostname])document.cookie=c+'=; Max-Age=0; path=/'+o});d.remove();if(an)location.reload()};j.onclick=()=>{const an=lies()==='ja';merk('ja');d.remove();if(!an)start()};document.body.append(d)};
document.getElementById('statwahl')?.addEventListener('click',e=>{e.preventDefault();frag()});const w=lies();if(w==='ja')start();else if(w!=='nein')frag()}''')
# Sitemaps, RSS, robots, IndexNow
jetzt=D.datetime.now(D.timezone.utc);x=lambda s:html.escape(s,quote=False);neu=max(m.get('geaendert',m['zeit']) for m in M)
url=lambda p,z,b='':f'<url><loc>{U}/{p}</loc><lastmod>{z}</lastmod>{b}</url>\n'
(Z/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'+url('',neu)+url('archiv.html',neu)+(url('videos.html',neu) if VM else '')+''.join(url(p,neu) for p,_,_ in SEITEN)+''.join(url(p,'2026-12-30') for p in('ueber-uns.html','impressum.html'))+''.join(url(f'meldungen/{m["slug"]}.html',m.get('geaendert',m['zeit']),f'<image:image><image:loc>{U}/bilder/{m["slug"]}.jpg</image:loc></image:image>') for m in M)+'</urlset>\n')
frisch=[m for m in M if jetzt-D.datetime.fromisoformat(m['zeit'])<D.timedelta(days=2)]
(Z/'sitemap-news.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n'+''.join(f'<url><loc>{U}/meldungen/{m["slug"]}.html</loc><news:news><news:publication><news:name>{S["name"]}</news:name><news:language>de</news:language></news:publication><news:publication_date>{m["zeit"]}</news:publication_date><news:title>{x(m["titel"])}</news:title></news:news></url>\n' for m in frisch)+'</urlset>\n')
rfc=lambda z:D.datetime.fromisoformat(z).strftime('%a, %d %b %Y %H:%M:%S %z')
(Z/'feed.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>Gute Aura</title><link>{U}/</link><description>{x(B)}</description><language>de-CH</language><atom:link href="{U}/feed.xml" rel="self" type="application/rss+xml"/><lastBuildDate>{rfc(neu)}</lastBuildDate>\n'+''.join(f'<item><title>{x(m["titel"])}</title><link>{U}/meldungen/{m["slug"]}.html</link><guid>{U}/meldungen/{m["slug"]}.html</guid><pubDate>{rfc(m["zeit"])}</pubDate><category>{x(m["rubrik"])}</category><description>{x(m["vorspann"]+" "+m["beschreibung"])}</description><enclosure url="{U}/bilder/{m["slug"]}-teilen.jpg" length="{(R/"bilder"/(m["slug"]+"-teilen.jpg")).stat().st_size}" type="image/jpeg"/></item>\n' for m in M[:30])+'</channel></rss>\n')
(Z/'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {U}/sitemap.xml\nSitemap: {U}/sitemap-news.xml\n')
(Z/(S['indexnow']+'.txt')).write_text(S['indexnow']);(Z/'CNAME').write_text('guteaura.ch');(Z/'.nojekyll').write_text('')
ic='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><defs><linearGradient id="a" x2="0" y2="1"><stop stop-color="#ff9f93"/><stop offset="1" stop-color="#ffe19a"/></linearGradient></defs><path fill="url(#a)" d="M0 0H512V512H0Z"/><circle cx="256" cy="262" r="164" fill="#fff6d2" opacity=".5"/><circle cx="256" cy="262" r="108" fill="#fff6d2"/><path fill="#1d6b45" d="M0 352Q256 236 512 352V512H0Z"/></svg>'
(Z/'icon.svg').write_text(ic)
for n in('icon-512.png','icon-180.png'):
    shutil.copy(R/n,Z)
print(len(M),'Meldungen gebaut,',len(frisch),'in der News-Sitemap, Rubrikseiten:',[p for p,_,_ in SEITEN],'GA4:',S['ga4'] or 'aus')
# Kontrolle
schlecht=0
for f in sorted(Z.rglob('*.html')):
    h=f.read_text();t=html.unescape(re.search('<title>(.*?)</title>',h)[1]);b=html.unescape(re.search('name="description" content="(.*?)"',h)[1]);fehl=[]
    if h.count('<h1')!=1:fehl.append('h1')
    if len(t)>65:fehl.append(f'Titel {len(t)}')
    if len(b)>158:fehl.append(f'Beschreibung {len(b)}')
    if re.search(r'<img(?![^>]*\balt="[^"]{5,})',h):fehl.append('alt fehlt')
    if '–' in h or '—' in h or 'ß' in h:fehl.append('Strich oder scharfes S')
    for l in re.findall(r'(?:href|src)="(?!https?:|#|mailto)([^"]+)"',h):
        if not ((Z if l[0]=='/' else f.parent)/l.lstrip('/')).resolve().exists() and l!='/':fehl.append('Link '+l)
    for s in re.findall(r'ld\+json">(.*?)</script>',h,re.S):json.loads(s)
    schlecht+=bool(fehl);print('ok ' if not fehl else 'FEHLER',f.relative_to(Z),fehl or '')

if schlecht:raise SystemExit('Kontrolle nicht bestanden')
