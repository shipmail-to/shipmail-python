from __future__ import annotations

from typing import Literal, TypedDict

DesignFont = Literal[
    "system", "host-grotesk", "inter", "geist", "instrument-sans", "source-serif",
    "newsreader", "lora", "fraunces", "jetbrains-mono",
]
DesignCorners = Literal["round", "soft", "square"]
DesignAlign = Literal["left", "center", "right"]
DesignText = Literal["text", "muted", "accent"]


class DesignBrand(TypedDict):
    logoUrl: str | None
    logoWidth: int
    name: str


class DesignDarkColor(TypedDict, total=False):
    dark: str | None


class DesignColor(DesignDarkColor):
    light: str


class _DesignSecondColor(TypedDict, total=False):
    # A second brand color. A section, button or number can use it.
    highlight: DesignColor


class DesignColors(_DesignSecondColor):
    accent: DesignColor
    text: DesignColor
    muted: DesignColor
    background: DesignColor
    surface: DesignColor
    border: DesignColor


class DesignTypography(TypedDict):
    headingFont: DesignFont
    bodyFont: DesignFont
    baseSize: Literal[15, 16, 17]
    headingScale: Literal["small", "medium", "large"]
    headingWeight: Literal[400, 600, 700]
    headingCase: Literal["as-written", "uppercase"]
    headingColor: DesignText


class DesignShape(TypedDict):
    corners: DesignCorners
    borderWeight: Literal["hairline", "heavy"]
    contentWidth: Literal[600, 640]
    contentCard: bool
    spacingDensity: Literal["compact", "comfortable", "spacious"]


class DesignComponents(TypedDict):
    buttonStyle: Literal["filled", "outline", "pill"]
    buttonColor: Literal["accent", "text", "highlight"]
    dividerStyle: Literal["solid", "dashed", "dotted"]
    imageCorners: DesignCorners
    linkUnderline: bool


class DesignHeader(TypedDict):
    style: Literal["none", "logo", "logo-and-name", "name-only"]
    align: DesignAlign
    background: Literal["none", "accent"]
    showIssueDate: bool


class DesignFooter(TypedDict):
    align: DesignAlign
    socialLinks: bool
    textColor: DesignText


class NewsletterDesign(TypedDict):
    brand: DesignBrand
    colors: DesignColors
    type: DesignTypography
    shape: DesignShape
    components: DesignComponents
    header: DesignHeader
    footer: DesignFooter
    darkMode: bool


class PublishAudienceDesignBody(TypedDict):
    expected_draft: NewsletterDesign


class NewsletterDesignState(TypedDict):
    object: Literal["newsletter_design"]
    audience_id: str
    draft: NewsletterDesign
    published_version_id: str | None
    published: NewsletterDesign | None
