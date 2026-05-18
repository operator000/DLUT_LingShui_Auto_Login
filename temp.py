import re
import urllib.request
import urllib.error
from urllib.parse import urlparse, parse_qs

def get_redirect_url() -> str:
    """
    使用 urllib 请求外部网址，捕获网关重定向的 Location 并返回完整的重定向 URL
    """
    test_url="http://www.baidu.com"
    # 构造一个基本的请求头，模拟浏览器
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    req = urllib.request.Request(test_url, headers=headers)
    
    # 发送请求
    opener = urllib.request.build_opener(urllib.request.HTTPRedirectHandler)
    response = opener.open(req, timeout=5)
    if response.status == 200:
        body = response.read().decode('utf-8')
        print(f'正确收到重定向请求：{body}')
        script_pattern = r"top\.self\.location\.href='([^']+)'"
        m = re.search(script_pattern, body)
        if not m:
            print("未找到script跳转链接")
            exit(1)
        location = m.group(1)
        print(f"[script跳转] {location}")
        return location
    else:
        print(f'请求Error:{response.status}')

# 使用
redirect_url = get_redirect_url()
if redirect_url:
    # 解析 query string
    parsed = urlparse(redirect_url)
    query_string = parsed.query
    print(f"queryString: {query_string}")
    # 现在可以用这个 query_string 去构造登录 POST 请求
else:
    print("获取重定向失败")