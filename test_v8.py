"""Set sounds and touch reordering; run with Python Playwright and Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).parent
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); errors=[]
    html=(ROOT/'app/src/main/assets/index.html').read_text()
    shim='<script>var __stored=null;Object.defineProperty(window,"localStorage",{value:{getItem:()=>__stored,setItem:(k,v)=>{__stored=v}}});var __notes=[];{let start=OscillatorNode.prototype.start;OscillatorNode.prototype.start=function(t){__notes.push(this.frequency.value);return start.call(this,t)}}</script>'
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True); page=c.new_page(); page.on('pageerror',lambda e:errors.append(str(e))); page.on('dialog',lambda d:d.accept())
    page.set_content(html.replace("<script>\n'use strict';",shim+"<script>\n'use strict';",1)); page.evaluate("forgeRestore(JSON.stringify(initial()));startWorkout();changeSet(0,0,'weight','60')")
    notes=lambda:page.evaluate('__notes.splice(0).length'); tick=lambda n:page.get_by_role('button',name=f'Complete set {n}',exact=True).first.tap()

    # Ticking plays a sound, finishing an exercise a longer one, un-ticking none.
    tick(1); assert notes()==2 and page.evaluate("audio.state")=='running'
    tick(1); assert notes()==0
    for n in (1,2): tick(n)
    assert notes()==4; tick(3); assert notes()==3
    page.evaluate("stopTimer();go('more')"); box=page.get_by_label('Play a sound when I tick a set'); assert box.is_checked(); box.uncheck()
    page.evaluate("go('workout');markSet(1,0)"); page.evaluate("changeSet(1,0,'reps','8');markSet(1,0)"); assert page.evaluate("S.draft.entries[1].sets[0].done") and notes()==0
    page.evaluate("(()=>{let a=JSON.parse(JSON.stringify(S));delete a.settings.tick;restore(JSON.stringify(a))})()"); assert page.evaluate('S.settings.tick===true&&valid(S)')

    client=c.new_cdp_session(page)
    def touch(kind,x=0,y=0): client.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[] if kind in('touchEnd','touchCancel') else [{'x':x,'y':y}]})
    def grab(kind,i):
        g=page.locator(f'[data-sort-list="{kind}"] > [data-sort-row] > .sort-grip, [data-sort-list="{kind}"] > [data-sort-row] > .row > .sort-grip').nth(i); g.scroll_into_view_if_needed(); r=g.bounding_box(); x,y=r['x']+r['width']/2,r['y']+r['height']/2; touch('touchStart',x,y); return x,y
    def move(x,y,to):
        for k in range(1,11): touch('touchMove',x,y+(to-y)*k/10); page.wait_for_timeout(12)
    ids=lambda:page.evaluate('S.draft.entries.map(e=>e.id)')

    # The held card stays under the finger, cards fold, and a neighbour gives way.
    page.evaluate("stopTimer();go('workout')"); before=ids(); x,y=grab('workout',1); move(x,y,y+75)
    page.wait_for_timeout(250); held=page.locator('.lifted .sort-grip').bounding_box(); assert abs(held['y']+held['height']/2-(y+75))<4,(held,y)
    assert page.locator('.sorting .setgrid').first.is_hidden(); page.screenshot(path='/tmp/forge-v8-drag.png')
    drop=page.locator('.lifted').bounding_box()['y']; touch('touchEnd'); page.wait_for_timeout(300)
    assert ids()==[before[0],before[2],before[1],*before[3:]]
    after=page.locator('[data-sort-list=workout] > [data-sort-row]').nth(2).bounding_box()['y']; assert abs(after-drop)<8,(after,drop)
    assert page.locator('.sorting,.lifted').count()==0 and page.locator('.setgrid').first.is_visible() or page.locator('.setgrid').nth(4).is_visible()

    # A tap or a cancelled drag changes nothing.
    now=ids(); x,y=grab('workout',1); touch('touchEnd'); x,y=grab('workout',1); move(x,y,y+90); touch('touchCancel'); page.wait_for_timeout(250)
    assert ids()==now and page.locator('.sorting,.lifted').count()==0 and page.evaluate("[...document.querySelectorAll('[data-sort-row]')].every(r=>!r.style.transform)")

    # Upwards, to the far end with edge scrolling, and the other lists.
    x,y=grab('workout',2); move(x,y,y-230); touch('touchEnd'); page.wait_for_timeout(250); assert ids()[0]==now[2],(ids(),now)
    now=ids(); x,y=grab('workout',0); move(x,y,835); page.wait_for_timeout(1500); touch('touchEnd'); page.wait_for_timeout(250); assert ids()==[*now[1:],now[0]]
    page.evaluate("discard();go('plan')"); names=page.evaluate('S.dayNames.slice()'); x,y=grab('days',1); move(x,y,y+95); touch('touchEnd'); page.wait_for_timeout(250)
    assert page.evaluate('S.dayNames')==[names[0],names[2],names[1],*names[3:]]
    page.evaluate("go('skills')"); x,y=grab('goal:handstand',0); move(x,y,y+70); page.screenshot(path='/tmp/forge-v8-goal.png'); touch('touchEnd'); page.wait_for_timeout(250); assert page.evaluate("S.goals[0].stages[1].exercise==='sk1'&&valid(S)")
    assert not errors,errors
    print('PASS V8: set sounds and setting, touch drag in workouts, plan and goals, edge scrolling, tap and cancel')
    b.close()
