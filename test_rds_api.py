import requests
import json

# 测试登录
def test_login():
    print("测试登录...")
    login_url = "http://localhost:8000/api/auth/login"
    
    # 先获取验证码
    captcha_url = "http://localhost:8000/api/captcha/generate"
    captcha_response = requests.get(captcha_url)
    captcha_id = captcha_response.headers.get('X-Captcha-Id')
    
    if not captcha_id:
        print("获取验证码失败")
        return None
    
    print(f"获取验证码成功，captcha_id: {captcha_id}")
    
    # 登录请求
    login_data = {
        "username": "admin",  # 假设用户名是admin
        "password": "<REDACTED>",  # 假设密码是<REDACTED>
        "captcha_id": captcha_id,
        "captcha_code": "1234"  # 假设验证码是1234
    }
    
    response = requests.post(login_url, json=login_data)
    print(f"登录响应状态码: {response.status_code}")
    print(f"登录响应内容: {response.json()}")
    
    if response.status_code == 200 and response.json().get('code') == 200:
        return response.json().get('data', {}).get('access_token')
    else:
        print("登录失败")
        return None

# 测试RDS列表API
def test_rds_list(token):
    print("\n测试RDS列表API...")
    rds_url = "http://localhost:8000/api/rds/list?page_size=10&page_number=1"
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    response = requests.get(rds_url, headers=headers)
    print(f"RDS API响应状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"RDS API响应内容: {json.dumps(data, indent=2, ensure_ascii=False)}")
        
        # 检查是否有存储用量数据
        instances = data.get('data', {}).get('instances', [])
        print(f"\n获取到 {len(instances)} 个RDS实例")
        
        for i, instance in enumerate(instances):
            print(f"\n实例 {i+1}:")
            print(f"  实例ID: {instance.get('DBInstanceId')}")
            print(f"  实例名称: {instance.get('DBInstanceDescription')}")
            print(f"  存储使用: {instance.get('StorageUsage')}%")
    else:
        print(f"RDS API请求失败: {response.text}")

if __name__ == "__main__":
    token = test_login()
    if token:
        print(f"\n获取到token: {token[:20]}...")
        test_rds_list(token)
    else:
        print("无法获取token，测试结束")
