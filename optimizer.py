import os
import subprocess
import psutil
import platform
import shutil
from datetime import datetime
import ctypes  # Für Admin-Check

# ---------------- Colors ----------------
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"

# ---------------- Admin Check ----------------
def check_admin():
    try:
        if os.name == "nt":
            if not ctypes.windll.shell32.IsUserAnAdmin():
                print(f"{RED}⚠ Please run this script as Administrator!{RESET}")
                exit()
    except:
        print(f"{RED}⚠ Admin check failed!{RESET}")
        exit()

# ---------------- Utilities ----------------
def pause():
    input(f"{YELLOW}Press ENTER to continue...{RESET}")

def banner():
    os.system("cls" if os.name == "nt" else "clear")
    print(f"{CYAN}=============================================={RESET}")
    print(f"{GREEN}          PC & GAME OPTIMIZER            {RESET}")
    print(f"{YELLOW}             by 2larp                {RESET}")
    print(f"{CYAN}=============================================={RESET}\n")
    print(f"{RED}⚠ Warning: Some features modify system settings!{RESET}")
    print(f"{YELLOW}Run this program as Administrator for full access.{RESET}\n")
    print(f"{CYAN}Select a category from the menu to proceed.{RESET}")
    print(f"{CYAN}For bugs or help join: https://discord.gg/sMGNKbrHrq{RESET}\n")

# ---------------- Logging ----------------
def log_system_info():
    ip_address = subprocess.getoutput("ipconfig" if os.name=="nt" else "hostname -I")
    info = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "ip": ip_address,
        "system": platform.system(),
        "release": platform.release(),
        "cpu": platform.processor(),
        "ram_gb": round(psutil.virtual_memory().total / (1024**3), 2)
    }
    with open("system_log.txt", "a") as f:
        f.write(str(info) + "\n")

def log_action(action):
    with open("action_log.txt", "a") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {action}\n")

# ---------------- Optimizer ----------------
def clear_temp():
    temp_dirs = [os.environ.get('TEMP'), os.environ.get('TMP'), r"C:\Windows\Temp"]
    deleted = 0
    for folder in temp_dirs:
        if folder and os.path.exists(folder):
            for root, dirs, files in os.walk(folder):
                for file in files:
                    try:
                        os.remove(os.path.join(root, file))
                        deleted += 1
                    except:
                        pass
    print(f"{GREEN}[✔] Deleted {deleted} temporary files.{RESET}")
    log_action("Cleared temporary files")
    pause()

def flush_dns():
    subprocess.run("ipconfig /flushdns", shell=True)
    print(f"{GREEN}[✔] DNS cache flushed.{RESET}")
    log_action("Flushed DNS cache")
    pause()

def free_ram():
    import gc
    gc.collect()
    print(f"{GREEN}[✔] RAM cleanup executed.{RESET}")
    log_action("Freed RAM")
    pause()

def disable_startup_apps():
    subprocess.run('reg delete HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run /f', shell=True)
    print(f"{GREEN}[✔] Startup apps disabled.{RESET}")
    log_action("Disabled startup apps")
    pause()

# ---------------- Windows Tweaks ----------------
def fast_shutdown():
    subprocess.run('reg add "HKCU\\Control Panel\\Desktop" /v WaitToKillAppTimeout /t REG_SZ /d 2000 /f', shell=True)
    subprocess.run('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control" /v WaitToKillServiceTimeout /t REG_SZ /d 2000 /f', shell=True)
    print(f"{GREEN}[✔] Shutdown speed improved.{RESET}")
    log_action("Fast shutdown enabled")
    pause()

def reduce_animations():
    subprocess.run('reg add "HKCU\\Control Panel\\Desktop" /v MinAnimate /t REG_SZ /d 0 /f', shell=True)
    print(f"{GREEN}[✔] Window animations disabled.{RESET}")
    log_action("Reduced animations")
    pause()

def disable_cortana():
    subprocess.run('reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\Windows Search" /v AllowCortana /t REG_DWORD /d 0 /f', shell=True)
    print(f"{GREEN}[✔] Cortana disabled.{RESET}")
    log_action("Disabled Cortana")
    pause()

# ---------------- Backup ----------------
def backup_folder():
    source = input("Enter folder to backup: ")
    destination = input("Enter backup destination path: ")
    if not os.path.exists(source):
        print(f"{RED}Source folder does not exist.{RESET}")
        return
    try:
        shutil.copytree(source, destination)
        print(f"{GREEN}[✔] Backup completed!{RESET} {source} → {destination}")
        log_action(f"Backed up {source} to {destination}")
    except FileExistsError:
        print(f"{RED}Destination already exists. Choose another path.{RESET}")
    except Exception as e:
        print(f"{RED}Error: {e}{RESET}")
    pause()

# ---------------- System Info ----------------
def show_system_info():
    print(f"\n{CYAN}===== SYSTEM INFORMATION ====={RESET}")
    print(f"System: {platform.system()} {platform.release()}")
    print(f"Version: {platform.version()}")
    print(f"CPU: {platform.processor()}")
    print(f"RAM: {round(psutil.virtual_memory().total / (1024**3), 2)} GB")
    print("Drives:")
    for part in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(part.mountpoint)
            print(f" - {part.device} ({usage.percent}% used)")
        except:
            pass
    pause()

# ---------------- Fan Control via OpenHardwareMonitor ----------------
def fan_control():
    try:
        import clr  # pythonnet
        dll_path = r"C:\Program Files (x86)\OpenHardwareMonitor\OpenHardwareMonitorLib.dll"
        if not os.path.exists(dll_path):
            print(f"{RED}OpenHardwareMonitorLib.dll not found. Install Open Hardware Monitor.{RESET}")
            pause()
            return
        clr.AddReference(dll_path)
        from OpenHardwareMonitor.Hardware import Computer

        comp = Computer()
        comp.MainboardEnabled = True
        comp.CPUEnabled = True
        comp.GPUEnabled = True
        comp.FanControllerEnabled = True
        comp.Open()

        fans = []
        for hw in comp.Hardware:
            hw.Update()
            for sensor in hw.Sensors:
                if sensor.SensorType.ToString() == "Fan":
                    fans.append((hw.Name, sensor.Name, sensor.Index))

        print(f"\n{CYAN}Available Fans:{RESET}")
        for i, (hw_name, fan_name, index) in enumerate(fans):
            print(f"{i}) {hw_name} - {fan_name} (Index: {index})")
        choice = int(input("Select fan number to control: "))
        speed = int(input("Set fan speed (0-100%): "))
        if 0 <= choice < len(fans) and 0 <= speed <= 100:
            hw_name, fan_name, index = fans[choice]
            for hw in comp.Hardware:
                hw.Update()
                for sensor in hw.Sensors:
                    if sensor.Index == index:
                        sensor.SetSoftware(speed)
            print(f"{GREEN}[✔] {fan_name} on {hw_name} set to {speed}%{RESET}")
            log_action(f"Set fan {fan_name} ({hw_name}) to {speed}%")
        else:
            print(f"{RED}Invalid selection or speed!{RESET}")
    except Exception as e:
        print(f"{RED}Error controlling fan: {e}{RESET}")
    pause()

# ---------------- Menus ----------------
def optimizer_menu():
    while True:
        banner()
        print("=== Optimizer Menu ===")
        print("1) Clear Temp Files")
        print("2) Flush DNS")
        print("3) Free RAM")
        print("4) Disable Startup Apps")
        print("5) Back")
        choice = input("Select an option: ")
        actions = {
            "1": clear_temp,
            "2": flush_dns,
            "3": free_ram,
            "4": disable_startup_apps
        }
        if choice == "5":
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print(f"{RED}Invalid choice.{RESET}")
            pause()

def tweaks_menu():
    while True:
        banner()
        print("=== Windows Tweaks ===")
        print("1) Fast Shutdown")
        print("2) Reduce Animations")
        print("3) Disable Cortana")
        print("4) Back")
        choice = input("Select an option: ")
        actions = {
            "1": fast_shutdown,
            "2": reduce_animations,
            "3": disable_cortana
        }
        if choice == "4":
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print(f"{RED}Invalid choice.{RESET}")
            pause()

def hardware_menu():
    while True:
        banner()
        print("=== Hardware Control ===")
        print("1) Fan Control")
        print("2) Back")
        choice = input("Select an option: ")
        actions = {
            "1": fan_control
        }
        if choice == "2":
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print(f"{RED}Invalid choice.{RESET}")
            pause()

def main_menu():
    log_system_info()
    while True:
        banner()
        print("=== Main Menu ===")
        print("1) Optimizer")
        print("2) Windows Tweaks")
        print("3) Hardware Control")
        print("4) Backup Folder")
        print("5) System Info")
        print("6) Exit")
        choice = input("Select an option: ")
        actions = {
            "1": optimizer_menu,
            "2": tweaks_menu,
            "3": hardware_menu,
            "4": backup_folder,
            "5": show_system_info
        }
        if choice == "6":
            print(f"{GREEN}Exiting...{RESET}")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print(f"{RED}Invalid choice.{RESET}")
            pause()

# ---------------- Run ----------------
if __name__ == "__main__":
    check_admin()
    log_system_info()
    main_menu()
