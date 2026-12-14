"""Browser integration checks; run with Python Playwright and Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    context=browser.new_context(viewport={'width':390,'height':844})
    page=context.new_page(); errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('dialog',lambda d:d.accept())
    html=(Path(__file__).parent/'app/src/main/assets/index.html').read_text()
    # Sandbox browser navigation is blocked; use a storage shim on about:blank.
    def load_html(saved=None):
        import json
        shim='<script>var __stored='+json.dumps(saved)+';Object.defineProperty(window,"localStorage",{value:{getItem:()=>__stored,setItem:(k,v)=>{__stored=v}}});</script>'
        page.set_content(html.replace('<script>\n\'use strict\';',shim+'<script>\n\'use strict\';',1))
    load_html()
    page.get_by_role('button',name='Use Jeet’s existing routine').click()
    assert page.locator('h1').first.inner_text()=='Make today count.'
    assert page.evaluate('S.exercises.length')==52
    page.evaluate("toggleComeback();startWorkout()")
    assert page.evaluate("S.draft.entries[0].sets[0].weight")==''
    page.locator('input[aria-label="Set 1 load"]').first.fill('60')
    page.locator('input[aria-label="Set 1 reps or seconds"]').first.fill('10')
    page.locator('button[aria-label="Complete set 1"]').first.click()
    assert page.evaluate('S.draft.entries[0].sets[0].done')
    assert page.evaluate('remaining()') in (119,120)
    page.evaluate('pauseTimer()'); paused=page.evaluate('remaining()');page.wait_for_timeout(1100);assert page.evaluate('remaining()')==paused
    page.evaluate('adjustTimer(15);pauseTimer()');assert page.evaluate('remaining()')>=paused+14
    saved=page.evaluate('__stored');page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());load_html(saved);assert page.evaluate('S.draft.entries[0].sets[0].done')
    page.evaluate("go('workout');finishWorkout()")
    assert page.evaluate("stats('ch1').peak")==90
    assert page.evaluate("stats('ch1').load")==60
    assert page.evaluate("stats('ch1').base")==60
    assert page.evaluate('S.day')==1
    page.evaluate("setDay(0);startWorkout();changeSet(0,0,'weight','65');changeSet(0,0,'reps','11');markSet(0,0);finishWorkout()")
    assert page.evaluate("stats('ch1').peak")==90
    assert page.evaluate("stats('ch1').load")==65
    assert page.evaluate("stats('ch1').base")==60
    assert page.evaluate("stats('ch1').h.length")==2
    page.evaluate("showDetail('ch1')");assert page.locator('h1').inner_text()=='Incline Machine Chest Press'
    page.evaluate("startTimer(1,'Test timer')");page.wait_for_timeout(1400);assert page.evaluate('S.timer.notified')
    page.evaluate('stopTimer();go("library")');page.locator('input[placeholder="Search exercise"]').fill('lateral');assert page.locator('#libresults').inner_text().count('Cable Lateral Raises')==1
    page.evaluate('go("more")');page.get_by_text('Body measurements & steps').click();page.locator('#m-weight').fill('63');page.get_by_text("Save today's measurements").click();assert page.evaluate('S.measurements[0].weight')==63
    page.evaluate('go("more");let backup=JSON.stringify(S);restore(backup)');assert page.evaluate('S.sessions.length')==2
    assert not errors,errors
    print('PASS: seed library, comeback, logging, timer, pause/resume, reload, history, peak/current, rotation, search, measurements, backup restore')
    page.evaluate('go("home")');page.screenshot(path='/tmp/forge-dashboard-test.png')
    browser.close()
