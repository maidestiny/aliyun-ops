import requests
import json

# 测试RDS列表API
def test_rds_list():
    print("测试RDS列表API...")
    rds_url = "http://localhost:8000/api/rds/list?page_size=10&page_number=1"
    
    # 这里需要替换为实际的token
    token = "your_token_here"
    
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
    test_rds_list()
