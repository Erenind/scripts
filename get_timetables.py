# -*- coding: utf-8 -*-
import re
import sys
import getpass
import requests
from bs4 import BeautifulSoup
import execjs

JW_BASE   = "https://newjw.cau.edu.cn"
SSO_ENTRY = f"{JW_BASE}/jsxsd/sso.jsp?jumpUrl=/xsxk/xklc_list"
KB_URL    = f"{JW_BASE}/jsxsd/framework/mainV_index_loadkb_zgnydx.jsp"
KB_PARAMS = {
    "rq":        "2026-09-14",
    "sjmsValue": "5808FF694AF047C8BAD21BB2EAB9C9CE",
    "xnxq01id":  "2026-2027-1",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:156.0) Gecko/20100101 Firefox/156.0",
    "Accept-Language": "zh-CN,en-US;q=0.9,en;q=0.8",
}

# ===== 加载 des.js =====
with open("./des.js", "r", encoding="utf-8") as f:
    DES_JS = f.read()

CTX = execjs.compile(DES_JS)

def enc(u: str, p: str, lt: str) -> str:
    """等价于 JS: strEnc(u+p+lt, '1', '2', '3')"""
    return CTX.call("strEnc", u + p + lt, "1", "2", "3")

def main():
    if len(sys.argv) >= 3:
        username, password = sys.argv[1], sys.argv[2]
    else:
        username = input("onecas 账号（学号）: ").strip()
        password = getpass.getpass("onecas 密码: ")

    s = requests.Session()
    s.headers.update(HEADERS)

    # ---------- 1. 访问 SSO 入口，到 onecas 登录页 ----------
    print("[1] 打开 SSO 入口 ...")
    r = s.get(SSO_ENTRY, allow_redirects=True, timeout=15)
    print("    当前 URL:", r.url)

    # ---------- 2. 解析表单隐藏字段 ----------
    soup = BeautifulSoup(r.text, "html.parser")
    form = soup.find("form", {"id": "loginForm"})
    if form is None:
        print("[失败] 未找到 loginForm，页面可能不是登录页。")
        print(r.text[:800])
        sys.exit(1)

    action = form.get("action")
    if not action:
        print("[失败] loginForm 没有 action。")
        sys.exit(1)
    if action.startswith("/"):
        action = "https://onecas.cau.edu.cn" + action

    # 收集所有 hidden
    hidden = {}
    for inp in form.select("input[type=hidden]"):
        name = inp.get("name")
        if name:
            hidden[name] = inp.get("value", "")

    lt = hidden.get("lt")
    if not lt:
        print("[失败] 未找到 lt 字段，无法完成 CAS 登录。")
        sys.exit(1)
    print(f"    lt = {lt}")

    # ---------- 3. 计算加密后的 rsa ----------
    rsa_val = enc(username, password, lt)
    print(f"    rsa = {rsa_val[:32]}... (len={len(rsa_val)})")

    # ---------- 4. POST 登录表单 ----------
    data = {
        "ul":        str(len(username)),
        "pl":        str(len(password)),
        "rsa":       rsa_val,
        "sl":        "0",
        "lt":        lt,
        "execution": hidden.get("execution", "e1s1"),
        "_eventId":  hidden.get("_eventId", "submit"),
    }
    print("[2] 提交 CAS 登录 ...")
    r = s.post(action, data=data, allow_redirects=True, timeout=20)
    print("    登录后 URL:", r.url)

    if "newjw.cau.edu.cn" not in r.url:
        print("[失败] 未跳回教务系统，可能密码错误或触发风控。")
        # 打印错误提示
        m = re.search(r'id="errormsghide"[^>]*>([^<]+)', r.text)
        if m:
            print("    服务端提示:", m.group(1).strip())
        else:
            print("    页面片段:", r.text[:500].replace("\n", " "))
        sys.exit(1)

    js = [c.name for c in s.cookies]
    print("    Session Cookie:", js)

    # ---------- 5. 拉取课表 ----------
    print("[3] 请求课表片段 ...")
    headers = {
        "Referer": f"{JW_BASE}/jsxsd/framework/xsMainV_new_zgnydx.jsp?t1=1&jumpUrl=/xsxk/xklc_list",
        "X-Requested-With": "XMLHttpRequest",
        "Accept": "text/html, */*; q=0.01",
    }
    r = s.get(KB_URL, params=KB_PARAMS, headers=headers, timeout=15)
    r.encoding = r.apparent_encoding or "utf-8"

    with open("kb.html", "w", encoding="utf-8") as f:
        f.write(r.text)
    print(f"[4] 已保存 kb.html（{len(r.text)} 字符）")

if __name__ == "__main__":
    main()