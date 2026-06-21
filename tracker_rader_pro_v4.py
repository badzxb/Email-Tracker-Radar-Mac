import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import time
import os
import threading
import subprocess
import datetime
import base64
import io
import logging

# --- 导入 Flask 相关模块 ---
from flask import Flask, request, send_file, make_response

# ==========================================
# 1. 后端引擎：内置 Flask 服务器
# ==========================================
app = Flask(__name__)

log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

TRANSPARENT_GIF = "R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"

def send_transparent_gif():
    """统一的图片返回函数，加入了最严格的反缓存 Header"""
    gif_data = base64.b64decode(TRANSPARENT_GIF)
    response = make_response(send_file(io.BytesIO(gif_data), mimetype='image/gif'))
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

# 【核心更新】：采用路径变量路由，伪装成普通目录结构，彻底绕过网页编辑器的参数阉割
@app.route('/t/<b64_sign>/<int:create_time>/px.gif')
def track_email(b64_sign, create_time):
    # 1. Base64 安全解码获取目标的真实 Sign
    try:
        # 补齐 base64 可能丢失的等号 padding
        padding = '=' * ((4 - len(b64_sign) % 4) % 4)
        user_sign = base64.urlsafe_b64decode(b64_sign + padding).decode('utf-8')
    except Exception:
        user_sign = "解析异常目标"

    current_time = time.time()
    
    # 2. 15秒创世免疫期 (缩短时间，既能防粘贴预读，又不影响发送后的真实测试)
    if create_time > 0 and (current_time - create_time) < 15:
        # 仍在免疫期内，静默返回图片，不写日志
        return send_transparent_gif()

    # 3. 记录真实的访问日志
    ip_address = request.headers.get('X-Forwarded-For', request.remote_addr)
    if ip_address and ',' in ip_address:
        ip_address = ip_address.split(',')[0].strip()
    user_agent = request.headers.get('User-Agent', 'Unknown')
    open_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 日志格式直观显示用户的 Sign
    log_entry = f"[{open_time}] 🎯 目标: {user_sign} | IP: {ip_address} | 设备: {user_agent}\n"

    with open('local_track_log.txt', 'a', encoding='utf-8') as f:
        f.write(log_entry)

    return send_transparent_gif()

# 兼容保留极老版本的请求路由(防崩溃)
@app.route('/track.gif')
def track_email_old():
    return send_transparent_gif()

def start_server():
    app.run(host='0.0.0.0', port=5001, use_reloader=False)

# ==========================================
# 2. 前端界面：雷达监控面板
# ==========================================
class TrackerRadarPro:
    def __init__(self, root):
        self.root = root
        self.root.title("邮件追踪雷达 Pro V4 (防阉割增强版)")
        self.root.geometry("650x450")
        self.root.minsize(550, 400)

        self.log_file = "local_track_log.txt"
        self.current_logs = []
        self.is_expanded = False
        self.log_lines_at_copy = -1

        self.create_widgets()
        
        threading.Thread(target=start_server, daemon=True).start()
        threading.Thread(target=self.monitor_logs, daemon=True).start()

    def create_widgets(self):
        default_bg = self.root.cget('bg')

        # --- 配置区 ---
        frame_config = ttk.LabelFrame(self.root, text="追踪设置", padding=15)
        frame_config.pack(fill="x", padx=15, pady=10)
        frame_config.columnconfigure(1, weight=1)

        # 1. 基础穿透链接
        ttk.Label(frame_config, text="外网域名(不含后缀):").grid(row=0, column=0, sticky="w", pady=5)
        self.entry_tracker = ttk.Entry(frame_config)
        self.entry_tracker.grid(row=0, column=1, sticky="ew", padx=5)
        self.entry_tracker.insert(0, "https://你的cloudflare链接.trycloudflare.com")
        
        # 2. 目标标识 (Sign)
        ttk.Label(frame_config, text="目标标识 (Sign):").grid(row=1, column=0, sticky="w", pady=5)
        self.entry_sign = ttk.Entry(frame_config)
        self.entry_sign.grid(row=1, column=1, sticky="ew", padx=5)
        self.entry_sign.insert(0, "A公司_HR") # 默认提示

        # 3. 占位文本
        ttk.Label(frame_config, text="占位显示文本:").grid(row=2, column=0, sticky="w", pady=5)
        self.entry_text = ttk.Entry(frame_config)
        self.entry_text.grid(row=2, column=1, sticky="ew", padx=5)
        self.entry_text.insert(0, "你好，这是一封测试邮件。")

        # --- 魔法按钮区 ---
        frame_ops = tk.Frame(self.root)
        frame_ops.pack(fill="x", padx=15, pady=10)

        self.btn_copy = tk.Button(
            frame_ops, 
            text="🪄 一键生成并写入 Mac 剪贴板", 
            font=("Arial", 14), 
            bg=default_bg,
            highlightbackground=default_bg, 
            fg="black",
            relief="flat",
            command=self.copy_to_mac_clipboard
        )
        self.btn_copy.pack(fill="x", ipady=12)
        
        ttk.Label(
            frame_ops, 
            text="💡 提示：内部已采用 Base64 路径伪装，彻底防范网页编辑器拦截", 
            foreground="gray",
            font=("Arial", 10)
        ).pack(pady=5)

        # --- 日志雷达区 ---
        self.frame_log = ttk.LabelFrame(self.root, text="📡 实时监控雷达 (5001端口已就绪)", padding=5)
        self.frame_log.pack(fill="both", expand=True, padx=15, pady=10)

        log_ctrl = tk.Frame(self.frame_log)
        log_ctrl.pack(fill="x")
        ttk.Button(log_ctrl, text="🔽 展开全部", command=self.toggle_view).pack(side="right")

        self.log_display = scrolledtext.ScrolledText(self.frame_log, height=2, bg="black", fg="#00FF00", font=("Courier New", 12))
        self.log_display.pack(fill="both", expand=True, pady=5)
        self.log_display.insert(tk.END, "等待目标触网...")

    def copy_to_mac_clipboard(self):
        base_url = self.entry_tracker.get().split('?')[0].strip()
        sign_text = self.entry_sign.get().strip()
        text = self.entry_text.get().strip()
        
        if not base_url or "http" not in base_url:
            messagebox.showwarning("提示", "请填入有效的穿透URL！")
            return
            
        if not sign_text:
            sign_text = "匿名目标"

        # 智能清理用户输入的旧后缀
        if base_url.endswith('/track.gif'):
            base_url = base_url[:-10]
        base_url = base_url.rstrip('/')

        # 核心【路径伪装与防封杀术】：
        # 将 Sign 转化为 Base64，与时间戳拼装成看似普通图片的深度路径
        b64_sign = base64.urlsafe_b64encode(sign_text.encode('utf-8')).decode('utf-8')
        fresh_time = int(time.time())
        final_url = f"{base_url}/t/{b64_sign}/{fresh_time}/px.gif"

        # 注入伪装版追踪像素（2x2 透明）
        html = f'<html><body><p>{text}</p><img src="{final_url}" width="2" height="2" style="opacity:0.01; border:0; margin:0; padding:0;"/></body></html>'
        hex_data = html.encode('utf-8').hex().upper()
        
        try:
            subprocess.run(['osascript', '-e', f'set the clipboard to «data HTML{hex_data}»'], check=True)
            self.log_lines_at_copy = len(self.current_logs)
            self.refresh_display()
            
            self.btn_copy.config(text=f"✅ 已注入 [{sign_text}] 的专属探针，请去粘贴", fg="#28CD41")
            self.root.after(3000, lambda: self.btn_copy.config(text="🪄 一键生成并写入 Mac 剪贴板", fg="black"))
        except Exception as e:
            messagebox.showerror("失败", str(e))

    def toggle_view(self):
        self.is_expanded = not self.is_expanded
        self.log_display.config(height=10 if self.is_expanded else 2)
        self.refresh_display()

    def monitor_logs(self):
        mtime = 0
        while True:
            if os.path.exists(self.log_file):
                new_mtime = os.path.getmtime(self.log_file)
                if new_mtime != mtime:
                    mtime = new_mtime
                    with open(self.log_file, 'r', encoding='utf-8') as f:
                        self.current_logs = f.readlines()
                    self.root.after(0, self.refresh_display)
            time.sleep(1)

    def refresh_display(self):
        self.log_display.delete('1.0', tk.END)
        if not self.current_logs:
            self.log_display.insert(tk.END, "等待目标触网...")
            return

        logs_to_show = []
        for i, line in enumerate(self.current_logs):
            tag = "[NEW] " if (self.log_lines_at_copy != -1 and i >= self.log_lines_at_copy) else ""
            logs_to_show.append(tag + line)

        if self.is_expanded:
            self.log_display.insert(tk.END, "".join(logs_to_show))
        else:
            self.log_display.insert(tk.END, f"最新触发: {logs_to_show[-1].strip()}")
        self.log_display.see(tk.END)

if __name__ == '__main__':
    root = tk.Tk()
    app = TrackerRadarPro(root)
    root.mainloop()