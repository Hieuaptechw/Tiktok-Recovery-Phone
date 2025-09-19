import requests
import threading
from colorama import Fore
from playwright.sync_api import sync_playwright


def log(msg, color=Fore.WHITE):
    print(color + msg + Fore.RESET)


def start_profile(profile_id: str):
    """Khởi động GPM profile và lấy remote_debugging_address + driver_path"""
    url = f"http://127.0.0.1:19995/api/v3/profiles/start/{profile_id}"
    try:
        response = requests.get(url, timeout=15)
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                remote_addr = data["data"].get("remote_debugging_address")
                driver_path = data["data"].get("driver_path")
                log(f"✅ Profile {profile_id} đã khởi động", Fore.GREEN)
                return remote_addr, driver_path
            else:
                log(f"❌ Lỗi khi khởi động profile {profile_id}: {data.get('message')}", Fore.RED)
        else:
            log(f"❌ HTTP {response.status_code} khi khởi động profile {profile_id}: {response.text}", Fore.RED)
    except requests.exceptions.RequestException as e:
        log(f"❌ Lỗi request khi khởi động profile {profile_id}: {str(e)}", Fore.RED)

    return None, None


class GPMManager:
    def __init__(self):
      
        self._thread_local = threading.local()

    def _get_playwright(self):
        pw = getattr(self._thread_local, "playwright", None)
        if pw is None:
            pw = sync_playwright().start()
            self._thread_local.playwright = pw
        return pw

    def open_profile(self, profile_id: str):
        try:
            remote_debugging_address, driver_path = start_profile(profile_id)
            if not remote_debugging_address:
                raise Exception("Không start được profile")
            resp = requests.get(f"http://{remote_debugging_address}/json/version")
            ws_url = resp.json().get("webSocketDebuggerUrl")
            if not ws_url:
                raise Exception("Không lấy được webSocketDebuggerUrl")
            playwright = self._get_playwright()
            browser = playwright.chromium.connect_over_cdp(ws_url)

            context = browser.contexts[0] if browser.contexts else browser.new_context()
            page = context.pages[0] if context.pages else context.new_page()
            log(f"🚀 Đã kết nối tới profile {profile_id}", Fore.GREEN)
            return page

        except Exception as e:
            log(f"⚠️ Không mở được profile {profile_id}: {e}", Fore.RED)
            return None

    def close_profile(self, profile_id: str) -> bool:
        """Gọi GPM đóng profile theo ID."""
        url = f"http://127.0.0.1:19995/api/v3/profiles/close/{profile_id}"
        try:
            response = requests.get(url, timeout=15)
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    log(f"✅ Đã đóng profile {profile_id}", Fore.GREEN)
                    return True
                else:
                    log(f"❌ Lỗi khi đóng profile {profile_id}: {data.get('message')}", Fore.RED)
            else:
                log(f"❌ HTTP {response.status_code} khi đóng profile {profile_id}: {response.text}", Fore.RED)
        except requests.exceptions.RequestException as e:
            log(f"❌ Lỗi request khi đóng profile {profile_id}: {str(e)}", Fore.RED)
        return False

    def close(self):
        browser_list = getattr(self._thread_local, "browsers", [])
        for b in browser_list:
            try:
                b.close()
            except Exception:
                pass
        pw = getattr(self._thread_local, "playwright", None)
        if pw:
            try:
                pw.stop()
            except Exception:
                pass
