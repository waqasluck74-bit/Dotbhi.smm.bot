from flask import Flask, request, jsonify
from flask_cors import CORS
import requests, random, string, time, urllib3
import re

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
app = Flask(__name__)
CORS(app)

def gen_id(): return ''.join(random.choices(string.digits, k=19))

def get_proxies():
    try:
        res = requests.get("https://api.proxyscrape.com/v2/?request=displayproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all", timeout=10)
        return [p for p in res.text.split("\r\n") if p.strip() != ""][:50]
    except:
        return []

def get_video_id(link):
    if "video/" in link:
        match = re.search(r'video/(\d+)', link)
        if match: return match.group(1)
    
    try:
        res = requests.get(link, allow_redirects=True, timeout=10)
        match = re.search(r'video/(\d+)', res.url)
        if match: return match.group(1)
    except:
        pass
    return None

@app.route('/api/add', methods=['POST'])
def add_order():
    data = request.json
    if not data:
        return jsonify({"status": "error", "message": "No data received"}), 400
        
    link = data.get('link')
    qty = int(data.get('qty', 1000))
    
    video_id = get_video_id(link)
    if not video_id:
        return jsonify({"status": "error", "message": "Invalid TikTok Link"}), 400

    proxies = get_proxies()
    if not proxies:
        return jsonify({"status": "error", "message": "Proxy fetch failed. Try again."}), 500

    success = 0
    url = "https://api16-normal-c-useast1a.tiktokv.com/aweme/v1/aweme/play/"
    
    for proxy in proxies:
        if success >= qty: break
        proxy_dict = {"http": f"http://{proxy}", "https": f"http://{proxy}"}
        headers = {
            "User-Agent": "com.zhiliaoapp.musically/2022600030 (Linux; U; Android 12; en_US; Pixel 6; Build/SQ3A.220705.004; Cronet/58.0.2991.0)",
            "X-Gorgon": "8404b04c000a4f3c8e5f",
        }
        params = {"aweme_id": video_id, "device_id": gen_id(), "iid": gen_id()}
        
        try:
            r = requests.post(url, headers=headers, params=params, proxies=proxy_dict, timeout=5, verify=False)
            if r.status_code == 200:
                success += 1
        except:
            pass

    return jsonify({"status": "success", "sent": success})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)