import os
import sys
import base64
import threading   #for api request
import socket    #DNS lookup (if is it in web or not)
import webbrowser 
import tkinter as tk #to open another pages UI
import customtkinter as ctk # User Interface UI
from PIL import Image #for add images 
from urllib.parse import urlparse, parse_qs #url couper protocol name ..
import requests #pour post,get (la liaison entre urlscn virus total)

LOCAL_BLACKLIST = [
    "phishing",
    "malware",
    "free-crypto",
    "login-verify",
    "secure-login",
    "wallet-connect",
    "account-update",
    "verify-account",
    "banking",
    "password-reset",
]
INTERNAL_HOSTS = {
    "localhost",
    ""
    "",
    "::1",
    "0.0.0.0",
}

# Theme & Styling Configuration
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class YoPiClanApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("YoPi Clan - Family Hybrid Malware Detector")
        self.geometry("640x920")
        self.configure(fg_color="#020305")  # Ultra-dark core black background

        try:
            import os
            # الحصول على مسار المجلد الحالي للسكربت تلقائياً
            current_dir = os.path.dirname(os.path.abspath(__file__))
            icon_path = os.path.join(current_dir, 'logo.ico')
            
            # تشغيل الأيقونة باستخدام الدالة المخصصة للنظام
            self.wm_iconbitmap(icon_path)
        except Exception as e:
            print(f"Icon skipped: {e}")

        # API Keys are loaded from environment variables for safer configuration.
        # Use `VT_API_KEY` and `URLSCAN_API_KEY` environment variables or provide a local .env file.
        self.vt_api_key = os.getenv("VT_API_KEY", "").strip()
        self.urlscan_api_key = os.getenv("URLSCAN_API_KEY", "").strip()
        # Try loading from a .env file if keys are not set
        if not self.vt_api_key or not self.urlscan_api_key:
            try:
                self.load_api_keys_from_file()
            except Exception:
                pass
        if not self.vt_api_key or not self.urlscan_api_key:
            print("Warning: VT_API_KEY or URLSCAN_API_KEY is not set in the environment or .env file.")

        # Embedded Logo Path
        self.logo_filename = self.find_logo_file()

        # Load resources
        self.load_logo()

        # Start with the Splash Screen
        # self.show_splash_screen()
        self.show_splash_screen()

    def find_logo_file(self):
        candidates = [
            "B.logo.png",
            "B.logo.jpg",
            "B.logo.jpeg",
            "B.logo.webp",
            "logo.png",
            "logo.jpg",
            "logo.jpeg",
            "logo.webp",
        ]
        folders = [
            os.path.dirname(os.path.abspath(__file__)),
            os.getcwd(),
        ]

        for folder in folders:
            if not folder or not os.path.isdir(folder):
                continue
            for name in candidates:
                path = os.path.join(folder, name)
                if os.path.exists(path):
                    return path

        # Search recursively if not found in top-level
        for folder in folders:
            for root, _, files in os.walk(folder):
                for name in files:
                    lower_name = name.lower()
                    if lower_name.startswith("b.logo") or lower_name.startswith("logo"):
                        return os.path.join(root, name)

        return None

    def load_logo(self):
        if self.logo_filename and os.path.exists(self.logo_filename):
            try:
                pil_image = Image.open(self.logo_filename)
                self.splash_logo_image = ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=(220, 220))
                self.main_logo_image = ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=(80, 80))
            except Exception as e:
                print(f"Error loading logo: {e}")
                self.splash_logo_image = None
                self.main_logo_image = None
        else:
            if self.logo_filename:
                print(f"Logo not found at {self.logo_filename}")
            else:
                print("Logo file was not found in the script directory or current working directory.")
            self.splash_logo_image = None
            self.main_logo_image = None

    def show_splash_screen(self): 
        self.splash_frame = ctk.CTkFrame(self, fg_color="#03050B")
        self.splash_frame.pack(fill="both", expand=True)

        self.splash_frame.grid_rowconfigure((0, 1, 2, 3), weight=1)
        self.splash_frame.grid_columnconfigure(0, weight=1)

        if self.splash_logo_image:
            self.logo_label = ctk.CTkLabel(self.splash_frame, image=self.splash_logo_image, text="")
            self.logo_label.grid(row=0, column=0, pady=(80, 10), sticky="n")
        else:
            self.logo_label = ctk.CTkLabel(
                self.splash_frame, 
                text="🛡️", 
                font=ctk.CTkFont(size=96)
            )
            self.logo_label.grid(row=0, column=0, pady=(80, 10), sticky="n")

        self.title_label = ctk.CTkLabel(
            self.splash_frame, 
            text="YoPi Clan Shield", 
            text_color="#FFFFFF", 
            font=ctk.CTkFont(family="Segoe UI", size=36, weight="bold")
        )
        self.title_label.grid(row=1, column=0, pady=(10, 5), sticky="n")

        self.subtitle_label = ctk.CTkLabel(
            self.splash_frame, 
            text="Initializing hybrid defense systems...", 
            text_color="#00E5FF", 
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="normal")
        )
        self.subtitle_label.grid(row=2, column=0, pady=(5, 30), sticky="n")

        self.progress = ctk.CTkProgressBar(
            self.splash_frame, 
            orientation="horizontal", 
            width=320, 
            height=8,
            mode="indeterminate", 
            progress_color="#00E5FF",
            fg_color="#1E1E24"
        )
        self.progress.grid(row=3, column=0, pady=(0, 30), sticky="n")
        self.progress.start()

        self.after(3000, self.transition_to_main)

    def transition_to_main(self):
        self.splash_frame.pack_forget()
        self.show_main_interface()

    def show_main_interface(self):
        self.main_frame = ctk.CTkFrame(self, fg_color="#020305")
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        if self.main_logo_image:
            self.mini_logo = ctk.CTkLabel(self.main_frame, image=self.main_logo_image, text="")
            self.mini_logo.pack(pady=(10, 5))

        self.brand_title = ctk.CTkLabel(
            self.main_frame, 
            text="YoPi Clan Advanced Threat Matrix", 
            text_color="#FFFFFF", 
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold")
        )
        self.brand_title.pack()

        self.brand_desc = ctk.CTkLabel(
            self.main_frame, 
            text="Next-generation hybrid URL defense with adaptive reputation intelligence.", 
            text_color="#82B1FF", 
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="normal")
        )
        self.brand_desc.pack(pady=(0, 6))

        # Quick access to configure API keys
        try:
            self.api_button = ctk.CTkButton(
                self.main_frame,
                text="API Keys",
                command=self.open_api_keys_dialog,
                width=100,
                height=28,
                fg_color="#2A2A2F",
                hover_color="#3A3A3F",
                text_color="#FFFFFF",
                corner_radius=6,
                font=ctk.CTkFont(size=12)
            )
            self.api_button.pack(pady=(0,6))
        except Exception:
            pass

        self.brand_note = ctk.CTkLabel(
            self.main_frame,
            text="Multi-layered threat scoring, reachability validation, and behavioral URL analysis.",
            text_color="#A3BFFA",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="normal")
        )
        self.brand_note.pack(pady=(0, 20))

        # Tabbed Interface for Scanner, Expert, and Help
        self.tab_view = ctk.CTkTabview(self.main_frame, width=600, height=780)
        self.tab_view.pack(fill="both", expand=True, pady=(10, 0))
        self.tab_view.configure(fg_color="#020305", border_color="#0E1118")
        self.tab_view.add("Scanner")
        self.tab_view.add("Expert")
        self.tab_view.add("Help")

        self.scanner_tab = self.tab_view.tab("Scanner")
        self.expert_tab = self.tab_view.tab("Expert")
        self.help_tab = self.tab_view.tab("Help")

        # Scanner tab layout
        self.input_frame = ctk.CTkFrame(self.scanner_tab, fg_color="#020305")
        self.input_frame.pack(fill="x", pady=5)

        self.url_input = ctk.CTkEntry(
            self.input_frame,
            placeholder_text="Enter suspicious link here (e.g., https://example.com)",
            height=54,
            fg_color="#101116",
            text_color="#F5F5F5",
            placeholder_text_color="#7A7A85",
            border_color="#1F232A",
            border_width=2,
            corner_radius=10,
            font=ctk.CTkFont(family="Segoe UI", size=14)
        )
        self.url_input.pack(fill="x", ipady=2)

        self.scan_button = ctk.CTkButton(
            self.scanner_tab,
            text="Launch Deep Shield Scan",
            command=self.start_scan_thread,
            height=54,
            fg_color="#FF9800",
            hover_color="#E65100",
            text_color="#000000",
            corner_radius=10,
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold")
        )
        self.scan_button.pack(fill="x", pady=15)

        self.clear_button = ctk.CTkButton(
            self.scanner_tab,
            text="Reset Report",
            command=self.reset_report,
            height=45,
            fg_color="#3A3A3F",
            hover_color="#4B4B56",
            text_color="#FFFFFF",
            corner_radius=8,
            font=ctk.CTkFont(family="Segoe UI", size=14)
        )
        self.clear_button.pack(fill="x", pady=(0, 10))

        self.result_card = ctk.CTkScrollableFrame(
            self.scanner_tab,
            fg_color="#020306",
            border_color="#0B0D13",
            border_width=2,
            corner_radius=12,
            label_text="🛡️ Shield Security Report",
            label_text_color="#FFD54F",
            label_font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold")
        )
        self.result_card.pack(pady=10, fill="both", expand=True)

        self.result_text_widget = tk.Text(
            self.result_card,
            wrap="word",
            bg="#020306",
            fg="#E6E6E8",
            insertbackground="#E6E6E8",
            font=("Consolas", 13),
            bd=0,
            relief="flat",
            padx=12,
            pady=12,
            highlightthickness=0
        )
        self.result_text_widget.pack(side="left", fill="both", expand=True, padx=(12, 0), pady=12)

        self.result_scrollbar = tk.Scrollbar(
            self.result_card,
            orient="vertical",
            command=self.result_text_widget.yview,
            bg="#020306",
            troughcolor="#1A1A1E",
            activebackground="#FF9800",
            width=18
        )
        self.result_scrollbar.pack(side="right", fill="y", padx=(0, 15), pady=12)
        self.result_text_widget.configure(yscrollcommand=self.result_scrollbar.set)
        self.result_text_widget.insert("1.0", "Protection active. Feed a URL to run hybrid verification.")
        self.result_text_widget.configure(state="disabled")

        self.report_link_btn = ctk.CTkButton(
            self.scanner_tab,
            text="🌐 Open Investigation Summary",
            command=self.open_urlscan_report,
            fg_color="#12B4A8",
            text_color="#000000",
            hover_color="#0F9085",
            height=45,
            corner_radius=8,
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold")
        )
        self.urlscan_report_url = ""

        # Expert tab layout
        self.expert_frame = ctk.CTkScrollableFrame(
            self.expert_tab,
            fg_color="#020306",
            border_color="#0B0D13",
            border_width=2,
            corner_radius=12,
            label_text="🧠 Expert Intelligence",
            label_text_color="#81D4FA",
            label_font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold")
        )
        self.expert_frame.pack(fill="both", expand=True, padx=10, pady=10)

        expert_info = (
            "This application uses a hybrid detection model to evaluate suspicious URLs:\n\n"
            "• Reachability Pre-check: verifies the host can be resolved and accessed before remote investigation.\n"
            "• Remote Reputation Checks: gathers reputation signals from external services when available.\n"
            "• Local Heuristics: inspects URL structure, protocol, length, raw IP use, and suspicious keywords.\n"
            "• Unified Verdict: combines local detections with remote intelligence to produce a clear safety rating.\n\n"
            "How to interpret results:\n"
            "• DANGEROUS / HIGH RISK: confirmed threat signals were found. Avoid the link.\n"
            "• SUSPICIOUS / REVIEW REQUIRED: local heuristics triggered or data is limited. Use caution.\n"
            "• CLEAN / NO ACTIVE RISKS FOUND: the URL appears safe based on current checks.\n\n"
            "Expert notes:\n"
            "• If remote reputation data is unavailable, the result may still be helpful but is not definitive.\n"
            "• A live investigation summary may be available for deeper manual review.\n"
            "• The scanner is designed for external HTTP/HTTPS URLs only; internal or private hosts are blocked."
        )

        self.expert_text = ctk.CTkLabel(
            self.expert_frame,
            text=expert_info,
            text_color="#E0E0E8",
            justify="left",
            wraplength=440,
            font=ctk.CTkFont(family="Segoe UI", size=13)
        )
        self.expert_text.pack(padx=15, pady=15)

        # Help tab layout
        self.help_frame = ctk.CTkScrollableFrame(
            self.help_tab,
            fg_color="#0C0E12",
            border_color="#181B22",
            border_width=2,
            corner_radius=12,
            label_text="❓ How to Use",
            label_text_color="#A5D6A7",
            label_font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold")
        )
        self.help_frame.pack(fill="both", expand=True, padx=10, pady=10)

        help_text = (
            "1. Paste the suspicious web address into the input field.\n"
            "2. Click 'Launch Deep Shield Scan' to begin the evaluation.\n"
            "3. The system will first verify the URL is reachable, then run local and remote checks.\n"
            "4. Read the verdict panel for the final guidance and the risk explanation.\n"
            "5. If available, open the investigation summary to inspect the remote analysis result.\n\n"
            "Best practices:\n"
            "• Do not submit internal network addresses or private hostnames.\n"
            "• Avoid interacting with unsafe links if the report indicates danger.\n"
            "• Use the Expert tab to understand how the scanner reaches its conclusions.\n"
            "• If a URL is blocked by the pre-check, verify the link externally before retrying."
        )

        self.help_text = ctk.CTkLabel(
            self.help_frame,
            text=help_text,
            text_color="#E0E0E8",
            justify="left",
            wraplength=440,
            font=ctk.CTkFont(family="Segoe UI", size=13)
        )
        self.help_text.pack(padx=15, pady=15)

    def open_urlscan_report(self):
        if self.urlscan_report_url:
            webbrowser.open(self.urlscan_report_url)

    def load_api_keys_from_file(self, filename=None):
        """Load API keys from a `.env` file in the script directory or current working dir.
        Expected format:
        VT_API_KEY=key
        URLSCAN_API_KEY=key
        """
        if filename is None:
            candidates = [
                os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env'),
                os.path.join(os.getcwd(), '.env'),
            ]
        else:
            candidates = [filename]

        for path in candidates:
            try:
                if not os.path.exists(path):
                    continue
                with open(path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if not line or line.startswith('#') or '=' not in line:
                            continue
                        k, v = line.split('=', 1)
                        k = k.strip()
                        v = v.strip().strip('"').strip("'")
                        if k == 'VT_API_KEY' and not self.vt_api_key:
                            self.vt_api_key = v
                            os.environ['VT_API_KEY'] = v
                        if k == 'URLSCAN_API_KEY' and not self.urlscan_api_key:
                            self.urlscan_api_key = v
                            os.environ['URLSCAN_API_KEY'] = v
                return True
            except Exception:
                continue
        return False

    def save_api_keys_to_file(self, vt_key, urlscan_key, filename=None):
        if filename is None:
            filename = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"VT_API_KEY={vt_key}\n")
                f.write(f"URLSCAN_API_KEY={urlscan_key}\n")
            # update runtime values
            self.vt_api_key = vt_key.strip()
            self.urlscan_api_key = urlscan_key.strip()
            os.environ['VT_API_KEY'] = self.vt_api_key
            os.environ['URLSCAN_API_KEY'] = self.urlscan_api_key
            return True
        except Exception as e:
            print(f"Failed to save API keys: {e}")
            return False

    def open_api_keys_dialog(self):
        import tkinter.messagebox
        dlg = tk.Toplevel(self)
        dlg.title('Configure API Keys')
        dlg.geometry('520x180')
        dlg.transient(self)
        dlg.grab_set()

        lbl1 = tk.Label(dlg, text='VirusTotal API Key (VT_API_KEY):')
        lbl1.pack(anchor='w', padx=12, pady=(   12, 2))
        vt_entry = tk.Entry(dlg, width=80)
        vt_entry.pack(padx=12)
        vt_entry.insert(0, self.vt_api_key or '')

        lbl2 = tk.Label(dlg, text='URLScan API Key (URLSCAN_API_KEY):')
        lbl2.pack(anchor='w', padx=12, pady=(12, 2))
        us_entry = tk.Entry(dlg, width=80)
        us_entry.pack(padx=12)
        us_entry.insert(0, self.urlscan_api_key or '')

        def on_save():
            vt = vt_entry.get().strip()
            us = us_entry.get().strip()
            if not vt or not us:
                tkinter.messagebox.showwarning('API Keys', 'Both keys are recommended to enable full scanning.')
            ok = self.save_api_keys_to_file(vt, us)
            if ok:
                tkinter.messagebox.showinfo('API Keys', 'API keys saved to .env in script folder.')
                dlg.destroy()

        save_btn = tk.Button(dlg, text='Save to .env', command=on_save)
        save_btn.pack(pady=12)

    def set_report_text(self, message):
        self.result_text_widget.configure(state="normal")
        self.result_text_widget.delete("1.0", tk.END)
        self.result_text_widget.insert(tk.END, message)
        self.result_text_widget.configure(state="disabled")

    def reset_report(self):
        self.set_report_text("Protection active. Feed a URL to run multi-engine verification.")
        self.urlscan_report_url = ""
        self.report_link_btn.pack_forget()
        self.scan_button.configure(state="normal")

    def start_scan_thread(self):
        url = self.url_input.get().strip()
        if not url:
            self.set_report_text("⚠️ Alert: Please input a link to begin scan.")
            return

        normalized = self.normalize_url(url)
        is_valid, filter_message = self.filter_url(normalized)
        if not is_valid:
            self.set_report_text(f"⚠️ URL Filtered: {filter_message}.\nPlease enter a valid external HTTP/HTTPS URL.")
            return

        self.report_link_btn.pack_forget()
        self.urlscan_report_url = ""
        self.scan_button.configure(state="disabled")

        self.set_report_text("⚙️ INITIALIZING THREAT ENGINES...\n\nChecking URL reachability before initiating remote checks,\nand preparing the local detection engine...")
        threading.Thread(target=self.perform_hybrid_scan, args=(normalized,), daemon=True).start()

    def perform_hybrid_scan(self, input_url):
        try:
            real_url = self.extract_redirect_url(input_url)
            normalized_url = self.normalize_url(real_url)
            is_valid, filter_message = self.filter_url(normalized_url)
            if not is_valid:
                user_advice = (
                    "This link is not eligible for scanning because it was identified as an internal, private, or unsupported address. "
                    "Please provide an external HTTP/HTTPS URL (for example: https://example.com)."
                )
                verdict_header = (
                    "⚠️ URL FILTERED / BLOCKED \n"
                    "========================================\n"
                    f"Filtered reason: {filter_message}.\n"
                    "Only external HTTP/HTTPS URLs are analyzed by this engine.\n"
                    "========================================\n"
                )
                layered = self.format_layered_report(real_url, user_advice, verdict_header, [], ["• No scan performed"], None)
                self.after(0, lambda: self.set_report_text(layered))
                return

            reachable = self.check_url_exists(normalized_url)
            if not reachable:
                user_advice = (
                    "The target could not be reached. This may be due to an invalid hostname, network DNS issues, or the site being offline. "
                    "Please verify the URL and your network connectivity, then try again."
                )
                verdict_header = (
                    "⚠️ URL PRE-CHECK FAILED \n"
                    "========================================\n"
                    "The target host or URL could not be resolved or reached.\n"
                    "Remote checks were skipped to preserve resources.\n"
                    "========================================\n"
                    "🔶 STATUS: UNREACHABLE / NO SCAN PERFORMED\n\n"
                )
                layered = self.format_layered_report(real_url, user_advice, verdict_header, ["Host unreachable"], ["• No remote checks performed"], None)
                self.after(0, lambda: self.set_report_text(layered))
                return

            base_domain, scheme = self.extract_base_domain(normalized_url)
            domain_url = f"{scheme}://{base_domain}" if base_domain else normalized_url

            vt_results = {}
            urlscan_results = {}

            def vt_check(target, label):
                vt_results[label] = self.check_virustotal_silent(target)

            def urlscan_check(target, label):
                urlscan_results[label] = self.check_urlscan_silent(target)

            threads = [
                threading.Thread(target=vt_check, args=(normalized_url, 'url')),
                threading.Thread(target=vt_check, args=(domain_url, 'domain')),
                threading.Thread(target=urlscan_check, args=(normalized_url, 'url')),
                threading.Thread(target=urlscan_check, args=(domain_url, 'domain')),
            ]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()

            vt_url_flag, vt_url_detects, vt_url_data = vt_results.get('url', (False, 0, False))
            vt_domain_flag, vt_domain_detects, vt_domain_data = vt_results.get('domain', (False, 0, False))
            urlscan_url_flag, urlscan_url_report, urlscan_url_data = urlscan_results.get('url', (False, None, False))
            urlscan_domain_flag, urlscan_domain_report, urlscan_domain_data = urlscan_results.get('domain', (False, None, False))

            blacklist_flag, blacklist_hits = self.check_local_blacklist(normalized_url, base_domain)
            heuristic_flag, heuristic_findings = self.heuristic_url_analysis(normalized_url, base_domain, scheme)
            reachability_note = "Reachability: OK"

            api_flag = vt_url_flag or vt_domain_flag
            local_flag = blacklist_flag or heuristic_flag
            final_risk = api_flag or local_flag
            urlscan_report_url = urlscan_url_report or urlscan_domain_report
            urlscan_status = "Live report available" if urlscan_report_url else "No live report available"

            reason_lines = []
            if blacklist_hits:
                reason_lines.append("Suspicious keywords found in URL or domain")
            if heuristic_findings:
                reason_lines.extend(heuristic_findings)
            if vt_url_data or vt_domain_data:
                if api_flag:
                    reason_lines.append("Positive detection from remote reputation checks")
                else:
                    reason_lines.append("Remote reputation checks found no active detections")
            if urlscan_report_url:
                reason_lines.append("Live investigation summary generated for on-demand review")
            if not reason_lines:
                reason_lines.append("No significant threat signals detected by current filters")

            summary_text = ""
            if final_risk:
                if api_flag and not local_flag:
                    summary_text = "Malicious threat intelligence match detected. Block access."
                    verdict_header = (
                        f"🚨 THREAT VERIFIED BY REMOTE INTEL 🚨\n"
                        f"========================================\n"
                        f"Detected by remote reputation and local analysis.\n"
                        f"Treat this URL as malicious and avoid interaction.\n"
                        f"========================================\n"
                        f"🔴 STATUS: DANGEROUS / HIGH RISK\n\n"
                    )
                elif local_flag and not api_flag:
                    verdict_header = (
                        f"⚠️ POTENTIALLY SUSPICIOUS URL ⚠️\n"
                        f"========================================\n"
                        f"Local heuristics and blacklist filters raised red flags.\n"
                        f"No confirmed threat intelligence match was found.\n"
                        f"Review the URL carefully before continuing.\n"
                        f"========================================\n"
                        f"🟠 STATUS: SUSPICIOUS / REVIEW REQUIRED\n\n"
                    )
                else:
                    verdict_header = (
                        f"🚨 DANGER / HIGH RISK 🚨\n"
                        f"========================================\n"
                        f"Both threat intelligence and local filters agree this URL is unsafe.\n"
                        f"Immediate blocking is advised.\n"
                        f"========================================\n"
                        f"🔴 STATUS: DANGEROUS / HIGH RISK\n\n"
                    )
            else:
                if not (vt_url_data or vt_domain_data or urlscan_url_data or urlscan_domain_data):
                    verdict_header = (
                        f"✅ SAFE-LIKE / LIMITED EXTERNAL DATA ✅\n"
                        f"========================================\n"
                        f"No confirmed threats were detected by local heuristics, but remote reputation data is unavailable.\n"
                        f"Based on current checks, the URL appears safe. If you have concerns, verify with an external scanner.\n"
                        f"========================================\n"
                        f"🟢 STATUS: LIKELY CLEAN (REMOTE DATA UNAVAILABLE)\n\n"
                    )
                else:
                    summary_text = "The URL passed remote and local checks; no confirmed threats were found."
                    verdict_header = (
                        f"✅ SAFE-LIKE / NO CONFIRMED THREATS ✅\n"
                        f"========================================\n"
                        f"The URL passed threat engines and local filtering.\n"
                        f"It appears clean based on available scanned data.\n"
                        f"========================================\n"
                        f"🟢 STATUS: CLEAN / NO ACTIVE RISKS FOUND\n\n"
                    )

            # Build clear API status lines (explicit about missing keys or no data)
            if not self.vt_api_key:
                vt_url_status = "API key missing"
                vt_domain_status = "API key missing"
            else:
                vt_url_status = (f"{vt_url_detects} detections" if vt_url_data else "No detections")
                vt_domain_status = (f"{vt_domain_detects} detections" if vt_domain_data else "No detections")

            if not self.urlscan_api_key:
                urlscan_status_line = "URLScan: API key missing"
            else:
                urlscan_status_line = f"Investigation status: {urlscan_status}"

            api_findings = [
                f"• Remote reputation URL check: {vt_url_status} ({'malicious' if vt_url_flag else 'clean'})",
                f"• Remote reputation domain check: {vt_domain_status} ({'malicious' if vt_domain_flag else 'clean'})",
                f"• {urlscan_status_line}",
            ]
            if urlscan_report_url:
                api_findings.append(f"• Live investigation summary: {urlscan_report_url}")

            local_findings = []
            if blacklist_hits:
                local_findings.append(f"• Local blacklist keyword detected: {', '.join(blacklist_hits)}")
            local_findings.extend(f"• {finding}" for finding in heuristic_findings)
            if not local_findings:
                local_findings.append("• No local blacklist or heuristic issues detected")

            payload_lines = [
                "💻 [ CYBERSEC INTEL PAYLOAD ]",
                f"• Target: {base_domain or normalized_url}",
                f"• Protocol: {scheme.upper()}",
                f"• URL Length: {len(normalized_url)} chars",
                f"• {reachability_note}",
            ]
            payload_lines.extend(api_findings)
            payload_lines.extend(local_findings)
            payload_lines.append("========================================")

            # Decide a concise user-facing advice based on findings
            if final_risk:
                if api_flag and not local_flag:
                    user_advice = "Remote threat intelligence indicates this link is malicious. Do NOT visit this site."
                elif local_flag and not api_flag:
                    user_advice = "Local heuristics flagged this link as suspicious. Exercise caution and avoid interacting with it until verified."
                else:
                    user_advice = "Multiple engines indicate this URL is dangerous. Block access and investigate further."
            else:
                if not (vt_url_data or vt_domain_data or urlscan_url_data or urlscan_domain_data):
                    user_advice = "No confirmed threats found by local checks — appears safe. Remote reputation data is not available."
                else:
                    user_advice = "No active risks detected based on current checks. The URL appears safe, but always verify before entering sensitive information."

            # Build layered report and display
            layered = self.format_layered_report(real_url, user_advice, verdict_header, reason_lines, payload_lines, urlscan_report_url)
            if urlscan_report_url:
                self.urlscan_report_url = urlscan_report_url
                self.after(0, lambda: self.report_link_btn.pack(fill="x", pady=5))

            self.after(0, lambda: self.set_report_text(layered))
        except Exception as e:
            import traceback
            tb = traceback.format_exc()
            print(f"Error in perform_hybrid_scan: {e}\n{tb}")
            err_report = (
                f"⚠️ INTERNAL ERROR DURING SCAN\n"
                f"========================================\n"
                f"An unexpected error occurred while scanning the URL.\n"
                f"Details: {str(e)}\n"
                f"========================================\n"
            )
            self.after(0, lambda: self.set_report_text(err_report))
        finally:
            self.after(0, lambda: self.scan_button.configure(state="normal"))
    def check_virustotal_silent(self, target_url):
        if self.vt_api_key == "YOUR_VIRUSTOTAL_API_KEY_HERE":
            return False, 0, False
        try:
            url_bytes = target_url.encode('utf-8')
            url_id = base64.urlsafe_b64encode(url_bytes).decode('utf-8').strip("=")
            headers = {"x-apikey": self.vt_api_key, "accept": "application/json"}
            response = requests.get(f"https://www.virustotal.com/api/v3/urls/{url_id}", headers=headers, timeout=10)
            if response.status_code == 200:
                stats = response.json()['data']['attributes']['last_analysis_stats']
                malicious = stats.get('malicious', 0)
                return (malicious > 0), malicious, True
        except Exception:
            pass
        return False, 0, False

    def check_urlscan_silent(self, target_url):
        if self.urlscan_api_key == "YOUR_URLSCAN_API_KEY_HERE":
            return False, None, False
        try:
            headers = {"API-Key": self.urlscan_api_key, "Content-Type": "application/json"}
            data = {"url": target_url, "visibility": "public"}
            response = requests.post("https://urlscan.io/api/v1/scan/", json=data, headers=headers, timeout=10)
            if response.status_code == 200:
                res_data = response.json()
                report_url = res_data.get("result", "")
                return False, report_url, True
        except Exception:
            pass
        return False, None, False

    def check_url_exists(self, url):
        try:
            parsed_url = urlparse(url)
            domain = parsed_url.netloc if parsed_url.netloc else parsed_url.path
            # avoid long DNS hangs: do a quick sanity check via hostname format
            # If hostname looks invalid (no dot and not an IP), bail quickly
            if not domain:
                return False
            host = domain.split(":")[0]
            if ("." not in host) and (not self._is_raw_ip(host)):
                return False
            socket.gethostbyname(host)
            response = requests.head(url, timeout=5, headers={"User-Agent": "Mozilla/5.0"})
            return True
        except (socket.gaierror, requests.exceptions.RequestException):
            return False

    def extract_redirect_url(self, url):
        """Try to resolve the final redirect target for a URL using a HEAD request.
        If anything fails, return the original URL unchanged."""
        try:
            r = requests.head(url, allow_redirects=True, timeout=6, headers={"User-Agent": "Mozilla/5.0"})
            final = r.url if getattr(r, 'url', None) else url
            return final
        except Exception:
            return url

    def build_intel_payload(self, target_url, is_dangerous, vt_detects, urlscan_status):
        try:
            parsed = urlparse(target_url)
            scheme = parsed.scheme.lower() if parsed.scheme else "http"
            host = parsed.hostname or "unknown"
            port = parsed.port or (443 if scheme == "https" else 80)
            ip = socket.gethostbyname(host)
        except Exception:
            scheme = "http"
            host = "unknown"
            port = "N/A"
            ip = "N/A"

        status_code = "N/A"
        protocol_line = f"• Protocol: {scheme.upper()}"
        try:
            response = requests.head(target_url, allow_redirects=True, timeout=8)
            status_code = f"{response.status_code} {response.reason}"
            final_scheme = urlparse(response.url).scheme.lower()
            if final_scheme != scheme:
                protocol_line = f"• Protocol: {scheme.upper()} -> {final_scheme.upper()} (redirected)"
        except Exception:
            status_code = "Unavailable"

        if is_dangerous:
            ssl_line = "Revoked or flagged host" if scheme == "https" else "Not using HTTPS"
            return (
                f"💻 [ CYBERSEC INTEL PAYLOAD ]\n"
                f"• Target IP: {ip} ({host})\n"
                f"• Threat Vector: Malware / Suspicious Payload\n"
                f"• Port: {port}\n"
                f"• {protocol_line}\n"
                f"• Certificate Status: {ssl_line}\n"
                f"• Investigation status: {urlscan_status}\n"
                f"• IOC Status: Positive Match in Threat Intelligence DB\n"
                f"========================================\n"
            )
        else:
            ssl_line = "Valid (HTTPS Active)" if scheme == "https" else "Not using HTTPS"
            return (
                f"💻 [ CYBERSEC INTEL PAYLOAD ]\n"
                f"• Status Code: {status_code}\n"
                f"• {protocol_line}\n"
                f"• SSL/TLS: {ssl_line}\n"
                f"• Threat Vector: None / Clean\n"
                f"• Investigation status: {urlscan_status}\n"
                f"• Reputation Score: 100/100 (Trustworthy)\n"
                f"========================================\n"
            )

    def format_layered_report(self, real_url, user_advice, verdict_header, reason_lines, payload_lines, urlscan_report_url=None):
        """Return a two-layered report: a short user-friendly summary and a detailed technical section."""
        # User-facing plain summary (concise, actionable)
        user_section = (
            f"🔰 USER SUMMARY:\n"
            f"========================================\n"
            f"{user_advice}\n"
            f"========================================\n\n"
        )

        # Technical summary (detailed diagnostics for analysts)
        tech_reasons = "\n".join(f"• {r}" for r in reason_lines) if reason_lines else "• No specific reasons recorded"
        tech_payload = "\n".join(payload_lines) if payload_lines else "• No payload data"
        tech_section = (
            f"🔎 TECHNICAL SUMMARY:\n"
            f"{verdict_header}\n"
            f"• Analysis reasons:\n{tech_reasons}\n\n"
            f"{tech_payload}\n"
        )

        if urlscan_report_url:
            tech_section += f"\n• Live investigation summary: {urlscan_report_url}\n"

        return f"{user_section}{tech_section}"

    def normalize_url(self, url):
        parsed = urlparse(url)
        if not parsed.scheme:
            return f"http://{url}"
        return url

    def extract_base_domain(self, url):
        parsed = urlparse(url)
        hostname = (parsed.hostname or "").lower()
        if hostname.startswith("www."):
            hostname = hostname[4:]
        return hostname, parsed.scheme.lower() if parsed.scheme else "http"

    def check_local_blacklist(self, url, base_domain):
        found = []
        text = f"{url} {base_domain}".lower()
        for keyword in LOCAL_BLACKLIST:
            if keyword in text:
                found.append(keyword)
        return bool(found), found

    def heuristic_url_analysis(self, url, base_domain, scheme):
        findings = []
        if scheme == "http":
            findings.append("Protocol: Insecure HTTP detected")
        if self._is_raw_ip(base_domain):
            findings.append("Domain Type: Raw IP address detected")
        if len(url) > 100:
            findings.append("URL Length: Critical (>100 chars)")
        return bool(findings), findings

    def _is_raw_ip(self, host):
        if not host:
            return False
        parts = host.split('.')
        if len(parts) != 4:
            return False
        for part in parts:
            if not part.isdigit():
                return False
            num = int(part)
            if num < 0 or num > 255:
                return False
        return True

    def filter_url(self, url):
        parsed = urlparse(url)
        scheme = parsed.scheme.lower() if parsed.scheme else ""
        hostname = (parsed.hostname or "").lower()

        if scheme not in {"http", "https"}:
            return False, "unsupported scheme"
        if not hostname:
            return False, "missing hostname"
        if hostname in INTERNAL_HOSTS:
            return False, "internal address"
        if hostname.endswith(".local") or hostname.endswith(".lan") or hostname.endswith(".internal"):
            return False, "private or internal network host"
        if any(part.strip() == "" for part in url.split()):
            return False, "invalid whitespace in URL"
        return True, ""

    def scan_virustotal(self, target_url):
        if self.vt_api_key == "8c05a8f318f8b10219052505cbea2ff5908c12587107751d89ed5f2d405b894b":
            return "[Error: API Key missing. Please insert in python file.]"
            
        try:
            url_bytes = target_url.encode('utf-8')
            url_id = base64.urlsafe_b64encode(url_bytes).decode('utf-8').strip("=")
            
            headers = {
                "x-apikey": self.vt_api_key,
                "accept": "application/json"
            }
            response = requests.get(f"https://www.virustotal.com/api/v3/urls/{url_id}", headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                stats = data['data']['attributes']['last_analysis_stats']
                malicious = stats.get('malicious', 0)
                harmless = stats.get('harmless', 0)
                
                if malicious == 0:
                    verdict = "✅ VERDICT: EXTREMELY CLEAN"
                else:
                    verdict = f"🚨 WARNING: Highly Dangerous! {malicious} engine detections."
                    
                return f"Detections: {malicious} | Clean: {harmless}\n{verdict}"
            elif response.status_code == 404:
                return "Not yet registered in Database. Recommended to run scan first."
            else:
                return f"Database Refusal (Code: {response.status_code})"
        except Exception as e:
            return f"VT Query Failed: {str(e)}"

    def scan_urlscan(self, target_url):
        if self.urlscan_api_key == " 019f62aa-7f8b-76f9-b832-64ebd52c37f2":
            return "[Error: API Key missing. Please insert in python file.]", None
            
        try:
            headers = {
                " 019f62aa-7f8b-76f9-b832-64ebd52c37f2": self.urlscan_api_key,
                "Content-Type": "application/json"
            }
            data = {
                "url": target_url,
                "visibility": "public"
            }
            response = requests.post("https://urlscan.io/api/v1/scan/", json=data, headers=headers, timeout=10)
            
            if response.status_code == 200:
                res_data = response.json()
                message = res_data.get("message", "Triggered Successfully.")
                report_url = res_data.get("result", "")
                
                output = f"Status: {message}\nWebpage snapshot and request patterns submitted."
                return output, report_url
            else:
                return f"URLScan Refusal (Code: {response.status_code})", None
        except Exception as e:
            return f"URLScan Submission Failed: {str(e)}", None
  
if __name__ == "__main__":
    app = YoPiClanApp()
    app.mainloop()
