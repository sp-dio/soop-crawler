# SOOP 방송 크롤러 + 채팅 모니터

SOOP (숲, 구 아프리카TV)의 실시간 방송 목록을 크롤링하고 채팅을 모니터링하는 Python 프로그램

## 기능

### 1. 방송 목록 크롤링 (`soop_crawler.py`)
- 현재 방송 중인 모든 채널 조회
- 시청자 5명 이하 방송 자동 필터링
- JSON 파일로 저장 (`broadcasts.json`)

### 2. 실시간 채팅 모니터링 (`chat_monitor.py`)
- WebSocket을 통한 실시간 채팅 수신
- 채팅 메시지 콘솔 출력
- 자동 연결 유지 (60초 ping)

### 3. 통합 실행 (`main.py`)
- 방송 목록 조회 → 방송 선택 → 채팅 모니터링
- 사용자 친화적인 인터페이스

## 설치

```bash
# 가상환경 활성화
source venv/bin/activate

# 필요 패키지 설치 (이미 설치됨)
pip install requests websockets certifi beautifulsoup4
```

## 사용 방법

### 방법 1: 통합 실행 (추천)

```bash
python main.py
```

1. 자동으로 방송 목록을 가져옴
2. 상위 20개 방송이 표시됨
3. 번호를 선택하면 해당 방송의 채팅 모니터링 시작
4. `Ctrl+C`로 종료

### 방법 2: 방송 목록만 조회

```bash
python soop_crawler.py
```

- 모든 방송 목록이 `broadcasts.json`에 저장됨

### 방법 3: 특정 방송 채팅만 모니터링

```bash
python chat_monitor.py
```

- 방송 URL 입력 요청
- 예시: `https://play.sooplive.co.kr/zkwks4413/289630308`

## 출력 예시

```
================================================================================
현재 방송 중인 채널 (상위 10개)
================================================================================

[1] 깨박이깨박이 (dlghfjs)
    제목: 롤 마스터 승급전
    시청자: 4,523명
    방송번호: 289629732

[2] 철구형 (bestchobo)
    제목: 종합게임
    시청자: 3,891명
    방송번호: 289630108

...

선택: 1

[SUCCESS] 채팅 모니터링 시작
+----------------------------------------------------------------------+
| 시청자123[viewer123] - ㅋㅋㅋㅋㅋ
+----------------------------------------------------------------------+
| 팬123[fan456] - 깨박이형 화이팅!
+----------------------------------------------------------------------+
```

## 파일 구조

```
soop-crawler/
├── venv/                    # 가상환경
├── soop_crawler.py          # 방송 목록 크롤러
├── chat_monitor.py          # 채팅 모니터
├── main.py                  # 통합 실행 스크립트
├── broadcasts.json          # 방송 목록 저장 (자동 생성)
└── README.md               # 사용 설명서
```

## 기술 스택

- **Python 3.7+**
- **requests**: HTTP API 호출
- **websockets**: WebSocket 연결
- **certifi**: SSL/TLS 인증서
- **beautifulsoup4**: HTML 파싱 (필요 시)
- **asyncio**: 비동기 처리

## 주요 기능 상세

### WebSocket 프로토콜
- 연결: `wss://{CHDOMAIN}:{CHPT}/Websocket/{user_id}`
- 초기화: CONNECT → JOIN → PING
- Keep-alive: 60초마다 자동 ping
- 메시지 파싱: Form-feed 문자(`\x0c`) 기반 분리

### API 엔드포인트
- 방송 목록: `https://api.m.sooplive.co.kr/broad/a/items2`
- 채팅 서버 정보: `https://live.afreecatv.com/afreeca/player_live_api.php`

## 주의사항

- 시청자 5명 이하 방송은 자동으로 필터링됨
- WebSocket 연결이 끊기면 자동 종료 (재연결 미구현)
- 채팅 메시지만 출력 (후원 메시지는 별도 파싱 필요)
- SSL 인증서 검증 비활성화 (연결 안정성 우선)

## 종료

- `Ctrl+C`: 프로그램 종료
- `exit` 또는 `q`: 방송 선택 화면에서 종료

## 라이선스

개인 프로젝트 / 교육 목적

## 참고

- 오픈소스 참고: https://github.com/cha2hyun/afreecatv-chat-crawler
- SOOP 공식 사이트: https://www.sooplive.co.kr
