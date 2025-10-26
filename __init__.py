"""캘린더 플러그인"""
__all__ = ["admin", "user"]

from .admin import register_admin_menu, register_admin_router
from .user import register_user_router


def register_plugin():
    """플러그인 활성화시 실행"""
    # 데이터베이스 테이블 생성
    from core.database import DBConnect
    from core.models import Base
    from .models import CalendarEvent, CalendarNote, CalendarConfig
    
    try:
        Base.metadata.create_all(
            bind=DBConnect().engine,
            tables=[
                CalendarEvent.__table__,
                CalendarNote.__table__,
                CalendarConfig.__table__
            ],
            checkfirst=True
        )
        print("✅ Calendar tables created successfully")
        
        # 기본 설정 생성
        _create_default_config()
        
    except Exception as e:
        print(f"❌ Calendar Table Creation Error: {e}")
    
    # 라우터 등록
    register_admin_router()
    register_user_router()


def _create_default_config():
    """기본 캘린더 설정 생성"""
    from core.database import DBConnect
    from .models import CalendarConfig
    
    try:
        with DBConnect().sessionLocal() as db:
            if db.query(CalendarConfig).count() > 0:
                return
            
            config = CalendarConfig(
                use_holiday_api=False,
                default_view='month',
                start_day=0
            )
            
            db.add(config)
            db.commit()
            print("✅ Default calendar config created")
            
    except Exception as e:
        print(f"❌ Default calendar config error: {e}")


def unregister_plugin():
    """플러그인 비활성화시 실행"""
    pass
