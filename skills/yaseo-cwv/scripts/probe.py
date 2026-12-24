"""Repeat a local test on an authorized, disposable preview at localhost.
Requires Python Playwright + Chromium. No login, third-party network or form submission.
"""
from pathlib import Path
from urllib.parse import urlsplit
from hashlib import sha256
import argparse
from language import MESSAGES
import re
from metrics import address, parse
from fetch import save


def preview(url):
    clean = address(url)
    p = urlsplit(url)
    if p.hostname not in ("localhost","127.0.0.1","::1") or p.query or p.fragment:
        raise ValueError("Use a local preview on localhost without URL parameters.")
    return clean


def check_button(selector):
    if selector and not re.fullmatch(r"[.#][a-zA-Z][\w-]{0,60}", selector, re.ASCII):
        raise ValueError("Use a single #id or .class for a local button.")


def capture(opt):
    from playwright.sync_api import sync_playwright
    url=preview(opt.url)
    check_button(opt.click)
    origin=address(url,True)
    mobile=opt.device=="mobile"
    width,height=(390,844) if mobile else (1366,800)
    data=[]
    blocked=0
    script=Path(__file__).with_name("observe.js").read_text(encoding="utf-8")
    def allow(route):
        nonlocal blocked
        request=route.request
        try:
            ok=(request.method in ("GET","HEAD") and address(request.url,True)==origin)
        except ValueError:
            ok=False
        if ok:
            route.continue_()
        else:
            blocked+=1
            route.abort()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        try:
            desc=f"Chromium {browser.version} / {width}x{height} / {opt.wait_ms}ms / "
            desc+=sha256((opt.click or "load").encode()).hexdigest()[:10]
            for _ in range(opt.runs):
                ctx=browser.new_context(viewport={"width":width,"height":height},is_mobile=mobile,
                                        has_touch=mobile,service_workers="block",accept_downloads=False)
                try:
                    ctx.route("**/*",allow)
                    ctx.route_web_socket("**/*",lambda ws:ws.close())
                    ctx.add_init_script(script=script)
                    pg=ctx.new_page()
                    response=pg.goto(url,wait_until="load",timeout=30000)
                    if not response or response.status!=200 or pg.url!=url:
                        raise ValueError("Expected HTTP 200 without a URL change. Use the final URL.")
                    pg.wait_for_timeout(opt.wait_ms)
                    if opt.click:
                        button=pg.locator("button"+opt.click)
                        if button.count()!=1 or not button.evaluate(
                            "el => el.type === 'button' && el.form === null && !el.closest('a,form')"):
                            raise ValueError("Choose a single neutral button of type button outside any form.")
                        if mobile:
                            button.tap(timeout=3000)
                        else:
                            button.click(timeout=3000)
                        pg.wait_for_timeout(1200)
                    if pg.url!=url or len(ctx.pages)!=1:
                        raise ValueError("A new page or navigation interrupted the measurement.")
                    raw=pg.evaluate("() => window.__yaSeoReport()")
                    if not isinstance(raw,dict) or not raw.get("lcp_ms"):
                        raise ValueError("No LCP observation. Check rendering and the observation window.")
                    keep={"ttfb_ms","lcp_ms","cls","longest_task_ms","element","priority","shifted",
                          "loading","breakdown_ms","interaction_ms","interaction_target","event"}
                    data.append({k:v for k,v in raw.items() if k in keep})
                finally:
                    ctx.close()
        finally:
            browser.close()
    notes=[MESSAGES["probe"][0],
           MESSAGES["blocked"][0].format(n=blocked)]
    if opt.click:
        notes.append(MESSAGES["button"][0])
    result=dict(yaseo=1,url=url,device=opt.device,lab=dict(profile=desc,runs=data),notes=notes)
    parse(result)
    return result


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("url")
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--runs",type=int,choices=range(1,10),default=3)
    cli.add_argument("--wait-ms",type=int,default=3000)
    cli.add_argument("--device",choices=("desktop","mobile"),default="mobile")
    cli.add_argument("--click",help="optional #id or .class for a verified neutral button")
    opt=cli.parse_args()
    if not 1000<=opt.wait_ms<=30000 or opt.out.exists():
        cli.error("Use a new file and a wait time of 1000 to 30000 ms.")
    try:
        save(capture(opt),opt.out)
        print(opt.out)
    except ImportError:
        cli.error("Playwright >= 1.48 and Chromium are required.")
    except ValueError as exc:
        cli.error(str(exc))
    except Exception as exc:
        cli.error("Measurement failed ("+type(exc).__name__+"). Check Playwright, Chromium and the local server.")
