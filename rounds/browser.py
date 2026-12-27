"""browser.py : where the pages are opened. dom(PAGE, W, H) gives the page as the browser has it after its scripts have run. Put the name of your browser here."""
import subprocess, tempfile
BROWSER = 'chromium'
def tmp(): return tempfile.mkdtemp()
def dom(page, w=1280, h=900): return subprocess.run([BROWSER, '--headless', '--disable-gpu', '--virtual-time-budget=20000', f'--window-size={w},{h}', '--dump-dom', 'file://'+page], capture_output=True, text=True, timeout=115).stdout
def real(page, w=1280, h=900): return subprocess.run([BROWSER, '--headless', '--disable-gpu', '--autoplay-policy=no-user-gesture-required', f'--window-size={w},{h}', '--dump-dom', 'file://'+page], capture_output=True, text=True, timeout=115).stdout
