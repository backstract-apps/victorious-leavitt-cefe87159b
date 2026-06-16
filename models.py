from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AdminActions(Base):
    __tablename__ = "admin_actions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    admin_user_id = Column(Integer)
    booking_id = Column(Integer, nullable=True)
    action_type = Column(String)
    details = Column(String, nullable=True)
    performed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BookingDocuments(Base):
    __tablename__ = "booking_documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer)
    file_url = Column(String)
    file_name = Column(String, nullable=True)
    file_type = Column(String, nullable=True)
    uploaded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BookingStatusHistory(Base):
    __tablename__ = "booking_status_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer)
    previous_status = Column(String, nullable=True)
    new_status = Column(String)
    changed_by_user_id = Column(Integer, nullable=True)
    notes = Column(String, nullable=True)
    changed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Bookings(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_ref = Column(String)
    user_id = Column(Integer)
    service_id = Column(Integer)
    expert_id = Column(Integer, nullable=True)
    customer_name = Column(String)
    customer_phone = Column(String)
    service_date = Column(String)
    service_time = Column(String)
    address = Column(String)
    city = Column(String, nullable=True)
    amount = Column(Float)
    complexity_level = Column(Integer, nullable=True)
    ai_suggested_level = Column(Integer, nullable=True)
    payment_status = Column(String, nullable=True)
    status = Column(String, nullable=True)
    rejection_reason = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    invoice_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ChatMessages(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer)
    sender_user_id = Column(Integer)
    message = Column(String)
    is_read = Column(Integer, nullable=True)
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ExpertAvailability(Base):
    __tablename__ = "expert_availability"

    id = Column(Integer, primary_key=True, autoincrement=True)
    expert_id = Column(Integer)
    day_of_week = Column(Integer)
    start_time = Column(String)
    end_time = Column(String)
    is_available = Column(Integer, nullable=True)


class ExpertRatings(Base):
    __tablename__ = "expert_ratings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer)
    user_id = Column(Integer)
    expert_id = Column(Integer)
    rating = Column(Integer)
    review = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ExpertSkills(Base):
    __tablename__ = "expert_skills"

    id = Column(Integer, primary_key=True, autoincrement=True)
    expert_id = Column(Integer)
    category_id = Column(Integer)


class Experts(Base):
    __tablename__ = "experts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    name = Column(String)
    phone = Column(String)
    email = Column(String, nullable=True)
    city = Column(String, nullable=True)
    address = Column(String, nullable=True)
    rating = Column(Float, nullable=True)
    total_jobs_completed = Column(Integer, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Invoices(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer)
    invoice_number = Column(String)
    amount = Column(Float)
    tax_amount = Column(Float, nullable=True)
    total_amount = Column(Float)
    pdf_url = Column(String, nullable=True)
    issued_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class JobAssistantSessions(Base):
    __tablename__ = "job_assistant_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    feature_type = Column(String)
    input_payload = Column(String, nullable=True)
    ai_response = Column(String, nullable=True)
    status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class JobRecommendations(Base):
    __tablename__ = "job_recommendations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    session_id = Column(Integer, nullable=True)
    job_title = Column(String)
    company_name = Column(String, nullable=True)
    job_type = Column(String, nullable=True)
    location = Column(String, nullable=True)
    salary_min = Column(Float, nullable=True)
    salary_max = Column(Float, nullable=True)
    match_score = Column(Float, nullable=True)
    job_url = Column(String, nullable=True)
    description = Column(String, nullable=True)
    recommended_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MockInterviewSessions(Base):
    __tablename__ = "mock_interview_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    target_role = Column(String)
    questions = Column(String)
    user_answers = Column(String, nullable=True)
    ai_feedback = Column(String, nullable=True)
    score = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NotificationLogs(Base):
    __tablename__ = "notification_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer, nullable=True)
    channel = Column(String)
    recipient = Column(String)
    payload = Column(String, nullable=True)
    status = Column(String, nullable=True)
    provider = Column(String, nullable=True)
    error_message = Column(String, nullable=True)
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NotificationProviders(Base):
    __tablename__ = "notification_providers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    channel = Column(String)
    is_enabled = Column(Integer, nullable=True)
    config_env_prefix = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NotificationTemplates(Base):
    __tablename__ = "notification_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    channel = Column(String)
    event_type = Column(String)
    subject = Column(String, nullable=True)
    body_template = Column(String)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Payments(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer)
    user_id = Column(Integer)
    amount = Column(Float)
    currency = Column(String, nullable=True)
    payment_method = Column(String, nullable=True)
    gateway_name = Column(String, nullable=True)
    gateway_transaction_id = Column(String, nullable=True)
    status = Column(String)
    paid_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PricingLevels(Base):
    __tablename__ = "pricing_levels"

    id = Column(Integer, primary_key=True, autoincrement=True)
    level = Column(Integer)
    label = Column(String)
    price_min = Column(Float, nullable=True)
    price_max = Column(Float, nullable=True)
    description = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    city = Column(String, nullable=True)
    address = Column(String, nullable=True)
    profile_photo_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ResumeProfiles(Base):
    __tablename__ = "resume_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    raw_text = Column(String, nullable=True)
    parsed_skills = Column(String, nullable=True)
    education = Column(String, nullable=True)
    experience = Column(String, nullable=True)
    target_roles = Column(String, nullable=True)
    location = Column(String, nullable=True)
    generated_resume_url = Column(String, nullable=True)
    cover_letter_url = Column(String, nullable=True)
    linkedin_profile_url = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SavedServices(Base):
    __tablename__ = "saved_services"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    service_id = Column(Integer)
    saved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ServiceCategories(Base):
    __tablename__ = "service_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    slug = Column(String)
    icon_name = Column(String, nullable=True)
    display_order = Column(Integer, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ServicePriceOverrides(Base):
    __tablename__ = "service_price_overrides"

    id = Column(Integer, primary_key=True, autoincrement=True)
    service_id = Column(Integer)
    admin_user_id = Column(Integer)
    previous_price = Column(Float, nullable=True)
    new_price = Column(Float)
    reason = Column(String, nullable=True)
    overridden_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Services(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    category_id = Column(Integer)
    description = Column(String, nullable=True)
    base_price = Column(Float)
    price_unit = Column(String, nullable=True)
    complexity_level = Column(Integer, nullable=True)
    price_range_min = Column(Float, nullable=True)
    price_range_max = Column(Float, nullable=True)
    admin_override_price = Column(Float, nullable=True)
    estimated_duration_minutes = Column(Integer, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


