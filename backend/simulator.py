import requests
import json
import time
import socket

API_URL = "http://127.0.0.1:8080/ingest"

HEADERS = {
    "Content-Type": "application/json",
    "authorization": "1122" 
}

# 1. ข้อมูลจำลองจาก API 
api_log = {
    "tenant": "demo",
    "source": "api",
    "event_type": "app_login_failed",
    "user": "alice",
    "ip": "203.0.113.7",
    "reason": "wrong password"
}

# 2. ข้อมูลจำลองจาก CrowdStrike 
crowdstrike_log = {
    "tenant": "demoA",
    "source": "crowdstrike",
    "event_type": "malware_detected",
    "host": "WIN10-01",
    "process": "powershell.exe",
    "severity": 8,
    "action": "quarantine"
}

# 3. ข้อมูลจำลองจาก M365 
m365_log = {
    "tenant": "demoB",
    "source": "m365",
    "event_type": "UserLoggedIn",
    "user": "bob@demo.local",
    "ip": "198.51.100.23",
    "status": "Success"
}

logs_to_send = [api_log, crowdstrike_log, m365_log]

print("กำลังเริ่มส่ง Log เข้าสู่ระบบ...")
for log in logs_to_send:
    try:
        response = requests.post(API_URL, json=log, headers=HEADERS)
        if response.status_code == 200:
            print(f"[SUCCESS] ส่ง Log จาก {log['source']} สำเร็จ! (ID: {response.json().get('log_id')})")
        else:
            print(f"[FAILED] ส่งไม่ผ่าน HTTP {response.status_code}: {response.text}")
    except Exception as e:
        print(f"[ERROR] ไม่สามารถเชื่อมต่อกับเซิร์ฟเวอร์ได้: {e}")
    
# 4. ข้อมูลจำลองจาก Firewall 
syslog_msg = "<134>Aug 20 12:44:56 fw01 vendor demo product ngfw action=deny src=10.0.1.10 dst=8.8.8.8 spt=5353 dpt=53 proto=udp msg=DNS blocked policy Block-DNS"

try:
    # ส่งข้อความ เข้าไปที่พอร์ต 514
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.sendto(syslog_msg.encode('utf-8'), ("127.0.0.1", 514))
    print(f" [SUCCESS] ส่ง Log จาก firewall สำเร็จ! (ผ่าน Syslog UDP Port 514)")
except Exception as e:
    print(f" [ERROR] ส่ง Syslog ไม่สำเร็จ: {e}")

    time.sleep(1) # หน่วงเวลา 1 วินาที