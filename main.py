#!/usr/bin/env python3
"""
SOOP 방송 크롤러 + 채팅 모니터 통합 실행
1. 현재 방송 중인 채널 목록 조회
2. 원하는 방송 선택
3. 실시간 채팅 모니터링
"""

import asyncio
from soop_crawler import SoopBroadcastCrawler
from chat_monitor import SoopChatMonitor


def display_broadcasts(broadcasts, limit=10):
    """
    방송 목록을 보기 좋게 출력

    Args:
        broadcasts: 방송 정보 리스트
        limit: 표시할 방송 개수 (기본 10개)
    """
    print("\n" + "=" * 80)
    print(f"현재 방송 중인 채널 (상위 {min(limit, len(broadcasts))}개)")
    print("=" * 80)

    for idx, broadcast in enumerate(broadcasts[:limit], 1):
        print(f"\n[{idx}] {broadcast['user_nick']} ({broadcast['user_id']})")
        print(f"    제목: {broadcast['broad_title']}")
        print(f"    시청자: {broadcast['viewer_cnt']:,}명")
        print(f"    방송번호: {broadcast['broad_no']}")

    print("\n" + "=" * 80)


async def main():
    """메인 실행 함수"""
    print("=" * 80)
    print("SOOP 방송 크롤러 + 채팅 모니터")
    print("=" * 80)

    # 1. 방송 목록 크롤링
    print("\n[1/3] 방송 목록을 가져오는 중...")
    crawler = SoopBroadcastCrawler()
    broadcasts = crawler.get_live_broadcasts(limit=None)

    if not broadcasts:
        print("[ERROR] 방송 목록을 가져올 수 없습니다.")
        return

    print(f"[SUCCESS] {len(broadcasts)}개의 방송을 찾았습니다.")

    # 2. 방송 목록 표시 및 선택
    while True:
        display_broadcasts(broadcasts, limit=20)

        print("\n[2/3] 모니터링할 방송을 선택하세요")
        print("옵션:")
        print("  - 번호 입력: 해당 방송의 채팅 모니터링")
        print("  - 'exit' 또는 'q': 프로그램 종료")

        choice = input("\n선택: ").strip().lower()

        # 종료 명령
        if choice in ['exit', 'q', 'quit']:
            print("\n프로그램을 종료합니다.")
            return

        # 번호 선택
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(broadcasts):
                selected = broadcasts[idx]
                break
            else:
                print(f"[ERROR] 1부터 {min(20, len(broadcasts))} 사이의 숫자를 입력하세요.")
        except ValueError:
            print("[ERROR] 올바른 번호를 입력하세요.")

    # 3. 선택한 방송의 채팅 모니터링
    print(f"\n[3/3] 채팅 모니터링 시작")
    print(f"방송: {selected['user_nick']} - {selected['broad_title']}")
    print(f"URL: https://play.sooplive.co.kr/{selected['user_id']}/{selected['broad_no']}")
    print("\n종료하려면 Ctrl+C를 누르세요.\n")

    try:
        monitor = SoopChatMonitor(selected['user_id'], selected['broad_no'])
        await monitor.connect()
    except KeyboardInterrupt:
        print("\n\n[INFO] 사용자가 프로그램을 종료했습니다.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n[INFO] 프로그램이 종료되었습니다.")
