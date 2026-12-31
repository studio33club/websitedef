"""Banner o-mag (10/01/2027) con la locandina /omag-flyer.jpg.
Lo aggiunge alla rotazione eventi delle 8 home e sotto la foto di apertura delle 4 pagine Resonance.
Da lanciare DOPO build.py ed eventi.py. Si puo rilanciare: sostituisce quello che c'e gia."""
import re,pathlib
RADICE=pathlib.Path(__file__).resolve().parent.parent
URL="https://it.ra.co/events/2620742"
# In home il pulsante porta alla prenotazione, in Resonance alla pagina RA
PRENOTA="https://calendly.com/studio33trastevere/o-mag-issue_1-reveal?month=2027-01"
CTA_HOME={"it":"Prenota il tuo posto","en":"Book your place","es":"Reserva tu plaza","fr":"Réservez votre place","ar":"احجز مكانك","hi":"अपनी सीट बुक करें","ja":"席を予約する","zh":"预订席位"}
FINE="2027-01-11T00:00:00+01:00"
# occhiello, riga, data, luogo e ingresso, bottone
T={
"it":("o—mag e Studio 33 presentano","La nuova voce di o—mag e l’ascolto collettivo di un’opera inedita","Domenica 10 gennaio 2027, ore 18:00","Via della Paglia 33a, Roma · Ingresso gratuito","Vedi l’evento su RA"),
"en":("o—mag and Studio 33 present","The new voice of o—mag and a collective listening of an unreleased work","Sunday 10 January 2027, 6:00 pm","Via della Paglia 33a, Rome · Free entry","See the event on RA"),
"es":("o—mag y Studio 33 presentan","La nueva voz de o—mag y la escucha colectiva de una obra inédita","Domingo 10 de enero de 2027, 18:00 h","Via della Paglia 33a, Roma · Entrada gratuita","Ver el evento en RA"),
"fr":("o—mag et Studio 33 présentent","La nouvelle voix d’o—mag et l’écoute collective d’une œuvre inédite","Dimanche 10 janvier 2027, 18h00","Via della Paglia 33a, Rome · Entrée gratuite","Voir l’événement sur RA"),
"ar":("<bdi>o—mag</bdi> و <bdi>Studio 33</bdi> يقدّمان","الصوت الجديد لمجلة <bdi>o—mag</bdi> واستماع جماعي إلى عمل غير منشور","الأحد 10 يناير 2027، الساعة 18:00","<bdi>Via della Paglia 33a</bdi>، روما · الدخول مجاني","شاهد الفعالية على <bdi>RA</bdi>"),
"hi":("o—mag और Studio 33 प्रस्तुत करते हैं","o—mag की नई आवाज़ और एक अप्रकाशित रचना का सामूहिक श्रवण","रविवार 10 जनवरी 2027, शाम 6:00 बजे","Via della Paglia 33a, रोम · निःशुल्क प्रवेश","RA पर इवेंट देखें"),
"ja":("o—mag と Studio 33 が贈る","o—mag の新たな声の発表と、未発表作品を皆で聴くひととき","2027年1月10日（日）18:00","Via della Paglia 33a、ローマ · 入場無料","RA でイベントを見る"),
"zh":("o—mag 与 Studio 33 联合呈现","揭晓 o—mag 的新声音，并共同聆听一部未发表作品","2027 年 1 月 10 日（星期日）18:00","Via della Paglia 33a，罗马 · 免费入场","在 RA 上查看活动"),
}
TITOLO="From the Real to the Downright Unreal"
# sottotitolo solo per Resonance
SOTTO={"it":"Ascolto collettivo di un’opera inedita","en":"Collective listening of an unreleased work","es":"Escucha colectiva de una obra inédita","fr":"Écoute collective d’une œuvre inédite"}
def testo(l,url,sotto=None,cta=None):
    k,a,d,p,c=T[l]
    a=sotto or a; c=cta or c
    return f"""<div class="tx">
      <span class="k">{k}</span>
      <h2><span dir="ltr" lang="en">{TITOLO}</span></h2>
      <span class="a">{a}</span>
      <span class="d">{d}</span>
      <span class="p">{p}</span>
      <a class="cta" href="{url}" target="_blank" rel="noopener">{c}</a>
    </div>"""
img=lambda url:f'<a class="im" href="{url}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true"><img src="/omag-flyer.jpg" width="1080" height="1350" alt="" loading="lazy" decoding="async"></a>'
H2='color:#fff;font-family:"Helvetica Neue",Helvetica,Arial,sans-serif;line-height:1.02;font-weight:700;letter-spacing:-.03em!important'
CSS_HOME=f"""<style>
.s33-eventi .om{{background:#5d418b;color:#fff}}
.s33-eventi .om .im img{{height:100%;object-fit:contain}}
.s33-eventi .om .k{{text-transform:none;font-size:15px}}
.s33-eventi .om h2{{{H2};font-size:clamp(30px,3.4vw,46px)}}
</style>"""
CSS_RES=f"""<style>
.omag{{background:#5d418b;color:#fff;display:flex;flex-wrap:wrap;justify-content:center;align-items:center}}
.omag .im{{flex:0 1 440px;min-width:min(100%,320px);display:block}}
.omag .im img{{display:block;width:100%;height:auto}}
.omag .tx{{flex:1 1 360px;max-width:640px;box-sizing:border-box;padding:clamp(1.5rem,4vw,3.5rem);display:flex;flex-direction:column;align-items:flex-start;gap:.8rem}}
.omag .k{{font-size:15px;font-weight:700}}
.omag h2{{margin:0;{H2};font-size:clamp(32px,4.4vw,60px)}}
.omag .a{{font-size:clamp(17px,1.7vw,21px);line-height:1.3;font-weight:700}}
.omag .d{{font-size:17px;font-weight:700}}
.omag .p{{font-size:15px}}
.omag .cta{{margin-top:.6rem;background:#fff;color:#000;padding:.9rem 1.5rem;font-family:"Helvetica Neue",Helvetica,Arial,sans-serif;font-size:14px;font-weight:700;text-transform:uppercase}}
.omag .cta:focus-visible{{outline:2px solid #fff;outline-offset:3px}}
</style>"""
A,Z="<!-- omag -->","<!-- /omag -->"
def pulisci(s):
    s=re.sub(r'<!-- EVENTO-RA:inizio -->.*?<!-- EVENTO-RA:fine -->\n','',s,flags=re.S)
    return re.sub(re.escape(A)+'.*?'+re.escape(Z)+'\n','',s,flags=re.S)
def metti(f,ancora,pezzo,prima):
    s=pulisci(f.read_bytes().decode())
    m=re.findall(ancora,s)
    assert len(m)==1,(f,len(m))
    f.write_bytes(s.replace(m[0],pezzo+m[0] if prima else m[0]+pezzo).encode())
    print("ok",f.relative_to(RADICE))
for l in T:
    d=RADICE if l=="it" else RADICE/l
    slide=f"""{A}{CSS_HOME}
<div class="ev om" role="group" aria-label="o—mag" data-end="{FINE}">
    {img(PRENOTA)}
    {testo(l,PRENOTA,cta=CTA_HOME[l])}
  </div>{Z}
"""
    metti(d/"index.html",r'<div class="evn"><button type="button" class="ps"',slide,True)
    if l in("it","en","es","fr"):
        sez=f"""{A}{CSS_RES}
<section class="omag" id="evento-omag" aria-label="{TITOLO}">
    {img(URL)}
    {testo(l,URL,SOTTO[l])}
</section>
<script>if(Date.now()>=Date.parse('{FINE}'))document.getElementById('evento-omag').remove()</script>{Z}
"""
        metti(d/"resonance/index.html",r'<div class="hero-bg"[^>]*></div>\r?\n',sez,False)
