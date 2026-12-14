from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,device_scale_factor=1,timezone_id='Asia/Kolkata'); page=c.new_page(); errors=[]; page.on('pageerror',lambda e:errors.append(str(e))); page.on('dialog',lambda d:d.accept())
 html=(ROOT/'app/src/main/assets/index.html').read_text();shim='<script>var __stored=null;Object.defineProperty(window,"localStorage",{value:{getItem:()=>__stored,setItem:(k,v)=>{__stored=v}}});</script>'
 page.set_content(html.replace("<script>\n'use strict';",shim+"<script>\n'use strict';",1)); page.get_by_role('button',name='Use Jeet’s existing routine').click(); assert page.locator('.hero-art').count()==1
 page.screenshot(path='/mnt/data/forge-final-home.png'); page.evaluate("go('calendar');calPick('2026-12-14')"); assert page.evaluate('calMonth')=='2026-12'; assert page.get_by_text('Swipe left or right to change month').is_visible()
 # Real Chromium touch events via CDP, not synthetic JS pointer dispatch.
 client=c.new_cdp_session(page)
 def swipe(dx,dy):
  r=page.locator('.calendar-swipe').bounding_box(); x=r['x']+r['width']/2;y=r['y']+r['height']/2
  client.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
  for i in range(1,9):
   client.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+dx*i/8,'y':y+dy*i/8}]});page.wait_for_timeout(15)
  client.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});page.wait_for_timeout(280)
 swipe(-120,5);assert page.evaluate('calMonth')=='2027-01',page.evaluate('calMonth')
 swipe(120,0);assert page.evaluate('calMonth')=='2026-12'
 before=page.evaluate('calDate');swipe(20,0);assert page.evaluate('calMonth')=='2026-12' and page.evaluate('calDate')==before
 swipe(2,-110);assert page.evaluate('calMonth')=='2026-12' and page.evaluate('scrollY')>0
 page.evaluate('window.scrollTo(0,0)'); page.locator('[aria-label="2026-12-18"]').tap();assert page.evaluate('calDate')=='2026-12-18'
 page.get_by_role('button',name='Next month').tap();assert page.evaluate('calMonth')=='2027-01'
 page.get_by_role('button',name='Previous month').tap();assert page.evaluate('calMonth')=='2026-12'
 page.evaluate("calPick('2026-12-14')");page.wait_for_timeout(300);page.screenshot(path='/mnt/data/forge-final-calendar.png')
 page.emulate_media(reduced_motion='reduce');page.get_by_role('button',name='Next month').tap(); assert page.evaluate('calMonth')=='2027-01';assert float(page.locator('.calendar-grid').evaluate("e=>parseFloat(getComputedStyle(e).animationDuration)"))<.01
 assert page.evaluate('valid(S)');assert not errors,errors
 print('PASS V5: Chromium touch swipe left/right, year boundary, short gesture, vertical scrolling gesture, date tap, arrows, reduced motion, valid data and no JS errors')
 b.close()
