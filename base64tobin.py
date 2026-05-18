import base64
import sys

def base64_file_to_binary(input_path: str, output_path: str) -> None:
    """
    读取 UTF-8 文本文件中的 Base64 字符串，解码后写入二进制文件。

    Args:
        input_path: 包含 Base64 字符串的文本文件路径（UTF-8 编码）
        output_path: 输出二进制文件的路径

    Raises:
        FileNotFoundError: 输入文件不存在
        ValueError: Base64 解码失败
    """
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"错误：输入文件 '{input_path}' 不存在")
        sys.exit(1)

    # 移除所有空白字符（空格、换行、制表符等），防止多行或格式化影响解码
    base64_str = ''.join(content.split())

    try:
        binary_data = base64.b64decode(base64_str)
    except Exception as e:
        print(f"Base64 解码失败：{e}")
        sys.exit(1)

    try:
        with open(output_path, 'wb') as f:
            f.write(binary_data)
    except IOError as e:
        print(f"写入输出文件失败：{e}")
        sys.exit(1)

    print(f"成功将 Base64 数据解码并写入 '{output_path}'")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("用法：python script.py <输入Base64文件> <输出二进制文件>")
        sys.exit(1)
    base64_file_to_binary(sys.argv[1], sys.argv[2])