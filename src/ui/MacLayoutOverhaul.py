import os
import psutil
from PySide6.QtCore import Qt, QSize, QTimer
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLayout,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSlider,
    QSpacerItem,
    QVBoxLayout,
    QWidget,
)
from ..ResourceLimiter import get_system_metrics
from ..constants import PLATFORM


def _tighten_layouts(root_widget: QWidget, max_margin: int = 8, max_spacing: int = 6):
    # Normalize bloated Qt Designer margins and spacings recursively
    for layout in root_widget.findChildren(QLayout):
        m = layout.contentsMargins()
        layout.setContentsMargins(
            min(m.left(), max_margin),
            min(m.top(), max_margin),
            min(m.right(), max_margin),
            min(m.bottom(), max_margin),
        )
        if layout.spacing() > max_spacing or layout.spacing() < 0:
            layout.setSpacing(max_spacing)


def _make_settings_row(title: str, subtitle: str, control: QWidget, value_label: QLabel | None = None) -> QWidget:
    row = QFrame()
    row.setObjectName("macSettingRow")
    lay = QHBoxLayout(row)
    lay.setContentsMargins(14, 10, 14, 10)
    lay.setSpacing(12)

    left = QVBoxLayout()
    left.setContentsMargins(0, 0, 0, 0)
    left.setSpacing(2)
    t_lbl = QLabel(title)
    t_lbl.setObjectName("macRowTitle")
    s_lbl = QLabel(subtitle)
    s_lbl.setObjectName("macRowSubtitle")
    s_lbl.setWordWrap(True)
    left.addWidget(t_lbl)
    left.addWidget(s_lbl)
    lay.addLayout(left, 1)

    if value_label is not None:
        value_label.setObjectName("macValueBadge")
        value_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        value_label.setMinimumWidth(64)
        lay.addWidget(value_label)

    lay.addWidget(control)
    return row


def _build_mac_resources_tab(window) -> QWidget:
    settings = window.settings
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.NoFrame)

    page = QWidget()
    root = QVBoxLayout(page)
    root.setContentsMargins(6, 6, 6, 6)
    root.setSpacing(10)

    # Header + Quick Presets
    header_card = QFrame()
    header_card.setObjectName("macCard")
    h_lay = QVBoxLayout(header_card)
    h_lay.setContentsMargins(14, 12, 14, 12)
    h_lay.setSpacing(8)

    top_row = QHBoxLayout()
    top_row.setSpacing(8)
    title_lbl = QLabel("Охлаждение и лимиты ресурсов")
    title_lbl.setObjectName("macSectionTitle")
    live_temp_lbl = QLabel("Чип: --°C")
    live_temp_lbl.setObjectName("macLivePill")
    top_row.addWidget(title_lbl)
    top_row.addStretch(1)
    top_row.addWidget(live_temp_lbl)
    h_lay.addLayout(top_row)

    presets_row = QHBoxLayout()
    presets_row.setSpacing(6)
    preset_lbl = QLabel("Пресеты:")
    preset_lbl.setObjectName("macRowSubtitle")
    presets_row.addWidget(preset_lbl)

    btn_quiet = QPushButton("Тихий (68°C · 50% · 2 ядра)")
    btn_balanced = QPushButton("Баланс (80°C · 80% · 4 ядра)")
    btn_max = QPushButton("Максимум (92°C · 100% · Все)")
    for b in (btn_quiet, btn_balanced, btn_max):
        b.setObjectName("macPresetBtn")
        presets_row.addWidget(b)
    presets_row.addStretch(1)
    h_lay.addLayout(presets_row)
    root.addWidget(header_card)

    # Main controls card
    card = QFrame()
    card.setObjectName("macCard")
    c_lay = QVBoxLayout(card)
    c_lay.setContentsMargins(0, 4, 0, 4)
    c_lay.setSpacing(0)

    def add_divider():
        line = QFrame()
        line.setObjectName("macRowDivider")
        line.setFixedHeight(1)
        c_lay.addWidget(line)

    # 1. Master toggle
    chk_enabled = QCheckBox()
    chk_enabled.setChecked(settings.settings.get("resource_limiter_enabled", "True") == "True")
    c_lay.addWidget(
        _make_settings_row(
            "Включить контроль нагрузки и нагрева",
            "Мягко притормаживает рендер при превышении лимитов CPU, температуры или ОЗУ.",
            chk_enabled,
        )
    )
    add_divider()

    # 2. CPU % limit
    cpu_val_lbl = QLabel()
    cpu_slider = QSlider(Qt.Horizontal)
    cpu_slider.setRange(20, 100)
    cpu_slider.setSingleStep(5)
    cpu_slider.setFixedWidth(180)
    init_cpu = int(float(settings.settings.get("cpu_limit_percent", "80")))
    cpu_slider.setValue(max(20, min(100, init_cpu)))
    cpu_val_lbl.setText(f"{cpu_slider.value()}%")
    c_lay.addWidget(
        _make_settings_row(
            "Лимит загрузки процессора (%)",
            "Ограничивает нагрузку процесса рендера на CPU без прав администратора.",
            cpu_slider,
            cpu_val_lbl,
        )
    )
    add_divider()

    # 3. Temperature limit
    temp_val_lbl = QLabel()
    temp_slider = QSlider(Qt.Horizontal)
    temp_slider.setRange(60, 95)
    temp_slider.setSingleStep(1)
    temp_slider.setFixedWidth(180)
    init_temp = int(float(settings.settings.get("temp_limit_c", "80")))
    temp_slider.setValue(max(60, min(95, init_temp)))
    temp_val_lbl.setText(f"{temp_slider.value()}°C")
    c_lay.addWidget(
        _make_settings_row(
            "Лимит температуры MacBook (°C)",
            "При достижении порога рендер делает короткие паузы до остывания на 3-4°C.",
            temp_slider,
            temp_val_lbl,
        )
    )
    add_divider()

    # 4. RAM limit (GB)
    total_ram_gb = round(psutil.virtual_memory().total / (1024 ** 3), 1)
    max_ram_steps = max(4, int((total_ram_gb - 0.5) * 2))
    ram_val_lbl = QLabel()
    ram_slider = QSlider(Qt.Horizontal)
    ram_slider.setRange(0, max_ram_steps)  # 0 = unlimited, else steps * 0.5 GB
    ram_slider.setFixedWidth(180)
    init_ram = float(settings.settings.get("ram_limit_gb", "5.5"))
    ram_step = 0 if init_ram <= 0 else max(4, min(max_ram_steps, int(round(init_ram * 2))))
    ram_slider.setValue(ram_step)

    def format_ram(step_val: int) -> str:
        return "Без лимита" if step_val == 0 else f"{step_val * 0.5:.1f} ГБ"

    ram_val_lbl.setText(format_ram(ram_slider.value()))
    c_lay.addWidget(
        _make_settings_row(
            f"Лимит памяти ОЗУ (всего {total_ram_gb:.0f} ГБ)",
            "Ограничивает кеш PyTorch MPS и притормаживает процесс при превышении RSS.",
            ram_slider,
            ram_val_lbl,
        )
    )
    add_divider()

    # 5. CPU cores / threads selector
    max_cores = os.cpu_count() or 8
    threads_combo = QComboBox()
    threads_combo.setFixedWidth(140)
    threads_combo.addItem(f"Авто (все {max_cores})", 0)
    for n in range(1, max_cores + 1):
        label_word = "ядро" if n == 1 else ("ядра" if 2 <= n <= 4 else "ядер")
        threads_combo.addItem(f"{n} {label_word}", n)
    init_threads = int(float(settings.settings.get("cpu_threads", "4")))
    idx = threads_combo.findData(init_threads)
    threads_combo.setCurrentIndex(idx if idx >= 0 else 0)
    c_lay.addWidget(
        _make_settings_row(
            "Количество ядер / потоков CPU",
            "Задает потоки для нейросети и FFmpeg (-threads). Меньше ядер - тише и холоднее.",
            threads_combo,
        )
    )

    root.addWidget(card)
    root.addStretch(1)

    # Wire up persistence
    def on_toggle(state):
        settings.writeSetting("resource_limiter_enabled", "True" if chk_enabled.isChecked() else "False")

    def on_cpu_change(val):
        snapped = round(val / 5) * 5
        cpu_val_lbl.setText(f"{snapped}%")
        settings.writeSetting("cpu_limit_percent", str(snapped))

    def on_temp_change(val):
        temp_val_lbl.setText(f"{val}°C")
        settings.writeSetting("temp_limit_c", str(val))

    def on_ram_change(step_val):
        ram_val_lbl.setText(format_ram(step_val))
        gb_val = 0.0 if step_val == 0 else step_val * 0.5
        settings.writeSetting("ram_limit_gb", f"{gb_val:.1f}")

    def on_threads_change():
        t_val = threads_combo.currentData()
        settings.writeSetting("cpu_threads", str(t_val))
        if hasattr(window, "settingsTab"):
            window.settingsTab.updateFFMpegCommand()

    chk_enabled.stateChanged.connect(on_toggle)
    cpu_slider.valueChanged.connect(on_cpu_change)
    temp_slider.valueChanged.connect(on_temp_change)
    ram_slider.valueChanged.connect(on_ram_change)
    threads_combo.currentIndexChanged.connect(on_threads_change)

    def apply_preset(cpu_p: int, temp_c: int, ram_gb: float, threads: int):
        chk_enabled.setChecked(True)
        cpu_slider.setValue(cpu_p)
        temp_slider.setValue(temp_c)
        ram_slider.setValue(0 if ram_gb <= 0 else min(max_ram_steps, int(round(ram_gb * 2))))
        t_idx = threads_combo.findData(min(threads, max_cores) if threads > 0 else 0)
        if t_idx >= 0:
            threads_combo.setCurrentIndex(t_idx)

    btn_quiet.clicked.connect(lambda: apply_preset(50, 68, 4.5, 2))
    btn_balanced.clicked.connect(lambda: apply_preset(80, 80, 5.5, 4))
    btn_max.clicked.connect(lambda: apply_preset(100, 92, 0.0, 0))

    window._settingsLiveTempLabel = live_temp_lbl
    scroll.setWidget(page)
    return scroll


def _setup_sidebar(window):
    # Transform left icon strip into a crisp macOS matte navigation sidebar
    window.leftMenuContainer.setMinimumWidth(182)
    window.leftMenuContainer.setMaximumWidth(182)
    window.leftMenuSubContainer.setMinimumWidth(170)
    window.leftMenuSubContainer.setMaximumWidth(170)

    nav_items = [
        (window.homeBtn, "  Главная"),
        (window.processBtn, "  Обработка"),
        (window.settingsBtn, "  Настройки"),
        (window.downloadBtn, "  Движки"),
    ]
    for btn, text in nav_items:
        btn.setText(text)
        btn.setIconSize(QSize(17, 17))
        btn.setMinimumSize(QSize(0, 34))
        btn.setMaximumSize(QSize(16777215, 34))
        btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    # Rebuild sidebar layout cleanly: Brand -> all 4 nav pills -> stretch -> Live Mac Monitor
    sub_lay = window.leftMenuSubContainer.layout()
    if sub_lay is not None:
        sub_lay.setContentsMargins(8, 12, 8, 10)
        sub_lay.setSpacing(4)

        # Detach old Designer sub-containers and hide them
        for old_box in (window.verticalWidget_2, window.verticalWidget):
            sub_lay.removeWidget(old_box)
            old_box.setVisible(False)

        brand = QLabel("REAL Enhancer")
        brand.setObjectName("macSidebarBrand")
        brand.setContentsMargins(8, 0, 4, 10)
        sub_lay.addWidget(brand)

        for btn, _ in nav_items:
            btn.setParent(window.leftMenuSubContainer)
            btn.setVisible(True)
            sub_lay.addWidget(btn)

        sub_lay.addStretch(1)

        monitor = QFrame(window.leftMenuSubContainer)
        monitor.setObjectName("macSidebarMonitor")
        m_lay = QVBoxLayout(monitor)
        m_lay.setContentsMargins(10, 9, 10, 9)
        m_lay.setSpacing(3)

        m_title = QLabel("МОНИТОР MAC")
        m_title.setObjectName("macMonitorHeader")
        m_temp = QLabel("Чип: --°C")
        m_temp.setObjectName("macMonitorTemp")
        m_ram = QLabel("ОЗУ: -- / -- ГБ")
        m_ram.setObjectName("macMonitorMeta")
        m_cpu = QLabel("CPU: --%")
        m_cpu.setObjectName("macMonitorMeta")

        m_lay.addWidget(m_title)
        m_lay.addWidget(m_temp)
        m_lay.addWidget(m_ram)
        m_lay.addWidget(m_cpu)
        sub_lay.addWidget(monitor)

        window._sidebarTempLabel = m_temp
        window._sidebarRamLabel = m_ram
        window._sidebarCpuLabel = m_cpu


def _polish_home_page(window):
    # Hide empty changelog card so there is no awkward black void
    if not window.changeLogText.toPlainText().strip():
        window.changeLogText.setVisible(False)

    # Scale logo smoothly instead of clipping it
    if hasattr(window, "label_2"):
        pm = QPixmap(":/icons/icons/logo-v2.svg")
        if not pm.isNull():
            window.label_2.setPixmap(
                pm.scaled(64, 64, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            )
        window.label_2.setFixedSize(64, 64)
        window.label_2.setScaledContents(False)

    # Compact top header area
    if hasattr(window, "widget_8"):
        window.widget_8.setMaximumHeight(92)
        if window.widget_8.layout():
            window.widget_8.layout().setContentsMargins(10, 8, 10, 8)
            window.widget_8.layout().setSpacing(14)

    # Compact footer buttons
    for btn in (window.kofiBtn, window.githubBtn):
        btn.setIconSize(QSize(18, 18))
        btn.setFixedSize(36, 36)


def _polish_process_page(window):
    # Keep left control column fixed so live preview frames can never squeeze it
    window.processContainer.setMinimumWidth(445)
    window.processContainer.setMaximumWidth(465)
    window.processContainer.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)

    # Prevent QLabel.setPixmap() from expanding the preview panel width
    window.previewLabel.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
    window.previewLabel.setMinimumSize(QSize(240, 160))
    window.previewLabel.setAlignment(Qt.AlignCenter)

    # Fix all clipped QComboBoxes on Encoder tab and Model selectors
    codec_combos = [
        "encoder",
        "video_encoder_speed",
        "video_quality",
        "video_container",
        "video_pixel_format",
        "audio_encoder",
        "audio_bitrate",
        "subtitle_encoder",
    ]
    for name in codec_combos:
        cb = getattr(window, name, None)
        if cb is not None:
            cb.setMinimumWidth(175)
            cb.setMaximumWidth(220)
            cb.setSizeAdjustPolicy(QComboBox.AdjustToContents)

    model_combos = [
        "backendComboBox",
        "interpolateModelComboBox",
        "decompressModelComboBox",
        "denoiseModelComboBox",
        "deblurModelComboBox",
        "upscaleModelComboBox",
    ]
    for name in model_combos:
        cb = getattr(window, name, None)
        if cb is not None:
            cb.setMinimumWidth(215)
            cb.setMaximumWidth(275)

    # Keep EncoderCommand clean without cramped horizontal scrollbar overlap
    if hasattr(window, "scrollArea_6"):
        window.scrollArea_6.setMinimumHeight(40)
        window.scrollArea_6.setMaximumHeight(44)
        window.scrollArea_6.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    if hasattr(window, "EncoderCommand"):
        window.EncoderCommand.setMinimumWidth(340)

    # Remove awkward mini horizontal scrollbar under Render Preview button
    if hasattr(window, "RenderedPreviewControlsContainer"):
        for sa in window.RenderedPreviewControlsContainer.findChildren(QScrollArea):
            sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

    # Put ETA / FPS / STATUS cleanly on one compact horizontal row
    if hasattr(window, "infoSubContainer") and window.infoSubContainer.layout():
        old_lay = window.infoSubContainer.layout()
        row_widget = QWidget(window.infoSubContainer)
        row_lay = QHBoxLayout(row_widget)
        row_lay.setContentsMargins(6, 4, 6, 4)
        row_lay.setSpacing(18)
        for lbl_name in ("FPS", "ETA", "STATUS"):
            lbl = getattr(window, lbl_name, None)
            if lbl is not None:
                old_lay.removeWidget(lbl)
                row_lay.addWidget(lbl)
        row_lay.addStretch(1)
        old_lay.addWidget(row_widget)

    # Make Start button clear with icon + label (remove Designer 59px maxWidth cap)
    window.startRenderButton.setText("  Старт")
    window.startRenderButton.setIconSize(QSize(16, 16))
    window.startRenderButton.setMinimumSize(QSize(98, 34))
    window.startRenderButton.setMaximumSize(QSize(140, 36))

    window.addToRenderQueueButton.setMaximumSize(QSize(260, 36))

    for btn in (window.pauseRenderButton, window.killRenderButton):
        btn.setIconSize(QSize(16, 16))
        btn.setMinimumSize(QSize(38, 34))
        btn.setMaximumSize(QSize(64, 36))

    window.progressBar.setMinimumHeight(24)
    window.progressBar.setMaximumHeight(24)

    # Keep input video info compact so all checkboxes remain immediately visible
    window.inputVideoInfoTextEdit.setMaximumHeight(140)
    window.inputVideoInfoTextEdit.setMinimumHeight(105)

    # Ensure process scroll area starts cleanly at the top
    window.scrollArea_4.verticalScrollBar().setValue(0)


def _polish_settings_tabs(window):
    # Hide NVIDIA-only TensorRT settings on macOS
    if PLATFORM == "darwin":
        for name in (
            "label_15",
            "label_21",
            "tensorrt_optimization_level",
            "label_84",
            "label_85",
            "dynamic_tensorrt_engine",
        ):
            w = getattr(window, name, None)
            if w is not None:
                w.setVisible(False)

    # Compact vertical alignment on Output, Render, and App settings tabs (no giant empty gaps)
    for container_name in ("scrollAreaWidgetContents_3", "renderSettingsContainer", "tab_4"):
        container = getattr(window, container_name, None)
        if container is not None and container.layout() is not None:
            lay = container.layout()
            lay.setContentsMargins(14, 14, 14, 14)
            lay.setSpacing(12)
            lay.addStretch(1)

    # Clean width for Settings comboboxes
    for name in ("scene_change_detection_method", "precision"):
        cb = getattr(window, name, None)
        if cb is not None:
            cb.setMinimumWidth(180)
            cb.setMaximumWidth(240)


def _polish_downloads_page(window):
    # Hide irrelevant Windows/NVIDIA backends on macOS
    if PLATFORM == "darwin":
        for attr in ("directMLBackendInstallerContainer", "pytorchBackendInstallerContainer_2"):
            w = getattr(window, attr, None)
            if w is not None:
                w.setVisible(False)

    # Pack download rows cleanly at top without giant vertical gaps
    for container_name in ("scrollAreaWidgetContents_2", "backendSelectContainer"):
        container = getattr(window, container_name, None)
        if container is not None and container.layout() is not None:
            lay = container.layout()
            lay.setContentsMargins(12, 10, 12, 10)
            lay.setSpacing(10)
            lay.addStretch(1)


def _start_live_monitor(window):
    def refresh():
        m = get_system_metrics()
        t = m["temp_c"]
        if t is not None:
            temp_str = f"Чип: {t:.0f}°C"
            color = "#34d399" if t < 70 else ("#fbbf24" if t < 82 else "#f87171")
        else:
            temp_str = "Чип: н/д"
            color = "#8c95a6"

        if hasattr(window, "_sidebarTempLabel"):
            window._sidebarTempLabel.setText(temp_str)
            window._sidebarTempLabel.setStyleSheet(f"color: {color}; font-weight: 600; font-size: 13px;")

            app_ram = m["app_ram_gb"]
            try:
                ram_limit = float(window.settings.settings.get("ram_limit_gb", "0"))
            except ValueError:
                ram_limit = 0.0
            if ram_limit > 0:
                window._sidebarRamLabel.setText(f"ОЗУ: {app_ram:.2f} / {ram_limit:.1f} ГБ")
            else:
                window._sidebarRamLabel.setText(f"ОЗУ: {app_ram:.2f} / {m['ram_total_gb']:.0f} ГБ")
            window._sidebarCpuLabel.setText(f"CPU: {m['cpu_percent']:.0f}%")

        if hasattr(window, "_settingsLiveTempLabel"):
            window._settingsLiveTempLabel.setText(temp_str)
            window._settingsLiveTempLabel.setStyleSheet(
                f"color: {color}; background-color: #1c212c; border: 1px solid #2b3242; "
                "border-radius: 7px; padding: 3px 9px; font-weight: 600; font-size: 12px;"
            )

    timer = QTimer(window)
    timer.timeout.connect(refresh)
    timer.start(1500)
    window._macMonitorTimer = timer
    refresh()


def apply_macos_overhaul(window):
    # Tighten outer window & central widget margins
    window.setMinimumSize(1020, 660)
    window.resize(1120, 720)

    for w in (window.centralwidget, window.centralWidget, window.mainWindowContainer):
        if w.layout():
            w.layout().setContentsMargins(6, 6, 6, 6)
            w.layout().setSpacing(8)

    for page in (window.homePage, window.procPage, window.settingsPage, window.downloadPage):
        _tighten_layouts(page, max_margin=8, max_spacing=6)

    _setup_sidebar(window)
    _polish_home_page(window)
    _polish_process_page(window)
    _polish_settings_tabs(window)
    _polish_downloads_page(window)

    # Insert new "Ресурсы Mac" tab as first tab in Settings
    mac_res_tab = _build_mac_resources_tab(window)
    window.tabWidget.insertTab(0, mac_res_tab, "Ресурсы Mac")
    window.tabWidget.setCurrentIndex(0)

    _start_live_monitor(window)
