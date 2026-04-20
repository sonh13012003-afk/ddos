import asyncio
import random
from datetime import datetime
from playwright.async_api import async_playwright

async def main():
    print("🚀 TOOL SPAM MESSENGER - PLAYWRIGHT (HEADLESS)")

    user_id = input("\nNhập User ID cần spam: ").strip()
    if not user_id.isdigit():
        print("❌ User ID phải là số!")
        return

    message_file = input("Nhập tên file chứa tin nhắn: ").strip()
    try:
        with open(message_file, 'r', encoding='utf-8') as f:
            messages = [line.strip() for line in f if line.strip()]
        if not messages:
            print("❌ File tin nhắn trống!")
            return
    except Exception as e:
        print(f"❌ Không đọc được file: {e}")
        return

    delay = float(input("Nhập delay giữa các tin (giây, khuyến nghị 12-25): ") or 15)

    cookie_str = input("\nDán toàn bộ cookie Facebook vào đây: ").strip()
    if not cookie_str:
        print("❌ Chưa dán cookie!")
        return

    # Xử lý cookie
    cookies = []
    for item in cookie_str.split(";"):
        item = item.strip()
        if "=" in item:
            name, value = item.split("=", 1)
            cookies.append({
                "name": name.strip(),
                "value": value.strip(),
                "domain": ".facebook.com",
                "path": "/"
            })

    print(f"\n✅ Bắt đầu spam User ID: {user_id} (Chế độ ngầm)\n")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": 1366, "height": 768},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/135.0.0.0 Safari/537.36"
        )

        await context.add_cookies(cookies)
        page = await context.new_page()

        await page.goto("https://www.facebook.com/messages", wait_until="domcontentloaded", timeout=90000)

        try:
            await page.wait_for_selector('div[role="main"]', timeout=30000)
            print("✅ Đăng nhập thành công!")
        except:
            print("❌ Cookie không hợp lệ!")
            await browser.close()
            return

        # Mở chat
        chat_url = f"https://www.facebook.com/messages/t/{user_id}"
        await page.goto(chat_url, wait_until="domcontentloaded", timeout=60000)
        print(f"✅ Đã mở chat với User ID: {user_id}")

        print("\n💬 Bắt đầu gửi tin nhắn...\n")
        count = 0

        try:
            while True:
                for msg in messages:
                    count += 1
                    now = datetime.now().strftime("%H:%M:%S")

                    try:
                        # Cách gửi mới & ổn định hơn (2026)
                        await page.wait_for_timeout(2000)  # chờ load chat

                        # Click vào khu vực chat để focus
                        await page.click('div[role="main"]', timeout=10000)

                        # Tìm ô nhập tin nhắn bằng nhiều selector
                        input_selectors = [
                            'div[role="textbox"][contenteditable="true"]',
                            'div[data-lexical-editor="true"]',
                            '[aria-label="Aa"]',
                            'div[contenteditable="true"][role="textbox"]'
                        ]

                        input_box = None
                        for selector in input_selectors:
                            try:
                                input_box = await page.wait_for_selector(selector, timeout=5000)
                                if input_box:
                                    break
                            except:
                                continue

                        if input_box:
                            await input_box.click()
                            await input_box.fill(msg)
                            await input_box.press("Enter")
                            print(f"[{now}] [{count}] ✅ Đã gửi: {msg[:70]}{'...' if len(msg)>70 else ''}")
                        else:
                            print(f"[{now}] [{count}] ❌ Không tìm thấy ô nhập tin")

                    except Exception as e:
                        print(f"[{now}] [{count}] ❌ Lỗi gửi tin: {str(e)[:80]}")

                    await asyncio.sleep(delay + random.uniform(4, 10))

        except KeyboardInterrupt:
            print("\n\n🛑 Đã dừng spam.")
        except Exception as e:
            print(f"\n❌ Lỗi lớn: {e}")
        finally:
            await browser.close()
            print("Đã đóng trình duyệt.")


if __name__ == "__main__":
    asyncio.run(main())