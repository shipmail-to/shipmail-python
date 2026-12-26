from __future__ import annotations

from typing import Literal, TypedDict

from .newsletter import NewsletterBlock
from .newsletter_design import DesignCorners, DesignFont, DesignText, NewsletterDesign


class NewsletterWebsiteDesignChanges(TypedDict, total=False):
    """Any part of a website's design. A missing field keeps its value."""

    # "ink" follows the text color, or a #rrggbb color.
    accent: str
    # "paper", "white", "cream", "gray", or a #rrggbb color.
    background: str
    heading_font: DesignFont
    body_font: DesignFont
    heading_size: Literal["large", "medium", "small"]
    heading_weight: Literal["regular", "semibold", "bold"]
    heading_color: DesignText
    corners: DesignCorners
    width: Literal["narrow", "wide"]
    # The home page: cover cards, a plain list, or whole issues one after another.
    layout: Literal["cards", "list", "posts"]
    color_mode: Literal["auto", "light", "dark"]
    dark_background: str | None
    dark_accent: str | None
    reader_mode_switch: bool
    header_style: Literal["logo-and-title", "logo-only"]
    nav_archive: bool
    nav_about: bool
    nav_rss: bool
    logo_url: str | None
    # Needs an author name, a bio and a photo.
    show_author_card: bool
    show_signup: bool
    # Up to 140 characters. Empty shows the automatic line.
    signup_note: str
    show_signup_note: bool
    about_url: str | None
    # Up to 200 characters. Empty shows the copyright line.
    footer_text: str
    footer_rss: bool
    # False hides the badge only while can_hide_shipmail_badge is True.
    show_shipmail_badge: bool


class NewsletterWebsiteDesign(TypedDict):
    accent: str
    background: str
    heading_font: DesignFont
    body_font: DesignFont
    heading_size: Literal["large", "medium", "small"]
    heading_weight: Literal["regular", "semibold", "bold"]
    heading_color: DesignText
    corners: DesignCorners
    width: Literal["narrow", "wide"]
    layout: Literal["cards", "list", "posts"]
    color_mode: Literal["auto", "light", "dark"]
    dark_background: str | None
    dark_accent: str | None
    reader_mode_switch: bool
    header_style: Literal["logo-and-title", "logo-only"]
    nav_archive: bool
    nav_about: bool
    nav_rss: bool
    logo_url: str | None
    show_author_card: bool
    show_signup: bool
    signup_note: str
    show_signup_note: bool
    about_url: str | None
    footer_text: str
    footer_rss: bool
    show_shipmail_badge: bool


NewsletterWebsiteLinkPlatform = Literal[
    "website", "x", "linkedin", "instagram", "youtube", "bluesky",
    "threads", "tiktok", "github", "mastodon", "substack", "medium",
]
NewsletterWebsiteLanguage = Literal[
    "en", "fr", "es", "de", "it", "pt", "nl", "sv", "da", "nb", "fi", "pl", "cs",
    "ro", "hu", "tr", "el", "ru", "uk", "ar", "he", "hi", "ja", "ko", "zh",
]
NewsletterWebsiteAnalyticsProvider = Literal[
    "google_analytics", "plausible", "fathom", "umami", "simple_analytics", "meta_pixel"
]


class NewsletterWebsiteLink(TypedDict):
    platform: NewsletterWebsiteLinkPlatform
    url: str
    label: str


class NewsletterWebsiteAuthor(TypedDict):
    name: str | None
    photo_url: str | None
    bio: str | None
    links: list[NewsletterWebsiteLink]


class NewsletterWebsiteAnalytics(TypedDict):
    provider: str
    id: str | None


class NewsletterWebsitePendingDomain(TypedDict):
    """A hostname that waits for its TXT record."""

    hostname: str
    txt_name: str
    txt_value: str


class NewsletterWebsiteDomain(TypedDict):
    hostname: str | None
    status: str | None
    error: str | None
    # Point a CNAME record of your hostname here.
    cname_target: str | None
    pending: NewsletterWebsitePendingDomain | None


class NewsletterWebsite(TypedDict):
    object: Literal["newsletter_website"]
    audience_id: str
    # False while nothing is saved. The values are then what a first save starts from.
    saved: bool
    published: bool
    # None while the website is not published.
    url: str | None
    slug: str
    title: str | None
    description: str | None
    author: NewsletterWebsiteAuthor
    language: str | None
    analytics: NewsletterWebsiteAnalytics | None
    pinned_newsletter_id: str | None
    # The design readers see.
    design: NewsletterWebsiteDesign
    # Fields the published newsletter design sets. Change them with update_design.
    design_locked_fields: list[str]
    domain: NewsletterWebsiteDomain
    public_issue_count: int
    can_hide_shipmail_badge: bool


class _NewsletterWebsiteLinkInputRequired(TypedDict):
    platform: NewsletterWebsiteLinkPlatform
    # A profile URL, or the handle on the platform.
    url: str


class NewsletterWebsiteLinkInput(_NewsletterWebsiteLinkInputRequired, total=False):
    # For platform "website" only.
    label: str


class NewsletterWebsiteAuthorInput(TypedDict, total=False):
    name: str | None
    photo_url: str | None
    bio: str | None
    # Replaces every link. One per platform, except "website".
    links: list[NewsletterWebsiteLinkInput]


class _NewsletterWebsiteAnalyticsInputRequired(TypedDict):
    provider: NewsletterWebsiteAnalyticsProvider


class NewsletterWebsiteAnalyticsInput(_NewsletterWebsiteAnalyticsInputRequired, total=False):
    id: str | None


class UpdateNewsletterWebsiteParams(TypedDict, total=False):
    """A missing field keeps its value. None clears it."""

    slug: str
    title: str | None
    description: str | None
    author: NewsletterWebsiteAuthorInput
    # The language the publication is written in.
    language: NewsletterWebsiteLanguage | None
    analytics: NewsletterWebsiteAnalyticsInput | None
    # An issue of this audience that the website shows.
    pinned_newsletter_id: str | None
    design: NewsletterWebsiteDesignChanges


class SetNewsletterWebsiteDomainParams(TypedDict):
    hostname: str


NewsletterImageView = Literal["desktop", "phone", "dark"]


class NewsletterPreviewImage(TypedDict):
    view: NewsletterImageView
    # A tall page comes in parts, numbered from 1, top to bottom.
    part: int
    parts: int
    width: int
    height: int
    mime_type: str
    # Base64.
    data: str


class PreviewNewsletterWebsiteParams(TypedDict, total=False):
    changes: UpdateNewsletterWebsiteParams
    # Also return the home page as pictures.
    views: list[NewsletterImageView]


class NewsletterWebsitePreview(TypedDict):
    object: Literal["newsletter_website_preview"]
    audience_id: str
    # Shows the website with the change for 1 hour, without a sign-in.
    preview_url: str
    expires_at: str
    images: list[NewsletterPreviewImage]
    # True when the page is taller than the pictures show.
    truncated: bool


NewsletterDesignPresetId = Literal["classic", "modern", "editorial", "brutalist", "minimal", "bold"]


class PreviewAudienceDesignParams(TypedDict, total=False):
    # Missing: the saved draft design.
    design: NewsletterDesign
    # Which sample content to show. Defaults to "modern".
    layout: NewsletterDesignPresetId
    views: list[NewsletterImageView]


class NewsletterDesignPreview(TypedDict):
    object: Literal["newsletter_design_preview"]
    audience_id: str
    html: str
    images: list[NewsletterPreviewImage]
    truncated: bool


class PreviewNewsletterImagesParams(TypedDict, total=False):
    # Defaults to ["desktop"].
    views: list[NewsletterImageView]
    design: NewsletterDesign


class NewsletterPreviewImages(TypedDict):
    object: Literal["newsletter_preview_images"]
    images: list[NewsletterPreviewImage]
    truncated: bool


NewsletterStartingPointKind = Literal["designs", "layouts", "templates", "sections"]


class _ListNewsletterStartingPointsRequired(TypedDict):
    kind: NewsletterStartingPointKind


class ListNewsletterStartingPointsParams(_ListNewsletterStartingPointsRequired, total=False):
    # Return only this one, with its blocks or design.
    id: str
    # Keeps this audience's logo and accent color in the designs.
    audience_id: str
    # Gives a layout this illustrated cover.
    cover: Literal["agentic", "saas", "playful", "developer"]
    # The language of the names and the sample text. Defaults to "en".
    language: Literal["en", "fr", "es"]


class NewsletterStartingPoint(TypedDict):
    object: Literal["newsletter_starting_point"]
    kind: NewsletterStartingPointKind
    id: str
    name: str
    description: str | None
    # The type of each block, in order. None for a design.
    block_types: list[str] | None
    # Filled only when one is asked for by id.
    blocks: list[NewsletterBlock] | None
    # Filled only for a design asked for by id.
    design: NewsletterDesign | None


class ListNewsletterStartingPointsResponse(TypedDict):
    data: list[NewsletterStartingPoint]


class NewsletterAuthor(TypedDict):
    object: Literal["newsletter_author"]
    id: str
    audience_id: str
    name: str
    photo_url: str | None
    show_in_email: bool
    show_on_web: bool
    # Replies to an issue by this author go to this mailbox.
    reply_to_mailbox_id: str | None


class _CreateNewsletterAuthorRequired(TypedDict):
    name: str


class UpdateNewsletterAuthorParams(TypedDict, total=False):
    name: str
    photo_url: str | None
    show_in_email: bool
    show_on_web: bool
    reply_to_mailbox_id: str | None


class CreateNewsletterAuthorParams(_CreateNewsletterAuthorRequired, total=False):
    photo_url: str | None
    # Both default to True.
    show_in_email: bool
    show_on_web: bool
    reply_to_mailbox_id: str | None


class ListNewsletterAuthorsResponse(TypedDict):
    data: list[NewsletterAuthor]
