"""The page in WebKit, the engine of Safari (here WebKitGTK, through its own WebDriver). Walks the whole page in steps, takes pictures, and says if anything throws or the page dies.
   apt install webkit2gtk-driver xvfb      SITE=/path/to/site xvfb-run -s "-screen 0 1600x1100x24" python3 webkit.py /scroll2/ out.png 393 659 [steps]"""
import base64,functools,http.server,io,json,os,re,subprocess,sys,threading,time,urllib.request
from PIL import Image
path,out,w,h=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); N=int(sys.argv[5]) if len(sys.argv)>5 else 24; SITE=os.environ['SITE']
HEAD=b'<script>window.__er=[];addEventListener("error",e=>__er.push(String(e.message||e.target&&e.target.src)),true);addEventListener("unhandledrejection",e=>__er.push("promise: "+e.reason))</script>'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):
        f=s.translate_path(s.path); f=os.path.join(f,'index.html') if os.path.isdir(f) else f
        if f.endswith('.html') and os.path.exists(f):
            b=open(f,'rb').read().replace(b'<head>',b'<head>'+HEAD,1); s.send_response(200); s.send_header('Content-Type','text/html; charset=utf-8'); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b); return
        try: super().do_GET()
        except (BrokenPipeError,ConnectionResetError): pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=SITE)); threading.Thread(target=s.serve_forever,daemon=True).start(); BASE=f'http://127.0.0.1:{s.server_address[1]}'
P=4555; d=subprocess.Popen(['WebKitWebDriver',f'--port={P}'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1.5)
def call(m,u,b=None,t=90):
    r=urllib.request.Request(f'http://127.0.0.1:{P}{u}',method=m,data=None if b is None else json.dumps(b).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(r,timeout=t) as q: return json.loads(q.read())['value']
try:
    c=call('POST','/session',{'capabilities':{'alwaysMatch':{'browserName':'MiniBrowser','webkitgtk:browserOptions':{'binary':'/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser','args':['--automation']}}}}); S='/session/'+c['sessionId']; print('WebKit',c['capabilities'].get('browserVersion'))
    js=lambda x,*a:call('POST',S+'/execute/sync',{'script':x,'args':list(a)})
    call('POST',S+'/window/rect',{'width':w,'height':h+90}); call('POST',S+'/url',{'url':BASE+path}); time.sleep(3)
    iw,ih=js('return [innerWidth,innerHeight]'); call('POST',S+'/window/rect',{'width':w+(w-iw),'height':h+90+(h-ih)}); time.sleep(2); iw,ih=js('return [innerWidth,innerHeight]'); H=js('return document.documentElement.scrollHeight'); print('screen',iw,ih,'page',H,f'{H/ih:.1f} screens'); ims=[]; slow=0
    for i in range(N):
        y=round((H-ih)*i/(N-1)); a=js('return scrollY'); t=time.time()
        for k in range(1,9): js('scrollTo({top:arguments[0],behavior:"instant"})',a+(y-a)*k/8); time.sleep(.03)
        js('return document.body.offsetHeight'); slow=max(slow,time.time()-t); time.sleep(.9); ims.append(Image.open(io.BytesIO(base64.b64decode(call('GET',S+'/screenshot')))).convert('RGB'))
    print('errors:',js('return window.__er') or 'none','| wider than the screen:',js('return document.documentElement.scrollWidth-innerWidth'),'| slowest step',round(slow,2),'s'); call('DELETE',S)
    W=400 if iw>ih else 200; K=round(W*ims[0].height/ims[0].width); n=6 if iw>ih else 12; X=Image.new('RGB',((W+6)*n-6,(K+6)*((N+n-1)//n)-6),'#f0a')
    for i,m in enumerate(ims): X.paste(m.resize((W,K),Image.LANCZOS),((i%n)*(W+6),(i//n)*(K+6)))
    X.save(out); print(out,X.size)
except Exception as e: print('DIED:',type(e).__name__,str(e)[:300])
finally: d.terminate()
