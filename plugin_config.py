"""캘린더 플러그인 설정"""
import os

# module_name은 플러그인 폴더 이름
module_name = os.path.basename(os.path.dirname(os.path.realpath(__file__)))

# 라우터 prefix
router_prefix = "/calendar"
admin_router_prefix = ""

# 템플릿 경로
TEMPLATE_PATH = f"{module_name}/templates"

# 관리자 메뉴
admin_menu = {
    f"{module_name}": [
        {
            "name": "캘린더 관리",
            "url": "",
            "tag": "",
        },
        {
            "id": module_name + "1",
            "name": "일정 관리",
            "url": "/calendar/events",
            "tag": "calendar_events",
        },
        {
            "id": module_name + "2",
            "name": "캘린더 설정",
            "url": "/calendar/config",
            "tag": "calendar_config",
        },
    ]
}

# 캘린더 색상
EVENT_COLORS = [
    "#FF6B6B",  # 빨강
    "#4ECDC4",  # 청록
    "#45B7D1",  # 파랑
    "#FFA07A",  # 주황
    "#98D8C8",  # 민트
    "#F7DC6F",  # 노랑
    "#BB8FCE",  # 보라
    "#85C1E2",  # 하늘
]
