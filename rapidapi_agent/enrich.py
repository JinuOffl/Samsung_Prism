"""
Central enrichment router — v2.
Maps each card_type → specific tools → unique live insight.
11 distinct card types × up to 4 APIs each.
"""
import asyncio
from typing import Optional, Dict, Any

# ── Existing tools ─────────────────────────────────────────────────────────
from tools.jsearch_tool    import search_jobs
from tools.news_tool       import get_latest_news
from tools.trends_tool     import get_google_trends
from tools.hackernews_tool import get_hackernews_mentions
from tools.reddit_tool     import get_reddit_posts
from tools.wikipedia_tool  import get_wikipedia_summary

# ── New tools ──────────────────────────────────────────────────────────────
from tools.patent_tool    import get_patents
from tools.linkedin_tool  import get_linkedin_jobs
from tools.github_tool    import get_github_repos
from tools.traffic_tool   import get_web_traffic
from tools.ads_tool       import get_ad_intelligence
from tools.market_tool    import get_market_data


# ─── Card classifier ────────────────────────────────────────────────────────
def classify(card_type: str) -> str:
    ct = card_type.lower()
    if any(x in ct for x in ["hiring", "talent", "👥", "jobs"]):
        return "hiring"
    if any(x in ct for x in ["social", "sentiment", "💬", "reddit", "community"]):
        return "social"
    if any(x in ct for x in ["innovation", "patent", "💡", "research", "r&d"]):
        return "innovation"
    if any(x in ct for x in ["pricing", "price", "cost", "💰"]):
        return "pricing"
    if any(x in ct for x in ["risk", "⚠", "threat", "danger"]):
        return "risk"
    if any(x in ct for x in ["key move", "strategic", "🎯", "move", "war", "counter"]):
        return "strategy"
    if any(x in ct for x in ["market", "impact", "revenue", "share", "business"]):
        return "market"
    if any(x in ct for x in ["churn", "leave", "why customer", "retention"]):
        return "churn"
    if any(x in ct for x in ["feature", "product", "gap", "opportunit"]):
        return "feature"
    if any(x in ct for x in ["review", "voice", "feedback", "customer"]):
        return "review"
    if any(x in ct for x in ["github", "open source", "code", "developer"]):
        return "github"
    if any(x in ct for x in ["traffic", "seo", "web", "visit"]):
        return "traffic"
    if any(x in ct for x in ["ad", "advertis", "campaign", "marketing"]):
        return "ads"
    return "general"


# ─── Main router ─────────────────────────────────────────────────────────────
async def enrich_context(
    card_type: str,
    company: str,
    context_text: str,
    competitor: Optional[str] = None,
) -> Dict[str, Any]:
    target = competitor if competitor else company
    kind = classify(card_type)

    handlers = {
        "hiring":     _hiring,
        "social":     _social,
        "innovation": _innovation,
        "pricing":    _pricing,
        "risk":       _risk,
        "strategy":   _strategy,
        "market":     _market,
        "churn":      _churn,
        "feature":    _feature,
        "review":     _review,
        "github":     _github,
        "traffic":    _traffic,
        "ads":        _ads,
        "general":    _general,
    }

    handler = handlers.get(kind, _general)
    return await handler(company, target, context_text)


# ─── Helpers ─────────────────────────────────────────────────────────────────
def _fmt_cap(n) -> str:
    if n is None: return "N/A"
    try:
        n = float(n)
        if n >= 1e12: return f"${n/1e12:.2f}T"
        if n >= 1e9:  return f"${n/1e9:.2f}B"
        if n >= 1e6:  return f"${n/1e6:.1f}M"
    except Exception:
        return str(n)
    return str(n)


# ─── Card handlers ────────────────────────────────────────────────────────────

async def _hiring(company: str, target: str, context: str) -> Dict[str, Any]:
    """Hiring → LinkedIn Jobs + JSearch + HackerNews Who-is-Hiring."""
    role_kw = "AI Engineer" if "ai" in context.lower() else \
              "Product Manager" if "product" in context.lower() else "Software Engineer"

    li_jobs, js_jobs, hn = await asyncio.gather(
        get_linkedin_jobs(target, role_kw),
        search_jobs(f"{target} {role_kw}"),
        get_hackernews_mentions(f"{target} hiring {role_kw}"),
    )

    live_data = []
    for j in li_jobs[:3]:
        live_data.append(f"• 🔗 LinkedIn: **{j['title']}** @ {j['company']} — {j['location']} ({j.get('posted','')})")
    for j in js_jobs[:2]:
        live_data.append(f"• 💼 JSearch: **{j['title']}** @ {j['company']}, {j['location']} ({j['posted']})")
    for h in hn[:2]:
        live_data.append(f"• 🗣 HN: \"{h['title'][:75]}\" ({h['points']} pts)")

    count = len(li_jobs) + len(js_jobs)
    insight = (
        f"{target} is actively hiring **{role_kw}** across {min(count, 5)}+ open roles on LinkedIn & job boards. "
        f"HN community is {'discussing this talent push — confirming the signal is real.' if hn else 'not yet tracking this.'}"
    )
    return {"live_data": live_data, "insight": insight,
            "apis_used": ["LinkedIn Jobs", "JSearch", "HackerNews"], "target": target}


async def _social(company: str, target: str, context: str) -> Dict[str, Any]:
    """Social / Sentiment → Reddit + Google Trends + DuckDuckGo news."""
    reddit_posts, trends, news = await asyncio.gather(
        get_reddit_posts(f"{target} smartphone review opinion"),
        asyncio.to_thread(get_google_trends, target),
        get_latest_news(f"{target} social media community"),
    )

    live_data = [f"• 📈 Google Trends: {trends['label']} ({trends['direction']})"]
    for p in reddit_posts[:3]:
        live_data.append(f"• r/{p['subreddit']}: \"{p['title'][:70]}\" (↑{p['score']} · 💬{p['comments']})")
    for n in news[:2]:
        live_data.append(f"• 📰 {n['headline'][:85]} ({n['source']})")

    sentiment_label = "positive 🟢" if trends["score"] > 60 else \
                      "declining 🔴" if trends["direction"] == "Falling 🔻" else "neutral 🔵"
    insight = (
        f"Social pulse for {target}: **{sentiment_label}** — "
        f"trends at {trends['score']}/100, "
        f"{'Reddit users are actively talking.' if reddit_posts else 'community discussion is quiet this week.'}"
    )
    return {"live_data": live_data, "insight": insight,
            "apis_used": ["Reddit", "Google Trends", "DuckDuckGo"], "target": target}


async def _innovation(company: str, target: str, context: str) -> Dict[str, Any]:
    """Innovation → USPTO Patents + GitHub open-source + HackerNews."""
    patents, repos, hn = await asyncio.gather(
        get_patents(target),
        get_github_repos(target),
        get_hackernews_mentions(f"{target} AI chip research technology"),
    )

    live_data = []
    for p in patents[:3]:
        live_data.append(f"• 📄 Patent [{p['number']}]: \"{p['title'][:65]}\" ({p['date']})")
    for r in repos[:2]:
        live_data.append(f"• ⭐ GitHub: **{r['name']}** [{r['language']}] — {r['stars']:,} stars, {r['forks']:,} forks")
    for h in hn[:2]:
        live_data.append(f"• 🗣 HN: \"{h['title'][:75]}\" ({h['points']} pts, {h['comments']} comments)")

    insight = (
        f"{target} has filed **{len(patents)}+ recent patents** and maintains **{len(repos)}+ public GitHub repos**. "
        f"{'Tech community is actively monitoring their R&D — signals are strong.' if hn else 'Limited public tech discussion — possible stealth development phase.'}"
    )
    return {"live_data": live_data, "insight": insight,
            "apis_used": ["USPTO PatentsView", "GitHub API", "HackerNews"], "target": target}


async def _pricing(company: str, target: str, context: str) -> Dict[str, Any]:
    """Pricing → Reddit price discussions + News + Trends."""
    reddit_posts, news, trends = await asyncio.gather(
        get_reddit_posts(f"{target} price cut deal discount"),
        get_latest_news(f"{target} pricing strategy"),
        asyncio.to_thread(get_google_trends, f"{target} price"),
    )

    live_data = [f"• 📈 Price Search Trend: {trends['label']} ({trends['direction']})"]
    for n in news[:2]:
        live_data.append(f"• 📰 {n['headline'][:85]} ({n['source']})")
    for p in reddit_posts[:2]:
        live_data.append(f"• r/{p['subreddit']}: \"{p['title'][:65]}\" (↑{p['score']})")

    insight = (
        f"Pricing signals for {target}: search interest {trends['direction'].lower()}. "
        f"{'Community discussions confirm pricing pressure.' if reddit_posts else ''}"
    )
    return {"live_data": live_data, "insight": insight,
            "apis_used": ["Reddit", "DuckDuckGo", "Google Trends"], "target": target}


async def _risk(company: str, target: str, context: str) -> Dict[str, Any]:
    """Risk → News + Reddit controversies + Market data."""
    news, reddit_posts, market = await asyncio.gather(
        get_latest_news(f"{target} risk regulation controversy lawsuit"),
        get_reddit_posts(f"{target} problem issue failure controversy"),
        get_market_data(target),
    )

    live_data = []
    if market.get("available"):
        live_data.append(f"• 📊 Industry: {market.get('industry', 'N/A')} | Sector: {market.get('sector', 'N/A')}")
    for n in news[:3]:
        live_data.append(f"• ⚠️ {n['headline'][:88]} ({n['source']})")
    for p in reddit_posts[:2]:
        live_data.append(f"• r/{p['subreddit']}: \"{p['title'][:65]}\" (💬{p['comments']})")

    insight = (
        f"{'Risk news detected for ' + target + ' — live media coverage confirms active exposure.' if news else 'No major regulatory or controversy news for ' + target + ' this week.'} "
        f"{'Community sentiment shows concern.' if reddit_posts else ''}"
    )
    return {"live_data": live_data, "insight": insight,
            "apis_used": ["DuckDuckGo News", "Reddit", "Market Data"], "target": target}


async def _strategy(company: str, target: str, context: str) -> Dict[str, Any]:
    """Strategy / Key Moves → News + HackerNews + Ads intelligence + Trends."""
    news, hn, ads, trends = await asyncio.gather(
        get_latest_news(f"{target} strategic move partnership acquisition"),
        get_hackernews_mentions(f"{target} strategy expansion"),
        get_ad_intelligence(target),
        asyncio.to_thread(get_google_trends, target),
    )

    live_data = [f"• 📈 Market Interest: {trends['label']} ({trends['direction']})"]
    for n in news[:2]:
        live_data.append(f"• 📰 {n['headline'][:88]} ({n['source']})")
    for a in ads[:2]:
        budget = a.get('estimated_budget') or a.get('title', '')
        live_data.append(f"• 📣 Ad Signal: {budget[:80]}")
    for h in hn[:2]:
        live_data.append(f"• 🗣 HN: \"{h['title'][:72]}\" ({h['points']} pts)")

    insight = (
        f"Strategic activity for {target} is {'elevated' if trends['score'] > 50 else 'moderate'} — "
        f"{'ad campaigns actively running, signalling confident market push.' if ads else ''} "
        f"{'Media and tech communities are tracking these moves.' if news or hn else ''}"
    )
    return {"live_data": live_data, "insight": insight,
            "apis_used": ["DuckDuckGo", "HackerNews", "Ad Intelligence", "Google Trends"], "target": target}


async def _market(company: str, target: str, context: str) -> Dict[str, Any]:
    """Market Impact → Market/Business data + Finance + Web Traffic + News."""
    market, finance, traffic, news = await asyncio.gather(
        get_market_data(target),
        get_finance_data(target),
        get_web_traffic(target),
        get_latest_news(f"{target} market revenue earnings"),
    )

    live_data = []
    if market.get("available"):
        live_data.append(
            f"• 📊 {market.get('name', target)} — Sector: {market.get('sector')} | "
            f"Industry: {market.get('industry')} | Employees: {market.get('employees', 'N/A')}"
        )
        live_data.append(
            f"• 💰 Market Cap: {_fmt_cap(market.get('market_cap'))} | "
            f"Revenue: {_fmt_cap(market.get('revenue_ttm'))} | Margin: {market.get('profit_margin', 'N/A')}"
        )
    if traffic.get("available"):
        live_data.append(
            f"• 🌐 Web: {traffic.get('domain', '')} — Global Rank #{traffic.get('global_rank', 'N/A')} "
            f"({traffic.get('monthly_visits', '')} visits/month)"
        )
    for n in news[:2]:
        live_data.append(f"• 📰 {n['headline'][:85]} ({n['source']})")

    insight = (
        f"Market intelligence for {target}: "
        f"{'Web traffic validates market presence.' if traffic.get('available') else ''}"
    )
    return {"live_data": live_data, "insight": insight,
            "apis_used": ["Market Data", "Web Traffic", "DuckDuckGo"], "target": target}


async def _churn(company: str, target: str, context: str) -> Dict[str, Any]:
    """Churn → Reddit complaints + Reviews + News."""
    reddit_posts, news = await asyncio.gather(
        get_reddit_posts(f"{target} switched left stopped using complaints"),
        get_latest_news(f"{target} customer complaints satisfaction"),
    )

    live_data = []
    for p in reddit_posts[:4]:
        live_data.append(f"• r/{p['subreddit']}: \"{p['title'][:70]}\" (💬{p['comments']} comments, ↑{p['score']})")
    for n in news[:2]:
        live_data.append(f"• 📰 {n['headline'][:85]} ({n['source']})")

    churn_signal = "HIGH 🔴" if len(reddit_posts) >= 3 else "MODERATE 🟡" if reddit_posts else "LOW 🟢"
    insight = (
        f"Live churn signal for {target}: **{churn_signal}**. "
        f"{'Reddit users are actively discussing switching — this is a live opportunity window.' if reddit_posts else 'Community is not vocal about leaving ' + target + ' this week.'}"
    )
    return {"live_data": live_data, "insight": insight,
            "apis_used": ["Reddit", "DuckDuckGo News"], "target": target}


async def _feature(company: str, target: str, context: str) -> Dict[str, Any]:
    """Feature Gaps → Reddit wishlist + GitHub issues + HackerNews."""
    reddit_posts, repos, hn = await asyncio.gather(
        get_reddit_posts(f"{target} feature request wishlist improvement"),
        get_github_repos(target),
        get_hackernews_mentions(f"{target} missing feature product improvement"),
    )

    live_data = []
    for p in reddit_posts[:3]:
        live_data.append(f"• r/{p['subreddit']}: \"{p['title'][:70]}\" (↑{p['score']})")
    for r in repos[:2]:
        live_data.append(f"• ⭐ GitHub: **{r['name']}** [{r.get('language','')}] — {r['stars']:,} stars")
    for h in hn[:2]:
        live_data.append(f"• 🗣 HN: \"{h['title'][:72]}\" ({h['comments']} comments)")

    insight = (
        f"Feature intelligence for {target}: "
        f"{'community actively requesting improvements — direct product opportunity signals.' if reddit_posts else 'No major feature gap discussions found this week.'} "
        f"{'GitHub activity indicates their dev velocity.' if repos else ''}"
    )
    return {"live_data": live_data, "insight": insight,
            "apis_used": ["Reddit", "GitHub API", "HackerNews"], "target": target}


async def _review(company: str, target: str, context: str) -> Dict[str, Any]:
    """Customer Voice → Reddit reviews + DuckDuckGo + Trends."""
    reddit_posts, news, trends = await asyncio.gather(
        get_reddit_posts(f"{target} review opinion experience"),
        get_latest_news(f"{target} user review rating quality"),
        asyncio.to_thread(get_google_trends, f"{target} reviews"),
    )

    live_data = [f"• 📈 Review Search Trend: {trends['label']} ({trends['direction']})"]
    for p in reddit_posts[:3]:
        live_data.append(f"• r/{p['subreddit']}: \"{p['title'][:70]}\" (↑{p['score']} · 💬{p['comments']})")
    for n in news[:2]:
        live_data.append(f"• 📰 {n['headline'][:85]}")

    insight = (
        f"Customer voice data for {target}: review search interest is {trends['direction'].lower()}. "
        f"{'Strong Reddit engagement indicates active user base.' if reddit_posts else 'Low organic review activity this week.'}"
    )
    return {"live_data": live_data, "insight": insight,
            "apis_used": ["Reddit", "DuckDuckGo", "Google Trends"], "target": target}


async def _github(company: str, target: str, context: str) -> Dict[str, Any]:
    """GitHub deep-dive → repos + trends + HackerNews."""
    repos, trends, hn = await asyncio.gather(
        get_github_repos(target),
        asyncio.to_thread(get_google_trends, f"{target} open source"),
        get_hackernews_mentions(f"{target} open source GitHub"),
    )

    live_data = []
    for r in repos[:4]:
        live_data.append(
            f"• ⭐ **{r['name']}** [{r.get('language','')}] — "
            f"{r['stars']:,} stars · {r['forks']:,} forks (updated: {r.get('updated','')})"
        )
    for h in hn[:2]:
        live_data.append(f"• 🗣 HN: \"{h['title'][:72]}\" ({h['points']} pts)")

    total_stars = sum(r.get("stars", 0) for r in repos)
    insight = (
        f"{target}'s open-source footprint: **{len(repos)} public repos** with {total_stars:,}+ total GitHub stars. "
        f"Developer community interest is {trends['direction'].lower()} — "
        f"{'strong engagement signals confident platform adoption.' if total_stars > 1000 else 'emerging presence in the open-source ecosystem.'}"
    )
    return {"live_data": live_data, "insight": insight,
            "apis_used": ["GitHub API", "Google Trends", "HackerNews"], "target": target}


async def _traffic(company: str, target: str, context: str) -> Dict[str, Any]:
    """Web Traffic / SEO → SimilarWeb + OpenPageRank + Trends."""
    traffic, trends, news = await asyncio.gather(
        get_web_traffic(target),
        asyncio.to_thread(get_google_trends, f"{target} website"),
        get_latest_news(f"{target} web traffic digital growth"),
    )

    live_data = []
    if traffic.get("available"):
        live_data.append(
            f"• 🌐 Domain: **{traffic.get('domain','')}** — "
            f"Global Rank: #{traffic.get('global_rank','N/A')} "
            f"({traffic.get('monthly_visits','N/A')} visits)"
        )
        if traffic.get("page_rank"):
            live_data.append(f"• 🔍 Page Rank Score: {traffic.get('page_rank')}/10 ({traffic.get('source','')})")
    live_data.append(f"• 📈 Website Search Trend: {trends['label']} ({trends['direction']})")
    for n in news[:2]:
        live_data.append(f"• 📰 {n['headline'][:85]}")

    insight = (
        f"Web presence for {target}: global rank #{traffic.get('global_rank','N/A')} "
        f"with website search interest {trends['direction'].lower()}. "
        f"{'Traffic data confirms strong digital footprint.' if traffic.get('global_rank') else ''}"
    )
    return {"live_data": live_data, "insight": insight,
            "apis_used": ["SimilarWeb/OpenPageRank", "Google Trends", "DuckDuckGo"], "target": target}


async def _ads(company: str, target: str, context: str) -> Dict[str, Any]:
    """Ad Intelligence → Facebook Ad Library + Reddit ad discussions + News."""
    ads, reddit_posts, news = await asyncio.gather(
        get_ad_intelligence(target),
        get_reddit_posts(f"{target} advertisement commercial marketing"),
        get_latest_news(f"{target} advertising campaign marketing spend"),
    )

    live_data = []
    for a in ads[:3]:
        title = a.get("title") or a.get("body", "")[:60]
        channel = a.get("channel") or a.get("source", "")
        budget = a.get("estimated_budget", "")
        live_data.append(f"• 📣 {title[:70]} | Channel: {channel} {('| Budget: ' + budget) if budget else ''}")
    for p in reddit_posts[:2]:
        live_data.append(f"• r/{p['subreddit']}: \"{p['title'][:65]}\" (↑{p['score']})")
    for n in news[:2]:
        live_data.append(f"• 📰 {n['headline'][:85]}")

    insight = (
        f"Ad intelligence for {target}: "
        f"{'active campaigns detected across multiple channels — spending signals aggressive brand push.' if ads else 'No major active ad campaigns detected.'} "
        f"{'Add FB_ACCESS_TOKEN to .env for real Facebook Ad Library data.' if not any(a.get('source') == 'Facebook Ad Library' for a in ads) else ''}"
    )
    return {"live_data": live_data, "insight": insight,
            "apis_used": ["Facebook Ad Library", "Reddit", "DuckDuckGo"], "target": target}


async def _general(company: str, target: str, context: str) -> Dict[str, Any]:
    """Fallback → Wikipedia + HackerNews + Trends + Market overview."""
    wiki, hn, trends, market = await asyncio.gather(
        get_wikipedia_summary(target),
        get_hackernews_mentions(target),
        asyncio.to_thread(get_google_trends, target),
        get_market_data(target),
    )

    live_data = [f"• 📈 Google Trends: {trends['label']} ({trends['direction']})"]
    if wiki.get("description"):
        live_data.append(f"• 📖 Wikipedia: {wiki['description']}")
    if market.get("available"):
        live_data.append(f"• 📊 {market.get('sector','N/A')} | {market.get('industry','N/A')} | Cap: {_fmt_cap(market.get('market_cap'))}")
    for h in hn[:3]:
        live_data.append(f"• 🗣 HN: \"{h['title'][:72]}\" ({h['points']} pts)")

    insight = (
        f"General intelligence on {target}: interest is {trends['direction'].lower()} "
        f"({trends['score']}/100), tech community engagement is "
        f"{'active' if hn else 'low'} on HackerNews."
    )
    return {"live_data": live_data, "insight": insight,
            "apis_used": ["Wikipedia", "HackerNews", "Google Trends", "Market Data"], "target": target}
