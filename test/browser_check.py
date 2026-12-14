"""Run from the repository root with python test/browser_check.py."""
import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class LocalSite(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, *args):
        pass


def check(page, base, jobs):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda req: errors.append(req.url) if not req.url.startswith(base) else None)
    page.goto(base)
    expect(page.locator("h1")).to_have_text("Seshu Battu")
    expect(page.locator("#hobbies section h3")).to_have_text(
        ["Photography ↗", "Travel", "Real estate", "Investments"])
    expect(page.get_by_role("link", name="Photography")).to_have_attribute("target", "_blank")
    expect(page.get_by_role("link", name="Photography")).to_have_attribute(
        "href", "https://www.flickr.com/photos/113460363@N07/")
    about, hobbies, links = [page.locator(selector).bounding_box()
                             for selector in ("#about", "#hobbies", "#links")]
    if page.viewport_size["width"] > 820:
        assert about["x"] < hobbies["x"] == links["x"]
        assert about["y"] == hobbies["y"] < links["y"]
    else:
        assert about["y"] < hobbies["y"] < links["y"]
    expect(page.locator("#internships")).to_contain_text("Coming soon")
    expect(page.locator("#links a")).to_have_count(2)
    expect(page.locator(".hero img, #projects, #matches")).to_have_count(0)
    expect(page.locator("#links a[aria-label] svg")).to_have_count(2)
    expect(page.locator('a[href="jobs/"]')).to_have_count(1)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    for link in page.locator('nav a[href^="#"]').all():
        link.click()
        expect(page.locator(link.get_attribute("href"))).to_be_in_viewport()

    page.locator('nav a[href="jobs/"]').click()
    expect(page).to_have_url(base + "jobs/")
    page.locator(".boards summary").click()
    expect(page.locator(".boards a")).to_have_count(7)
    expect(page.locator(".boards a").first).to_be_visible()
    cards = page.locator("#results article")
    expect(cards).to_have_count(len(jobs))
    expect(page.locator(".explanation")).to_have_text([j["explanation"] for j in jobs])
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator("#search").fill("no-such-role-93854")
    expect(cards).to_have_count(0)
    expect(page.locator("#status")).to_contain_text("No openings")
    page.locator("#search").fill(jobs[0]["company"])
    expect(cards.first).to_contain_text(jobs[0]["company"])
    page.locator("#search").fill("")
    page.locator("#score").select_option("85")
    expect(cards).to_have_count(sum(j["score"] >= 85 for j in jobs))
    page.locator("#score").select_option("0")
    page.locator("#region").select_option("US remote")
    expect(cards).to_have_count(sum(j["region"] == "US remote" for j in jobs))
    page.locator("#region").select_option("")
    page.locator("#floor").check()
    expect(cards).to_have_count(sum(j["low"] >= 200000 for j in jobs))
    page.locator("nav a").click()
    expect(page).to_have_url(base)
    assert not errors, errors


def main():
    jobs = json.loads((ROOT / "jobs/jobs.json").read_bytes())["jobs"]
    if not jobs:
        raise ValueError("Browser checks require at least one saved job.")
    with ThreadingHTTPServer(("127.0.0.1", 0), LocalSite) as server, sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge")
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            for width in (390, 768, 1440):
                page = browser.new_page(viewport={"width": width, "height": 900})
                check(page, f"http://127.0.0.1:{server.server_port}/", jobs)
                page.close()
                print(f"PASS at {width}px with {len(jobs)} local jobs")
        finally:
            server.shutdown()
            browser.close()


if __name__ == "__main__":
    main()
