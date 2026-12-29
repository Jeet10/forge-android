"""Plan tab, back navigation and plain wording; run with Python Playwright and Chromium."""
from pathlib import Path
import re
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).parent
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); errors=[]
    html=(ROOT/'app/src/main/assets/index.html').read_text()
    shim='<script>var __stored=null;Object.defineProperty(window,"localStorage",{value:{getItem:()=>__stored,setItem:(k,v)=>{__stored=v}}});</script>'
    page=b.new_page(viewport={'width':390,'height':844}); page.on('pageerror',lambda e:errors.append(str(e))); page.on('dialog',lambda d:d.accept())
    page.set_content(html.replace("<script>\n'use strict';",shim+"<script>\n'use strict';",1)); page.evaluate("forgeRestore(JSON.stringify(initial()))")
    btn=lambda n,**k:page.get_by_role('button',name=n,**k); nav=lambda:page.locator('#nav .active').inner_text().strip(); title=lambda:page.locator('#app h1').first.inner_text()

    # The Plan tab holds the plan, exercises, saved plans and goals.
    page.locator('#nav').get_by_role('button',name='Plan').click()
    for name,heading in [('Exercises','Exercises'),('Saved plans','Saved plans'),('Goals','Goals'),('My plan','Your plan')]:
        page.locator('.subtabs').get_by_role('button',name=name).click(); assert title()==heading and nav()=='Plan',(name,title(),nav())

    # One day is open at a time, and it stays open when days move.
    opened=lambda:page.locator('[data-sort-list=days] .entry-head[aria-expanded=true] b').all_inner_texts()
    assert opened()==['Chest · Triceps · Abs']; page.screenshot(path='/tmp/forge-v7-plan.png')
    page.locator('[data-sort-list=days] .entry-head').nth(3).click(); assert opened()==['Legs']
    page.evaluate("reorder('days',3,0)"); assert opened()==['Legs'] and page.evaluate("S.day===1&&S.dayNames[0]==='Legs'")
    page.get_by_label('Day name').fill('Leg day'); page.get_by_label('Day name').blur(); assert opened()==['Leg day']
    btn('Remove Leg Press').click(); assert page.evaluate("!S.plans[0].includes('le1')")
    btn('＋ Add a day').click(); assert opened()==['Training']; btn('Remove this day').click(); assert opened()==[] and page.evaluate('S.plans.length===5&&valid(S)')

    # Android Back steps up one level before leaving for Home.
    page.evaluate("go('library');showDetail('ch1')"); page.screenshot(path='/tmp/forge-v7-detail.png'); assert nav()=='Plan'
    for want in ['library','plan','home']: page.evaluate('forgeBack()'); assert page.evaluate('tab')==want
    assert page.evaluate('forgeBack()') is False
    for inner,parent in [('photos','Progress'),('measure','Progress'),('history','Progress'),('calendar','Progress'),('gyms','More'),('help','More'),('comebackPage','More')]:
        page.evaluate(f"go('{inner}')"); assert nav()==parent; btn(f'← {parent}').click(); assert nav()==parent

    # Finished history reads plainly, and every screen avoids the old jargon.
    page.evaluate("setDay(1);startWorkout();changeSet(0,0,'weight','60');changeSet(0,0,'reps','10');changeSet(0,0,'type','Warm-up');markSet(0,0);markSet(0,1);changeSet(0,1,'reps','8');markSet(0,1);finishWorkout()")
    assert '10 (warm-up)' in page.locator('#app').inner_text() and '[Working]' not in page.locator('#app').inner_text()
    old=re.compile(r'rotation|baseline|peak|milestone|template|conditional|non-warm|\bPL\b|session\(s\)|undefined|NaN',re.I)
    for t in ['home','workout','plan','library','templates','skills','analytics','history','calendar','measure','photos','more','gyms','help','comebackPage']:
        page.evaluate(f"go('{t}')"); text=page.locator('#app').inner_text(); assert not old.search(text),(t,old.search(text)); assert page.evaluate('document.documentElement.scrollWidth')<=390,t
        page.screenshot(path=f'/tmp/forge-v7-{t}.png')
    for i in ['ch1','ab3','sk1']: page.evaluate(f"showDetail('{i}')"); text=page.locator('#app').inner_text(); assert not old.search(text),(i,old.search(text))
    page.evaluate("editExercise('ch3')"); assert page.locator('#eu').input_value()=='PL' and page.locator('#eu option:checked').inner_text()=='Plates on the stack'
    assert page.evaluate("fmt(1,'PL')+'|'+fmt(3,'PL')+'|'+fmt(60,'KG')+'|'+fmt(5,'BW')+'|'+fmt(null,'KG')")=='1 plate|3 plates|60 kg|5|—'
    assert page.evaluate('valid(S)') and not errors,errors
    print('PASS V7: plan tab, day editor, back navigation, plain wording on every screen, units')
    b.close()
