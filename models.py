"""캘린더 플러그인 데이터베이스 모델"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Date
from core.database import DBConnect
from core.models import Base


class CalendarEvent(Base):
    """캘린더 일정 테이블"""
    __tablename__ = DBConnect().table_prefix + "calendar_event"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    mb_id = Column(String(20), nullable=False, index=True)  # 작성자
    title = Column(String(200), nullable=False)  # 제목
    content = Column(Text)  # 내용
    start_date = Column(DateTime, nullable=False, index=True)  # 시작일시
    end_date = Column(DateTime)  # 종료일시
    all_day = Column(Boolean, default=False)  # 종일 일정 여부
    location = Column(String(200))  # 장소
    color = Column(String(20), default='#4ECDC4')  # 색상
    is_public = Column(Boolean, default=True)  # 공개 여부
    is_holiday = Column(Boolean, default=False)  # 공휴일 여부
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class CalendarNote(Base):
    """캘린더 메모 테이블"""
    __tablename__ = DBConnect().table_prefix + "calendar_note"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    mb_id = Column(String(20), nullable=False, index=True)
    note_date = Column(Date, nullable=False, index=True)  # 메모 날짜
    content = Column(Text, nullable=False)  # 메모 내용
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class CalendarConfig(Base):
    """캘린더 설정 테이블"""
    __tablename__ = DBConnect().table_prefix + "calendar_config"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    use_holiday_api = Column(Boolean, default=False)  # 공휴일 API 사용
    holiday_api_key = Column(String(100))  # 공휴일 API 키
    default_view = Column(String(20), default='month')  # 기본 뷰 (month, week, day)
    start_day = Column(Integer, default=0)  # 주 시작일 (0=일요일, 1=월요일)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

