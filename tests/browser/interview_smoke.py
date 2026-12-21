"""Headless Chromium smoke test; invoked explicitly by CI with Playwright installed."""
from pathlib import Path
import sys
import tempfile

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_interview import renderer, fixture


def run():
    with tempfile.TemporaryDirectory() as td, sync_playwright() as p:
        path = Path(td) / "round.html"
        data = fixture(2)
        data["project_title"] = '</script><img src=x onerror="alert(1)">'
        path.write_text(renderer.render(data), encoding="utf-8")
        browser = p.chromium.launch()
        for width, height in ((1280, 800), (390, 844)):
            page = browser.new_page(viewport={"width":width,"height":height}, accept_downloads=True)
            errors, requests = [], []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("request", lambda req: requests.append(req.url) if req.url.startswith(("http:", "https:")) else None)
            # Exercise iframe-style fallback, and later a successful Clipboard API path.
            page.add_init_script("""Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async()=>{throw Error('blocked')}}}); document.execCommand=(cmd)=>cmd==='copy' && document.activeElement.matches('textarea.copy-buffer') && document.body.contains(document.activeElement);""")
            page.goto(path.as_uri())
            assert page.locator("#title").text_content() == data["project_title"]
            assert page.locator("img").count() == 0
            assert page.locator("#locked-drawer").count() == 1
            assert page.locator("#contradictions").count() == 1
            assert not page.locator('input[name="layout"]').first.is_visible()
            assert page.locator('#mode option[value="acceptance"]').is_disabled()
            page.locator("#next").click()
            assert page.locator("#next").text_content() == "AI decides →"
            page.locator('input[name="mobile"][value="true"]').check()
            page.locator('input[name="layout"][value="Cards"]').wait_for(state="visible")
            page.locator("#back").click()
            assert page.locator('input[name="mobile"][value="true"]').is_checked()
            page.locator("#view").click()
            page.locator('input[name="layout"][value="Cards"]').check()
            assert page.locator('input[name="extras"]').first.is_visible()
            page.locator('input[name="extras"][value="Sync"]').check()
            page.get_by_role("spinbutton", name="Budget?").fill("0")
            assert "Sync requires a budget" in page.locator("#issues").text_content()
            page.locator('input[name="mobile"][value="false"]').check()
            assert not page.locator('input[name="extras"]').first.is_visible()
            assert "Sync requires a budget" not in page.locator("#issues").text_content()
            assert "Extras?" not in page.locator("#preview").input_value()
            page.locator('input[name="mobile"][value="true"]').check()
            page.locator('[data-clear="layout"]').click()
            assert not page.locator('input[name="extras"]').first.is_visible()
            assert "Let AI Decide" in page.locator("#preview").input_value()
            page.locator('input[name="layout"][value="Cards"]').check()
            assert page.locator('input[name="extras"]').first.is_visible()
            page.locator('input[name="extras"][value="Sync"]').uncheck()
            page.locator('input[name="extras"][value="Export"]').check()
            page.locator('input[name="extras"][value=""]').check()
            assert "Incomplete Other: Extras?" in page.locator("#issues").text_content()
            assert 'selected so far: ["Export"]' in page.locator("#preview").input_value()
            page.get_by_role("textbox", name="Other: Extras?").fill("Custom extra")
            assert "Incomplete Other: Extras?" not in page.locator("#issues").text_content()
            assert '["Export","Custom extra"]' in page.locator("#preview").input_value()
            page.locator('input[name="layout"][value=""]').check()
            page.get_by_role("textbox", name="Other: Layout?").fill("Custom")
            assert '"Custom"' in page.locator("#preview").input_value()
            page.locator("#contradictions").get_by_role("button", name="A: Local").click()
            page.get_by_role("button", name="Use displayed value").click()
            page.get_by_role("textbox", name="Notes?").fill("Line one\nLine two")
            page.get_by_role("textbox", name="Name?", exact=True).fill("Test")
            assert not page.locator('#mode option[value="acceptance"]').is_disabled()
            page.locator("#mode").select_option("acceptance")
            prompt = page.locator("#preview").input_value()
            assert "Final Acceptance Specification & Master Execution Prompt" in prompt
            assert "Do not execute" in prompt and "(`budget`): 0" in prompt
            page.get_by_role("button", name="Copy Prompt").click()
            assert page.locator("#copy-status").text_content() == "Copied!"
            page.evaluate("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async(v)=>{window.copied=v}}})")
            page.get_by_role("button", name="Copy Prompt").click()
            page.wait_for_function("window.copied !== undefined")
            assert page.evaluate("window.copied") == prompt
            with page.expect_download() as download:
                page.get_by_role("button", name="Download .md").click()
            assert download.value.suggested_filename == "interview-round-2.md"
            assert Path(download.value.path()).read_text(encoding="utf-8") == prompt
            page.locator('input[name="layout"][value="Cards"]').check()
            page.get_by_role("spinbutton", name="Budget?").fill("")
            page.locator('input[name="extras"][value="Sync"]').check()
            page.get_by_role("spinbutton", name="Budget?").fill("0")
            assert page.locator("#mode").input_value() == "refinement"
            page.locator("#override").check()
            page.locator("#mode").select_option("acceptance")
            assert "Early override: requested" in page.locator("#preview").input_value()
            page.locator("#view").click()
            page.locator("#done").click()
            assert page.locator("#handoff").is_visible()
            page.evaluate("document.execCommand=()=>false; Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async()=>{throw Error('blocked')}}})")
            page.get_by_role("button", name="Copy Prompt").click()
            assert page.locator(".preview-box").get_attribute("open") is not None
            assert page.evaluate("document.activeElement.id") == "preview"
            page.locator("#theme").click()
            assert page.locator("html").get_attribute("data-theme") == "dark"
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert not errors, errors
            assert not requests, requests
            page.close()
        browser.close()
    print("Interview Chromium smoke: desktop and 390x844 PASS")


if __name__ == "__main__":
    run()
