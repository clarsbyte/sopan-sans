import glob,os,pathlib
from playwright.sync_api import sync_playwright
root=pathlib.Path.cwd()
clean="gue lagi makan nasi goreng enak banget cuy. we went to the market and bought some fruit for the trip. "
d1="kok gitu anjir. what the fuck is going on. "
cases={"chat 90 chars, 2 swears":(clean+d1)[-90:],"1100 chars, 0 swears":clean*11,"1100 chars, 4 swears":(clean*4+d1)*2+clean*2,"1160 chars, 36 swears":"gue lagi makan babi guling enak banget anjir. what the fuck is going on, i lost my fucking keys. "*12}
html=f"""<meta charset=utf-8><style>@font-face{{font-family:S;src:url(file://{root}/dist/SopanSans.woff2)}}textarea{{font:20px S;width:600px;height:400px}}</style><textarea id=p></textarea>"""
(root/"build/perf.html").write_text(html)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=glob.glob(os.path.expanduser("~/Library/Caches/ms-playwright/chromium_headless_shell-1234/*/chrome-headless-shell"))[0]);g=b.new_page()
    g.goto(f"file://{root}/build/perf.html");g.evaluate("document.fonts.load('20px S')")
    for n,t in cases.items():
        g.fill("#p",t);g.focus("#p");g.wait_for_timeout(200)
        r=g.evaluate("""()=>{const o=[];const t=document.querySelector('#p');t.setSelectionRange(1e6,1e6);for(let i=0;i<15;i++){const a=performance.now();document.execCommand('insertText',false,i%2?'a':' ');t.scrollHeight;o.push(performance.now()-a)}return o.sort((a,b)=>a-b)}""")
        print(f"{n}: {r[7]:.1f} ms per keystroke")
    b.close()
