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
       "https://cdn.cutor.org/hormony/media/20250829/7e47712fd47f4cd4a94c6ccf45554e0a.mp4",
"https://cdn.cutor.org/hormony/media/20250930/48f21100b1234058b1ef026cf83801e2.mp4",
"https://cdn.cutor.org/hormony/template_video/poseTemplate/20250804/ai_admin_1754323736125.mp4",
"https://cdn.cutor.org/hormony/media/20250913/d1e9cf712f734e0889529aaf455df5d1.mp4",
"https://cdn.cutor.org/hormony/media/20251013/d44fdde6fa774b4a9146eb4cf4538d42.mp4",
"https://cdn.cutor.org/hormony/media/20250930/cbdef0f39d634f0d9c33da9cc171c397.mp4",
"https://cdn.cutor.org/hormony/media/20250930/bb9f9cfc2fc4427d9c91d81a41e31be6.mp4",
"https://cdn.cutor.org/hormony/template_video/poseTemplate/20250804/ai_admin_1754323259201.mp4",
"https://cdn.cutor.org/hormony/template_video/poseTemplate/20250524/ai_admin_1748099763541.mp4",
"https://cdn.cutor.org/hormony/template_video/20250809/ai_admin_1754744655627.mp4",
"https://cdn.cutor.org/hormony/template_video/poseTemplate/20250731/ai_admin_1753970853742.mp4",
"https://cdn.cutor.org/hormony/media/20250930/27a56ab058434571877d474cac2c3891.mp4",
"https://cdn.cutor.org/hormony/media/20250930/806293797d50481eb8dfd5c0c12a4bb4.mp4",
"https://cdn.cutor.org/hormony/media/20250913/f31ed9e3ef3b4f68a3b0c67e7ec3700f.mp4",
"https://cdn.cutor.org/hormony/template_video/poseTemplate/20250711/ai_admin_1752234461059.mp4",
"https://cdn.cutor.org/hormony/media/20250829/fefdf6c8966d4c5f8ffca4fde125a64e.mp4",
"https://cdn.cutor.org/hormony/media/20250913/a2db1f7682cc4f63bd898ad223d6fd72.mp4",
"https://cdn.cutor.org/hormony/media/20250913/54fb7d5f18854e778a88d5efa5cd18ab.mp4",
"https://cdn.cutor.org/hormony/media/20251013/5da5bd30622a416482b0023ac2a5ec6a.mp4",
"https://cdn.cutor.org/hormony/template_video/poseTemplate/20250804/ai_admin_1754323718189.mp4",
"https://cdn.cutor.org/hormony/media/20250930/1120d4117cfd4e98bd2e1bd2bed581a3.mp4",
"https://cdn.cutor.org/hormony/media/20250516/01.mp4",
"https://cdn.cutor.org/hormony/media/20250829/30f3f2034bf6490b98769da16faabf6b.mp4",
"https://cdn.cutor.org/hormony/media/20250930/3a29e8fbe34a44989e9e019a92979aaf.mp4",
"https://cdn.cutor.org/hormony/media/20250913/555a5156f5a34482869ebdfbdd50cbd6.mp4",
"https://cdn.cutor.org/hormony/media/20250930/8d098f7aa1864ff48c35d93a93ab11bd.mp4",
"https://cdn.cutor.org/hormony/media/20250930/ee1c5e151717421a8e5af41dfd91a568.mp4",
"https://cdn.cutor.org/hormony/media/20250930/ee5a2cec5f744e94b10f8ef15438da43.mp4",
"https://cdn.cutor.org/hormony/media/20250913/28c95d4aa33948228ffbf999672a898d.mp4",
"https://cdn.cutor.org/hormony/media/20250930/3864b50a616b4a779dcb0faf9eed1285.mp4",
"https://cdn.cutor.org/hormony/media/20250930/33e1fa9f5fab4ef0a77fc59d0fa19455.mp4",
"https://cdn.cutor.org/hormony/media/20250829/7f44536d5dba44a8bf7eb0c0622fbca2.mp4",
"https://cdn.cutor.org/hormony/media/20250930/859965e8f3614946baf4737c5446ce1b.mp4",
"https://cdn.cutor.org/hormony/media/20250829/10cca21bfb6d47c486e0e7cc39ae4dcf.mp4",
"https://cdn.cutor.org/hormony/media/20250905/41d4d345709c45fcb93bd212c2ad5efd.mp4",
"https://cdn.cutor.org/hormony/media/20250906/5c0093ad67f24252b1eb6a91b8241746.mp4",
"https://cdn.cutor.org/hormony/media/20250829/d27afcfcc4454de7a3d9613ef4cf321d.mp4",
"https://cdn.cutor.org/hormony/media/20250930/e908ff6662cf4b7ab91f2a333facc7fd.mp4",
"https://cdn.cutor.org/hormony/media/20250905/55de2be12ec64f7096bd75b7840f787f.mp4",
"https://cdn.cutor.org/hormony/media/20250905/97576d518e694bc3a11ae6ed416436bd.mp4",
"https://cdn.cutor.org/hormony/media/20250829/ea31398bf49d4e68b1fbb5caf6196271.mp4",
"https://cdn.cutor.org/hormony/media/20250905/ec49af8915dc494d8b4ef2682a97d0e3.mp4",
"https://cdn.cutor.org/hormony/template_video/poseTemplate/20250811/ai_admin_1754910485677.mp4",
"https://cdn.cutor.org/hormony/template_video/poseTemplate/20250712/ai_admin_1752312670755.mp4",
"https://cdn.cutor.org/hormony/media/20250930/05ff74b93cbd409690bfeb63c190e31a.mp4",
"https://cdn.cutor.org/hormony/media/20250913/3f15059925e44d5594b32ddff4f0b4b0.mp4",
"https://cdn.cutor.org/hormony/media/20250816/ccd10e1f78814d2cb86f9d0573b17552.mp4",
"https://cdn.cutor.org/hormony/template_video/poseTemplate/20250804/ai_admin_1754323623837.mp4",
"https://cdn.cutor.org/hormony/media/20250829/9e7d151e11e54178aaf30f3b1f9b0eb2.mp4",
"https://cdn.cutor.org/hormony/media/20250913/64e016880d894770a85e160f02bdec34.mp4",
"https://cdn.cutor.org/hormony/media/20250930/a236f4817b044c2f93ab59db5e24fc5d.mp4",
"https://cdn.cutor.org/hormony/media/20251013/ad541a6d5db848a988bb5785939824ef.mp4",
"https://cdn.cutor.org/hormony/media/20250829/51fde0db298a4a75a4879774db3b5b5b.mp4",
"https://cdn.cutor.org/hormony/template_video/20250809/ai_admin_1754744826903.mp4"
]

    # 下载目录
    download_dir = '/Users/zhangtengchuan/Desktop/抓包/change_web'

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