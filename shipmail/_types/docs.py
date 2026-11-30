from typing import Literal, TypedDict


class DocsSearchResult(TypedDict):
    object: Literal["docs_result"]
    title: str
    heading: str | None
    url: str
    text: str


class DocsSearchResponse(TypedDict):
    object: Literal["list"]
    data: list[DocsSearchResult]
