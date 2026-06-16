from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_bookings(
    request: Request,
    db: Session,
):

    query = db.query(models.Bookings)

    bookings_all = query.all()
    bookings_all = (
        [new_data.to_dict() for new_data in bookings_all]
        if bookings_all
        else bookings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_all": bookings_all},
    }
    return res


async def get_notification_providers(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationProviders)

    notification_providers_all = query.all()
    notification_providers_all = (
        [new_data.to_dict() for new_data in notification_providers_all]
        if notification_providers_all
        else notification_providers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_providers_all": notification_providers_all},
    }
    return res


async def get_notification_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationLogs)

    notification_logs_all = query.all()
    notification_logs_all = (
        [new_data.to_dict() for new_data in notification_logs_all]
        if notification_logs_all
        else notification_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_logs_all": notification_logs_all},
    }
    return res


async def post_service_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostServiceCategories,
):
    name: str = raw_data.name
    slug: str = raw_data.slug
    icon_name: str = raw_data.icon_name
    display_order: Union[int, float] = raw_data.display_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "slug": slug,
        "icon_name": icon_name,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
    }
    new_service_categories = models.ServiceCategories(**record_to_be_added)
    db.add(new_service_categories)
    db.commit()
    db.refresh(new_service_categories)
    service_categories_inserted_record = new_service_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "service_categories_inserted_record": service_categories_inserted_record
        },
    }
    return res


async def get_service_price_overrides(
    request: Request,
    db: Session,
):

    query = db.query(models.ServicePriceOverrides)

    service_price_overrides_all = query.all()
    service_price_overrides_all = (
        [new_data.to_dict() for new_data in service_price_overrides_all]
        if service_price_overrides_all
        else service_price_overrides_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_price_overrides_all": service_price_overrides_all},
    }
    return res


async def get_services(
    request: Request,
    db: Session,
):

    query = db.query(models.Services)

    services_all = query.all()
    services_all = (
        [new_data.to_dict() for new_data in services_all]
        if services_all
        else services_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"services_all": services_all},
    }
    return res


async def get_invoices(
    request: Request,
    db: Session,
):

    query = db.query(models.Invoices)

    invoices_all = query.all()
    invoices_all = (
        [new_data.to_dict() for new_data in invoices_all]
        if invoices_all
        else invoices_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_all": invoices_all},
    }
    return res


async def get_invoices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Invoices)
    query = query.filter(and_(models.Invoices.id == id))

    invoices_one = query.first()

    invoices_one = (
        (
            invoices_one.to_dict()
            if hasattr(invoices_one, "to_dict")
            else vars(invoices_one)
        )
        if invoices_one
        else invoices_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_one": invoices_one},
    }
    return res


async def get_expert_skills(
    request: Request,
    db: Session,
):

    query = db.query(models.ExpertSkills)

    expert_skills_all = query.all()
    expert_skills_all = (
        [new_data.to_dict() for new_data in expert_skills_all]
        if expert_skills_all
        else expert_skills_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_skills_all": expert_skills_all},
    }
    return res


async def get_experts(
    request: Request,
    db: Session,
):

    query = db.query(models.Experts)

    experts_all = query.all()
    experts_all = (
        [new_data.to_dict() for new_data in experts_all] if experts_all else experts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experts_all": experts_all},
    }
    return res


async def get_experts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Experts)
    query = query.filter(and_(models.Experts.id == id))

    experts_one = query.first()

    experts_one = (
        (
            experts_one.to_dict()
            if hasattr(experts_one, "to_dict")
            else vars(experts_one)
        )
        if experts_one
        else experts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experts_one": experts_one},
    }
    return res


async def post_experts(
    request: Request,
    db: Session,
    raw_data: schemas.PostExperts,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    email: str = raw_data.email
    city: str = raw_data.city
    address: str = raw_data.address
    rating: float = raw_data.rating
    total_jobs_completed: Union[int, float] = raw_data.total_jobs_completed
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "city": city,
        "name": name,
        "email": email,
        "phone": phone,
        "rating": rating,
        "address": address,
        "user_id": user_id,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "total_jobs_completed": total_jobs_completed,
    }
    new_experts = models.Experts(**record_to_be_added)
    db.add(new_experts)
    db.commit()
    db.refresh(new_experts)
    experts_inserted_record = new_experts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experts_inserted_record": experts_inserted_record},
    }
    return res


async def get_expert_skills_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExpertSkills)
    query = query.filter(and_(models.ExpertSkills.id == id))

    expert_skills_one = query.first()

    expert_skills_one = (
        (
            expert_skills_one.to_dict()
            if hasattr(expert_skills_one, "to_dict")
            else vars(expert_skills_one)
        )
        if expert_skills_one
        else expert_skills_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_skills_one": expert_skills_one},
    }
    return res


async def get_job_recommendations(
    request: Request,
    db: Session,
):

    query = db.query(models.JobRecommendations)

    job_recommendations_all = query.all()
    job_recommendations_all = (
        [new_data.to_dict() for new_data in job_recommendations_all]
        if job_recommendations_all
        else job_recommendations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"job_recommendations_all": job_recommendations_all},
    }
    return res


async def post_expert_skills(
    request: Request,
    db: Session,
    raw_data: schemas.PostExpertSkills,
):
    expert_id: Union[int, float] = raw_data.expert_id
    category_id: Union[int, float] = raw_data.category_id

    record_to_be_added = {"expert_id": expert_id, "category_id": category_id}
    new_expert_skills = models.ExpertSkills(**record_to_be_added)
    db.add(new_expert_skills)
    db.commit()
    db.refresh(new_expert_skills)
    expert_skills_inserted_record = new_expert_skills.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_skills_inserted_record": expert_skills_inserted_record},
    }
    return res


async def put_expert_skills_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExpertSkillsId,
):
    id: str = raw_data.id
    expert_id: Union[int, float] = raw_data.expert_id
    category_id: Union[int, float] = raw_data.category_id

    query = db.query(models.ExpertSkills)
    query = query.filter(and_(models.ExpertSkills.id == id))
    expert_skills_edited_record = query.first()

    if expert_skills_edited_record:
        for key, value in {
            "id": id,
            "expert_id": expert_id,
            "category_id": category_id,
        }.items():
            setattr(expert_skills_edited_record, key, value)

        db.commit()

        db.refresh(expert_skills_edited_record)

        expert_skills_edited_record = (
            expert_skills_edited_record.to_dict()
            if hasattr(expert_skills_edited_record, "to_dict")
            else vars(expert_skills_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_skills_edited_record": expert_skills_edited_record},
    }
    return res


async def delete_expert_skills_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExpertSkills)
    query = query.filter(and_(models.ExpertSkills.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        expert_skills_deleted = record_to_delete.to_dict()
    else:
        expert_skills_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_skills_deleted": expert_skills_deleted},
    }
    return res


async def put_experts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExpertsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    email: str = raw_data.email
    city: str = raw_data.city
    address: str = raw_data.address
    rating: float = raw_data.rating
    total_jobs_completed: Union[int, float] = raw_data.total_jobs_completed
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Experts)
    query = query.filter(and_(models.Experts.id == id))
    experts_edited_record = query.first()

    if experts_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "name": name,
            "email": email,
            "phone": phone,
            "rating": rating,
            "address": address,
            "user_id": user_id,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "total_jobs_completed": total_jobs_completed,
        }.items():
            setattr(experts_edited_record, key, value)

        db.commit()

        db.refresh(experts_edited_record)

        experts_edited_record = (
            experts_edited_record.to_dict()
            if hasattr(experts_edited_record, "to_dict")
            else vars(experts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experts_edited_record": experts_edited_record},
    }
    return res


async def delete_experts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Experts)
    query = query.filter(and_(models.Experts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        experts_deleted = record_to_delete.to_dict()
    else:
        experts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experts_deleted": experts_deleted},
    }
    return res


async def get_notification_templates(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationTemplates)

    notification_templates_all = query.all()
    notification_templates_all = (
        [new_data.to_dict() for new_data in notification_templates_all]
        if notification_templates_all
        else notification_templates_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_templates_all": notification_templates_all},
    }
    return res


async def get_chat_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.ChatMessages)

    chat_messages_all = query.all()
    chat_messages_all = (
        [new_data.to_dict() for new_data in chat_messages_all]
        if chat_messages_all
        else chat_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_all": chat_messages_all},
    }
    return res


async def get_mock_interview_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.MockInterviewSessions)

    mock_interview_sessions_all = query.all()
    mock_interview_sessions_all = (
        [new_data.to_dict() for new_data in mock_interview_sessions_all]
        if mock_interview_sessions_all
        else mock_interview_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_interview_sessions_all": mock_interview_sessions_all},
    }
    return res


async def get_admin_actions(
    request: Request,
    db: Session,
):

    query = db.query(models.AdminActions)

    admin_actions_all = query.all()
    admin_actions_all = (
        [new_data.to_dict() for new_data in admin_actions_all]
        if admin_actions_all
        else admin_actions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_actions_all": admin_actions_all},
    }
    return res


async def get_notification_templates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationTemplates)
    query = query.filter(and_(models.NotificationTemplates.id == id))

    notification_templates_one = query.first()

    notification_templates_one = (
        (
            notification_templates_one.to_dict()
            if hasattr(notification_templates_one, "to_dict")
            else vars(notification_templates_one)
        )
        if notification_templates_one
        else notification_templates_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_templates_one": notification_templates_one},
    }
    return res


async def get_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))

    bookings_one = query.first()

    bookings_one = (
        (
            bookings_one.to_dict()
            if hasattr(bookings_one, "to_dict")
            else vars(bookings_one)
        )
        if bookings_one
        else bookings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_one": bookings_one},
    }
    return res


async def post_bookings(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookings,
):
    booking_ref: str = raw_data.booking_ref
    user_id: Union[int, float] = raw_data.user_id
    service_id: Union[int, float] = raw_data.service_id
    expert_id: Union[int, float] = raw_data.expert_id
    customer_name: str = raw_data.customer_name
    customer_phone: str = raw_data.customer_phone
    service_date: str = convert_to_datetime(raw_data.service_date)
    service_time: str = convert_to_datetime(raw_data.service_time)
    address: str = raw_data.address
    city: str = raw_data.city
    amount: float = raw_data.amount
    complexity_level: Union[int, float] = raw_data.complexity_level
    ai_suggested_level: Union[int, float] = raw_data.ai_suggested_level
    payment_status: str = raw_data.payment_status
    status: str = raw_data.status
    rejection_reason: str = raw_data.rejection_reason
    notes: str = raw_data.notes
    invoice_url: str = raw_data.invoice_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "city": city,
        "notes": notes,
        "amount": amount,
        "status": status,
        "address": address,
        "user_id": user_id,
        "expert_id": expert_id,
        "service_id": service_id,
        "booking_ref": booking_ref,
        "invoice_url": invoice_url,
        "service_date": service_date,
        "service_time": service_time,
        "created_at_dt": created_at_dt,
        "customer_name": customer_name,
        "updated_at_dt": updated_at_dt,
        "customer_phone": customer_phone,
        "payment_status": payment_status,
        "complexity_level": complexity_level,
        "rejection_reason": rejection_reason,
        "ai_suggested_level": ai_suggested_level,
    }
    new_bookings = models.Bookings(**record_to_be_added)
    db.add(new_bookings)
    db.commit()
    db.refresh(new_bookings)
    bookings_inserted_record = new_bookings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_inserted_record": bookings_inserted_record},
    }
    return res


async def put_bookings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookingsId,
):
    id: str = raw_data.id
    booking_ref: str = raw_data.booking_ref
    user_id: Union[int, float] = raw_data.user_id
    service_id: Union[int, float] = raw_data.service_id
    expert_id: Union[int, float] = raw_data.expert_id
    customer_name: str = raw_data.customer_name
    customer_phone: str = raw_data.customer_phone
    service_date: str = convert_to_datetime(raw_data.service_date)
    service_time: str = convert_to_datetime(raw_data.service_time)
    address: str = raw_data.address
    city: str = raw_data.city
    amount: float = raw_data.amount
    complexity_level: Union[int, float] = raw_data.complexity_level
    ai_suggested_level: Union[int, float] = raw_data.ai_suggested_level
    payment_status: str = raw_data.payment_status
    status: str = raw_data.status
    rejection_reason: str = raw_data.rejection_reason
    notes: str = raw_data.notes
    invoice_url: str = raw_data.invoice_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))
    bookings_edited_record = query.first()

    if bookings_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "notes": notes,
            "amount": amount,
            "status": status,
            "address": address,
            "user_id": user_id,
            "expert_id": expert_id,
            "service_id": service_id,
            "booking_ref": booking_ref,
            "invoice_url": invoice_url,
            "service_date": service_date,
            "service_time": service_time,
            "created_at_dt": created_at_dt,
            "customer_name": customer_name,
            "updated_at_dt": updated_at_dt,
            "customer_phone": customer_phone,
            "payment_status": payment_status,
            "complexity_level": complexity_level,
            "rejection_reason": rejection_reason,
            "ai_suggested_level": ai_suggested_level,
        }.items():
            setattr(bookings_edited_record, key, value)

        db.commit()

        db.refresh(bookings_edited_record)

        bookings_edited_record = (
            bookings_edited_record.to_dict()
            if hasattr(bookings_edited_record, "to_dict")
            else vars(bookings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_edited_record": bookings_edited_record},
    }
    return res


async def delete_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bookings_deleted = record_to_delete.to_dict()
    else:
        bookings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_deleted": bookings_deleted},
    }
    return res


async def get_pricing_levels(
    request: Request,
    db: Session,
):

    query = db.query(models.PricingLevels)

    pricing_levels_all = query.all()
    pricing_levels_all = (
        [new_data.to_dict() for new_data in pricing_levels_all]
        if pricing_levels_all
        else pricing_levels_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pricing_levels_all": pricing_levels_all},
    }
    return res


async def get_booking_documents(
    request: Request,
    db: Session,
):

    query = db.query(models.BookingDocuments)

    booking_documents_all = query.all()
    booking_documents_all = (
        [new_data.to_dict() for new_data in booking_documents_all]
        if booking_documents_all
        else booking_documents_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_documents_all": booking_documents_all},
    }
    return res


async def get_booking_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BookingDocuments)
    query = query.filter(and_(models.BookingDocuments.id == id))

    booking_documents_one = query.first()

    booking_documents_one = (
        (
            booking_documents_one.to_dict()
            if hasattr(booking_documents_one, "to_dict")
            else vars(booking_documents_one)
        )
        if booking_documents_one
        else booking_documents_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_documents_one": booking_documents_one},
    }
    return res


async def post_booking_documents(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookingDocuments,
):
    booking_id: Union[int, float] = raw_data.booking_id
    file_url: str = raw_data.file_url
    file_name: str = raw_data.file_name
    file_type: str = raw_data.file_type
    uploaded_at_dt: str = convert_to_datetime(raw_data.uploaded_at_dt)

    record_to_be_added = {
        "file_url": file_url,
        "file_name": file_name,
        "file_type": file_type,
        "booking_id": booking_id,
        "uploaded_at_dt": uploaded_at_dt,
    }
    new_booking_documents = models.BookingDocuments(**record_to_be_added)
    db.add(new_booking_documents)
    db.commit()
    db.refresh(new_booking_documents)
    booking_documents_inserted_record = new_booking_documents.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "booking_documents_inserted_record": booking_documents_inserted_record
        },
    }
    return res


async def put_booking_documents_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookingDocumentsId,
):
    id: str = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    file_url: str = raw_data.file_url
    file_name: str = raw_data.file_name
    file_type: str = raw_data.file_type
    uploaded_at_dt: str = convert_to_datetime(raw_data.uploaded_at_dt)

    query = db.query(models.BookingDocuments)
    query = query.filter(and_(models.BookingDocuments.id == id))
    booking_documents_edited_record = query.first()

    if booking_documents_edited_record:
        for key, value in {
            "id": id,
            "file_url": file_url,
            "file_name": file_name,
            "file_type": file_type,
            "booking_id": booking_id,
            "uploaded_at_dt": uploaded_at_dt,
        }.items():
            setattr(booking_documents_edited_record, key, value)

        db.commit()

        db.refresh(booking_documents_edited_record)

        booking_documents_edited_record = (
            booking_documents_edited_record.to_dict()
            if hasattr(booking_documents_edited_record, "to_dict")
            else vars(booking_documents_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_documents_edited_record": booking_documents_edited_record},
    }
    return res


async def delete_booking_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BookingDocuments)
    query = query.filter(and_(models.BookingDocuments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        booking_documents_deleted = record_to_delete.to_dict()
    else:
        booking_documents_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_documents_deleted": booking_documents_deleted},
    }
    return res


async def get_job_recommendations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.JobRecommendations)
    query = query.filter(and_(models.JobRecommendations.id == id))

    job_recommendations_one = query.first()

    job_recommendations_one = (
        (
            job_recommendations_one.to_dict()
            if hasattr(job_recommendations_one, "to_dict")
            else vars(job_recommendations_one)
        )
        if job_recommendations_one
        else job_recommendations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"job_recommendations_one": job_recommendations_one},
    }
    return res


async def get_expert_ratings(
    request: Request,
    db: Session,
):

    query = db.query(models.ExpertRatings)

    expert_ratings_all = query.all()
    expert_ratings_all = (
        [new_data.to_dict() for new_data in expert_ratings_all]
        if expert_ratings_all
        else expert_ratings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_ratings_all": expert_ratings_all},
    }
    return res


async def post_job_recommendations(
    request: Request,
    db: Session,
    raw_data: schemas.PostJobRecommendations,
):
    user_id: Union[int, float] = raw_data.user_id
    session_id: Union[int, float] = raw_data.session_id
    job_title: str = raw_data.job_title
    company_name: str = raw_data.company_name
    job_type: str = raw_data.job_type
    location: str = raw_data.location
    salary_min: float = raw_data.salary_min
    salary_max: float = raw_data.salary_max
    match_score: float = raw_data.match_score
    job_url: str = raw_data.job_url
    description: str = raw_data.description
    recommended_at_dt: str = convert_to_datetime(raw_data.recommended_at_dt)

    record_to_be_added = {
        "job_url": job_url,
        "user_id": user_id,
        "job_type": job_type,
        "location": location,
        "job_title": job_title,
        "salary_max": salary_max,
        "salary_min": salary_min,
        "session_id": session_id,
        "description": description,
        "match_score": match_score,
        "company_name": company_name,
        "recommended_at_dt": recommended_at_dt,
    }
    new_job_recommendations = models.JobRecommendations(**record_to_be_added)
    db.add(new_job_recommendations)
    db.commit()
    db.refresh(new_job_recommendations)
    job_recommendations_inserted_record = new_job_recommendations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "job_recommendations_inserted_record": job_recommendations_inserted_record
        },
    }
    return res


async def get_expert_ratings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExpertRatings)
    query = query.filter(and_(models.ExpertRatings.id == id))

    expert_ratings_one = query.first()

    expert_ratings_one = (
        (
            expert_ratings_one.to_dict()
            if hasattr(expert_ratings_one, "to_dict")
            else vars(expert_ratings_one)
        )
        if expert_ratings_one
        else expert_ratings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_ratings_one": expert_ratings_one},
    }
    return res


async def post_invoices(
    request: Request,
    db: Session,
    raw_data: schemas.PostInvoices,
):
    booking_id: Union[int, float] = raw_data.booking_id
    invoice_number: str = raw_data.invoice_number
    amount: float = raw_data.amount
    tax_amount: float = raw_data.tax_amount
    total_amount: float = raw_data.total_amount
    pdf_url: str = raw_data.pdf_url
    issued_at_dt: str = convert_to_datetime(raw_data.issued_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "amount": amount,
        "pdf_url": pdf_url,
        "booking_id": booking_id,
        "tax_amount": tax_amount,
        "issued_at_dt": issued_at_dt,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "invoice_number": invoice_number,
    }
    new_invoices = models.Invoices(**record_to_be_added)
    db.add(new_invoices)
    db.commit()
    db.refresh(new_invoices)
    invoices_inserted_record = new_invoices.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_inserted_record": invoices_inserted_record},
    }
    return res


async def get_admin_actions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminActions)
    query = query.filter(and_(models.AdminActions.id == id))

    admin_actions_one = query.first()

    admin_actions_one = (
        (
            admin_actions_one.to_dict()
            if hasattr(admin_actions_one, "to_dict")
            else vars(admin_actions_one)
        )
        if admin_actions_one
        else admin_actions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_actions_one": admin_actions_one},
    }
    return res


async def post_admin_actions(
    request: Request,
    db: Session,
    raw_data: schemas.PostAdminActions,
):
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    booking_id: Union[int, float] = raw_data.booking_id
    action_type: str = raw_data.action_type
    details: str = raw_data.details
    performed_at_dt: str = convert_to_datetime(raw_data.performed_at_dt)

    record_to_be_added = {
        "details": details,
        "booking_id": booking_id,
        "action_type": action_type,
        "admin_user_id": admin_user_id,
        "performed_at_dt": performed_at_dt,
    }
    new_admin_actions = models.AdminActions(**record_to_be_added)
    db.add(new_admin_actions)
    db.commit()
    db.refresh(new_admin_actions)
    admin_actions_inserted_record = new_admin_actions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_actions_inserted_record": admin_actions_inserted_record},
    }
    return res


async def put_admin_actions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAdminActionsId,
):
    id: str = raw_data.id
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    booking_id: Union[int, float] = raw_data.booking_id
    action_type: str = raw_data.action_type
    details: str = raw_data.details
    performed_at_dt: str = convert_to_datetime(raw_data.performed_at_dt)

    query = db.query(models.AdminActions)
    query = query.filter(and_(models.AdminActions.id == id))
    admin_actions_edited_record = query.first()

    if admin_actions_edited_record:
        for key, value in {
            "id": id,
            "details": details,
            "booking_id": booking_id,
            "action_type": action_type,
            "admin_user_id": admin_user_id,
            "performed_at_dt": performed_at_dt,
        }.items():
            setattr(admin_actions_edited_record, key, value)

        db.commit()

        db.refresh(admin_actions_edited_record)

        admin_actions_edited_record = (
            admin_actions_edited_record.to_dict()
            if hasattr(admin_actions_edited_record, "to_dict")
            else vars(admin_actions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_actions_edited_record": admin_actions_edited_record},
    }
    return res


async def delete_admin_actions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminActions)
    query = query.filter(and_(models.AdminActions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        admin_actions_deleted = record_to_delete.to_dict()
    else:
        admin_actions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_actions_deleted": admin_actions_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_mock_interview_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MockInterviewSessions)
    query = query.filter(and_(models.MockInterviewSessions.id == id))

    mock_interview_sessions_one = query.first()

    mock_interview_sessions_one = (
        (
            mock_interview_sessions_one.to_dict()
            if hasattr(mock_interview_sessions_one, "to_dict")
            else vars(mock_interview_sessions_one)
        )
        if mock_interview_sessions_one
        else mock_interview_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_interview_sessions_one": mock_interview_sessions_one},
    }
    return res


async def post_mock_interview_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostMockInterviewSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    target_role: str = raw_data.target_role
    questions: str = raw_data.questions
    user_answers: str = raw_data.user_answers
    ai_feedback: str = raw_data.ai_feedback
    score: float = raw_data.score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "score": score,
        "user_id": user_id,
        "questions": questions,
        "ai_feedback": ai_feedback,
        "target_role": target_role,
        "user_answers": user_answers,
        "created_at_dt": created_at_dt,
        "completed_at_dt": completed_at_dt,
    }
    new_mock_interview_sessions = models.MockInterviewSessions(**record_to_be_added)
    db.add(new_mock_interview_sessions)
    db.commit()
    db.refresh(new_mock_interview_sessions)
    mock_interview_sessions_inserted_record = new_mock_interview_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "mock_interview_sessions_inserted_record": mock_interview_sessions_inserted_record
        },
    }
    return res


async def put_mock_interview_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMockInterviewSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    target_role: str = raw_data.target_role
    questions: str = raw_data.questions
    user_answers: str = raw_data.user_answers
    ai_feedback: str = raw_data.ai_feedback
    score: float = raw_data.score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.MockInterviewSessions)
    query = query.filter(and_(models.MockInterviewSessions.id == id))
    mock_interview_sessions_edited_record = query.first()

    if mock_interview_sessions_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "user_id": user_id,
            "questions": questions,
            "ai_feedback": ai_feedback,
            "target_role": target_role,
            "user_answers": user_answers,
            "created_at_dt": created_at_dt,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(mock_interview_sessions_edited_record, key, value)

        db.commit()

        db.refresh(mock_interview_sessions_edited_record)

        mock_interview_sessions_edited_record = (
            mock_interview_sessions_edited_record.to_dict()
            if hasattr(mock_interview_sessions_edited_record, "to_dict")
            else vars(mock_interview_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "mock_interview_sessions_edited_record": mock_interview_sessions_edited_record
        },
    }
    return res


async def delete_mock_interview_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MockInterviewSessions)
    query = query.filter(and_(models.MockInterviewSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        mock_interview_sessions_deleted = record_to_delete.to_dict()
    else:
        mock_interview_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_interview_sessions_deleted": mock_interview_sessions_deleted},
    }
    return res


async def put_job_recommendations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutJobRecommendationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    session_id: Union[int, float] = raw_data.session_id
    job_title: str = raw_data.job_title
    company_name: str = raw_data.company_name
    job_type: str = raw_data.job_type
    location: str = raw_data.location
    salary_min: float = raw_data.salary_min
    salary_max: float = raw_data.salary_max
    match_score: float = raw_data.match_score
    job_url: str = raw_data.job_url
    description: str = raw_data.description
    recommended_at_dt: str = convert_to_datetime(raw_data.recommended_at_dt)

    query = db.query(models.JobRecommendations)
    query = query.filter(and_(models.JobRecommendations.id == id))
    job_recommendations_edited_record = query.first()

    if job_recommendations_edited_record:
        for key, value in {
            "id": id,
            "job_url": job_url,
            "user_id": user_id,
            "job_type": job_type,
            "location": location,
            "job_title": job_title,
            "salary_max": salary_max,
            "salary_min": salary_min,
            "session_id": session_id,
            "description": description,
            "match_score": match_score,
            "company_name": company_name,
            "recommended_at_dt": recommended_at_dt,
        }.items():
            setattr(job_recommendations_edited_record, key, value)

        db.commit()

        db.refresh(job_recommendations_edited_record)

        job_recommendations_edited_record = (
            job_recommendations_edited_record.to_dict()
            if hasattr(job_recommendations_edited_record, "to_dict")
            else vars(job_recommendations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "job_recommendations_edited_record": job_recommendations_edited_record
        },
    }
    return res


async def delete_job_recommendations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.JobRecommendations)
    query = query.filter(and_(models.JobRecommendations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        job_recommendations_deleted = record_to_delete.to_dict()
    else:
        job_recommendations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"job_recommendations_deleted": job_recommendations_deleted},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    city: str = raw_data.city
    address: str = raw_data.address
    profile_photo_url: str = raw_data.profile_photo_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "city": city,
        "name": name,
        "phone": phone,
        "address": address,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "profile_photo_url": profile_photo_url,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def get_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    chat_messages_one = query.first()

    chat_messages_one = (
        (
            chat_messages_one.to_dict()
            if hasattr(chat_messages_one, "to_dict")
            else vars(chat_messages_one)
        )
        if chat_messages_one
        else chat_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_one": chat_messages_one},
    }
    return res


async def post_chat_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostChatMessages,
):
    booking_id: Union[int, float] = raw_data.booking_id
    sender_user_id: Union[int, float] = raw_data.sender_user_id
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "message": message,
        "booking_id": booking_id,
        "sent_at_dt": sent_at_dt,
        "sender_user_id": sender_user_id,
    }
    new_chat_messages = models.ChatMessages(**record_to_be_added)
    db.add(new_chat_messages)
    db.commit()
    db.refresh(new_chat_messages)
    chat_messages_inserted_record = new_chat_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_inserted_record": chat_messages_inserted_record},
    }
    return res


async def put_chat_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChatMessagesId,
):
    id: str = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    sender_user_id: Union[int, float] = raw_data.sender_user_id
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))
    chat_messages_edited_record = query.first()

    if chat_messages_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "message": message,
            "booking_id": booking_id,
            "sent_at_dt": sent_at_dt,
            "sender_user_id": sender_user_id,
        }.items():
            setattr(chat_messages_edited_record, key, value)

        db.commit()

        db.refresh(chat_messages_edited_record)

        chat_messages_edited_record = (
            chat_messages_edited_record.to_dict()
            if hasattr(chat_messages_edited_record, "to_dict")
            else vars(chat_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_edited_record": chat_messages_edited_record},
    }
    return res


async def delete_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chat_messages_deleted = record_to_delete.to_dict()
    else:
        chat_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_deleted": chat_messages_deleted},
    }
    return res


async def get_saved_services(
    request: Request,
    db: Session,
):

    query = db.query(models.SavedServices)

    saved_services_all = query.all()
    saved_services_all = (
        [new_data.to_dict() for new_data in saved_services_all]
        if saved_services_all
        else saved_services_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_services_all": saved_services_all},
    }
    return res


async def post_notification_templates(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationTemplates,
):
    channel: str = raw_data.channel
    event_type: str = raw_data.event_type
    subject: str = raw_data.subject
    body_template: str = raw_data.body_template
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "channel": channel,
        "subject": subject,
        "is_active": is_active,
        "event_type": event_type,
        "body_template": body_template,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_notification_templates = models.NotificationTemplates(**record_to_be_added)
    db.add(new_notification_templates)
    db.commit()
    db.refresh(new_notification_templates)
    notification_templates_inserted_record = new_notification_templates.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_templates_inserted_record": notification_templates_inserted_record
        },
    }
    return res


async def put_notification_templates_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationTemplatesId,
):
    id: str = raw_data.id
    channel: str = raw_data.channel
    event_type: str = raw_data.event_type
    subject: str = raw_data.subject
    body_template: str = raw_data.body_template
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.NotificationTemplates)
    query = query.filter(and_(models.NotificationTemplates.id == id))
    notification_templates_edited_record = query.first()

    if notification_templates_edited_record:
        for key, value in {
            "id": id,
            "channel": channel,
            "subject": subject,
            "is_active": is_active,
            "event_type": event_type,
            "body_template": body_template,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(notification_templates_edited_record, key, value)

        db.commit()

        db.refresh(notification_templates_edited_record)

        notification_templates_edited_record = (
            notification_templates_edited_record.to_dict()
            if hasattr(notification_templates_edited_record, "to_dict")
            else vars(notification_templates_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_templates_edited_record": notification_templates_edited_record
        },
    }
    return res


async def delete_notification_templates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationTemplates)
    query = query.filter(and_(models.NotificationTemplates.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_templates_deleted = record_to_delete.to_dict()
    else:
        notification_templates_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_templates_deleted": notification_templates_deleted},
    }
    return res


async def post_expert_ratings(
    request: Request,
    db: Session,
    raw_data: schemas.PostExpertRatings,
):
    booking_id: Union[int, float] = raw_data.booking_id
    user_id: Union[int, float] = raw_data.user_id
    expert_id: Union[int, float] = raw_data.expert_id
    rating: Union[int, float] = raw_data.rating
    review: str = raw_data.review
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rating": rating,
        "review": review,
        "user_id": user_id,
        "expert_id": expert_id,
        "booking_id": booking_id,
        "created_at_dt": created_at_dt,
    }
    new_expert_ratings = models.ExpertRatings(**record_to_be_added)
    db.add(new_expert_ratings)
    db.commit()
    db.refresh(new_expert_ratings)
    expert_ratings_inserted_record = new_expert_ratings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_ratings_inserted_record": expert_ratings_inserted_record},
    }
    return res


async def get_expert_availability(
    request: Request,
    db: Session,
):

    query = db.query(models.ExpertAvailability)

    expert_availability_all = query.all()
    expert_availability_all = (
        [new_data.to_dict() for new_data in expert_availability_all]
        if expert_availability_all
        else expert_availability_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_availability_all": expert_availability_all},
    }
    return res


async def put_expert_ratings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExpertRatingsId,
):
    id: str = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    user_id: Union[int, float] = raw_data.user_id
    expert_id: Union[int, float] = raw_data.expert_id
    rating: Union[int, float] = raw_data.rating
    review: str = raw_data.review
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ExpertRatings)
    query = query.filter(and_(models.ExpertRatings.id == id))
    expert_ratings_edited_record = query.first()

    if expert_ratings_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "review": review,
            "user_id": user_id,
            "expert_id": expert_id,
            "booking_id": booking_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(expert_ratings_edited_record, key, value)

        db.commit()

        db.refresh(expert_ratings_edited_record)

        expert_ratings_edited_record = (
            expert_ratings_edited_record.to_dict()
            if hasattr(expert_ratings_edited_record, "to_dict")
            else vars(expert_ratings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_ratings_edited_record": expert_ratings_edited_record},
    }
    return res


async def delete_expert_ratings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExpertRatings)
    query = query.filter(and_(models.ExpertRatings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        expert_ratings_deleted = record_to_delete.to_dict()
    else:
        expert_ratings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_ratings_deleted": expert_ratings_deleted},
    }
    return res


async def get_expert_availability_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExpertAvailability)
    query = query.filter(and_(models.ExpertAvailability.id == id))

    expert_availability_one = query.first()

    expert_availability_one = (
        (
            expert_availability_one.to_dict()
            if hasattr(expert_availability_one, "to_dict")
            else vars(expert_availability_one)
        )
        if expert_availability_one
        else expert_availability_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_availability_one": expert_availability_one},
    }
    return res


async def put_invoices_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInvoicesId,
):
    id: str = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    invoice_number: str = raw_data.invoice_number
    amount: float = raw_data.amount
    tax_amount: float = raw_data.tax_amount
    total_amount: float = raw_data.total_amount
    pdf_url: str = raw_data.pdf_url
    issued_at_dt: str = convert_to_datetime(raw_data.issued_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Invoices)
    query = query.filter(and_(models.Invoices.id == id))
    invoices_edited_record = query.first()

    if invoices_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "pdf_url": pdf_url,
            "booking_id": booking_id,
            "tax_amount": tax_amount,
            "issued_at_dt": issued_at_dt,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "invoice_number": invoice_number,
        }.items():
            setattr(invoices_edited_record, key, value)

        db.commit()

        db.refresh(invoices_edited_record)

        invoices_edited_record = (
            invoices_edited_record.to_dict()
            if hasattr(invoices_edited_record, "to_dict")
            else vars(invoices_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_edited_record": invoices_edited_record},
    }
    return res


async def delete_invoices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Invoices)
    query = query.filter(and_(models.Invoices.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        invoices_deleted = record_to_delete.to_dict()
    else:
        invoices_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_deleted": invoices_deleted},
    }
    return res


async def post_expert_availability(
    request: Request,
    db: Session,
    raw_data: schemas.PostExpertAvailability,
):
    expert_id: Union[int, float] = raw_data.expert_id
    day_of_week: Union[int, float] = raw_data.day_of_week
    start_time: str = convert_to_datetime(raw_data.start_time)
    end_time: str = convert_to_datetime(raw_data.end_time)
    is_available: Union[int, float] = raw_data.is_available

    record_to_be_added = {
        "end_time": end_time,
        "expert_id": expert_id,
        "start_time": start_time,
        "day_of_week": day_of_week,
        "is_available": is_available,
    }
    new_expert_availability = models.ExpertAvailability(**record_to_be_added)
    db.add(new_expert_availability)
    db.commit()
    db.refresh(new_expert_availability)
    expert_availability_inserted_record = new_expert_availability.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "expert_availability_inserted_record": expert_availability_inserted_record
        },
    }
    return res


async def put_expert_availability_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExpertAvailabilityId,
):
    id: str = raw_data.id
    expert_id: Union[int, float] = raw_data.expert_id
    day_of_week: Union[int, float] = raw_data.day_of_week
    start_time: str = convert_to_datetime(raw_data.start_time)
    end_time: str = convert_to_datetime(raw_data.end_time)
    is_available: Union[int, float] = raw_data.is_available

    query = db.query(models.ExpertAvailability)
    query = query.filter(and_(models.ExpertAvailability.id == id))
    expert_availability_edited_record = query.first()

    if expert_availability_edited_record:
        for key, value in {
            "id": id,
            "end_time": end_time,
            "expert_id": expert_id,
            "start_time": start_time,
            "day_of_week": day_of_week,
            "is_available": is_available,
        }.items():
            setattr(expert_availability_edited_record, key, value)

        db.commit()

        db.refresh(expert_availability_edited_record)

        expert_availability_edited_record = (
            expert_availability_edited_record.to_dict()
            if hasattr(expert_availability_edited_record, "to_dict")
            else vars(expert_availability_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "expert_availability_edited_record": expert_availability_edited_record
        },
    }
    return res


async def delete_expert_availability_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExpertAvailability)
    query = query.filter(and_(models.ExpertAvailability.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        expert_availability_deleted = record_to_delete.to_dict()
    else:
        expert_availability_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_availability_deleted": expert_availability_deleted},
    }
    return res


async def get_payments(
    request: Request,
    db: Session,
):

    query = db.query(models.Payments)

    payments_all = query.all()
    payments_all = (
        [new_data.to_dict() for new_data in payments_all]
        if payments_all
        else payments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_all": payments_all},
    }
    return res


async def get_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    payments_one = query.first()

    payments_one = (
        (
            payments_one.to_dict()
            if hasattr(payments_one, "to_dict")
            else vars(payments_one)
        )
        if payments_one
        else payments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_one": payments_one},
    }
    return res


async def get_notification_providers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationProviders)
    query = query.filter(and_(models.NotificationProviders.id == id))

    notification_providers_one = query.first()

    notification_providers_one = (
        (
            notification_providers_one.to_dict()
            if hasattr(notification_providers_one, "to_dict")
            else vars(notification_providers_one)
        )
        if notification_providers_one
        else notification_providers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_providers_one": notification_providers_one},
    }
    return res


async def get_booking_status_history(
    request: Request,
    db: Session,
):

    query = db.query(models.BookingStatusHistory)

    booking_status_history_all = query.all()
    booking_status_history_all = (
        [new_data.to_dict() for new_data in booking_status_history_all]
        if booking_status_history_all
        else booking_status_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_status_history_all": booking_status_history_all},
    }
    return res


async def get_booking_status_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BookingStatusHistory)
    query = query.filter(and_(models.BookingStatusHistory.id == id))

    booking_status_history_one = query.first()

    booking_status_history_one = (
        (
            booking_status_history_one.to_dict()
            if hasattr(booking_status_history_one, "to_dict")
            else vars(booking_status_history_one)
        )
        if booking_status_history_one
        else booking_status_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_status_history_one": booking_status_history_one},
    }
    return res


async def post_notification_providers(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationProviders,
):
    name: str = raw_data.name
    channel: str = raw_data.channel
    is_enabled: Union[int, float] = raw_data.is_enabled
    config_env_prefix: str = raw_data.config_env_prefix
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "channel": channel,
        "is_enabled": is_enabled,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "config_env_prefix": config_env_prefix,
    }
    new_notification_providers = models.NotificationProviders(**record_to_be_added)
    db.add(new_notification_providers)
    db.commit()
    db.refresh(new_notification_providers)
    notification_providers_inserted_record = new_notification_providers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_providers_inserted_record": notification_providers_inserted_record
        },
    }
    return res


async def post_booking_status_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookingStatusHistory,
):
    booking_id: Union[int, float] = raw_data.booking_id
    previous_status: str = raw_data.previous_status
    new_status: str = raw_data.new_status
    changed_by_user_id: Union[int, float] = raw_data.changed_by_user_id
    notes: str = raw_data.notes
    changed_at_dt: str = convert_to_datetime(raw_data.changed_at_dt)

    record_to_be_added = {
        "notes": notes,
        "booking_id": booking_id,
        "new_status": new_status,
        "changed_at_dt": changed_at_dt,
        "previous_status": previous_status,
        "changed_by_user_id": changed_by_user_id,
    }
    new_booking_status_history = models.BookingStatusHistory(**record_to_be_added)
    db.add(new_booking_status_history)
    db.commit()
    db.refresh(new_booking_status_history)
    booking_status_history_inserted_record = new_booking_status_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "booking_status_history_inserted_record": booking_status_history_inserted_record
        },
    }
    return res


async def post_payments(
    request: Request,
    db: Session,
    raw_data: schemas.PostPayments,
):
    booking_id: Union[int, float] = raw_data.booking_id
    user_id: Union[int, float] = raw_data.user_id
    amount: float = raw_data.amount
    currency: str = raw_data.currency
    payment_method: str = raw_data.payment_method
    gateway_name: str = raw_data.gateway_name
    gateway_transaction_id: str = raw_data.gateway_transaction_id
    status: str = raw_data.status
    paid_at_dt: str = convert_to_datetime(raw_data.paid_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "amount": amount,
        "status": status,
        "user_id": user_id,
        "currency": currency,
        "booking_id": booking_id,
        "paid_at_dt": paid_at_dt,
        "gateway_name": gateway_name,
        "created_at_dt": created_at_dt,
        "payment_method": payment_method,
        "gateway_transaction_id": gateway_transaction_id,
    }
    new_payments = models.Payments(**record_to_be_added)
    db.add(new_payments)
    db.commit()
    db.refresh(new_payments)
    payments_inserted_record = new_payments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_inserted_record": payments_inserted_record},
    }
    return res


async def put_payments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPaymentsId,
):
    id: str = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    user_id: Union[int, float] = raw_data.user_id
    amount: float = raw_data.amount
    currency: str = raw_data.currency
    payment_method: str = raw_data.payment_method
    gateway_name: str = raw_data.gateway_name
    gateway_transaction_id: str = raw_data.gateway_transaction_id
    status: str = raw_data.status
    paid_at_dt: str = convert_to_datetime(raw_data.paid_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))
    payments_edited_record = query.first()

    if payments_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "status": status,
            "user_id": user_id,
            "currency": currency,
            "booking_id": booking_id,
            "paid_at_dt": paid_at_dt,
            "gateway_name": gateway_name,
            "created_at_dt": created_at_dt,
            "payment_method": payment_method,
            "gateway_transaction_id": gateway_transaction_id,
        }.items():
            setattr(payments_edited_record, key, value)

        db.commit()

        db.refresh(payments_edited_record)

        payments_edited_record = (
            payments_edited_record.to_dict()
            if hasattr(payments_edited_record, "to_dict")
            else vars(payments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_edited_record": payments_edited_record},
    }
    return res


async def delete_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        payments_deleted = record_to_delete.to_dict()
    else:
        payments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_deleted": payments_deleted},
    }
    return res


async def put_notification_providers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationProvidersId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    channel: str = raw_data.channel
    is_enabled: Union[int, float] = raw_data.is_enabled
    config_env_prefix: str = raw_data.config_env_prefix
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.NotificationProviders)
    query = query.filter(and_(models.NotificationProviders.id == id))
    notification_providers_edited_record = query.first()

    if notification_providers_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "channel": channel,
            "is_enabled": is_enabled,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "config_env_prefix": config_env_prefix,
        }.items():
            setattr(notification_providers_edited_record, key, value)

        db.commit()

        db.refresh(notification_providers_edited_record)

        notification_providers_edited_record = (
            notification_providers_edited_record.to_dict()
            if hasattr(notification_providers_edited_record, "to_dict")
            else vars(notification_providers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_providers_edited_record": notification_providers_edited_record
        },
    }
    return res


async def delete_notification_providers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationProviders)
    query = query.filter(and_(models.NotificationProviders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_providers_deleted = record_to_delete.to_dict()
    else:
        notification_providers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_providers_deleted": notification_providers_deleted},
    }
    return res


async def get_resume_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.ResumeProfiles)

    resume_profiles_all = query.all()
    resume_profiles_all = (
        [new_data.to_dict() for new_data in resume_profiles_all]
        if resume_profiles_all
        else resume_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"resume_profiles_all": resume_profiles_all},
    }
    return res


async def get_resume_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ResumeProfiles)
    query = query.filter(and_(models.ResumeProfiles.id == id))

    resume_profiles_one = query.first()

    resume_profiles_one = (
        (
            resume_profiles_one.to_dict()
            if hasattr(resume_profiles_one, "to_dict")
            else vars(resume_profiles_one)
        )
        if resume_profiles_one
        else resume_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"resume_profiles_one": resume_profiles_one},
    }
    return res


async def put_booking_status_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookingStatusHistoryId,
):
    id: str = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    previous_status: str = raw_data.previous_status
    new_status: str = raw_data.new_status
    changed_by_user_id: Union[int, float] = raw_data.changed_by_user_id
    notes: str = raw_data.notes
    changed_at_dt: str = convert_to_datetime(raw_data.changed_at_dt)

    query = db.query(models.BookingStatusHistory)
    query = query.filter(and_(models.BookingStatusHistory.id == id))
    booking_status_history_edited_record = query.first()

    if booking_status_history_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "booking_id": booking_id,
            "new_status": new_status,
            "changed_at_dt": changed_at_dt,
            "previous_status": previous_status,
            "changed_by_user_id": changed_by_user_id,
        }.items():
            setattr(booking_status_history_edited_record, key, value)

        db.commit()

        db.refresh(booking_status_history_edited_record)

        booking_status_history_edited_record = (
            booking_status_history_edited_record.to_dict()
            if hasattr(booking_status_history_edited_record, "to_dict")
            else vars(booking_status_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "booking_status_history_edited_record": booking_status_history_edited_record
        },
    }
    return res


async def delete_booking_status_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BookingStatusHistory)
    query = query.filter(and_(models.BookingStatusHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        booking_status_history_deleted = record_to_delete.to_dict()
    else:
        booking_status_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_status_history_deleted": booking_status_history_deleted},
    }
    return res


async def get_job_assistant_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.JobAssistantSessions)

    job_assistant_sessions_all = query.all()
    job_assistant_sessions_all = (
        [new_data.to_dict() for new_data in job_assistant_sessions_all]
        if job_assistant_sessions_all
        else job_assistant_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"job_assistant_sessions_all": job_assistant_sessions_all},
    }
    return res


async def get_job_assistant_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.JobAssistantSessions)
    query = query.filter(and_(models.JobAssistantSessions.id == id))

    job_assistant_sessions_one = query.first()

    job_assistant_sessions_one = (
        (
            job_assistant_sessions_one.to_dict()
            if hasattr(job_assistant_sessions_one, "to_dict")
            else vars(job_assistant_sessions_one)
        )
        if job_assistant_sessions_one
        else job_assistant_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"job_assistant_sessions_one": job_assistant_sessions_one},
    }
    return res


async def post_job_assistant_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostJobAssistantSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    feature_type: str = raw_data.feature_type
    input_payload: str = raw_data.input_payload
    ai_response: str = raw_data.ai_response
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "ai_response": ai_response,
        "feature_type": feature_type,
        "created_at_dt": created_at_dt,
        "input_payload": input_payload,
    }
    new_job_assistant_sessions = models.JobAssistantSessions(**record_to_be_added)
    db.add(new_job_assistant_sessions)
    db.commit()
    db.refresh(new_job_assistant_sessions)
    job_assistant_sessions_inserted_record = new_job_assistant_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "job_assistant_sessions_inserted_record": job_assistant_sessions_inserted_record
        },
    }
    return res


async def put_job_assistant_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutJobAssistantSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    feature_type: str = raw_data.feature_type
    input_payload: str = raw_data.input_payload
    ai_response: str = raw_data.ai_response
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.JobAssistantSessions)
    query = query.filter(and_(models.JobAssistantSessions.id == id))
    job_assistant_sessions_edited_record = query.first()

    if job_assistant_sessions_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "ai_response": ai_response,
            "feature_type": feature_type,
            "created_at_dt": created_at_dt,
            "input_payload": input_payload,
        }.items():
            setattr(job_assistant_sessions_edited_record, key, value)

        db.commit()

        db.refresh(job_assistant_sessions_edited_record)

        job_assistant_sessions_edited_record = (
            job_assistant_sessions_edited_record.to_dict()
            if hasattr(job_assistant_sessions_edited_record, "to_dict")
            else vars(job_assistant_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "job_assistant_sessions_edited_record": job_assistant_sessions_edited_record
        },
    }
    return res


async def post_resume_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostResumeProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    raw_text: str = raw_data.raw_text
    parsed_skills: str = raw_data.parsed_skills
    education: str = raw_data.education
    experience: str = raw_data.experience
    target_roles: str = raw_data.target_roles
    location: str = raw_data.location
    generated_resume_url: str = raw_data.generated_resume_url
    cover_letter_url: str = raw_data.cover_letter_url
    linkedin_profile_url: str = raw_data.linkedin_profile_url
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "location": location,
        "raw_text": raw_text,
        "education": education,
        "experience": experience,
        "target_roles": target_roles,
        "created_at_dt": created_at_dt,
        "parsed_skills": parsed_skills,
        "updated_at_dt": updated_at_dt,
        "cover_letter_url": cover_letter_url,
        "generated_resume_url": generated_resume_url,
        "linkedin_profile_url": linkedin_profile_url,
    }
    new_resume_profiles = models.ResumeProfiles(**record_to_be_added)
    db.add(new_resume_profiles)
    db.commit()
    db.refresh(new_resume_profiles)
    resume_profiles_inserted_record = new_resume_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"resume_profiles_inserted_record": resume_profiles_inserted_record},
    }
    return res


async def get_notification_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationLogs)
    query = query.filter(and_(models.NotificationLogs.id == id))

    notification_logs_one = query.first()

    notification_logs_one = (
        (
            notification_logs_one.to_dict()
            if hasattr(notification_logs_one, "to_dict")
            else vars(notification_logs_one)
        )
        if notification_logs_one
        else notification_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_logs_one": notification_logs_one},
    }
    return res


async def post_notification_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationLogs,
):
    booking_id: Union[int, float] = raw_data.booking_id
    channel: str = raw_data.channel
    recipient: str = raw_data.recipient
    payload: str = raw_data.payload
    status: str = raw_data.status
    provider: str = raw_data.provider
    error_message: str = raw_data.error_message
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "channel": channel,
        "payload": payload,
        "provider": provider,
        "recipient": recipient,
        "booking_id": booking_id,
        "sent_at_dt": sent_at_dt,
        "created_at_dt": created_at_dt,
        "error_message": error_message,
    }
    new_notification_logs = models.NotificationLogs(**record_to_be_added)
    db.add(new_notification_logs)
    db.commit()
    db.refresh(new_notification_logs)
    notification_logs_inserted_record = new_notification_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_logs_inserted_record": notification_logs_inserted_record
        },
    }
    return res


async def put_notification_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationLogsId,
):
    id: str = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    channel: str = raw_data.channel
    recipient: str = raw_data.recipient
    payload: str = raw_data.payload
    status: str = raw_data.status
    provider: str = raw_data.provider
    error_message: str = raw_data.error_message
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.NotificationLogs)
    query = query.filter(and_(models.NotificationLogs.id == id))
    notification_logs_edited_record = query.first()

    if notification_logs_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "channel": channel,
            "payload": payload,
            "provider": provider,
            "recipient": recipient,
            "booking_id": booking_id,
            "sent_at_dt": sent_at_dt,
            "created_at_dt": created_at_dt,
            "error_message": error_message,
        }.items():
            setattr(notification_logs_edited_record, key, value)

        db.commit()

        db.refresh(notification_logs_edited_record)

        notification_logs_edited_record = (
            notification_logs_edited_record.to_dict()
            if hasattr(notification_logs_edited_record, "to_dict")
            else vars(notification_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_logs_edited_record": notification_logs_edited_record},
    }
    return res


async def delete_notification_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationLogs)
    query = query.filter(and_(models.NotificationLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_logs_deleted = record_to_delete.to_dict()
    else:
        notification_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_logs_deleted": notification_logs_deleted},
    }
    return res


async def delete_job_assistant_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.JobAssistantSessions)
    query = query.filter(and_(models.JobAssistantSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        job_assistant_sessions_deleted = record_to_delete.to_dict()
    else:
        job_assistant_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"job_assistant_sessions_deleted": job_assistant_sessions_deleted},
    }
    return res


async def get_service_price_overrides_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServicePriceOverrides)
    query = query.filter(and_(models.ServicePriceOverrides.id == id))

    service_price_overrides_one = query.first()

    service_price_overrides_one = (
        (
            service_price_overrides_one.to_dict()
            if hasattr(service_price_overrides_one, "to_dict")
            else vars(service_price_overrides_one)
        )
        if service_price_overrides_one
        else service_price_overrides_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_price_overrides_one": service_price_overrides_one},
    }
    return res


async def post_service_price_overrides(
    request: Request,
    db: Session,
    raw_data: schemas.PostServicePriceOverrides,
):
    service_id: Union[int, float] = raw_data.service_id
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    previous_price: float = raw_data.previous_price
    new_price: float = raw_data.new_price
    reason: str = raw_data.reason
    overridden_at_dt: str = convert_to_datetime(raw_data.overridden_at_dt)

    record_to_be_added = {
        "reason": reason,
        "new_price": new_price,
        "service_id": service_id,
        "admin_user_id": admin_user_id,
        "previous_price": previous_price,
        "overridden_at_dt": overridden_at_dt,
    }
    new_service_price_overrides = models.ServicePriceOverrides(**record_to_be_added)
    db.add(new_service_price_overrides)
    db.commit()
    db.refresh(new_service_price_overrides)
    service_price_overrides_inserted_record = new_service_price_overrides.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "service_price_overrides_inserted_record": service_price_overrides_inserted_record
        },
    }
    return res


async def put_service_price_overrides_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutServicePriceOverridesId,
):
    id: str = raw_data.id
    service_id: Union[int, float] = raw_data.service_id
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    previous_price: float = raw_data.previous_price
    new_price: float = raw_data.new_price
    reason: str = raw_data.reason
    overridden_at_dt: str = convert_to_datetime(raw_data.overridden_at_dt)

    query = db.query(models.ServicePriceOverrides)
    query = query.filter(and_(models.ServicePriceOverrides.id == id))
    service_price_overrides_edited_record = query.first()

    if service_price_overrides_edited_record:
        for key, value in {
            "id": id,
            "reason": reason,
            "new_price": new_price,
            "service_id": service_id,
            "admin_user_id": admin_user_id,
            "previous_price": previous_price,
            "overridden_at_dt": overridden_at_dt,
        }.items():
            setattr(service_price_overrides_edited_record, key, value)

        db.commit()

        db.refresh(service_price_overrides_edited_record)

        service_price_overrides_edited_record = (
            service_price_overrides_edited_record.to_dict()
            if hasattr(service_price_overrides_edited_record, "to_dict")
            else vars(service_price_overrides_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "service_price_overrides_edited_record": service_price_overrides_edited_record
        },
    }
    return res


async def delete_service_price_overrides_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServicePriceOverrides)
    query = query.filter(and_(models.ServicePriceOverrides.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        service_price_overrides_deleted = record_to_delete.to_dict()
    else:
        service_price_overrides_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_price_overrides_deleted": service_price_overrides_deleted},
    }
    return res


async def put_resume_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutResumeProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    raw_text: str = raw_data.raw_text
    parsed_skills: str = raw_data.parsed_skills
    education: str = raw_data.education
    experience: str = raw_data.experience
    target_roles: str = raw_data.target_roles
    location: str = raw_data.location
    generated_resume_url: str = raw_data.generated_resume_url
    cover_letter_url: str = raw_data.cover_letter_url
    linkedin_profile_url: str = raw_data.linkedin_profile_url
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ResumeProfiles)
    query = query.filter(and_(models.ResumeProfiles.id == id))
    resume_profiles_edited_record = query.first()

    if resume_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "location": location,
            "raw_text": raw_text,
            "education": education,
            "experience": experience,
            "target_roles": target_roles,
            "created_at_dt": created_at_dt,
            "parsed_skills": parsed_skills,
            "updated_at_dt": updated_at_dt,
            "cover_letter_url": cover_letter_url,
            "generated_resume_url": generated_resume_url,
            "linkedin_profile_url": linkedin_profile_url,
        }.items():
            setattr(resume_profiles_edited_record, key, value)

        db.commit()

        db.refresh(resume_profiles_edited_record)

        resume_profiles_edited_record = (
            resume_profiles_edited_record.to_dict()
            if hasattr(resume_profiles_edited_record, "to_dict")
            else vars(resume_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"resume_profiles_edited_record": resume_profiles_edited_record},
    }
    return res


async def get_service_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.ServiceCategories)

    service_categories_all = query.all()
    service_categories_all = (
        [new_data.to_dict() for new_data in service_categories_all]
        if service_categories_all
        else service_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_categories_all": service_categories_all},
    }
    return res


async def delete_resume_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ResumeProfiles)
    query = query.filter(and_(models.ResumeProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        resume_profiles_deleted = record_to_delete.to_dict()
    else:
        resume_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"resume_profiles_deleted": resume_profiles_deleted},
    }
    return res


async def get_service_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceCategories)
    query = query.filter(and_(models.ServiceCategories.id == id))

    service_categories_one = query.first()

    service_categories_one = (
        (
            service_categories_one.to_dict()
            if hasattr(service_categories_one, "to_dict")
            else vars(service_categories_one)
        )
        if service_categories_one
        else service_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_categories_one": service_categories_one},
    }
    return res


async def get_pricing_levels_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PricingLevels)
    query = query.filter(and_(models.PricingLevels.id == id))

    pricing_levels_one = query.first()

    pricing_levels_one = (
        (
            pricing_levels_one.to_dict()
            if hasattr(pricing_levels_one, "to_dict")
            else vars(pricing_levels_one)
        )
        if pricing_levels_one
        else pricing_levels_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pricing_levels_one": pricing_levels_one},
    }
    return res


async def post_pricing_levels(
    request: Request,
    db: Session,
    raw_data: schemas.PostPricingLevels,
):
    level: Union[int, float] = raw_data.level
    label: str = raw_data.label
    price_min: float = raw_data.price_min
    price_max: float = raw_data.price_max
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "label": label,
        "level": level,
        "price_max": price_max,
        "price_min": price_min,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_pricing_levels = models.PricingLevels(**record_to_be_added)
    db.add(new_pricing_levels)
    db.commit()
    db.refresh(new_pricing_levels)
    pricing_levels_inserted_record = new_pricing_levels.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pricing_levels_inserted_record": pricing_levels_inserted_record},
    }
    return res


async def put_pricing_levels_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPricingLevelsId,
):
    id: str = raw_data.id
    level: Union[int, float] = raw_data.level
    label: str = raw_data.label
    price_min: float = raw_data.price_min
    price_max: float = raw_data.price_max
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PricingLevels)
    query = query.filter(and_(models.PricingLevels.id == id))
    pricing_levels_edited_record = query.first()

    if pricing_levels_edited_record:
        for key, value in {
            "id": id,
            "label": label,
            "level": level,
            "price_max": price_max,
            "price_min": price_min,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(pricing_levels_edited_record, key, value)

        db.commit()

        db.refresh(pricing_levels_edited_record)

        pricing_levels_edited_record = (
            pricing_levels_edited_record.to_dict()
            if hasattr(pricing_levels_edited_record, "to_dict")
            else vars(pricing_levels_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pricing_levels_edited_record": pricing_levels_edited_record},
    }
    return res


async def delete_pricing_levels_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PricingLevels)
    query = query.filter(and_(models.PricingLevels.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        pricing_levels_deleted = record_to_delete.to_dict()
    else:
        pricing_levels_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pricing_levels_deleted": pricing_levels_deleted},
    }
    return res


async def put_service_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutServiceCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    slug: str = raw_data.slug
    icon_name: str = raw_data.icon_name
    display_order: Union[int, float] = raw_data.display_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ServiceCategories)
    query = query.filter(and_(models.ServiceCategories.id == id))
    service_categories_edited_record = query.first()

    if service_categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "slug": slug,
            "icon_name": icon_name,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
        }.items():
            setattr(service_categories_edited_record, key, value)

        db.commit()

        db.refresh(service_categories_edited_record)

        service_categories_edited_record = (
            service_categories_edited_record.to_dict()
            if hasattr(service_categories_edited_record, "to_dict")
            else vars(service_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_categories_edited_record": service_categories_edited_record},
    }
    return res


async def delete_service_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceCategories)
    query = query.filter(and_(models.ServiceCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        service_categories_deleted = record_to_delete.to_dict()
    else:
        service_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_categories_deleted": service_categories_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_saved_services_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedServices)
    query = query.filter(and_(models.SavedServices.id == id))

    saved_services_one = query.first()

    saved_services_one = (
        (
            saved_services_one.to_dict()
            if hasattr(saved_services_one, "to_dict")
            else vars(saved_services_one)
        )
        if saved_services_one
        else saved_services_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_services_one": saved_services_one},
    }
    return res


async def post_saved_services(
    request: Request,
    db: Session,
    raw_data: schemas.PostSavedServices,
):
    user_id: Union[int, float] = raw_data.user_id
    service_id: Union[int, float] = raw_data.service_id
    saved_at_dt: str = convert_to_datetime(raw_data.saved_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "service_id": service_id,
        "saved_at_dt": saved_at_dt,
    }
    new_saved_services = models.SavedServices(**record_to_be_added)
    db.add(new_saved_services)
    db.commit()
    db.refresh(new_saved_services)
    saved_services_inserted_record = new_saved_services.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_services_inserted_record": saved_services_inserted_record},
    }
    return res


async def put_saved_services_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSavedServicesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    service_id: Union[int, float] = raw_data.service_id
    saved_at_dt: str = convert_to_datetime(raw_data.saved_at_dt)

    query = db.query(models.SavedServices)
    query = query.filter(and_(models.SavedServices.id == id))
    saved_services_edited_record = query.first()

    if saved_services_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "service_id": service_id,
            "saved_at_dt": saved_at_dt,
        }.items():
            setattr(saved_services_edited_record, key, value)

        db.commit()

        db.refresh(saved_services_edited_record)

        saved_services_edited_record = (
            saved_services_edited_record.to_dict()
            if hasattr(saved_services_edited_record, "to_dict")
            else vars(saved_services_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_services_edited_record": saved_services_edited_record},
    }
    return res


async def delete_saved_services_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedServices)
    query = query.filter(and_(models.SavedServices.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        saved_services_deleted = record_to_delete.to_dict()
    else:
        saved_services_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_services_deleted": saved_services_deleted},
    }
    return res


async def get_services_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Services)
    query = query.filter(and_(models.Services.id == id))

    services_one = query.first()

    services_one = (
        (
            services_one.to_dict()
            if hasattr(services_one, "to_dict")
            else vars(services_one)
        )
        if services_one
        else services_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"services_one": services_one},
    }
    return res


async def post_services(
    request: Request,
    db: Session,
    raw_data: schemas.PostServices,
):
    name: str = raw_data.name
    category_id: Union[int, float] = raw_data.category_id
    description: str = raw_data.description
    base_price: float = raw_data.base_price
    price_unit: str = raw_data.price_unit
    complexity_level: Union[int, float] = raw_data.complexity_level
    price_range_min: float = raw_data.price_range_min
    price_range_max: float = raw_data.price_range_max
    admin_override_price: float = raw_data.admin_override_price
    estimated_duration_minutes: Union[int, float] = raw_data.estimated_duration_minutes
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "is_active": is_active,
        "base_price": base_price,
        "price_unit": price_unit,
        "category_id": category_id,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "price_range_max": price_range_max,
        "price_range_min": price_range_min,
        "complexity_level": complexity_level,
        "admin_override_price": admin_override_price,
        "estimated_duration_minutes": estimated_duration_minutes,
    }
    new_services = models.Services(**record_to_be_added)
    db.add(new_services)
    db.commit()
    db.refresh(new_services)
    services_inserted_record = new_services.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"services_inserted_record": services_inserted_record},
    }
    return res


async def put_services_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutServicesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    category_id: Union[int, float] = raw_data.category_id
    description: str = raw_data.description
    base_price: float = raw_data.base_price
    price_unit: str = raw_data.price_unit
    complexity_level: Union[int, float] = raw_data.complexity_level
    price_range_min: float = raw_data.price_range_min
    price_range_max: float = raw_data.price_range_max
    admin_override_price: float = raw_data.admin_override_price
    estimated_duration_minutes: Union[int, float] = raw_data.estimated_duration_minutes
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Services)
    query = query.filter(and_(models.Services.id == id))
    services_edited_record = query.first()

    if services_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_active": is_active,
            "base_price": base_price,
            "price_unit": price_unit,
            "category_id": category_id,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "price_range_max": price_range_max,
            "price_range_min": price_range_min,
            "complexity_level": complexity_level,
            "admin_override_price": admin_override_price,
            "estimated_duration_minutes": estimated_duration_minutes,
        }.items():
            setattr(services_edited_record, key, value)

        db.commit()

        db.refresh(services_edited_record)

        services_edited_record = (
            services_edited_record.to_dict()
            if hasattr(services_edited_record, "to_dict")
            else vars(services_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"services_edited_record": services_edited_record},
    }
    return res


async def delete_services_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Services)
    query = query.filter(and_(models.Services.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        services_deleted = record_to_delete.to_dict()
    else:
        services_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"services_deleted": services_deleted},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    city: str = raw_data.city
    address: str = raw_data.address
    profile_photo_url: str = raw_data.profile_photo_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "name": name,
            "phone": phone,
            "address": address,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "profile_photo_url": profile_photo_url,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res
