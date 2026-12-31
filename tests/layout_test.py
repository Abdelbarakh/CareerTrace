from pathlib import Path
import os
from playwright.sync_api import sync_playwright
from mimetypes import guess_type
root = Path(__file__).resolve().parents[1] / 'docs'
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get('CAREERTRACE_TEST_CHROMIUM'), args=['--no-sandbox'])
    for size in [(1440,1000),(1024,768),(768,1024),(390,844),(320,700)]:
        page=browser.new_page(viewport=dict(width=size[0],height=size[1]), color_scheme='light')
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        def serve(route):
            from urllib.parse import urlparse
            path=urlparse(route.request.url).path.removeprefix('/CareerTrace/').strip('/') or 'index.html'
            f=root/path
            if f.is_file(): route.fulfill(path=f,content_type=guess_type(f)[0])
            else: route.abort()
        page.route('https://careertrace.test/**',serve)
        page.goto('https://careertrace.test/CareerTrace/')
        assert page.locator('html').get_attribute('data-ui')=='react'
        assert page.locator('#applicationsValue').inner_text()=='—'
        page.locator('#demo').click()
        assert page.locator('#applicationsValue').inner_text()=='36'
        for theme in ['light','dark']:
            if theme=='dark': page.locator('#theme').click()
            for lang in page.locator('#language option').evaluate_all('(opts)=>opts.map(o=>o.value)'):
                page.locator('#language').select_option(lang)
                assert page.locator('html').get_attribute('dir')==('rtl' if lang=='ar' else 'ltr')
                assert page.locator('tbody tr').count()==36
                actual=page.evaluate('({width:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth})')
                assert actual['scroll']<=actual['width']+1,(size,theme,lang,actual)
            page.locator('#language').select_option('en')
        page.locator('#year').select_option('2026')
        assert page.locator('#applicationsValue').inner_text()=='12'
        page.locator('#category').select_option('tech')
        assert 0<int(page.locator('#applicationsValue').inner_text())<12
        assert not errors,errors
        print(f'{size}: 12 locales x 2 themes, RTL, filtering, empty/demo, no page errors or root overflow PASS')
        page.close()
    browser.close()
