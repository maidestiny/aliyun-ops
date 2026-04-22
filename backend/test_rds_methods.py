from alibabacloud_rds20140815.client import Client

# 获取所有包含describe和instance的方法
methods = [m for m in dir(Client) if 'describe' in m.lower() and 'instance' in m.lower()]

print("RDS Client methods containing 'describe' and 'instance':")
for method in methods:
    print(f"  - {method}")
