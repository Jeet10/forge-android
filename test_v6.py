"""First launch, Home and simplified set logging; run with Python Playwright and Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).parent
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); errors=[]; dialogs=[]
    html=(ROOT/'app/src/main/assets/index.html').read_text()
    shim='<script>var __stored=null;Object.defineProperty(window,"localStorage",{value:{getItem:()=>__stored,setItem:(k,v)=>{__stored=v}}});</script>'
    def fresh(width=390):
        page=b.new_page(viewport={'width':width,'height':844}); page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('dialog',lambda d:(dialogs.append(d.message),d.accept()))
        page.set_content(html.replace("<script>\n'use strict';",shim+"<script>\n'use strict';",1)); return page
    page=fresh(); btn=lambda n,**k:page.get_by_role('button',name=n,**k); load=lambda n:page.get_by_label(f'Set {n} load',exact=True).first; reps=lambda n:page.get_by_label(f'Set {n} reps or seconds').first
    sets='S.draft.entries[0].sets'

    # A new user is one tap from a Home screen that is ready to start, with no warnings.
    btn('Push / Pull / Legs').click()
    text=page.locator('#app').inner_text()
    assert page.evaluate("S.onboarded&&tab==='home'&&S.plans.length===4&&valid(S)") and not dialogs
    assert 'Incline Machine Chest Press' in text and '4 exercises' in text
    assert not any(x in text for x in ['Comeback','Lighter training','abs','Switch gym','Training goals'])
    page.screenshot(path='/tmp/forge-v6-home.png')

    # A load carries to later sets, but never to a completed set or one with its own load.
    btn('Start workout').click(); load(1).fill('60'); reps(1).click()
    assert load(2).input_value()=='60' and page.evaluate(f"{sets}.every(s=>s.weight==='60')")
    reps(1).fill('10'); btn('Complete set 1',exact=True).first.click()
    load(3).fill('50'); load(2).fill('65'); reps(2).fill('9')
    btn('Complete set 2',exact=True).first.click()
    assert page.evaluate(f"{sets}.map(s=>s.weight).join()")=='60,65,50'

    # The controls people hit mid-set are large, and Finish stays on screen while scrolling.
    box=btn('Complete set 3',exact=True).first.bounding_box(); assert box['width']>=48 and box['height']>=48,box
    page.evaluate('window.scrollTo(0,document.documentElement.scrollHeight)'); page.wait_for_timeout(100)
    top=btn('Finish',exact=True).bounding_box(); assert 0<=top['y']<100,top
    page.evaluate('window.scrollTo(0,0)')

    # Invalid reps are refused rather than stored, which would make saved data unreadable.
    reps(3).fill('8-10'); reps(3).blur(); assert page.evaluate(f"{sets}[2].reps===''&&valid(JSON.parse(__stored))")
    load(3).fill('-5'); load(3).blur(); assert page.evaluate(f"{sets}[2].weight==='50'&&valid(JSON.parse(__stored))")
    btn('Complete set 3',exact=True).first.click(); assert not page.evaluate(f"{sets}[2].done")

    # Less-used options live in the menus.
    btn('Options for set 3').first.click(); page.locator('#set-type').select_option('Drop'); page.locator('#set-rir').fill('2'); btn('Done',exact=True).last.click()
    assert page.evaluate(f"{sets}[2].type==='Drop'&&{sets}[2].rir==='2'") and 'Drop · 2 reps in reserve' in page.locator('#app').inner_text()
    btn('Options for set 3').first.click(); page.locator('#set-type').select_option('Working'); btn('Done',exact=True).last.click()
    btn('Options for Incline Machine Chest Press').click(); page.locator('#entry-note').fill('Seat 4'); btn('Done',exact=True).last.click()
    assert page.evaluate("S.draft.entries[0].note")=='Seat 4'

    # Skipped sets are not saved, but the next workout still offers all three with hints.
    dialogs.clear(); btn('Finish',exact=True).click(); assert len(dialogs)==1 and '10 sets' in dialogs[0],dialogs
    assert page.evaluate("S.sessions[0].entries[0].sets.length===2&&valid(S)")
    page.evaluate('setDay(0)'); btn('Start workout').click()
    assert page.evaluate(f"{sets}.map(s=>s.weight+'/'+s.reps).join()")=='60/,65/,65/'
    assert [reps(n).get_attribute('placeholder') for n in (1,2,3)]==['10','9','—']
    btn('Complete set 1',exact=True).first.click(); btn('Complete set 2',exact=True).first.click(); assert page.evaluate(f"{sets}[0].reps==='10'&&{sets}[1].reps==='9'")
    page.screenshot(path='/tmp/forge-v6-workout.png')

    # A finished exercise folds up and can be reopened.
    reps(3).fill('8'); btn('Complete set 3',exact=True).first.click()
    head=page.locator('.entry-head').first; assert head.get_attribute('aria-expanded')=='false' and '3 of 3 sets' in head.inner_text()
    page.screenshot(path='/tmp/forge-v6-folded.png')
    head.click(); assert page.locator('.entry-head').first.get_attribute('aria-expanded')=='true'
    page.evaluate("go('home')"); assert btn('Resume workout').is_visible(); btn('Resume workout').click(); btn('Finish',exact=True).click()

    # Deload keeps loads and hints blank; optional cards appear only when they apply.
    page.evaluate('toggleDeload();setDay(0);startWorkout()'); assert page.evaluate(f"{sets}.length===3&&{sets}.every(s=>s.weight==='')") and reps(1).get_attribute('placeholder')=='—'
    page.evaluate("discard()"); assert 'Lighter training is on' in page.locator('#app').inner_text(); page.evaluate('toggleDeload()')
    page.evaluate("S.sessions.forEach(s=>{s.start-=20*864e5;s.end-=20*864e5});render()"); assert 'Welcome back' in page.locator('#app').inner_text()
    page.evaluate("forgeRestore(JSON.stringify(initial()));setDay(2)"); assert 'Are your abs recovered?' in page.locator('#app').inner_text()
    btn('Yes, include them').click(); assert page.evaluate("plannedIds(2).includes('ab1')")
    page.evaluate('setDay(4)'); page.screenshot(path='/tmp/forge-v6-rest.png'); assert btn('Complete rest day').is_visible()

    page=fresh(320); page.screenshot(path='/tmp/forge-v6-welcome.png'); btn('Build my own').click(); assert page.evaluate("tab==='plan'")
    page.evaluate('starter(0,false);startWorkout()'); assert page.evaluate('document.documentElement.scrollWidth')<=320
    page.screenshot(path='/tmp/forge-v6-small.png')
    assert not errors,errors
    print('PASS V6: first launch, home, load carry-over, rep hints, set and exercise menus, invalid input, folding, planned sets, deload, sticky finish, narrow screen')
    b.close()
