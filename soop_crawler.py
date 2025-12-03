#!/usr/bin/env python3
"""
SOOP (숲) 실시간 방송 크롤러
현재 방송 중인 채널 목록을 가져오고 채팅/후원 내역을 실시간으로 수집
"""

import requests
import json
import time
from typing import List, Dict, Any
from bs4 import BeautifulSoup


class SoopBroadcastCrawler:
    """SOOP 방송 목록 크롤러"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
            'Referer': 'https://www.sooplive.co.kr/'
        })

    def get_live_broadcasts(self, limit: int = None) -> List[Dict[str, Any]]:
        """
        현재 방송 중인 채널 목록 가져오기 (모바일 API 사용)

        Args:
            limit: 가져올 방송 개수 제한 (None이면 전체)

        Returns:
            방송 정보 리스트
        """
        print(f"[INFO] 방송 목록 조회 중... {'(전체)' if limit is None else f'(최대 {limit}개)'}")

        broadcasts = []
        current_page = 1

        try:
            while True:
                # 모바일 API 사용 (POST 메서드)
                api_url = "https://api.m.sooplive.co.kr/broad/a/items2"
                data = {
                    'theme_id': 'all',
                    'group_id': '',
                    'category_no': '',
                    'current_page': str(current_page)
                }
                response = self.session.post(api_url, data=data, timeout=10)

                if response.status_code != 200:
                    print(f"[WARNING] API 응답 실패 (status: {response.status_code})")
                    break

                data = response.json()

                # 데이터 구조: data -> groups -> contents
                if 'data' not in data or 'groups' not in data['data']:
                    print(f"[WARNING] 예상하지 못한 응답 구조")
                    break

                groups = data['data']['groups']
                if not groups or 'contents' not in groups[0]:
                    break

                contents = groups[0]['contents']

                # contents가 비어있으면 종료
                if not contents:
                    break

                # 방송 정보 추출
                for item in contents:
                    if limit is not None and len(broadcasts) >= limit:
                        break

                    # 시청자 수 5명 이하는 제외
                    viewer_cnt = int(item.get('view_cnt', 0))
                    if viewer_cnt <= 5:
                        continue

                    broadcast = {
                        'user_id': item.get('user_id', ''),
                        'user_nick': item.get('user_nick', ''),
                        'broad_no': str(item.get('broad_no', '')),
                        'broad_title': item.get('title', ''),
                        'broad_cate': item.get('broad_cate_no', ''),
                        'viewer_cnt': viewer_cnt,
                        'broad_start': item.get('broad_start', ''),
                    }
                    broadcasts.append(broadcast)

                # 페이지네이션 체크
                if limit is not None and len(broadcasts) >= limit:
                    break

                print(f"[INFO] 페이지 {current_page} 조회 중...")
                current_page += 1
                time.sleep(0.1)  # API 호출 간 딜레이

            print(f"[SUCCESS] {len(broadcasts)}개 방송 정보 수집 완료")
            return broadcasts

        except Exception as e:
            print(f"[ERROR] 방송 목록 조회 실패: {e}")
            return broadcasts


    def display_broadcasts(self, broadcasts: List[Dict[str, Any]]):
        """방송 목록 콘솔 출력"""
        print("\n" + "="*80)
        print(f"현재 방송 중인 채널 ({len(broadcasts)}개)")
        print("="*80)

        for idx, broadcast in enumerate(broadcasts, 1):
            print(f"\n[{idx}] 방송 정보:")
            print(f"  - 스트리머: {broadcast['user_nick']} ({broadcast['user_id']})")
            print(f"  - 제목: {broadcast['broad_title']}")
            print(f"  - 카테고리: {broadcast['broad_cate']}")
            print(f"  - 시청자 수: {broadcast['viewer_cnt']:,}명")
            print(f"  - 방송 번호: {broadcast['broad_no']}")
            print(f"  - URL: https://play.sooplive.co.kr/{broadcast['user_id']}/{broadcast['broad_no']}")

        print("\n" + "="*80)


class SoopChatMonitor:
    """SOOP 채팅/후원 모니터링 (WebSocket 연결)"""

    def __init__(self, user_id: str, broad_no: str):
        self.user_id = user_id
        self.broad_no = broad_no
        self.ws = None

    async def connect(self):
        """WebSocket 연결 (구현 예정)"""
        print(f"[TODO] WebSocket 연결 구현 필요: {self.user_id} / {self.broad_no}")
        print("[INFO] 채팅 프로토콜 분석 후 구현 예정")

    async def listen(self):
        """채팅/후원 메시지 수신 (구현 예정)"""
        print("[TODO] 메시지 수신 로직 구현 필요")


def main():
    """메인 실행 함수"""
    print("="*80)
    print("SOOP 실시간 방송 크롤러")
    print("="*80)

    # 1. 방송 목록 크롤링
    crawler = SoopBroadcastCrawler()
    broadcasts = crawler.get_live_broadcasts(limit=None)

    if not broadcasts:
        print("[ERROR] 방송 목록을 가져올 수 없습니다.")
        return

    # 2. 방송 목록 JSON 파일에 저장
    output_file = 'broadcasts.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(broadcasts, f, ensure_ascii=False, indent=2)
    print(f"\n[SUCCESS] 방송 목록이 {output_file}에 저장되었습니다.")

    # 3. 채팅 모니터링 (향후 구현)
    print("[INFO] 채팅 모니터링 기능은 WebSocket 프로토콜 분석 후 구현됩니다.")


if __name__ == "__main__":
    main()
