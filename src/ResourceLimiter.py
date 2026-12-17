import ctypes
from ctypes import byref, c_char_p, c_double, c_int, c_long, c_void_p
import os
import signal
import sys
import threading
import time
import psutil


# Apple Silicon HID temperature sensor reader (no sudo required)
class MacThermalReader:
    def __init__(self):
        self._available = False
        self._client = None
        if sys.platform != "darwin":
            return
        try:
            self._cf = ctypes.cdll.LoadLibrary(
                "/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation"
            )
            self._iokit = ctypes.cdll.LoadLibrary(
                "/System/Library/Frameworks/IOKit.framework/IOKit"
            )

            self._cf.CFStringCreateWithCString.argtypes = [c_void_p, c_char_p, c_int]
            self._cf.CFStringCreateWithCString.restype = c_void_p
            self._cf.CFNumberCreate.argtypes = [c_void_p, c_int, c_void_p]
            self._cf.CFNumberCreate.restype = c_void_p
            self._cf.CFDictionaryCreate.argtypes = [
                c_void_p, c_void_p, c_void_p, c_long, c_void_p, c_void_p
            ]
            self._cf.CFDictionaryCreate.restype = c_void_p
            self._cf.CFArrayGetCount.argtypes = [c_void_p]
            self._cf.CFArrayGetCount.restype = c_long
            self._cf.CFArrayGetValueAtIndex.argtypes = [c_void_p, c_long]
            self._cf.CFArrayGetValueAtIndex.restype = c_void_p
            self._cf.CFStringGetCString.argtypes = [c_void_p, c_char_p, c_long, c_int]
            self._cf.CFStringGetCString.restype = c_int
            self._cf.CFRelease.argtypes = [c_void_p]
            self._cf.CFRelease.restype = None

            self._iokit.IOHIDEventSystemClientCreate.argtypes = [c_void_p]
            self._iokit.IOHIDEventSystemClientCreate.restype = c_void_p
            self._iokit.IOHIDEventSystemClientSetMatching.argtypes = [c_void_p, c_void_p]
            self._iokit.IOHIDEventSystemClientCopyServices.argtypes = [c_void_p]
            self._iokit.IOHIDEventSystemClientCopyServices.restype = c_void_p
            self._iokit.IOHIDServiceClientCopyProperty.argtypes = [c_void_p, c_void_p]
            self._iokit.IOHIDServiceClientCopyProperty.restype = c_void_p
            self._iokit.IOHIDServiceClientCopyEvent.argtypes = [c_void_p, c_long, c_int, c_long]
            self._iokit.IOHIDServiceClientCopyEvent.restype = c_void_p
            self._iokit.IOHIDEventGetFloatValue.argtypes = [c_void_p, c_int]
            self._iokit.IOHIDEventGetFloatValue.restype = c_double

            k1 = self._cfstr("PrimaryUsagePage")
            k2 = self._cfstr("PrimaryUsage")
            v1_int = c_int(0xFF00)
            v2_int = c_int(5)
            v1 = self._cf.CFNumberCreate(None, 3, byref(v1_int))
            v2 = self._cf.CFNumberCreate(None, 3, byref(v2_int))
            keys = (c_void_p * 2)(k1, k2)
            vals = (c_void_p * 2)(v1, v2)
            matching = self._cf.CFDictionaryCreate(None, keys, vals, 2, None, None)

            self._client = self._iokit.IOHIDEventSystemClientCreate(None)
            if self._client:
                self._iokit.IOHIDEventSystemClientSetMatching(self._client, matching)
                self._prod_key = self._cfstr("Product")
                self._available = True

            for ref in (k1, k2, v1, v2, matching):
                if ref:
                    self._cf.CFRelease(ref)
        except Exception:
            self._available = False

    def _cfstr(self, text: str):
        return self._cf.CFStringCreateWithCString(None, text.encode("utf-8"), 0x08000100)

    def read_soc_temp(self) -> float | None:
        if not self._available or not self._client:
            return None
        services = None
        try:
            services = self._iokit.IOHIDEventSystemClientCopyServices(self._client)
            if not services:
                return None
            count = self._cf.CFArrayGetCount(services)
            die_temps = []
            all_temps = []
            buf = ctypes.create_string_buffer(128)
            for i in range(count):
                svc = self._iokit.IOHIDEventSystemClientCopyServices and self._cf.CFArrayGetValueAtIndex(services, i)
                if not svc:
                    continue
                ev = self._iokit.IOHIDServiceClientCopyEvent(svc, 15, 0, 0)
                if not ev:
                    continue
                try:
                    temp = float(self._iokit.IOHIDEventGetFloatValue(ev, 15 << 16))
                finally:
                    self._cf.CFRelease(ev)
                if not (15.0 <= temp <= 115.0):
                    continue
                all_temps.append(temp)
                name_cf = self._iokit.IOHIDServiceClientCopyProperty(svc, self._prod_key)
                if name_cf:
                    try:
                        if self._cf.CFStringGetCString(name_cf, buf, 128, 0x08000100):
                            name = buf.value.decode("utf-8", errors="ignore").lower()
                            if any(tag in name for tag in ("tdie", "soc", "gpu", "cpu", "pmgr")):
                                die_temps.append(temp)
                    finally:
                        self._cf.CFRelease(name_cf)
            if die_temps:
                return round(max(die_temps), 1)
            if all_temps:
                return round(max(all_temps), 1)
            return None
        except Exception:
            return None
        finally:
            if services:
                self._cf.CFRelease(services)


_thermal_reader = MacThermalReader()


def get_soc_temperature() -> float | None:
    return _thermal_reader.read_soc_temp()


def get_app_ram_gb() -> float:
    # Sum RSS of main app process plus all child render/backend/ffmpeg processes
    try:
        me = psutil.Process(os.getpid())
        procs = [me] + me.children(recursive=True)
        total_rss = 0
        for p in procs:
            try:
                total_rss += p.memory_info().rss
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return round(total_rss / (1024 ** 3), 2)
    except Exception:
        return 0.0


def get_system_metrics() -> dict:
    vm = psutil.virtual_memory()
    return {
        "temp_c": get_soc_temperature(),
        "cpu_percent": psutil.cpu_percent(interval=None),
        "app_ram_gb": get_app_ram_gb(),
        "ram_used_gb": round(vm.used / (1024 ** 3), 1),
        "ram_total_gb": round(vm.total / (1024 ** 3), 1),
    }


def build_render_env(settings_dict: dict) -> dict:
    env = os.environ.copy()
    try:
        threads = int(settings_dict.get("cpu_threads", "0"))
    except ValueError:
        threads = 0

    if threads > 0:
        t_str = str(threads)
        env["OMP_NUM_THREADS"] = t_str
        env["MKL_NUM_THREADS"] = t_str
        env["OPENBLAS_NUM_THREADS"] = t_str
        env["VECLIB_MAXIMUM_THREADS"] = t_str
        env["NUMEXPR_NUM_THREADS"] = t_str
        env["TORCH_NUM_THREADS"] = t_str

    try:
        ram_limit_gb = float(settings_dict.get("ram_limit_gb", "0"))
    except ValueError:
        ram_limit_gb = 0.0

    if ram_limit_gb > 0:
        total_gb = psutil.virtual_memory().total / (1024 ** 3)
        ratio = max(0.35, min(0.95, ram_limit_gb / max(total_gb, 1.0)))
        env["PYTORCH_MPS_HIGH_WATERMARK_RATIO"] = f"{ratio:.2f}"
        env["PYTORCH_MPS_LOW_WATERMARK_RATIO"] = f"{max(0.25, ratio - 0.15):.2f}"

    return env


# Process tree CPU %, thermal, and RAM RSS limiter
class RenderResourceController:
    def __init__(self, pid: int, settings_obj):
        self.pid = pid
        self.settings_obj = settings_obj
        self._stop_event = threading.Event()
        self._thread = None
        self._cooling = False
        self.status_note = ""

    def start(self):
        if sys.platform == "win32":
            return
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop_event.set()
        self._signal_tree(signal.SIGCONT)
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)

    def _get_tree(self) -> list[psutil.Process]:
        try:
            root = psutil.Process(self.pid)
            procs = [root] + root.children(recursive=True)
            return [p for p in procs if p.is_running()]
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return []

    def _signal_tree(self, sig):
        for proc in self._get_tree():
            try:
                os.kill(proc.pid, sig)
            except (ProcessLookupError, PermissionError, OSError):
                pass

    def _tree_rss_gb(self, procs: list[psutil.Process]) -> float:
        total = 0
        for p in procs:
            try:
                total += p.memory_info().rss
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return total / (1024 ** 3)

    def _loop(self):
        window = 0.16
        try:
            while not self._stop_event.is_set():
                procs = self._get_tree()
                if not procs:
                    break

                cfg = self.settings_obj.settings
                enabled = cfg.get("resource_limiter_enabled", "True") == "True"
                if not enabled:
                    self._cooling = False
                    self.status_note = ""
                    self._signal_tree(signal.SIGCONT)
                    self._stop_event.wait(0.4)
                    continue

                try:
                    cpu_limit = max(15, min(100, int(cfg.get("cpu_limit_percent", "80"))))
                except ValueError:
                    cpu_limit = 80
                try:
                    temp_limit = float(cfg.get("temp_limit_c", "80"))
                except ValueError:
                    temp_limit = 80.0
                try:
                    ram_limit_gb = float(cfg.get("ram_limit_gb", "0"))
                except ValueError:
                    ram_limit_gb = 0.0

                temp = get_soc_temperature()
                if temp is not None and temp_limit > 0:
                    if temp >= temp_limit:
                        self._cooling = True
                    elif self._cooling and temp <= (temp_limit - 3.5):
                        self._cooling = False

                if self._cooling:
                    self.status_note = f"Охлаждение ({temp:.0f}°C)"
                    self._signal_tree(signal.SIGSTOP)
                    self._stop_event.wait(0.8)
                    self._signal_tree(signal.SIGCONT)
                    self._stop_event.wait(0.08)
                    continue

                if ram_limit_gb > 0:
                    rss_gb = self._tree_rss_gb(procs)
                    if rss_gb >= ram_limit_gb:
                        self.status_note = f"Лимит ОЗУ ({rss_gb:.1f}/{ram_limit_gb:.1f} ГБ)"
                        self._signal_tree(signal.SIGSTOP)
                        self._stop_event.wait(0.45)
                        self._signal_tree(signal.SIGCONT)
                        self._stop_event.wait(0.12)
                        continue

                self.status_note = ""
                if cpu_limit < 100:
                    run_time = window * (cpu_limit / 100.0)
                    sleep_time = max(0.01, window - run_time)
                    self._signal_tree(signal.SIGCONT)
                    self._stop_event.wait(run_time)
                    if self._stop_event.is_set():
                        break
                    self._signal_tree(signal.SIGSTOP)
                    self._stop_event.wait(sleep_time)
                else:
                    self._signal_tree(signal.SIGCONT)
                    self._stop_event.wait(0.35)
        finally:
            self._signal_tree(signal.SIGCONT)
