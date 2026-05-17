#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk, messagebox
import time
import threading
import winsound

class PomodoroTimer:
    def __init__(self, root):
        """
        初始化番茄钟应用
        :param root: Tk根窗口对象
        """
        self.root = root
        self.root.title("番茄钟")
        self.root.geometry("420x680")
        self.root.resizable(False, False)

        # 配色方案：天蓝色主题
        self.colors = {
            'work': '#00D4FF',              # 工作-明亮天蓝色
            'short_break': '#87CEEB',       # 短休息-浅天蓝色
            'long_break': '#4A90E2',        # 长休息-深海蓝
            'bg': '#00BFFF',                # 深色背景-亮青蓝色
            'card_bg': '#0099CC',           # 卡片背景-中蓝色
            'text': '#FFFFFF',              # 白色文字
            'text_secondary': '#E0F7FF',    # 次要文字-浅蓝白色
            'button': '#0077B5',            # 按钮背景-深蓝
            'button_hover': '#0088CC',      # 按钮悬停颜色-中蓝
            'button_active': '#00AAFF',     # 按钮激活颜色-亮蓝
            'button_text': '#FFFFFF',       # 按钮文字颜色
            'shadow': '#006699',            # 阴影颜色
            'progress': '#FF4444'           # 进度条颜色-红色
        }

        self.current_mode = 'work'
        self.work_time = 25 * 60
        self.short_break = 5 * 60
        self.long_break = 15 * 60

        self.current_time = self.work_time
        self.timer_running = False
        self.timer_thread = None
        self.pomodoro_count = 0

        self.setup_styles()
        self.create_widgets()
        self.update_theme()

    def setup_styles(self):
        """配置ttk组件的样式"""
        self.style = ttk.Style()
        self.style.theme_use('clam')

        self.root.configure(bg=self.colors['bg'])

        # 计时器大数字标签样式
        self.style.configure('Timer.TLabel',
                           font=('Segoe UI', 72, 'bold'),
                           foreground=self.colors['text'],
                           background=self.colors['bg'])

        # 状态文字标签样式
        self.style.configure('Status.TLabel',
                           font=('Segoe UI', 20, 'normal'),
                           foreground=self.colors['text_secondary'],
                           background=self.colors['bg'])

        # 计数统计标签样式
        self.style.configure('Count.TLabel',
                           font=('Segoe UI', 16, 'normal'),
                           foreground=self.colors['text_secondary'],
                           background=self.colors['bg'])

        # 进度条样式
        self.style.configure('Timer.Horizontal.TProgressbar',
                           thickness=45,
                           troughcolor=self.colors['card_bg'],
                           background=self.colors['progress'])

    def update_theme(self):
        """更新主题颜色"""
        color = self.colors[self.current_mode]
        self.style.configure('Timer.TLabel', foreground=color)
        # 更新开始按钮颜色
        if hasattr(self, 'start_button'):
            self.start_button.config(bg=color)

    def create_rounded_button(self, parent, text, command, is_primary=False, is_secondary=False):
        """创建带圆角效果的按钮"""
        # 按钮容器（带阴影）
        shadow_frame = tk.Frame(
            parent,
            bg=self.colors['shadow'],
            padx=4,
            pady=4
        )

        # 按钮主框架（圆角效果）
        button_frame = tk.Frame(
            shadow_frame,
            bg=self.colors['button'],
            padx=25,
            pady=12
        )
        button_frame.pack()

        # 根据类型选择颜色
        if is_primary:
            bg_color = self.colors['work']
            hover_color = self.colors['button_active']
        elif is_secondary:
            bg_color = self.colors['button']
            hover_color = self.colors['button_hover']
        else:
            bg_color = self.colors['button']
            hover_color = self.colors['button_hover']

        # 创建按钮
        button = tk.Button(
            button_frame,
            text=text,
            font=('Segoe UI', 14, 'bold'),
            bg=bg_color,
            fg=self.colors['button_text'],
            activebackground=hover_color,
            activeforeground=self.colors['button_text'],
            relief='flat',
            bd=0,
            padx=15,
            pady=10,
            cursor='hand2',
            command=command
        )
        button.pack()

        return shadow_frame, button

    def create_mode_button(self, parent, text, mode):
        """创建模式按钮"""
        # 按钮
        button = tk.Button(
            parent,
            text=text,
            font=('Segoe UI', 11, 'normal'),
            bg=self.colors['button'],
            fg=self.colors['button_text'],
            activebackground=self.colors['button_hover'],
            activeforeground=self.colors['button_text'],
            relief='flat',
            bd=0,
            padx=20,
            pady=12,
            cursor='hand2'
        )
        button.pack(side=tk.LEFT, padx=6)

        # 绑定点击事件
        button.bind('<Button-1>', lambda e, m=mode: self.change_mode_to(m))

        return button

    def create_widgets(self):
        """创建并布局所有UI组件"""
        # 主容器框架
        main_frame = tk.Frame(self.root, bg=self.colors['bg'])
        main_frame.pack(fill=tk.BOTH, expand=True)

        # ==================== 顶部标题栏 ====================
        header = tk.Frame(main_frame, bg=self.colors['card_bg'], height=70)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        header_label = tk.Label(
            header,
            text="🍅 番茄钟",
            font=('Segoe UI', 20, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text']
        )
        header_label.pack(expand=True)

        # ==================== 计时器显示区域 ====================
        timer_container = tk.Frame(main_frame, bg=self.colors['bg'])
        timer_container.pack(fill=tk.X, padx=25, pady=25)

        # 进度条
        self.progress = ttk.Progressbar(
            timer_container,
            style='Timer.Horizontal.TProgressbar',
            mode='determinate',
            maximum=100
        )
        self.progress.pack(fill=tk.X, pady=(0, 25))
        self.progress['value'] = 100

        # 大数字时间显示
        self.time_label = ttk.Label(
            timer_container,
            text=self.format_time(self.current_time),
            style='Timer.TLabel'
        )
        self.time_label.pack(pady=(0, 15))

        # 状态文字
        self.status_label = ttk.Label(
            timer_container,
            text="工作时间",
            style='Status.TLabel'
        )
        self.status_label.pack(pady=(0, 45))

        # ==================== 控制按钮区域 ====================
        button_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        button_frame.pack(pady=(0, 35))

        # 开始/暂停按钮 - 主按钮
        self.start_shadow, self.start_button = self.create_rounded_button(
            button_frame,
            "▶ 开始",
            self.start_timer,
            is_primary=True
        )
        self.start_shadow.pack(side=tk.LEFT, padx=12)

        # 重置按钮 - 次要按钮
        self.reset_shadow, self.reset_button = self.create_rounded_button(
            button_frame,
            "↺ 重置",
            self.reset_timer,
            is_secondary=True
        )
        self.reset_shadow.pack(side=tk.LEFT, padx=12)

        # ==================== 模式选择区域 ====================
        mode_container = tk.Frame(main_frame, bg=self.colors['card_bg'], padx=20, pady=25)
        mode_container.pack(fill=tk.X, padx=20, pady=(0, 20))

        # 模式选择标题
        mode_label = tk.Label(
            mode_container,
            text="选择模式",
            font=('Segoe UI', 12, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_secondary']
        )
        mode_label.pack(pady=(0, 18))

        # 模式按钮容器
        mode_frame = tk.Frame(mode_container, bg=self.colors['card_bg'])
        mode_frame.pack()

        self.mode_var = tk.StringVar(value="work")

        # 定义三种模式 - 天蓝色系
        modes = [
            ("🔵 工作", "work"),
            ("💧 短休息", "short_break"),
            ("🌊 长休息", "long_break")
        ]

        # 创建模式按钮
        self.mode_buttons = {}
        for text, mode in modes:
            btn = self.create_mode_button(mode_frame, text, mode)
            self.mode_buttons[mode] = btn

        # ==================== 统计区域 ====================
        info_container = tk.Frame(main_frame, bg=self.colors['bg'])
        info_container.pack(pady=25)

        # 已完成番茄数显示
        self.count_label = ttk.Label(
            info_container,
            text=f"✓ 已完成: {self.pomodoro_count} 个番茄",
            style='Count.TLabel'
        )
        self.count_label.pack()

        # 更新模式按钮的初始选中状态
        self.update_mode_buttons()

    def update_mode_buttons(self):
        """更新模式按钮的视觉状态"""
        mode = self.mode_var.get()
        for m, btn in self.mode_buttons.items():
            if m == mode:
                btn.configure(bg=self.colors[self.current_mode])
            else:
                btn.configure(bg=self.colors['button'])

    def change_mode_to(self, mode):
        """切换到指定模式"""
        self.mode_var.set(mode)
        self.change_mode()

    def format_time(self, seconds):
        """将秒数格式化为 MM:SS 格式"""
        mins, secs = divmod(seconds, 60)
        return f"{mins:02d}:{secs:02d}"

    def update_progress(self):
        """更新进度条"""
        mode = self.mode_var.get()
        if mode == "work":
            total = self.work_time
        elif mode == "short_break":
            total = self.short_break
        else:
            total = self.long_break

        progress = (self.current_time / total) * 100
        self.progress['value'] = progress

    def start_timer(self):
        """开始或暂停计时器"""
        if not self.timer_running:
            self.timer_running = True
            self.start_button.config(text="⏸ 暂停")

            self.timer_thread = threading.Thread(target=self.run_timer)
            self.timer_thread.daemon = True
            self.timer_thread.start()
        else:
            self.timer_running = False
            self.start_button.config(text="▶ 开始")

    def run_timer(self):
        """计时器线程的执行逻辑"""
        while self.timer_running and self.current_time > 0:
            time.sleep(1)
            self.current_time -= 1

            self.root.after(0, self.update_display)
            self.root.after(0, self.update_progress)

        if self.current_time == 0:
            self.timer_running = False
            self.root.after(0, self.timer_complete)

    def update_display(self):
        """更新计时器时间显示"""
        self.time_label.config(text=self.format_time(self.current_time))

    def timer_complete(self):
        """计时完成时的处理逻辑"""
        self.start_button.config(text="▶ 开始")

        mode = self.mode_var.get()

        if mode == "work":
            self.pomodoro_count += 1
            self.count_label.config(text=f"✓ 已完成: {self.pomodoro_count} 个番茄")
            self.play_sound()
            messagebox.showinfo("完成", f"🎉 工作时间结束！\n\n休息一下吧！")

            if self.pomodoro_count % 4 == 0:
                self.mode_var.set("long_break")
            else:
                self.mode_var.set("short_break")
        else:
            self.play_sound()
            messagebox.showinfo("完成", "⏰ 休息时间结束！\n\n开始工作吧！")
            self.mode_var.set("work")

        self.change_mode()

    def reset_timer(self):
        """重置计时器"""
        self.timer_running = False
        self.start_button.config(text="▶ 开始")
        self.change_mode()

    def change_mode(self):
        """切换模式的核心逻辑"""
        mode = self.mode_var.get()
        self.current_mode = mode

        if mode == "work":
            self.current_time = self.work_time
            self.status_label.config(text="工作时间")
        elif mode == "short_break":
            self.current_time = self.short_break
            self.status_label.config(text="短休息")
        elif mode == "long_break":
            self.current_time = self.long_break
            self.status_label.config(text="长休息")

        self.time_label.config(text=self.format_time(self.current_time))
        self.update_progress()
        self.update_theme()
        self.update_mode_buttons()

    def play_sound(self):
        """播放提示音"""
        try:
            for i in range(3):
                winsound.Beep(800, 200)
                time.sleep(0.1)
        except:
            pass


# ==================== 程序入口 ====================
if __name__ == "__main__":
    root = tk.Tk()
    app = PomodoroTimer(root)
    root.mainloop()