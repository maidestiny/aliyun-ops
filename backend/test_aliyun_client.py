print("Testing aliyun_client import...")
try:
    from utils.aliyun_client import aliyun_client
    print("SUCCESS: aliyun_client imported successfully")
    print(f"Region: {aliyun_client.region_id}")
except Exception as e:
    print(f"ERROR: Failed to import aliyun_client: {e}")
    import traceback
    traceback.print_exc()
