from pathlib import Path
from playwright.sync_api import sync_playwright
import json,base64
ROOT=Path(__file__).parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(viewport={'width':390,'height':844}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
 html=(ROOT/'app/src/main/assets/index.html').read_text()
 def load(raw=None):
  shim='<script>var __stored='+json.dumps(raw)+';Object.defineProperty(window,"localStorage",{value:{getItem:()=>__stored,setItem:(k,v)=>{__stored=v}}});</script>'
  page.set_content(html.replace("<script>\n'use strict';",shim+"<script>\n'use strict';",1))
 load()
 choices=page.locator('.onboard-choices button')
 assert choices.evaluate_all("buttons => buttons.map(b => b.firstChild.textContent.trim())")==['Full body','Push / Pull / Legs','Upper / Lower','Build my own','Restore a backup']
 with page.expect_file_chooser() as picker:
  choices.last.click()
 picker.value.set_files({'name':'forge.json','mimeType':'application/json','buffer':page.evaluate('JSON.stringify(initial())').encode()})
 page.wait_for_function('S.onboarded')
 assert page.evaluate('valid(S)&&S.version===3&&S.exercises.length===52&&Object.keys(GUIDE).length===52')
 page.screenshot(path='/tmp/forge-v3-home.png',full_page=True)
 page.evaluate("go('plan')");a=page.locator('[data-sort-list="plan:0"] > [data-sort-row]');assert a.count()==7
 h=a.nth(0).locator('.sort-grip');h.scroll_into_view_if_needed();x=h.bounding_box();y=a.nth(1).bounding_box();page.mouse.move(x['x']+x['width']/2,x['y']+x['height']/2);page.mouse.down();page.mouse.move(y['x']+30,y['y']+y['height']/2,steps=12);page.mouse.up();assert page.evaluate("S.plans[0][1]==='ch1'")
 page.evaluate("reorder('days',0,1)");assert page.evaluate("S.day===1&&S.dayNames[1].startsWith('Chest')")
 page.evaluate("go('skills')");h=page.locator('[data-sort-list="goal:handstand"] .sort-grip').first;h.focus();h.press('ArrowDown');assert page.evaluate("S.goals[0].stages[1].exercise==='sk1'")
 page.evaluate("showDetail('ch1')");assert 'Upper chest' in page.locator('#app').inner_text();page.screenshot(path='/tmp/forge-v3-guide.png',full_page=True)
 page.evaluate("go('templates')");page.locator('#template-name').fill('My split');page.get_by_role('button',name='Save this plan').click();assert page.evaluate('S.templates.length===1&&valid(S)');page.evaluate('starter(0)');assert page.evaluate('S.plans.length===4');page.evaluate('applyTemplate(S.templates[0].id)');assert page.evaluate('S.plans.length===5')
 page.evaluate("go('gyms')");page.locator('#gym-name').fill('Second gym');page.get_by_role('button',name='Add gym').click();page.evaluate('switchGym(S.gyms[1].id)');assert page.evaluate("stats('ch1').peak===null");page.evaluate("switchGym('default')");assert page.evaluate("stats('ch1').peak===90")
 page.evaluate("toggleDeload();assertDummy=undefined") if False else page.evaluate('toggleDeload()');assert page.evaluate("suggestion(ex('ch1'),stats('ch1')).includes('Lighter training is on')");page.evaluate('toggleDeload();setDay(1);startWorkout()');assert page.evaluate('S.draft.entries.length>1');page.evaluate('pairDialog(0)');page.locator('#pair-index').select_option('1');page.locator('#pair-rest').fill('20');page.get_by_role('button',name='Pair exercises').click();page.evaluate("changeSet(0,0,'weight','60');changeSet(0,0,'reps','10');markSet(0,0)");assert page.evaluate('S.timer.seconds===20&&S.timer.label.includes("Superset")');page.evaluate("reorder('workout',0,1)");assert page.evaluate('S.timer.source.entry===1');page.evaluate('finishWorkout();go("analytics")');assert page.evaluate('S.sessions.length===1&&valid(S)');page.screenshot(path='/tmp/forge-v3-progress.png',full_page=True)
 print("before photo",flush=True);page.evaluate("go('photos')");page.locator('#photo-file').set_input_files({'name':'test.png','mimeType':'image/png','buffer':base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAADwAAABQCAIAAADKqIEEAAAAcElEQVR4nO3OQQ3AIAAAMUDS3sjBv4Z52OPIklZB53P2+Jt1O/CFdEW6Il2RrkhXpCvSFemKdEW6Il2RrkhXpCvSFemKdEW6Il2RrkhXpCvSFemKdEW6Il2RrkhXpCvSFemKdEW6Il2RrkhXpCvSlRdNwgFy/LDR7gAAAABJRU5ErkJggg==')});page.get_by_role('button',name='Save photo').click();page.wait_for_function('S.photos.length===1',timeout=6000);assert page.evaluate('valid(S)');page.evaluate('deletePhoto(S.photos[0].id)');assert page.evaluate('S.photos.length===0')
 print('after photo',flush=True);old=page.evaluate('JSON.stringify(S)');page.evaluate('(x)=>restore(x)',old);assert page.evaluate('valid(S)&&S.sessions.length===1&&S.templates.length===1');legacy=page.evaluate('(()=>{let a=JSON.parse(JSON.stringify(S));a.version=2;return JSON.stringify(a)})()');page.evaluate('(x)=>restore(x)',legacy);assert page.evaluate('valid(S)&&S.version===3&&S.sessions.length===1');
 print("after backup",flush=True);page=b.new_page(viewport={"width":390,"height":844});page.on("pageerror",lambda e:errors.append(str(e)));page.on("dialog",lambda d:d.accept());load();page.get_by_role('button',name='Build my own').click();assert page.evaluate('S.goals.length===0&&S.exercises.every(e=>e.seedLoad===null&&e.seedReps.length===0)&&valid(S)');assert not errors,errors
 print('PASS: onboarding, 52 exercise guides, mouse drag, keyboard reorder, day identity, templates, gym separation, deload, supersets, timer source, analytics, photo add/delete, V2 migration, backup restore')
 b.close()
