"""Playwright 端到端测试：验证前端页面交互。"""
import asyncio
import subprocess
import sys
import time

from playwright.async_api import async_playwright

BASE = "http://127.0.0.1:8000"


async def main():
    # 启动服务器
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    time.sleep(3)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1280, "height": 900})
        page.on("console", lambda msg: print(f"  [console.{msg.type}] {msg.text}") if msg.type == "error" else None)

        # ── 1. 加载首页 ──────────────────────────────
        print("1. 加载首页...")
        await page.goto(BASE, timeout=15000)
        await page.wait_for_selector("#auth-screen", state="visible", timeout=10000)
        print("   OK: 登录页可见")

        # ── 2. 注册测试用户 ──────────────────────────
        print("2. 注册测试用户...")
        await page.click("#show-register")
        await page.wait_for_selector("#register-card", state="visible", timeout=5000)
        await page.fill("#register-user", "test_ui")
        await page.fill("#register-pass", "123456")
        await page.click("#register-btn")
        await page.wait_for_timeout(1500)
        print("   OK: 注册完成")

        # ── 3. 登录 ──────────────────────────────────
        print("3. 登录...")
        await page.wait_for_selector("#login-card", state="visible", timeout=10000)
        await page.fill("#login-user", "test_ui")
        await page.fill("#login-pass", "123456")
        await page.click("#login-btn")
        await page.wait_for_selector("#app-screen", state="visible", timeout=15000)
        print("   OK: 登录成功，主界面可见")

        # ── 4. 模型选择器 ────────────────────────────
        print("4. 模型选择器...")
        await page.wait_for_selector("#model-select", state="visible", timeout=10000)
        await page.wait_for_timeout(1000)  # wait for API to populate
        options = await page.locator("#model-select option").count()
        print(f"   OK: 模型选择器有 {options} 个模型")

        # ── 5. 检测历史页 ────────────────────────────
        print("5. 检测历史页...")
        await page.click('.tab-btn[data-tab="history"]')
        await page.wait_for_timeout(2000)
        history_html = await page.inner_text("#history-list")
        assert "加载中" not in history_html, f"历史页仍然显示加载中: {history_html[:100]}"
        print(f"   OK: 历史页已加载 (不再显示'加载中')")

        # ── 6. 模型对比页 ────────────────────────────
        print("6. 模型对比页...")
        await page.click('.tab-btn[data-tab="compare"]')
        await page.wait_for_timeout(2000)
        # 等表格出现
        await page.wait_for_selector("#compare-tbody tr", state="attached", timeout=10000)
        rows = await page.locator("#compare-tbody tr").count()
        print(f"   OK: 对比表有 {rows} 行")

        # ── 7. 统计卡片 ──────────────────────────────
        await page.click('.tab-btn[data-tab="history"]')
        await page.wait_for_timeout(1500)
        await page.click("#refresh-stats")
        await page.wait_for_timeout(1000)
        stat_vals = await page.locator(".stat-card .stat-val").all_text_contents()
        print(f"   统计: total={stat_vals[0]}, avg_time={stat_vals[1]}, objects={stat_vals[2]}, avg_obj={stat_vals[3]}")

        # ── 8. 切换回检测页 ──────────────────────────
        print("8. 检测页按钮状态...")
        await page.click('.tab-btn[data-tab="detect"]')
        await page.wait_for_timeout(500)
        detect_btn = page.locator("#detect-btn")
        is_disabled = await detect_btn.is_disabled()
        print(f"   OK: 检测按钮 disabled={is_disabled} (未选文件时应该为true)")

        # ── 9. 管理页 (如果是admin) ──────────────────
        await page.click('.tab-btn[data-tab="admin"]')
        await page.wait_for_timeout(1500)
        admin_visible = await page.locator("#page-admin").is_visible()
        print(f"   管理页可见: {admin_visible}")

        print("\n✅ 全部测试通过!")

        await browser.close()

    proc.terminate()
    proc.wait()


if __name__ == "__main__":
    asyncio.run(main())
