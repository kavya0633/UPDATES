"""
MODE 1 -- MOCK data generation.

Generates realistic, clearly-synthetic Indian social-media conversation data
so the whole platform (homepage, topic page, charts, confidence engine) can
be demonstrated with zero external API credentials.

Design notes
------------
- Text is composed from topic-specific phrase banks in English, Hindi
  (Devanagari) and Hinglish/code-mixed, NOT generic placeholder text such as
  "this is a test post" -- the brief explicitly asks for realistic content.
- Sentiment is assigned per-topic against a target distribution (e.g. the
  Reservation topic skews negative, matching the SIH mock scenario) and then
  a matching phrase is drawn from that sentiment's bank, so downstream
  sentiment analytics and the phrase content are consistent with each other.
- Volume is generated with a deliberate temporal "burst" so that trend
  scoring (rising / stable / declining) has something real to compute from,
  instead of a flat random distribution.
- Every post gets a content hash so the ingestion pipeline can de-duplicate
  the same way it would against a real, noisy data source.
"""
from __future__ import annotations

import hashlib
import random
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

PLATFORMS = ["x", "reddit", "youtube", "telegram"]

PLATFORM_WEIGHTS = {
    "x": 0.42,
    "reddit": 0.22,
    "youtube": 0.20,
    "telegram": 0.16,
}

LANGUAGES = ["hi", "en", "hi-en"]  # hi-en == Hinglish / code-mixed


@dataclass
class TopicSeed:
    slug: str
    name: str
    category: str
    description: str
    hashtags: list[str]
    sentiment_target: dict[str, float]  # negative/neutral/positive -> proportion
    language_weights: dict[str, float]
    negative_phrases: list[str]
    neutral_phrases: list[str]
    positive_phrases: list[str]
    burst_hour_start: int = 18  # hours ago from "now" when the burst begins
    burst_strength: float = 3.0  # multiplier applied inside the burst window


TOPIC_SEEDS: list[TopicSeed] = [
    TopicSeed(
        slug="reservation-protest",
        name="Reservation Protest",
        category="Protest",
        description="Public reaction to the newly announced reservation policy changes affecting government jobs and higher-education admissions.",
        hashtags=["#ReservationPolicy", "#EqualOpportunity", "#JusticeForStudents", "#SupremeCourt"],
        sentiment_target={"negative": 0.55, "neutral": 0.27, "positive": 0.18},
        language_weights={"hi": 0.40, "en": 0.28, "hi-en": 0.32},
        negative_phrases=[
            "Ye reservation ka naya rule bilkul galat hai, merit ka kya hoga #ReservationPolicy",
            "सरकार को पहले रोजगार के अवसर बढ़ाने चाहिए, सिर्फ आरक्षण से समस्या हल नहीं होगी",
            "Sadko par protest badh raha hai, students ka gussa samajh aata hai #JusticeForStudents",
            "This policy completely ignores merit-based selection and will hurt genuine candidates.",
            "आरक्षण नीति में पारदर्शिता नहीं है, डेटा भी सार्वजनिक नहीं किया गया",
            "Government jobs already limited hain aur upar se ye changes, bahut frustration hai logo me",
            "The implementation timeline gives almost no clarity to students preparing for exams right now.",
            "इतने सालों बाद भी असली मुद्दा शिक्षा और नौकरी की कमी है, आरक्षण सिर्फ लक्षण है बीमारी नहीं",
        ],
        neutral_phrases=[
            "Supreme Court ne is mudde par agli sunwai agle hafte tay ki hai, updates aate rahenge",
            "आज संसद में आरक्षण नीति पर चर्चा हुई, विपक्ष और सत्ता पक्ष दोनों ने अपने विचार रखे",
            "Here's a quick timeline of how the reservation debate has evolved over the past decade.",
            "Ministry released a clarification document; still going through it before forming an opinion.",
            "कई राज्यों में इस नीति का असर अलग-अलग तरीके से देखा जा रहा है",
            "Comparing this policy change with the 2019 amendment for context, thread below.",
        ],
        positive_phrases=[
            "Finally kuch to representation ki taraf kadam uthaya gaya hai, isse socially backward groups ko madad milegi",
            "यह कदम सामाजिक न्याय की दिशा में एक जरूरी प्रयास है #EqualOpportunity",
            "Glad to see the government acknowledging historical inequities in access to education.",
            "Reservation ne mere gaon ke kai bachcho ko college tak pahuchaya hai, ye zaroori hai",
            "This is a step toward genuine equality of opportunity, not just equality on paper.",
        ],
    ),
    TopicSeed(
        slug="student-protest",
        name="Student Protest",
        category="Protest",
        description="Students across multiple university campuses are protesting delayed results and unclear admission timelines.",
        hashtags=["#StudentProtest", "#DelayedResults", "#FixOurFuture"],
        sentiment_target={"negative": 0.48, "neutral": 0.32, "positive": 0.20},
        language_weights={"hi": 0.30, "en": 0.38, "hi-en": 0.32},
        negative_phrases=[
            "Results 3 mahine se pending hai aur koi official statement nahi aaya #FixOurFuture",
            "University administration is completely unresponsive to student emails and calls.",
            "इतनी देरी से career plan बिगड़ रहा है, कोई जवाबदेही नहीं है",
            "Bahut se students dusre exams miss kar rahe hai isi wajah se, ye serious hai",
        ],
        neutral_phrases=[
            "University ne kal press release di hai, delay ka reason technical audit bataya gaya",
            "Sharing the official notice from the registrar's office for anyone following this.",
            "कुछ राज्यों में परिणाम पहले ही जारी हो चुके हैं, बाकी की स्थिति स्पष्ट नहीं",
        ],
        positive_phrases=[
            "Students union ne peaceful protest organize kiya, discipline ke sath apni baat rakhi",
            "Good to see administration finally agreeing to a meeting with student representatives.",
            "आखिरकार डीन ने समय सीमा की घोषणा कर दी है, थोड़ी राहत मिली",
        ],
    ),
    TopicSeed(
        slug="government-jobs",
        name="Government Jobs",
        category="Economy",
        description="Discussion around the pace of government job recruitment and exam scheduling across states.",
        hashtags=["#SarkariNaukri", "#GovtJobs", "#RecruitmentDelay"],
        sentiment_target={"negative": 0.40, "neutral": 0.35, "positive": 0.25},
        language_weights={"hi": 0.45, "en": 0.20, "hi-en": 0.35},
        negative_phrases=[
            "3 saal se vacancy nahi nikli is department me, youth kaha jaye #SarkariNaukri",
            "भर्ती प्रक्रिया इतनी धीमी है कि उम्र सीमा ही पार हो जाती है",
            "Exam date phir se postpone ho gaya, ye third time hai is saal",
        ],
        neutral_phrases=[
            "State PSC ne naya recruitment calendar release kiya hai, link niche hai",
            "इस वर्ष कुल रिक्तियों की संख्या पिछले वर्ष से थोड़ी अधिक है",
            "Here's a breakdown of upcoming government exam dates for the next quarter.",
        ],
        positive_phrases=[
            "Naya vacancy notification aaya hai, 12000+ posts, apply kar do jaldi #GovtJobs",
            "अच्छी खबर है, इस बार interview process online रखा गया है, समय बचेगा",
            "Great to see the recruitment board clearing last year's backlog finally.",
        ],
    ),
    TopicSeed(
        slug="supreme-court-hearing",
        name="Supreme Court Hearing",
        category="Laws",
        description="Live tracking of the Supreme Court hearing on the reservation policy petitions.",
        hashtags=["#SupremeCourt", "#SCHearing", "#ConstitutionBench"],
        sentiment_target={"negative": 0.30, "neutral": 0.50, "positive": 0.20},
        language_weights={"hi": 0.30, "en": 0.45, "hi-en": 0.25},
        negative_phrases=[
            "Hearing phir se agli date pe taal di gayi, kab tak wait karenge #SCHearing",
            "याचिकाकर्ताओं को लग रहा है कि उनकी बात पूरी तरह नहीं सुनी जा रही",
        ],
        neutral_phrases=[
            "Constitution bench ne aaj dono paksho ki dalilein suni, judgment reserved for later",
            "आज की सुनवाई का संक्षिप्त सारांश यहां साझा कर रहा हूं",
            "Live thread: today's arguments before the constitution bench, updated every hour.",
            "बेंच ने सरकार से अतिरिक्त डेटा प्रस्तुत करने को कहा है",
        ],
        positive_phrases=[
            "Glad the court is taking a data-driven approach and asking for empirical evidence.",
            "अच्छा है कि दोनों पक्षों को खुलकर अपनी बात रखने का मौका मिल रहा है",
        ],
    ),
    TopicSeed(
        slug="education-reforms",
        name="Education Reforms",
        category="Education",
        description="Public conversation on proposed changes to the national education curriculum and admissions process.",
        hashtags=["#EducationReform", "#NEP", "#AdmissionSeason"],
        sentiment_target={"negative": 0.32, "neutral": 0.38, "positive": 0.30},
        language_weights={"hi": 0.25, "en": 0.45, "hi-en": 0.30},
        negative_phrases=[
            "Naya syllabus itni jaldi laagu karna practical nahi hai, teachers ko training hi nahi mili",
            "बदलाव तो अच्छे हैं लेकिन ग्रामीण स्कूलों के लिए संसाधन कहां हैं?",
        ],
        neutral_phrases=[
            "Ministry ne draft curriculum public comment ke liye khola hai, deadline next month",
            "यहां नई शिक्षा नीति के मुख्य बिंदुओं का सरल विवरण दिया गया है",
            "A side-by-side comparison of the old and proposed curriculum structures.",
        ],
        positive_phrases=[
            "Finally more focus on practical skills bhi added hai syllabus mein, welcome step",
            "यह सुधार लंबे समय से जरूरी था, उम्मीद है सही तरीके से लागू होगा",
        ],
    ),
    TopicSeed(
        slug="economic-policy",
        name="Economic Policy Update",
        category="Economy",
        description="Reaction to the latest quarterly economic policy announcements affecting employment and inflation.",
        hashtags=["#EconomicPolicy", "#Inflation", "#JobMarket"],
        sentiment_target={"negative": 0.35, "neutral": 0.40, "positive": 0.25},
        language_weights={"hi": 0.30, "en": 0.40, "hi-en": 0.30},
        negative_phrases=[
            "Mehengai kam hone ka naam hi nahi le rahi, salary wahi ki wahi hai",
            "नई नीति में छोटे व्यापारियों के लिए कुछ खास राहत नहीं दिखी",
        ],
        neutral_phrases=[
            "RBI ne quarterly report release ki hai, key numbers thread mein hai",
            "यहां नीति के मुख्य प्रावधानों का सरल सारांश है",
        ],
        positive_phrases=[
            "Job market thoda improve hota dikh raha hai is quarter mein, good sign",
            "राहत की बात है कि खाद्य महंगाई दर में थोड़ी नरमी आई है",
        ],
    ),
    TopicSeed(
        slug="environment-policy",
        name="Environment Policy Debate",
        category="Environment",
        description="Debate around new environmental clearance rules for infrastructure projects.",
        hashtags=["#ClimateAction", "#EnvironmentPolicy", "#Sustainability"],
        sentiment_target={"negative": 0.38, "neutral": 0.34, "positive": 0.28},
        language_weights={"hi": 0.25, "en": 0.45, "hi-en": 0.30},
        negative_phrases=[
            "Environmental clearance process ko aasan karna long term mein nuksaandeh ho sakta hai",
            "स्थानीय समुदायों से सलाह लिए बिना ऐसे बड़े फैसले नहीं लेने चाहिए",
        ],
        neutral_phrases=[
            "Ministry ne naye guidelines draft kiye hain, public comments 30 din ke liye khule hain",
            "यहां नई नीति के तकनीकी विवरण का सरल स्पष्टीकरण दिया गया है",
        ],
        positive_phrases=[
            "Good to see renewable energy projects getting faster clearance under the new rules.",
            "स्वागत योग्य कदम है, सस्टेनेबल प्रोजेक्ट्स को प्राथमिकता मिलनी चाहिए",
        ],
    ),
]


def _content_hash(text: str, platform: str, author: str) -> str:
    return hashlib.sha256(f"{platform}:{author}:{text}".encode("utf-8")).hexdigest()


def _weighted_choice(weights: dict[str, float]) -> str:
    keys = list(weights.keys())
    vals = list(weights.values())
    return random.choices(keys, weights=vals, k=1)[0]


def _sentiment_scores(label: str) -> tuple[float, float, float]:
    """Return (negative, neutral, positive) confidence-style scores consistent with `label`."""
    base = {"negative": 0.0, "neutral": 0.0, "positive": 0.0}
    dominant = random.uniform(0.55, 0.93)
    remainder = 1.0 - dominant
    others = [k for k in base if k != label]
    r1 = random.uniform(0.3, 0.7) * remainder
    r2 = remainder - r1
    base[label] = dominant
    base[others[0]] = r1
    base[others[1]] = r2
    return base["negative"], base["neutral"], base["positive"]


def _timestamp_for_post(now: datetime, seed: TopicSeed, index: int, total: int) -> datetime:
    """Distribute posts over the last 72h with a deliberate burst so trend
    scoring has real growth to detect (see services/analytics.py)."""
    hours_ago_max = 72.0
    # Skew toward recent hours using a power curve, then bias further into the
    # "burst window" for a fraction of posts so growth_rate is realistic.
    if random.random() < 0.55:
        hours_ago = random.uniform(0, seed.burst_hour_start) * random.random() ** 1.8
    else:
        hours_ago = random.uniform(seed.burst_hour_start, hours_ago_max)
    ts = now - timedelta(hours=hours_ago, minutes=random.uniform(0, 59))
    return ts


def _engagement_for(platform: str, sentiment: str) -> tuple[int, int, int, int]:
    base = {"x": 1.0, "reddit": 1.3, "youtube": 1.6, "telegram": 0.6}[platform]
    intensity = 1.4 if sentiment == "negative" else 1.0
    likes = int(random.paretovariate(1.4) * 8 * base * intensity)
    comments = int(likes * random.uniform(0.05, 0.25))
    shares = int(likes * random.uniform(0.03, 0.18))
    views = int(likes * random.uniform(4, 12)) if platform == "youtube" else int(likes * random.uniform(1, 3))
    return min(likes, 50000), min(comments, 8000), min(shares, 6000), min(views, 300000)


def generate_author_pool(size: int = 4000) -> list[dict]:
    """Generate a reusable pool of synthetic authors (so accounts repeat, as real ones do)."""
    first_names_en = ["Aarav", "Vivaan", "Aditya", "Ananya", "Diya", "Ishaan", "Kabir", "Meera",
                       "Rohan", "Saanvi", "Priya", "Karan", "Neha", "Arjun", "Tanvi", "Rahul"]
    handles_style = ["_official", "_speaks", "voice_of", "the_", "", "", ""]
    authors = []
    for _ in range(size):
        fname = random.choice(first_names_en)
        suffix = random.choice(handles_style)
        uname = f"{suffix}{fname.lower()}{random.randint(1, 999)}"
        authors.append({
            "id": str(uuid.uuid4()),
            "platform": random.choices(PLATFORMS, weights=[PLATFORM_WEIGHTS[p] for p in PLATFORMS])[0],
            "platform_user_id": str(uuid.uuid4()),
            "username": uname,
            "display_name": fname,
            "bio": "",
            "location_text": random.choice([
                "Delhi NCR", "Mumbai", "Bengaluru", "Lucknow", "Jaipur", "Pune",
                "Hyderabad", "Chandigarh", "Patna", "Kolkata", "Ahmedabad", "",
            ]),
            "followers_count": int(random.paretovariate(1.2) * 40),
            "following_count": random.randint(10, 2000),
            "verified": random.random() < 0.03,
        })
    return authors


def generate_posts_for_topic(seed: TopicSeed, count: int, now: datetime, author_pool: list[dict]) -> list[dict]:
    posts = []
    for i in range(count):
        sentiment = _weighted_choice(seed.sentiment_target)
        phrase_bank = {
            "negative": seed.negative_phrases,
            "neutral": seed.neutral_phrases,
            "positive": seed.positive_phrases,
        }[sentiment]
        text = random.choice(phrase_bank)
        # occasionally append a second hashtag for variety without duplicating text verbatim
        if random.random() < 0.35:
            text = f"{text} {random.choice(seed.hashtags)}"

        language = _weighted_choice(seed.language_weights)
        author = random.choice(author_pool)
        platform = author["platform"]
        ts = _timestamp_for_post(now, seed, i, count)
        likes, comments, shares, views = _engagement_for(platform, sentiment)
        neg, neu, pos = _sentiment_scores(sentiment)

        post_id = str(uuid.uuid4())
        posts.append({
            "id": post_id,
            "platform": platform,
            "platform_post_id": str(uuid.uuid4()),
            "author_id": author["id"],
            "parent_post_id": None,
            "conversation_id": post_id,
            "text": text,
            "language": language,
            "created_at": ts,
            "collected_at": now,
            "like_count": likes,
            "comment_count": comments,
            "share_count": shares,
            "view_count": views,
            "url": f"https://{platform}.example/post/{post_id[:8]}",
            "location_text": author["location_text"],
            "latitude": None,
            "longitude": None,
            "hashtags": seed.hashtags,
            "mentions": [],
            "urls": [],
            "meta": {"synthetic": True, "generator": "mock-v1"},
            "content_hash": _content_hash(text, platform, author["id"]),
            "topic_slug": seed.slug,
            "sentiment_label": sentiment,
            "sentiment_scores": {"negative": neg, "neutral": neu, "positive": pos},
        })
    return posts


def generate_dataset(total_posts: int = 24000) -> tuple[list[dict], list[dict]]:
    """Generate the full synthetic dataset: (authors, posts).

    `total_posts` is distributed across topics proportional to each topic's
    configured share of the conversation (reservation-protest gets the
    largest share, matching the SIH demo scenario of ~52k conversations at
    full scale; 24k is the default fast-seed size, override via env/CLI).
    """
    now = datetime.now(timezone.utc)
    author_pool = generate_author_pool(size=max(1500, total_posts // 6))

    shares = {
        "reservation-protest": 0.34,
        "student-protest": 0.14,
        "government-jobs": 0.14,
        "supreme-court-hearing": 0.10,
        "education-reforms": 0.10,
        "economic-policy": 0.10,
        "environment-policy": 0.08,
    }

    all_posts: list[dict] = []
    for seed in TOPIC_SEEDS:
        count = max(200, int(total_posts * shares.get(seed.slug, 0.05)))
        all_posts.extend(generate_posts_for_topic(seed, count, now, author_pool))

    random.shuffle(all_posts)
    return author_pool, all_posts
