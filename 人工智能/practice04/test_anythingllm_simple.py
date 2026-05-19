import os
import subprocess
import json

# 加载.env文件
def load_env():
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    if '=' in line:
                        key, value = line.split('=', 1)
                        os.environ[key] = value

# 直接测试anythingllm_query函数
def anythingllm_query(message):
    """
    使用curl命令访问AnythingLLM的API接口
    """
    try:
        # 从环境变量获取API密钥和工作区slug
        api_key = os.environ.get('ANYTHINGLLM_API_KEY')
        workspace_slug = os.environ.get('ANYTHINGLLM_WORKSPACE_SLUG')
        
        if not api_key or not workspace_slug:
            return json.dumps({
                "status": "error", 
                "message": "请在.env文件中配置ANYTHINGLLM_API_KEY和ANYTHINGLLM_WORKSPACE_SLUG"
            }, ensure_ascii=False)
        
        # 构建API URL
        url = f"http://localhost:3001/api/v1/workspace/{workspace_slug}/chat"
        
        # 构建请求数据
        payload = json.dumps({
            "message": message
        })
        
        # 构建curl命令
        curl_command = [
            "curl",
            "-X", "POST",
            url,
            "-H", f"Authorization: Bearer {api_key}",
            "-H", "Content-Type: application/json",
            "-d", payload
        ]
        
        # 执行curl命令
        result = subprocess.run(
            curl_command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=30
        )
        
        # 检查执行结果
        if result.returncode != 0:
            stderr_str = result.stderr.decode('utf-8', errors='replace') if result.stderr else ''
            return json.dumps({
                "status": "error", 
                "message": f"curl命令执行失败: {stderr_str}"
            }, ensure_ascii=False)
        
        # 解析响应
        try:
            stdout_str = result.stdout.decode('utf-8', errors='replace') if isinstance(result.stdout, bytes) else result.stdout
            response_data = json.loads(stdout_str)
            return json.dumps({
                "status": "success", 
                "data": response_data
            }, ensure_ascii=False)
        except json.JSONDecodeError:
            stdout_str = result.stdout.decode('utf-8', errors='replace') if isinstance(result.stdout, bytes) else result.stdout
            return json.dumps({
                "status": "error", 
                "message": f"响应解析失败: {stdout_str}"
            }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            "status": "error", 
            "message": str(e)
        }, ensure_ascii=False)

# 测试函数
if __name__ == "__main__":
    print("加载环境变量...")
    load_env()
    
    print("\n测试AnythingLLM查询功能...")
    print("=" * 50)
    
    # 检查环境变量
    api_key = os.environ.get('ANYTHINGLLM_API_KEY')
    workspace_slug = os.environ.get('ANYTHINGLLM_WORKSPACE_SLUG')
    
    print(f"API Key: {api_key}")
    print(f"Workspace Slug: {workspace_slug}")
    print(f"API URL: http://localhost:3001/api/v1/workspace/{workspace_slug}/chat")
    
    # 测试查询
    test_message = "测试AnythingLLM查询功能"
    print(f"\n查询内容: {test_message}")
    
    result = anythingllm_query(test_message)
    print(f"\n查询结果:")
    print(result)
    
    print("\n" + "=" * 50)
    print("测试完成！")
