"""
Disney+ 品牌輿情監控系統 - 定時排程器
使用 APScheduler 設定每日定時排程，自動執行完整分析流程。

使用方式：
  python scheduler.py          # 啟動排程器 (背景持續運行)
  python scheduler.py --now    # 立即執行一次再啟動排程

設定排程時間：
  修改 .env 檔案中的 SCHEDULE_HOUR 和 SCHEDULE_MINUTE
"""

import sys
import os
import argparse
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import SCHEDULE_HOUR, SCHEDULE_MINUTE
from main import run_full_pipeline


def scheduled_job():
    """排程任務：執行完整的分析流程。"""
    print(f"\n⏰ [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 排程觸發，開始執行...")
    try:
        run_full_pipeline()
    except Exception as e:
        print(f"❌ 排程執行時發生錯誤: {e}")


def start_scheduler(run_now: bool = False):
    """
    啟動排程器。
    
    Args:
        run_now: 是否立即執行一次
    """
    try:
        from apscheduler.schedulers.blocking import BlockingScheduler
        from apscheduler.triggers.cron import CronTrigger
    except ImportError:
        print("❌ 請先安裝 APScheduler: pip install apscheduler")
        return

    scheduler = BlockingScheduler()

    # 設定每日排程
    trigger = CronTrigger(
        hour=SCHEDULE_HOUR,
        minute=SCHEDULE_MINUTE,
    )
    scheduler.add_job(
        scheduled_job,
        trigger=trigger,
        id="daily_analysis",
        name=f"每日輿情分析 (每天 {SCHEDULE_HOUR:02d}:{SCHEDULE_MINUTE:02d})",
    )

    print("=" * 60)
    print("🤖 Disney+ 輿情監控系統 - 排程器已啟動")
    print(f"⏰ 排程時間: 每天 {SCHEDULE_HOUR:02d}:{SCHEDULE_MINUTE:02d}")
    print(f"▶️  啟動時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("🔄 按 Ctrl+C 停止排程器")
    print("=" * 60)

    # 如果要立即執行一次
    if run_now:
        print("\n🚀 --now 參數：立即執行一次...")
        scheduled_job()

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("\n⏹️ 排程器已停止。")
        scheduler.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Disney+ 輿情監控排程器")
    parser.add_argument("--now", action="store_true", help="立即執行一次完整流程")
    args = parser.parse_args()

    start_scheduler(run_now=args.now)
