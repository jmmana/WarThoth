"""Browser check against tests/mock-server.mjs. Run after `npm run build`, with Playwright installed."""
import subprocess, sys, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

web = Path(__file__).resolve().parents[1]
shots = Path(sys.argv[1]).resolve()
shots.mkdir(parents=True, exist_ok=True)
base = "http://127.0.0.1:4781"
server = subprocess.Popen(["node", "tests/mock-server.mjs", "4781"], cwd=web, stdout=subprocess.PIPE)
server.stdout.readline()
problems = []


def set_mode(mode):
    urllib.request.urlopen(f"{base}/__mock/{mode}").read()


try:
    with sync_playwright() as play:
        browser = play.chromium.launch()
        for scheme in ("light", "dark"):
            set_mode("normal")
            page = browser.new_page(viewport={"width": 1366, "height": 768}, color_scheme=scheme)
            page.on("console", lambda m: m.type in ("error", "warning") and problems.append(m.text))
            page.on("pageerror", lambda e: problems.append(str(e)))
            page.on("request", lambda r: r.url.startswith((base, "blob:", "data:")) or problems.append(f"external {r.url}"))
            page.goto(f"{base}/start#demo")
            page.get_by_role("table", name="Documentos").wait_for()
            assert page.url == f"{base}/", page.url
            page.wait_for_timeout(500)
            page.screenshot(path=shots / f"inbox-{scheme}.png")
            page.locator("input[type=file]").set_input_files([
                {"name": "nueva.xml", "mimeType": "text/xml", "buffer": b"<a/>"},
                {"name": "roto.pdf", "mimeType": "application/pdf", "buffer": b"x"},
                {"name": "notas.txt", "mimeType": "text/plain", "buffer": b"x"},
                {"name": "fv-servicios.xml", "mimeType": "text/xml", "buffer": b"<a/>"},
            ])
            page.get_by_text("Ya estaba cargado").wait_for()
            page.wait_for_timeout(600)
            page.screenshot(path=shots / f"upload-{scheme}.png")
            page.get_by_role("button", name="Borrar factura-devuelta.pdf").click()
            page.get_by_role("alertdialog").or_(page.get_by_role("dialog")).first.wait_for()
            page.wait_for_timeout(400)
            page.screenshot(path=shots / f"delete-{scheme}.png")
            page.keyboard.press("Escape")
            page.wait_for_timeout(700)
            page.get_by_role("button", name="Borrar factura-devuelta.pdf").click()
            page.get_by_role("button", name="Borrar", exact=True).click()
            page.get_by_role("button", name="Borrar factura-devuelta.pdf").wait_for(state="detached")
            page.get_by_role("button", name="Reintentar imagen-borrosa.jpg").click()
            page.get_by_role("button", name="Reintentar imagen-borrosa.jpg").wait_for(state="detached")
            with page.expect_download():
                page.get_by_text("Exportar aprobadas").click()
            page.get_by_role("button", name="Falló").click()
            page.get_by_role("heading", name="Sin resultados").wait_for()
            page.screenshot(path=shots / f"filter-empty-{scheme}.png")
            page.get_by_role("button", name="Todas").click()
            page.get_by_role("searchbox").fill("papeleria")
            page.wait_for_timeout(700)
            assert page.locator("tbody tr").count() == 1
            page.get_by_role("searchbox").fill("")
            page.wait_for_timeout(700)
            page.get_by_role("button", name="factura-papeleria.pdf", exact=True).focus()
            page.wait_for_timeout(2800)  # live refresh must keep the focus
            assert page.evaluate("document.activeElement.textContent") == "factura-papeleria.pdf"
            page.screenshot(path=shots / f"focus-{scheme}.png")
            page.keyboard.press("Enter")
            page.wait_for_timeout(800)
            page.screenshot(path=shots / f"review-{scheme}.png")
            page.go_back()
            page.get_by_role("table", name="Documentos").wait_for()
            page.close()

        for mode in ("no-reader", "empty", "paged", "error", "expired"):
            set_mode("normal")
            page = browser.new_page(viewport={"width": 1366, "height": 768})
            page.goto(f"{base}/start#demo")
            page.get_by_role("table", name="Documentos").wait_for()
            set_mode(mode)
            page.reload()
            page.wait_for_timeout(1200)
            page.screenshot(path=shots / f"{mode}.png")
            if mode == "paged":
                before = page.locator("tbody tr").count()
                page.get_by_text("Cargar más").click()
                page.wait_for_timeout(600)
                assert page.locator("tbody tr").count() > before
            page.close()
        page = browser.new_page(viewport={"width": 1366, "height": 768})
        page.goto(f"{base}/start#old")
        page.get_by_role("heading", name="El código de entrada ya no sirve").wait_for()
        assert page.url == f"{base}/"
        page.screenshot(path=shots / "expired-code.png")
        browser.close()
finally:
    server.terminate()
print("problems:", *sorted(set(problems)), sep="\n  ")
