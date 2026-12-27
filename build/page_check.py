import glob,os,pathlib
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).parent.parent
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=sorted(glob.glob(os.path.expanduser("~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell")))[-1])
    for name,w,h in (("page",1280,900),("phone",390,844)):
        g=b.new_page(viewport={"width":w,"height":h}); errs=[]; g.on("pageerror",lambda e:errs.append(str(e))); g.on("console",lambda m:m.type=="error" and errs.append(m.text))
        g.goto(f"file://{root}/dist/index.html"); g.wait_for_timeout(1500); a=g.evaluate("text.value"); g.wait_for_timeout(700); assert g.evaluate("text.value")!="" 
        g.click("#text"); empty=g.evaluate("text.value"); g.keyboard.type("gue marah banget. ah anjing lu",delay=5); g.wait_for_timeout(300)
        v=g.evaluate("text.value"); size=g.evaluate("text.style.fontSize"); lines=g.evaluate("Math.round(text.scrollHeight/(parseFloat(text.style.fontSize)*1.42))"); g.wait_for_timeout(2500)
        assert g.evaluate("text.value")==v, "demo must not type over the user"
        g.screenshot(path=f"build/{name}.png",full_page=name=="page")
        g.click("text=Clear"); c=g.evaluate("[text.value, document.activeElement.id]"); g.click(".pair >> nth=1"); d=g.evaluate("text.value"); g.click("#reveal"); r=g.evaluate("text.className")
        print(name,"demo:",a,"| on click:",repr(empty),"| typed:",v,size,lines,"line |",c,d,r,"| errors",errs,"| sideways",g.evaluate("document.documentElement.scrollWidth>innerWidth"))
