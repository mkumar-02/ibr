from enum import StrEnum


class AssistanceUnit(StrEnum):
    PERSON = "person"
    FAMILY = "family"
    HOUSEHOLD = "household"


class EnrolmentStatus(StrEnum):
    ACTIVE = "active"
    DECEASED = "deceased"
    GRADUATED = "graduated"
    SUSPENDED = "suspended"
    INACTIVE = "inactive"
    REINSTATED = "reinstated"
    AWAITING_RENEWAL = "awaiting_renewal"


class BenefitType(StrEnum):
    CASH = "cash"
    VOUCHER = "voucher"
    IN_KIND = "in_kind"
    TRAINING = "training"
    WORK = "work"
    INSURANCE = "insurance"
    OTHER = "other"
