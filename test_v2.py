from pathlib import Path
from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844}); errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('dialog',lambda d:d.accept())
    html=(Path(__file__).parent/'app/src/main/assets/index.html').read_text()
    def load(saved=None):
        shim='<script>var __stored='+json.dumps(saved)+';Object.defineProperty(window,"localStorage",{value:{getItem:()=>__stored,setItem:(k,v)=>{__stored=v}}});</script>'
        page.set_content(html.replace("<script>\n'use strict';",shim+"<script>\n'use strict';",1))
    load()
    page.evaluate("forgeRestore(JSON.stringify(initial()))")
    assert page.evaluate('S.version')==3
    # User-created goal and load target via actual UI
    page.evaluate("go('skills')")
    page.get_by_role('button',name='＋ Goal').click();page.locator('#gn').fill('Strength');page.get_by_role('button',name='Save goal').click()
    page.get_by_role('button',name='＋ Add step').last.click();page.locator('#ge').select_option('ch1');page.locator('#gm').select_option('load');page.locator('#gt').fill('95');page.get_by_role('button',name='Save step').click()
    assert page.evaluate('S.goals.at(-1).stages[0].metric')=='load'
    assert '90 / 95 kg' in page.locator('#app').inner_text()
    page.get_by_role('button',name='Options for Incline Machine Chest Press').last.click();page.get_by_role('button',name='Mark as done').click();assert page.evaluate('S.goals.at(-1).stages[0].done')
    # Goal removal keeps library
    page.evaluate("editGoal(S.goals.at(-1).id)");page.get_by_role('button',name='Delete goal').click();assert page.evaluate("!!ex('ch1')")
    # Archiving and deletion
    page.evaluate("showDetail('sk2')");page.get_by_role('button',name='Archive exercise').click();assert page.evaluate("ex('sk2').archived")
    page.get_by_role('button',name='Restore exercise').click();assert not page.evaluate("ex('sk2').archived")
    page.get_by_role('button',name='Delete exercise').click();assert page.evaluate("!ex('sk2') && !S.plans.flat().includes('sk2') && !S.goals.some(g=>g.stages.some(t=>t.exercise==='sk2')) && valid(S)")
    # Conditional abs respect plan, no hardcoded reinsertion
    page.evaluate("setDay(2);S.absStatus='Recovered';S.plans[2]=S.plans[2].filter(id=>id!=='ab1');startWorkout()")
    assert page.evaluate("!S.draft.entries.some(e=>e.id==='ab1') && S.draft.entries.some(e=>e.id==='ab2')")
    page.evaluate('discard();S.absStatus="Still sore";startWorkout()');assert page.evaluate("!S.draft.entries.some(e=>ex(e.id).group==='Abs')")
    page.evaluate("discard();go('plan');addDay();renameDay(5,'Pull');setDay(5)");assert page.evaluate('S.plans.length===6&&S.day===5&&valid(S)')
    page.evaluate('removeLastDay()');assert page.evaluate('S.plans.length===5&&S.day===4&&valid(S)')
    # comeback actual period, regular lower weights preserve peak
    page.evaluate("setDay(0);startWorkout();changeSet(0,0,'weight','80');changeSet(0,0,'reps','10');markSet(0,0);finishWorkout();toggleComeback();setDay(0);startWorkout()")
    assert page.evaluate("stats('ch1').peak===90 && stats('ch1').load===null && S.draft.entries[0].sets[0].weight==='' ")
    page.evaluate("changeSet(0,0,'weight','50');changeSet(0,0,'reps','10');markSet(0,0);markSet(0,0)");assert page.evaluate('S.timer===null')
    page.evaluate("markSet(0,0);finishWorkout();setDay(0);startWorkout();changeSet(0,0,'weight','60');changeSet(0,0,'reps','10');markSet(0,0);finishWorkout();toggleComeback();go('comebackPage')")
    assert page.evaluate("(()=>{let t=comebackStats(ex('ch1'),S.comebacks[0]);return t.peak===90&&t.base===50&&t.current===60&&t.gain===20})()")
    assert '20.0%' in page.locator('#app').inner_text()
    # deleting a recorded exercise removes only associated data; no stale references
    page.evaluate("showDetail('ch1')");page.get_by_role('button',name='Delete exercise').click();assert page.evaluate("!ex('ch1')&& !S.sessions.some(s=>s.entries.some(e=>e.id==='ch1'))&&valid(S)")
    # actual v1 migration simulation, existing seeded and logged records preserved
    legacy=page.evaluate('(()=>{let a=initial();a.version=1;delete a.dayNames;delete a.restDays;delete a.conditionalAbs;delete a.goals;return a})()')
    legacy['sessions']=[{'id':'legacy','day':0,'start':1000,'end':2000,'custom':False,'comeback':None,'entries':[{'id':'ch1','unit':'KG','machine':'Default','note':'','sets':[{'weight':'75','reps':'10','type':'Working','rir':'','done':True}]}]}]
    page.evaluate('(raw)=>restore(raw)',json.dumps(legacy));assert page.evaluate("S.version===3&&S.sessions.length===1&&stats('ch1').load===75&&stats('ch1').peak===90&&valid(S)")
    assert not errors, errors
    page.evaluate("go('skills')");page.screenshot(path='/tmp/forge-v2-goals.png',full_page=True)
    print('PASS v2: goal CRUD, load targets, archive/restore, deletion cascade, conditional abs, variable rotation, current vs peak, comeback history, timer undo, v1 migration')
    browser.close()
