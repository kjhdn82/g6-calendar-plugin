"""캘린더 사용자 라우터"""
from fastapi import APIRouter, Request, Depends, Form, HTTPException, Query
from fastapi.responses import RedirectResponse, HTMLResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
import calendar

from core.database import get_db
from core.template import theme_asset, UserTemplates
from lib.dependency.auth import get_login_member_optional
from ..models import CalendarEvent, CalendarNote
from .. import plugin_config
from ..plugin_config import TEMPLATE_PATH, EVENT_COLORS

router = APIRouter()
templates = UserTemplates()
templates.env.globals["theme_asset"] = theme_asset


@router.get("/")
async def calendar_main(
    request: Request,
    year: Optional[int] = None,
    month: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """캘린더 메인 페이지"""
    # 현재 날짜 또는 지정된 날짜
    now = datetime.now()
    year = year or now.year
    month = month or now.month
    
    # 해당 월의 모든 일정 가져오기 (시작일 또는 종료일이 해당 월에 포함되는 경우)
    month_start = datetime(year, month, 1)
    if month == 12:
        month_end = datetime(year + 1, 1, 1)
    else:
        month_end = datetime(year, month + 1, 1)
    
    events = db.query(CalendarEvent).filter(
        CalendarEvent.is_public == True
    ).filter(
        # 시작일이 해당 월에 있거나, 종료일이 해당 월에 있거나, 해당 월을 포함하는 일정
        (CalendarEvent.start_date < month_end) & 
        ((CalendarEvent.end_date == None) | (CalendarEvent.end_date >= month_start))
    ).all()
    
    # 캘린더 데이터 생성
    cal = calendar.monthcalendar(year, month)
    
    # 이벤트를 날짜별로 그룹화 (시작일부터 종료일까지 모든 날짜에 표시)
    events_by_date = {}
    for event in events:
        # 시작일과 종료일 결정
        event_start = event.start_date.date() if isinstance(event.start_date, datetime) else event.start_date
        if event.end_date:
            event_end = event.end_date.date() if isinstance(event.end_date, datetime) else event.end_date
        else:
            event_end = event_start
        
        # 해당 월의 범위 내에서만 표시
        display_start = max(event_start, month_start.date())
        display_end = min(event_end, (month_end - timedelta(days=1)).date())
        
        # 시작일부터 종료일까지 모든 날짜에 일정 추가
        current_date = display_start
        while current_date <= display_end:
            date_key = current_date.strftime('%Y-%m-%d')
            if date_key not in events_by_date:
                events_by_date[date_key] = []
            events_by_date[date_key].append(event)
            current_date += timedelta(days=1)
    
    return templates.TemplateResponse(
        f"{plugin_config.TEMPLATE_PATH}/calendar.html",
        {
            "request": request,
            "title": f"{year}년 {month}월 캘린더",
            "year": year,
            "month": month,
            "calendar_weeks": cal,
            "events_by_date": events_by_date,
            "today": now.day if year == now.year and month == now.month else None,
        }
    )


@router.get("/event/{event_id}")
async def view_event(request: Request, event_id: int, db: Session = Depends(get_db)):
    """일정 상세 보기"""
    event = db.query(CalendarEvent).filter(CalendarEvent.id == event_id).first()
    
    if not event:
        raise HTTPException(status_code=404, detail="일정을 찾을 수 없습니다.")
    
    return templates.TemplateResponse(
        f"{plugin_config.TEMPLATE_PATH}/event_detail.html",
        {
            "request": request,
            "title": event.title,
            "event": event,
        }
    )


@router.post("/event/create")
async def create_event(
    request: Request,
    title: str = Form(...),
    content: str = Form(""),
    start_date: str = Form(...),
    end_date: str = Form(None),
    all_day: bool = Form(False),
    location: str = Form(""),
    color: str = Form("#4ECDC4"),
    db: Session = Depends(get_db),
    member: Optional[object] = Depends(get_login_member_optional)
):
    """일정 생성"""
    if not member:
        return RedirectResponse(url="/bbs/login?url=/calendar", status_code=303)
    
    event = CalendarEvent(
        mb_id=member.mb_id,
        title=title,
        content=content,
        start_date=datetime.fromisoformat(start_date),
        end_date=datetime.fromisoformat(end_date) if end_date else None,
        all_day=all_day,
        location=location,
        color=color,
        is_public=True
    )
    
    db.add(event)
    db.commit()
    
    return RedirectResponse(url="/calendar", status_code=303)


@router.get("/event/{event_id}/edit")
async def edit_event_form(
    request: Request,
    event_id: int,
    db: Session = Depends(get_db),
    member: Optional[object] = Depends(get_login_member_optional)
):
    """일정 수정 폼"""
    if not member:
        return RedirectResponse(url="/bbs/login?url=/calendar", status_code=303)
    
    event = db.query(CalendarEvent).filter(CalendarEvent.id == event_id).first()
    
    if not event:
        raise HTTPException(status_code=404, detail="일정을 찾을 수 없습니다.")
    
    # 작성자만 수정 가능
    if event.mb_id != member.mb_id:
        raise HTTPException(status_code=403, detail="수정 권한이 없습니다.")
    
    return templates.TemplateResponse(
        f"{plugin_config.TEMPLATE_PATH}/event_edit.html",
        {
            "request": request,
            "title": "일정 수정",
            "event": event,
        }
    )


@router.post("/event/{event_id}/edit")
async def edit_event(
    request: Request,
    event_id: int,
    title: str = Form(...),
    content: str = Form(""),
    start_date: str = Form(...),
    end_date: str = Form(None),
    all_day: bool = Form(False),
    location: str = Form(""),
    color: str = Form("#4ECDC4"),
    db: Session = Depends(get_db),
    member: Optional[object] = Depends(get_login_member_optional)
):
    """일정 수정 처리"""
    if not member:
        return RedirectResponse(url="/bbs/login?url=/calendar", status_code=303)
    
    event = db.query(CalendarEvent).filter(CalendarEvent.id == event_id).first()
    
    if not event:
        raise HTTPException(status_code=404, detail="일정을 찾을 수 없습니다.")
    
    # 작성자만 수정 가능
    if event.mb_id != member.mb_id:
        raise HTTPException(status_code=403, detail="수정 권한이 없습니다.")
    
    # 일정 업데이트
    event.title = title
    event.content = content
    event.start_date = datetime.fromisoformat(start_date)
    event.end_date = datetime.fromisoformat(end_date) if end_date else None
    event.all_day = all_day
    event.location = location
    event.color = color
    
    db.commit()
    
    return RedirectResponse(url=f"/calendar/event/{event_id}", status_code=303)


@router.get("/event/{event_id}/delete")
async def delete_event(
    request: Request,
    event_id: int,
    db: Session = Depends(get_db),
    member: Optional[object] = Depends(get_login_member_optional)
):
    """일정 삭제"""
    if not member:
        return RedirectResponse(url="/bbs/login?url=/calendar", status_code=303)
    
    event = db.query(CalendarEvent).filter(CalendarEvent.id == event_id).first()
    
    if not event:
        raise HTTPException(status_code=404, detail="일정을 찾을 수 없습니다.")
    
    # 작성자만 삭제 가능
    if event.mb_id != member.mb_id:
        raise HTTPException(status_code=403, detail="삭제 권한이 없습니다.")
    
    db.delete(event)
    db.commit()
    
    return RedirectResponse(url="/calendar", status_code=303)
