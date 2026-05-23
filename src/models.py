from typing import List, Optional, Literal, Dict, Union

from pydantic import BaseModel, Field, RootModel

class CulturalFlags(BaseModel):

    alcohol_free: bool

    halal: bool

    vegan: bool

class Product(BaseModel):

    sku: str

    name: str

    category: Literal["flowers", "cakes", "chocolates", "hampers", "perfumes", "combos"]

    price_aed: float

    occasion_tags: List[str]

    cultural_flags: CulturalFlags

    available: bool

class ProductCatalogue(RootModel[List[Product]]):

    pass

class LineItem(BaseModel):

    sku: str

    name: str

    price: float

    category: str

class OrderEventData(BaseModel):

    order_id: str

    line_items: List[LineItem]

    occasion_tag: Optional[str] = None

    recipient_name: Optional[str] = None

    recipient_relationship: Optional[str] = None

    total_aed: float

    delivery_area: str

class BrowseEventData(BaseModel):

    page_url: str

    product_sku: str

    category: str

    time_spent_seconds: float

class WhatsAppEventData(BaseModel):

    direction: Literal["inbound", "outbound"]

    template_name: Optional[str] = None

    read: bool

    opted_out: Optional[bool] = None

class ProfileUpdateEventData(BaseModel):

    field: Literal["birthday", "anniversary"]

    value: str

    recipient_name: Optional[str] = None

class CustomerEvent(BaseModel):

    event_id: str

    customer_id: str

    event_type: Literal["order", "browse", "whatsapp_interaction", "profile_update"]

    timestamp: str

    data: Union[OrderEventData, BrowseEventData, WhatsAppEventData, ProfileUpdateEventData]

class SyntheticEvents(RootModel[List[CustomerEvent]]):

    pass

class OccasionDetectionResult(BaseModel):

    customer_id: str

    occasion: str

    predicted_date: str

    confidence: Literal["high", "medium", "low"]

    evidence: List[str]

    recipient_name: Optional[str] = None

    recipient_relationship: Optional[str] = None

    calendar_type: Literal["gregorian", "hijri"]

class OccasionDetectionResults(RootModel[List[OccasionDetectionResult]]):

    pass

class EmailMessage(BaseModel):

    subject: str

    body: str

class WhatsAppMessage(BaseModel):

    template_body: str

    variables: List[str]

    has_opt_out_footer: bool

class PushMessage(BaseModel):

    text: str

    deep_link: str

class CampaignMessage(BaseModel):

    email: Optional[EmailMessage] = None

    whatsapp: Optional[WhatsAppMessage] = None

    push: Optional[PushMessage] = None

class ConsentStatus(BaseModel):

    email: bool

    whatsapp: bool

    push: bool

class FatigueCheck(BaseModel):

    messages_this_week: int

    within_limit: bool

class CampaignScheduleSend(BaseModel):

    send_id: str

    customer_id: str

    channel: Literal["email", "whatsapp", "push"]

    scheduled_send_time: str

    occasion: str

    confidence_score: Literal["high", "medium", "low"]

    message: Optional[CampaignMessage] = None

    reasoning: str

    consent_status: ConsentStatus

    fatigue_check: FatigueCheck

class CampaignSchedule(RootModel[List[CampaignScheduleSend]]):

    pass

class DimensionScore(BaseModel):

    name: str

    self_score: int

    justification: str

    would_improve: str

class EvaluationReport(BaseModel):

    dimensions: List[DimensionScore]

