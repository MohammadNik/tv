#!/usr/bin/env python3
"""Build channels.json snapshot: Iranian/Persian (ir.m3u + nexa + .ir from index.m3u)
+ curated foreign whitelist from index.m3u. Run daily by GitHub Actions later.
Live player also fetches sources directly; this snapshot is the offline fallback."""
import re, json, urllib.request, datetime, os
SRC_IR="https://iptv-org.github.io/iptv/countries/ir.m3u"
SRC_ALL="https://iptv-org.github.io/iptv/index.m3u"
SRC_EPG='https://raw.githubusercontent.com/Samhouston010/persiana-tv-epg/main/final.m3u'
SRC_NEXA="https://raw.githubusercontent.com/itsyebekhe/nexa/main/playlist.m3u"
FOREIGN={ # tvg-id -> (category_fa, name_fa)
'BBCNews.uk@Europe':('خبری','بی‌بی‌سی نیوز'),'CNNInternational.us@Europe':('خبری','سی‌ان‌ان بین‌المللی'),
'EuronewsEnglish.fr@HD':('خبری','یورونیوز انگلیسی'),'DW.de@English':('خبری','دویچه‌وله انگلیسی'),
'France24.fr@English':('خبری','فرانس ۲۴ انگلیسی'),'AlJazeera.qa@English':('خبری','الجزیره انگلیسی'),
'SkyNews.ie@SD':('خبری','اسکای نیوز'),'BloombergTV.us@Asia':('خبری','بلومبرگ'),
'CGTN.cn@SD':('خبری','سی‌جی‌تی‌ان'),'NHKWorldJapan.jp@SD':('خبری','ان‌اچ‌کی ژاپن'),
'TRTWorld.tr@SD':('خبری','تی‌آرتی ورلد'),'i24NEWSEnglishWorld.il@SD':('خبری','آی۲۴ نیوز'),
'ABCNewsLive1.us@SD':('خبری','ای‌بی‌سی نیوز'),'CheddarNews.us@SD':('خبری','چدار نیوز'),
'NewsmaxTV.us@SD':('خبری','نیوزمکس'),'SkyNewsArabia.ae@HD':('خبری','اسکای نیوز عربی'),
'AccuWeatherNOW.us@SD':('خبری','آکیوودر (هواشناسی)'),
'RedBullTV.at@SD':('ورزشی','رد بول تی‌وی'),'FIFAPlus.uk@English':('ورزشی','فیفا پلاس'),
'TennisChannel.us@SD':('ورزشی','کانال تنیس'),'Stadium.us@SD':('ورزشی','استادیوم'),
'Eurosport1.fr@France':('ورزشی','یورواسپورت ۱'),
'SonyMovies.us@SD':('فیلم و سریال','سونی موویز'),'MovieSphere.us@US':('فیلم و سریال','مووی‌اسفیر'),
'GravitasMovies.us@SD':('فیلم و سریال','گراویتاس موویز'),'HallmarkMoviesMore.us@SD':('فیلم و سریال','هالمارک'),
'AMCThrillers.us@SD':('فیلم و سریال','ای‌ام‌سی تریلر'),'FailArmy.us@US':('فیلم و سریال','فیل آرمی (خنده‌دار)'),
'WildEarth.za@SD':('مستند','وایلد ارث (حیات وحش)'),'CuriosityNOW.de@EN':('مستند','کیوریاسیتی'),
'AsharqDiscovery.sa@SD':('مستند','الشرق دیسکاوری'),'AutenticHistory.de@SD':('مستند','آتنتیک هیستوری'),
'TastemadeTravel.us@SD':('مستند','تیست‌مید سفر'),
'PBSKids.us@SD':('کودک','پی‌بی‌اس کودک'),'BabySharkTV.us@SD':('کودک','بیبی شارک'),
'BabyFirst.us@US':('کودک','بیبی‌فرست'),'CartoonNetwork.tr@SD':('کودک','کارتون نتورک'),
'Nickelodeon.fr@SD':('کودک','نیکلودئون'),
'ClubbingTV.us@UK':('موسیقی','کلابینگ تی‌وی'),'QelloConcertsbyStingray.ca@SD':('موسیقی','کنسرت‌های کلو'),
'VevoHipHop.us@SD':('موسیقی','ویوو هیپ‌هاپ'),'Vevo80s.us@SD':('موسیقی','ویوو دهه ۸۰'),
'Vevo90s.us@SD':('موسیقی','ویوو دهه ۹۰'),'DeluxeMusic.de@SD':('موسیقی','دلوکس موزیک'),
'CaliforniaMusicChannel.us@SD':('موسیقی','کالیفرنیا موزیک'),'TraceBrazuca.fr@HD':('موسیقی','تریس برازوکا'),
}
MANUAL=[
 {'id':'PersianaSports','name':'Persiana Sports','name_fa':'پرشیانا اسپورت','logo':'','group':'Sports','url':'https://cola.abntv.live/pspone7f92d31a84c6/index.m3u8','origin':'foreign','cat':'ورزشی','note':'ممکن است پخش نشود؛ تست نهایی بدون VPN روی گوشی در ایران'},
 {'id':'beINSPORTSXTRAenEspanol.us@SD','name':'beIN SPORTS XTRA en Espanol','name_fa':'بی‌این اسپورت اکسترا (اسپانیایی)','logo':'','group':'Sports','url':'https://dc1644a9jazgj.cloudfront.net/beIN_Sports_Xtra_Espanol.m3u8','origin':'foreign','cat':'ورزشی','note':'تست نهایی بدون VPN روی گوشی در ایران'},
 {'id':'beINSPORTSXTRA.us@SD','name':'beIN SPORTS XTRA','name_fa':'بی‌این اسپورت اکسترا','logo':'','group':'Sports','url':'https://bein-xtra-bein.amagi.tv/playlist.m3u8','origin':'foreign','cat':'ورزشی','note':'ممکن است پخش نشود (CORS ندارد)؛ تست نهایی بدون VPN روی گوشی در ایران'},
]

# GEM channels via fatv.live official embed player (frame-ancestors * on /fa/embed/*).
# Watch pages block framing (SAMEORIGIN); embed pages are provided for other websites.
GEM_EMBED=[
 ('gem-bollywood-143urab','GEM Bollywood','جم بالیوود','فیلم و سریال','https://fatv.live/logo/GemBollywood.jpg'),
 ('gem-classic-jhelk4','GEM Classic','جم کلاسیک','فیلم و سریال','https://fatv.live/logo/30b552ae63424f498cfc0c08d74cd060-GEMClassic.jpg'),
 ('gem-comedy-1i1cy4r','GEM Comedy','جم کمدی','فیلم و سریال','https://fatv.live/logo/gemseries.jpg'),
 ('gem-entertainment-1b21v4q','GEM Entertainment','جم سرگرمی','فیلم و سریال','https://fatv.live/logo/GEMGeneral.jpg'),
 ('gem-film-1ka06e2','GEM Film','جم فیلم','فیلم و سریال','https://fatv.live/logo/GEMGeneral.jpg'),
 ('gem-fit-gemhuj','GEM FIT','جم فیت','ورزشی','https://fatv.live/logo/317b9cc64bce48448815f8cd18851923-GEMFit.jpg'),
 ('gem-food-hvxgi0','GEM Food','جم فود','سایر','https://fatv.live/logo/GEMGeneral.jpg'),
 ('gem-food-2-1tgincu','GEM Food 2','جم فود ۲','سایر','https://fatv.live/logo/7ce162632f2045899aa39bd58819a636-gem-food.png'),
 ('gem-junior-ihy6m5','GEM Junior','جم جونیور','کودک','https://fatv.live/logo/GEMJunior.jpg'),
 ('gem-kids-11zrvqp','GEM Kids','جم کودک','کودک','https://fatv.live/logo/2892768890564bbc89e1b94832722abe-GEMKids.jpg'),
 ('gem-life-ijfl3y','GEM Life','جم لایف','سایر','https://fatv.live/logo/def1b08e166d4accad91dd77f17a7347-GEMLife.jpeg'),
 ('gem-nature-2udo9z','GEM Nature','جم طبیعت','مستند','https://fatv.live/logo/GEMGeneral.jpg'),
 ('gem-pixel-187ayp0','GEM Pixel','جم پیکسل','سایر','https://fatv.live/logo/2df4014453074538ad47ce4e75daf4ed-GEMPixel.jpg'),
 ('gem-sports-2-193avx9','GEM Sports 2','جم اسپورت ۲','ورزشی','https://fatv.live/logo/74af625b71e64597a53edef65c81c15f-GEMST.jpg'),
]
# GEM channels fatv does not carry; namakade.com watch pages opened inside the
# site (iframe; page sends no X-Frame-Options/CSP frame-ancestors, checked
# 2027-01-01) with an "open playback" button as fallback. Direct glwiz HLS
# manifests answer without a session but segments return 401 without the
# session namakade issues, so direct playback is not used. babaktv/bios-tv
# pages did not play for Mamad and were replaced by namakade at his request.
GEM_EXTERNAL=[
 ('namakade-gem-tv','GEM TV','جم تی‌وی','فیلم و سریال','https://namakade.com/livetvs/GEM%20TV'),
 ('namakade-gem-series','GEM Series','جم سریز','فیلم و سریال','https://namakade.com/livetvs/Gem%20Series'),
 ('namakade-gem-drama','GEM Drama','جم دراما','فیلم و سریال','https://namakade.com/livetvs/GEM%20Drama'),
 ('namakade-gem-rubix','GEM Rubix','جم روبیکس','فیلم و سریال','https://namakade.com/livetvs/GEM%20Rubix'),
 ('namakade-gem-river','GEM River','جم ریور','فیلم و سریال','https://namakade.com/livetvs/GEM%20River'),
 ('namakade-gem-onyx','GEM Onyx','جم اونیکس','فیلم و سریال','https://namakade.com/livetvs/GEM%20Onyx'),
 ('namakade-gem-documentary','GEM Documentary','جم مستند','مستند','https://namakade.com/livetvs/GEM%20Documentary'),
]
def gem_embed_channels():
    out=[]
    for slug,name,fa,cat,logo in GEM_EMBED:
        url=f'https://fatv.live/fa/embed/{slug}'
        out.append({'id':f'fatv-{slug}','name':name,'name_fa':fa,'logo':logo,'url':url,
          'origin':'iranian','cat':cat,'group':'GEM Group','quality':'','playable':True,
          'note':'پخش از fatv.live داخل همین سایت','embed':True,
          'sources':[{'url':url,'label':'پخش جم','ok':True}]})
    for cid,name,fa,cat,url in GEM_EXTERNAL:
        site=url.split('/')[2]
        out.append({'id':cid,'name':name,'name_fa':fa,'logo':'https://fatv.live/logo/GEMGeneral.jpg','url':url,
          'origin':'iranian','cat':cat,'group':'GEM Group','quality':'','playable':True,
          'note':f'پخش از {site}؛ اگر داخل سایت نیامد دکمه «باز کردن پخش جم» را بزن','embed':True,
          'sources':[{'url':url,'label':'پخش جم','ok':True}]})
    return out

# Permanent exclusions requested by Mamad: never re-add these channels.
EXCLUDED_BASES={'IRIB1','IRIB2','IRIB3','VarzeshTV','IRINN','Nasim','Tamasha','iFilmPersian','TabarestanTV',
'AlWilayah','AssiratTV','ErfanHalghehTV','HabibTV','ICnet2','icnet3','KalemehTV','PayvandTV','RasoulallahTv',
'WiseHumanTv','QuranTV','AlMahdiTV','ICnet1','LabbaykTV','LoveWorldPersia','MarjaeyatTVPersian','NourTV',
'PayameArameshTV','RaheNejatTV','Sat7Pars','Shabakeh7','TBNNejatTV','VelayatTVNetwork','VelayatTV'}
EXCLUDED_NAMES={'IRIB 1','IRIB 2','IRIB 3','Varzesh TV','IRINN','Nasim','Tamasha','iFilm Persian','Tabarestan TV',
'Al Wilayah','Assirat TV','Erfan Halgheh TV','Habib TV','ICnet 2','icnet 3','Kalemeh TV','Payvand TV (Iran)',
'RasoulallahTv','WiseHumanTv','Quran TV','AlMahdiTV.us','ICnet1.ca','LabbaykTV','LoveWorldPersia.ng',
'MarjaeyatTVPersian.iq','NourTV.ae','PayameArameshTV.us','RaheNejatTV.us','Sat7Pars.cy','Shabakeh7.us',
'TBN Nejat TV','VelayatTVNetwork.us','الکوثر'}
def is_excluded(e):
    base=re.split(r'[.@]',e.get('id',''))[0]
    groups={g.strip() for g in re.split(r'[;,]',e.get('group','') or '')}
    return (base in EXCLUDED_BASES or clean_name(e.get('name','')) in EXCLUDED_NAMES
            or 'Religious' in groups or e.get('cat')=='مذهبی')
FA={'IRIB1':'شبکه یک','IRIB2':'شبکه دو','IRIB3':'شبکه سه','IRIB4':'شبکه چهار','IRINN':'خبر','IRINN2':'خبر ۲',
'VarzeshTV':'ورزش','Nasim':'نسیم','Tamasha':'تماشا','NamayeshTV':'نمایش','iFilmPersian':'آی‌فیلم فارسی',
'PooyaTV':'پویا','Omid':'امید','IRIBOmid':'امید','IRIBMostanad':'مستند','OfoghTV':'افق',
'TehranTV':'تهران','AmouzeshTV':'آموزش','SalamatTV':'سلامت','PressTV':'پرس تی‌وی','IranInternational':'ایران اینترنشنال',
'BBCPersian':'بی‌بی‌سی فارسی','VoATVPersian':'صدای آمریکا فارسی','PersianaCinema':'پرشیانا سینما',
'PersianaSeries':'پرشیانا سریال','PersianaFamily':'پرشیانا خانواده','PersianaComedy':'پرشیانا کمدی',
'PersianaFight':'پرشیانا فایت','PersianaDocs':'پرشیانا مستند','PersianaJunior':'پرشیانا کودک',
'PersianaFolk':'پرشیانا فولک','PMC':'پی‌ام‌سی','PMCRoyale':'پی‌ام‌سی رویال','MBCPersia':'ام‌بی‌سی پرشیا',
'TabarestanTV':'طبرستان (مازندران)','GolkhaneTv':'گلخانه','AvaFamily':'آوا خانواده'}
CATMAP={'News':'خبری','Sports':'ورزشی','Movies':'فیلم و سریال','Series':'فیلم و سریال','Entertainment':'فیلم و سریال',
'Comedy':'فیلم و سریال','Family':'فیلم و سریال','Classic':'فیلم و سریال','Documentary':'مستند','Education':'مستند',
'Kids':'کودک','Animation':'کودک','Music':'موسیقی','Culture':'فرهنگی','Business':'خبری','General':'عمومی'}
def fetch(u):
    req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
    return urllib.request.urlopen(req,timeout=60).read().decode('utf-8','ignore')
def parse(text):
    out=[];cur=None
    for line in text.splitlines():
        line=line.strip()
        if line.startswith('#EXTINF'):
            a=dict(re.findall(r'([\w-]+)="([^"]*)"',line))
            cur={'id':a.get('tvg-id',''),'name':line.rsplit(',',1)[-1].strip(),'logo':a.get('tvg-logo',''),
                 'group':a.get('group-title',''),'referrer':a.get('http-referrer',''),'ua':a.get('http-user-agent',''),
                 'quality':a.get('tvg-quality','')}
        elif line and not line.startswith('#') and cur:
            cur['url']=line;out.append(cur);cur=None
    return out
def clean_name(n):
    n=re.sub(r'\s*\((\d{3,4}[pi])\)\s*',' ',n); n=re.sub(r'\s*\[(Not 24/7|Geo-blocked)[^\]]*\]','',n)
    return n.strip()
def quality(n,q=''):
    m=re.search(r'\((\d{3,4}[pi])\)',n); return m.group(1) if m else q
PROV={'AbadanTV','AflakTV','AlborzTV','AtrakTV','BaranTV','BoushehrTV','DenaTV','EshraghNetwork','FarsTV','HamedanTV','HamoonTV','IlamTV','IsfahanTV','JahanbinTV','KermanTV','KhalijeFarsTV','KhavaranTV','KhorasanRazaviTV','KhozestanTV','KishTV','KordestanTV','MahabadTV','QazvinTV','SabalanTV','SabzTV','SahandTV','SarbedaranTV','SemnanTV','TabarestanTV','WestAzerbaijanTV','YazdTV','ZagrosTV','TehranTV','AftabTV','AraTV','NoorTV','RazaviTV','RoyaTV','SepehrTV','VelayatTV','GolkhaneTv'}
def cat_of(group,base=''):
    if base in PROV: return 'استانی'
    for g in re.split(r'[;,]',group or ''):
        if g.strip() in CATMAP: return CATMAP[g.strip()]
    return 'سایر'
def fa_name(e):
    base=re.split(r'[.@]',e['id'])[0]
    return FA.get(base,'')
def main():
    tested={}
    for p in ['/tmp/iranian_tested.json','/tmp/foreign_tested.json','/tmp/nexa_extras_tested.json']:
        if os.path.exists(p):
            for e in json.load(open(p)): tested[e['url']]=e.get('test',{}).get('playable')
    ir=parse(fetch(SRC_IR)); allc=parse(fetch(SRC_ALL)); nexa=parse(fetch(SRC_NEXA))
    by_url={}
    def add(e,origin,cat=None,name_fa=''):
        if not e.get('url') or e['url'] in by_url or is_excluded(e): return
        if e.get('referrer') or e.get('ua'): note='ممکن است پخش نشود (هدر خاص می‌خواهد)'
        elif tested.get(e['url']) is False: note='ممکن است پخش نشود'
        elif not e['url'].startswith('https://'): note='ممکن است پخش نشود (http است)'
        else: note=''
        by_url[e['url']]={'id':e['id'] or e['url'],'name':clean_name(e['name']),'name_fa':name_fa or fa_name(e),
          'logo':e.get('logo',''),'url':e['url'],'origin':origin,'cat':cat or cat_of(e.get('group',''),re.split(r'[.@]',e['id'])[0]),
          'group':e.get('group',''),'quality':quality(e['name'],e.get('quality','')),
          'playable':tested.get(e['url']),'note':note}
    for e in ir: add(e,'iranian')
    for e in allc:
        if '.ir@' in e['id']: add(e,'iranian')
    # nexa Persian extras: dedupe by base id, keep first playable
    seen_base={re.split(r'[.@]',c['id'])[0].lower() for c in by_url.values()}
    for e in sorted(nexa,key=lambda x:0 if tested.get(x['url']) else 1):
        base=re.split(r'[.@]',e['id'])[0].lower()
        if base in seen_base: continue
        seen_base.add(base); add(e,'iranian')
    for e in allc:
        if e['id'] in FOREIGN:
            cat,fa=FOREIGN[e['id']]; add(e,'foreign',cat,fa)
    for m in MANUAL:
        if m['url'] not in by_url:
            m=dict(m); m['playable']=tested.get(m['url']); by_url[m['url']]=m
    chans=list(by_url.values())
    for c in chans: c['sources']=[{'url':c['url'],'label':'منبع ۱'}]
    # merge persiana-tv-epg: alternate sources + new channels (skip radio/provincial telewebion except Tabarestan)
    try:
        epg=parse(fetch(SRC_EPG))
    except Exception:
        epg=[]
    by_base={re.split(r'[.@]',c['id'])[0].lower():c for c in chans}
    for e in epg:
        if is_excluded(e) or 'رادیو' in e.get('group','') or e['name'].startswith('رادیو'): continue
        base=re.split(r'[.@]',e['id'])[0].lower()
        target=by_base.get(base)
        if target and e['url'] not in [x['url'] for x in target['sources']]:
            target['sources'].append({'url':e['url'],'label':f"منبع {len(target['sources'])+1}"}); continue
        if e['url'] in by_url: continue
        add(e,'foreign' if e.get('group')=='شبکه‌های خارجی' else 'iranian')
        c=by_url.get(e['url'])
        if c:
            c['sources']=[{'url':e['url'],'label':'منبع ۱'}]
            if re.search(r'[\u0600-\u06FF]',e['name']): c['name_fa']=e['name']
            chans.append(c)
    # no provincial telewebion channels; permanent exclusions stay out
    chans=[c for c in chans if c['cat']!='استانی' and not is_excluded(c)]
    # full test every source; keep channel if a source plays, or telewebion native-only
    import concurrent.futures, urllib.error, gzip
    from urllib.parse import urljoin
    def _get(url):
        req=urllib.request.Request(url,headers={'Origin':'https://mohammadnik.github.io','User-Agent':'Mozilla/5.0','Accept-Encoding':'identity'})
        with urllib.request.urlopen(req,timeout=15) as r:
            raw=r.read(200000)
            if raw[:2]==b'\x1f\x8b': raw=gzip.decompress(raw)
            return r.status,r.headers.get('Access-Control-Allow-Origin'),raw.decode('utf-8','ignore'),r.geturl()
    def _test(src):
        url=src['url']; src['ok']=False; src['native_only']=False
        if not url.startswith('https://'): return src
        for _ in range(2):
            try:
                st,cors,body,final=_get(url)
                if st!=200 or '#EXTM3U' not in body: break
                if cors not in ('*','https://mohammadnik.github.io'): break
                lines=[l.strip() for l in body.splitlines() if l.strip() and not l.startswith('#')]
                if '#EXT-X-STREAM-INF' in body and lines:
                    st,cors,body,final=_get(urljoin(final,lines[-1]))
                    if st!=200 or '#EXTM3U' not in body: break
                    if cors not in ('*','https://mohammadnik.github.io'):
                        src['native_only']='telewebion' in url; break
                    lines=[l.strip() for l in body.splitlines() if l.strip() and not l.startswith('#')]
                seg=urljoin(final,lines[-1])
                req=urllib.request.Request(seg,headers={'Origin':'https://mohammadnik.github.io','User-Agent':'Mozilla/5.0','Range':'bytes=0-1023'})
                with urllib.request.urlopen(req,timeout=15) as r:
                    data=r.read(2048)
                    if r.status in (200,206) and len(data)>=100 and r.headers.get('Access-Control-Allow-Origin') in ('*','https://mohammadnik.github.io'):
                        src['ok']=True
                    elif 'telewebion' in url: src['native_only']=True
                break
            except urllib.error.HTTPError:
                break
            except Exception:
                continue
        return src
    all_src=[s for c in chans for s in c['sources']]
    with concurrent.futures.ThreadPoolExecutor(6) as ex: list(ex.map(_test,all_src))
    kept=[]
    for c in chans:
        c['sources']=[s for s in c['sources'] if s['ok'] or s.get('native_only')]
        if not c['sources']: continue
        c['sources'].sort(key=lambda s:0 if s['ok'] else 1)
        for i,s in enumerate(c['sources'],1): s['label']=f'منبع {i}'
        c['url']=c['sources'][0]['url']
        c['native_only']=not any(s['ok'] for s in c['sources'])
        c['note']='ممکن است در بعضی مرورگرها پخش نشود' if c['native_only'] else ''
        kept.append(c)
    chans=kept
    prio={'PersianaSports':1}
    chans.sort(key=lambda c:(0 if c['origin']=='iranian' else 1,prio.get(re.split(r'[.@]',c['id'])[0],50),(c['name_fa'] or c['name']).lower()))
    # GEM embed channels are not HLS streams; add after stream testing so they are kept.
    chans=[c for c in chans if not c.get('embed')]
    _gi=next((i for i,c in enumerate(chans) if c['name'].startswith('GanjeHozour')),20)
    chans=chans[:_gi+1]+gem_embed_channels()+chans[_gi+1:]
    for i,c in enumerate(chans,1): c['num']=i
    out={'updated':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sources':[SRC_IR,SRC_ALL,SRC_NEXA,SRC_EPG,'https://fatv.live (GEM embed)','https://namakade.com (GEM watch pages)'],'epg':'https://raw.githubusercontent.com/Samhouston010/persiana-tv-epg/main/final.xml.gz','channels':chans}
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'channels.json'),'w',encoding='utf-8') as f:
        json.dump(out,f,ensure_ascii=False,indent=1)
    # embed the same data into index.html so the single file works alone
    idx=os.path.join(os.path.dirname(os.path.abspath(__file__)),'index.html')
    if os.path.exists(idx):
        html=open(idx,encoding='utf-8').read()
        embedded=json.dumps({'updated':out['updated'],'channels':chans},ensure_ascii=False,separators=(',',':'))
        html2=re.sub(r'const EMBEDDED = .*?;\nconst \$', 'const EMBEDDED = '+embedded.replace('\\','\\\\')+';\nconst $', html, count=1, flags=re.S)
        if html2!=html: open(idx,'w',encoding='utf-8').write(html2)
    print(len(chans),'iranian',sum(c['origin']=='iranian' for c in chans),'foreign',sum(c['origin']=='foreign' for c in chans))
if __name__=='__main__': main()
# v2 notes: multi-source merge + full test implemented in build_channels_v2.py
