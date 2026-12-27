"""Local-only browser regression tests. Run with Python and Playwright."""
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class LocalHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        paths = {'/index.html', '/planner.html', '/pack-calculator.html',
                 '/printable.html', '/eight-ingredients.pdf', '/feedback.html',
                 '/five-nights.html'}
        if self.path.split('?')[0] not in paths:
            self.send_error(404)
            return
        super().do_GET()

    def log_message(self, *_):
        pass


@contextmanager
def local_site():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(LocalHandler, directory=str(ROOT)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield 'http://127.0.0.1:%s/' % server.server_port
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


def exercise(browser, root, mobile, offline=False):
    errors = []
    width = 375 if mobile else 1366
    ctx = browser.new_context(viewport={'width': width, 'height': 812},
                              is_mobile=mobile, has_touch=mobile, offline=offline)
    page = ctx.new_page()
    page.set_default_timeout(5500)
    page.on('pageerror', lambda error: errors.append(str(error)))

    def guard(route):
        if route.request.url.startswith(root) and route.request.method == 'GET':
            route.continue_()
        else:
            errors.append(route.request.method + ' ' + route.request.url)
            route.abort()

    ctx.route('**/*', guard)
    find = page.locator

    def check_width():
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), page.url

    def capture(name):
        check_width()
        if os.environ.get('SCREENSHOTS'):
            dest = Path(os.environ['SCREENSHOTS'])
            prefix = ('offline-' if offline else '') + str(width) + '-'
            page.screenshot(path=dest / (prefix + name + '.png'))

    def open_page(path):
        page.goto(root + path)
        check_width()

    open_page('five-nights.html')
    assert find('form, a:not([href^="#"]), [src]').count() == 0
    assert find('ol li').count() == 5 and find('#items label').count() == 12
    assert find('#home').input_value() == '6' and find('#size').input_value() == '10'
    assert find('#folds span').inner_text() == 'Need 20 · Short 14'
    assert find('#folds b').inner_text() == 'Buy 2 packs · 6 left'
    assert find('#rice span').inner_text() == 'Need 12 · Short 6'
    assert find('#rice b').inner_text() == 'Buy 1 pack · 4 left'
    boxes = find('#items input')
    folds = ['20 tortillas', '12 oz cooked chicken', '5 cups shredded cheese', '2 cups corn',
             '4 cups cooked rice', '4 cups drained black beans', '2 cups salsa', '12 oz dry pasta',
             '2 cups tomato sauce', '2 cups peas', '8 eggs', '1 cup diced peppers']
    rice = ['12 tortillas', '24 oz cooked chicken', '3 cups shredded cheese', '2 cups corn',
            '8 cups cooked rice', '2 cups drained black beans', '1 cup salsa', '12 oz dry pasta',
            '2 cups tomato sauce', '3 cups peas', '8 eggs', '2 cups diced peppers']
    assert find('#items strong').all_text_contents() == folds
    for choice, selected, other in [('rice', rice, folds), ('folds', folds, rice)]:
        for box in boxes.all():
            box.check()
        find('#' + choice).press('Space')
        assert find('#to').inner_text() == find('#last').inner_text() == find('#' + choice + ' strong').inner_text()
        assert find('#from').inner_text() == find('.choice[aria-pressed=false] strong').inner_text()
        assert find('#' + choice).get_attribute('aria-pressed') == 'true'
        assert find('#items strong').all_text_contents() == selected
        for i, (now, before) in enumerate(zip(selected, other)):
            assert boxes.nth(i).is_checked() == (now == before)
            assert find('.other').nth(i).inner_text() == 'vs ' + ' '.join(before.split()[:2])
        assert find('.same').count() == find('.less').count() == find('.more').count() == 4
        assert find('.change').nth(1).inner_text() == ('12 oz more' if choice == 'rice' else '12 oz less')
        assert find('.buy').inner_text() == ('Buy 1 pack of 10 · 4 left' if choice == 'rice'
                                            else 'Buy 2 packs of 10 · 6 left')
        check_width()
    boxes.first.check()
    find('#home').fill('0')
    assert not boxes.first.is_checked() and boxes.nth(3).is_checked()
    assert find('.pack-change').inner_text() == 'Same pack count'
    assert find('#rice b').inner_text() == 'Buy 2 packs · 8 left'
    boxes.first.check()
    find('#size').fill('8')
    assert not boxes.first.is_checked() and boxes.nth(3).is_checked()
    find('#reset').click()
    for field, value in [('#size', '0'), ('#home', ''), ('#size', '1.5'), ('#home', '-1')]:
        find(field).fill(value)
        assert find('#print').is_disabled() and boxes.first.is_disabled()
        assert find('#warning').inner_text() and 'Buy' not in find('#items').inner_text()
        assert not find('.pack-change').count() and 'left' not in find('.buy').inner_text()
        find('#reset').click()
    for have, size, result in [(0, 10, 'Buy 2 packs · 0 left'), (6, 7, 'Buy 2 packs · 0 left'),
                               (19, 1, 'Buy 1 pack · 0 left'), (20, 8, 'No packs needed · 0 left'),
                               (24, 10, 'No packs needed · 4 left')]:
        find('#home').fill(str(have))
        find('#size').fill(str(size))
        assert find('#folds b').inner_text() == result
        check_width()
    find('#reset').click()
    assert not find('#items input:checked').count()
    assert find('#folds b').inner_text() == 'Buy 2 packs · 6 left'
    assert page.evaluate('localStorage.length === 0 && sessionStorage.length === 0')
    # The trip is counted once, independently of future pack sizes or check marks.
    find('#toggle').press('Enter')
    assert find('#then').input_value() == '10'
    find('#bought').fill('2')
    find('#toggle').press('Space')
    find('#rice').click()
    assert find('#record').is_visible() and '26 for five nights' in find('#record').inner_text()
    assert find('#rice b').inner_text() == '0 more packs · 14 left'
    boxes.first.check()
    boxes.first.uncheck()
    assert find('#bought').input_value() == '2'
    boxes.nth(3).check()
    find('#toggle').click()
    find('#bought').fill('1')
    find('#folds').click()
    assert find('#folds b').inner_text() == '1 more pack · 6 left'
    boxes.first.check()
    find('#size').fill('8')
    assert find('#then').input_value() == '10'
    assert find('.buy').inner_text() == 'Short 4 · 1 more pack of 8 · 4 left'
    assert not boxes.first.is_checked() and boxes.nth(3).is_checked()
    find('#then').fill('0')
    find('#toggle').click()
    assert find('#warning').inner_text() and find('#print').is_disabled()
    assert boxes.first.is_disabled() and 'left' not in find('#items').inner_text()
    find('#clear').click()
    assert find('#folds b').inner_text() == 'Buy 2 packs · 2 left'
    assert boxes.nth(3).is_checked()
    find('#toggle').click()
    assert find('#then').input_value() == '8'
    find('#bought').fill('2')
    find('#rice').click()
    assert find('#rice b').inner_text() == '0 more packs · 10 left'
    find('#reset').click()
    assert find('#past').is_hidden() and not find('#record').inner_text()
    assert find('#folds b').inner_text() == 'Buy 2 packs · 6 left'
    assert not find('#items input:checked').count()
    # Recording the top-up is separate from checking a row or changing the next size.
    find('#toggle').press('Enter')
    find('#bought').fill('1')
    find('#size').fill('8')
    find('#toggle').press('Space')
    boxes.first.check()
    boxes.nth(3).check()
    find('#addSize').press('Enter')
    assert find('#extra:focus').count() and find('#extra').input_value() == '0'
    assert find('#extraSize').input_value() == '8' and boxes.first.is_checked()
    assert '1 more pack of 8' in find('.buy').inner_text()
    find('#extra').fill('1')
    assert not boxes.first.is_checked() and boxes.nth(3).is_checked()
    assert find('#addSize').is_hidden()
    find('#toggle').click()
    assert '1 pack × 10 + 1 pack × 8 = 18 tortillas' in find('#record').inner_text()
    assert find('.buy').inner_text() == 'Short 0 · 0 more packs · 4 left'
    find('#rice').click()
    find('#size').fill('6')
    assert '6 + 18 = 24' in find('#math').inner_text()
    assert find('.buy').inner_text() == 'Short 0 · 0 more packs · 12 left'
    find('#folds').click()
    find('#toggle').click()
    find('#extraSize').fill('0')
    assert find('#print').is_disabled() and boxes.first.is_disabled()
    assert 'left' not in find('.buy').inner_text()
    find('#removeSize').press('Space')
    assert find('#addSize:focus').count() and find('#then').input_value() == '10'
    assert find('.buy').inner_text() == 'Short 4 · 1 more pack of 6 · 2 left'
    assert boxes.nth(3).is_checked()
    find('#addSize').click()
    assert find('#extraSize').input_value() == '6'
    find('#extra').fill('2')
    find('#clear').click()
    assert find('#extra').is_disabled() and not find('#record').inner_text()
    assert boxes.nth(3).is_checked()
    find('#reset').click()
    capture('five-nights')
    print(width, 'five dinners, swap, stock, rounding and list checks OK')

    open_page('index.html')
    capture('home')
    find('a[href="printable.html"]').first.click()
    assert find('form, input[type=radio]').count() == 0
    assert find('a[href^=http]').count() == 0
    assert not find('input:checked').count()
    capture('preview')
    if offline:
        assert 'Open the included PDF' in find('#sample').inner_text()
        find('#sample').click()
        page.wait_for_url('**/eight-ingredients.pdf')
        assert (ROOT / 'eight-ingredients.pdf').read_bytes().startswith(b'%PDF')
        open_page('printable.html')
    else:
        with page.expect_download() as action:
            find('a[download]').click()
        download = action.value
        assert download.suggested_filename == 'eight-ingredients.pdf'
        assert download.path().read_bytes() == (ROOT / 'eight-ingredients.pdf').read_bytes()
    assert find('#cards .food').count() == 8
    assert '$21.45' in find('#bill').inner_text()
    assert '$20.85' in find('#bill').inner_text() and '$0.60' in find('#bill').inner_text()
    assert '4 oz left' in find('#rows label').nth(5).inner_text()
    find('#empty').click()
    assert '$24.15' in find('#bill').inner_text()
    assert '4 count left' in find('#rows label').first.inner_text()
    find('#two').click()
    home, size, price = find('.food').first.locator('input').all()
    size.fill('4')
    price.fill('2.10')
    assert '$22.95' in find('#bill').inner_text()
    assert '$21.30' in find('#bill').inner_text() and '$1.65' in find('#bill').inner_text()
    assert 'Edited price' in find('#rows label').first.inner_text()
    find('#basket').evaluate('el => el.scrollIntoView()')
    capture('sample-prices')
    find('#rows input').first.check()
    page.reload()
    assert find('#rows input').first.is_checked()
    assert '$22.95' in find('#total').inner_text()
    with page.expect_download() as action:
        find('#fileList').click()
    note = action.value.path().read_text(encoding='utf8')
    assert '$22.95' in note and '[x] Pocket pitas' in note
    assert all(t in note for t in find('#rows span').all_inner_texts())
    page.evaluate("""Object.defineProperty(navigator,'clipboard',{value:{
        writeText: async t => {window.testCopy=t}
    }})""")
    find('#copyList').click()
    assert page.evaluate('window.testCopy') == note
    find('#list').evaluate('el => el.scrollIntoView()')
    capture('sample-list')
    for el, invalid in [(price, ''), (price, '-1'), (size, '1.5'), (home, '-1')]:
        before = el.input_value()
        el.fill(invalid)
        assert find('#fileList').is_disabled() and find('#printList').is_disabled()
        assert 'pending' in find('#bill').inner_text() and find('#rows input').count() == 0
        el.fill(before)
    home.fill('10')
    assert '$18.75' in find('#bill').inner_text()
    assert 'Covered' in find('#rows label').first.inner_text()
    assert '2 count left' in find('#rows label').first.inner_text()
    for row, qty in zip(find('.food').all(), [8, 45, 8, 10, 2, 12, 10, 12]):
        row.locator('input').first.fill(str(qty))
    assert 'Whole packs $0.00' in find('#bill').inner_text()
    page.once('dialog', lambda d: d.accept())
    find('#reset').click()
    assert '$21.45' in find('#bill').inner_text()
    assert find('#rows input:checked').count() == 0
    print(width, 'free worksheet, pack changes, coverage, invalid rows and text export OK')

    open_page('feedback.html')
    assert find('form, script').count() == 0
    find('a[href="planner.html?menu=week"]').click()
    assert find('article').count() == 5
    open_page('planner.html')
    find('.printWeek').click()
    assert '$21.45' in find('#bill').inner_text()
    open_page('planner.html')
    assert find('article').count() == 3
    assert find('#count').inner_text() == '10 items left'
    find('#flex').select_option('2')
    find('#accept').click()
    assert find('#count').inner_text() == '7 items left'
    assert '16 tortillas' in find('#stock0').inner_text()
    find('#back').click()
    assert find('#count').inner_text() == '10 items left'
    find('#shopList').click()
    find('#tripItems input').first.check()
    page.reload()
    find('#shopList').click()
    assert find('#tripItems input').first.is_checked()
    assert find('#tripCount').inner_text().startswith('1 of 10')
    find('#tripClose').click()
    assert not find('#stock0 input').first.is_checked()
    open_page('planner.html?menu=week')
    assert find('article').count() == 5
    for people, total in [(2, 10), (6, 30), (4, 20)]:
        find('#people').select_option(str(people))
        assert str(total) + ' tortillas' in find('#stock0').inner_text()
    find('#stock0 input[type=number]').fill('6')
    assert '14 tortillas' in find('#stock0 span').inner_text()
    find('#basketLink').click()
    find('#basket').evaluate("el => el.scrollIntoView()")
    capture('basket')
    assert '$37.36' in find('#basketBill').inner_text()
    assert '$6.14' in find('#basketBill').inner_text()
    tortilla = find('.basketFood').first
    assert '2 packs × 10 tortillas · $5.00' in tortilla.inner_text()
    assert '6 tortillas left' in tortilla.inner_text()
    # 2x10 tortillas, chicken, 3 cheese packs, corn, 2 rice, 3 beans,
    # salsa, pasta, sauce, peas, eggs, peppers.
    expected = sum([500, 650, 840, 170, 420, 330, 270, 190, 200, 180, 360, 240])
    assert find('#basketBill b').inner_text().endswith('$%.2f' % (expected / 100))
    per, price = tortilla.locator('input').all()
    for invalid in ('', '0', '1.5', '-1'):
        per.fill(invalid)
        assert find('#packTrip').is_disabled() and 'pending' in find('#basketBill').inner_text()
    per.fill('7')
    price.fill('1.234')
    assert find('#packTrip').is_disabled()
    price.fill('2.15')
    assert 'No extra' in tortilla.inner_text()
    assert find('#basketBill b').inner_text().endswith('$%.2f' % ((expected - 70) / 100))
    find('#packTrip').click()
    assert '2 packs × 7 tortillas · $4.30' in find('#tripItems').inner_text()
    find('#tripItems input').first.check()
    capture('pack-trip')
    page.reload()
    find('#shopList').click()
    assert find('#tripItems input').first.is_checked()
    assert find('#tripWarning').is_hidden()
    find('#tripClose').click()
    find('#basketLink').click()
    assert price.input_value() == '2.15' and per.input_value() == '7'
    per.fill('8')
    find('#shopList').click()
    assert find('#tripWarning').is_visible()
    assert '$4.30' in find('#tripItems').inner_text()
    find('#tripFinish').click()
    find('#tripClear').click()
    assert find('#stock0 input[type=number]').input_value() == '6'
    print(width, '3/5 menus, swap, undo, pantry, both trips,', expected,
          'cents before edits, pack rounding, invalid sizes and prices OK')

    open_page('planner.html?menu=seven')
    assert '16 tortillas' in find('#stock0').inner_text()
    find('#edit summary').click()
    find('#dish').fill('Family bowls')
    find('#rows input[type=number]').fill('1.25')
    find('#rows input[type=text]').fill('cups diced carrots')
    find('#another').click()
    find('#rows input[type=number]').last.fill('0.25')
    find('#rows input[type=text]').last.fill('Cups diced carrots')
    find('#recipe button.primary').click()
    page.reload()
    find('#basketLink').click()
    assert find('#packTrip').is_disabled()
    row = find('.basketFood').last
    assert '1.5 cups diced carrots' in row.inner_text()
    row.locator('input').first.fill('0.70')
    row.locator('input').last.fill('1.20')
    assert '3 packs' in row.inner_text() and '0.6 cups diced carrots left' in row.inner_text()
    find('#stock12 input[type=number]').fill('0.10')
    assert '2 packs' in row.inner_text() and 'No extra' in row.inner_text()
    find('#people').select_option('6')
    assert '2.25 cups diced carrots' in row.inner_text()
    find('#people').select_option('4')
    for box in find('#items input[type=checkbox]').all():
        box.check()
    assert '$0.00' in find('#basketBill').inner_text() and find('#packTrip').is_disabled()
    find('#stock12 input[type=number]').fill('3')
    assert '1.5 cups diced carrots' in find('#pantryExtra').inner_text()
    open_page('planner.html')
    assert find('#count').inner_text() == '10 items left'
    find('#shopList').click()
    assert find('#tripItems input').first.is_checked()
    open_page('pack-calculator.html?example=tortillas')
    assert '$4.30' in find('#receipt').inner_text()
    find('#stock').fill('4')
    find('#packs button[type=submit]').click()
    assert '$2.50' in find('#receipt').inner_text()
    find('#weightExample').click()
    assert 'lb' in find('#receipt').inner_text()
    print(width, 'custom recipe merging, fractional units, all covered, isolated menus, comparison OK')
    if not offline:
        page.add_init_script("""Object.defineProperty(window, 'localStorage', {
          get(){throw new Error('storage disabled')}
        })""")
        open_page('printable.html')
        assert 'Storage unavailable' in find('#store').inner_text()
        assert '$21.45' in find('#bill').inner_text()
        open_page('planner.html')
        find('#shopList').click()
        assert find('#tripStorage').is_visible()
    ctx.close()
    assert not errors, errors
    print(width, 'offline' if offline else 'localhost', 'PASS with no unexpected requests or page errors')


if __name__ == '__main__':
    with sync_playwright() as api, local_site() as url:
        browser = api.chromium.launch(channel=os.environ.get('BROWSER_CHANNEL'))
        print('Browser', browser.version)
        try:
            exercise(browser, url, False)
            exercise(browser, url, True)
            exercise(browser, ROOT.as_uri() + '/', True, offline=True)
        finally:
            browser.close()
