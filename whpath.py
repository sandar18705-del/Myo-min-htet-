import socket
import threading
import ssl
import sys

# ====================================================
# [ အပိုင်း ၁ ] - ကွန်ရက်နှင့် ဆာဗာ အခြေခံ သတ်မှတ်ချက်များ
# ====================================================
TARGET_IP = "165.245.186.126"
TARGET_PORT = 80
HOST_HEADER = "portal-as.ruijienetworks.com"
PATH_ROOT = "/"

# UI ရောင်စုံစနစ်
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"
BOLD = "\033[1m"

# ရလဒ်များအား စုဆောင်းသိမ်းဆည်းရန် Global Variables
whitelist_results = {}
vps_bypass_success = False
vps_status_response = "No Response"

def print_main_header():
    print(f"""
{CYAN}{BOLD}====================================================
      ____  _   _ ___  __     __    _     _ 
     / ___|| \\ | |_ _| \\ \\   / /_ _| |   (_)
     \\___ \\|  \\| || |   \\ \\ / / _` | |   | |
      ___) | |\\  || |    \\ V / (_| | |___| |
     |____/|_| \\_|___|    \\_/ \\__,_|_____|_|
                                            
      >> UNIFIED HOST & PATH DIAGNOSTIC TOOL <<
===================================================={RESET}
[*] အပိုင်း (၁) - ပြင်ပ Whitelist Host များအား ပြိုင်တူ စစ်ဆေးနေပါသည်...
----------------------------------------------------""")

def check_individual_host(host, port=80):
    """wh3.py မှ မူရင်း Whitelist စစ်ဆေးခြင်း လုပ်ဆောင်ချက်"""
    global whitelist_results
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(4.0)
        
        if port == 443:
            context = ssl.create_default_context()
            s = context.wrap_socket(s, server_hostname=host)
            
        s.connect((host, port))
        http_request = f"GET / HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n"
        s.sendall(http_request.encode())
        
        response = s.recv(1024).decode('utf-8', errors='ignore')
        s.close()
        
        lines = response.split('\r\n')
        status_line = lines[0] if lines else "No Response"
        is_redirected = "302" in status_line or "301" in status_line or "Location:" in response
        
        if host == "192.168.99.254":
            if "200" in status_line:
                print(f"{GREEN}[🟢 REAL FOUND]{RESET} {host} -> Local Portal Open ({status_line})")
                whitelist_results[host] = True
            else:
                print(f"{RED}[🔴 BLOCKED]{RESET} {host} -> Gateway Closed ({status_line})")
                whitelist_results[host] = False
        else:
            if is_redirected:
                print(f"{RED}[🔴 FAKE/REDIRECTED]{RESET} {host} -> Firewall Blocked ({status_line})")
                whitelist_results[host] = False
            elif "200" in status_line or "400" in status_line or "403" in status_line:
                print(f"{GREEN}[🟢 REAL WHITELIST]{RESET} {host} -> Server Handshake Match ({status_line})")
                whitelist_results[host] = True
            else:
                print(f"{RED}[🔴 BLOCKED]{RESET} {host} -> Connection Refused ({status_line})")
                whitelist_results[host] = False
                
    except Exception:
        print(f"{RED}[❌ ERROR]{RESET} {host}:{port} -> Connection Failed")
        whitelist_results[host] = False

def check_vps_path():
    """path.py မှ မူရင်း VPS Path (/) စစ်ဆေးခြင်း လုပ်ဆောင်ချက်"""
    global vps_bypass_success, vps_status_response
    print(f"\n{CYAN}----------------------------------------------------{RESET}")
    print(f"[*] အပိုင်း (၂) - မိမိ VPS ၏ Path ({PATH_ROOT}) အား စစ်ဆေးနေပါသည်...")
    print(f"{YELLOW}[~] Analyzing Connection to:{RESET} {TARGET_IP}:{TARGET_PORT}")
    
    http_request = (
        f"GET {PATH_ROOT} HTTP/1.1\r\n"
        f"Host: {HOST_HEADER}\r\n"
        f"User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)\r\n"
        f"Connection: keep-alive\r\n\r\n"
    )
    
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5.0)
        s.connect((TARGET_IP, TARGET_PORT))
        s.sendall(http_request.encode())
        response = s.recv(1024).decode(errors='ignore')
        s.close()
        
        if response:
            vps_status_response = response.splitlines()[0]
            print(f"📡 VPS Response -> {vps_status_response}")
            if "400" in vps_status_response or "101" in vps_status_response:
                vps_bypass_success = True
            else:
                vps_bypass_success = False
        else:
            vps_status_response = "Empty Response"
            vps_bypass_success = False
            
    except Exception as e:
        vps_status_response = f"Connection Error ({type(e).__name__})"
        vps_bypass_success = False

def print_consolidated_ui():
    """ရလဒ်နှစ်ခုလုံးကို ခြုံငုံပြီး Logo Banner ဖြင့် ပြသပေးသည့် အပိုင်း"""
    print(f"\n{CYAN}===================================================={RESET}")
    print(f"{BOLD}           🎯 CONSOLIDATED DIAGNOSTIC REPORT          {RESET}")
    print(f"{CYAN}===================================================={RESET}")
    
    # ၁။ Whitelist Status Summary များကို အရင်ဖော်ပြခြင်း
    print(f"{BOLD}[၁] External Whitelist Status:{RESET}")
    for host, status in whitelist_results.items():
        status_str = f"{GREEN}🟢 PASSED{RESET}" if status else f"{RED}🔴 BLOCKED{RESET}"
        print(f"    • {host:<30} -> {status_str}")
        
    print(f"\n{BOLD}[၂] Inbound VPS Path Status:{RESET}")
    path_str = f"{GREEN}🟢 OPEN ({vps_status_response}){RESET}" if vps_bypass_success else f"{RED}🔴 CLOSED ({vps_status_response}){RESET}"
    print(f"    • Target Path ('{PATH_ROOT}') {' ':<13} -> {path_str}")
    
    # ၂။ အခြေအနေနှစ်ခုလုံးအပေါ် မူတည်ပြီး Final Logo ထုတ်ပေးခြင်း
    # Whitelist ထဲတွင် အနည်းဆုံးတစ်ခု အောင်မြင်ပြီး VPS Path လည်း အောင်မြင်မှ မီးစိမ်းပြမည်
    any_whitelist_passed = any(whitelist_results.values())
    
    if any_whitelist_passed and vps_bypass_success:
        print("\n" + "=" * 65)
        print(f"{GREEN}{BOLD} 🟢 FINAL RESULT: ALL CRITERIA PASSED!{RESET}")
        print(f"{GREEN} ██████╗██╗   ██╗ ██████╗ ██████╗███████╗███████╗███████╗\n"
              "██╔════╝██║   ██║██╔════╝██╔════╝██╔════╝██╔════╝██╔════╝\n"
              "██║     ██║   ██║██║     ██║     █████╗  ███████╗███████╗\n"
              "██║     ██║   ██║██║     ██║     ██╔══╝  ╚════██║╚════██║\n"
              "╚██████╗╚██████╔╝╚██████╗╚██████╗███████╗███████║███████║\n"
              " ╚═════╝ ╚═════╝  ╚═════╝ ╚═════╝╚══════╝╚══════╝╚══════╝" + RESET)
        print(f"    {BOLD}[ SUCCESS ] - WHITELIST MATCHED & ROOT PATH POINTER IS ALIVE! 🎉{RESET}")
        print("=" * 65)
    else:
        print("\n" + "=" * 65)
        print(f"{RED}{BOLD} 🔴 FINAL RESULT: CRITERIA FAILED / PARTIAL ONLY!{RESET}")
        print(f"{RED}███████╗ █████╗ ██╗██╗     ███████╗██████╗ \n"
              "██╔════╝██╔══██╗██║██║     ██╔════╝██╔══██╗\n"
              "█████╗  ███████║██║██║     █████╗  ██║  ██║\n"
              "██╔══╝  ██╔══██║██║██║     ██╔══╝  ██║  ██║\n"
              "██║     ██║  ██║██║███████╗███████╗██████╔╝\n"
              "╚═╝     ╚═╝  ╚═╝╚═╝╚══════╝╚══════╝╚═════╝" + RESET)
        print(f"    {BOLD}[ FAILED ] - CHECK FAILED (HOST OR VPS PATH IS BLOCKED) ❌{RESET}")
        print("=" * 65)

if __name__ == "__main__":
    print_main_header()
    
    # wh3.py အတိုင်း စစ်ဆေးမည့် ၎င်းပြင်ပ host များစာရင်း
    bug_hosts = [
        ("ruijienetworks.com", 80),
        ("cloud-as.ruijienetworks.com", 443),
        ("portal-as.ruijienetworks.com", 443),
        ("192.168.99.254", 80)
    ]
    
    # Thread များဖြင့် တစ်ပြိုင်နက်ပစ်လွှတ်ခြင်း
    threads = []
    for host, port in bug_hosts:
        t = threading.Thread(target=check_individual_host, args=(host, port))
        threads.append(t)
        t.start()
        
    for t in threads:
        t.join()
        
    # Phase 2: VPS Path စစ်ဆေးခြင်း လုပ်ငန်းစဉ်သို့ ဆက်သွားခြင်း
    check_vps_path()
    
    # Phase 3: ရလဒ်များအား စုစည်း၍ မျက်နှာပြင်ပေါ်တင်ပြခြင်း
    print_consolidated_ui()
    print("\n[Diagnostic finished]")
