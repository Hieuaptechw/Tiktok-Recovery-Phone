import threading
import time
import random

from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QMessageBox
from PyQt6.QtCore import Qt
from datetime import datetime

from .header import HeaderWidget
from .settings_panel import SettingsPanel
from .phone_settings_panel import PhoneSettingsPanel
from .actions_panel import ActionsPanel
from .table_section import TableSection
import os,sys
from pathlib import Path
from core.gpm_manager import GPMManager
from core.phone_api import Otp365, Chaycodeso3,Viotp


from PyQt6.QtGui import QIcon
from pathlib import Path
def resource_path(relative_path):
        """Lấy path đúng khi chạy py hoặc exe"""
        if hasattr(sys, "_MEIPASS"):
            return Path(sys._MEIPASS) / relative_path
        return Path(__file__).resolve().parent / relative_path
class TikTokMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TikTok Account Recovery by HieuSoft (https://hieusoft.id.vn)")
        self.setGeometry(100, 100, 1200, 800)
        project_root = Path(__file__).resolve().parent.parent
        logo_path = project_root / "tik-tok.png"
        self.setWindowIcon(QIcon(str(logo_path)))
        # Manager
        self.gpm = GPMManager()
        self.threads = []
        self.running = False
        self.started_profiles = set()
        
        self.total_runs = 0
        self.success_runs = 0
        self.fail_runs = 0
        self.lock = threading.Lock()

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)

        self.header = HeaderWidget()
        main_layout.addWidget(self.header)

        # Panels
        content_container = QWidget()
        content_layout = QHBoxLayout(content_container)
        content_layout.setSpacing(20)
        content_layout.setContentsMargins(0, 10, 0, 10)

        self.settings_panel = SettingsPanel()
        self.phone_panel = PhoneSettingsPanel()
        self.actions_panel = ActionsPanel()
      

        self.table_section = TableSection()
    
        content_layout.addWidget(self.settings_panel, 1)
        content_layout.addWidget(self.phone_panel, 1)
        content_layout.addWidget(self.actions_panel, 1)

        main_layout.addWidget(content_container)
        main_layout.addWidget(self.table_section, 2)

        # Signals
        self.actions_panel.start_clicked.connect(self.run_profiles)
        self.actions_panel.stop_clicked.connect(self.stop_profiles)
        self.actions_panel.open_clicked.connect(self.open_folder)

        self.apply_styles()

    # ====================== UI HELPERS ======================
    def show_warning(self, title, message):
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setIcon(QMessageBox.Icon.Warning)
        msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)

        # 🎨 CSS cho QMessageBox
        msg_box.setStyleSheet("""
            QMessageBox {
                background-color: #2b2b2b;
                color: #ffffff;
                font-size: 14px;
                font-family: "Segoe UI";
            }
            QMessageBox QLabel {
                color: #f0f0f0;
                font-size: 14px;
            }
            QMessageBox QPushButton {
                background-color: #0078d7;
                color: white;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 13px;
                font-weight: bold;
            }
            QMessageBox QPushButton:hover {
                background-color: #005a9e;
            }
            QMessageBox QPushButton:pressed {
                background-color: #003f6b;
            }
        """)
        msg_box.exec()

    def apply_styles(self):
        try:
            qss_path = resource_path("ui/styles/main.qss")
            with open(qss_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
        except FileNotFoundError:
            print("⚠️ Không tìm thấy file main.qss")

    def get_run_folder(self):
        if getattr(sys, 'frozen', False):
            base_folder = Path(sys.executable).parent
        else:
            base_folder = Path(__file__).parent

        # Tạo thư mục result nếu chưa có
        result_root = base_folder / "result"
        result_root.mkdir(exist_ok=True)

        # Tạo thư mục theo ngày-tháng-năm
        run_folder_name = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        run_folder = result_root / run_folder_name
        run_folder.mkdir(exist_ok=True)
        return run_folder

    # ====================== MAIN LOGIC ======================
    def run_profiles(self):
        password = self.settings_panel.get_password()
        profiles = self.settings_panel.get_profile_ids()
        site = self.phone_panel.get_selected_site()
        carrier = self.phone_panel.get_selected_carrier()
        token = self.phone_panel.get_token()

        # Validate
        if not profiles:
            self.show_warning("Thiếu dữ liệu", "⚠️ Vui lòng nhập Profile ID trước khi chạy!")
            return
        if not token:
            self.show_warning("Thiếu dữ liệu", "⚠️ Vui lòng nhập API Token!")
            return
        if not site:
            self.show_warning("Thiếu dữ liệu", "⚠️ Vui lòng chọn Site!")
            return
        if not carrier:
            self.show_warning("Thiếu dữ liệu", "⚠️ Vui lòng chọn Carrier!")
            return

        self.running = True
        self.actions_panel.status_text.setText(f"Running ({len(profiles)} tasks)")
        self.threads = []

        for profile_id in profiles:
            t = threading.Thread(
                target=self.run_profile_task,
                args=(profile_id, password, site, carrier, token)
            )
            t.daemon = True
            self.threads.append(t)
            t.start()

    def run_profile_task(self, profile_id, password, site, carrier, token):
        carriers = carrier["id"]
        if isinstance(carriers, int):
            carriers = [carriers]

        
        if site["name"] == "365OTP":
            api = Otp365(
                api_key=token,
                base_url=site["base_url"],
                service_id=site["service_id"],
                carriers=carriers
            )
        elif site["name"] == "CHAYCODESO3":
            api = Chaycodeso3(
                api_key=token,
                base_url=site["base_url"],
                service_id=site["service_id"],
                carriers=carriers
            )
        elif site["name"] == "VIOTP":
            api = Viotp(
                api_key=token,
                base_url=site["base_url"],
                service_id=site["service_id"],
                carriers=carriers
            )    
        else:
            print(f"❌ Không hỗ trợ site {site['name']}")
            return

        print(f"🚀 Bắt đầu vòng lặp task với profile {profile_id} ({site['name']})")

        while self.running:
            try:
                with self.lock:
                    self.total_runs += 1
                    self.header.update_stats(self.total_runs, self.success_runs, self.fail_runs)

              
                page = self.gpm.open_profile(profile_id)
                if not page:
                    print(f"❌ Không mở được profile {profile_id}")
                    time.sleep(3)  
                    continue

                page.context.clear_cookies()
                page.evaluate("""
                    () => {
                        localStorage.clear();
                        sessionStorage.clear();
                    }
                """)
                self.show_status(page, "Đang mở TikTok...")
                try:
                    page.goto("https://www.tiktok.com/login/phone/forget-password", 
                            timeout=30000, wait_until="domcontentloaded")
                    page.wait_for_selector("input[name='mobile']", timeout=15000)
                    print(f"✅ Profile {profile_id} đã mở TikTok")
                except Exception as e:
                    print(f"❌ Không tải được trang TikTok: {e}")
                    self.gpm.close_profile(profile_id)
                    with self.lock:
                        self.fail_runs += 1
                        self.header.update_stats(self.total_runs, self.success_runs, self.fail_runs)
                    continue

                # Lấy số điện thoại
                phone, order_id = None,None
                max_phone_retries = 3
                for retry in range(max_phone_retries):
                    if not self.running:
                        break
                    
                    phone, order_id = api.get_phone(api.service_id, api.carriers)
                    if phone:
                        print(f"📱 Nhận số thành công: {phone} (Order ID: {order_id})")
                        self.show_status(page, f"{phone}")
                        break
                    else:
                        self.show_status(page, f"⏳ Chờ số ({retry + 1}/{max_phone_retries})...")
                        time.sleep(3)  # Giảm thời gian chờ giữa các lần thử
                else:
                    print(f"❌ Không lấy được số sau {max_phone_retries} lần thử")
                    self.show_status(page, "❌ Không có số!")
                    self.gpm.close_profile(profile_id)
                    with self.lock:
                        self.fail_runs += 1
                        self.header.update_stats(self.total_runs, self.success_runs, self.fail_runs)
                    continue

           
                self.show_status(page, "Đang nhập số...")
                try:
                    page.fill("input[name='mobile']", phone)
                    time.sleep(1)  # Giảm thời gian chờ
                    page.click("input.tiktok-11to27l-InputContainer")
                    page.click("button[data-e2e='send-code-button']", timeout=10000)
                    time.sleep(2)  # Giảm thời gian chờ
                except Exception as e:
                    print(f"⚠️ Lỗi khi nhập số: {e}")
                    self.gpm.close_profile(profile_id)
                    with self.lock:
                        self.fail_runs += 1
                        self.header.update_stats(self.total_runs, self.success_runs, self.fail_runs)
                    continue

                # Kiểm tra captcha
                captcha_timeout = 30  # Giảm từ 50s xuống 30s
                elapsed = 0
                captcha_found = True
                
                try:
                    # Kiểm tra nhanh hơn bằng cách sử dụng wait_for_selector với timeout ngắn
                    page.wait_for_selector(".TUXModal.captcha-verify-container", timeout=5000)
                except:
                    captcha_found = False
                
                if captcha_found:
                    self.show_status(page, "⚠️ Đang xử lý captcha...")
                    while elapsed < captcha_timeout and self.running:
                        if page.locator(".TUXModal.captcha-verify-container").count() == 0:
                            print("✅ Captcha đã biến mất")
                            self.show_status(page, "✅ Captcha OK")
                            break
                        time.sleep(2)
                        elapsed += 2
                        self.show_status(page, f"⚠️ Captcha ({elapsed}s)")
                    else:
                        print("❌ Captcha timeout")
                        self.show_status(page, "❌ Captcha timeout")
                        self.gpm.close_profile(profile_id)
                        with self.lock:
                            self.fail_runs += 1
                            self.header.update_stats(self.total_runs, self.success_runs, self.fail_runs)
                        continue

                # Kiểm tra lỗi
                try:
                    page.wait_for_selector("span[role='status']", timeout=5000)
                    error_span = page.query_selector("span[role='status']")
                    if error_span:
                        error_text = error_span.inner_text().strip()
                        if error_text:
                            self.show_status(page, f"⚠️ {error_text}")
                            print(f"⚠️ TikTok báo lỗi: {error_text}")
                            self.gpm.close_profile(profile_id)
                            with self.lock:
                                self.fail_runs += 1
                                self.header.update_stats(self.total_runs, self.success_runs, self.fail_runs)
                            continue
                except:
                    pass

             
                self.show_status(page, "Đang chờ mã SMS...")
                code = None
                time.sleep(5)
                code = api.get_code(order_id)
                if code:
                    print(f"📩 Nhận được code: {code}")
                    self.show_status(page, f"📩 Mã nhận được: {code}")
                else:
                    wait_time_total = 60   
                    interval = 2           
                    waited = 0
                    self.show_status(page, f"⏳ Chưa có SMS, đợi tối đa {wait_time_total}s...")

                    while waited < wait_time_total:
                        try:
                            button = page.query_selector("button[data-e2e='send-code-button']")
                            if button and not button.is_disabled():
                            
                                button.click(timeout=8000)
                                print("🔄 Đã bấm gửi lại code")
                                self.show_status(page, "🔄 Đã bấm gửi lại code")
                                time.sleep(5)
                                captcha_timeout = 30  # Giảm từ 50s xuống 30s
                                elapsed = 0
                                captcha_found = True
                                
                                try:
                                    # Kiểm tra nhanh hơn bằng cách sử dụng wait_for_selector với timeout ngắn
                                    page.wait_for_selector(".TUXModal.captcha-verify-container", timeout=5000)
                                except:
                                    captcha_found = False
                                if captcha_found:
                                    self.show_status(page, "⚠️ Đang xử lý captcha...")
                                    while elapsed < captcha_timeout and self.running:
                                        if page.locator(".TUXModal.captcha-verify-container").count() == 0:
                                            print("✅ Captcha đã biến mất")
                                            self.show_status(page, "✅ Captcha OK")
                                            break
                                        time.sleep(2)
                                        elapsed += 2
                                        self.show_status(page, f"⚠️ Captcha ({elapsed}s)")
                                    else:
                                        print("❌ Captcha timeout")
                                        self.show_status(page, "❌ Captcha timeout")
                                        self.gpm.close_profile(profile_id)
                                        with self.lock:
                                            self.fail_runs += 1
                                            self.header.update_stats(self.total_runs, self.success_runs, self.fail_runs)
                                        continue 
                                time.sleep(5)     
                                code = api.get_code(order_id)

                                if code:
                                    input_field = page.query_selector("input.tiktok-11to27l-InputContainer")
                                    if input_field:
                                        input_field.fill(code)  
                                        print(f"✅ Đã nhập code: {code}")
                                        self.show_status(page, f"Đã nhập code: {code}")
                                    else:
                                        print("⚠️ Không tìm thấy input để nhập code")
                                        self.show_status(page, "⚠️ Không tìm thấy input để nhập code")
                                else:
                                    print("⚠️ Vẫn chưa nhận được code sau resend")
                                    self.show_status(page, "⚠️ Chưa nhận được code sau resend")
                                    self.gpm.close_profile(profile_id)
                                    with self.lock:
                                        self.fail_runs += 1
                                        self.header.update_stats(self.total_runs, self.success_runs, self.fail_runs)
                                    continue
                                break  
                        except Exception as e:
                            print(f"⚠️ Lỗi khi kiểm tra hoặc click nút resend: {e}")

                        time.sleep(interval)
                        waited += interval
                    else:
                        print(f"⚠️ Hết thời gian chờ {wait_time_total}s mà nút vẫn disabled hoặc chưa có code")
                        self.show_status(page, f"⚠️ Hết thời gian chờ {wait_time_total}s mà chưa có code")
                        self.gpm.close_profile(profile_id)
                        with self.lock:
                            self.fail_runs += 1
                            self.header.update_stats(self.total_runs, self.success_runs, self.fail_runs)
                        continue
                        

           
                try:
                    self.show_status(page, "Đang đổi mật khẩu...")
                    page.fill("input[type='password']", password, timeout=10000)              
                    page.click("button[type='submit']", timeout=10000)
                    time.sleep(3)
                    try:
                        page.click("button[type='submit']", timeout=10000)
                    except:
                        pass
                    try:
                        page.wait_for_load_state("load") 
                    except:
                        pass
                    try:
                        
                        page.wait_for_selector("span[role='status']", timeout=5000)
                        error_span = page.query_selector("span[role='status']")
                        if error_span:
                            error_text = error_span.inner_text().strip()
                            if error_text:
                                self.show_status(page, f"⚠️ {error_text}")
                                print(f"⚠️ TikTok báo lỗi: {error_text}")
                                self.gpm.close_profile(profile_id)
                                with self.lock:
                                    self.fail_runs += 1
                                    self.header.update_stats(self.total_runs, self.success_runs, self.fail_runs)
                                continue
                    except:
                        pass
                    try:
                        profile_button = page.locator('button[aria-label="Profile"]')
                        profile_button.wait_for(state="visible", timeout=15000)
                        profile_button.click(force=True)
                    except Exception as e:
                        print("Không click được profile:", e)

                    try:
                        page.wait_for_selector('h1[data-e2e="user-title"]', state="visible", timeout=10000)
                        user_uid = page.locator('h1[data-e2e="user-title"]').inner_text()
                    except Exception as e:
                        user_uid = ""
                        print("Không lấy được user_uid:", e)

                    try:
                        page.wait_for_selector('h2[data-e2e="user-subtitle"]', state="visible", timeout=10000)
                        user_name = page.locator('h2[data-e2e="user-subtitle"]').inner_text()
                    except Exception as e:
                        user_name = ""
                        print("Không lấy được user_name:", e)

                    try:
                        page.wait_for_selector('strong[data-e2e="following-count"]', state="visible", timeout=10000)
                        following_count = page.locator('strong[data-e2e="following-count"]').inner_text()
                    except Exception as e:
                        following_count = "0"
                        print("Không lấy được following_count:", e)

                    try:
                        page.wait_for_selector('strong[data-e2e="followers-count"]', state="visible", timeout=10000)
                        followers_count = page.locator('strong[data-e2e="followers-count"]').inner_text()
                    except Exception as e:
                        followers_count = "0"
                        print("Không lấy được followers_count:", e)

                    try:
                        page.wait_for_selector('strong[data-e2e="likes-count"]', state="visible", timeout=10000)
                        likes_count = page.locator('strong[data-e2e="likes-count"]').inner_text()
                    except Exception as e:
                        likes_count = "0"
                        print("Không lấy được likes_count:", e)

                    try:
                        page.goto("https://www.tiktok.com/coin?enter_from=web_main_nav_secondar",
                                timeout=30000, wait_until="domcontentloaded")
                        page.wait_for_selector('span[data-e2e="wallet-coins-balance"]', state="visible", timeout=10000)
                        coin_balance = page.locator('span[data-e2e="wallet-coins-balance"]').inner_text()
                        coin_balance = int(coin_balance)
                    except Exception as e:
                        coin_balance = 0
                        print("Không lấy được coin_balance:", e)

         
                    row_data = [
                        str(self.total_runs),
                        user_name,
                        user_uid,
                        password,
                        phone,
                        followers_count,
                        following_count,
                        likes_count,
                        str(coin_balance),
                    ]

                    try:
                        self.table_section.append_row(row_data)
                        self.save_account_by_followers_following(row_data)
                        with self.lock:
                            self.success_runs += 1
                            self.header.update_stats(self.total_runs, self.success_runs, self.fail_runs)
                    except Exception as e:
                        print("Lỗi khi lưu kết quả:", e)
                        with self.lock:
                            self.fail_runs += 1
                            self.header.update_stats(self.total_runs, self.success_runs, self.fail_runs)

                    
                    self.show_status(page, "✅ Thành công", 3000)
                    time.sleep(2)  
                except Exception as e:
                    print(f"⚠️ Lỗi khi xử lý OTP/mật khẩu: {e}")
                    with self.lock:
                        self.fail_runs += 1
                        self.header.update_stats(self.total_runs, self.success_runs, self.fail_runs)

            except Exception as e:
                print(f"⚠️ Lỗi nghiêm trọng ở profile {profile_id}: {e}")
                with self.lock:
                    self.fail_runs += 1
                    self.header.update_stats(self.total_runs, self.success_runs, self.fail_runs)

            finally:
                if 'page' in locals():
                    self.gpm.close_profile(profile_id)
                print(f"🔄 Đã đóng profile {profile_id}, chuẩn bị chạy lại...")
                time.sleep(2)  

    def stop_profiles(self):
        """Dừng toàn bộ profile"""
        self.running = False
        print("⏹️ Stop pressed. Dừng toàn bộ profiles.")
        self.actions_panel.status_text.setText("Stopped")
        if self.started_profiles:
            for pid in list(self.started_profiles):
                try:
                    self.gpm.close_profile(pid)
                finally:
                    self.started_profiles.discard(pid)

    def save_account_by_followers_following(self, row_data):

        run_folder = self.get_run_folder()
        followers_count = int(row_data[5])  # index 5 là followers_count
        following_count = int(row_data[6])  # index 6 là following_count
        if followers_count +following_count > 0:
            file_name = run_folder / "accounts_lon_hon_0.txt"
        else:
            file_name = run_folder / "accounts_bang_0.txt"

        with open(file_name, "a", encoding="utf-8") as f:
            f.write("|".join(map(str, row_data)) + "\n")

        print(f"💾 Đã lưu account: {row_data[1]} vào {file_name}")

    def open_folder(self):
        # Lấy thư mục runtime hiện tại
        if getattr(sys, 'frozen', False):
            # Khi chạy dưới dạng EXE
            folder_path = Path(sys.executable).parent
        else:
            # Khi chạy dưới dạng script Python
            folder_path = Path(__file__).parent

        print(f"📂 Open Folder pressed: {folder_path}")
        self.actions_panel.status_text.setText(f"Opened folder: {folder_path}")

        # Chỉ dùng trên Windows
        os.startfile(folder_path)
    def show_status(self, page, text: str, duration: int = 55000):
   
        try:
            js_code = f"""
                (function(){{
                    let div = document.getElementById('overlayStatus');
                    if (!div) {{
                        div = document.createElement('div');
                        div.id = 'overlayStatus';
                        div.style.position = 'fixed';
                        div.style.top = '75%';
                        div.style.left = '50%';
                        div.style.transform = 'translate(-50%, -50%)';
                        div.style.padding = '20px 40px';
                        div.style.background = 'rgba(0,0,0,0.7)';
                        div.style.color = '#8f062d';
                        div.style.fontSize = '24px';
                        div.style.fontWeight = 'bold';
                        div.style.borderRadius = '12px';
                        div.style.zIndex = '999999';
                        div.style.pointerEvents = 'none';
                        div.style.textAlign = 'center';
                        document.body.appendChild(div);
                    }}
                    div.innerText = "{text}";
                    
                    // Xóa sau {duration}ms
                    setTimeout(() => {{
                        if (div) div.remove();
                    }}, {duration});
                }})();
            """
            page.evaluate(js_code)
        except Exception as e:
            print(f"⚠️ Không thể show overlay: {e}")

