from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
url=(ROOT/'index.html').as_uri()
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(390,844),(1280,900)]:
        page=browser.new_page(viewport={'width':width,'height':height})
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.clock.install()
        page.goto(url)
        assert page.get_by_role('heading',name='Дыхательные практики').is_visible()
        assert page.locator('.tech').count()==page.evaluate('families.length')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
        page.locator('#search').fill('Нади')
        assert page.locator('.tech').count()==1
        page.locator('.tech').first.click()
        assert page.get_by_role('heading',name='Нади-шодхана',exact=True).is_visible()
        page.get_by_role('button',name='Начать практику',exact=True).click()
        page.locator('#consent').check()
        page.get_by_role('button',name='Принять и начать',exact=True).click()
        assert page.locator('#phase').is_visible()
        page.clock.run_for(1000)
        assert 0.8 <= page.evaluate('elapsed') <= 1.5
        assert page.locator('#leftN').get_attribute('class')=='on'
        page.get_by_role('button',name='Пауза',exact=True).click()
        paused=page.evaluate('elapsed')
        page.clock.run_for(1000)
        assert page.evaluate('elapsed')==paused
        page.get_by_role('button',name='Продолжить',exact=True).click()
        page.get_by_role('button',name='Стоп',exact=True).click()
        assert page.get_by_role('heading',name='Дыхательные практики').is_visible()
        page.locator('#search').fill('4-4')
        page.locator('.tech').filter(has_text='Равное дыхание').click()
        assert page.evaluate('chosen.id')=='44'
        page.evaluate('go("library")')
        page.locator('#search').fill('')
        for family in page.evaluate('families.map(f=>({id:f.id,ids:f.ids}))'):
            page.evaluate('(id)=>openFamily(id)',family['id'])
            for tid in family['ids']:
                page.evaluate('(id)=>chooseVariant(id)',tid)
                assert page.get_by_role('button',name='Начать практику',exact=True).is_enabled()
                page.evaluate('db.rulesAccepted=true;db.holdsAccepted=true;save()')
                page.get_by_role('button',name='Начать практику',exact=True).click()
                assert page.locator('#phase').is_visible()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
                page.evaluate('elapsed=duration;endSession("done")')
                page.get_by_role('button',name='Пропустить',exact=True).click()
                assert page.get_by_role('heading',name='Практика завершена').is_visible()
                page.evaluate('(id)=>openFamily(id)',family['id'])
        page.evaluate('go("progress")')
        assert page.get_by_role('heading',name='Мой прогресс').is_visible()
        page.evaluate('go("hero")')
        page.locator('.avatar').last.click()
        assert page.evaluate('db.hero')=='male'
        page.reload()
        assert page.evaluate('db.hero')=='male'
        assert page.evaluate('db.history.length')==page.evaluate('techniques.length')
        assert not errors,errors
        print(f'PASS: {width}x{height}; every active variant, navigation, pause, stop, feedback, persistence, no JS errors')
        page.close()
    browser.close()
