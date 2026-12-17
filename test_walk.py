"""Regression for fast hardware events across both motion preferences."""
from test_game import GAME, sync_playwright, shutil

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium'))
    for reduced in ['no-preference','reduce']:
        pg=browser.new_page(reduced_motion=reduced)
        pg.clock.install()
        pg.set_content(GAME)
        pg.wait_for_function('ready')
        pg.clock.pause_at(pg.evaluate("Date.now()+1000")/1000)
        for key in ['Enter','Enter','q']:pg.keyboard.press(key)
        origin=pg.evaluate("x")
        for _ in range(6):pg.keyboard.press('d')
        assert pg.evaluate('x')==origin+1
        if reduced=='no-preference':
            assert pg.evaluate("move.u===project(x-1,y)[0]")
        pg.clock.run_for(130)
        assert pg.evaluate('x')==origin+1
        pg.clock.run_for(420)
        assert pg.evaluate('x')==origin+2 and pg.evaluate('!move && !turn')
        pg.keyboard.press('d')
        pg.keyboard.press('a')
        pg.clock.run_for(350)
        assert pg.evaluate('x')==origin+2
        pg.keyboard.press('d')
        pg.keyboard.press('d')
        pg.keyboard.press('Escape')
        pg.keyboard.press('Escape')
        pg.clock.run_for(400)
        assert pg.evaluate('x')==origin+3
        for _ in range(2):
            pg.keyboard.press('d')
            pg.clock.run_for(600)
        # Reach A with a fast step + use. Wait until the foot lands to enter.
        pg.keyboard.press('d')
        pg.keyboard.press('Enter')
        assert pg.evaluate('room.id===1 && x===8 && useNext')
        pg.clock.run_for(220)
        assert pg.evaluate('room.id===101 && !turn && !useNext')
        pg.close()
    browser.close()
    print('Rapid taps, queued reversal, pause and reduced motion passed.')
