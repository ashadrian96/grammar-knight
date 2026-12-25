"""Makes the game icon and the picture for shared links from the real 3D characters.
python3 tools/build_icons.py   (needs playwright, pillow, numpy and Google Chrome)"""
import base64, functools, http.server, io, math, os, sys, threading
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from playwright.sync_api import sync_playwright
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=R)); threading.Thread(target=srv.serve_forever, daemon=True).start()
pic = lambda u: Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'])
    def page(w, h):
        g = b.new_page(viewport={'width': w, 'height': h}); g.set_default_timeout(240000); g.add_init_script("window.requestAnimationFrame=f=>1"); g.goto(f'http://127.0.0.1:{srv.server_port}/index.html?fx=2')
        g.wait_for_function("document.getElementById('load').hidden&&restIn&&REAL.ok.high&&hasBody('princess')", polling=500); return g
    g = page(1024, 1024)
    g.evaluate("""()=>{toMenu();stopShow();clearAll();setCam('scene');dress({char:'leo',hat:'none',cape:'none',trail:'none'});
      for(let i=0;i<40;i++){update(1/30);const u=hero.userData;u.mark=null;u.hold='a_proud';feel(hero,'happy');u.face.blink=1;u.gaze=null;perform(hero,1/30);u.face.look=[0,0];hero.position.set(0,0,0);hero.rotation.set(0,-.28,0);hero.updateMatrixWorld(true)}
      const u=hero.userData;for(let i=0;i<12;i++){feel(hero,'happy');moveFace(u.face,1/30,0)}hero.updateMatrixWorld(true);u.sword.scale.setScalar(.66);
      const S=window.S=new THREE.Scene(),k=new THREE.DirectionalLight('#fff4de',1.7),b=new THREE.DirectionalLight('#9fc4ff',.9);k.position.set(-3,4.5,6);b.position.set(4,3,-4);S.add(hero,new THREE.HemisphereLight('#ffffff','#8fa6dd',.75),k,b);hero.children.forEach(o=>{if(o.geometry===blobGeo)o.visible=false});
      const e=new THREE.Vector3();hero.userData.head.getWorldPosition(e);window.EYE=e.toArray();
      const C=new THREE.PerspectiveCamera(20,1,.1,60);C.position.set(e.x+.1,e.y+.24,5.4);C.lookAt(e.x+.1,e.y+.2,0);
      window.ONLY=c=>{S.background=new THREE.Color(c);renderer.setRenderTarget(null);renderer.setPixelRatio(1);renderer.setSize(1600,1600,false);animeLight();renderer.render(S,C);const r=$('view').toDataURL('image/png');return r}}""")
    K, W = [np.asarray(pic(g.evaluate(f"ONLY('{c}')")), float) for c in ('#000000', '#ffffff')]; g.close()
    g = page(1200, 630)
    share = pic(g.evaluate("""()=>{toMenu();stopShow();clearAll();setCam('scene');dress({char:'leo',hat:'none',cape:'none',trail:'none'});
      for(let i=0;i<45;i++){update(1/30);const put=(a,x,z,r,h,m)=>{const u=a.userData;a.visible=true;u.free=0;u.mark=null;u.hold=h;feel(a,m);if(u.face)u.face.blink=1;perform(a,1/30);a.position.set(x,0,z);a.rotation.set(0,r,0);a.updateMatrixWorld(true)};
        put(hero,.35,1.2,-.12,'a_proud','happy');put(princess,3.35,.7,-.3,'clasp','happy');put(dragon,2.0,-2.4,-.15,'claws','angry');wizard.visible=false}
      renderer.setPixelRatio(1);renderer.setSize(1200,630,false);camera.clearViewOffset();camera.aspect=1200/630;camera.fov=30;camera.position.set(.2,1.95,8.4);camera.lookAt(.2,1.62,0);camera.updateProjectionMatrix();animeLight();paintSky();fxRender(0);return $('view').toDataURL('image/png')}""")); g.close()
    a = np.clip(1 - (W - K).mean(2) / 255, 0, 1); rgb = np.where(a[..., None] > .004, K / np.maximum(a[..., None], .004), 0).clip(0, 255); leo = Image.fromarray(np.dstack([rgb, a * 255]).astype('u1'), 'RGBA')
    # the icon: golden rays of light, and Leo with a dark line round him so that he is clear when the icon is small
    def icon(size, zoom, dx, dy, round_):
        S = 1024; y, x = np.mgrid[0:S, 0:S]; cx, cy = S * .47, S * .46; ang = np.arctan2(y - cy, x - cx); rad = np.hypot(x - cx, y - cy) / S; t = np.clip(rad / .75, 0, 1)[..., None]
        t = t ** .8; base = np.array([255, 236, 140.]) * (1 - t) + np.array([247, 148, 22.]) * t; ray = (np.clip(np.sin(ang * 12) * 6, -1, 1) * .5 + .5)[..., None]; base = base + ray * np.array([14, 30, 34.]) * np.clip(rad * 2.6, 0, 1)[..., None]
        im = Image.fromarray(base.clip(0, 255).astype('u1')).convert('RGBA'); n = int(S * zoom); L = leo.resize((n, n), Image.LANCZOS); lay = Image.new('RGBA', (S, S)); lay.paste(L, (int((S - n) / 2 + dx * S), int((S - n) / 2 + dy * S)))
        al = lay.getchannel('A'); line = al.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(1.5)); sh = al.filter(ImageFilter.GaussianBlur(22)).point(lambda v: v * .45)
        im.paste((10, 28, 90, 255), (0, 14), sh); im.paste((16, 30, 84, 255), (0, 0), line); im.alpha_composite(lay)
        if round_:
            m = Image.new('L', (S * 2, S * 2)); ImageDraw.Draw(m).rounded_rectangle((0, 0, S * 2 - 1, S * 2 - 1), S * .44, fill=255); im.putalpha(m.resize((S, S), Image.LANCZOS))
        return im.resize((size, size), Image.LANCZOS)
    I = os.path.join(R, 'icons'); Z = (1.38, .03, .12)
    leo.save('/tmp/leo_cut.png'); share.save('/tmp/share_raw.png')
    icon(512, *Z, True).save(I + '/icon-512.png'); icon(192, *Z, True).save(I + '/icon-192.png'); icon(180, *Z, False).convert('RGB').save(I + '/apple-touch-icon.png')
    icon(48, 1.72, .085, .19, True).save(I + '/icon-48.png'); icon(512, 1.08, .02, .075, False).convert('RGB').save(I + '/icon-maskable-512.png')
    # the picture for shared links: the scene with the name of the game
    font = base64.b64encode(open(R + '/lib/lilita.woff2', 'rb').read()).decode(); f = io.BytesIO(); share.save(f, 'PNG'); g = b.new_page(viewport={'width': 1200, 'height': 630})
    g.set_content(f"""<style>@font-face{{font-family:L;src:url(data:font/woff2;base64,{font})}}body{{margin:0;width:1200px;height:630px;background:url(data:image/png;base64,{base64.b64encode(f.getvalue()).decode()});font-family:L;position:relative}}h1{{position:absolute;left:46px;top:128px;margin:0;font-size:128px;line-height:.92;font-weight:400;color:#fff;-webkit-text-stroke:14px #17317d;paint-order:stroke fill;text-shadow:0 8px 0 #17317d}}p{{position:absolute;left:46px;top:392px;margin:0;font-size:36px;color:#fff;background:#e33a36;border-radius:14px;padding:12px 20px;transform:rotate(-2deg)}}</style><h1>Grammar<br>Knight</h1><p>Save Princess Aria!</p>"""); g.evaluate("document.fonts.ready"); g.wait_for_timeout(500)
    open(I + '/share.jpg', 'wb').write(g.screenshot(type='jpeg', quality=88)); b.close()
