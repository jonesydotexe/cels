from pathlib import Path
import json
from playwright.sync_api import sync_playwright
with sync_playwright() as w:
 b=w.chromium.launch(headless=True)
 p=b.new_page(viewport={'width':320,'height':720},has_touch=True,timezone_id='Europe/London')
 p.set_default_timeout(1800)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('request',lambda r:errors.append(r.url) if not r.url.startswith(('file:','blob:')) else None)
 p.clock.set_fixed_time('2027-12-31T12:00:00Z')
 p.goto(Path(__file__).with_name('CELS-003.html').resolve().as_uri())
 def btn(s):return p.get_by_role('button',name=s,exact=True)
 def click(s):btn(s).click()
 def check_width():
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 def check(s):
  assert p.locator('h1').inner_text()==s
  check_width()
 def advance(i):click('Continue' if i<3 else 'See suggestions')
 btn('Larger text').tap()
 check_width()
 btn('Begin check').press('Enter')
 check_width()
 for i,x in enumerate(['Sam','3','Blue','3']):
  btn(x).press('Space');check('Correct independently');advance(i)
 check('Your next steps')
 assert p.locator('#count').inner_text().endswith('0')
 click('Start again');click('Begin check')
 for i,(x,y) in enumerate(zip(['The box','2','Red','7'],['The dog','6','Plum','4'])):
  click(x);check('Needs practice')
  if i==0:click('Add to error book for tomorrow')
  click('Try another example');click('Show hint');click(y);check('Correct with a hint');advance(i)
 p.locator('summary').click()
 check_width()
 with p.expect_download() as d:click('Download notes')
 notes=json.loads(d.value.path().read_text())['notes']
 assert len(notes)==1 and notes[0]['due']=='2028-01-01' and notes[0]['choice']=='The box'
 click('Remove note');assert not btn('Download notes').count()
 click('Start again');click('Begin check')
 for i in range(4):
  click('Show hint');click('Skip' if i%2 else 'I can’t access this')
  check('Skipped' if i%2 else 'Access barrier')
  assert not btn('Add to error book for tomorrow').count()
  advance(i)
 click('Clear session');click('Begin check');click('Show hint');click('Sam')
 check('Correct with a hint');click('Add to error book for tomorrow')
 assert p.evaluate('localStorage.length+sessionStorage.length')==0
 p.reload();assert p.locator('#count').inner_text().endswith('0')
 assert not errors,errors
 print('PASS Chromium keyboard, touch, 320px, outcomes, alternates, privacy, export, rollover, reset')
 b.close()
