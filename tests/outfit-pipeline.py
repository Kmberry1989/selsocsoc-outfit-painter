"""Disposable end-to-end outfit editor smoke test (requires Python Playwright + Chromium)."""
import io, json, struct, tempfile, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from functools import partial
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
    image=Path(tmp)/'panel.png'
    Image.new('RGBA',(100,100),(255,100,70,255)).save(image)
    browser=p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    page=browser.new_page(accept_downloads=True,viewport={'width': 1360,'height': 1000},service_workers='block')
    errors=[]
    page.on('pageerror',lambda error: errors.append(str(error)))
    page.route('https://raw.githubusercontent.com/Kmberry1989/selsocsoc/main/assets/outfit-textures/manifest.json',lambda route:route.fulfill(json={'outfits':[{'id':'already-taken','name':'Existing','path':'assets/outfit-textures/already-taken-v2.png'}]}))
    page.route('https://raw.githubusercontent.com/Kmberry1989/selsocsoc/main/assets/npc/manifest.json',lambda route:route.fulfill(json={'characters':[]}))
    page.goto(base,wait_until='domcontentloaded')
    page.locator('#playerCount').wait_for()
    page.wait_for_function("document.getElementById('playerCount').textContent==='1 outfits'")
    page.locator('.side-card[data-side=front] input').set_input_files(str(image))
    page.locator('.side-card[data-side=front].has-image').wait_for()
    page.locator('#outfitName').fill('New Measured Outfit')
    page.locator('#outfitId').fill('already-taken')
    assert page.locator('#manifestBtn').is_disabled()
    assert 'already exists' in page.locator('#outfitValidation').inner_text()
    page.locator('#outfitId').fill('new-measured-outfit')
    assert page.locator('#manifestBtn').is_enabled()
    page.locator('#outfitUnlock').select_option('winter')
    with page.expect_download() as d:
        page.locator('#manifestBtn').click()
    d.value.save_as(str(Path(tmp)/'entry.json'))
    entry=json.loads((Path(tmp)/'entry.json').read_text())
    assert entry['unlock']=={'type':'festival','season':'winter'}
    assert entry['path']=='assets/outfit-textures/new-measured-outfit-v2.png'
    with page.expect_download() as d:
        page.locator('#textureBtn').click()
    assert d.value.suggested_filename=='new-measured-outfit-v2.png'
    d.value.save_as(str(Path(tmp)/'texture.png'))
    assert Image.open(Path(tmp)/'texture.png').size==(2240,1120)
    page.locator('#outfitUnlock').select_option('')
    with page.expect_download() as d:
        page.locator('#manifestBtn').click()
    d.value.save_as(str(Path(tmp)/'entry.json'))
    assert 'unlock' not in json.loads((Path(tmp)/'entry.json').read_text())
    if page.locator('#compareBtn').is_enabled():
        page.wait_for_function("document.getElementById('angleLabel').textContent.startsWith('3D FRONT')",timeout=15000)
        page.locator('#compareBtn').click()
        page.locator('#eveningFrame').wait_for(state='visible')
        page.wait_for_function("document.getElementById('comparisonAvatar').getContext('2d').getImageData(0,0,720,900).data.some((v,i)=>i%4===3&&v)",timeout=15000)
        assert page.locator('#avatar').evaluate("(a)=>a.toDataURL()") != page.locator('#comparisonAvatar').evaluate("(a)=>a.toDataURL()")
        page.locator('#compareBtn').click()
        assert page.locator('#eveningFrame').is_hidden()
        print('PASS: actual loaded avatar and alternate lighting canvas rendered')
    else:
        print('SKIP: WebGL unavailable; texture/manifest tested using fallback')
    assert not errors, errors
    print('PASS: duplicate detection, valid seasonal/free entries, actual PNG size, matching names, no page exceptions')
    browser.close()
server.shutdown()
