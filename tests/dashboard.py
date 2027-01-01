"""Exercise the production dashboard without fetching live listings."""

import json
import os
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def check_dashboard(page, report):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto("/")
    expect(page.get_by_role("heading", name="Remote data roles")).to_be_visible()
    requests = []
    page.on("request", lambda request: requests.append(request.url))

    for width in (320, 1280):
        page.set_viewport_size({"width": width, "height": 800})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width

    for model, score in report["evaluation"]["scores"].items():
        page.get_by_label("Classifier").select_option(model)
        cells = [str(n) for row in score["confusion"] for n in row]
        expect(page.locator("td")).to_have_text(cells)

    page.get_by_label("Find a skill").fill("unmatched-skill")
    expect(page.get_by_text("No matching skills.", exact=False)).to_be_visible()
    page.get_by_label("Find a skill").clear()

    page.set_viewport_size({"width": 320, "height": 800})
    buttons = page.get_by_role("group", name="Your skills")
    for name in buttons.locator("[aria-pressed]").all_inner_texts():
        button = buttons.get_by_role("button", name=name, exact=True)
        button.press("Space")
        expect(button).to_have_attribute("aria-pressed", "true")
    active = sum(bool(role["skills"]) for role in report["roleSkills"].values())
    expect(page.locator(".gaps strong")).to_have_count(active)
    for coverage in page.locator(".gaps strong").all():
        expect(coverage).to_contain_text("100% coverage")
    reset = buttons.get_by_role("button", name="Clear selection")
    if active:
        reset.click()
    expect(reset).to_be_disabled()

    model = report["browser"]
    if model:
        duties = page.get_by_label("Job responsibilities")
        duties.fill("unrecognizedword")
        expect(page.get_by_text("No weighted words", exact=False)).to_be_visible()
        word = next(term for term, (_, weight) in model["terms"].items() if weight)
        duties.fill(word)
        expect(page.get_by_text(f"Matched words: {word}", exact=False)).to_be_visible()
    else:
        expect(page.get_by_text("Too few examples", exact=False)).to_be_visible()
    assert not requests, requests
    assert not errors, errors


if __name__ == "__main__":
    report = json.loads(Path("web/report.json").read_text(encoding="utf-8"))
    handler = partial(SimpleHTTPRequestHandler, directory="web/dist")
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
            page = browser.new_page(base_url=f"http://127.0.0.1:{server.server_port}")
            check_dashboard(page, report)
            browser.close()
        finally:
            server.shutdown()
