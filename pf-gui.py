#!/usr/bin/env python3
import subprocess
import tkinter as tk
from tkinter import messagebox

ANCHOR_NAME = "redirect80to8090"
ANCHOR_FILE = f"/etc/pf.anchors/{ANCHOR_NAME}"
PF_CONF = "/etc/pf.conf"

# ========================== 系统操作函数 ==========================

def run_cmd(cmd, sudo=False, input_data=None):
    if sudo:
        cmd = ["sudo"] + cmd
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            input=input_data,
        )
    except Exception as exc:
        raise RuntimeError(f"命令执行失败: {' '.join(cmd)}\n{exc}") from exc

    if result.returncode != 0:
        err_msg = result.stderr.strip() or result.stdout.strip() or "未知错误"
        raise RuntimeError(f"命令执行失败: {' '.join(cmd)}\n{err_msg}")

    return result.stdout.strip()

def check_status():
    try:
        # 检查 anchor 文件是否存在
        run_cmd(["test", "-f", ANCHOR_FILE], sudo=True)
        
        # 检查 anchor 规则是否已加载
        output = run_cmd(["pfctl", "-s", "nat", "-a", ANCHOR_NAME], sudo=True)
        if "port 80" in output and "port 8090" in output:
            return True
    except:
        pass
    return False

def enable_forward():
    try:
        # 创建 anchor 文件
        anchor_content = "rdr pass on lo0 inet proto tcp from any to any port 80 -> 127.0.0.1 port 8090\n"
        run_cmd(["tee", ANCHOR_FILE], sudo=True, input_data=anchor_content)

        # 修改 pf.conf - 在正确的位置插入规则
        pf_text = run_cmd(["cat", PF_CONF], sudo=True)
        if ANCHOR_NAME not in pf_text:
            # 在 rdr-anchor "com.apple/*" 后面插入 rdr-anchor
            run_cmd([
                "sed", "-i", "",
                f'/rdr-anchor "com.apple\\/\\*"/a\\\nrdr-anchor "{ANCHOR_NAME}"',
                PF_CONF
            ], sudo=True)

            # 在 load anchor "com.apple" 后面插入 load anchor
            run_cmd([
                "sed", "-i", "",
                f'/load anchor "com.apple" from/a\\\nload anchor "{ANCHOR_NAME}" from "{ANCHOR_FILE}"',
                PF_CONF
            ], sudo=True)

        # 校验并加载
        run_cmd(["pfctl", "-nf", PF_CONF], sudo=True)
        run_cmd(["pfctl", "-f", PF_CONF], sudo=True)

        # 启用 pf（如果已启用则忽略错误）
        try:
            run_cmd(["pfctl", "-e"], sudo=True)
        except RuntimeError as e:
            # pf 已经启用不算错误
            if "already enabled" not in str(e):
                raise

        messagebox.showinfo("成功", "✅ 已启用 80→8090 转发")
    except Exception as e:
        messagebox.showerror("错误", f"启用失败:\n{e}")

def disable_forward():
    try:
        # 删除 anchor 文件
        run_cmd(["rm", "-f", ANCHOR_FILE], sudo=True)
        
        # 备份 pf.conf
        backup_file = f"{PF_CONF}.backup"
        run_cmd(["cp", PF_CONF, backup_file], sudo=True)
        
        # 删除 anchor 配置
        run_cmd(["sed", "-i", "", f"/rdr-anchor \"{ANCHOR_NAME}\"/d", PF_CONF], sudo=True)
        run_cmd(["sed", "-i", "", f"/anchor \"{ANCHOR_NAME}\"/d", PF_CONF], sudo=True)
        run_cmd(["sed", "-i", "", f"/load anchor \"{ANCHOR_NAME}\"/d", PF_CONF], sudo=True)
        
        # 重新加载
        run_cmd(["pfctl", "-f", PF_CONF], sudo=True)
        messagebox.showinfo("成功", "✅ 已卸载 80→8090 转发")
    except Exception as e:
        messagebox.showerror("错误", f"卸载失败:\n{e}")

def refresh_status():
    if check_status():
        status_label.config(text="当前状态：已启用", fg="green")
    else:
        status_label.config(text="当前状态：未启用", fg="red")

# ========================== GUI ==========================

root = tk.Tk()
root.title("PF 80→8090 转发管理")
root.geometry("400x200")

status_label = tk.Label(root, text="", font=("Arial", 14))
status_label.pack(pady=20)

enable_btn = tk.Button(root, text="启用转发", width=20, command=lambda: [enable_forward(), refresh_status()])
enable_btn.pack(pady=5)

disable_btn = tk.Button(root, text="卸载转发", width=20, command=lambda: [disable_forward(), refresh_status()])
disable_btn.pack(pady=5)

refresh_btn = tk.Button(root, text="刷新状态", width=20, command=refresh_status)
refresh_btn.pack(pady=5)

refresh_status()
root.mainloop()