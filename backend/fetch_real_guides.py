#!/usr/bin/env python3
"""
批量抓取携程真实游记并入库。
替换之前 hand-written 的模拟数据。
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import re
import time
from playwright.sync_api import sync_playwright
from trafilatura import extract
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app import crud, schemas, models
from crawler.search import calculate_authenticity, extract_pitfalls, detect_locations

# ---------------------------------------------------------------------------
# Destination mapping: name -> Ctrip travels page ID
# ---------------------------------------------------------------------------
DESTINATIONS = {
    # 国外
    "泰国": "Thailand100021",
    "曼谷": "Bangkok191",
    "清迈": "ChiangMai209",
    "普吉岛": "Phuket364",
    "苏梅岛": "KohSamui566",
    "芭提雅": "Pattaya357",
    # 国内
    "北京": "Beijing1",
    "大理": "Dali104",
    "长沙": "Changsha148",
    "西安": "Xian7",
    "重庆": "Chongqing158",
    "厦门": "Xiamen21",
    "成都": "Chengdu104",
    "杭州": "Hangzhou14",
    "丽江": "Lijiang32",
    "三亚": "Sanya43",
}

MAX_PAGES_PER_DEST = 1        # 每个目的地抓多少列表页
MAX_ARTICLES_PER_DEST = 5     # 每个目的地最多入库多少篇
MIN_CONTENT_LEN = 600         # 正文最少字符数


def get_list_page_links(city_name: str, dest_id: str, max_pages: int = 2):
    """Return list of article URLs from Ctrip travels list pages."""
    links = []
    seen = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        for pg in range(1, max_pages + 1):
            if pg == 1:
                url = f"https://you.ctrip.com/travels/{dest_id}.html"
            else:
                url = f"https://you.ctrip.com/travels/{dest_id}/t{pg}.html"
            try:
                page.goto(url, wait_until="networkidle", timeout=20000)
                page.wait_for_timeout(4000)
                html = page.content()
                # extract links
                for pat in [
                    r'href=\"(https?://you\.ctrip\.com/travels/[^\"]+\.html)\"',
                    r'href=\"(/travels/[^\"]+\.html)\"',
                ]:
                    for href in re.findall(pat, html):
                        if href.startswith("/"):
                            href = "https://you.ctrip.com" + href
                        if dest_id in href:
                            continue
                        if href not in seen:
                            seen.add(href)
                            links.append({"url": href, "city": city_name})
                print(f"  [{city_name}] page {pg}: {len(seen)} unique links so far")
            except Exception as e:
                print(f"  [{city_name}] page {pg} error: {e}")
        browser.close()
    return links


def fetch_article(url: str):
    """Fetch a single Ctrip travel article. Returns dict or None."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            page.goto(url, wait_until="networkidle", timeout=25000)
            page.wait_for_timeout(4000)
            html = page.content()
            title = page.title()
        except Exception as e:
            browser.close()
            return None
        browser.close()

    text = extract(html, url=url, include_comments=False, include_tables=False)
    if not text or len(text) < MIN_CONTENT_LEN:
        return None

    # Clean title
    title_clean = title.replace("_携程游记", "").replace("【携程攻略】", "").strip()
    lines = text.splitlines()
    if lines and len(lines[0]) < 100:
        # First line often is the article title inside body
        title_clean = lines[0].strip()

    # Try to extract author from meta or HTML
    author = ""
    author_match = re.search(r'<meta[^>]*name=["\']author["\'][^>]*content=["\']([^"\']+)["\']', html, re.I)
    if not author_match:
        author_match = re.search(r'<meta[^>]*content=["\']([^"\']+)["\'][^>]*name=["\']author["\']', html, re.I)
    if author_match:
        author = author_match.group(1).strip()

    return {
        "title": title_clean,
        "content": text,
        "author": author,
        "source_url": url,
        "source_platform": "携程游记",
    }


def ensure_city(db: Session, city_name: str):
    city = crud.get_city_by_name(db, city_name)
    if city:
        return city
    return crud.create_city(db, schemas.CityCreate(
        name=city_name,
        province="",
        description=f"{city_name}热门旅游目的地",
        hot_score=50,
    ))


def ensure_attraction(db: Session, attr_name: str, city_id: int):
    attr = db.query(models.Attraction).filter(
        models.Attraction.name == attr_name,
        models.Attraction.city_id == city_id,
    ).first()
    if attr:
        return attr
    return crud.create_attraction(db, schemas.AttractionCreate(
        name=attr_name,
        city_id=city_id,
        category="",
        avg_rating=0.0,
    ))


def save_guide(db: Session, article: dict, city_name: str):
    city_name_detected, attr_names = detect_locations(article["title"], article["content"])
    if not city_name_detected:
        city_name_detected = city_name

    city = ensure_city(db, city_name_detected)

    attraction_ids = []
    for attr_name in attr_names:
        attr = ensure_attraction(db, attr_name, city.id)
        attraction_ids.append(attr.id)

    score, is_pit = calculate_authenticity(article["content"], article["source_platform"])
    pitfalls = extract_pitfalls(article["content"])
    tags = ",".join([city_name_detected] + attr_names) if attr_names else city_name_detected

    guide_create = schemas.GuideCreate(
        title=article["title"][:190],
        content=article["content"],
        summary=article["content"][:200] + "..." if len(article["content"]) > 200 else article["content"],
        source_platform=article["source_platform"],
        source_url=article["source_url"],
        author=article["author"][:90] if article["author"] else "",
        authenticity_score=score,
        is_pitfall_heavy=is_pit,
        tags=tags,
        attraction_ids=attraction_ids,
        pitfalls=pitfalls,
    )
    return crud.create_guide(db, guide_create)


def main():
    db = SessionLocal()
    total_saved = 0
    try:
        for city_name, dest_id in DESTINATIONS.items():
            print(f"\n{'='*50}")
            print(f"Processing: {city_name} ({dest_id})")
            print(f"{'='*50}")

            links = get_list_page_links(city_name, dest_id, MAX_PAGES_PER_DEST)
            if not links:
                continue

            saved_for_city = 0
            for item in links:
                if saved_for_city >= MAX_ARTICLES_PER_DEST:
                    break
                url = item["url"]
                print(f"  Fetching {url[30:]}...")
                article = fetch_article(url)
                if not article:
                    print(f"    -> skipped (too short or failed)")
                    continue

                # Deduplicate by URL
                existing = db.query(models.Guide).filter(models.Guide.source_url == url).first()
                if existing:
                    print(f"    -> already exists")
                    continue

                guide = save_guide(db, article, city_name)
                saved_for_city += 1
                total_saved += 1
                print(f"    -> SAVED id={guide.id} score={guide.authenticity_score:.1f} len={len(article['content'])}")
                time.sleep(0.8)

            print(f"  Saved {saved_for_city} guides for {city_name}")

        print(f"\n{'='*50}")
        print(f"DONE. Total new guides saved: {total_saved}")
        print(f"{'='*50}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
