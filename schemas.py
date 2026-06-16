from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AdminActions(BaseModel):
    admin_user_id: int
    booking_id: Optional[Union[int, float]]=None
    action_type: str
    details: Optional[str]=None
    performed_at_dt: Optional[Any]=None


class ReadAdminActions(BaseModel):
    admin_user_id: int
    booking_id: Optional[Union[int, float]]=None
    action_type: str
    details: Optional[str]=None
    performed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BookingDocuments(BaseModel):
    booking_id: int
    file_url: str
    file_name: Optional[str]=None
    file_type: Optional[str]=None
    uploaded_at_dt: Optional[Any]=None


class ReadBookingDocuments(BaseModel):
    booking_id: int
    file_url: str
    file_name: Optional[str]=None
    file_type: Optional[str]=None
    uploaded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BookingStatusHistory(BaseModel):
    booking_id: int
    previous_status: Optional[str]=None
    new_status: str
    changed_by_user_id: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    changed_at_dt: Optional[Any]=None


class ReadBookingStatusHistory(BaseModel):
    booking_id: int
    previous_status: Optional[str]=None
    new_status: str
    changed_by_user_id: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    changed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Bookings(BaseModel):
    booking_ref: str
    user_id: int
    service_id: int
    expert_id: Optional[Union[int, float]]=None
    customer_name: str
    customer_phone: str
    service_date: str
    service_time: str
    address: str
    city: Optional[str]=None
    amount: float
    complexity_level: Optional[Union[int, float]]=None
    ai_suggested_level: Optional[Union[int, float]]=None
    payment_status: Optional[str]=None
    status: Optional[str]=None
    rejection_reason: Optional[str]=None
    notes: Optional[str]=None
    invoice_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadBookings(BaseModel):
    booking_ref: str
    user_id: int
    service_id: int
    expert_id: Optional[Union[int, float]]=None
    customer_name: str
    customer_phone: str
    service_date: str
    service_time: str
    address: str
    city: Optional[str]=None
    amount: float
    complexity_level: Optional[Union[int, float]]=None
    ai_suggested_level: Optional[Union[int, float]]=None
    payment_status: Optional[str]=None
    status: Optional[str]=None
    rejection_reason: Optional[str]=None
    notes: Optional[str]=None
    invoice_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ChatMessages(BaseModel):
    booking_id: int
    sender_user_id: int
    message: str
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[Any]=None


class ReadChatMessages(BaseModel):
    booking_id: int
    sender_user_id: int
    message: str
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ExpertAvailability(BaseModel):
    expert_id: int
    day_of_week: int
    start_time: str
    end_time: str
    is_available: Optional[Union[int, float]]=None


class ReadExpertAvailability(BaseModel):
    expert_id: int
    day_of_week: int
    start_time: str
    end_time: str
    is_available: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class ExpertRatings(BaseModel):
    booking_id: int
    user_id: int
    expert_id: int
    rating: int
    review: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadExpertRatings(BaseModel):
    booking_id: int
    user_id: int
    expert_id: int
    rating: int
    review: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ExpertSkills(BaseModel):
    expert_id: int
    category_id: int


class ReadExpertSkills(BaseModel):
    expert_id: int
    category_id: int
    class Config:
        from_attributes = True


class Experts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    phone: str
    email: Optional[str]=None
    city: Optional[str]=None
    address: Optional[str]=None
    rating: Optional[float]=None
    total_jobs_completed: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadExperts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    phone: str
    email: Optional[str]=None
    city: Optional[str]=None
    address: Optional[str]=None
    rating: Optional[float]=None
    total_jobs_completed: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Invoices(BaseModel):
    booking_id: int
    invoice_number: str
    amount: float
    tax_amount: Optional[float]=None
    total_amount: float
    pdf_url: Optional[str]=None
    issued_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadInvoices(BaseModel):
    booking_id: int
    invoice_number: str
    amount: float
    tax_amount: Optional[float]=None
    total_amount: float
    pdf_url: Optional[str]=None
    issued_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class JobAssistantSessions(BaseModel):
    user_id: int
    feature_type: str
    input_payload: Optional[str]=None
    ai_response: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadJobAssistantSessions(BaseModel):
    user_id: int
    feature_type: str
    input_payload: Optional[str]=None
    ai_response: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class JobRecommendations(BaseModel):
    user_id: int
    session_id: Optional[Union[int, float]]=None
    job_title: str
    company_name: Optional[str]=None
    job_type: Optional[str]=None
    location: Optional[str]=None
    salary_min: Optional[float]=None
    salary_max: Optional[float]=None
    match_score: Optional[float]=None
    job_url: Optional[str]=None
    description: Optional[str]=None
    recommended_at_dt: Optional[Any]=None


class ReadJobRecommendations(BaseModel):
    user_id: int
    session_id: Optional[Union[int, float]]=None
    job_title: str
    company_name: Optional[str]=None
    job_type: Optional[str]=None
    location: Optional[str]=None
    salary_min: Optional[float]=None
    salary_max: Optional[float]=None
    match_score: Optional[float]=None
    job_url: Optional[str]=None
    description: Optional[str]=None
    recommended_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MockInterviewSessions(BaseModel):
    user_id: int
    target_role: str
    questions: str
    user_answers: Optional[str]=None
    ai_feedback: Optional[str]=None
    score: Optional[float]=None
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None


class ReadMockInterviewSessions(BaseModel):
    user_id: int
    target_role: str
    questions: str
    user_answers: Optional[str]=None
    ai_feedback: Optional[str]=None
    score: Optional[float]=None
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationLogs(BaseModel):
    booking_id: Optional[Union[int, float]]=None
    channel: str
    recipient: str
    payload: Optional[str]=None
    status: Optional[str]=None
    provider: Optional[str]=None
    error_message: Optional[str]=None
    sent_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadNotificationLogs(BaseModel):
    booking_id: Optional[Union[int, float]]=None
    channel: str
    recipient: str
    payload: Optional[str]=None
    status: Optional[str]=None
    provider: Optional[str]=None
    error_message: Optional[str]=None
    sent_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationProviders(BaseModel):
    name: str
    channel: str
    is_enabled: Optional[Union[int, float]]=None
    config_env_prefix: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadNotificationProviders(BaseModel):
    name: str
    channel: str
    is_enabled: Optional[Union[int, float]]=None
    config_env_prefix: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationTemplates(BaseModel):
    channel: str
    event_type: str
    subject: Optional[str]=None
    body_template: str
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadNotificationTemplates(BaseModel):
    channel: str
    event_type: str
    subject: Optional[str]=None
    body_template: str
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Payments(BaseModel):
    booking_id: int
    user_id: int
    amount: float
    currency: Optional[str]=None
    payment_method: Optional[str]=None
    gateway_name: Optional[str]=None
    gateway_transaction_id: Optional[str]=None
    status: str
    paid_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadPayments(BaseModel):
    booking_id: int
    user_id: int
    amount: float
    currency: Optional[str]=None
    payment_method: Optional[str]=None
    gateway_name: Optional[str]=None
    gateway_transaction_id: Optional[str]=None
    status: str
    paid_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PricingLevels(BaseModel):
    level: int
    label: str
    price_min: Optional[float]=None
    price_max: Optional[float]=None
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadPricingLevels(BaseModel):
    level: int
    label: str
    price_min: Optional[float]=None
    price_max: Optional[float]=None
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: Optional[str]=None
    phone: Optional[str]=None
    city: Optional[str]=None
    address: Optional[str]=None
    profile_photo_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: Optional[str]=None
    phone: Optional[str]=None
    city: Optional[str]=None
    address: Optional[str]=None
    profile_photo_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ResumeProfiles(BaseModel):
    user_id: int
    raw_text: Optional[str]=None
    parsed_skills: Optional[str]=None
    education: Optional[str]=None
    experience: Optional[str]=None
    target_roles: Optional[str]=None
    location: Optional[str]=None
    generated_resume_url: Optional[str]=None
    cover_letter_url: Optional[str]=None
    linkedin_profile_url: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadResumeProfiles(BaseModel):
    user_id: int
    raw_text: Optional[str]=None
    parsed_skills: Optional[str]=None
    education: Optional[str]=None
    experience: Optional[str]=None
    target_roles: Optional[str]=None
    location: Optional[str]=None
    generated_resume_url: Optional[str]=None
    cover_letter_url: Optional[str]=None
    linkedin_profile_url: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SavedServices(BaseModel):
    user_id: int
    service_id: int
    saved_at_dt: Optional[Any]=None


class ReadSavedServices(BaseModel):
    user_id: int
    service_id: int
    saved_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ServiceCategories(BaseModel):
    name: str
    slug: str
    icon_name: Optional[str]=None
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadServiceCategories(BaseModel):
    name: str
    slug: str
    icon_name: Optional[str]=None
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ServicePriceOverrides(BaseModel):
    service_id: int
    admin_user_id: int
    previous_price: Optional[float]=None
    new_price: float
    reason: Optional[str]=None
    overridden_at_dt: Optional[Any]=None


class ReadServicePriceOverrides(BaseModel):
    service_id: int
    admin_user_id: int
    previous_price: Optional[float]=None
    new_price: float
    reason: Optional[str]=None
    overridden_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Services(BaseModel):
    name: str
    category_id: int
    description: Optional[str]=None
    base_price: float
    price_unit: Optional[str]=None
    complexity_level: Optional[Union[int, float]]=None
    price_range_min: Optional[float]=None
    price_range_max: Optional[float]=None
    admin_override_price: Optional[float]=None
    estimated_duration_minutes: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadServices(BaseModel):
    name: str
    category_id: int
    description: Optional[str]=None
    base_price: float
    price_unit: Optional[str]=None
    complexity_level: Optional[Union[int, float]]=None
    price_range_min: Optional[float]=None
    price_range_max: Optional[float]=None
    admin_override_price: Optional[float]=None
    estimated_duration_minutes: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostServiceCategories(BaseModel):
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    icon_name: Optional[str]=None
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostExperts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=20)
    email: Optional[str]=None
    city: Optional[str]=None
    address: Optional[str]=None
    rating: Optional[Any]=None
    total_jobs_completed: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostExpertSkills(BaseModel):
    expert_id: Union[int, float] = Field(...)
    category_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutExpertSkillsId(BaseModel):
    id: str = Field(..., max_length=100)
    expert_id: Union[int, float] = Field(...)
    category_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutExpertsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=20)
    email: Optional[str]=None
    city: Optional[str]=None
    address: Optional[str]=None
    rating: Optional[Any]=None
    total_jobs_completed: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBookings(BaseModel):
    booking_ref: str = Field(..., max_length=20)
    user_id: Union[int, float] = Field(...)
    service_id: Union[int, float] = Field(...)
    expert_id: Optional[Union[int, float]]=None
    customer_name: str = Field(..., max_length=100)
    customer_phone: str = Field(..., max_length=20)
    service_date: str = Field(..., max_length=100)
    service_time: str = Field(..., max_length=10)
    address: str = Field(..., max_length=100)
    city: Optional[str]=None
    amount: Any = Field(...)
    complexity_level: Optional[Union[int, float]]=None
    ai_suggested_level: Optional[Union[int, float]]=None
    payment_status: Optional[str]=None
    status: Optional[str]=None
    rejection_reason: Optional[str]=None
    notes: Optional[str]=None
    invoice_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBookingsId(BaseModel):
    id: str = Field(..., max_length=100)
    booking_ref: str = Field(..., max_length=20)
    user_id: Union[int, float] = Field(...)
    service_id: Union[int, float] = Field(...)
    expert_id: Optional[Union[int, float]]=None
    customer_name: str = Field(..., max_length=100)
    customer_phone: str = Field(..., max_length=20)
    service_date: str = Field(..., max_length=100)
    service_time: str = Field(..., max_length=10)
    address: str = Field(..., max_length=100)
    city: Optional[str]=None
    amount: Any = Field(...)
    complexity_level: Optional[Union[int, float]]=None
    ai_suggested_level: Optional[Union[int, float]]=None
    payment_status: Optional[str]=None
    status: Optional[str]=None
    rejection_reason: Optional[str]=None
    notes: Optional[str]=None
    invoice_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBookingDocuments(BaseModel):
    booking_id: Union[int, float] = Field(...)
    file_url: str = Field(..., max_length=500)
    file_name: Optional[str]=None
    file_type: Optional[str]=None
    uploaded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBookingDocumentsId(BaseModel):
    id: str = Field(..., max_length=100)
    booking_id: Union[int, float] = Field(...)
    file_url: str = Field(..., max_length=500)
    file_name: Optional[str]=None
    file_type: Optional[str]=None
    uploaded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostJobRecommendations(BaseModel):
    user_id: Union[int, float] = Field(...)
    session_id: Optional[Union[int, float]]=None
    job_title: str = Field(..., max_length=255)
    company_name: Optional[str]=None
    job_type: Optional[str]=None
    location: Optional[str]=None
    salary_min: Optional[Any]=None
    salary_max: Optional[Any]=None
    match_score: Optional[Any]=None
    job_url: Optional[str]=None
    description: Optional[str]=None
    recommended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInvoices(BaseModel):
    booking_id: Union[int, float] = Field(...)
    invoice_number: str = Field(..., max_length=50)
    amount: Any = Field(...)
    tax_amount: Optional[Any]=None
    total_amount: Any = Field(...)
    pdf_url: Optional[str]=None
    issued_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAdminActions(BaseModel):
    admin_user_id: Union[int, float] = Field(...)
    booking_id: Optional[Union[int, float]]=None
    action_type: str = Field(..., max_length=100)
    details: Optional[str]=None
    performed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAdminActionsId(BaseModel):
    id: str = Field(..., max_length=100)
    admin_user_id: Union[int, float] = Field(...)
    booking_id: Optional[Union[int, float]]=None
    action_type: str = Field(..., max_length=100)
    details: Optional[str]=None
    performed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMockInterviewSessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    target_role: str = Field(..., max_length=150)
    questions: str = Field(..., max_length=100)
    user_answers: Optional[str]=None
    ai_feedback: Optional[str]=None
    score: Optional[Any]=None
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMockInterviewSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    target_role: str = Field(..., max_length=150)
    questions: str = Field(..., max_length=100)
    user_answers: Optional[str]=None
    ai_feedback: Optional[str]=None
    score: Optional[Any]=None
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutJobRecommendationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    session_id: Optional[Union[int, float]]=None
    job_title: str = Field(..., max_length=255)
    company_name: Optional[str]=None
    job_type: Optional[str]=None
    location: Optional[str]=None
    salary_min: Optional[Any]=None
    salary_max: Optional[Any]=None
    match_score: Optional[Any]=None
    job_url: Optional[str]=None
    description: Optional[str]=None
    recommended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: Optional[str]=None
    phone: Optional[str]=None
    city: Optional[str]=None
    address: Optional[str]=None
    profile_photo_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChatMessages(BaseModel):
    booking_id: Union[int, float] = Field(...)
    sender_user_id: Union[int, float] = Field(...)
    message: str = Field(..., max_length=100)
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChatMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    booking_id: Union[int, float] = Field(...)
    sender_user_id: Union[int, float] = Field(...)
    message: str = Field(..., max_length=100)
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationTemplates(BaseModel):
    channel: str = Field(..., max_length=50)
    event_type: str = Field(..., max_length=100)
    subject: Optional[str]=None
    body_template: str = Field(..., max_length=100)
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationTemplatesId(BaseModel):
    id: str = Field(..., max_length=100)
    channel: str = Field(..., max_length=50)
    event_type: str = Field(..., max_length=100)
    subject: Optional[str]=None
    body_template: str = Field(..., max_length=100)
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostExpertRatings(BaseModel):
    booking_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    expert_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    review: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutExpertRatingsId(BaseModel):
    id: str = Field(..., max_length=100)
    booking_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    expert_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    review: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInvoicesId(BaseModel):
    id: str = Field(..., max_length=100)
    booking_id: Union[int, float] = Field(...)
    invoice_number: str = Field(..., max_length=50)
    amount: Any = Field(...)
    tax_amount: Optional[Any]=None
    total_amount: Any = Field(...)
    pdf_url: Optional[str]=None
    issued_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostExpertAvailability(BaseModel):
    expert_id: Union[int, float] = Field(...)
    day_of_week: Union[int, float] = Field(...)
    start_time: str = Field(..., max_length=10)
    end_time: str = Field(..., max_length=10)
    is_available: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutExpertAvailabilityId(BaseModel):
    id: str = Field(..., max_length=100)
    expert_id: Union[int, float] = Field(...)
    day_of_week: Union[int, float] = Field(...)
    start_time: str = Field(..., max_length=10)
    end_time: str = Field(..., max_length=10)
    is_available: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostNotificationProviders(BaseModel):
    name: str = Field(..., max_length=100)
    channel: str = Field(..., max_length=50)
    is_enabled: Optional[Union[int, float]]=None
    config_env_prefix: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBookingStatusHistory(BaseModel):
    booking_id: Union[int, float] = Field(...)
    previous_status: Optional[str]=None
    new_status: str = Field(..., max_length=30)
    changed_by_user_id: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    changed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPayments(BaseModel):
    booking_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    amount: Any = Field(...)
    currency: Optional[str]=None
    payment_method: Optional[str]=None
    gateway_name: Optional[str]=None
    gateway_transaction_id: Optional[str]=None
    status: str = Field(..., max_length=20)
    paid_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPaymentsId(BaseModel):
    id: str = Field(..., max_length=100)
    booking_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    amount: Any = Field(...)
    currency: Optional[str]=None
    payment_method: Optional[str]=None
    gateway_name: Optional[str]=None
    gateway_transaction_id: Optional[str]=None
    status: str = Field(..., max_length=20)
    paid_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationProvidersId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    channel: str = Field(..., max_length=50)
    is_enabled: Optional[Union[int, float]]=None
    config_env_prefix: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBookingStatusHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    booking_id: Union[int, float] = Field(...)
    previous_status: Optional[str]=None
    new_status: str = Field(..., max_length=30)
    changed_by_user_id: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    changed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostJobAssistantSessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    feature_type: str = Field(..., max_length=100)
    input_payload: Optional[str]=None
    ai_response: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutJobAssistantSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    feature_type: str = Field(..., max_length=100)
    input_payload: Optional[str]=None
    ai_response: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostResumeProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    raw_text: Optional[str]=None
    parsed_skills: Optional[str]=None
    education: Optional[str]=None
    experience: Optional[str]=None
    target_roles: Optional[str]=None
    location: Optional[str]=None
    generated_resume_url: Optional[str]=None
    cover_letter_url: Optional[str]=None
    linkedin_profile_url: Optional[str]=None
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationLogs(BaseModel):
    booking_id: Optional[Union[int, float]]=None
    channel: str = Field(..., max_length=50)
    recipient: str = Field(..., max_length=255)
    payload: Optional[str]=None
    status: Optional[str]=None
    provider: Optional[str]=None
    error_message: Optional[str]=None
    sent_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    booking_id: Optional[Union[int, float]]=None
    channel: str = Field(..., max_length=50)
    recipient: str = Field(..., max_length=255)
    payload: Optional[str]=None
    status: Optional[str]=None
    provider: Optional[str]=None
    error_message: Optional[str]=None
    sent_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostServicePriceOverrides(BaseModel):
    service_id: Union[int, float] = Field(...)
    admin_user_id: Union[int, float] = Field(...)
    previous_price: Optional[Any]=None
    new_price: Any = Field(...)
    reason: Optional[str]=None
    overridden_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutServicePriceOverridesId(BaseModel):
    id: str = Field(..., max_length=100)
    service_id: Union[int, float] = Field(...)
    admin_user_id: Union[int, float] = Field(...)
    previous_price: Optional[Any]=None
    new_price: Any = Field(...)
    reason: Optional[str]=None
    overridden_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutResumeProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    raw_text: Optional[str]=None
    parsed_skills: Optional[str]=None
    education: Optional[str]=None
    experience: Optional[str]=None
    target_roles: Optional[str]=None
    location: Optional[str]=None
    generated_resume_url: Optional[str]=None
    cover_letter_url: Optional[str]=None
    linkedin_profile_url: Optional[str]=None
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPricingLevels(BaseModel):
    level: Union[int, float] = Field(...)
    label: str = Field(..., max_length=50)
    price_min: Optional[Any]=None
    price_max: Optional[Any]=None
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPricingLevelsId(BaseModel):
    id: str = Field(..., max_length=100)
    level: Union[int, float] = Field(...)
    label: str = Field(..., max_length=50)
    price_min: Optional[Any]=None
    price_max: Optional[Any]=None
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutServiceCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    icon_name: Optional[str]=None
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSavedServices(BaseModel):
    user_id: Union[int, float] = Field(...)
    service_id: Union[int, float] = Field(...)
    saved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSavedServicesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    service_id: Union[int, float] = Field(...)
    saved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostServices(BaseModel):
    name: str = Field(..., max_length=150)
    category_id: Union[int, float] = Field(...)
    description: Optional[str]=None
    base_price: Any = Field(...)
    price_unit: Optional[str]=None
    complexity_level: Optional[Union[int, float]]=None
    price_range_min: Optional[Any]=None
    price_range_max: Optional[Any]=None
    admin_override_price: Optional[Any]=None
    estimated_duration_minutes: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutServicesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=150)
    category_id: Union[int, float] = Field(...)
    description: Optional[str]=None
    base_price: Any = Field(...)
    price_unit: Optional[str]=None
    complexity_level: Optional[Union[int, float]]=None
    price_range_min: Optional[Any]=None
    price_range_max: Optional[Any]=None
    admin_override_price: Optional[Any]=None
    estimated_duration_minutes: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: Optional[str]=None
    phone: Optional[str]=None
    city: Optional[str]=None
    address: Optional[str]=None
    profile_photo_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetInvoicesIdQueryParams(BaseModel):
    """Query parameter validation for get_invoices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExpertsIdQueryParams(BaseModel):
    """Query parameter validation for get_experts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExpertSkillsIdQueryParams(BaseModel):
    """Query parameter validation for get_expert_skills_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExpertSkillsIdQueryParams(BaseModel):
    """Query parameter validation for delete_expert_skills_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExpertsIdQueryParams(BaseModel):
    """Query parameter validation for delete_experts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationTemplatesIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_templates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBookingsIdQueryParams(BaseModel):
    """Query parameter validation for get_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBookingDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for get_booking_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookingDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_booking_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetJobRecommendationsIdQueryParams(BaseModel):
    """Query parameter validation for get_job_recommendations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExpertRatingsIdQueryParams(BaseModel):
    """Query parameter validation for get_expert_ratings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAdminActionsIdQueryParams(BaseModel):
    """Query parameter validation for get_admin_actions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAdminActionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_admin_actions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMockInterviewSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_mock_interview_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMockInterviewSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_mock_interview_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteJobRecommendationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_job_recommendations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationTemplatesIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_templates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExpertRatingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_expert_ratings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExpertAvailabilityIdQueryParams(BaseModel):
    """Query parameter validation for get_expert_availability_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInvoicesIdQueryParams(BaseModel):
    """Query parameter validation for delete_invoices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExpertAvailabilityIdQueryParams(BaseModel):
    """Query parameter validation for delete_expert_availability_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPaymentsIdQueryParams(BaseModel):
    """Query parameter validation for get_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationProvidersIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_providers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBookingStatusHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_booking_status_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePaymentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationProvidersIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_providers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetResumeProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_resume_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookingStatusHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_booking_status_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetJobAssistantSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_job_assistant_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteJobAssistantSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_job_assistant_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetServicePriceOverridesIdQueryParams(BaseModel):
    """Query parameter validation for get_service_price_overrides_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteServicePriceOverridesIdQueryParams(BaseModel):
    """Query parameter validation for delete_service_price_overrides_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteResumeProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_resume_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetServiceCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_service_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPricingLevelsIdQueryParams(BaseModel):
    """Query parameter validation for get_pricing_levels_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePricingLevelsIdQueryParams(BaseModel):
    """Query parameter validation for delete_pricing_levels_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteServiceCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_service_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSavedServicesIdQueryParams(BaseModel):
    """Query parameter validation for get_saved_services_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSavedServicesIdQueryParams(BaseModel):
    """Query parameter validation for delete_saved_services_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetServicesIdQueryParams(BaseModel):
    """Query parameter validation for get_services_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteServicesIdQueryParams(BaseModel):
    """Query parameter validation for delete_services_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
