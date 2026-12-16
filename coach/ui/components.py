from collections.abc import Iterator, Sequence
from html import escape
from typing import TypeVar

import streamlit as st
from streamlit.delta_generator import DeltaGenerator


Item = TypeVar("Item")


def card_grid(items: Sequence[Item], columns: int = 3) -> Iterator[tuple[DeltaGenerator, Item]]:
    """Place items in rows of native Streamlit columns."""
    count = min(len(items), columns)
    if count == 1:
        yield st.container(), items[0]
    elif count > 1:
        for start in range(0, len(items), count):
            yield from zip(st.columns(count, gap="small"), items[start:start + count])


def render_badges(*badges: tuple[str, str]) -> None:
    pills = "".join(
        f'<span class="item-pill pill-{escape(tone)}">{escape(label)}</span>'
        for label, tone in badges
    )
    st.html(f'<div class="item-pills">{pills}</div>')


def render_item_card(
    key: str, title: str = "", description: str = "", *,
    badges: tuple[tuple[str, str], ...] = (),
) -> DeltaGenerator:
    card = st.container(key=f"item-card-{key}", border=True)
    with card:
        if badges:
            render_badges(*badges)
        if title:
            st.html(f'<h3 class="item-title">{escape(title)}</h3>')
        if description:
            st.html(f'<p class="item-description">{escape(description)}</p>')
    return card


def render_tip_callout(title: str, message: str) -> None:
    st.html(
        '<aside class="tip-callout">'
        f'<strong>{escape(title)}</strong><p>{escape(message)}</p>'
        '</aside>'
    )


def render_task_card(
    key: str, title: str, action: str, reason: str, level: str, *, minutes: int | None = None,
) -> DeltaGenerator:
    status = (level, "violet")
    # Leave evidence and due dates visible. Condense only the stock status sentence.
    for prefix, badge in (
        ("Bài nền tảng có thể bắt đầu ngay.", ("✦ Nền tảng", "cyan")),
        ("Đã hoàn tất checklist các bài tiên quyết.", ("● Sẵn sàng", "emerald")),
    ):
        if reason.startswith(prefix):
            status = badge
            reason = reason[len(prefix):].strip()
            break
    badges = (status,) if minutes is None else ((f"⏱ {minutes} phút", "number"), status)
    card = render_item_card(key, title, action, badges=badges)
    if reason:
        card.caption(reason)
    return card


def render_page_header(title: str, subtitle: str, badge_text: str, accent_theme: str) -> None:
    with st.container(key="hero-"+accent_theme):
        st.html(f'<span class="hero-badge">✦ {escape(badge_text)}</span>')
        st.title(title)
        st.caption(subtitle)
        st.html('<div class="hero-eq" aria-hidden="true">' + '<i></i>' * 6 + '</div>')


def csv_columns() -> None:
    fields = ("lesson", "skill", "resource", "due")
    st.html('<div class="csv-fields" aria-label="Các cột CSV">' +
            ''.join(f'<code>{field}</code>' for field in fields) + '</div>')
