import os
import requests
import logging
import hashlib
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed

logging.basicConfig(
    filename='download.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def safe_filename(url):
    """从 URL 中提取唯一文件名，确保无非法字符"""
    path = urlparse(url).path
    base = os.path.basename(path)  # 例如 ad699ea6-fcb5-44ba.mp4

    if base:
        return base

    # 如果没法解析文件名，就用哈希
    hash_name = hashlib.sha256(url.encode()).hexdigest()[:32] + ".mp4"
    return hash_name

def download_file(url, download_dir, retries=3):
    try:
        file_name = safe_filename(url)
        file_path = os.path.join(download_dir, file_name)

        if os.path.exists(file_path):
            msg = f"SKIPPED (Already Exists): {url} -> {file_path}"
            logging.info(msg)
            return msg

        for attempt in range(retries):
            try:
                response = requests.get(url, stream=True, timeout=10)
                response.raise_for_status()

                with open(file_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=1024):
                        f.write(chunk)

                msg = f"SUCCESS: {url} -> {file_path}"
                logging.info(msg)
                return msg

            except requests.exceptions.RequestException:
                if attempt < retries - 1:
                    logging.warning(f"Retrying ({attempt + 1}/{retries}): {url}")
                else:
                    raise

    except Exception as e:
        msg = f"FAILED: {url} - Error: {e}"
        logging.error(msg)
        return msg

def main(urls, download_dir, max_threads=10):
    os.makedirs(download_dir, exist_ok=True)

    results = []
    with ThreadPoolExecutor(max_threads) as executor:
        future_to_url = {executor.submit(download_file, url, download_dir): url for url in urls}

        for future in as_completed(future_to_url):
            try:
                results.append(future.result())
            except Exception as e:
                url = future_to_url[future]
                msg = f"ERROR during downloading: {url} - Error: {e}"
                logging.error(msg)
                print(msg)

    print("\n=== Download Summary ===")
    for r in results:
        print(r)


# ===========================
# ✅ 你的视频地址放在这里！
# ===========================
if __name__ == "__main__":
    urls = [
        "https://cdn2.sunmax.top/hormony/media/20250829/7e47712fd47f4cd4a94c6ccf45554e0a.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250829/ea31398bf49d4e68b1fbb5caf6196271.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250829/10cca21bfb6d47c486e0e7cc39ae4dcf.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250829/d27afcfcc4454de7a3d9613ef4cf321d.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250829/30f3f2034bf6490b98769da16faabf6b.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250829/fefdf6c8966d4c5f8ffca4fde125a64e.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250829/9e7d151e11e54178aaf30f3b1f9b0eb2.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251013/5da5bd30622a416482b0023ac2a5ec6a.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250829/7f44536d5dba44a8bf7eb0c0622fbca2.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250829/51fde0db298a4a75a4879774db3b5b5b.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250913/28c95d4aa33948228ffbf999672a898d.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250913/64e016880d894770a85e160f02bdec34.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250913/555a5156f5a34482869ebdfbdd50cbd6.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250913/54fb7d5f18854e778a88d5efa5cd18ab.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250913/a2db1f7682cc4f63bd898ad223d6fd72.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250930/a236f4817b044c2f93ab59db5e24fc5d.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250930/1120d4117cfd4e98bd2e1bd2bed581a3.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250930/33e1fa9f5fab4ef0a77fc59d0fa19455.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250930/8d098f7aa1864ff48c35d93a93ab11bd.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251013/d44fdde6fa774b4a9146eb4cf4538d42.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250930/3864b50a616b4a779dcb0faf9eed1285.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250930/e908ff6662cf4b7ab91f2a333facc7fd.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250930/ee1c5e151717421a8e5af41dfd91a568.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250930/05ff74b93cbd409690bfeb63c190e31a.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250930/3a29e8fbe34a44989e9e019a92979aaf.mp4",
        "https://cdn2.sunmax.top/hormony/template_video/poseTemplate/20250524/ai_admin_1748099763541.mp4",
        "https://cdn2.sunmax.top/hormony/template_video/poseTemplate/20250811/ai_admin_1754910485677.mp4",
        "https://cdn2.sunmax.top/hormony/template_video/poseTemplate/20250804/ai_admin_1754323623837.mp4",
        "https://cdn2.sunmax.top/hormony/template_video/poseTemplate/20250804/ai_admin_1754323718189.mp4",
        "https://cdn2.sunmax.top/hormony/template_video/poseTemplate/20250804/ai_admin_1754323736125.mp4",
        "https://cdn2.sunmax.top/hormony/template_video/20250809/ai_admin_1754744655627.mp4",
        "https://cdn2.sunmax.top/hormony/template_video/20250809/ai_admin_1754744826903.mp4",
        "https://cdn2.sunmax.top/hormony/template_video/poseTemplate/20250804/ai_admin_1754323259201.mp4",
        "https://cdn2.sunmax.top/hormony/template_video/poseTemplate/20250711/ai_admin_1752234461059.mp4",
        "https://cdn2.sunmax.top/hormony/template_video/poseTemplate/20250712/ai_admin_1752312670755.mp4",
        "https://cdn2.sunmax.top/hormony/template_video/poseTemplate/20250731/ai_admin_1753970853742.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250816/ccd10e1f78814d2cb86f9d0573b17552.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250516/01.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251103/656a9c9385cf4d7bbdc0fac54c2848fd.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251103/8f135663d3a24a85b9bee1396f662ed7.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260305/7b9f743d886f4e65b6be59902082dc00.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251225/5303c0f53181431585b104183ef751b4.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251225/c0924d19d38b4689848ee0f205b867b3.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251225/3bdc72f757ba48b8a76edc55047573f7.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251225/05fc315e89bc4b159a255b9d98aaa0b0.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251225/b1efb12b505849e7bff7972798eef725.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251225/394ceb679a2c4a12a7a69d3bfe3c850d.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251225/1498593e946b46108ceeddc4d2c401cd.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251030/d0a51d64e4a84fbc8c70059bb1590d67.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251030/d2386f0c5f3948eebc78f3f3130c4749.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250930/859965e8f3614946baf4737c5446ce1b.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250930/806293797d50481eb8dfd5c0c12a4bb4.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250930/48f21100b1234058b1ef026cf83801e2.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250930/bb9f9cfc2fc4427d9c91d81a41e31be6.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250930/ee5a2cec5f744e94b10f8ef15438da43.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251030/7886667210b54d03a1e87ebcbbbeae1d.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250905/97576d518e694bc3a11ae6ed416436bd.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260319/5ffc55c8ea594dfeb2bb088ee27f997e.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251030/db27bb2ab3284753ad59fe9fc82b5d96.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250906/5c0093ad67f24252b1eb6a91b8241746.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250905/41d4d345709c45fcb93bd212c2ad5efd.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251030/a3b856a079444f61bf113e4ba4eb27cd.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250913/3f15059925e44d5594b32ddff4f0b4b0.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250905/ec49af8915dc494d8b4ef2682a97d0e3.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251030/e458cacfce3b4942b58b10993cd4ab1b.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250930/27a56ab058434571877d474cac2c3891.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250930/cbdef0f39d634f0d9c33da9cc171c397.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251030/f2f1bac02b4b48a1a177c990a7e9f740.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251030/b434fe504f7d484b8a29e3f59aa791b6.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251013/ad541a6d5db848a988bb5785939824ef.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250913/d1e9cf712f734e0889529aaf455df5d1.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250913/f31ed9e3ef3b4f68a3b0c67e7ec3700f.mp4",
        "https://cdn2.sunmax.top/hormony/media/20250905/55de2be12ec64f7096bd75b7840f787f.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251030/1c504b0f3fe14693b5c258243cf38532.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251030/8a2bbdc4ce0f469f9f5ddf90c4e2c8a9.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251030/3e9d647c07534e0588477a80cea2e243.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260305/b556612973c849dd86c616c7652f7408.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260212/6479b9cc968542bd9431c04067041d5e.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260305/14c5b4e7baa84a5a88f5020db417db5b.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260305/2fa2a7b87e38448dafad32bc68fc31e3.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260305/8924437dda004305ba5c36c232c8fe2a.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260309/ebb7e1c0a7fc477eb772fb40880fd70d.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/2302080461594a3f88ba2ca3beeb85e1.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260309/47f802d8a7c948b4a3b4e31ec4d01a3b.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/b94bffee2e3b42a78c33d92683bb3470.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/28cb00edc573465d86bd71c51ccce6eb.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260309/193d3dfb4ba946ccb08a35a09d32fe68.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/5a9f1f97e73c4c949477b2dc900b7e25.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/513c9f16facf4eda81f5e2ed25f13b34.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/a387b75be2514c08a6bec47e38864b7d.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/d5b0a92498fe4feab6a0a3d3619a419e.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251125/30a630765aaf46aeb2381569ff54bc99.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251125/d3f5477761f54c10b12ccedee53ef28a.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251125/e134d0f6bbdc43c0ae458a4556c5387d.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251125/ee0aaa3a04b94421968e6674275aa9c9.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251125/087a4b8dff734d01921f2f367bdb0a75.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251125/6e45f4ff3440465dab1a885c200a7686.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251125/7aa5dcd15cf24867aa105bb655fd7626.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251125/1cb7cdd164c842c6a8940f84690eb0e6.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251125/f247d13114834588ae1dc8b829257fbf.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251125/36711bdd86614cedb2699908cdec43d9.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251125/6ed38edf14a94706a2f9ba5752f4786f.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251206/2922c91d817644cf9ec1e85bb6b04efb.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260122/df53a312d18a439f882522ed8dcc9452.jpg",
        "https://cdn2.sunmax.top/hormony/media/20251206/124c7a67951b494194ebe6dc13c01bc0.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251206/06700e50176f423987ea7dd9f6a35f8d.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251206/12df3ad3f170467a8e28f8ee100bcbf7.mp4",
        "https://cdn2.sunmax.top/hormony/template_video/poseTemplate/20250711/ai_admin_1752252453735.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251216/ccf33a9292784740b700569240e7e1cd.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251216/4233cbf82a2b49a79766132be92eaddf.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251216/6496409c1ed1412598423d0118364458.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251216/39f35f63955b4ccea05519c9127cd338.mp4",
        "https://cdn2.sunmax.top/hormony/media/20251216/73ff3b205c044500a9c01197306ddb5c.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260120/98ed4a40d564457c89d2dd7317d28e94.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260120/59b7728bab13485282e588cd3a2c5d9c.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260120/6fed0fcbf9fd428d9022186c20320515.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260120/ffa07c2c247b49d09d025f3efdc7598c.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260120/95b3e026983a45a6a76c82ccab35a38b.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260120/570e7af884cd457d8b6fa04977809470.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260120/dad483e6eb3a4f218479ed3a3b959713.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260120/e99455c901664ac0a54a24e80a48f8cd.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260120/ae4daf480b024f9e98e5c16100b667d8.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260120/ae22ce1537744bf78e7eda5dc9f82c02.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/334b61a4582f4b1b8a1f581e26ee1a60.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/670e798988e643d09e2c7c9086409cff.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/09c3130b380c4730bf87e9f916977f18.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/c28060ef29054893b09872696fe39a23.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/2b394b1440734630b14b4b9607182d4c.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/69b26e9017ed4ae89fd9c2a011dd7e2e.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/52b8d127aaf048089f4c228930339cf2.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/e4df5e4273484bb8a2f572b34595f4c4.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/2b8c52fe6c7e41a38e591153262e25e5.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/b48f9386630e42a5a549c6fcf2d57ced.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/e4d8b03935ac4968822014a186fec480.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/f0dadda7a6544af7ac7204c1a38b4b78.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/d55ab4bce2bb4cab845b9306f5159243.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/e2f0cf3a43fe448d97aa38ad9b63c079.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/757456f663f24d15979fc68849c9d86f.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/6c353322229b47058f26c8fa40b4b8de.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/f780eeb6290e4f4796f09b9b3a5fcb1f.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/5b1d0b76ca394d3e861c77c3af7f13bc.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/4b523d00e411492a8e260c915dd49ee8.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260305/1b8315eeb22e46939628199316dcbb85.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260305/bf7eaf3309f94251bf50a33a4d643a1e.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/a665aa39031f4157b9fe6307c6d95e42.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260213/e4ed924c373b4eb79a9116f815bd609b.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/9ddf88f08b654d92baa0d4c137442e83.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/fce033774a534b24ade1b042b0b1c905.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/333463d9181c43d4b98545d0fbf63fd1.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/d8a83460507f4e538017d0629c15ec61.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/b0e3d5012ffe44b0a74a864edafd01e7.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/cddc11dc1d154884a7524c8861abf8e4.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/0e35cee5542b449fbe86b823a41f174d.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/921cd9dd400d4f26b1edae8498d08b70.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/a53e2721d9c34c6a95ff24a849f8d628.mp4",
        "https://cdn2.sunmax.top/hormony/media/20260403/6ecae3d522d440fa8bd25c26e1deb3a9.mp4"
    ]

    main(urls, download_dir="/Users/zhangtengchuan/Desktop/抓包/ALl i2v 26414", max_threads=5)