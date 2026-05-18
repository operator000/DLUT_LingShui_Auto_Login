#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大连理工大学校园网自动登录脚本
基于 auth.dlut.edu.cn 的 ePortal 认证系统
"""

import sys
import json
import re
import requests
from urllib.parse import quote, urlparse, parse_qs
import urllib.request

BASE_URL = "http://auth.dlut.edu.cn"
INDEX_PATH = "/eportal/index.jsp"
PAGEINFO_URL = f"{BASE_URL}/eportal/InterFace.do?method=pageInfo"
LOGIN_URL = f"{BASE_URL}/eportal/InterFace.do?method=login"


def double_encode(s: str) -> str:
    """模拟 JS 的 encodeURIComponent(encodeURIComponent(s))"""
    return quote(quote(s, safe=""), safe="")


def js_rsa_encrypt(plain_text: str, exponent_hex: str, modulus_hex: str) -> str:
    """
    精确模拟 security.js 中的 RSAUtils.encryptedString 函数。

    加密流程：
    1. 明文字符串 -> charCode 数组
    2. 末尾补 0x00，使长度为 chunk_size 的倍数
    3. 每 chunk_size 个字符为一组，按低8位 + 高8位*256 组成 digit
    4. Barrett 约化计算：crypt = pow(block, e, m)
    5. 每块结果转为 hex 字符串，空格连接
    """
    a = [ord(c) for c in plain_text]

    # chunkSize = 2 * (digit_count - 1)，digit_count = ceil(hex_len / 4)
    hex_len = len(modulus_hex)
    digit_count = (hex_len + 3) // 4
    chunk_size = 2 * (digit_count - 1)

    if chunk_size <= 0:
        raise ValueError("RSA 模数太短，无法计算 chunk_size")

    # 填充 0x00
    while len(a) % chunk_size != 0:
        a.append(0)

    e = int(exponent_hex, 16)
    m = int(modulus_hex, 16)
    radix = 65536  # 2^16，对应 JS 中的 biRadix

    parts = []
    for i in range(0, len(a), chunk_size):
        block = 0
        # 从低位到高位构建大整数
        for j in range(chunk_size // 2):
            k = i + 2 * j
            low = a[k]
            high = a[k + 1] if k + 1 < len(a) else 0
            digit = low + (high << 8)
            block += digit * (radix ** j)

        crypt = pow(block, e, m)
        parts.append(f"{crypt:x}")

    return " ".join(parts)


class DLUTNetAuth:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.0"
            ),
            "Accept": "*/*",
            "Accept-Language": "zh-CN,zh;q=0.9",
        })

    def get_query_string(self) -> str:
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

    def get_page_info(self, query_string: str) -> dict:
        """调用 pageInfo 接口，获取 RSA 公钥及页面配置"""
        payload = f"queryString={double_encode(query_string)}"
        headers = {
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "Referer": f"{BASE_URL}{INDEX_PATH}?{query_string}",
        }

        resp = self.session.post(PAGEINFO_URL, data=payload, headers=headers, timeout=15)
        resp.raise_for_status()

        text = resp.text.strip()
        print(f"[info] PageInfo返回：{text}")
        # 去除可能的 BOM
        if text.startswith("\ufeff"):
            text = text[1:]
        return json.loads(text)

    def login(self, username: str, password: str, service: str = "") -> dict:
        """
        执行登录。

        :param username: 学号
        :param password: 明文密码
        :param service: 运营商名称?（校园网留空）
        :return: 服务器返回的 JSON
        """
        # 1. 获取 queryString
        query_string = self.get_query_string()
        if not query_string:
            raise RuntimeError(
                "无法获取 queryString，可能已在线或不在校园网环境"
            )

        # 2. 获取 pageInfo（公钥、配置）
        page_info = self.get_page_info(query_string)

        if page_info.get("passwordEncrypt") != "true":
            raise RuntimeError("不符预期：服务器未要求密码加密")

        exponent = page_info.get("publicKeyExponent", "10001")
        modulus = page_info.get("publicKeyModulus", "")
        if not modulus:
            raise RuntimeError("未能获取 RSA 公钥 modulus")

        # 3. 提取 mac 用于密码加密
        qs_params = parse_qs(query_string)
        mac = qs_params.get("mac", [""])[0] or "111111111"

        # 4. 加密密码（严格复现 JS 逻辑）
        password_mac = f"{password}>{mac}"
        password_reversed = password_mac[::-1]
        encrypted_password = js_rsa_encrypt(password_reversed, exponent, modulus)

        # 5. 构造登录请求（字段顺序与 JS 保持一致）
        body_fields = [
            ("userId", double_encode(username)),
            ("password", double_encode(encrypted_password)),
            ("service", double_encode(service)),
            ("queryString", double_encode(query_string)),
            ("operatorPwd", ""),
            ("operatorUserId", ""),
            ("validcode", ""),
            ("passwordEncrypt", double_encode("true")),
        ]
        body = "&".join(f"{k}={v}" for k, v in body_fields)

        headers = {
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "Referer": f"{BASE_URL}{INDEX_PATH}?{query_string}",
            "X-Requested-With": "XMLHttpRequest",
        }

        resp = self.session.post(LOGIN_URL, data=body, headers=headers, timeout=15)
        resp.raise_for_status()

        text = resp.text.strip()
        if text.startswith("\ufeff"):
            text = text[1:]
        return json.loads(text)


def main():
    if len(sys.argv) < 2:
        print("用法: python dlut_auth.py <用户名> <密码>")
        sys.exit(1)

    username = sys.argv[1]
    password = sys.argv[2]

    auth = DLUTNetAuth()
    try:
        result = auth.login(username, password)
        print(json.dumps(result, ensure_ascii=False, indent=2))

        if result.get("result") == "success":
            print("登录成功")
            sys.exit(0)
        else:
            msg = result.get("message", "未知错误")
            print(f"登录失败: {msg}")
            sys.exit(1)
    except Exception as e:
        print(f"错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
