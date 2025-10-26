"""캘린더 관리자 라우터"""
from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from datetime import datetime

from core.database import get_db
from core.template import AdminTemplates
from ..models import CalendarEvent, CalendarConfig
from ..plugin_config import TEMPLATE_PATH, admin_router_prefix, module_name

admin_router = APIRouter(prefix=admin_router_prefix, tags=[module_name + '_admin'])
templates = AdminTemplates()


@admin_router.get("/calendar/events")
async def calendar_events_list(request: Request, db: Session = Depends(get_db)):
    """일정 관리 페이지"""
    request.session["menu_key"] = module_name
    request.session["plugin_submenu_key"] = module_name + "1"
    
    events = db.query(CalendarEvent).order_by(CalendarEvent.start_date.desc()).limit(50).all()
    
    return templates.TemplateResponse(
        f"{TEMPLATE_PATH}/admin/events.html",
        {
            "request": request,
            "events": events,
        }
    )


@admin_router.get("/calendar/config")
async def calendar_config_form(request: Request, db: Session = Depends(get_db)):
    """캘린더 설정 페이지"""
    request.session["menu_key"] = module_name
    request.session["plugin_submenu_key"] = module_name + "2"
    
    config = db.query(CalendarConfig).first()
    
    if not config:
        config = CalendarConfig()
        db.add(config)
        db.commit()
        db.refresh(config)
    
    return templates.TemplateResponse(
        f"{TEMPLATE_PATH}/admin/config.html",
        {
            "request": request,
            "config": config,
        }
    )


@admin_router.post("/calendar/config")
async def calendar_config_update(
    request: Request,
    use_holiday_api: bool = Form(False),
    holiday_api_key: str = Form(""),
    default_view: str = Form("month"),
    start_day: int = Form(0),
    db: Session = Depends(get_db)
):
    """캘린더 설정 저장"""
    config = db.query(CalendarConfig).first()
    
    if not config:
        config = CalendarConfig()
        db.add(config)
    
    config.use_holiday_api = use_holiday_api
    config.holiday_api_key = holiday_api_key
    config.default_view = default_view
    config.start_day = start_day
    
    db.commit()
    
    return RedirectResponse(url="/admin/calendar/config?saved=1", status_code=303)


@admin_router.post("/calendar/event/delete/{event_id}")
async def delete_event(request: Request, event_id: int, db: Session = Depends(get_db)):
    """일정 삭제"""
    event = db.query(CalendarEvent).filter(CalendarEvent.id == event_id).first()
    
    if event:
        db.delete(event)
        db.commit()
    
    return RedirectResponse(url="/admin/calendar/events?deleted=1", status_code=303)
