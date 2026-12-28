"""Cross-platform Chrome/Edge discovery for Playwright scripts."""
import os, shutil, sys


def find_chrome(explicit=None):
    """Return an executable path for Chrome, Chromium, or Edge, or None if not found."""
    if explicit:
        return explicit
    env = os.environ.get('CHROME_PATH')
    if env and os.path.isfile(env):
        return env
    for name in ('google-chrome', 'chromium', 'chromium-browser', 'chrome', 'msedge'):
        found = shutil.which(name)
        if found:
            return found
    candidates = [
        '/usr/bin/google-chrome',
        '/usr/bin/chromium',
        '/usr/bin/chromium-browser',
        '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
        '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    ]
    if sys.platform == 'win32':
        for root in (os.environ.get('PROGRAMFILES', r'C:\Program Files'),
                     os.environ.get('PROGRAMFILES(X86)', r'C:\Program Files (x86)'),
                     os.environ.get('LOCALAPPDATA', '')):
            if not root:
                continue
            candidates.extend([
                os.path.join(root, 'Google', 'Chrome', 'Application', 'chrome.exe'),
                os.path.join(root, 'Microsoft', 'Edge', 'Application', 'msedge.exe'),
                os.path.join(root, 'Chromium', 'Application', 'chrome.exe'),
            ])
    for p in candidates:
        if os.path.isfile(p):
            return p
    return None
