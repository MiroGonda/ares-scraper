from playwright.sync_api import sync_playwright

p = sync_playwright().start()
browser = p.chromium.launch()
print("Browser launched successfully!")
browser.close()
p.stop()
