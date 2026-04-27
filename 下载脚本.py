import os
import requests
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed

# 配置日志记录
logging.basicConfig(
    filename='download.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# 下载函数（带重试机制）
def download_file(url, download_dir, retries=3):
    try:
        # 解析文件名
        file_name = url.split('.com')[-1].replace('/', '_')
        file_path = os.path.join(download_dir, file_name)

        # 如果文件已存在，跳过下载
        if os.path.exists(file_path):
            log_message = f"SKIPPED (Already Exists): {url} -> {file_path}"
            logging.info(log_message)
            return log_message

        # 尝试下载
        for attempt in range(retries):
            try:
                response = requests.get(url, stream=True, timeout=10)
                response.raise_for_status()
                with open(file_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=1024):
                        f.write(chunk)

                # 成功日志
                log_message = f"SUCCESS: {url} -> {file_path}"
                logging.info(log_message)
                return log_message
            except requests.exceptions.RequestException as e:
                if attempt < retries - 1:
                    logging.warning(f"Retrying ({attempt + 1}/{retries}): {url}")
                else:
                    raise e
    except Exception as e:
        # 捕获所有失败日志
        log_message = f"FAILED: {url} - Error: {e}"
        logging.error(log_message)
        return log_message

# 主函数
def main(urls, download_dir, max_threads=10):
    # 创建下载目录（如果不存在）
    os.makedirs(download_dir, exist_ok=True)

    # 使用线程池进行多线程下载
    results = []
    with ThreadPoolExecutor(max_threads) as executor:
        future_to_url = {executor.submit(download_file, url, download_dir): url for url in urls}

        for future in as_completed(future_to_url):
            try:
                results.append(future.result())
            except Exception as e:
                url = future_to_url[future]
                log_message = f"ERROR during downloading: {url} - Error: {e}"
                logging.error(log_message)
                print(log_message)

    # 打印结果总结
    print("\n=== Download Summary ===")
    for result in results:
        print(result)

# 工具函数：提取失败的 URL
def extract_failed_urls(log_file):
    failed_urls = []
    with open(log_file, 'r') as f:
        for line in f:
            if "FAILED:" in line:
                url = line.split("FAILED: ")[1].split(" - ")[0]
                failed_urls.append(url)
    return failed_urls

if __name__ == "__main__":
    # 示例URL列表
    urls = [
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/ad699ea6-fcb5-44ba-9cfa-6043970cbddf.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T070342Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=e9a5caab8bf289e4d06306e778216427d60d01adeb81182218d3a5a489cf89cd",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/37ba1302-37f5-49e5-bb1c-790584542d65.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T065556Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=9f448a5cc9dad310302acff7a0742343b7bef2c5d799ff128dfe4f3f94005d00",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/892f635e-7606-42d7-8fc3-01957815d862.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T065536Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=514c6ce842afa2c16054f9950a16267561f355114f93aee4e2fe6604f4a7e860",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/3a32bbd6-2c31-4326-a97e-06d9d3fdf4eb.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T065833Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=4333dcbc6b000aca9e43f4a885f27b9bdba8ea5b5e924985e4629d6999010d9d",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/e8e12699-9933-424a-b8d0-1c8b0158c3ea.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T070757Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=3ed9c6215829b375304eca09c3bb590dee7753527cc62ad3a14eff9828e08f81",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/2199061b-f9e1-4b26-8a14-47262ee670d2.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T065936Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=720479539cc87bf40e32ba45c370af90a4efb218796feb0beed297481a001e39",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/2486af4e-2b08-463f-a829-beca38267ef1.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T070531Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=7035ced62a378c41392a162af051f08b40c65e6125fe0e7d255c42c138fa1645",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/8712bc77-0fa5-4d45-be1c-61c3ec81d62d.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T070540Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=f634e59b995471f228326175e4ec1b201e440aa81dda0cc436c13308720a85e9",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/4b6d5433-080d-4b57-8acc-506fcb2f0461.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T070247Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=38808c99d0e0ec0d162c62e1dc3d638446a0982949d7ee682ba2b4f98d505133",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/aa49ca3e-b73c-4dbc-ae19-342dce0d8314.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T070624Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=a634fb548683c3c85d37877b32bd7b588a66e88951fa2c3cae08af5d68a5294b",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/c5ad745c-87b7-4f44-bfb0-18e5282a2c75.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T094811Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=967bdb99bd6b0a6218dd8adf860142abdfe0d6d540519239823371bd485cd250",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/ced527dd-4b06-4b43-94d9-6ed5710c700b.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T073908Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=56bf18a892887080ea60e89f62120f627110cb42cedf6aab6c96f40dbf423e85",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/99727829-1210-4f51-8cb3-e1e764df13f4.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T073930Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=f9ca6cc1721bb06e3e8606519d278fef8f1eaf8a69e842d3474f5a3aa8ec2429",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/be4c5131-0625-4053-b8fe-c486332a6259.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T074850Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=093c7cc6ef2d5800ab7030dd0e284004e38169664202c06a90b0cd2fd29b437c",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/d31176c0-b29d-4958-b194-d079215c2589.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T074741Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=16742aacc48d536e3c4fbef225d6b75ef604ea9fb133a24f4a625d1727561f32",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/6a53427b-34d7-4264-a115-29da443d3558.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T074929Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=070315e2b317493e663e0057817901423a77ffa08b3471a3b02d14eee0007a86",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/8ddfa223-fa37-4901-aa7e-92588a1da297.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T074659Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=0c13ce44870b35b7e2c52c7667069a2f505676a30d0d7cea62f78c0fd998ce1a",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/6247f42c-0bba-445d-89d9-040809ec71d0.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T074659Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=5bb73db78b4c7cfc23b52f2ea48be2631fd0911b3f7a01a3b3fda027069940ed",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/23935e14-5a1d-40f6-bcb3-61424e351706.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T061835Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=e4c7e29a9e0d04ffb6b4239e834dd43e7c161c6eae7f62fd8c0faa02d318cede",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/6a862220-3bfb-43a7-8306-86db729a6598.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T074809Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=9016e3e0c2a444a8f3df818943b62141227a174cfe7cc70eb40ba6851a562f66",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/1dc6f254-94ba-4b3b-9997-07ef9425d342.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T074834Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=47f292c1b860eabe6cf50ec16582ba7e8d74e1a2c4377ae748f365f16dd3e3b6",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/bc24f49d-4568-4607-a63d-4012598bda97.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T075300Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=b35c42f0215f4ea5eea879faf957ef5d23cb76170019a7a1879fd5d252d8da26",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/aea3fb65-0e40-44f4-8a07-e512f220d960.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T075153Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=21be3edc838b3aaa25de61c0030467281149f196d6c9b4317070aa9aee70ef54",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/fd77e42b-1014-48af-87e7-1cc5c4618624.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T075038Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=dea1036f2d4b4db735994e8975b8e3ab7bee5137f7340484821b1c10c5655086",
        "https://626346f67a7f337cae13215f40dc4545.r2.cloudflarestorage.com/aigc/output/video/58c48983-558d-437e-8bd3-bfb64d9e9df5.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=50c6a91e011854fd604631763e6c5d55%2F20251120%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20251120T075520Z&X-Amz-Expires=596160.0&X-Amz-SignedHeaders=host&X-Amz-Signature=07afae3414bd44cccaa3edadc4e78d8f148ab95bead326ea63691c907736b816"

    ]

    # 下载目录
    download_dir = '/Users/zhangtengchuan/Desktop/抓包/11yue11buty'

    # 最大线程数
    max_threads = 10

    # 开始下载
    main(urls, download_dir, max_threads)

    # 检查失败的URL（如果需要重新尝试）
    failed_urls = extract_failed_urls('download.log')
    if failed_urls:
        print("\n=== Failed URLs ===")
        for url in failed_urls:
            print(url)