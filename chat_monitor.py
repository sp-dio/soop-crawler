#!/usr/bin/env python3
"""
SOOP (숲) 실시간 채팅 모니터
WebSocket을 통해 방송 채팅을 실시간으로 수신하고 콘솔에 출력
"""

import ssl
import certifi
import asyncio
import websockets
import requests
from typing import Tuple, Optional


# 프로토콜 상수
F = "\x0c"  # Form-feed character (0x0C)
ESC = "\x1b\t"  # Escape sequence (0x1B + TAB)
SEPARATOR = "+" + "-" * 70 + "+"


def get_chat_info(user_id: str, broad_no: str) -> Optional[Tuple[str, str, str]]:
    """
    방송 정보 API를 호출하여 채팅 서버 연결 정보를 가져옴

    Args:
        user_id: 방송자 ID
        broad_no: 방송 번호

    Returns:
        (CHDOMAIN, CHATNO, CHPT) 튜플 또는 실패 시 None
    """
    url = 'https://live.afreecatv.com/afreeca/player_live_api.php'
    data = {
        'bid': user_id,
        'bno': broad_no,
        'type': 'live',
        'confirm_adult': 'false',
        'player_type': 'html5',
        'mode': 'landing',
        'from_api': '0',
        'pwd': '',
        'stream_type': 'common',
        'quality': 'HD'
    }

    try:
        response = requests.post(f'{url}?bjid={user_id}', data=data, timeout=10)
        response.raise_for_status()
        res = response.json()

        # 채팅 서버 정보 추출
        CHDOMAIN = res["CHANNEL"]["CHDOMAIN"].lower()
        CHATNO = res["CHANNEL"]["CHATNO"]
        # 포트 번호에 +1 (오픈소스 참고)
        CHPT = str(int(res["CHANNEL"]["CHPT"]) + 1)

        print(f"\n{SEPARATOR}")
        print(f"[INFO] 채팅 서버 연결 정보")
        print(f"  - CHDOMAIN: {CHDOMAIN}")
        print(f"  - CHATNO: {CHATNO}")
        print(f"  - CHPT: {CHPT}")
        print(f"{SEPARATOR}\n")

        return CHDOMAIN, CHATNO, CHPT

    except requests.RequestException as e:
        print(f"[ERROR] API 요청 중 오류 발생: {e}")
        return None
    except KeyError as e:
        print(f"[ERROR] 응답에서 필요한 데이터를 찾을 수 없습니다: {e}")
        return None


def create_ssl_context():
    """
    WebSocket 연결용 SSL 컨텍스트 생성
    인증서 검증을 비활성화하여 연결 안정성 확보
    """
    ssl_context = ssl.create_default_context()
    ssl_context.load_verify_locations(certifi.where())
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    return ssl_context


def calculate_byte_size(string: str) -> int:
    """
    문자열의 바이트 크기 계산 (UTF-8 인코딩 + 6바이트 추가)

    Args:
        string: 크기를 계산할 문자열

    Returns:
        바이트 크기
    """
    return len(string.encode('utf-8')) + 6


def decode_message(bytes_data: bytes, debug_mode: bool = False, current_bj_id: str = ""):
    """
    수신한 바이트 데이터를 파싱하여 채팅 메시지 출력

    Args:
        bytes_data: WebSocket으로부터 수신한 바이트 데이터
        debug_mode: 디버그 정보 출력 여부
        current_bj_id: 현재 방송 BJ 아이디 (URL에서 추출)
    """
    try:
        # Form-feed 문자(0x0C)로 분리
        parts = bytes_data.split(b'\x0c')
        messages = [part.decode('utf-8', errors='ignore') for part in parts]

        # 디버그 모드: 모든 메시지의 구조 출력
        if debug_mode:
            print(f"\n{'='*70}")
            print(f"[DEBUG] 원시 데이터 전체: {bytes_data}")
            print(f"[DEBUG] 파트 개수: {len(messages)}")
            print(f"[DEBUG] 파싱된 파트들 (전체):")
            for i, msg in enumerate(messages):  # 전체 출력
                print(f"  [{i:2d}] {repr(msg)}")
            print(f"{'='*70}\n")

        # 모든 메시지 타입 처리
        if len(messages) >= 3:
            comment = messages[1]
            user_id = messages[2] if len(messages) > 2 else ""

            # 시스템 메시지 제외
            # 입장/퇴장: '1', '-1'
            # 접속자 목록: user_id나 comment에 'fw=' 포함
            # 시스템 상태: comment에 '|' 포함 (숫자|숫자 형태)
            if comment in ['1', '-1'] or 'fw=' in user_id or 'fw=' in comment or '|' in comment:
                return

            # 스티커/후원 메시지 판별 (파트 14개 + [4]가 숫자)
            if len(messages) == 14 and messages[4].isdigit() and int(messages[4]) > 0:
                # 스티커/후원 메시지
                sender_id = messages[2]  # 보낸 사람 아이디
                sender_nick = messages[3] if messages[3] else sender_id  # 보낸 사람 닉네임
                item_count = messages[4]  # 개수

                print(f"[후원] {sender_nick}({sender_id}): {item_count}개")
                return

            # 일반 채팅 메시지
            # 닉네임 찾기: [6] 우선, 없으면 [3], 없으면 user_id
            user_nickname = user_id
            if len(messages) > 6 and messages[6] and messages[6] not in ['0', '-1', '']:
                user_nickname = messages[6]
            elif len(messages) > 3 and messages[3] and messages[3] not in ['0', '-1', '']:
                user_nickname = messages[3]

            # 일반 채팅 출력
            print(f"[채팅] {user_nickname}({user_id}): {comment}")

    except Exception as e:
        # 파싱 에러 출력
        print(f"[ERROR] 메시지 파싱 오류: {e}")


class SoopChatMonitor:
    """SOOP 채팅 모니터 클래스"""

    def __init__(self, user_id: str, broad_no: str):
        """
        Args:
            user_id: 방송자 ID
            broad_no: 방송 번호
        """
        self.user_id = user_id
        self.broad_no = broad_no
        self.ssl_context = create_ssl_context()

    async def connect(self):
        """
        WebSocket으로 채팅 서버에 연결하고 메시지 수신 시작
        """
        # 1. API로 채팅 서버 정보 가져오기
        chat_info = get_chat_info(self.user_id, self.broad_no)
        if chat_info is None:
            print("[ERROR] 채팅 서버 정보를 가져올 수 없습니다.")
            return

        CHDOMAIN, CHATNO, CHPT = chat_info

        try:
            # 2. WebSocket 연결
            ws_url = f"wss://{CHDOMAIN}:{CHPT}/Websocket/{self.user_id}"
            print(f"[INFO] WebSocket 연결 중: {ws_url}")

            async with websockets.connect(
                ws_url,
                subprotocols=['chat'],
                ssl=self.ssl_context,
                ping_interval=None  # 수동 ping 사용
            ) as websocket:
                # 3. 초기화 패킷 전송
                await self._initialize_connection(websocket, CHATNO)

                # 4. 메시지 수신 + Ping 전송 동시 실행
                print(f"[SUCCESS] 채팅 모니터링 시작\n")
                await asyncio.gather(
                    self._receive_messages(websocket),
                    self._send_ping(websocket)
                )

        except Exception as e:
            print(f"[ERROR] WebSocket 연결 오류: {e}")

    async def _initialize_connection(self, websocket, chatno: str):
        """
        WebSocket 연결 후 초기화 패킷 전송

        Args:
            websocket: WebSocket 연결 객체
            chatno: 채팅방 번호
        """
        # 연결 패킷
        CONNECT_PACKET = f'{ESC}000100000600{F*3}16{F}'
        await websocket.send(CONNECT_PACKET)
        print(f"[INFO] 연결 패킷 전송 완료")

        # 2초 대기 (서버 처리 시간)
        await asyncio.sleep(2)

        # 채팅방 입장 패킷
        byte_size = calculate_byte_size(chatno)
        JOIN_PACKET = f'{ESC}0002{byte_size:06}00{F}{chatno}{F*5}'
        await websocket.send(JOIN_PACKET)
        print(f"[INFO] 채팅방 입장 패킷 전송 완료")

    async def _receive_messages(self, websocket):
        """
        WebSocket으로부터 메시지를 계속 수신

        Args:
            websocket: WebSocket 연결 객체
        """
        while True:
            try:
                data = await websocket.recv()
                decode_message(data, debug_mode=False, current_bj_id=self.user_id)  # BJ 아이디 전달
            except websockets.exceptions.ConnectionClosed:
                print("\n[WARNING] WebSocket 연결이 종료되었습니다.")
                break
            except Exception as e:
                print(f"\n[ERROR] 메시지 수신 오류: {e}")
                break

    async def _send_ping(self, websocket):
        """
        60초마다 Ping 패킷을 전송하여 연결 유지

        Args:
            websocket: WebSocket 연결 객체
        """
        PING_PACKET = f'{ESC}000000000100{F}'

        while True:
            try:
                await asyncio.sleep(60)  # 60초 대기
                await websocket.send(PING_PACKET)
                # Ping 전송 로그는 출력하지 않음 (너무 빈번함)
            except websockets.exceptions.ConnectionClosed:
                break
            except Exception as e:
                print(f"\n[ERROR] Ping 전송 오류: {e}")
                break


async def main():
    """메인 실행 함수"""
    print("=" * 80)
    print("SOOP 실시간 채팅 모니터")
    print("=" * 80)

    # 방송 URL 입력 받기
    print("\n방송 URL 입력 예시: https://play.sooplive.co.kr/zkwks4413/289630308")
    url = input("방송 URL을 입력하세요: ").strip()

    # URL에서 user_id와 broad_no 추출
    try:
        parts = url.rstrip('/').split('/')
        broad_no = parts[-1]
        user_id = parts[-2]

        print(f"\n[INFO] 방송자 ID: {user_id}")
        print(f"[INFO] 방송 번호: {broad_no}")

        # 채팅 모니터 시작
        monitor = SoopChatMonitor(user_id, broad_no)
        await monitor.connect()

    except IndexError:
        print("[ERROR] 잘못된 URL 형식입니다.")
        print("올바른 형식: https://play.sooplive.co.kr/{user_id}/{broad_no}")
    except KeyboardInterrupt:
        print("\n\n[INFO] 사용자가 프로그램을 종료했습니다.")


if __name__ == "__main__":
    asyncio.run(main())
