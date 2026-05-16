"""
Search & Crawl module: discover travel content via Bing search,
fetch article content, analyze authenticity, and persist to DB.
"""
import time
import random
import re
import sys
import os

# Allow imports from the backend app
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from playwright.sync_api import sync_playwright
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app import crud, schemas, models

# ---------------------------------------------------------------------------
# Search keywords
# ---------------------------------------------------------------------------
SEARCH_QUERIES = [
    # Chinese queries
    "泰国旅游攻略 2025 2026",
    "泰国自由行 避坑 注意事项",
    "曼谷 普吉岛 清迈 攻略",
    "泰国旅游 踩雷 避雷 真实体验",
    "泰国 安全问题 注意事项 最新",
    "泰国 落地签 入境 攻略 2025",
    "泰国 酒店 交通 防骗 指南",
    # English queries
    "Thailand travel guide 2025 2026 tips",
    "Bangkok Phuket Chiang Mai travel blog experience",
    "Thailand travel scams avoid pitfalls",
    "Thailand backpacking guide budget travel",
    "Thailand tourist traps what to avoid",
    "Thailand travel advice first time visitors",
]

# Known location mapping: canonical_city_name -> { aliases, attractions }
LOCATION_DB = {
    "曼谷": {
        "aliases": ["曼谷", "bangkok"],
        "attractions": [
            "大皇宫", "玉佛寺", "卧佛寺", "郑王庙", "考山路", "恰图恰周末市场",
            "湄南河", "iconsiam", "terminal 21", "美功铁道市场", "丹嫩沙多水上市场",
            "grand palace", "wat pho", "wat arun", "khaosan road", "chatuchak",
            "chinatown yaowarat", "chao phraya",
        ],
    },
    "清迈": {
        "aliases": ["清迈", "chiang mai", "chiangmai"],
        "attractions": [
            "古城", "素贴山", "双龙寺", "宁曼路", "周日夜市", "大象保护营",
            "拜县", "清莱白庙", "丛林飞跃", "塔佩门",
            "old city", "doi suthep", "nimman", "sunday walking street",
            "pai", "white temple", "thapae gate",
        ],
    },
    "普吉岛": {
        "aliases": ["普吉岛", "phuket"],
        "attractions": [
            "芭东海滩", "卡塔海滩", "卡伦海滩", "皮皮岛", "斯米兰群岛",
            "幻多奇乐园", "查龙寺", "西蒙人妖秀", "皇帝岛",
            "patong beach", "kata beach", "karon beach", "phi phi islands",
            "similan islands", "big buddha", "promthep cape", "coral island",
        ],
    },
    "芭提雅": {
        "aliases": ["芭提雅", "pattaya"],
        "attractions": [
            "真理寺", "四方水上市场", "东芭乐园", "格兰岛", "步行街",
            "蒂芬妮人妖秀",
            "sanctuary of truth", "floating market", "nong nooch", "coral island pattaya",
            "walking street", "tiffany show",
        ],
    },
    "甲米": {
        "aliases": ["甲米", "krabi"],
        "attractions": [
            "奥南海滩", "莱利海滩", "四岛游", "翡翠池", "虎窟寺",
            "ao nang", "railay beach", "hong islands", "emerald pool", "tiger cave temple",
        ],
    },
}

PITFALL_KEYWORDS = [
    "坑", "踩雷", "避雷", "劝退", "被宰", "不值", "后悔",
    "套路", "强制消费", "阴阳菜单", "假货", "照骗", "排队三小时",
    " scam", " rip-off", " overpriced", " tourist trap",
    " avoid", " never again", " waste of money", " disappointed",
]

MARKETING_KEYWORDS = [
    "超赞安利", "必买", "限时优惠", "私信领取", "超值套餐",
    "错过等一年", "全网最低", "内部价", "免费领",
    " must buy", " limited offer", " dm for discount", " best deal",
    " affiliate", " sponsored", " ad",
]


def _random_delay(a: float = 1.0, b: float = 3.0):
    time.sleep(random.uniform(a, b))


# ===========================================================================
# 1. Search
# ===========================================================================
def search_bing(query: str, max_results: int = 8):
    """Search Bing and return list of result dicts."""
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            viewport={"width": 1280, "height": 800},
        )
        page = context.new_page()
        try:
            page.goto(
                f"https://www.bing.com/search?q={query.replace(' ', '+')}",
                wait_until="domcontentloaded",
                timeout=20000,
            )
            page.wait_for_timeout(2000)

            items = page.query_selector_all("li.b_algo")
            for item in items[:max_results]:
                try:
                    title_el = item.query_selector("h2 a")
                    if not title_el:
                        continue
                    title = title_el.inner_text().strip()
                    href = title_el.get_attribute("href")

                    snippet_el = item.query_selector("p")
                    snippet = snippet_el.inner_text().strip() if snippet_el else ""

                    results.append({
                        "title": title,
                        "url": href,
                        "snippet": snippet,
                        "query": query,
                    })
                except Exception:
                    continue
        except Exception as e:
            print(f"[search] Bing search failed for '{query}': {e}")
        finally:
            browser.close()

    _random_delay(1, 3)
    return results


def discover_content(max_per_query: int = 6):
    """Run all search queries and return combined unique results."""
    all_results = []
    seen_urls = set()

    blocked_domains = [
        "youtube.com", "youtu.be", "facebook.com", "twitter.com",
        "x.com", "instagram.com", "tiktok.com", "amazon.",
        "booking.com", "trip.com", "agoda.com", "expedia.com",
        "google.com/search", "bing.com/search", "baidu.com",
    ]

    for query in SEARCH_QUERIES:
        print(f"[discover] Searching: {query}")
        results = search_bing(query, max_results=max_per_query)
        for r in results:
            url = r["url"]
            if url in seen_urls:
                continue
            if any(x in url for x in blocked_domains):
                continue
            seen_urls.add(url)
            all_results.append(r)

    print(f"[discover] Total unique results: {len(all_results)}")
    return all_results


# ===========================================================================
# 2. Fetch article content
# ===========================================================================
def fetch_article(url: str, timeout: int = 30000):
    """Use Playwright to fetch raw article text from a URL."""
    text = ""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            viewport={"width": 1280, "height": 800},
            locale="zh-CN",
        )
        page = context.new_page()
        try:
            page.goto(url, wait_until="networkidle", timeout=timeout)
            page.wait_for_timeout(3000)

            # Try common article content selectors
            selectors = [
                "article",
                "[class*='article']",
                "[class*='post-content']",
                "[class*='entry-content']",
                "[class*='rich-content']",
                "[class*='rich_text']",
                "[class*='content']",
                "main",
                ".post",
                "#content",
                "[role='main']",
            ]
            for sel in selectors:
                try:
                    el = page.query_selector(sel)
                    if el:
                        txt = el.inner_text().strip()
                        if len(txt) > 200:
                            text = txt
                            break
                except Exception:
                    continue

            # Fallback 1: all paragraphs
            if not text:
                paragraphs = page.query_selector_all("p")
                parts = [p.inner_text().strip() for p in paragraphs if len(p.inner_text().strip()) > 20]
                text = "\n".join(parts)

            # Fallback 2: JS extraction for SPA / lazy-rendered pages
            if not text or len(text) < 200:
                try:
                    js_text = page.evaluate("""
                        () => {
                            const el = document.querySelector('article')
                                || document.querySelector('main')
                                || document.querySelector('[class*="content"]')
                                || document.body;
                            return el ? el.innerText : '';
                        }
                    """)
                    if js_text and len(js_text) > len(text):
                        text = js_text.strip()
                except Exception:
                    pass
        except Exception as e:
            print(f"[fetch] Failed to fetch {url}: {e}")
        finally:
            browser.close()

    # Basic cleaning
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = text.strip()
    _random_delay(1, 2)
    return text


# ===========================================================================
# 3. Content analysis
# ===========================================================================
def extract_pitfalls(content: str):
    """Extract sentences that look like pitfalls / warnings."""
    pitfalls = []
    sentences = re.split(r"(?<=[。！？.!?])\s+", content)
    for sent in sentences:
        sent = sent.strip()
        if not sent:
            continue
        for kw in PITFALL_KEYWORDS:
            if kw.lower() in sent.lower():
                pitfalls.append(sent)
                break
    # Deduplicate while preserving order
    seen = set()
    unique = []
    for p in pitfalls:
        if p not in seen:
            seen.add(p)
            unique.append(p)
    return unique[:8]  # Cap at 8


def calculate_authenticity(content: str, source_platform: str = "") -> tuple[float, int]:
    """Return (authenticity_score, is_pitfall_heavy)."""
    score = 50.0
    is_pitfall = 0
    content_lower = content.lower()

    for kw in PITFALL_KEYWORDS:
        if kw.lower() in content_lower:
            score += 5
            is_pitfall = 1

    for kw in MARKETING_KEYWORDS:
        if kw.lower() in content_lower:
            score -= 20

    if any(x in source_platform for x in ["豆瓣", "本地论坛", "个人博客", "blog", "reddit", "tripadvisor"]):
        score += 10

    if any(x in content for x in ["我去年", "亲身经历", "本人", "刚回来", "真实体验", "i visited", "my experience"]):
        score += 5

    score = max(0.0, min(100.0, score))
    return score, is_pitfall


def detect_locations(title: str, content: str):
    """Detect (city_name, attraction_names) from text based on LOCATION_DB."""
    text = (title + " " + content).lower()
    matched_city = None
    matched_attractions = []

    for city, data in LOCATION_DB.items():
        for alias in data["aliases"]:
            if alias.lower() in text:
                matched_city = city
                for attr in data["attractions"]:
                    if attr.lower() in text:
                        matched_attractions.append(attr)
                break
        if matched_city:
            break

    return matched_city, matched_attractions


# ===========================================================================
# 4. Database helpers (auto-create city / attraction)
# ===========================================================================
def get_or_create_city(db: Session, city_name: str):
    city = crud.get_city_by_name(db, city_name)
    if city:
        return city
    city_create = schemas.CityCreate(
        name=city_name,
        province="",
        description=f"{city_name}旅游目的地",
        hot_score=0,
    )
    return crud.create_city(db, city_create)


def get_or_create_attraction(db: Session, attr_name: str, city_id: int):
    attr = db.query(models.Attraction).filter(
        models.Attraction.name == attr_name,
        models.Attraction.city_id == city_id,
    ).first()
    if attr:
        return attr
    attr_create = schemas.AttractionCreate(
        name=attr_name,
        city_id=city_id,
        category="",
        avg_rating=0.0,
    )
    return crud.create_attraction(db, attr_create)


def save_result_to_db(db: Session, result: dict):
    """Save a single crawled result into the database."""
    title = result.get("title", "")
    url = result.get("url", "")
    content = result.get("content", "")

    if not content or len(content) < 100:
        print(f"[save] Skip {url}: content too short")
        return None

    # Detect locations
    city_name, attr_names = detect_locations(title, content)
    if not city_name:
        # Default fallback so we can still store the guide
        city_name = "未知目的地"

    city = get_or_create_city(db, city_name)

    attraction_ids = []
    for attr_name in attr_names:
        attr = get_or_create_attraction(db, attr_name, city.id)
        attraction_ids.append(attr.id)

    # Analyze
    source_platform = result.get("query", "")
    score, is_pitfall = calculate_authenticity(content, source_platform)
    pitfalls = extract_pitfalls(content)

    # Build tags from city + attractions
    tags = ",".join([city_name] + attr_names) if attr_names else city_name

    guide_create = schemas.GuideCreate(
        title=title,
        content=content,
        summary=content[:200] + "..." if len(content) > 200 else content,
        source_platform="网络搜索",
        source_url=url,
        author="",
        authenticity_score=score,
        is_pitfall_heavy=is_pitfall,
        tags=tags,
        attraction_ids=attraction_ids,
        pitfalls=pitfalls,
    )

    guide = crud.create_guide(db, guide_create)
    print(f"[save] Saved guide id={guide.id} city={city_name} score={score:.1f} pitfalls={len(pitfalls)}")
    return guide


# ===========================================================================
# 5. Main entry
# ===========================================================================
def run_crawler(max_results_per_query: int = 4, max_fetch: int = 20):
    """
    End-to-end crawler:
    1. Discover URLs via Bing
    2. Fetch article content
    3. Analyze & save to DB
    """
    print("=" * 60)
    print("Travel Guide Crawler starting...")
    print("=" * 60)

    discovered = discover_content(max_per_query=max_results_per_query)
    if not discovered:
        print("[crawler] No URLs discovered.")
        return

    # Limit total articles to fetch
    targets = discovered[:max_fetch]
    print(f"[crawler] Will fetch {len(targets)} articles")

    db = SessionLocal()
    saved = 0
    try:
        for idx, item in enumerate(targets, 1):
            print(f"\n[{idx}/{len(targets)}] Fetching: {item['url']}")
            content = fetch_article(item["url"])
            if not content:
                continue

            item["content"] = content
            guide = save_result_to_db(db, item)
            if guide:
                saved += 1
    except Exception as e:
        print(f"[crawler] Error during crawl: {e}")
    finally:
        db.close()

    print(f"\n[crawler] Done. Saved {saved} new guides.")


if __name__ == "__main__":
    run_crawler()
