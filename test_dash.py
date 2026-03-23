import urllib.request
import urllib.parse
from http.cookiejar import CookieJar
import urllib.error

cj = CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
data = urllib.parse.urlencode({'email': 'nikhil123@gmail.com', 'password': 'pass-12345', 'role': 'doctor'}).encode('utf-8')

try:
    resp = opener.open("http://127.0.0.1:5000/login", data=data)
    try:
        resp2 = opener.open("http://127.0.0.1:5000/doctor/dashboard")
        print("HTTP Status:", resp2.getcode())
        print("Success! First 200 chars:\n", resp2.read().decode('utf-8')[:200])
    except urllib.error.HTTPError as e:
        print("HTTP Error:", e.code)
        print("Error Body:\n", e.read().decode('utf-8'))
except Exception as e:
    print("Login Error:", e)
