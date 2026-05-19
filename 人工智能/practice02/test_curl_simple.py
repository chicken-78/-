import subprocess

def test_curl(url):
    """测试curl命令获取网页内容"""
    try:
        # 构建curl命令，添加适当的参数
        command = ["curl", "-s", "-L", url]
        
        # 执行命令并捕获输出（Python 3.6兼容）
        stdout, stderr = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True
        ).communicate(timeout=30)  # 设置30秒超时
        
        # 检查返回码
        if stdout:
            return stdout
        else:
            return f"错误: {stderr}"
    except Exception as e:
        return f"异常: {str(e)}"

# 测试函数
if __name__ == "__main__":
    print("测试curl功能...")
    url = "https://www.example.com"
    print(f"访问URL: {url}")
    
    content = test_curl(url)
    print("\n获取到的内容 (前500字符):")
    print(content[:500])
    print("...")
    print(f"\n内容长度: {len(content)} 字符")
