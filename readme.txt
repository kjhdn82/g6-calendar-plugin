Plugin Name: 캘린더 플러그인
Plugin URI: https://github.com/gnuboard/g6
Maker: G6 Team
Maker URI: https://github.com/gnuboard
Version: 1.0.0
Detail: 일정 관리 및 월간 캘린더를 제공하는 플러그인입니다. 공휴일 API 연동 지원.
License: MIT License
License URI: https://opensource.org/licenses/MIT

=== 캘린더 플러그인 ===

[기능]
- 월간/주간/일간 캘린더 뷰
- 일정 등록/수정/삭제
- 메모 작성
- 공휴일 자동 표시 (한국천문연구원 API)
- 색상별 일정 구분
- 공개/비공개 일정

[사용 방법]
1. 플러그인 활성화
2. /calendar 접속 → 캘린더 보기
3. 날짜 클릭 → 일정 등록
4. 관리자에서 전체 일정 관리

[공휴일 API]
한국천문연구원 공휴일 API 사용
.env 파일에 API 키 추가:
KOREA_HOLIDAY_API_KEY=your_api_key

[사용자 페이지]
- /calendar - 캘린더 메인
- /calendar/event/{id} - 일정 상세

[관리자 메뉴]
- 일정 관리: /admin/calendar/events
- 캘린더 설정: /admin/calendar/config

[버전]
1.0.0

[작성자]
G6 Team


