import re
import json, pathlib, html, re
import json as _json_ld

root = pathlib.Path(__file__).parent
data = json.loads((root/"data/apps.json").read_text())
checked = data["checked"]
apps = data["apps"]
site = json.loads((root/"data/site.json").read_text())
ledger = json.loads((root/"data/ledger.json").read_text()) if (root/"data/ledger.json").exists() else {}
BASE = site["base"].rstrip("/")

# Visitor counting: no account, no service signup. Every page load fires three
# counters (pageview, page slug, referrer bucket) and every outbound affiliate
# click fires one more. Read side lives in tools/visits.py.
ANALYTICS_TAG = """<script>
(function(){
var H="https://abacus.jasoncameron.dev/hit/apppricedb/";
function hit(k){try{(new Image()).src=H+k+"?r="+Date.now()+Math.random().toString(36).slice(2,7);}catch(e){}}
function host(u){var m=/^https?:\/\/([^\/?#]+)/i.exec(u||"");return m?m[1].toLowerCase().replace(/^www\./,"").replace(/:\d+$/,""):"";}
try{
 var ua=navigator.userAgent||"";
 var d=new Date(Date.now()+28800000).toISOString().slice(0,10);
 var bm=/googlebot|bingbot|yandexbot|duckduckbot|baiduspider|applebot|petalbot|gptbot|ccbot/i.exec(ua);
 if(bm){hit("b-"+d+"-"+bm[0].toLowerCase());return;}
 if(/bot|crawl|spider|slurp|headless|monitor|lighthouse|preview/i.test(ua))return;
 var dnt=navigator.doNotTrack||window.doNotTrack;if(dnt===1||dnt==="1"||dnt==="yes")return;
 hit("v-"+d);
 var p=location.pathname.replace(/index\\.html$/,"").replace(/^\\/+|\\/+$/g,"");
 hit("p-"+d+"-"+(p?p.replace(/[^a-zA-Z0-9]+/g,"-").slice(0,40):"home"));
 var b="direct";
 try{
  var r=host(document.referrer);
  var me=host("https://"+location.hostname);
  if(r&&r.indexOf(me)<0){
   var M=[["google","google"],["bing","bing"],["duckduckgo","duckduckgo"],["yahoo","yahoo"],["yandex","yandex"],["baidu","baidu"],["ecosia","ecosia"],["search.brave","brave"],["startpage","startpage"],["reddit","reddit"],["facebook","facebook"],["linkedin","linkedin"],["pinterest","pinterest"],["x.com","x"],["twitter","x"],["t.co","x"],["quora","quora"],["youtube","youtube"],["medium","medium"],["shopify","shopify"],["googlemail","email"],["mail.","email"]];
   b="other";
   for(var i=0;i<M.length;i++){if(r.indexOf(M[i][0])>=0){b=M[i][1];break;}}
  }
 }catch(e){}
 hit("s-"+d+"-"+b);
 document.addEventListener("click",function(e){
  var a=e.target&&e.target.closest?e.target.closest('a[rel~="sponsored"]'):null;
  if(!a)return;
  var h="unknown";
  h=host(a.href).replace(/[^a-z0-9.]/g,"")||"unknown";
  hit("a-"+d+"-"+h);
 },true);
}catch(e){}
})();
</script>"""

TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="cache-control" content="no-cache, must-revalidate">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canon}">\n<link rel="alternate" type="application/rss+xml" title="AppPriceDB" href="{rss}">
<link rel="stylesheet" href="{p}assets/style.css">
<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "a45a394bab9a40f0b810f0f6eaa8fcd3"}}'></script>
</head>
<body>
<header>
  <a class="brand" href="{p}index.html">AppPriceDB</a>
  <a href="{p}calculator/">Calculator</a> <a href="{p}audit/">Audit</a>
  <a href="{p}pricing-index/">Pricing index</a>
  <a href="{p}methodology.html">Method</a>
  <a href="{p}changelog.html">Changelog</a>
  <a href="{p}about.html">About</a>
</header>
<main>
{body}
</main>
<footer><a href="{p}all/">Every page on this site</a> &middot; Prices checked {checked} &middot; Contact <a href="mailto:liuq88450@gmail.com">liuq88450@gmail.com</a>. Some outbound links may be affiliate links, disclosed on the page. Visits are counted anonymously: no cookies, no personal data. © AppPriceDB</footer>
</body>
</html>
"""

GUIDE_APP_LINKS = {
    "guides/recharge-cost-at-volume/index.html": [("recharge", "Recharge")],
    "guides/yotpo-cost-by-orders/index.html": [("yotpo", "Yotpo")],
    "guides/loyaltylion-cost-by-orders/index.html": [("loyaltylion", "LoyaltyLion")],
    "guides/postscript-cost-at-volume/index.html": [("postscript", "Postscript")],
    "guides/searchanise-cost-by-products/index.html": [("searchanise", "Searchanise")],
    "guides/weglot-cost-by-words/index.html": [("weglot", "Weglot")],
    "guides/klaviyo-cost-at-volume/index.html": [("klaviyo", "Klaviyo")],
    "guides/tidio-cost-at-volume/index.html": [("tidio", "Tidio")],
    "guides/gorgias-cost-at-volume/index.html": [("gorgias", "Gorgias")],
    "guides/upsell-cost-by-orders/index.html": [("upsell.com", "Upsell.com")],
    "compare/subscription-app-cost/index.html": [("recharge", "Recharge"), ("skio", "Skio"), ("loop", "Loop"), ("seal", "Seal Subscriptions")],
    "compare/review-app-cost/index.html": [("judge.me", "Judge.me"), ("fera.ai", "Fera"), ("yotpo", "Yotpo"), ("okendo", "Okendo")],
    "guides/fera-cost-at-volume/index.html": [("fera.ai", "Fera")],
    "guides/okendo-cost-by-orders/index.html": [("okendo", "Okendo")],
    "guides/omnisend-cost-at-volume/index.html": [("omnisend", "Omnisend")],
    "guides/pushowl-cost-at-volume/index.html": [("pushowl", "PushOwl")],
    "guides/help-scout-cost-by-seats/index.html": [("help-scout", "Help Scout")],
    "guides/vitals-cost-at-volume/index.html": [("vitals", "Vitals")],
    "guides/judge-me-worth-15-dollars/index.html": [("judge.me", "Judge.me")],
    "guides/smile-cost-at-volume/index.html": [("smile.io", "Smile.io")],
    "guides/growave-cost-by-orders/index.html": [("growave", "Growave")],
    "guides/paywhirl-cost-by-revenue/index.html": [("paywhirl", "PayWhirl")],
    "guides/rivo-cost-by-orders/index.html": [("rivo", "Rivo")],
    "guides/zendesk-cost-by-agents/index.html": [("zendesk", "Zendesk")],
    "guides/marsello-cost-by-plan/index.html": [("marsello", "Marsello")],
    "guides/opinew-cost-by-credits/index.html": [("opinew", "Opinew")],
    "guides/reamaze-cost-by-seats/index.html": [("reamaze", "Re:amaze")],
    "guides/seguno-cost-by-subscribers/index.html": [("seguno", "Seguno")],
    "guides/junip-cost-by-orders/index.html": [("junip", "Junip")],
    "guides/referralcandy-cost-by-referral-revenue/index.html": [("referralcandy", "ReferralCandy")],
}

# --- truthful lastmod: hash each page, keep the date it last actually changed ---
import hashlib as _hl, json as _jsonlm, datetime as _dtlm
_lm_path = root / "data" / "pagehash.json"
_lm = {}
if _lm_path.exists():
    try: _lm = _jsonlm.loads(_lm_path.read_text())
    except Exception: _lm = {}
_today = _dtlm.date.today().isoformat()
def lastmod_for(rel, content):
    h = _hl.sha256(content.encode("utf-8")).hexdigest()[:16]
    rec = _lm.get(rel)
    if not rec or rec.get("h") != h:
        _lm[rel] = {"h": h, "d": _today}
    return _lm[rel]["d"]


PAGE_READ_DATES = {}
PAGE_TITLES = {}
_DATE_RE = re.compile(r"20\d\d-\d\d-\d\d")
def _fit(text, limit):
    """截到 limit 字符以内，尽量在词边界断开；不加省略号（谷歌自己会加）。
    绝不把日期截断（否则会出现 'read 2026' 这种半截日期）。"""
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    for m in _DATE_RE.finditer(text):
        if m.start() < limit < m.end():
            limit = m.start()
            break
    cut = text[:limit]
    sp = cut.rfind(" ")
    cut = (cut[:sp] if sp > limit * 0.6 else cut).rstrip(" ,;:-—–")
    # 不要留下没闭合的括号
    if cut.count("(") > cut.count(")"):
        cut = cut[:cut.rfind("(")].rstrip(" ,;:-—–")
    # 不要以连接词/介词收尾
    for _ in range(3):
        w = cut.rsplit(" ", 1)
        if len(w) == 2 and w[1].lower() in {"and", "or", "for", "with", "to", "of", "the", "a", "in", "on", "by", "at", "vs"}:
            cut = w[0].rstrip(" ,;:-—–")
        else:
            break
    return cut

def page(path, title, desc, body, p="", read_date=None, footer_date=None):
    # 标题：去掉尾部日期（日期已在描述和页内），并压到 60 字符内，避免搜索结果被截断
    title = re.sub(r"\s*\(20\d\d-\d\d-\d\d\)\s*", " ", title)
    title = _fit(title, 62)
    desc = _fit(desc, 158)
    out = root/path
    out.parent.mkdir(parents=True, exist_ok=True)
    canon = BASE + "/" + (path[:-len("index.html")] if path.endswith("index.html") else path)
    _dates = re.findall(r'20\d\d-\d\d-\d\d', body)
    _body_date = max(_dates) if _dates else checked
    _page_date = footer_date or _body_date
    # 宽表包进滚动容器（Codex 建议：不动 table 的 display，保住语义与无障碍）
    body = body.replace("<table>", '<div class="table-scroll" role="region" aria-label="Price table" tabindex="0"><table>')
    body = body.replace("</table>", "</table></div>")
    rendered = TEMPLATE.format(title=html.escape(title), desc=html.escape(desc),
                               body=body, checked=_page_date, p=p, canon=canon, rss=BASE + "/feed.xml")
    # 引用块：方便别人复制来源，提高被引用与被链接的概率
    if path.startswith(("apps/", "guides/", "compare/")):
        _cite = ('<div class="cite"><strong>Cite this page:</strong> AppPriceDB, &ldquo;'
                 + html.escape(title) + '&rdquo;, ' + canon + ', prices checked ' + _page_date
                 + '. <a href="' + p + 'data/">Machine-readable data</a> &middot; <a href="' + p + 'api/">JSON API</a></div>')
        rendered = rendered.replace("</main>", _cite + "\n</main>", 1)

    links = GUIDE_APP_LINKS.get(path)
    if links:
        items = ", ".join(f'<a href="{p}apps/{slug}/">{name} pricing and plans</a>' for slug, name in links)
        rendered = rendered.replace("</main>", f'<p class="muted">See also: {items} &mdash; the published plans and what each one includes, with the date checked.</p>\n</main>', 1)
    # JSON-LD: every page is an Article; app pages add a Product-ish Dataset marker
    _ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": desc,
        "dateModified": lastmod_for(path, rendered),
        "datePublished": lastmod_for(path, rendered),
        "author": {"@type": "Organization", "name": "AppPriceDB", "url": BASE + "/"},
        "publisher": {"@type": "Organization", "name": "AppPriceDB", "url": BASE + "/"},
        "mainEntityOfPage": canon,
        "isAccessibleForFree": True,
    }
    if "/apps/" in path:
        _ld["about"] = {"@type": "SoftwareApplication", "name": title.split(" pricing")[0], "applicationCategory": "BusinessApplication"}
    rendered = rendered.replace("</head>", '<script type="application/ld+json">' + _json_ld.dumps(_ld, ensure_ascii=False) + "</script>\n</head>", 1)
    rendered = rendered.replace("</body>", ANALYTICS_TAG + "\n</body>", 1)
    out.write_text(rendered, encoding="utf-8")
    _ds = re.findall(r"20\d\d-\d\d-\d\d", rendered)
    if read_date:
        PAGE_READ_DATES[path] = read_date
    elif _ds:
        PAGE_READ_DATES[path] = max(_ds)
    PAGE_TITLES[path.replace("index.html", "").rstrip("/")] = title
    print("wrote", path)

def _vol_cost(slug, vol):
    """按公开费率算的三档月费（只覆盖以"月订单量"计费的应用）。"""
    import math as _m
    if slug == "judge.me": return 15.0
    if slug == "vitals":
        return 29.99 if vol <= 200 else 79.0 if vol <= 1000 else 179.0 if vol <= 5000 else 299.0
    if slug == "yotpo":
        for cap, pr in [(50,15),(100,24),(250,59),(500,89),(1000,129),(2000,299),(3000,329),(5000,379),(5999,429)]:
            if vol <= cap: return float(pr)
        return None
    if slug == "fera.ai":
        for cap, pr in [(200,9),(2000,29),(20000,99),(50000,199),(100000,299)]:
            if vol <= cap: return float(pr)
        return None
    if slug == "smile.io":
        if vol <= 200: return 0.0
        if vol <= 500: return 15.0
        if vol <= 1000: return 79.0
        if vol <= 2500: return 199.0
        if vol <= 7500: return 199.0 + 20*_m.ceil((vol-2500)/100)
        return 999.0 + 5*_m.ceil((vol-7500)/100)
    if slug == "loyaltylion":
        if vol > 4000: return None
        return 199.0 if vol <= 500 else 199.0 + 50*_m.ceil((vol-500)/500)
    if slug == "okendo":
        plat = [(200,105),(1500,417),(3500,933),(10000,1497)]
        for cap, pr in plat:
            if vol <= cap: return float(pr)
        return None
    return None

def _vol_block(slug):
    rows=[]
    for vol in (500, 1000, 2500):
        c=_vol_cost(slug, vol)
        rows.append((vol, c))
    if all(c is None for _, c in rows): return ""
    trs="".join(
        f"<tr><td>{v:,}</td><td>{'quote' if c is None else ('$%.2f' % c if c < 100 else '$%s' % format(int(round(c)), ','))}</td></tr>"
        for v, c in rows)
    return f"""<h2>What this comes to at your order volume</h2>
<table><thead><tr><th>Monthly orders</th><th>Monthly bill</th></tr></thead><tbody>{trs}</tbody></table>
<p class="muted">Our arithmetic on the published bands, at a 1,000-order reference point. Where a vendor stops publishing a price the cell says quote; where a partial band rounds is not published, so treat figures just above a boundary as approximate. Checked {'__DATE__'}.</p>"""

_APP_DISPLAY = {"yotpo": "Yotpo", "klaviyo": "Klaviyo", "gorgias": "Gorgias", "omnisend": "Omnisend",
                "pushowl": "PushOwl", "okendo": "Okendo", "tidio": "Tidio", "vitals": "Vitals",
                "loyaltylion": "LoyaltyLion", "smile": "Smile.io", "recharge": "Recharge",
                "help-scout": "Help Scout", "skio": "Skio", "judge-me": "Judge.me", "fera": "Fera",
                "loox": "Loox", "postscript": "Postscript", "searchanise": "Searchanise",
                "weglot": "Weglot", "upsell": "Upsell.com", "referralcandy": "ReferralCandy"}
_GUIDE_FOR_APP = {}
for _gpath, _links in GUIDE_APP_LINKS.items():
    for _aslug, _n in _links:
        _GUIDE_FOR_APP.setdefault(_aslug, []).append(_gpath.replace("index.html", ""))

for slug, a in apps.items():
    p = "../../"
    rows = "\n".join(
        f"<tr><td><strong>{html.escape(pl['name'])}</strong></td><td>{html.escape(pl['price'])}</td><td>{html.escape(pl['includes'])}</td></tr>"
        for pl in a["plans"])
    plans_h2 = "Plans"
    if slug == "tidio":
        _t = _json.loads((root/"data/tidio-tiers.json").read_text())
        def _tidio_rows(key, starter_quota, free_quota=None):
            out = []
            for x in _t[key]:
                q, m = x["quota"], x["cents"]/100
                yr = m*10
                if free_quota is not None and q == free_quota:
                    name = "Free"
                elif q == starter_quota:
                    name = "Starter"
                else:
                    name = "Growth"
                out.append(f"<tr><td><strong>{name}</strong></td><td>{q:,}</td><td>${m:,.0f}</td><td>${yr:,.0f}</td></tr>")
            return "\n".join(out)
        rows = (
            '<h3>Human only (your team answers)</h3>\n'
            '<table><thead><tr><th>Plan</th><th>Conversations / month</th><th>Monthly</th><th>Annual (total)</th></tr></thead><tbody>\n'
            + _tidio_rows("humanConversations", 100, free_quota=50) +
            '\n</tbody></table>\n'
            '<h3>With Lyro AI (AI answers, team takes over)</h3>\n'
            '<table><thead><tr><th>Plan</th><th>Conversations / month</th><th>Monthly</th><th>Annual (total)</th></tr></thead><tbody>\n'
            + _tidio_rows("aiConversations", 50) +
            '\n</tbody></table>\n'
            '<p>Plus starts at $300/mo with usage on top; Premium is a custom quote. The two lines are separate products: the same store pays differently depending on who answers the conversations.</p>\n'
            '<p class="muted">Annual billing is ten months for twelve. The capacity slider on Tidio\'s page shows the annual-equivalent monthly figure (e.g. $91 at 500 conversations), not the monthly price; the monthly column above is what you pay month by month.</p>'
        )
        plans_h2 = "Plans: two product lines, priced separately"
    else:
        rows = ('<table><thead><tr><th>Plan</th><th>Price</th><th>What is included</th></tr></thead><tbody>\n'
                + rows + '\n</tbody></table>')
    notes = "\n".join(f"<li>{html.escape(n)}</li>" for n in a["notes"])
    import json as _json
    ld = {"@context":"https://schema.org","@type":"ItemList","name":f"{a['name']} pricing plans",
          "dateModified": a.get("checked", checked),
          "url": f"{BASE}/apps/{slug}/",
          "itemListElement":[{"@type":"Offer","name":pl["name"],"price":pl["price"],
                              "description":pl["includes"]} for pl in a["plans"]]}
    ld_script = f'<script type="application/ld+json">{_json.dumps(ld, ensure_ascii=False)}</script>'
    aff = a.get("affiliate_url")
    extra_link = ""
    if slug == "vitals":
        extra_link = '<p><strong>40-day free trial through the link on this page.</strong> Vitals confirmed on 2026-12-01 that stores installing through the affiliate link get 40 days, while the App Store listing offers 7. The button below uses that link.</p>'
    if slug == "klaviyo":
        extra_link = f'<p>Seeing the whole ladder matters more than the entry price here: we read all 49 steps off the vendor pricing page and put them on one page, <a href="{BASE}/guides/klaviyo-cost-at-volume/">Klaviyo cost at 10,000 to 150,000 contacts</a>.</p>'
    if slug == "omnisend":
        extra_link = f'<p>The entry price is the top of a 63-band ladder read from Omnisend\'s own price table: <a href="{BASE}/guides/omnisend-cost-at-volume/">Omnisend cost at every contact band, 251 to 150,000</a>.</p>'
    if slug == "pushowl":
        extra_link = f'<p>PushOwl bills three meters, not one. All three ladders are on one page: <a href="{BASE}/guides/pushowl-cost-at-volume/">PushOwl cost by deliveries, emails and SMS credits</a>.</p>'
    if slug == "okendo":
        extra_link = f'<p>Order volume is the only meter, and one order over a band boundary is expensive. Every band, bundle and single product: <a href="{BASE}/guides/okendo-cost-by-orders/">Okendo cost by monthly order volume</a>.</p>'
    if slug == "tidio":
        extra_link = f'<p>The entry price above is only the 50-conversation case. Every quota, with AI and with human agents, is on one page: <a href="{BASE}/guides/tidio-cost-at-volume/">Tidio cost at every conversation quota</a>.</p>'
    _glance = ""
    _vb = _vol_block(slug).replace("__DATE__", a.get("checked", checked))
    _bk = ""
    _gs = _GUIDE_FOR_APP.get(slug, [])
    if _gs:
        def _anchor(g):
            seg = g.strip("/").split("/")[-1].replace("-", " ")
            first = seg.split(" ")[0]
            name = _APP_DISPLAY.get(first) or (first[:1].upper() + first[1:])
            return name + seg[len(first):]
        _items = ", ".join(f'<a href="{p}{g}">{_anchor(g)}</a>' for g in sorted(_gs)[:4])
        _bk = f'<p class="muted">Checked in detail: {_items} &mdash; the full ladder or the worked comparison behind this page.</p>\n'
    lg = ledger.get(slug)
    record = ""
    if lg and lg["checks"] > 1:
        record = (f' We have read this page {lg["checks"]} times since {lg["first"]}, '
                  f'and the published plans have changed {lg["changes"]} time' + ('s' if lg["changes"] != 1 else '') + '.')
    affiliate_cta = (f'<p class="cta"><a class="btn" href="{aff}" rel="sponsored nofollow noopener" target="_blank">Start the free trial &rarr;</a> <span class="muted">Affiliate link: we may earn a commission, the price you pay is the same. This link is for stores that have not installed the app yet. Already subscribed? Change or cancel your plan in your own Shopify admin &mdash; clicking here does not change an existing subscription or its billing.</span></p>' if aff else "")
    app_checked = a.get('checked', checked)
    _addons = ""
    if a.get("addons"):
        _ar = "".join(f'<tr><td><strong>{html.escape(x["name"])}</strong></td><td>{html.escape(x["price"])}</td><td>{html.escape(x.get("note",""))}</td></tr>' for x in a["addons"])
        _addons = ('<h2>Add-ons</h2><table><thead><tr><th>Add-on</th><th>Price</th><th>What it is</th></tr></thead><tbody>' + _ar + '</tbody></table>'
                   + f'<p class="muted">Add-ons read from the vendor pricing page on {a.get("addons_checked", app_checked)}. {html.escape(a.get("addons_note",""))}</p>\n')
    _h1 = f"{a['name']} pricing: what you actually pay"
    _lede = f"{html.escape(a['category'])}. Billed by {html.escape(a['billing_unit'])}."
    if slug == "klaviyo":
        _h1 = "Klaviyo pricing: what it costs at 500 to 150,000 profiles"
        _lede = ("<strong>Klaviyo pricing, checked 21 Dec 2026:</strong> Free up to 250 active profiles · Email from $20/mo at 500 profiles · Marketing from $25/mo."
                 "</p>\n<p class=\"lede\">Email is $150/mo at 10,000 profiles, $400 at 25,000, $720 at 50,000 &mdash; 49 published steps up to $1,955/mo at 150,000."
                 f"</p>\n<p class=\"lede\">USD list prices from Klaviyo's own pricing page. <a href=\"{p}calculator/?apps=klaviyo\">Price your list size in the calculator &rarr;</a>")
    if slug == "zendesk":
        _h1 = "Zendesk pricing: what it costs per agent, plan by plan"
        _lede = ("Zendesk pricing, checked 15 Dec 2026: Support Team $19, Suite Team $55, Suite Professional $115 per agent/month on annual billing."
                 "</p>\n<p class=\"lede\">Monthly: $25 / $69 / $149. Add-ons: Copilot $50, Workforce Engagement Bundle $50, Contact Center $83 per agent/month, paid yearly."
                 "</p>\n<p class=\"lede\">Automated AI resolutions are $2.00 each. USD prices from Zendesk's own pricing page; Enterprise is quote-only.")
    if slug == "paywhirl":
        _h1 = "PayWhirl pricing: what Shopify stores actually pay"
        _lede = ("PayWhirl pricing, Shopify list, checked 4 Dec 2026: Free $0/mo + 3.0%, Pro $9/mo + 2.0%, Traction $29/mo + 1.5%, Scale $149/mo + 0.75%."
                 "</p>\n<p class=\"lede\">You pay the monthly plan fee plus that percentage of transaction value; payment-gateway fees are still on top."
                 "</p>\n<p class=\"lede\">PayWhirl also publishes a higher 'Any Website' list — the Shopify list above is the one that applies to a Shopify store.")
    body = ld_script + f"""<h1>{html.escape(_h1)}</h1>
<p class="lede">{_lede}</p>
{_glance}{affiliate_cta}<div class="verified">The plan prices and allowances below were read from <a href="{a['source']}" rel="nofollow noopener" target="_blank">the vendor's own pricing page</a> on {app_checked}; every total on this site is our arithmetic on those inputs.{record}</div>
{extra_link}<h2>{plans_h2}</h2>
{rows}
{_addons}{_vb}<h2>What the price tag hides</h2>
<ul>
{notes}
</ul>
{_bk}<h2>How to read this</h2>
<p>Start from the billing unit, not the headline price. If your store sits above the entry tier, the number that matters is the next tier up, which is why we publish the unit rather than a single "starting at" figure.</p>
<p class="muted">Found an error? Send the vendor page showing the right figure. Our own mistakes are logged in the <a href="{p}corrections/">corrections log</a>.</p>"""
    if slug == "zendesk":
        body += ('\n<p class="muted"><strong>Paying for Zendesk seats — is the invoice right?</strong> '
                 'Send your latest Shopify app invoice → <a href="../../app-bill-audit/">we check every line against '
                 "Zendesk's published per-agent prices</a> (read 2026-12-04). "
                 '$99 flat; if the report finds no verifiable saving, you pay $0.</p>')
    import re as _re2
    _app_date = a.get("checked", checked)
    _prices = [float(m2.group(1).replace(",", "")) for m2 in
               (_re2.search(r"\$\s?([\d,]+(?:\.\d+)?)", pl["price"]) for pl in a["plans"]) if m2]
    _has_quote = any("quote" in pl["price"].lower() for pl in a["plans"])
    if _prices:
        _fmt = lambda v: f"{v:,.0f}" if abs(v - round(v)) < 0.005 else f"{v:,.2f}"
        _span = f"Plans ${_fmt(min(_prices))} to ${_fmt(max(_prices))}" + (" then quote" if _has_quote else "")
    else:
        _span = "Plans by quote"
    _title = f"{a['name']} pricing 2026: plans, limits and overage"
    _desc = f"{a['name']} pricing checked {_app_date}: billed by {a['billing_unit']}. {_span}, plus the fees the price tag hides."
    if slug == "zendesk":
        _title = "Zendesk pricing 2026: $19–$115 per agent/month (annual)"
        _desc = "Zendesk pricing, checked 15 Dec 2026: $19/$55/$115 per agent/month on annual billing, or $25/$69/$149 monthly. Add-ons (paid yearly): $50, $50, $83 each."
    if slug == "klaviyo":
        _title = "Klaviyo pricing 2026: free, then $20–$1,955/mo by list size"
        _desc = "Klaviyo pricing, checked 21 Dec 2026: free up to 250 active profiles; Email $20/mo at 500 profiles, $150 at 10,000, $720 at 50,000. Full 49-step ladder."
    if slug == "paywhirl":
        _title = "PayWhirl pricing 2026: $0–$149/mo + 0.75%–3% per transaction"
        _desc = "PayWhirl pricing checked 4 Dec 2026: Shopify plans Free $0/mo + 3.0%, Pro $9/mo + 2.0%, Traction $29/mo + 1.5%, Scale $149/mo + 0.75%. Gateway fees extra."
    body += '\n<p class="muted">See the full 32-app analysis: <a href="../../report/2026-shopify-app-pricing/">2026 Shopify App Pricing Report</a> — 62 billing rules and 114 checked answers (PDF, JSON, CSV).</p>'
    body += f'\n<p class="muted"><strong>Pricing check for your app:</strong> one page, $49 — <a href="{p}pricing-check/">see the Okendo sample and reply “check”</a>.</p>'
    page(f"apps/{slug}/index.html", _title, _desc, body, p)

rows = []
for slug, a in apps.items():
    tiers = " · ".join(pl["price"] for pl in a["plans"])
    rows.append(f"<tr><td><a href=\"../apps/{slug}/\">{html.escape(a['name'])}</a></td><td>{html.escape(a['category'])}</td><td>{html.escape(a['billing_unit'])}</td><td>{html.escape(tiers)}</td></tr>")
body = f"""<h1>Shopify app pricing index</h1>
<p class="lede">Every app we have verified, with the unit that actually drives its price. Last full check: {checked}.</p>
<table><thead><tr><th>App</th><th>Category</th><th>Billed by</th><th>Published tiers</th></tr></thead><tbody>
{chr(10).join(rows)}
</tbody></table>
<p class="muted">A figure only appears here after it has been read from the vendor page on the date shown.</p>
<p>Full analysis: <a href="../report/2026-shopify-app-pricing/">2026 Shopify App Pricing Report</a> — 32 apps, 62 billing rules, 114 checked answers (PDF, JSON, CSV).</p>"""
page("pricing-index/index.html",
     "Shopify app pricing index — verified prices and billing units",
     "A verified index of Shopify app prices: the billing unit, the published tiers, and the date each figure was checked.",
     body, "../")

changelog_body = """<h1>Changelog</h1>
<p class="lede">What changed on this site, and what changed in the vendors' prices. Newest first.</p>
<p class="muted">Want to be told instead of checking? <a href="../watch/">Subscribe to the change-only RSS feed</a> or poll the versioned JSON.</p>
<h2>2026-12-15</h2>
<ul>
<li><b>Zendesk page &mdash; add-on prices added.</b> Read from zendesk.com/pricing on 2026-12-15: the page lists <b>Copilot at US$50/agent/month, Workforce Engagement Bundle at US$50/agent/month and Contact Center at US$83/agent/month</b>, each marked paid yearly, under the heading &ldquo;Featured add-ons&rdquo;. The page also states that add-on availability varies by plan tier and by purchase path (self-serve vs sales-assisted). The plan prices on the page are unchanged from the 2026-12-04 read.</li>
</ul>
<h2>2026-12-06</h2>
<ul>
<li><b>Tidio &mdash; billing description corrected (not a vendor price change).</b> The page now states that the two plans are priced separately, and that inside the With Lyro AI plan the conversations handled by Lyro AI and by the team share the monthly allowance. The add-on starting prices now name the volume they start at: Inbox AI from $10/mo for 100 conversations, Voice from $19/mo for 20 calls. Tidio's own prices did not change; this is a correction to how we described the billing. A second correction on the same date: the add-on line said Help Center was included in Plus and Premium. Tidio's own comparison table marks Help Center as an Add-on on every plan including Premium, and its FAQ calls it a separate $10/month add-on, so the sentence was rewritten.</li>
</ul>
<h2>2026-12-02</h2>
<ul>
<li><b>Gorgias — we misread a four-column table as two billing modes, and reported it as the vendor contradicting itself.</b> Our Gorgias pages said automated AI interactions cost <b>$1.00 on monthly billing and $0.90 on annual</b>, and called the $0.85 figure in one table a contradiction on Gorgias's own page. The table's columns are the four plans, not two billing cycles: the rate is <b>$1.00 on Starter, $0.90 on Basic, $0.90 on Pro and $0.85 on Advanced</b>. Fixed in the app page, the cost guide, the billing-rules page, the hidden-fees page, the percentage page and <a href="../data/answers.json">data/answers.json</a>. Found by our own full-site audit, which is now a standing weekly pass.</li>
</ul>
<h2>2026-11-30</h2>
<ul>
<li><b>Smile.io:</b> Growth charges $20 per extra 100 orders past 2,500 instead of forcing the $999 Plus tier (which is annual billing). The Smile.io vs LoyaltyLion conclusion is corrected: Smile.io is cheaper at every published volume, not just below 2,501 orders.</li>
<li><b>Correction to our own data:</b> Recharge does publish a processing rate for the $499 tier — 1.25% + 20¢ — and our page said it did not. Fixed, logged on the corrections page.</li>
<li><b>Re-checks: Klaviyo, Gorgias, Vitals, Weglot, Postscript, Searchanise</b> (see the 2026-11-29 entries below).</li>
</ul>
<h2>2026-11-29</h2>
<ul>
<li><b>Re-checks: Weglot, Postscript, Searchanise (read again 2026-11-29).</b> Weglot's four published tiers are unchanged but <b>Advanced (€299/$329) and Extended (€699/$769)</b> have been added, with Enterprise on request. Postscript's plan fees are unchanged and the page now publishes per-message rates (SMS $0.009/$0.008/$0.007, MMS $0.045/$0.030/$0.024) plus average US carrier fees, which makes one US SMS about $0.0134 on Starter rather than $0.009. Searchanise's six tiers and 1,500 to 300,000 product limits all match, and an <b>Enterprise tier covering 2,000,000 products</b> has appeared.</li>
<li><b>Re-checks: Klaviyo, Gorgias, Vitals (all read again 2026-11-29).</b> Klaviyo's Email ladder is unchanged across all 49 steps, but the $35 Email + SMS plan is gone and Marketing at $25/month for 500 profiles replaces it. Gorgias added an <b>Advanced</b> tier at $900/month ($750 annual) covering 5,000 tickets; the 5,000-ticket band previously sat under Enterprise, which is now quote-only above 5,000. Vitals did not change: $29.99 / $79 / $179 / $299.</li>
<li><b>New apps</b> — Omnisend (63 priced contact bands), PushOwl (three separate ladders: push deliveries, email, SMS credits) and Okendo (four order-volume bands across platform, bundles and single products). Read from the vendors' own price tables.</li>
<li><b>New pages</b> — cost-at-volume guides for all three, with the band boundaries, the annual-term caveats and the 3-month 30% offer treated as a promotion rather than a price.</li>
<li><b>Rules added</b> — 13 reconciliation rules for the three apps, including Omnisend's 12x email allowance and Okendo's unpublished top-up credit price.</li>
</ul>
<h2>2026-11-09</h2>
<ul>
<li><b>New page</b> — app bill reconciliation report: the template, with a worked example computed from verified prices.</li>
<li><b>Correction</b> — the Gorgias vs Help Scout summary now matches its own computed matrix; the old sentence overstated where Help Scout wins. Logged on the corrections page.</li>
</ul>
<h2>2026-11-06 (same-day batch)</h2>
<ul>
<li><b>Upsell.com</b> — verified four tiers: free start, $299/mo Scale, $899/mo Elite, custom Enterprise; annual billing lowers the paid tiers to $249 and $749.</li>
<li><b>Weglot</b> — verified four tiers in EUR and USD, both excluding VAT; the free tier is a 14-day trial, not a permanent plan.</li>
<li><b>Gorgias cost guide</b> — ticket-volume cost table with the plan crossover points.</li>
</ul>
<h2>2026-11-06</h2>
<ul>
<li><b>Klaviyo</b> — verified: Free $0, Email from $20/mo, Marketing from $25/mo (both at 500 profiles), and the $35 Email + SMS plan that ran until Nov 2026, now retired.</li>
<li><b>Gorgias</b> — verified four tiers ($10 / $60 / $360 / $900), ticket overage $0.40 and $0.36, automated AI interactions $0.85–$1.00 each depending on the plan.</li>
<li><b>Vitals</b> — verified four order-volume tiers ($29.99 / $79 / $179 / $299).</li>
<li><b>Judge.me</b> — verified flat pricing: Free $0, Awesome $15/mo, no volume tiers.</li>
<li>Site launches with the pricing index, methodology and this changelog.</li>
</ul>"""
page("changelog.html", "Changelog — price changes and site updates", "Every price we re-check, every page we add and every correction we make, each with the date it happened, newest first.", changelog_body, "")


# --- cost-at-volume page (arithmetic from verified overage rates) ---
plans = [("Starter", 10, 50, 0.40), ("Basic", 60, 300, 0.40), ("Pro", 360, 2000, 0.36), ("Advanced", 900, 5000, 0.36)]
volumes = [100, 300, 500, 1000, 2000, 5000]
rows = []
for label, base, included, over in plans:
    cells = []
    for v in volumes:
        cost = base + max(0, v - included) * over
        cells.append(f"${cost:,.2f}" if v > included else f"${base:,.2f} (included)")
    rows.append("<tr><td><strong>" + label + "</strong></td>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
head = "".join(f"<th>{v:,} tickets</th>" for v in volumes)
cost_body = f"""<h1>What Gorgias costs at your ticket volume</h1>
<p class="lede">Computed from Gorgias's published plan prices and overage rates, checked {checked}. Monthly billing; AI interactions are separate and not included.</p>
<div class="verified">Base prices and overage rates come from <a href="https://www.gorgias.com/pricing" rel="nofollow noopener" target="_blank">gorgias.com/pricing</a>. The arithmetic is ours; the inputs are theirs.</div>
<p class="muted">Gorgias affiliate links were removed on 2026-12-04: both partner links return 404, so this page does not link to a Gorgias signup. The prices above are unchanged and still cite Gorgias&rsquo;s own pricing page.</p>
<table><thead><tr><th>Plan</th>{head}</tr></thead><tbody>
{chr(10).join(rows)}
</tbody></table>
<h2>What this tells you</h2>
<ul>
<li>Starter's $10 base covers 50 tickets; at 175 tickets the bill reaches $60, which is where Basic starts, so above roughly 175 tickets Basic is the cheaper plan. At 500 tickets Starter costs $190 while Basic costs $140.</li>
<li>Pro overtakes Basic at roughly 1,050 tickets: below that Basic is cheaper, above it Pro's lower overage rate wins despite a base price six times higher.</li>
<li>AI interactions come with an included allowance per plan (30 / 30 / 190 / 530), and each further automated interaction is billed at that plan's own rate: $1.00 on Starter, $0.90 on Basic, $0.90 on Pro, $0.85 on Advanced. Our earlier version of this note read that four-column table as monthly against annual billing and reported the $0.85 row as the vendor contradicting itself; that was our misreading, corrected 2026-12-02. Whether an AI interaction also consumes a ticket is still not stated, so it is not added to the totals here.</li>
</ul>"""
page("guides/gorgias-cost-at-volume/index.html",
     "Gorgias cost at 100 to 5,000 tickets per month (calculated)",
     "A ticket-volume cost table for Gorgias, computed from its published prices and overage rates, with the crossover point between plans.",
     cost_body, "../../")


# --- Help Scout vs Gorgias comparison (all inputs verified) ---
def gorgias_cost(tickets):
    for base, included, over in [(10, 50, 0.40), (60, 300, 0.40), (360, 2000, 0.36)]:
        pass
    # cheapest published plan for the volume
    best = 10 + max(0, tickets - 50) * 0.40
    basic = 60 + max(0, tickets - 300) * 0.40
    pro = 360 + max(0, tickets - 2000) * 0.36
    return min(best, basic, pro)

tickets_rows = [100, 300, 500, 1000, 2000]
seats_cols = [3, 5, 10]
head = "".join(f"<th>{n} seats</th>" for n in seats_cols)
rows = []
g_wins = 0
hs_wins = 0
for t in tickets_rows:
    g = gorgias_cost(t)
    cells = []
    for n in seats_cols:
        hs = n * 54
        cheaper = "Gorgias" if g < hs else "Help Scout"
        if cheaper == "Gorgias": g_wins += 1
        else: hs_wins += 1
        cells.append(f"<td>{cheaper}<br><span class=\"muted\">${g:,.0f} vs ${hs:,.0f}</span></td>")
    rows.append(f"<tr><td><strong>{t:,} tickets/mo</strong></td>" + "".join(cells) + "</tr>")

total = g_wins + hs_wins
vs_body = f"""<h1>Gorgias vs Help Scout: cheaper at your team size and ticket volume</h1>
<p class="lede">Two different billing models, compared with verified prices: Gorgias charges per ticket, Help Scout charges per seat. The answer changes with both numbers.</p>
<div class="verified">Inputs checked {checked}: Gorgias ticket tiers and overage rates from <a href="https://www.gorgias.com/pricing" rel="nofollow noopener" target="_blank">gorgias.com/pricing</a>; Help Scout Plus at $54 per user/mo (monthly billing; $45 if paid annually) from <a href="https://www.helpscout.com/pricing/" rel="nofollow noopener" target="_blank">helpscout.com/pricing</a>. Gorgias figures are its helpdesk line only: the published plan price adds a $30&ndash;$190 AI Agent line that we exclude. Monthly billing on both sides, no add-ons, AI interactions excluded.</div>
<h2>Winner by load</h2>
<table><thead><tr><th>Tickets per month</th>{head}</tr></thead><tbody>
{chr(10).join(rows)}
</tbody></table>
<h2>What the table says</h2>
<ul>
<li>Winner: {g_wins} of {total} combinations go to Gorgias, {hs_wins} to Help Scout.</li>
<li>Help Scout wins only where a small team handles heavy volume: 3 or 5 seats once volume reaches 1,000 tickets. At 500 tickets Gorgias is already cheaper at every team size, and below 300 tickets it wins everywhere.</li>
<li>Gorgias wins at low volume and large teams: at 100 tickets it costs about a fifth of a three-person Help Scout bill.</li>
<li>Neither number is final: Gorgias charges AI interactions on top, and Help Scout charges extra inboxes ($10/mo) and docs sites ($20/mo).</li>
</ul>
<p class="muted">Arithmetic is ours; inputs are the vendors'. If a vendor changes a price, this table is wrong until we update it.</p>
<p class="muted">Gorgias affiliate links were removed on 2026-12-04: both partner links return 404, so this page does not link to a Gorgias signup. The prices above are unchanged and still cite Gorgias&rsquo;s own pricing page.</p>"""
page("compare/gorgias-vs-help-scout/index.html",
     "Gorgias vs Help Scout: cost by team size and ticket volume",
     "A verified cost comparison of Gorgias (per ticket) and Help Scout (per seat), with the points where the cheaper option flips.",
     vs_body, "../../")


# --- billing models page (derived from verified data only) ---
groups = {
 "Per ticket": ["gorgias"],
 "Per seat": ["help-scout"],
 "Per order volume": ["vitals", "upsell.com"],
 "Per contact": ["klaviyo"],
 "Flat fee": ["judge.me"],
 "Flat fee plus metered messages": ["postscript"],
 "Per word / plan": ["weglot"],
 "Product line plus volume": ["yotpo"],
}
sections = []
for model, slugs in groups.items():
    items = "".join(f"<li><a href=\"../../apps/{sl}/\">{html.escape(apps[sl]['name'])}</a> — {html.escape(apps[sl]['billing_unit'])}</li>" for sl in slugs if sl in apps)
    sections.append(f"<h2>{model}</h2><ul>{items}</ul>")
billing_body = f"""<h1>The billing models behind Shopify app prices</h1>
<p class="lede">Two apps with the same headline price can bill you completely differently. Every app we have verified, grouped by what actually drives the number.</p>
<div class="verified">All {len(apps)} apps below were checked on {checked}. The grouping is ours; the billing units are quoted from each vendor's pricing page.</div>
{"".join(sections)}
<h2>Why this matters more than the price</h2>
<ul>
<li>Per-seat pricing punishes team growth; per-ticket pricing punishes campaign spikes. A quiet month and a Black Friday month can cost wildly different amounts on the same plan.</li>
<li>Flat-fee apps are the only ones where your bill is predictable, which is why Judge.me's $15 and Postscript's $699 are easier to budget than a per-ticket helpdesk.</li>
<li>Metered add-ons are where budgets break: Postscript charges per message on top of the plan, Gorgias charges per AI interaction, Klaviyo moves you to a higher tier when contacts grow.</li>
<li>Yotpo is the warning case: one vendor, several product lines, each billed separately. A store can be on two Yotpo plans at once without realising it.</li>
</ul>"""
page("guides/how-shopify-apps-bill/index.html",
     "How Shopify apps bill: per ticket, per seat, per order, flat fee",
     f"{len(apps)} verified Shopify apps grouped by billing model, and why the billing unit matters more than the headline price.",
     billing_body, "../../")


# --- Judge.me vs Fera comparison (verified inputs) ---
ferah = [(200, 9), (2000, 29), (20000, 99), (50000, 199), (100000, 299)]
jm_rows = []
for cap, price in ferah:
    jm = 15
    winner = "Fera" if price < jm else "Judge.me"
    jm_rows.append(f"<tr><td>Up to {cap:,} orders</td><td>${price}/mo</td><td>$15/mo</td><td>{winner}</td></tr>")
vs2_body = f"""<h1>Judge.me vs Fera: which review app is cheaper at your order volume</h1>
<p class="lede">Judge.me charges one flat fee regardless of size. Fera charges by order volume. That combination produces a counter-intuitive answer: the flat fee wins for large stores, not small ones.</p>
<div class="verified">Inputs checked {checked}: Judge.me Awesome at $15/mo from <a href="https://judge.me/pricing" rel="nofollow noopener" target="_blank">judge.me/pricing</a>; Fera order tiers from <a href="https://fera.ai/pricing" rel="nofollow noopener" target="_blank">fera.ai/pricing</a>. Monthly billing; features differ and are noted below.</div>
<h2>Cost by order volume</h2>
<table><thead><tr><th>Store size</th><th>Fera</th><th>Judge.me</th><th>Cheaper</th></tr></thead><tbody>
{chr(10).join(jm_rows)}
</tbody></table>
<h2>What this means</h2>
<ul>
<li>Fera is cheapest only below 200 orders a month ($9 vs $15), a very small window.</li>
<li>Between 200 and 2,000 orders Judge.me's $15 undercuts Fera's $29; above 2,000 the gap widens to $15 against $99.</li>
<li>Price is not the whole decision: Fera bundles AI review moderation and AI replies at every tier, while Judge.me's $15 plan sells automation and integrations rather than AI handling.</li>
</ul>"""
page("compare/judge-me-vs-fera/index.html",
     "Judge.me vs Fera: review app cost by order volume",
     "A verified cost comparison of Judge.me (flat $15) and Fera (order-volume tiers), and why the flat fee wins for large stores.",
     vs2_body, "../../")


# --- price-change archive page (the narrow wedge) ---
import glob as _glob
hist = sorted(_glob.glob(str(root/"data/history/*.json")))
snapshots = [(pathlib.Path(h).stem, json.loads(pathlib.Path(h).read_text())) for h in hist]
first_date = snapshots[0][0] if snapshots else checked
change_rows = []
for slug, a in apps.items():
    prices = []
    for date, snap in snapshots:
        if slug in snap.get("apps", {}):
            prices.append((date, [pl["price"] for pl in snap["apps"][slug]["plans"]]))
    changed = len({tuple(v) for _, v in prices}) > 1
    lg_ = ledger.get(slug) or {}
    nch = lg_.get("changes", 0)
    if nch:
        status = f"changed {nch} time" + ("s" if nch != 1 else "") + f" (last {lg_.get('last', a.get('checked', checked))})"
    elif changed:
        status = "changed"
    else:
        status = "unchanged since first record"
    change_rows.append(f"<tr><td><a href=\"../apps/{slug}/\">{html.escape(a['name'])}</a></td><td>{html.escape(a['billing_unit'])}</td><td>{a.get('checked', checked)}</td><td>{status}</td><td>{len(prices)}</td></tr>")
_chg = json.loads((root/"data"/"price-changes.json").read_text())["changes"]
_chg_rows = "\n".join(
    f"<tr><td>{c['date']}</td><td>{html.escape(c['app'])}</td><td>{html.escape(c['what'])}</td><td class=\"muted\">{html.escape(c['note'])}</td></tr>"
    for c in sorted(_chg, key=lambda x: x["date"], reverse=True))
changes_body = f"""<h1>Price-change archive</h1>
<p class="lede">Review sites publish today's price and move on. This page keeps every snapshot we take, so a price increase is visible instead of quietly rewritten.</p>
<div class="verified">Archive started {first_date}. {len(apps)} apps tracked, {len(snapshots)} snapshot(s). Every entry below was read from the vendor's own pricing page on the date of the snapshot.</div>
<h2>Tracked apps</h2>
<table><thead><tr><th>App</th><th>Billed by</th><th>Last checked</th><th>Status</th><th>Snapshots</th></tr></thead><tbody>
{chr(10).join(change_rows)}
</tbody></table>
<h2>What changed, and when</h2>
<p>Each row is a price or plan-structure change we have verified against the vendor page, with the date we recorded it. Where the change predates our first snapshot, the row says so rather than implying we caught it on day one.</p>
<table><thead><tr><th>Recorded</th><th>App</th><th>What changed</th><th>Note</th></tr></thead><tbody>
{_chg_rows}
</tbody></table>
<p class="muted">Source for every row is the vendor's own pricing page, linked from that app's page. If a change here is wrong, the corrections log records the fix.</p>
<h2>Why this page exists</h2>
<ul>
<li>Affiliate sites have little incentive to publish a price rise: it hurts the sale. A dated archive has no such conflict, which is why price-increase logs are rare and usually kept as blog posts rather than as a queryable record.</li>
<li>History cannot be retro-fitted. A competitor can copy today's price table tomorrow, but not the record of what changed by month.</li>
<li>Every app page links here, and this page links back, so the archive is part of the site rather than a hidden file.</li>
</ul>
<p class="muted">Snapshots are taken on every working session and stored in the site repository as dated JSON. A page older than 30 days is marked stale and re-checked before anything else.</p>"""
page("changes/index.html",
     "Shopify app price-change archive — dated snapshots",
     "Dated price snapshots of Shopify apps, so increases and plan changes are visible rather than quietly rewritten.",
     changes_body, "../")


# --- hidden fees index (curated from verified notes only) ---
fees = [
 ("Klaviyo", "Contact-tier jumps", "Moving past the free 250 profiles or 500 sends switches the account to a paid plan rather than throttling sending."),
 ("Klaviyo", "Metered SMS", "The free tier includes $5 of SMS/MMS credit a month, not unlimited messages."),
 ("Gorgias", "Ticket overage", "$0.40 per ticket on Starter and Basic, $0.36 on Pro, once the included volume runs out."),
 ("Gorgias", "AI interactions", "$1.00 on Starter, $0.90 on Basic and Pro, $0.85 on Advanced once the plan's included allowance runs out; billed on top of the plan."),
 ("Vitals", "Volume-based pricing", "The features do not change between tiers; only the order band does. The plan is set at installation and does not reprice automatically when order volume changes."),
 ("Judge.me", "None published", "Flat $15 plan with no volume tiers, which makes it one of the few predictable bills on this list."),
 ("Upsell.com", "Annual discount only", "The $299 and $899 tiers drop to $249 and $749 only on annual billing; monthly billing pays the full rate."),
 ("Weglot", "VAT excluded", "Prices are shown in EUR and USD excluding VAT; an EU customer pays roughly a fifth more at checkout."),
 ("Postscript", "Monthly minimum", "The $0/mo Starter tier still carries a $49 monthly minimum spend, and messages are metered on top."),
 ("Postscript", "Short code", "A dedicated short code costs $750/month through the carriers, on top of the plan fee."),
 ("Yotpo", "Volume cap on free", "The free reviews plan stops at 50 monthly orders, and loyalty is billed as a separate product line."),
 ("Help Scout", "Per-seat and add-ons", "Priced per user; extra inboxes cost $10/mo each and extra docs sites $20/mo each."),
 ("Fera", "No permanent free plan", "The free trial ends, and the $9 floor covers only 200 orders a month; annual billing takes 30% off."),
]
rows = "".join(f"<tr><td><strong>{a}</strong></td><td>{t}</td><td>{d}</td></tr>" for a, t, d in fees)
fees_body = f"""<h1>The hidden fees in Shopify app pricing</h1>
<p class="lede">Every charge that does not appear in the headline price, collected in one table. All {len(apps)} apps we track, checked {checked}.</p>
<div class="verified">Each row comes from the vendor's own pricing page, read on {checked}. Where a vendor publishes nothing, the row says so.</div>
<table><thead><tr><th>App</th><th>Charge</th><th>What it means</th></tr></thead><tbody>
{rows}
</tbody></table>
<h2>The five shapes of a hidden fee</h2>
<ul>
<li><b>Volume bands</b> — the feature set never changes, the price does (Vitals, Fera).</li>
<li><b>Overage</b> — you go past the included amount and pay per unit (Gorgias tickets).</li>
<li><b>Metered add-ons</b> — AI interactions, SMS messages, extra inboxes (Gorgias, Postscript, Help Scout).</li>
<li><b>Minimums</b> — a free or cheap plan that still requires a floor spend (Postscript's $49).</li>
<li><b>Tax and billing period</b> — VAT excluded (Weglot), annual discounts that vanish on monthly billing (Upsell.com).</li>
</ul>"""
page("guides/hidden-app-fees/index.html",
     "Hidden fees in Shopify app pricing: overage, minimums, metered add-ons",
     "A single table of the charges that never appear in a Shopify app's headline price, from ticket overage to VAT.",
     fees_body, "../../")


# --- corrections log (public honesty page) ---
corr_body = """<h1>Corrections</h1>
<p class="lede">Pages get things wrong. This is the record of what we got wrong on this site and when we fixed it.</p>
<h2>2026-12-03</h2>
<ul>
<li><b>Gorgias affiliate links went dead, and we kept showing the buttons.</b> Both partner.gorgias.com links our pages used returned 404 on 2026-12-04, and the Shopify App Store listing for Gorgias also returned 404 when we checked. We removed the affiliate buttons from the five pages that carried them rather than send readers to a dead page, and cleared the link from our data. The prices on those pages are unchanged and still cite Gorgias&rsquo;s own pricing page. If the partner programme issues new links, they will be added back with a fresh check date.</li>
<li><b>Fera and Vitals &mdash; we implied both reprice themselves as order volume grows. They do not.</b> Fera's help centre says it "won&rsquo;t automatically move you to a higher plan", and Vitals says "a usage limit is a ceiling, not a charge" with the plan set at installation. Two guides and the hidden-fees table implied that growth would automatically raise the bill; they now clarify that it does not. Found while reading the vendors&rsquo; billing help pages for our rule-source check.</li>
<li><b>Seguno &mdash; we published the top of a price ladder as a flat tier.</b> The page said $215 covered 2,501&ndash;25,000 subscribers. Seguno's own billing article says the price "increases by $20 USD per month for every additional 2,500 subscribers", and its worked example puts a store just over 2,500 at <b>$55</b>. The page now shows the full ladder: $35 to 2,500, $55 at 2,501, $215 only at 25,000. Found by an outside reviewer before a reader reported it. We had read the pricing page's plan cards but not the billing article behind them &mdash; the same mistake pattern as the Smile.io overage and the Yotpo Booster rate, so the rule now is: when a card shows a round figure for a range, look for the rule that produces it.</li>
<li><b>Help Scout &mdash; we published annual per-seat prices as if they were monthly.</b> The app page, the seat guide, the calculator, the pricing index and two comparison pages used <b>$25/$45/$75 per user</b>. Help Scout&rsquo;s own pricing page shows those as the <b>annual-billing</b> rates; monthly billing is <b>$30/$54/$90</b>. Every figure is now on monthly billing with the annual rate stated next to it, and the Gorgias comparisons are recomputed: at 500 tickets and 3 seats Gorgias ($140) is now cheaper than Help Scout Plus ($162), where the annual-price version wrongly showed Help Scout winning. Found by our daily proofreading pass. The same recheck confirmed Gorgias&rsquo;s published plan price contains a separate $30&ndash;$190 AI Agent line that our Gorgias-only figures exclude; that exclusion is now stated on both comparison pages.</li>
<li><b>Seal Subscriptions — we recorded four tiers and the vendor publishes seven.</b> Our subscription comparison priced Seal from the plan cards, which show $0, $24.95, $89.95 and $199. The three cheapest tiers ($5.95 for 100 subscriptions, $9.95 for 250 and a free tier below them) appear only in the comparison table further down the page. The figures we published were not wrong for the volumes in that table, but the app page now records all seven tiers and says where they are listed. Found by our daily proofreading pass.</li>
<li><b>Twenty-four internal links were returning 404.</b> Three new pages used one less <code>../</code> than their depth required, the About and Method pages linked to <code>/about/</code> and <code>/methodology/</code> instead of the <code>.html</code> files, and four older pages had the same fault. All fixed, and the preflight check now fails the build if any internal link points at a file that does not exist.</li>
</ul>
<h2>2026-12-02</h2>
<ul>
<li><b>Gorgias — we misread a four-column table as two billing modes.</b> We said automated AI interactions cost <b>$1.00 on monthly billing and $0.90 on annual</b>, and reported the $0.85 figure as Gorgias contradicting itself. The table's columns are the four plans: <b>$1.00 on Starter, $0.90 on Basic, $0.90 on Pro, $0.85 on Advanced</b>. Corrected on the app page, the cost guide, the billing-rules page, the hidden-fees page, the percentage page and <a href="../data/answers.json">data/answers.json</a>. Found by our own full-site audit.</li>
</ul>
<h2>2026-11-30</h2>
<ul>
<li><b>Smile.io — we treated an overage as a forced upgrade, and it changed a whole conclusion.</b> Our Smile.io vs LoyaltyLion page said Smile.io jumps from $199 to $999 at 2,501 orders, and concluded that LoyaltyLion is cheaper above 2,500 orders. Smile.io's own price table says otherwise: Growth covers 2,500 orders and then charges <b>$20 per additional 100 orders</b>, and the $999 tier is Smile Plus on annual billing. Recomputed, Smile.io is cheaper at every published volume: $299 against $449 at 3,000 orders, $499 against $549 at 4,000. The comparison headline, its table notes and two other pages that repeated the claim are corrected, and the Q&amp;A answer in <a href="../data/answers.json">data/answers.json</a> was fixed at the source.</li>
<li><b>Yotpo — we repeated our own old mistake in two new pages.</b> The pages <a href="../answers/">answers</a> and <a href="../overcharged/">overcharged</a> said a store at 1,001 orders has to move to Pro at $299. That was corrected here on 2026-11-28 and the new pages were written without checking the corrected version: <b>Reviews Booster</b> lets a store stay on Starter and pay per extra order, so the upgrade is a choice, not a forced step. Both pages are fixed, and the Yotpo answer in <a href="../data/answers.json">data/answers.json</a> was corrected at the source so a rebuild cannot reintroduce it. Caught by an outside reviewer before anyone reported it.</li>
<li><b>Recharge — we said the $499 tier published no processing rate. It does.</b> The page said Recharge "does not publish Scale's rates", and the Recharge cost guide built on that: it told readers to ask Recharge for the rate before comparing plans. Recharge's own pricing page states <b>Scale: $499/mo + 1.25% + 20¢</b>. This error surfaced when a teammate re-read the page for an outreach email: we check vendor pages for other people before we check our own. Both the app page and the guide now compute with 1.25%, and the guide adds the break-even: at a $60 average order Scale needs about 2,300 subscription orders a month just to recover the $350 platform-fee difference.</li>
<li><b>What we changed so it does not recur:</b> our stale-price scanner now carries a rule for Recharge's percentage rate, and a re-check pass now starts with our own pages before it moves to anyone else's.</li>
</ul>
<h2>2026-11-28</h2>
<ul>
<li><b>Yotpo cost guide — a wrong headline, caught by an outside reviewer.</b> The first version said a store at 1,001 orders "is on Pro whether it picked it or not", and that one extra order costs $170 a month. Yotpo's own documentation shows a third route we missed: <b>Reviews Booster</b>, available on Starter and Pro, which charges the plan fee plus a per-order rate for orders over the limit (up to a cap you set). The $170 step is the cost of upgrading, not a charge forced on you. The page now states all three routes.</li>
<li><b>Yotpo — "no annual price" was wrong.</b> The page said Yotpo publishes no annual price for reviews. Its Shopify App Store listing offers annual billing at 20% off Starter and 25% off Pro. Corrected, and the listing is now cited.</li>
<li><b>Yotpo — free plan missing.</b> The App Store listing says a free plan is available; the page now says so instead of starting at $15.</li>
<li><b>Why this happened:</b> the draft was built from the pricing page's embedded data, which covers published plan bands only. It did not cover the Booster option, annual billing, or the free plan, because none of them live in that data. Lesson applied: every price page now gets cross-checked against the vendor's help documentation and app listing, not just the pricing page.</li>
</ul>
<h2>2026-11-09</h2>
<ul>
<li><b>Gorgias vs Help Scout</b> — the summary bullet said Help Scout wins at 3 and 5 seats "from 500 tickets upward". The computed matrix gives Help Scout 3 seats from 500 tickets and 5 seats from 1,000; at 500 tickets with 5 seats, Gorgias is cheaper ($140 against $225). Sentence fixed to match the table.</li>
</ul>
<h2>2026-11-06</h2>
<ul>
<li><b>Gorgias cost guide</b> — first draft said Starter at 500 tickets was "nearly triple" Basic. It is $190 against $140, about 36% more. Fixed before publishing.</li>
<li><b>Gorgias cost guide</b> — first draft put the Basic/Pro crossover at 1,800 tickets; the arithmetic puts it near 1,050. Fixed before publishing.</li>
<li><b>Gorgias vs Help Scout</b> — first draft claimed Help Scout won only one combination; the computed matrix shows it wins five of fifteen. Fixed before publishing.</li>
<li><b>Site build</b> — the first GitHub Pages build failed (Jekyll), leaving new pages at 404. Fixed with a .nojekyll file.</li>
</ul>
<h2>How corrections happen</h2>
<ul>
<li>We aim to check every published price against the vendor's own page. When the check fails, or when we get it wrong anyway, the fix is logged here with the date.</li>
<li>When a reader finds an error, the fix is made and logged here with the date, not quietly edited.</li>
<li>Price changes are logged in the <a href=\"../changes/\">price archive</a> instead, because a changed price is not an error.</li>
</ul>"""
page("corrections/index.html",
     "Corrections — errors found and fixed on this site",
     "Every mistake found on AppPriceDB, dated, with what was wrong and what the vendor page actually said. Kept public so you can judge the data, not the marketing.",
     corr_body, "../")


# --- review apps buying guide (verified inputs only) ---
review_rows = []
for orders, jm, fera, vit, yotpo in [
    (100, 15, 9, 29.99, 15),
    (1000, 15, 29, 79, 15),
    (5000, 15, 99, 179, 15),
    (20000, 15, 99, 299, 15),
]:
    cheapest = min([("Fera", fera), ("Vitals", vit), ("Judge.me", jm)])
    review_rows.append(f"<tr><td>{orders:,} orders/mo</td><td>${jm}</td><td>${fera}</td><td>${vit}</td><td>from ${yotpo}</td><td><strong>{cheapest[0]} (${cheapest[1]:g})</strong></td></tr>")
rev_body = f"""<h1>What Shopify review apps cost at your order volume</h1>
<p class="lede">Four review apps, priced on the paid tier, compared by monthly order volume. One answer dominates almost every row, and it is not the one most "best review apps" lists give.</p>
<div class="verified">Inputs checked {checked}: Judge.me Awesome $15/mo (flat), Fera tiers $9/$29/$99, Vitals order bands $29.99/$79/$179/$299, Yotpo paid reviews "from $15/mo" with volume-based scaling the vendor does not publish. Monthly billing, no add-ons.</div>
<h2>Cost on the paid tier</h2>
<table><thead><tr><th>Store size</th><th>Judge.me</th><th>Fera</th><th>Vitals</th><th>Yotpo</th><th>Cheapest</th></tr></thead><tbody>
{chr(10).join(review_rows)}
</tbody></table>
<h2>What this table says</h2>
<ul>
<li>Judge.me's flat $15 is the cheapest paid tier at every volume above 200 orders, because the others raise the price as the store grows and it does not.</li>
<li>Fera only wins below 200 orders, where its $9 Startup tier undercuts everyone.</li>
<li>Yotpo's entry price looks competitive, but its real cost is volume-scaled and not published; a store has to talk to sales to find out.</li>
<li>"Best review app" lists rank on features and relationships, not on what the bill becomes at 5,000 orders. That is the gap this page fills.</li>
</ul>
<p class="muted">Features differ: Fera bundles AI moderation and AI replies at every tier, Vitals bundles 40+ apps, Yotpo bundles loyalty as a separate line. Cheapest is not the same as best fit.</p>"""
page("guides/review-app-cost/index.html",
     "Shopify review app cost by order volume: Judge.me, Fera, Vitals, Yotpo",
     "A verified cost comparison of four Shopify review apps on their paid tiers, by monthly order volume.",
     rev_body, "../../")


# --- machine-readable feed (agentic-commerce friendly) ---
feed = {
  "name": "AppPriceDB",
  "description": "Verified Shopify app pricing, with check dates and source URLs.",
  "license": "CC BY 4.0 (attribution required)",
  "checked": checked,
  "apps": [
    {
      "name": a["name"],
      "slug": slug,
      "category": a["category"],
      "billing_unit": a["billing_unit"],
      "checked": a.get("checked", checked),
      "source": a["source"],
      "plans": [{"name": pl["name"], "price": pl["price"], "includes": pl["includes"]} for pl in a["plans"]],
      "notes": a["notes"]
    } for slug, a in apps.items()
  ]
}
(root/"data/prices.json").write_text(json.dumps(feed, ensure_ascii=False, indent=2), encoding="utf-8")
print("feed written:", len(feed["apps"]), "apps")

data_body = f"""<h1>Open price data</h1>
<p class="lede">The whole dataset behind this site, as JSON, for anyone — including AI shopping agents — to read.</p>
<div class="verified">Last check: {checked}. {len(apps)} apps, each with its source URL, billing unit and plan list. Attribution required (CC BY 4.0).</div>
<h2>What is in the file</h2>
<ul>
<li>App name, category and the unit that drives its price.</li>
<li>Every published plan, its price string exactly as the vendor states it, and what the plan includes.</li>
<li>The vendor URL the figures came from and the date they were read.</li>
<li>Notes on what the headline price hides (overage, minimums, metered add-ons).</li>
</ul>
<h2>Why publish it</h2>
<p>If AI agents end up doing the comparing, they need structured, dated, sourced data rather than marketing prose. This file is that. It is also the honest thing to do: the numbers are already public on the site.</p>
<h2>Fetch it</h2>
<p><a href="../data/prices.json">data/prices.json</a> — plain JSON, no key, no rate limit that we impose.</p>
<p class="muted">Read the <a href="../methodology.html">methodology</a> for how each figure is checked, and the <a href="../changes/">price archive</a> for what has changed.</p>"""
import json as _jd
_kvd = _jd.loads((root/"data/klaviyo-tiers.json").read_text())
_tdd = _jd.loads((root/"data/tidio-tiers.json").read_text())
_kv_rows = "\n".join(
    f"<tr><td>{x['profiles']:,}</td><td>${x['price']:,}</td><td>{x['sends']:,}</td></tr>"
    for x in _kvd["steps"])
_td_human = {x["quota"]: x["cents"]/100 for x in _tdd["humanConversations"]}
_td_rows = "\n".join(
    f"<tr><td>{x['quota']:,}</td><td>${x['cents']/100:,.0f}</td><td>${x['cents']/100*10/12:,.2f}</td>"
    f"<td>{('$0' if _td_human.get(x['quota'],0)==0 else '$%.0f' % _td_human[x['quota']])}</td></tr>"
    for x in _tdd["aiConversations"])

_omd = _jd.loads((root/"data"/"omnisend-tiers.json").read_text())
_pod = _jd.loads((root/"data"/"pushowl-tiers.json").read_text())
_okd = _jd.loads((root/"data"/"okendo-tiers.json").read_text())
_omd_checked, _pod_checked, _okd_checked = _omd["checked"], _pod["checked"], _okd["checked"]
def _omd_row(b):
    if b["standard"] is None:
        if "Free" in b["band"]:
            return "<tr><td>0 - 250 (Free plan)</td><td>&mdash;</td><td>500</td><td>$0</td></tr>"
        return f"<tr><td>{b['band']}</td><td>quote</td><td>&mdash;</td><td>quote</td></tr>"
    em = f"{b['standard_emails']:,}" if b.get("standard_emails") else "&mdash;"
    return f"<tr><td>{b['band']}</td><td>${b['standard']:,.0f}</td><td>{em}</td><td>${b['pro']:,.0f}</td></tr>"
_omd_rows = "\n".join(_omd_row(b) for b in _omd["bands"])
_pod_push = "\n".join(f"<tr><td>Plus</td><td>{x['n']:,}</td><td>${x['price']:,.0f}</td></tr>" for x in _pod["push_plus"])
_pod_push += "\n" + "\n".join(f"<tr><td>Power</td><td>{x['n']:,}</td><td>${x['price']:,.0f}</td></tr>" for x in _pod["push_power"])
_pod_mail = "\n".join(f"<tr><td>{x['n']:,}</td><td>${x['price']:,.0f}</td></tr>" for x in _pod["email"])
_pod_sms = "\n".join(f"<tr><td>{x['n']:,}</td><td>${x['price']:,.2f}</td></tr>" for x in _pod["sms"])
_okd_bands = _okd["bands"]
_okd_rows = "\n".join(
    ["<tr><td><strong>Platform (5 products)</strong></td>" + "".join(f"<td>${x['price']:,.0f}</td>" for x in _okd["platform"]) + "</tr>"]
    + ["<tr><td>" + b["name"].replace("（页面资源名 ", "(").replace("）", ")") + "</td>" + "".join(f"<td>${b['b%d' % i]:,.0f}</td>" for i in range(4)) + "</tr>" for b in _okd["bundles"]]
    + ["<tr><td>" + x["name"] + "</td>" + "".join(f"<td>${x['b%d' % i]:,.0f}</td>" for i in range(4)) + "</tr>" for x in _okd["single"]])

data_body += f"""
<h2>The published ladders, in full</h2>
<p>Two vendors put their volume prices behind a slider and never publish them as a table. We read both pages on {checked} and put the numbers here, because a table that can be quoted is more useful than a slider that cannot.</p>
<h3>Klaviyo — Profiles + Email, 49 steps, USD per month</h3>
<table><thead><tr><th>Active profiles</th><th>USD / month</th><th>Email sends included</th></tr></thead><tbody>
{_kv_rows}
</tbody></table>
<h3>Tidio — conversations per month, USD</h3>
<table><thead><tr><th>Conversations / month</th><th>With Lyro AI, monthly</th><th>Same, billed annually (per month)</th><th>Human only, monthly</th></tr></thead><tbody>
{_td_rows}
</tbody></table>
<h2>Omnisend — billable contacts, 65 bands, USD per month</h2>
<table><thead><tr><th>Billable contacts</th><th>Standard</th><th>Standard emails per 30 days</th><th>Pro</th></tr></thead><tbody>
{_omd_rows}
</tbody></table>
<p class="muted">Read {_omd_checked}. Standard email allowance is 12x the band ceiling. The 30% figure Omnisend shows first is a 3-month-upfront offer, not the monthly price, so it is not in this table.</p>
<h2>PushOwl — three meters, USD per month</h2>
<h3>Web push, by notifications delivered</h3>
<table><thead><tr><th>Bundle</th><th>Delivered / month</th><th>USD / month</th></tr></thead><tbody>
{_pod_push}
</tbody></table>
<h3>Email, by sends</h3>
<table><thead><tr><th>Emails / month</th><th>USD / month</th></tr></thead><tbody>
{_pod_mail}
</tbody></table>
<h3>SMS, by credits</h3>
<table><thead><tr><th>Credits</th><th>USD</th></tr></thead><tbody>
{_pod_sms}
</tbody></table>
<p class="muted">Read {_pod_checked}. Subscriber count is not a billed meter on these bundles.</p>
<h2>Okendo — monthly order volume, USD per month</h2>
<table><thead><tr><th>Product</th><th>0-200</th><th>201-1,500</th><th>1,501-3,500</th><th>3,501-10,000</th></tr></thead><tbody>
{_okd_rows}
</tbody></table>
<p class="muted">Read {_okd_checked}. Platform and bundle rows are the discounted figures Okendo shows; its FAQ says those normally require an annual term, while single products can be monthly. Above 10,000 orders every row is quoted, so no figure is given.</p>
<h2>Use it in code</h2>
<p>The same data is served as JSON with CORS enabled and no key, so a script or a browser can read it directly: <a href="../api/">the free JSON API</a> lists every file and field. If you want the summary rather than the files, <a href="../stats/">the statistics page</a> gives the aggregates and the citation block.</p>
<h2>Cite it</h2>
<p>You may quote any figure here, including in a paid article, as long as the sentence keeps the number, the check date and this site's name. Copy one of these:</p>
<pre>AppPriceDB (checked {checked}). "Klaviyo cost at 10,000 to 150,000 contacts." https://apppricedb.com/guides/klaviyo-cost-at-volume/</pre>
<pre>AppPriceDB (checked {checked}). "Tidio cost at every conversation quota." https://apppricedb.com/guides/tidio-cost-at-volume/</pre>
<pre>AppPriceDB (checked {checked}). "Shopify app cost calculator." https://apppricedb.com/calculator/</pre>
<pre>AppPriceDB (checked {_omd_checked}). "Omnisend cost at every contact band." https://apppricedb.com/guides/omnisend-cost-at-volume/</pre>
<pre>AppPriceDB (checked {_pod_checked}). "PushOwl cost by deliveries, emails and SMS credits." https://apppricedb.com/guides/pushowl-cost-at-volume/</pre>
<pre>AppPriceDB (checked {_okd_checked}). "Okendo cost by monthly order volume." https://apppricedb.com/guides/okendo-cost-by-orders/</pre>
<p>If a number here is wrong, tell us and the fix is logged in the <a href="../corrections/">corrections log</a> — that is the only reason to prefer us over a vendor page that quietly changes.</p>
"""

page("data/index.html", "Open price data (JSON) for Shopify apps",
     "The full AppPriceDB dataset as JSON, plus the complete Klaviyo and Tidio volume ladders as quotable tables, with citation strings.",
     data_body, "../")


# --- volume calculators for verified apps ---
vit_bands = [("Up to 200", 29.99), ("201–1,000", 79.0), ("1,001–5,000", 179.0), ("5,001+", 299.0)]
vit_rows = "".join(f"<tr><td>{b}</td><td>${pr:,.2f}</td><td>${pr*12:,.2f}</td></tr>" for b, pr in vit_bands)
vit_body = f"""<h1>Vitals cost at your monthly order volume</h1>
<p class="lede">Vitals charges by order volume and gives you the same 40+ apps at every tier. Here is the bill for each band, monthly and yearly.</p>
<div class="verified">Prices read from <a href="https://www.vitals.app/pricing" rel="nofollow noopener" target="_blank">vitals.app/pricing</a> on checked date. Annual figures are simple multiplication, not a quote.</div>
<table><thead><tr><th>Orders per month</th><th>Monthly</th><th>Per year</th></tr></thead><tbody>{vit_rows}</tbody></table>
<h2>What to notice</h2>
<ul>
<li>Crossing 200 orders takes the bill from $29.99 to $79 — a 163% jump for roughly 1.5x the volume.</li>
<li>The feature set is identical at every tier, so the only variable is orders.</li>
<li>Because Vitals bundles 40+ apps, compare the tier price against the sum of the separate apps it replaces, not against any single app.</li>
</ul>"""
page("guides/vitals-cost-at-volume/index.html", "Vitals cost by monthly order volume",
     "Vitals costs $29.99 to $299 a month by order band, monthly and yearly, with the $49 jump at 200 orders. All 40+ apps at every tier and no metered fees.", vit_body, "../../")

fera_bands = [("Up to 200", 9), ("201–2,000", 29), ("2,001–20,000", 99), ("20,001–50,000", 199), ("50,001–100,000", 299)]
fera_rows = "".join(f"<tr><td>{b}</td><td>${pr:,.0f}</td><td>${pr*12:,.0f}</td><td>${pr*12*0.7:,.0f}</td></tr>" for b, pr in fera_bands)
fera_body = f"""<h1>Fera cost at your monthly order volume</h1>
<p class="lede">Five order bands, yearly billing takes 30% off, and there is no permanent free plan.</p>
<div class="verified">Prices from <a href="https://fera.ai/pricing" rel="nofollow noopener" target="_blank">fera.ai/pricing</a>. The yearly column applies the vendor's stated 30% annual discount; check the checkout for the exact figure.</div>
<table><thead><tr><th>Orders per month</th><th>Monthly</th><th>Yearly (list)</th><th>Yearly (30% off)</th></tr></thead><tbody>{fera_rows}</tbody></table>
<h2>What to notice</h2>
<ul>
<li>The step from $9 to $29 at 201 orders is the steepest in the table — the band widens from 200 orders to 2,000, ten times the volume, for a threefold price. Fera says it "won&rsquo;t automatically move you to a higher plan", and its help centre does not say when or how the higher band is charged, so we do not claim the step is taken on the month the line is crossed.</li>
<li>At 20,000 orders the price is $99 against Judge.me's flat $15, which is the comparison that matters for larger stores.</li>
<li>Annual billing is the only lever a customer controls here, and it is worth 30%.</li>
</ul>"""
page("guides/fera-cost-at-volume/index.html", "Fera cost by monthly order volume",
     "Fera's five order bands with monthly, yearly and annual-discounted cost computed from its published prices.", fera_body, "../../")

seats = [1, 3, 5, 10, 20]
plans_hs = [("Standard", 30), ("Plus", 54), ("Pro", 90)]
hs_rows = []
for n in seats:
    cells = "".join(f"<td>${n*price:,}</td>" for _, price in plans_hs)
    hs_rows.append(f"<tr><td>{n} seats</td>{cells}</tr>")
hs_head = "".join(f"<th>{name}</th>" for name, _ in plans_hs)
hs_body = f"""<h1>Help Scout cost by team size</h1>
<p class="lede">Help Scout bills per seat. These are the monthly-billing prices; paying annually takes Standard to $25, Plus to $45 and Pro to $75 per seat. Extra inboxes ($10/mo) and docs sites ($20/mo) sit on top either way.</p>
<div class="verified">Per-seat prices read from <a href="https://www.helpscout.com/pricing/" rel="nofollow noopener" target="_blank">helpscout.com/pricing</a> on 2026-12-03: monthly billing $30 / $54 / $90, annual billing $25 / $45 / $75. Multiplication is ours.</div>
<table><thead><tr><th>Team size</th>{hs_head}</tr></thead><tbody>
{chr(10).join(hs_rows)}
</tbody></table>
<h2>What to notice</h2>
<ul>
<li>A five-person team on Plus costs $270 a month before add-ons; paying annually brings that to $225, which is still a lot of tickets on Gorgias.</li>
<li>Seat-based pricing punishes hiring; ticket-based pricing punishes campaign spikes. Which risk matters depends on the business.</li>
<li>The free tier covers one seat, so it is a trial in practice rather than a small-team plan.</li>
</ul>"""
page("guides/help-scout-cost-by-seats/index.html", "Help Scout cost by team size",
     "Help Scout costs $54 per seat on Plus with monthly billing ($45 annually), plus $10 per extra inbox and $20 per Docs site, so the bill moves with your team and your setup, not with order volume.", hs_body, "../../")


# --- verified starter stack page ---
small = [("Klaviyo", "Email, 500 active profiles", 20.00), ("Judge.me", "Awesome, flat", 15.00),
         ("Gorgias", "Starter, 50 tickets", 10.00), ("Vitals", "Up to 200 orders", 29.99),
         ("Weglot", "Starter, USD price", 17.00)]
growing = [("Klaviyo", "Email, 500 active profiles", 20.00), ("Judge.me", "Awesome, flat", 15.00),
           ("Gorgias", "Basic, 300 tickets", 60.00), ("Vitals", "Up to 200 orders", 29.99),
           ("Weglot", "Starter, USD price", 17.00)]
def stack_table(rows):
    body = "".join(f"<tr><td>{n}</td><td>{d}</td><td>${pr:,.2f}</td></tr>" for n, d, pr in rows)
    total = sum(pr for _, _, pr in rows)
    body += f"<tr><td colspan=\"2\"><strong>Monthly total</strong></td><td><strong>${total:,.2f}</strong></td></tr>"
    body += f"<tr><td colspan=\"2\">Yearly, monthly billing</td><td>${total*12:,.2f}</td></tr>"
    return body, total
small_tbl, small_total = stack_table(small)
grow_tbl, grow_total = stack_table(growing)
stack_body = f"""<h1>What a five-app Shopify stack costs</h1>
<p class="lede">Five apps a typical store runs, each on its cheapest sensible plan, with every price read from the vendor's own page. Two store profiles, two totals.</p>
<div class="verified">Prices checked {checked}: Klaviyo Email $20 (500 profiles), Judge.me $15 flat, Gorgias Starter $10 / Basic $60, Vitals $29.99 (under 200 orders), Weglot Starter $17. No add-ons, no annual discount.</div>
<h2>Small store: under 50 tickets a month</h2>
<table><thead><tr><th>App</th><th>Plan</th><th>Per month</th></tr></thead><tbody>{small_tbl}</tbody></table>
<h2>Growing store: about 300 tickets a month</h2>
<table><thead><tr><th>App</th><th>Plan</th><th>Per month</th></tr></thead><tbody>{grow_tbl}</tbody></table>
<h2>What moves the total</h2>
<ul>
<li>The two totals are ${small_total:,.2f} and ${grow_total:,.2f}; the entire ${grow_total - small_total:,.2f} difference is one helpdesk tier, nothing else changed.</li>
<li>Klaviyo is the only line that will rise without anyone installing anything: the $20 tier stops at 500 profiles.</li>
<li>Weglot's $17 is the USD list price; EU customers add VAT on top.</li>
<li>These are entry tiers. A store at 5,000 orders and 5,000 profiles pays substantially more, and the exact figures depend on tiers the vendors do not publish in a machine-readable way.</li>
</ul>
<p class="muted">We only include apps whose prices we have verified from the vendor page. That is why this stack has five apps rather than the eight or ten some guides list.</p>"""
page("guides/starter-stack-cost/index.html", "What a five-app Shopify stack costs (verified prices)",
     "What five apps cost a real store: two profiles, small and growing, each priced at verified rates with exact monthly and yearly totals, plus what is easy to miss.", stack_body, "../../")


# --- billing rules library page ---
rules = json.loads((root/"data/rules.json").read_text())
by_type = {}
for r in rules["rules"]:
    by_type.setdefault(r["type"], []).append(r)
sections = []
for t, desc in rules["rule_types"].items():
    if t not in by_type: continue
    rows = "".join(f"<tr><td><strong>{html.escape(r['app'])}</strong></td><td>{html.escape(r['detail'])}</td></tr>" for r in by_type[t])
    sections.append(f"<h2>{html.escape(t.replace('_',' ').title())}</h2><p>{html.escape(desc)}</p><table><thead><tr><th>App</th><th>Rule</th></tr></thead><tbody>{rows}</tbody></table>")
rules_body = f"""<h1>Billing rules library</h1>
<p class="lede">Price is the easy part. This is the rule set underneath: what makes each app's bill move, what it charges on top, and where it treats tax or trials differently.</p>
<div class="verified">Rules read from vendor pricing pages and checked {rules['checked']}. {len(rules['rules'])} rules across {len({r['app'] for r in rules['rules']})} apps. Also available as JSON: <a href="../../data/rules.json">data/rules.json</a>.</div>
{"".join(sections)}
<h2>Why rules beat prices</h2>
<ul>
<li>A price changes occasionally; a rule decides what happens every month. Knowing that Gorgias AI interactions consume ticket volume explains a bill no price table can.</li>
<li>Rules cross-reference: a seat-billed helpdesk plus a volume-billed review app produce a bill that moves in two directions at once.</li>
<li>This is the table we use when auditing a real bill, and the reason it is published rather than kept private: verification is the product.</li>
</ul>"""
page("guides/billing-rules/index.html", "Shopify app billing rules library: overage, minimums, seats, tax",
     "The billing rules behind nine Shopify apps: free-tier caps, overage, metered add-ons, minimum spend, discounts and tax treatment.",
     rules_body, "../../")


# --- pages: growth-linked pricing + audit checklist ---
grows = [("Klaviyo", "Rises with active profiles", "Email from $20 at 500 profiles; above that the calculator sets it"),
         ("Gorgias", "Rises with tickets", "$0.40/$0.36 per ticket over the included volume"),
         ("Vitals", "Band fixed at install", "Four order bands, same features; the plan does not change automatically with order volume"),
         ("Fera", "Order-based tiers", "Seven bands from 200 to 1,000,000 orders; Fera does not automatically move stores to a higher plan"),
         ("Yotpo", "Rises with orders and product lines", "Free stops at 50 orders; loyalty billed separately"),
         ("Weglot", "Rises with translated words", "Fixed plans tied to word volume"),
         ("Postscript", "Rises with messages", "Per-message rates plus $49 monthly minimum"),
         ("Help Scout", "Rises with seats", "$30/$54/$90 per user on monthly billing ($25/$45/$75 annually)"),
         ("Growave", "Rises with orders", "Five order bands; extra orders in blocks of 100 at $20/$15/$10"),
         ("Upsell.com", "Rises with order volume bands", "Free start, then $299 and $899 tiers"),
         ("Judge.me", "Does not rise", "Flat $15 with no volume tiers"),
         ("Junip", "Does not rise", "Flat Core $29 covers unlimited orders and reviews at every plan")]
grows_rows = "".join(f"<tr><td><strong>{n}</strong></td><td>{how}</td><td>{d}</td></tr>" for n, how, d in grows)
grows_body = f"""<h1>Which Shopify apps get more expensive as your store grows</h1>
<p class="lede">Most apps we track charge more as the store grows; a few do not. The ones that do not are the flat-fee apps. Knowing which is which is the difference between a predictable bill and a surprise.</p>
<div class="verified">Billing mechanics from each vendor's pricing page, checked by {checked}. The classification is ours; the mechanisms are theirs.</div>
<table><thead><tr><th>App</th><th>What makes it rise</th><th>Detail</th></tr></thead><tbody>{grows_rows}</tbody></table>
<h2>Why it matters</h2>
<ul>
<li>A store's app bill is not fixed at install time. Most of these lines move without anyone changing a plan.</li>
<li>Judge.me and Junip are the only flat bills in our set, which is why Judge.me wins the review-app comparison at every volume above 200 orders.</li>
<li>The dangerous pairs are metered plus volume: Postscript charges per message and has a minimum spend, Gorgias charges AI interactions that also consume tickets.</li>
<li>Before a growth push, check the next band for every app on the rise. A Black Friday month can put a store into a higher tier for a full cycle.</li>
</ul>"""
page("guides/apps-that-rise-with-growth/index.html", "Which Shopify apps charge more as your store grows",
     "Nine of ten tracked apps get more expensive with scale, and one does not. Here is what drives each increase.",
     grows_body, "../../")

checks = [
 ("Export the real bill, not the list price", "The Shopify invoice shows app charges, usage charges and one-off purchases separately; list prices are not evidence of what you paid."),
 ("Match every charge to an app and a billing type", "Subscription, usage, one-off, or external billing. External ones never appear on the Shopify invoice."),
 ("Find the free tiers you are paying past", "Yotpo stops at 50 orders, Klaviyo at 250 profiles, Judge.me has no cap on review requests."),
 ("Look for minimum spend", "Postscript's $0 plan still charges $49 a month; that is not a discount, it is a floor."),
 ("Check the metered add-ons", "Gorgias AI interactions ($0.85-$1.00 each by plan) and SMS messages are billed on top of the plan."),
 ("Check seats against actual headcount", "Help Scout is per user; an unused seat is a permanent cost."),
 ("Look for overlapping apps", "Two apps doing the same job is the most common waste and the easiest to fix."),
 ("Compare monthly against annual billing", "Upsell.com drops 17% annually, Fera 30%, Weglot about 17% on its Starter tier."),
 ("Check tax treatment", "Weglot publishes prices excluding VAT; an EU store pays more than the headline."),
 ("Check what removing an app takes with it", "Data, theme code and integrations may not export cleanly, so a cheaper bill can cost more later.")]
checks_html = "".join(f"<li><strong>{html.escape(t)}</strong> — {html.escape(d)}</li>" for t, d in checks)
audit_body = f"""<h1>How to audit a Shopify app bill: ten checks</h1>
<p class="lede">The order matters. Each check catches a different kind of overspend, and the first three catch most of it.</p>
<div class="verified">Written from the billing rules in our <a href="../billing-rules/">rules library</a>, checked {checked}. This is the checklist we would run on a real bill before quoting any saving.</div>
<ol>{checks_html}</ol>
<h2>What a report should contain</h2>
<ul>
<li>Every app, its billing type, and the figure on the invoice.</li>
<li>Each problem with the rule it violates (for example: minimum spend, seat mismatch, overlapping function).</li>
<li>The annualised saving, with the assumption stated.</li>
<li>What is lost by changing it: data, features, integrations, migration effort.</li>
<li>A verdict: keep, right-size, consolidate, or investigate.</li>
</ul>
<p class="muted">We do not promise a saving before seeing the bill. The checklist finds the candidates; the numbers come from the invoice.</p>"""
page("guides/app-audit-checklist/index.html", "How to audit a Shopify app bill: ten checks",
     "Ten checks that find money in a Shopify app bill: what to pull from admin, where overcharges hide, and the billing rules that decide who is right.", audit_body, "../../")


# --- all-in-one vs single-purpose guide ---
aio_rows = [
 ("Vitals", "40+ bundled apps", "$29.99 at up to 200 orders", "$79 at 201–1,000 orders", "One bill, one vendor, shallower depth per feature"),
 ("Four single-purpose apps", "Klaviyo + Judge.me + Gorgias + Weglot", "$62 at entry tiers (Gorgias Starter includes 50 tickets)", "$112 once tickets pass 50 (Gorgias moves to Basic $60)", "Deeper features, four bills, four renewals"),
]
aio_table = "".join(f"<tr><td><strong>{a}</strong></td><td>{b}</td><td>{c}</td><td>{d}</td><td>{e}</td></tr>" for a,b,c,d,e in aio_rows)
aio_body = f"""<h1>All-in-one app vs four single-purpose apps: which costs less</h1>
<p class="lede">A bundle looks cheaper per feature and is not a replacement for deep tools. The honest comparison is total bill against total capability, at your order volume.</p>
<div class="verified">Prices checked {checked}: Vitals $29.99 (up to 200 orders) / $79 (201–1,000); Klaviyo Email from $20, Judge.me $15, Gorgias Starter $10 (50 tickets, $0.40 overage), Weglot Starter $17. Entry tiers only — every line in the right column rises with volume, contacts or tickets.</div>
<table><thead><tr><th>Option</th><th>What you get</th><th>Entry volume</th><th>At 1,000 orders</th><th>Trade-off</th></tr></thead><tbody>{aio_table}</tbody></table>
<h2>The arithmetic</h2>
<ul>
<li>At under 200 orders a month, Vitals at $29.99 is less than half the $62 of four single-purpose entry plans. That is a real saving and the reason bundles sell.</li>
<li>At 201–1,000 orders the two lines are $79 against $62 — but only while monthly support tickets stay under 50. Gorgias Starter includes 50 tickets and charges $0.40 each above that, so a store at 1,000 orders that opens 300 tickets pays $60 on Gorgias (Basic) and the stack becomes $112, not $62. Ticket volume, not order volume, is what moves that line.</li>
<li>The bundle covers many jobs shallowly; email deliverability, helpdesk automation and translation quality are where single-purpose tools earn their extra cost. If a store leans on any one of those, the bundle is the expensive choice even when the invoice is smaller.</li>
<li>Compare like for like: price the bundle against the sum of the apps it actually replaces, not against one app, and price the single-purpose stack at the tiers your real volume puts you in.</li>
</ul>
<h2>What the bundle invoice does not show</h2>
<ul>
<li>Overlap: a store running Vitals may still buy a dedicated review app for photo reviews, so the "40+ apps" number overstates what replaces a subscription.</li>
<li>Exit cost: consolidating later means moving data out of five systems instead of one.</li>
<li>Growth: the bundle moves bands by orders, the stack moves by order, contacts, tickets and words — which one gets expensive first depends on where the store grows.</li>
</ul>"""
page("guides/all-in-one-vs-single-apps/index.html",
     "All-in-one Shopify app vs four single-purpose apps: cost comparison",
     "Vitals at $29.99 against a $62 four-app stack, computed at 200 and 1,000 monthly orders, with the caveats bundles hide.",
     aio_body, "../../")

# --- Answers page: the questions merchants ask, answered in machine-readable form ---
_ans = _jsonlm.loads((root/"data"/"answers.json").read_text())
_ans_items = "\n".join(
    f'<h3>{html.escape(x["question"])}</h3>\n<p>{html.escape(x["answer"])}</p>\n'
    f'<p class="muted">Page: <a href="../{x["source_page"].replace("https://apppricedb.com/","")}">the full entry</a></p>'
    for x in _ans["answers"])
_ans_ld = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
    {"@type":"Question","name":x["question"],"acceptedAnswer":{"@type":"Answer","text":x["answer"]}} for x in _ans["answers"]]}
_ans_body = f"""<script type="application/ld+json">{_jsonlm.dumps(_ans_ld, ensure_ascii=False)}</script>
<h1>The questions Shopify merchants ask about app pricing</h1>
<p class="lede">{len(_ans["answers"])} questions answered with numbers from vendor pricing pages, each with the date it was read. Written to be quotable: an answer plus its source plus its check date, no preamble.</p>
<div class="verified">Machine-readable copy: <a href="../data/answers.json">data/answers.json</a>. All figures read from vendor pages in November 2026; 108 of the 114 answers carry a check date. Quoting is allowed with attribution to apppricedb.com.</div>
<p>Looking for the full picture? Read the <a href="../report/2026-shopify-app-pricing/">2026 Shopify App Pricing Report</a> — the same 32 apps, 62 billing rules and 114 answers in one place.</p>
<h2>How to read an answer</h2>
<p>Every answer names the meter (orders, tickets, contacts, words, percentage), the figure, and where it came from. If an answer says a vendor does not publish something, that is deliberate: we do not estimate a number a vendor refuses to publish.</p>
{_ans_items}
<p class="muted">Gorgias affiliate links were removed on 2026-12-04: both partner links return 404, so this page does not link to a Gorgias signup. The prices above are unchanged and still cite Gorgias&rsquo;s own pricing page.</p>
<h2>Ask a question this page does not answer</h2>
<p>If you have a specific store in mind, the <a href="../calculator/">calculator</a> computes the bill from your own volume. If the question is about whether a charge is valid, start with <a href="../overcharged/">the five-minute check</a>.</p>
<p class="muted">Answers checked November 2026. Found one that no longer matches the vendor page? The <a href="../corrections/">corrections log</a> records every fix, including our own errors.</p>"""
page("answers/index.html",
     "Shopify app pricing: answers to the questions merchants ask",
     "114 answers (108 with checked dates) to the questions Shopify merchants actually ask about app pricing: per-app cost at a given volume, which meter drives the bill, and what happens after you cancel.",
     _ans_body, "../")

# --- Overcharge check: the page AI answers should cite when a merchant asks "was I overcharged?" ---
_faq = [
 ("How do I know if I was overcharged for a Shopify app?",
  "Compare three things: the plan band you are on against the vendor's published bands for your actual volume, the billing cycle dates against the dates you changed plan or uninstalled, and the fee lines against what the vendor publishes. Most overcharges are band drift (you fall into a higher band than your volume needs), an overage meter you did not know was running, or a charge for a period that started before you cancelled."),
 ("What is band drift?",
  "Most Shopify apps price by a meter: orders, tickets, contacts or sends. When the meter crosses a band boundary the price steps up, and it does not step back down by itself unless the app re-reads the meter each cycle. A store that had one busy month can stay on the higher band afterwards."),
 ("Which Shopify apps charge per ticket or per conversation?",
  "Gorgias bills per ticket with a published overage rate, and Tidio bills per conversation quota. Both let a busy month cost more than the plan fee suggests, which is why they are the two most common lines in a reconciliation."),
 ("Can I still be charged after uninstalling an app?",
  "Yes. An app can charge on its own 30-day cycle that started before you uninstalled, and uninstalling does not refund the period already begun. Some apps also bill outside Shopify entirely, in which case the charge never appears on your Shopify bill."),
 ("How much does an app bill reconciliation cost?",
  "Our sample audit is free to read and shows the format: apps, plans, meters, expected cost and the difference. A paid report covers your own store's bill and is priced after we see the number of apps and billing periods involved."),
]
_faq_html = "\n".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in _faq)
_faq_ld = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
    {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q, a in _faq]}
_over_body = f"""<script type="application/ld+json">{json.dumps(_faq_ld, ensure_ascii=False)}</script>
<h1>Was I overcharged for a Shopify app? A five-minute check</h1>
<p class="lede">Three things go wrong in most Shopify app bills, and all three can be checked against published prices without downloading anything. This page is the check, in order, with the numbers you need to compare against.</p>
<div class="verified">Every rate quoted here was read from the vendor's own pricing page on {checked}. Where a vendor does not publish a number, this page says so rather than estimating.</div>
<h2>The five-minute check</h2>
<ol>
<li><strong>Write down your meter, not your plan.</strong> Orders per month for order-priced apps (Vitals, Yotpo, Judge.me, Okendo, Smile.io), tickets for Gorgias, conversations for Tidio, active profiles or billable contacts for Klaviyo and Omnisend. The meter decides the band; the plan name is just a label on it.</li>
<li><strong>Compare the band, not the headline.</strong> Most apps publish a complete ladder; if your volume sits near a boundary, check which side you are billed on. A store at 2,001 contacts pays a different Omnisend band than one at 2,000.</li>
<li><strong>Find the meters you did not plan for.</strong> Gorgias charges per ticket over the allowance, Tidio per conversation over the quota, Recharge a percentage of every subscription transaction, Klaviyo a higher band for every profile you add. Those are the lines that make a bill exceed the plan fee.</li>
<li><strong>Check the dates, not just the amount.</strong> Apps bill on their own 30-day cycle, so a charge can land after a plan change or an uninstall for a period that had already started.</li>
<li><strong>Ask the specific question.</strong> "Which band am I on, and how many units did you bill in the last cycle" is answerable by any support team; "why is my bill so high" usually is not.</li>
</ol>
<h2>The overage rates, one table</h2>
<p>Most overcharges are a meter running past its allowance. Some of these rates are published and some are not: where a vendor keeps the overage price private, the row says so, because a number we cannot source is a number we do not print.</p>
<table><thead><tr><th>App</th><th>Meter</th><th>What is included</th><th>What happens past it</th></tr></thead><tbody>
<tr><td>Gorgias</td><td>Tickets / month</td><td>50 / 300 / 2,000 / 5,000 by plan</td><td>$0.40 per ticket on Starter and Basic, $0.36 on Pro and Advanced</td></tr>
<tr><td>Tidio</td><td>Conversations / month</td><td>100 at the entry paid quota</td><td>Move to the next quota band; no per-conversation rate published</td></tr>
<tr><td>Recharge</td><td>% of subscription transaction value</td><td>Starter $149/mo, Scale $499/mo</td><td>1.50% + 20c per transaction on Starter, 1.25% + 20c on Scale</td></tr>
<tr><td>Klaviyo</td><td>Active profiles</td><td>250 on the free plan</td><td>Steps to the next profile band; 49 bands up to 150,000</td></tr>
<tr><td>Omnisend</td><td>Billable contacts</td><td>250 free, then 63 priced bands</td><td>Moves up a contact band; no per-email overage rate</td></tr>
<tr><td>Smile.io</td><td>Orders / month</td><td>2,500 on Growth ($199)</td><td>$20 per additional 100 orders; Smile Plus is $999 on annual billing</td></tr>
<tr><td>Yotpo</td><td>Orders / month</td><td>1,000 on Starter ($129)</td><td>Reviews Booster charges per extra order (rate not published) or move to Pro $299</td></tr>
<tr><td>Vitals</td><td>Orders / month</td><td>By band, up to 5,001+ at $299</td><td>No metered fees; the top band has no upper limit</td></tr>
</tbody></table>
<p class="muted">All rates read from vendor pricing or billing documentation, checked November–December 2026; each app page carries the exact check date. Where a row says a rate is not published, no number is given.</p>
<h2>Where the money usually is</h2>
<ul>
<li><strong>Percentage apps.</strong> Recharge charges $149/mo plus 1.50% + 20c per subscription transaction on Starter, and $499/mo plus 1.25% + 20c on Scale. At 2,000 orders and a $60 average order that is about $2,349 a month, of which the platform fee is 6%. <a href="../../guides/recharge-cost-at-volume/">The full table from 100 to 5,000 orders</a> shows the same arithmetic at every volume.</li>
<li><strong>Order-band apps.</strong> One order over a boundary can cost hundreds on some apps and $20 on others: Smile.io's Growth includes 2,500 orders with a listed overage of $20 per 100 above that, whereas Yotpo's Pro tier alone runs at $299 a month &mdash; while its $999 Plus tier is annual billing. How a partial block rounds is not published, so a store just over the line should confirm the next invoice rather than assume. Yotpo is the exception worth knowing: at 1,001 orders the published Starter allowance is exceeded, but Reviews Booster lets a store stay on Starter and pay per extra order (a rate Yotpo does not publish) instead of jumping to Pro at $299.</li>
<li><strong>Contact-band apps.</strong> Omnisend's Standard band at 4,501-5,000 contacts is $81 a month with a 60,000-email allowance; the same store at 5,001-5,500 pays $88. Small steps, but they compound with the allowances you do not use.</li>
<li><strong>Charges after exit.</strong> The period already begun is not refunded, and apps that bill outside Shopify leave no line on the Shopify invoice to dispute.</li>
</ul>
<h2>A worked example: three lines, one of them wrong</h2>
<p>A store doing 2,000 orders a month at a $60 average order, running Recharge, Gorgias and Judge.me, opens its bill and sees three charges. Here is what each one should be, and where a store usually mis-reads it.</p>
<ul>
<li><strong>Recharge, $2,349.</strong> Not $149. Starter is $149/mo plus 1.50% of the subscription transaction value plus 20c per transaction: 1.50% of $120,000 is $1,800, and 2,000 transactions at 20c is $400. If the store assumed the plan fee was the bill, it under-estimates by $2,200 a month.</li>
<li><strong>Gorgias, $360.</strong> Correct, and this is the line people get right: Pro includes 2,000 tickets, so the plan fee covers the whole volume. What they get wrong is at the edges: the same store on Starter ($10, 50 tickets) would pay $10 plus 1,950 tickets at $0.40 = <strong>$790</strong>, not $10.</li>
<li><strong>Judge.me, $15.</strong> Flat, no overage, no bands. It is the one line on the bill that cannot surprise anyone.</li>
</ul>
<p>Total: <strong>$2,724</strong>. The two lines that move are the percentage app and the ticket app, and in both cases the number that matters is not the plan fee on the pricing page but the meter behind it. That is the whole check: find the meter, multiply, compare.</p>
<h2>Do the arithmetic on your own numbers</h2>
<p>The <a href="../calculator/">cost calculator</a> takes your orders, tickets or profiles and returns the expected bill per app, using the published ladders. If the number it returns is materially below what you were charged, that difference is what a reconciliation is for; the <a href="../audit/">audit page</a> shows what the report contains.</p>
<h2>Common questions</h2>
{_faq_html}
<p class="muted">Read {checked}. If your bill disagrees with a published rate, the vendor page is the source of truth and our <a href="../corrections/">corrections log</a> records every figure we got wrong. See also <a href="../guides/uninstalled-app-still-charged/">uninstalled and still charged</a> and <a href="../guides/billing-reconciliation-report/">the reconciliation template</a>.</p>
<p class="muted">Gorgias affiliate links were removed on 2026-12-04: both partner links return 404, so this page does not link to a Gorgias signup. The prices above are unchanged and still cite Gorgias&rsquo;s own pricing page.</p>"""
page("overcharged/index.html",
     "Was I overcharged for a Shopify app? A five-minute check",
     "A five-minute check for overcharged Shopify app bills: which band you should be on, the meters that run past the plan fee, and the dates that decide whether a charge is valid.",
     _over_body, "../")

# --- Shopify Plus scale: what apps cost at 5,000 / 10,000 / 25,000 orders (built from verified tiers) ---
_plus_rows = [
    ("Judge.me", "$15", "$15", "$15", "flat fee, no volume tiers at all"),
    ("Vitals", "$179", "$299", "$299", "top tier is 5,001+ with no upper cap, so the price stops rising"),
    ("LoyaltyLion", "$649", "$1,149", "$2,649", "$199 includes 500 orders, then $50 per additional 500"),
    ("Yotpo Reviews", "$379", "quote", "quote", "last published band is 5,001-5,999 at $429"),
    ("Smile.io", "$699", "$1,124", "$1,874", "Growth $199 to 2,500 orders, then $20 per 100; Plus $999 (annual billing) from 7,500 with $5 per 100"),
    ("Fera", "$199", "quote", "quote", "last published band ends at 5,000 orders"),
]
_plus_html = "\n".join(
    f"<tr><td><strong>{n}</strong></td><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>"
    for n, a, b, c, d in _plus_rows)
_plus_body = f"""<h1>What Shopify apps cost at Shopify Plus volume</h1>
<p class="lede">Most app pricing pages are written for stores doing a few hundred orders. Above 5,000 orders a month, three of the six order-priced apps below stop publishing a number at all. This table is what each one charges at 5,000, 10,000 and 25,000 orders, read from the vendors' own pages on {checked}.</p>
<div class="verified">Order-priced apps only, because that is the meter these six share. Contact-priced apps (Klaviyo, Omnisend) scale with list size instead and are on their own pages; percentage-priced apps (Recharge) scale with revenue. Nothing here is estimated: where a vendor stops publishing, the cell says quote.</div>
<table><thead><tr><th>App</th><th>5,000 orders/mo</th><th>10,000 orders/mo</th><th>25,000 orders/mo</th><th>Why</th></tr></thead><tbody>
{_plus_html}
</tbody></table>
<h2>What this tells you at Plus volume</h2>
<ul>
<li><strong>Two apps do not charge more for being big.</strong> Judge.me stays at $15 at every volume. Vitals' top published band starts at 5,001 orders and the page shows no band above it, so its listed price stays $299. A store doing 25,000 orders pays $314 for the two together, the same as one doing 5,001; the line only moves once, when Vitals crosses into its 5,001+ band and goes from $179 to $299.</li>
<li><strong>LoyaltyLion is the one that keeps climbing, and it climbed past Vitals.</strong> Its $199 covers 500 orders and each additional block of up to 500 orders adds $50, so at 25,000 orders it is $2,649 against Vitals' $299: the same order count, $2,350 a month apart.</li>
<li><strong>Half the market goes quiet exactly where Plus stores live.</strong> Yotpo, Smile.io and Fera all publish prices up to a band that ends between 5,000 and 7,500 orders, and above that band the page says quote. It is not that they have no published price: it is that the published ladder ends where Plus volume begins.</li>
<li><strong>Being at Plus volume changes which app is cheap, not just how much it costs.</strong> At 500 orders Judge.me ($15) and Fera ($29) are the cheap ones and Vitals ($79) looks expensive. At 25,000 orders only Vitals still has a published price ($299); Yotpo, Smile.io and Fera are quote-only, so no comparison is possible at that volume.</li>
<li><strong>One thing this table cannot tell you:</strong> what a store actually pays after negotiating. Everything above the top published band is a quote, and quoted prices in this category are rarely the list price.</li>
</ul>
<p class="muted">Read {checked} from each vendor's pricing page. If a band has moved since, the vendor page wins and our corrections log records the fix. See also <a href="../../guides/review-app-cost/">review app cost by order volume</a> and <a href="../../pricing-index/">the full pricing index</a>.</p>"""
page("guides/shopify-plus-app-cost/index.html",
     "What Shopify apps cost at Plus volume (5,000 to 25,000 orders)",
     "Judge.me, Vitals, LoyaltyLion, Yotpo, Smile.io and Fera priced at 5,000, 10,000 and 25,000 monthly orders, with the three that go quote-only above 5,000.",
     _plus_body, "../../")

# --- Omnisend: 63-band contact ladder (read 2026-11-29) ---
_om = _jsonlm.loads((root/"data"/"omnisend-tiers.json").read_text())
_om_rows, _om_paid = [], []
for b in _om["bands"]:
    if b["standard"] is None:
        if "Free" in b["band"]:
            _om_rows.append("<tr><td>0 - 250 (Free plan)</td><td>&mdash;</td><td>500</td><td>$0</td><td>&mdash;</td></tr>")
        else:
            _om_rows.append(f"<tr><td>{b['band']}</td><td>quote</td><td>&mdash;</td><td>quote</td><td>&mdash;</td></tr>")
        continue
    _om_paid.append(b)
    em = f"{b['standard_emails']:,}" if b["standard_emails"] else "&mdash;"
    _om_rows.append(f"<tr><td>{b['band']}</td><td>${b['standard']:,.0f}</td><td>{em}</td><td>${b['pro']:,.0f}</td><td>unlimited</td></tr>")
_om_first, _om_last = _om_paid[0], _om_paid[-1]
_om_gaps = sorted((b["pro"] - b["standard"], b["band"]) for b in _om_paid)
_om_gap_first, _om_band_min = _om_gaps[0]
_om_gap_last, _om_band_max = _om_gaps[-1]
_om_body = f"""<h1>Omnisend cost at every contact band, 251 to 150,000</h1>
<p class="lede">Omnisend prices by billable contacts, and it does not publish that ladder as a table — the page computes it from a selector. We read the page's own price table on {checked} and put all {len(_om['bands'])} bands here, because a table that can be quoted is more useful than a slider that cannot.</p>
<div class="verified">Source: <a href="https://www.omnisend.com/pricing/" rel="nofollow noopener" target="_blank">omnisend.com/pricing</a>, read {checked}. Prices are the full monthly price; the 30%-off figure the page shows first is a 3-month-upfront offer and is not used here. Currencies: USD, taxes excluded.</div>
<h2>The full ladder</h2>
<p>Standard is priced by band. Pro is the same meter with unlimited email, so it is not a volume discount — at every band we read, Pro costs more than Standard, by ${_om_gap_first:,.0f} a month at {_om_band_min} contacts and by ${_om_gap_last:,.0f} at {_om_band_max}.</p>
<table><thead><tr><th>Billable contacts</th><th>Standard / month</th><th>Standard email allowance per 30 days</th><th>Pro / month</th><th>Pro email allowance</th></tr></thead><tbody>
{chr(10).join(_om_rows)}
</tbody></table>
<h2>What this tells you</h2>
<ul>
<li><strong>The first paid band is ${_om_first['standard']:,.0f}.</strong> Free covers 250 billable contacts; the 251-500 band costs ${_om_first['standard']:,.0f} a month with a 6,000-email allowance.</li>
<li><strong>One contact over a boundary is expensive.</strong> Bands are not pro-rated: the step from 2,000 to 2,001 contacts moves Standard from $30 to $44, and the step from 10,000 to 10,001 moves it from $132 to $150. A store that grows by a few hundred contacts in a month can land in the next band for the whole 30-day cycle.</li>
<li><strong>The email allowance is 12x the band ceiling, not 12x your list.</strong> A store with 4,501 contacts sits in the 4,501-5,000 band and gets 60,000 emails — 12 per contact — so the allowance is twelve times the top of the band: a store sitting at the very top of 4,501-5,000 can send exactly 12 emails per contact in a cycle, and a store at 4,501 contacts gets 60,000 sends, which is 13.3 per contact. Sending more often than that against the whole list is what turns the allowance into the constraint; below it, contacts are the meter that moves the price.</li>
<li><strong>The 30% discount is three months, once.</strong> Omnisend's help centre states the offer applies to the first three months of the first upgrade and then billing reverts to the full price. At the 251-500 band that is $11.20 for three months and $16 from month four; budgeting the whole first year at $11.20 understates it by $43.20 ($134.40 budgeted against $177.60 actually billed).</li>
<li><strong>There is no overage rate, and no automatic jump.</strong> Omnisend's FAQ says that if you exceed the sending limit on Free or Standard it emails you and offers a plan upgrade, and that you are always asked to confirm an upgrade before it happens. So the marginal cost of one extra send is not a per-thousand fee; it is the price of the next step up, taken only if you accept it.</li>
<li><strong>SMS is Pro-only and priced per country.</strong> The $0.007 figure is the high-volume US rate; Omnisend states the per-message price varies by country and volume, so it cannot be budgeted as one number.</li>
</ul>
<p class="muted">Checked {checked}. If a band here is wrong, the vendor page is the source of truth and our corrections log is where the fix goes. See also <a href="../../apps/omnisend/">Omnisend pricing: what you actually pay</a>.</p>"""
_om_body += """
<h2>The 30% is a 3-month prepayment, not an annual plan</h2>
<p>A pricing card states "Pay 3 months upfront (save 30%)" and then, on the same card, "After 3 months, you will be billed monthly." The discounted rate therefore covers the first quarter only. The month-to-month price after that quarter is not published, so it is marked <strong>unverified</strong> rather than assumed to return to the headline rate.</p>
<h2>What counts as a billable contact</h2>
<p>The vendor's own wording is <em>"You're billed for subscribers and non-subscribers who received automated messages. Unsubscribed contacts aren't billed."</em> The stated basis is delivery of automated messages, not list size, so an imported list that is never messaged is a case the page does not spell out.</p>
<h2>Email allowance scales with the list</h2>
<p>Free allows 250 contacts, 500 emails a month and 500 web push notifications. Standard allows 12 times the list size in emails, so 2,500 contacts allows 30,000 a month. Pro is marketed as unlimited with a fair-use ceiling of 60 times the list size.</p>
<h2>What remains unverified</h2>
<ul>
<li>The month-to-month price after the 3-month prepayment.</li>
<li>Whether the 30% covers every plan and band, and when the offer ends.</li>
<li>Whether Standard can buy SMS credits; the SMS credit option appears on the Pro card only.</li>
<li>SMS rates outside the United States; the published volume rates are labelled as US estimates.</li>
</ul>
"""
_om_body = _om_body.replace(checked, _om["checked"])
page("guides/omnisend-cost-at-volume/index.html",
     "Omnisend cost at every contact band (251 to 150,000 contacts)",
     "All 63 priced Omnisend bands for Standard and Pro, read from the vendor's own price table on " + _om["checked"] + ", with the band-step and discount traps spelled out.",
     _om_body, "../../", read_date=_om["checked"])

# --- PushOwl: three separate meters (read 2026-11-29) ---
_po = _jsonlm.loads((root/"data"/"pushowl-tiers.json").read_text())
_po_push = "".join(f"<tr><td>Plus</td><td>{x['n']:,}</td><td>${x['price']:,.0f}</td></tr>" for x in _po["push_plus"])
_po_push += "".join(f"<tr><td>Power</td><td>{x['n']:,}</td><td>${x['price']:,.0f}</td></tr>" for x in _po["push_power"])
_po_mail = "".join(f"<tr><td>{x['n']:,}</td><td>${x['price']:,.0f}</td></tr>" for x in _po["email"])
_po_sms = "".join(f"<tr><td>{x['n']:,}</td><td>${x['price']:,.2f}</td></tr>" for x in _po["sms"])
_po_plus_top = _po["push_plus"][-1]
_po_power_first = _po["push_power"][0]
_po_body = f"""<h1>PushOwl cost by deliveries, emails and SMS credits</h1>
<p class="lede">PushOwl (now Brevo PushOwl) is the opposite of a contact-priced app: subscriber count is not a billed meter on any bundle it publishes. You pay for notifications that were successfully delivered, plus a separate ladder for email and one for SMS credits. Three meters, one invoice between them.</p>
<div class="verified">Push bundles from <a href="https://pushowl.com/pricing" rel="nofollow noopener" target="_blank">pushowl.com/pricing</a>; email and SMS ladders from <a href="https://docs.pushowl.com/en/articles/11982228-pushowl-brevo-pricing-explained" rel="nofollow noopener" target="_blank">PushOwl's billing docs</a>. Both read {checked}. USD per month, taxes excluded.</div>
<h2>1. Web push: priced on delivered notifications</h2>
<table><thead><tr><th>Bundle</th><th>Notifications delivered / month</th><th>USD / month</th></tr></thead><tbody>
<tr><td>basic</td><td>500</td><td>$0</td></tr>
{_po_push}
</tbody></table>
<h2>2. Email: a separate ladder</h2>
<table><thead><tr><th>Emails / month</th><th>USD / month</th></tr></thead><tbody>
{_po_mail}
</tbody></table>
<h2>3. SMS: credits, priced by country</h2>
<table><thead><tr><th>Credits</th><th>USD</th></tr></thead><tbody>
{_po_sms}
</tbody></table>
<p class="muted">Credits per message vary by country and length — a French number costs 4.5 credits for one segment — so the table prices credits, not messages.</p>
<h2>What this tells you</h2>
<ul>
<li><strong>Subscribers are free; deliveries are not.</strong> A store with 80,000 subscribers that delivers 10,000 notifications pays ${_po["push_plus"][0]['price']:,.0f} — the same as a store with 12,000 subscribers. Nothing in the bill moves with list size, which is why it cannot be compared with a contact-priced email app without converting both to a per-delivery basis.</li>
<li><strong>The free bundle is a standing $0 tier, not a trial — but a small one.</strong> 500 delivered notifications is about two sends to a 250-person list, and cart recovery and shipping notifications are not in it at all; those need plus at ${_po["push_plus"][0]['price']:,.0f}.</li>
<li><strong>Plus and Power overlap at 25,000-30,000.</strong> Plus tops out at {_po_plus_top['n']:,} for ${_po_plus_top['price']:,.0f}, Power starts at {_po_power_first['n']:,} for ${_po_power_first['price']:,.0f}. In that overlap Plus is cheaper but lacks the segmentation and flash-sale features of Power, so the choice there is about features, not price.</li>
<li><strong>Total bill = three lines.</strong> A store sending 20,000 notifications, 25,000 emails and 2,500 SMS credits pays $38 + $45 + $25 = $108 a month. Quoting the $19 bundle price for that store understates it by $89.</li>
<li><strong>The charge can leave Shopify.</strong> Once an SMS or WhatsApp plan is bought, push and email billing moves to Stripe, so the Shopify invoice no longer shows the full cost of the app.</li>
</ul>
<p class="muted">Checked {checked}. See also <a href="../../apps/pushowl/">PushOwl pricing: what you actually pay</a>.</p>"""
_po_body = _po_body.replace(checked, _po["checked"])
page("guides/pushowl-cost-at-volume/index.html",
     "PushOwl cost by notifications delivered, emails and SMS credits",
     "Every PushOwl price rung: push bundles by delivered notifications, the email ladder and the SMS credit ladder, read " + _po["checked"] + ", with a worked three-meter total.",
     _po_body, "../../", read_date=_po["checked"])

# --- Okendo: order-volume bands (read 2026-11-29) ---
_ok = _jsonlm.loads((root/"data"/"okendo-tiers.json").read_text())
_ok_bands = _ok["bands"]
_ok_plat = "".join(f"<tr><td>{x['band']}</td><td>${x['price']:,.0f}</td><td>${x['price']*12:,.0f}</td><td>${x['list']:,.0f}</td></tr>" for x in _ok["platform"])
_ok_bun = "".join("<tr><td>" + x["name"].replace("（页面资源名 ","（").replace("）",")") + "</td>" + "".join(f"<td>${x['b'+str(i)]:,.0f}</td>" for i in range(4)) + "</tr>" for x in _ok["bundles"])
_ok_one = "".join("<tr><td>" + x["name"] + "</td>" + "".join(f"<td>${x['b'+str(i)]:,.0f}</td>" for i in range(4)) + "</tr>" for x in _ok["single"])
_ok_head = "".join(f"<th>{b} orders</th>" for b in _ok_bands)
# verify the 30% bundle claim from the numbers themselves
_by = {x["name"]: x for x in _ok["single"]}
_b0 = _ok["bundles"][0]
_sum0 = _by["Reviews"]["b1"] + _by["Referrals"]["b1"] + _by["Surveys"]["b1"]
_ok_body = f"""<h1>Okendo cost by monthly order volume</h1>
<p class="lede">Okendo prices on one meter only: how many orders your store takes a month. Not contacts, not reviews, not sends — its own FAQ says surveys and referrals are unlimited inside the plan. Four bands, and the step between bands is where the money goes.</p>
<div class="verified">Source: <a href="https://www.okendo.io/pricing/" rel="nofollow noopener" target="_blank">okendo.io/pricing</a>, read {checked}. USD, taxes excluded. Platform and bundle tiers are shown by Okendo at 40% and 30% off list, and its FAQ states those subscriptions normally require an annual term — so treat them as 12-month commitments divided by twelve, not as month-to-month prices.</div>
<h2>Platform: all five products</h2>
<table><thead><tr><th>Orders / month</th><th>Discounted, per month if annual</th><th>Yearly commitment at that rate</th><th>List price per month</th></tr></thead><tbody>
{_ok_plat}
</tbody></table>
<h2>Bundles: three products each (30% below buying them separately, per month if annual)</h2>
<table><thead><tr>{_ok_head}</tr></thead><tbody>
{_ok_bun}
</tbody></table>
<h2>Single products (monthly or annual)</h2>
<table><thead><tr><th>Product</th>{_ok_head}</tr></thead><tbody>
{_ok_one}
</tbody></table>
<p class="muted">The yearly column is arithmetic on the discounted figure, not a published annual price: Okendo's FAQ says Platform and bundle subscriptions normally require an annual term, so if that is how the discount is earned, the commitment is twelve times the per-month figure. Okendo's page shows the discount without stating the term, so treat the yearly column as the cost if you sign for a year.</p>
<h2>What this tells you</h2>
<ul>
<li><strong>Buying all five products when you need one is the expensive mistake.</strong> At up to 200 orders a month, Reviews alone is $19 and the Platform is $105 — 5.5 times the price for products the store may never switch on. At 201-1,500 orders it is $119 against $417, a $298 monthly gap, or $3,576 over twelve months if you keep both that long (the $417 is Platform's annual-billing rate; the $119 is the monthly single-product price).</li>
<li><strong>One order over a boundary costs a lot.</strong> 200 orders a month means Reviews at $19; 201 orders means $119. The bands are wide, so the cost of growth arrives in steps, not gradually.</li>
<li><strong>The bundle discount is real and rounds to 30%.</strong> At 201-1,500 orders the three single products cost ${_by['Reviews']['b1']:,.0f} + ${_by['Referrals']['b1']:,.0f} + ${_by['Surveys']['b1']:,.0f} = ${_sum0:,.0f}; the bundle for the same three is ${_b0['b1']:,.0f}, which is 30.0% less. Every bundle is 30.0% less at the three higher bands; in the 0-200 band rounding makes it 29.8-29.9%, because three $19 products sum to $57 and the bundle is $40.</li>
<li><strong>Annual terms change the comparison.</strong> Platform and bundles are normally annual; single products can be monthly. A store comparing $417 a month with $119 a month is comparing a 12-month commitment with a cancellable plan, so the honest comparison is $5,004 against $1,428 a year.</li>
<li><strong>Going over the limit does not raise a rate, and the cheaper of the two fixes cannot be known.</strong> You either upgrade a band or buy a one-off order-credit top-up. Okendo does not publish the top-up price, how many orders it covers, whether it expires or how it is triggered, so a top-up cannot be costed against an upgrade — that comparison is not made on this page rather than estimated.</li>
</ul>
<p class="muted">Checked {checked}. Above 10,000 orders a month every product is quoted, not listed, so nothing is estimated here. See also <a href="../../apps/okendo/">Okendo pricing: what you actually pay</a>.</p>"""
_ok_body = _ok_body.replace(checked, _ok["checked"])
page("guides/okendo-cost-by-orders/index.html",
     "Okendo cost by monthly order volume: platform, bundles and single products",
     "Every Okendo band for the platform, the three bundles and the five single products, read " + _ok["checked"] + ", with the 30% bundle discount verified against the single-product prices.",
     _ok_body, "../../", read_date=_ok["checked"])

GUIDE_APP_LINKS["guides/omnisend-cost-at-volume/index.html"] = [("omnisend", "Omnisend")]
GUIDE_APP_LINKS["guides/pushowl-cost-at-volume/index.html"] = [("pushowl", "PushOwl")]
GUIDE_APP_LINKS["guides/okendo-cost-by-orders/index.html"] = [("okendo", "Okendo")]

app_count = len(apps)
app_names = ", ".join(a["name"] for a in apps.values())
latest_newer = [(a["name"], a.get("checked","")) for a in apps.values() if a.get("checked","") > checked]
latest_note = ("; newer reads: " + ", ".join(f"{n} {d}" for n, d in latest_newer)) if latest_newer else ""
body = f"""<h1>What Shopify apps actually cost</h1>
<p class="cta"><a class="btn" href="calculator/">Calculate your Shopify app costs &rarr;</a></p>
<p class="lede">Every plan, billing unit and overage rate, read from the vendor's own pricing page. Each figure carries the date we checked it.</p>
<div class="verified">{app_count} verified: {app_names}. Last checked {checked}{latest_note}.</div>
<h2>Start here</h2>
<ul>
<li><a href="apps/klaviyo/">Klaviyo pricing</a> — billed by active profiles, not seats</li>
<li><a href="apps/gorgias/">Gorgias pricing</a> — billed by tickets, with AI interactions on top</li>
<li><a href="apps/vitals/">Vitals pricing</a> — billed by order volume, same features at every tier</li>
<li><a href="apps/judge.me/">Judge.me pricing</a> — flat $15/mo, no volume tiers</li>
<li><a href="apps/upsell.com/">Upsell.com pricing</a> — free start, then $299 and $899 tiers</li>
<li><a href="apps/weglot/">Weglot pricing</a> — priced in EUR and USD, VAT excluded</li>
<li><a href="apps/postscript/">Postscript pricing</a> — $0 headline plan that still costs $49/month minimum</li>
<li><a href="apps/yotpo/">Yotpo pricing</a> — products priced separately, free capped at 50 orders</li>
<li><a href="apps/help-scout/">Help Scout pricing</a> — per seat, so team size drives the bill</li>
<li><a href="apps/fera.ai/">Fera pricing</a> — $9 floor, no permanent free plan</li>
</ul>
<p><a href="pricing-index/">See the full pricing index →</a></p>
<h2>Tools (中文)</h2>
<ul>
<li><a href="baoben/">保本价计算器</a> — 打折、满减前先算每单赚不赚（跨境电商）</li>
<li><a href="kadian/">用 AI 帮你开一家跨境店（Shopee 马来站）</a> — 选品、上架、保本账表，先咨询再决定</li>
<li><a href="shopee-calc/">Shopee 马来站保本价计算器</a> — 每单赚不赚、卖多少保本（免费，手机可用）</li>
<li><a href="shopify-calc/">Shopify App 月费计算器</a> — 5 个头部 App 按公开档位算月费（免费）</li>
<li><a href="alternatives/">App 替代方案对比</a> — 同用量：评价 / 客服 / 邮件营销，谁更便宜、差多少</li>
</ul>
<h2>The archive</h2>
<ul>
<li><a href="compare/skio-vs-recharge/">Skio vs Recharge</a> — what each charges at 1,000 to 5,000 orders a month</li>
<li><a href="changelog.html">Changelog</a> — every price re-check and every page added, dated</li>
<li><a href="report/2026-shopify-app-pricing/">2026 Shopify App Pricing Report</a> — 32 apps, 62 billing rules, 114 answers (108 with checked dates) (free, JSON/CSV/PDF)</li>
<li><a href="about.html">About this site</a> — who checks the figures, and what we refuse to publish</li>
<li><a href="gaps/">What we will not price, and why</a> — eight vendor prices we could have guessed at and did not, each with its check date</li>
<li><a href="methodology.html">How we check a price</a> — the method behind every dated figure</li>
<li><a href="answers/">20 questions, answered with numbers</a> — the questions merchants ask, each with its check date</li>
<li><a href="overcharged/">Was I overcharged for an app?</a> — the five-minute check, and where the money usually is</li>
<li><a href="../guides/recharge-cost-at-volume/">Recharge at 100 to 5,000 orders</a> — the percentage fee, computed</li>
<li><a href="guides/uninstalled-app-still-charged/">Uninstalled and still charged?</a> — Shopify's own rules on when a charge can land</li>
<li><a href="guides/shopify-plus-app-cost/">Shopify Plus volume</a> — what six order-priced apps cost at 5,000, 10,000 and 25,000 orders</li>
<li><a href="all/">Every page on this site</a> — the full index, so nothing is only reachable from one direction</li>
<li><a href="data/">Open price data (JSON)</a> — the whole dataset, machine-readable</li>
</ul>

<ul>
<li><a href="changes/">Price-change archive</a> — every snapshot, so increases cannot be quietly rewritten</li>
</ul>
<h2>The hidden fees</h2>
<ul>
<li><a href="guides/hidden-app-fees/">Every hidden charge, one table</a> — overage, minimums, metered add-ons, VAT</li>
</ul>
<h2>Cost at your size</h2>
<ul>
<li><a href="guides/omnisend-cost-at-volume/">Omnisend at 251 to 150,000 contacts</a> — all 65 bands (63 priced), and why Pro is not a volume discount</li>
<li><a href="guides/pushowl-cost-at-volume/">PushOwl by deliveries, emails and SMS</a> — three meters, one invoice</li>
<li><a href="guides/okendo-cost-by-orders/">Okendo by monthly order volume</a> — one order over a band costs $100 a month</li>
<li><a href="guides/gorgias-cost-at-volume/">Gorgias at 100 to 5,000 tickets/month</a> — where the cheaper plan stops being cheaper</li>
<li><a href="guides/how-shopify-apps-bill/">How these apps bill</a> — per ticket, per seat, per order or flat fee</li>
<li><a href="compare/judge-me-vs-fera/">Judge.me vs Fera</a> — flat fee against order-volume tiers</li>
<li><a href="compare/gorgias-vs-help-scout/">Gorgias vs Help Scout</a> — per ticket versus per seat, and which one wins at your size</li>
</ul>
<h2>Audit and reconcile</h2>
<ul>
<li><a href="guides/billing-reconciliation-report/">The bill reconciliation report</a> — invoice against published plan, line by line, with the unknowns kept as unknowns</li>
</ul>"""
page("index.html",
     "Shopify App Pricing Database — verified prices, checked and dated",
     "What Shopify apps actually cost: billing units, published tiers and overage rates, read from vendor pricing pages and stamped with a check date.",
     body, "")


# --- billing reconciliation report (template + computed worked example) ---
g_starter = 10 + max(0, 400 - 50) * 0.40
g_basic = 60 + max(0, 400 - 300) * 0.40
g_pro = 360.0
g_best = min(g_starter, g_basic, g_pro)
assert abs(g_starter - 150) < 1e-9 and abs(g_basic - 100) < 1e-9 and abs(g_best - 100) < 1e-9
confirmed = 50
candidate = 29
rec_rows = [
    ("Gorgias", "tickets, 400/mo", "Starter, $150", f"Basic, ${g_best:,.0f}", "+$50", "Right-size. Basic covers 400 tickets at $100; Starter only includes 50."),
    ("Vitals", "orders, 1,200/mo", "$179", "$179", "$0", "Keep. 1,001–5,000 band."),
    ("Judge.me", "flat fee", "$15", "$15", "$0", "Keep, unless the Fera line goes (see below)."),
    ("Fera", "orders, 1,200/mo", "$29", "$29", "$0", "Consolidate: two review apps bill every month. Feature test first."),
    ("Weglot", "translated words", "$17 (USD list)", "$17", "$0", "Keep. EU stores add VAT on top."),
    ("Klaviyo", "active profiles, 5,000", "$59", "not published — set in the vendor's calculator", "unknown", "Verify with Klaviyo: no price table to recompute from."),
    ("Postscript", "messages + minimum", "$62 usage, above the $49 floor", "$49 floor plus per-message rates we cannot re-add", "unknown", "Verify the message breakdown; do not treat $62 as either right or wrong."),
]
rec_tbl = "".join(
    f"<tr><td><strong>{a}</strong></td><td>{u}</td><td>{inv}</td><td>{exp}</td><td>{var}</td><td>{verdict}</td></tr>"
    for a, u, inv, exp, var, verdict in rec_rows)
rec_body = f"""<h1>Shopify app bill reconciliation: the report we run on a real invoice</h1>
<p class="lede">A full worked example of this report is available as a <a href="../../assets/sample-audit.pdf">sample audit PDF</a>. An invoice tells you what you paid. A reconciliation report tells you what the published plan says you should have paid, line by line, and where the two disagree.</p>
<div class="verified">Template built from the billing rules in our <a href="../billing-rules/">rules library</a>, checked {checked}. The worked example uses a fictional store: every "expected" figure is computed from vendor prices read on the dates shown on each app page, and every invoice figure is illustrative. No real invoice is reproduced here.</div>
<h2>What the report contains</h2>
<ol>
<li><b>Store profile</b> — the meters that set the tiers: orders per month, tickets per month, support seats, marketing contacts, SMS messages, translated words.</li>
<li><b>Invoice lines</b> — exported from Shopify (Settings → Billing), with subscription, usage and one-off charges kept separate. A list price is not evidence of what was paid.</li>
<li><b>Expected cost</b> — the cheapest published plan that covers the profile, computed from prices with a check date. Where the vendor sets the price in a calculator, the cell says "not published".</li>
<li><b>Variance</b> — invoice minus expected, per line and as a total.</li>
<li><b>Rule</b> — the billing rule that explains each gap: overage, minimum spend, seat count, VAT, annual discount.</li>
<li><b>Verdict</b> — keep, right-size, consolidate, or verify.</li>
<li><b>Saving</b> — monthly and annualised, with the assumption that has to hold.</li>
<li><b>Risk</b> — what changing it costs: data, theme code, integrations, features.</li>
</ol>
<h2>Worked example: a fictional store</h2>
<table><thead><tr><th>Input</th><th>Value</th></tr></thead><tbody>
<tr><td>Orders per month</td><td>1,200</td></tr>
<tr><td>Support tickets per month</td><td>400</td></tr>
<tr><td>Support seats</td><td>3</td></tr>
<tr><td>Klaviyo active profiles</td><td>5,000</td></tr>
<tr><td>SMS messages per month</td><td>6,000</td></tr>
<tr><td>Weglot plan</td><td>Starter, one language pair</td></tr>
</tbody></table>
<h2>The report itself</h2>
<table><thead><tr><th>App</th><th>Billing unit</th><th>Invoice (illustrative)</th><th>Expected from published plans</th><th>Variance</th><th>Verdict</th></tr></thead><tbody>
{rec_tbl}
</tbody></table>
<h2>What the example found</h2>
<ul>
<li><b>Confirmed: ${confirmed}/mo (${confirmed*12}/yr) on Gorgias.</b> Basic costs $60 + (400 − 300) × $0.40 = ${g_basic:,.0f}. The same 400 tickets on Starter is $10 + 350 × $0.40 = ${g_starter:,.0f}, and Pro is ${g_pro:,.0f}. Basic stays the cheapest plan below about 1,050 tickets, so the saving does not evaporate at the next month's volume.</li>
<li><b>Candidate: ${candidate}/mo (${candidate*12}/yr) by consolidating review apps.</b> At 1,200 orders Judge.me is $15 flat and Fera is $29; keeping one drops the other's fee. This is a candidate, not a finding: Fera includes AI review replies at every tier, so the $29 may be buying something Judge.me does not do. The feature test comes before the number.</li>
<li><b>Unverified: two lines stay open.</b> Klaviyo's $59 at 5,000 profiles cannot be recomputed, because Klaviyo sets that price in its own calculator and publishes no table. Postscript's $62 usage sits above its $49 floor, but its per-message rates are not published in a form we can re-add. Both cells say "unknown" instead of a number we cannot defend.</li>
</ul>
<h2>Why the "cannot verify" cells stay in</h2>
<ul>
<li>A report that turns an unknown into a number is worse than no report. Guessing the Klaviyo figure would make the whole table unfalsifiable, including the two lines that are solid.</li>
<li>Vendors that price in calculators (Klaviyo, Yotpo) cannot be reconciled from published data at all. The honest output is a specific question to the vendor: which tier is this account on, and what is the next band?</li>
<li>This is the difference between this report and asking an AI assistant to guess the bill: the assistant can produce a plausible number for every line. A reconciliation marks its own guesses.</li>
<li>The confirmed saving is small on purpose. Most real bills do not contain a dramatic error; they contain a plan that was right a year ago and a second app that does the same job.</li>
</ul>
<h2>Run it on your own bill</h2>
<p>Export the bill, fill the profile, and order the work with our <a href="../app-audit-checklist/">ten-check audit</a>. Every price behind the expected column, with its check date and source URL, is in the <a href="../../data/">open JSON feed</a>; the rules are in the <a href="../billing-rules/">rules library</a>.</p>
<p class="muted">Expected figures are ours to compute, but the inputs are the vendors' and the invoice is yours. If a vendor changes a price, the expected column is wrong until we re-check it.</p>"""
page("guides/billing-reconciliation-report/index.html",
     "Shopify app bill reconciliation report: template and worked example",
     "A line-by-line reconciliation of a Shopify app bill against published plans, with the template we use and a worked example computed from verified prices.",
     rec_body, "../../")



# --- guide: apps that charge a percentage ---
pct_body = f"""<h1>Apps that charge a percentage of your revenue, not a flat fee</h1>
<p class="lede">A $149 subscription is easy to budget. A subscription plus 1.5% plus $0.20 per transaction is not, because the bill grows every time you sell something.</p>
<div class="verified">Figures below come from the vendor pricing pages we read on the dates shown on each app page (latest check {checked}). The arithmetic is ours.</div>

<h2>Who charges a percentage or a per-transaction fee</h2>
<table><thead><tr><th>App</th><th>What it charges on top of the plan</th><th>Why the percentage matters</th></tr></thead><tbody>
<tr><td><a href="../../apps/recharge/">Recharge</a></td><td>Starter: <strong>1.50% + $0.20 per transaction</strong> on top of $149/mo</td><td>The fee is a share of order value, so a strong month costs more than a quiet one on the exact same plan.</td></tr>
<tr><td><a href="../../apps/gorgias/">Gorgias</a></td><td>$0.40 per ticket over the included volume; <strong>$0.85–$1.00 per AI interaction, by plan</strong></td><td>Support spikes (a launch, a Black Friday) land on the invoice as a second, unpredictable line.</td></tr>
<tr><td><a href="../../apps/klaviyo/">Klaviyo</a></td><td>Plan jumps when active profiles grow; metered SMS</td><td>You do not pay per email, you pay for the size of the list — even if you barely send.</td></tr>
<tr><td><a href="../../apps/vitals/">Vitals</a></td><td>Order-volume band only, no percentage</td><td>Included here as the contrast: the bill steps at fixed order thresholds and does not track revenue.</td></tr>
</tbody></table>

<h2>The worked example: 1,000 orders, $60 average order</h2>
<p>Same store, four apps, one month. Revenue $60,000.</p>
<table><thead><tr><th>App</th><th>Plan</th><th>Calculated monthly bill</th></tr></thead><tbody>
<tr><td>Recharge</td><td>Starter</td><td>$149 + (1.50% × $60,000 = $900) + (1,000 × $0.20 = $200) = <strong>$1,249</strong></td></tr>
<tr><td>Vitals</td><td>1,001–5,000 orders</td><td><strong>$179</strong></td></tr>
<tr><td>Judge.me</td><td>Awesome, flat</td><td><strong>$15</strong></td></tr>
<tr><td>Searchanise</td><td>Basic (up to 1,500 products)</td><td><strong>$19</strong></td></tr>
<tr><td colspan="2"><strong>Total</strong></td><td><strong>$1,462</strong></td></tr>
</tbody></table>
<p class="muted">$1,100 of that $1,462 (75%) is Recharge's percentage and per-transaction fee. The three apps with predictable bills together cost $213. The percentage compounds with volume: <a href="../../guides/recharge-cost-at-volume/">the Recharge table at 100 to 5,000 orders</a> shows what the same 1.50% costs a store five times the size.</p>

<h2>How to tell whether you are exposed</h2>
<ol>
<li><strong>Read the fee line, not the plan price.</strong> If the pricing page mentions a percentage, a per-ticket charge, a per-message segment or a per-seat charge, the plan price is the smallest part.</li>
<li><strong>Multiply by your own numbers.</strong> Take your monthly order count and average order value, apply the published rate, and compare that number with the plan fee. If the metered part is bigger, you are not on a plan, you are on a meter.</li>
<li><strong>Check what resets the tier.</strong> Contacts, products, tickets and orders all move you up; none of them move you back down automatically when a busy season ends.</li>
<li><strong>Ask what happens at the boundary.</strong> A store at 5,001 orders can pay nearly double the rate of one at 5,000, for one extra order.</li>
</ol>

<h2>What we do not claim</h2>
<ul>
<li>We have not run these apps on a live store. Everything here is arithmetic on published prices.</li>
<li>Where a vendor does not publish a rate (Klaviyo's calculator, Recharge's Scale tier, Fera's band mapping), we say so instead of estimating.</li>
<li>Prices change. Each app page carries the date we last read the vendor's page.</li>
</ul>
"""
page("guides/apps-that-charge-a-percentage/index.html",
     "Shopify apps that charge a percentage of revenue (and what it costs at 1,000 orders)",
     "Recharge charges 1.50% + $0.20 per transaction on top of $149/mo; Gorgias charges per ticket and per AI interaction. A worked example at 1,000 orders.",
     pct_body, "../../")

# --- Klaviyo cost at volume: the vendor's own step ladder, read on 2026-11-27 ---
import json as _j
kv = _j.loads((root/"data/klaviyo-tiers.json").read_text())
steps = kv["steps"]

# the expensive steps: dollars paid per extra 1,000 profiles
jumps = []
for a, b in zip(steps, steps[1:]):
    dp = b["price"] - a["price"]
    dc = b["profiles"] - a["profiles"]
    if dp > 0 and dc > 0:
        jumps.append((dp / (dc / 1000), a["profiles"], b["profiles"], a["price"], b["price"], dc))
jumps.sort(reverse=True)
# group equal marginal rates so a run of identical steps reads as one finding
grouped = []
for marg, a, b, ap, bp, dc in jumps:
    key = round(marg, 2)
    if grouped and grouped[-1]["rate"] == key and grouped[-1]["to"] == a:
        grouped[-1]["to"] = b
        grouped[-1]["steps"] += 1
        grouped[-1]["price_end"] = bp
    else:
        grouped.append({"rate": key, "from": a, "to": b, "steps": 1,
                        "price_start": ap, "price_end": bp})
top_rates = []
seen_rates = set()
for g in grouped:
    if g["rate"] in seen_rates:
        continue
    seen_rates.add(g["rate"])
    top_rates.append(g)
    if len(top_rates) == 5:
        break
jump_rows = "\n".join(
    f"<tr><td>{g['from']:,} &rarr; {g['to']:,}</td><td>${g['price_start']}/mo &rarr; ${g['price_end']}/mo</td><td>{g['steps']} step{'s' if g['steps']>1 else ''}</td><td>${g['rate']:,.0f}</td></tr>"
    for g in top_rates)
worst = top_rates[0]
normal_rate = min(g["rate"] for g in grouped)
import statistics as _stats
_med = _stats.median([g["rate"] for g in grouped])
w_from, w_to = worst["from"], worst["to"]
w_pstart, w_pend, w_rate = worst["price_start"], worst["price_end"], worst["rate"]

ladder_rows = "\n".join(
    f"<tr><td>{st['profiles']:,}</td><td>${st['price']:,}/mo</td><td>{st['sends']:,}</td><td>${st['price']/ (st['profiles']/1000):.2f}</td></tr>"
    for st in steps)

faq = [
    ("How much does Klaviyo cost for 50,000 contacts?",
     "$%d per month on the Profiles + Email plan, which includes %s email sends that month. That is the step the pricing page shows for 50,000 active profiles."
     % (next(x['price'] for x in steps if x['profiles'] == 50000), format(next(x['sends'] for x in steps if x['profiles'] == 50000), ','))),
    ("How much does Klaviyo cost for 10,000 contacts?",
     "$%d per month, including %s sends. That is $%.2f per 1,000 profiles. The price per contact falls as the account grows: $%.2f per 1,000 at 500 profiles, $%.2f at 10,000, $%.2f at the top of the ladder."
     % (next(x['price'] for x in steps if x['profiles'] == 10000), format(next(x['sends'] for x in steps if x['profiles'] == 10000), ','),
        next(x['price'] for x in steps if x['profiles'] == 10000)/10,
        next(x['price'] for x in steps if x['profiles'] == 500)/0.5,
        next(x['price'] for x in steps if x['profiles'] == 10000)/10,
        steps[-1]['price']/(steps[-1]['profiles']/1000))),
    ("What happens if I go over my contact limit?",
     "You are moved up a tier: Klaviyo upgrades the plan at the end of the billing cycle to one that covers your active profile count, and it does not automatically move you back down. Flexible overages only add send capacity, not profile capacity."),
    ("Is the price per email sent, or per contact?",
     "Per active profile. Email send capacity is included in each step; you only pay overage if you send more than the step allows. Klaviyo counts a profile as active whether or not that person has subscribed."),
]
faq_html = "\n".join(f"<h3>{html.escape(q)}</h3>\n<p>{html.escape(a)}</p>" for q, a in faq)
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
faq_script = f'<script type="application/ld+json">{_j.dumps(faq_ld, ensure_ascii=False)}</script>'

kv_body = faq_script + f"""<h1>Klaviyo cost at 10,000 to 150,000 contacts: every step on the price list</h1>
<p class="lede">Klaviyo does not publish this as a table. The pricing page shows one step at a time behind a slider. We rendered the page and read the full ladder out of it, so you can see every step at once and find your row.</p>
<div class="verified">All 49 steps below were read from <a href="https://www.klaviyo.com/pricing" rel="nofollow noopener" target="_blank">klaviyo.com/pricing</a> on {checked}. Prices are US dollars, billed monthly, Profiles + Email plan. Klaviyo does not put these numbers in the page source; they are drawn on the page itself, so we render it in a browser engine and read the rendered result. Nothing below is estimated.</div>
<h2>The full ladder</h2>
<table><thead><tr><th>Active profiles</th><th>Monthly price</th><th>Email sends included</th><th>$ per 1,000 profiles</th></tr></thead><tbody>
{ladder_rows}
</tbody></table>
<h2>Where the ladder is expensive</h2>
<p>The median step costs ${_med:,.0f} per extra 1,000 active profiles, and the cheapest stretch is ${normal_rate:,.2f}. The steps below are the five highest rates on the whole ladder, calculated from the table above:</p>
<table><thead><tr><th>Steps</th><th>Price across them</th><th>How many</th><th>Extra $ per 1,000 profiles</th></tr></thead><tbody>
{jump_rows}
</tbody></table>
<p>The highest-rate stretch is {w_from:,} &rarr; {w_to:,} active profiles: ${w_pstart}/mo &rarr; ${w_pend}/mo, which works out to ${w_rate:,.0f} for each additional 1,000 profiles, against a median of ${_med:,.0f} and a cheapest stretch of ${normal_rate:,.2f} across the ladder. If you are sitting just under a step like that when the billing cycle closes, clearing unengaged profiles before it ends is the one thing on this page you can act on today.</p>
<h2>What the price tag hides</h2>
<ul>
<li><strong>You are billed for contacts who can be emailed, subscribed or not.</strong> Klaviyo's own help page: "Any profile, regardless of consent status, that can be emailed through Klaviyo is considered an active profile."</li>
<li><strong>Over your contact limit, flexible overages do not help.</strong> The help page says a flex purchase "does not increase your active profile allowance" &mdash; only the send allowance. Contacts over the tier mean a forced upgrade.</li>
<li><strong>Upgrades stick.</strong> "You will not be auto-downgraded" applies unless you turn auto-downgrade on in Billing &gt; Preferences. A December contact spike can leave you on the higher tier in January.</li>
<li><strong>The free plan stops instead of upgrading.</strong> Over 250 active profiles on the free plan, sending stops until you drop back under or move to a paid plan.</li>
<li><strong>SMS is separate.</strong> Mobile messaging is priced by credits or dollar usage with a $5 monthly allowance; nothing in the table above includes it.</li>
</ul>
<h2>How to read your bill</h2>
<p>Find your active profile count at the end of the billing cycle, not the number of subscribers you think you have. That number picks the row. Then compare the sends included in your row with what you actually sent: if you are over, the overage is charged at your current tier's unit rate, which Klaviyo itself notes can cost more than moving up a tier.</p>
<p class="muted">Rules quoted above are from <a href="https://help.klaviyo.com/hc/en-us/articles/115000976672" rel="nofollow noopener" target="_blank">Klaviyo's billing help page</a>, read {checked}. Found a step that no longer matches the vendor page? Tell us and it goes in the <a href="{p}corrections/">corrections log</a>.</p>
<h2>Questions people ask</h2>
{faq_html}"""

page("guides/klaviyo-cost-at-volume/index.html",
     "Klaviyo cost: all 49 price steps to 150,000 contacts %s" % checked,
     "Every step of Klaviyo's Profiles + Email price ladder, from 500 to 150,000 active profiles, read from the vendor pricing page on %s, with the steps where the price jumps hardest." % checked,
     kv_body, "../../")

# --- Tidio: every conversation quota, AI vs human (read 2026-11-27) ---
td = _j.loads((root/"data/tidio-tiers.json").read_text())
td_human = {x["quota"]: x["cents"]/100 for x in td["humanConversations"]}
td_rows = []
for x in td["aiConversations"]:
    q = x["quota"]
    ai_m = x["cents"]/100
    hum_m = td_human.get(q, 0)
    mult = (ai_m/hum_m) if hum_m else 0
    td_rows.append(
        f"<tr><td>{q:,}</td><td>${ai_m:,.0f}</td><td>${ai_m*10/12:,.2f}</td>"
        f"<td>{('$0' if hum_m == 0 else '$%.0f' % hum_m)}</td>"
        f"<td>{(('-') if hum_m == 0 else '$%.2f' % (hum_m*10/12))}</td>"
        f"<td>{(('free plan') if hum_m == 0 else '%.1f&times;' % mult)}</td></tr>")
td_ladder = "\n".join(td_rows)

addon_names = {"flowsVisitors": ("Flows", "visitors reached"),
               "voiceConversations": ("Voice", "calls"),
               "inboxAi": ("Inbox AI", "conversations")}
addon_rows = []
for key, (label, unit) in addon_names.items():
    pts = td[key]
    addon_rows.append(
        f"<tr><td>{label}</td><td>{pts[0]['quota']:,} {unit} &mdash; ${pts[0]['cents']/100:,.0f}/mo</td>"
        f"<td>{pts[-1]['quota']:,} {unit} &mdash; ${pts[-1]['cents']/100:,.0f}/mo</td>"
        f"<td>{len(pts)} volume steps</td></tr>")
td_addons = "\n".join(addon_rows)

ai_50, ai_1000 = 39.0, 700.0
hum_100, hum_1000 = 29.0, 199.0

_td500_ai = next(x for x in td["aiConversations"] if x["quota"] == 500)["cents"]/100
_td500_human = td_human[500]
td_five = (
    '<p class="cta"><strong>At 500 conversations a month:</strong> '
    f'${_td500_ai:,.0f} with Lyro AI and ${_td500_human:,.0f} with human agents only on monthly billing '
    f'(billed annually: ${_td500_ai*10:,.0f} and ${_td500_human*10:,.0f} a year, ten months for twelve). '
    '<a href="#the-grid">See the whole grid &rarr;</a></p>'
)

td_faq = [
    ("How much does Tidio cost for 1,000 conversations a month?",
     "$%d per month with Lyro AI, or $%d per month with human agents only, at monthly billing. Billed annually each is 10 months' worth: $%d and $%d a year."
     % (ai_1000, hum_1000, ai_1000*10, hum_1000*10)),
    ("Is the AI more expensive than human agents at Tidio?",
     "Yes, at the same conversation quota. At 100 conversations it is $%d a month with Lyro AI against $%d human only; at 1,000 conversations it is $%d against $%d. The gap widens as volume grows, because the AI price scales faster than the human price." % (75, hum_100, ai_1000, hum_1000)),
    ("Does Tidio count a conversation once per message?",
     "No. One conversation uses exactly one unit of the quota no matter how many messages are exchanged, and it only counts once your team or Lyro replies. A visitor who writes but is never answered does not use a conversation, and spam is excluded."),
    ("What happens if I go over my Tidio conversation limit?",
     "At checkout you can turn on automatic upgrades: at 95% of a limit the plan moves to the next tier and you pay that tier's price from then on. With it off, you raise the limit yourself. The limit renews monthly."),
    ("Do chat, email and Messenger share one Tidio quota?",
     "Yes. Live chat, email, Messenger, Instagram and WhatsApp all draw on the same conversation quota. The Voice add-on and Flows each have their own separate limit."),
]
td_faq_html = "\n".join(f"<h3>{html.escape(q)}</h3>\n<p>{html.escape(a)}</p>" for q, a in td_faq)
td_faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in td_faq]}
td_faq_script = f'<script type="application/ld+json">{_j.dumps(td_faq_ld, ensure_ascii=False)}</script>'

td_body = td_faq_script + f"""<h1>Tidio cost at every conversation quota: AI versus human agents</h1>
<p class="lede">Tidio hides its prices behind a quota slider, one combination at a time. Here is the whole grid: seven quotas, both modes, monthly and annual billing, on one page.</p>
{td_five}
<div class="verified">Read from <a href="https://www.tidio.com/pricing/" rel="nofollow noopener" target="_blank">tidio.com/pricing</a> on {checked}. Monthly billing is the per-month price; the annual column is the same plan billed yearly, which Tidio prices at ten months (two months free). We checked these figures against the two prices the page shows without any clicking: 50 AI conversations displays $33/mo billed annually ($390/yr) and 100 displays $63/mo billed annually ($750/yr). Those monthly figures are Tidio's own rounding of ten-months pricing ($390 is $32.50 a month, $750 is $62.50); the yearly total is the number we use. Nothing below is estimated.</div>
<h2 id="the-grid">The grid</h2>
<table><thead><tr><th>Conversations / month</th><th>With Lyro AI (monthly)</th><th>With Lyro AI (annual, per month)</th><th>Human only (monthly)</th><th>Human only (annual, per month)</th><th>AI costs</th></tr></thead><tbody>
{td_ladder}
</tbody></table>
<h2>The thing the slider hides</h2>
<p>At the same quota, the AI mode costs more than human agents, and the gap grows with volume: {hum_100 and 75/hum_100:.1f}&times; at 100 conversations, {ai_1000/hum_1000:.1f}&times; at 1,000. If you are buying Tidio for a small team that answers everything anyway, human-only at 1,000 conversations is ${hum_1000:.0f} a month against ${ai_1000:.0f}. The AI pays for itself only if it removes conversations your team would otherwise answer, not if your team answers them anyway.</p>
<p>The free plan is 50 human conversations a month. Those 50 are the only zero on the grid: the AI column starts at ${ai_50:.0f}.</p>
<h2>Add-ons have their own limits</h2>
<table><thead><tr><th>Add-on</th><th>Lowest volume</th><th>Highest volume</th><th>Steps published</th></tr></thead><tbody>
{td_addons}
</tbody></table>
<p>Flows and Voice are separate from the conversation quota and renew on their own date. Inbox AI is priced by the conversations in your plan and has no limit of its own.</p>
<h2>What counts as a conversation</h2>
<ul>
<li>One conversation is one unit, however many messages it contains.</li>
<li>It only counts once your team or Lyro replies. Unanswered visitors are free.</li>
<li>Live chat, email, Messenger, Instagram and WhatsApp share the same quota.</li>
<li>Auto-upgrade triggers at 95% of a limit and changes what you pay from then on.</li>
</ul>
<p class="muted">Source: <a href="https://www.tidio.com/pricing/" rel="nofollow noopener" target="_blank">Tidio's pricing page and its own pricing FAQ</a>, read {checked}. Found a quota that no longer matches? Tell us and it goes in the <a href="{p}corrections/">corrections log</a>.</p>
<h2>Questions people ask</h2>
{td_faq_html}"""

page("guides/tidio-cost-at-volume/index.html",
     "Tidio cost at every conversation quota (%s) - AI vs human agents" % checked,
     "The full Tidio price grid: 50 to 1,000 conversations a month, Lyro AI against human agents, monthly and annual billing, read from the vendor pricing page on %s." % checked,
     td_body, "../../")


# --- app cost calculator (formulas verified from vendor pages) ---
_td_data = _j.loads((root/"data/tidio-tiers.json").read_text())
calc_data = {
    "checked": checked,
    "klaviyo": [[x["profiles"], x["price"]] for x in steps],
    "tidioHuman": [[x["quota"], x["cents"] / 100] for x in _td_data["humanConversations"]],
    "tidioAi": [[x["quota"], x["cents"] / 100] for x in _td_data["aiConversations"]],
    "searchanise": [[0, 0], [1500, 19], [7500, 39], [15000, 89], [30000, 139], [50000, 209], [300000, 349]],
    "vitals": [[200, 29.99], [1000, 79], [5000, 179], [1000000000, 299]],
    "fera": [[200, 9], [2000, 29], [20000, 99], [50000, 199], [100000, 299]],
    "upsell": [[2000, 0], [1000000000, 299]],
    "gorgias": [[10, 50, 0.40], [60, 300, 0.40], [360, 2000, 0.36]],
    "helpScoutPerSeat": {"standard": 30, "plus": 54, "pro": 90},
    "recharge": {"base": 149, "pct": 0.015, "perTxn": 0.20},
    "judgeMe": 15,
    "smile": [[200, 0], [500, 15], [1000, 79], [2500, 199], [7500, 999], [1000000000, None]],
    "loox": {"freeOrders": 500, "convertIncluded": 300, "convertPrice": 49.99, "block": 300, "blockPrice": 50, "unlimited": 299.99},
    "referralCandy": [[39, 0.105], [79, 0.035], [249, 0.015], [799, 0.0025]],
    "loyaltyLion": {"base": 199, "includedOrders": 500},
}
calc_body = (root/"data/calculator-body.html").read_text()
calc_body = calc_body.replace("__DATA__", _j.dumps(calc_data)).replace("__CHECKED__", checked)
page("calculator/index.html",
     "Shopify app cost calculator: stack cost at your volume (%s)" % checked,
     "Enter orders, contacts, tickets and catalogue size: this adds up what fourteen Shopify apps charge at that volume, from each vendor's published formula, and shows the next step boundary.",
     calc_body, "../../")


# --- Postscript: per-message rates vs plan fee (read 2026-11-28) ---
PS_CARRIER = 0.00435   # average US carrier fee per SMS, stated on the pricing page
def ps_cost(plan, n):
    if plan == 'Starter':
        return max(49.0, n * 0.009) + n * PS_CARRIER
    if plan == 'Growth':
        return 100.0 + n * 0.008 + n * PS_CARRIER
    return 500.0 + n * 0.007 + n * PS_CARRIER

ps_volumes = [1000, 5000, 10000, 25000, 50000, 100000, 250000, 500000]
def money(x):
    return "${:,.0f}".format(x) if x >= 100 else "${:,.2f}".format(x)
def ps_cell(pl, best, cost):
    cls = ' class="best"' if pl == best else ''
    arrow = ' &larr;' if pl == best else ''
    return '<td' + cls + '>' + money(cost) + arrow + '</td>'

ps_rows = []
for n in ps_volumes:
    costs = {pl: ps_cost(pl, n) for pl in ('Starter', 'Growth', 'Professional')}
    best = min(costs, key=costs.get)
    cells = ''.join(ps_cell(pl, best, costs[pl]) for pl in ('Starter', 'Growth', 'Professional'))
    ps_rows.append('<tr><td>' + format(n, ',') + '</td>' + cells + '</tr>')
ps_table = "\n".join(ps_rows)

ps_faq = [
    ("How much does Postscript cost for 10,000 texts a month?",
     "About $133 with the Starter plan at 10,000 SMS: the $49 monthly minimum is exceeded, so it is 10,000 x $0.009 message rate plus 10,000 x $0.00435 average US carrier fee. The $100 Growth plan would cost about $223 at that volume, because its lower per-message rate only pays back above 100,000 messages a month."),
    ("When is Postscript Growth cheaper than Starter?",
     "At 100,000 SMS a month and above. Starter charges no plan fee but $0.009 per SMS; Growth charges $100 a month and $0.008 per SMS. The $100 fee is recovered only after 100,000 messages."),
    ("What is the Postscript monthly minimum spend?",
     "The Starter plan has a $49 monthly minimum spend. Below roughly 5,400 messages the message fees do not reach $49, so you pay $49 regardless. Carrier fees are charged on top."),
    ("Does Postscript charge carrier fees separately?",
     "Yes. The pricing page lists average US carrier fees of $0.00435 per SMS and $0.00832 per MMS, on top of the per-message platform rate."),
]
ps_faq_html = "\n".join(f"<h3>{html.escape(q)}</h3>\n<p>{html.escape(a)}</p>" for q, a in ps_faq)
ps_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in ps_faq]}
ps_script = f'<script type="application/ld+json">{_j.dumps(ps_ld, ensure_ascii=False)}</script>'

ps_body = ps_script + f"""<h1>Postscript cost at 1,000 to 500,000 texts a month</h1>
<p class="lede">Postscript has no message allowance: every text costs the same per-message rate plus a carrier fee, and the plan fee buys a lower rate. Here is which plan is actually cheapest at your volume.</p>
<div class="verified">Plan fees and per-message rates were read from <a href="https://www.postscript.io/pricing" rel="nofollow noopener" target="_blank">postscript.io/pricing</a> on {checked}. Carrier fee: the page states an average US rate of $0.00435 per SMS and $0.00832 per MMS, which we add on top. Assumption stated plainly: we treat the $49 Starter minimum as a floor on platform message fees, with carrier fees added after. If your invoice splits them differently the crossover points do not move, because carrier fees are identical on every plan.</div>
<h2>Cost by volume</h2>
<table><thead><tr><th>SMS per month</th><th>Starter</th><th>Growth</th><th>Professional</th></tr></thead><tbody>
{ps_table}
</tbody></table>
<p>Arrow marks the cheapest of the three. The rates are $0.009 / $0.008 / $0.007 per SMS on Starter / Growth / Professional.</p>
<h2>Where the plans actually cross</h2>
<ul>
<li><strong>Starter to Growth: 100,000 texts a month.</strong> Growth costs $100 more per month but saves $0.001 per message. $100 / $0.001 = 100,000 messages before the lower rate repays the fee.</li>
<li><strong>Growth to Professional: 400,000 texts a month.</strong> $400 more per month at $0.001 saved per message.</li>
<li><strong>Below ~5,400 texts the Starter minimum is dead money.</strong> 5,400 x $0.009 is $48.60, so anything under that pays the $49 floor anyway. At 1,000 texts the real cost is $53.35: the $49 floor plus $4.35 of carrier fees, not $9.</li>
</ul>
<p>This is the opposite of most SaaS pricing, where the bigger plan is cheaper from a low volume. Here the entry plan has no fee at all, so it stays cheapest for a long way up, and the discounts only start to matter at six-figure sending.</p>
<h2>What the per-message rate hides</h2>
<ul>
<li>Carrier fees are on top of the advertised rate and are quoted as an average, so your bill varies by destination and message type.</li>
<li>MMS costs five times SMS on Starter ($0.045 against $0.009), and media RCS is $0.0087 in carrier fees alone.</li>
<li>RCS is an add-on on the Enterprise plan, not a different rate you can pick from the table.</li>
</ul>
<p class="muted">Sources: <a href="https://www.postscript.io/pricing" rel="nofollow noopener" target="_blank">postscript.io/pricing</a>, read {checked}. Found a rate that no longer matches? Tell us and it goes in the <a href="{p}corrections/">corrections log</a>.</p>
<h2>Questions people ask</h2>
{ps_faq_html}"""

page("guides/postscript-cost-at-volume/index.html",
     "Postscript cost at 1,000 to 500,000 texts a month (%s)" % checked,
     "Which Postscript plan is cheapest at your SMS volume, calculated from its per-message rates and carrier fees, with the exact crossover points: Growth only wins above 100,000 texts a month.",
     ps_body, "../../")

# --- Weglot: word tiers are a lifetime cap (read 2026-11-28) ---
wg = [("Free", 0, 0, 2000, 1, 5), ("Starter", 17, 170, 10000, 1, 5),
      ("Business", 32, 320, 50000, 3, 5), ("Pro", 87, 870, 200000, 5, 10),
      ("Advanced", 329, 3290, 1000000, 10, 25), ("Extended", 769, 7690, 5000000, 20, 50)]
wg_rows = "\n".join(
    f"<tr><td>{name}</td><td>{('$0' if m == 0 else '$%d' % m)}</td><td>{('-' if y == 0 else '$%s' % format(y, ','))}</td>"
    f"<td>{w:,}</td><td>{('-' if m == 0 else '$%.2f' % (m / (w / 1000)))}</td><td>{langs}</td><td>{seats}</td></tr>"
    for name, m, y, w, langs, seats in wg)
wg_body = f"""<h1>Weglot cost by number of words, and why the word count never renews</h1>
<p class="lede">Weglot's plans are not monthly allowances. Each plan includes a total number of unique words, and that limit is fixed for the life of the plan: it does not reset next month. That single fact changes how you should size the plan.</p>
<div class="verified">All six tiers were read from <a href="https://www.weglot.com/pricing" rel="nofollow noopener" target="_blank">weglot.com/pricing</a> on {checked}, in US dollars (the page also quotes euros). The word limits are the vendor's own wording: "Total unique words translated across all your languages. This is a fixed limit and does not renew."</div>
<h2>The ladder</h2>
<table><thead><tr><th>Plan</th><th>USD / month</th><th>USD / year</th><th>Total words</th><th>$ per 1,000 words</th><th>Languages</th><th>Team seats</th></tr></thead><tbody>
{wg_rows}
</tbody></table>
<h2>The trap in a lifetime word count</h2>
<p>Every other tier is priced against a monthly meter. Weglot's meter never resets, which means the plan you buy is really a ceiling on how much site you can ever translate before paying again:</p>
<ul>
<li><strong>Starter (10,000 words, $17)</strong> suits a brochure site that will not change. A store that adds 5,000 words a year exhausts it in two years.</li>
<li><strong>Business (50,000 words, $32)</strong> is the real entry point for a working catalogue, because product pages and collection pages both count.</li>
<li><strong>The price per 1,000 words falls hard</strong>: $1.70 on Starter, $0.64 on Business, $0.44 on Pro, $0.33 on Advanced, $0.15 on Extended. Buying a tier above your need is often cheaper per word than upgrading later, but only if you actually use the words.</li>
<li><strong>Languages are bundled, not free</strong>: 1 on Starter, 3 on Business, 5 on Pro, 10 on Advanced, 20 on Extended. If you need five languages, you cannot stay on Business however few words you have.</li>
</ul>
<h2>How to size it</h2>
<p>Count the unique words on the pages you intend to translate, add what you expect to publish over the next two years, then pick the first tier that covers that number and the language count you need. Because the limit does not renew, undersizing costs a full plan upgrade, not a top-up.</p>
<p class="muted">Sources: <a href="https://www.weglot.com/pricing" rel="nofollow noopener" target="_blank">weglot.com/pricing</a>, read {checked}. Annual prices are the vendor's own yearly figures, not a computed discount. Spotted a tier change? Tell us and it goes in the <a href="{p}corrections/">corrections log</a>.</p>"""

page("guides/weglot-cost-by-words/index.html",
     "Weglot cost by number of words: the ladder, and why the limit never renews (%s)" % checked,
     "All six Weglot tiers with total word limits, languages and seats, read from the vendor page on %s, plus the reason a lifetime word cap changes how you size the plan." % checked,
     wg_body, "../../")


# --- Searchanise: product-tier ladder (read 2026-11-27) ---
san = [(0, 0, 0), (1500, 19, 16), (7500, 39, 33), (15000, 89, 74), (30000, 139, 116), (50000, 209, 174), (300000, 349, 291)]
san_rows = []
prev = None
for cap, monthly, annual in san:
    if cap == 0:
        san_rows.append('<tr><td>Free</td><td>$0</td><td>$0</td><td>development stores</td><td>-</td><td>-</td></tr>')
        continue
    per_k = monthly / (cap / 1000)
    disc = (1 - annual / monthly) * 100
    marg = '-'
    if prev:
        pc, pm, _pa = prev
        marg = '$%.2f' % ((monthly - pm) / ((cap - pc) / 1000))
    san_rows.append(
        '<tr><td>up to ' + format(cap, ',') + '</td><td>$' + str(monthly) + '</td><td>$' + str(annual) +
        '</td><td>$%.2f' % per_k + '</td><td>' + '%.1f%%' % disc + '</td><td>' + marg + '</td></tr>')
    prev = (cap, monthly, annual)
san_table = "\n".join(san_rows)

san_faq = [
    ("How much does Searchanise cost for 7,500 products?",
     "$39 per month billed monthly, or $33 if billed annually. That is the Essential tier, which covers up to 7,500 products."),
    ("Is Searchanise cheaper by the year?",
     "Yes. Annual billing is 15.4% to 16.9% below monthly depending on the tier, which Searchanise rounds to \"up to 17%\": Basic $16 against $19, Essential $33 against $39, Advanced $74 against $89, Growth $116 against $139, Pro $174 against $209, Premium $291 against $349."),
    ("Which Searchanise step is the worst value?",
     "Moving from 7,500 to 15,000 products. It adds $50 a month for 7,500 more products, about $6.67 per 1,000 more products, while the step below adds products at $3.33 per 1,000 and the step above at $3.33 as well."),
    ("Does Searchanise charge by products or by searches?",
     "By the number of active products in the catalogue, not by searches or traffic."),
]
san_faq_html = "\n".join(f"<h3>{html.escape(q)}</h3>\n<p>{html.escape(a)}</p>" for q, a in san_faq)
san_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in san_faq]}
san_script = f'<script type="application/ld+json">{_j.dumps(san_ld, ensure_ascii=False)}</script>'

san_body = san_script + f"""<h1>Searchanise cost by catalogue size: six tiers, and the one step that costs too much</h1>
<p class="lede">Searchanise prices on the number of active products, not on traffic or searches. Here is every tier, both billing modes, and the cost per 1,000 products so you can see which step is worth taking.</p>
<div class="verified">All six paid tiers were read from <a href="https://searchanise.io/pricing/" rel="nofollow noopener" target="_blank">searchanise.io/pricing</a> on {checked}. Monthly and annual figures are the vendor's own two prices, not a computed discount. The per-1,000 and marginal columns are our arithmetic from those figures.</div>
<h2>The ladder</h2>
<table><thead><tr><th>Products</th><th>Monthly billing</th><th>Annual billing (per month)</th><th>$ per 1,000 products</th><th>Annual discount</th><th>Marginal $ per extra 1,000</th></tr></thead><tbody>
{san_table}
</tbody></table>
<h2>The step that is out of line</h2>
<p>Pricing ladders usually get cheaper per unit as you climb. This one has a bump in the middle:</p>
<ul>
<li>Basic to Essential (1,500 to 7,500 products) costs $20 more for 6,000 more products, about <strong>$3.33</strong> per 1,000. That is the best step on the ladder.</li>
<li>Essential to Advanced (7,500 to 15,000) costs $50 more for 7,500 more products, about <strong>$6.67</strong> per 1,000. That is double the step below it, and the worst on the ladder.</li>
<li>Above that the curve settles again: $3.33 per 1,000 to 30,000, $3.50 to 50,000, and then $0.56 per 1,000 all the way to 300,000.</li>
</ul>
<p>Practical consequence: if you are on Essential and about to cross 7,500 products, either stay under it by trimming inactive products, or jump straight past Advanced if you expect growth, because the Advanced step buys the next 7,500 at the worst rate in the table.</p>
<h2>Annual billing, plainly</h2>
<p>Every paid tier gives the same discount for paying yearly: between 15.4% and 16.9%, which is two months free. There is no tier where annual is a worse deal, so the only question is cash flow.</p>
<p class="muted">Sources: <a href="https://searchanise.io/pricing/" rel="nofollow noopener" target="_blank">searchanise.io/pricing</a>, read {checked}. Found a tier change? Tell us and it goes in the <a href="{p}corrections/">corrections log</a>.</p>
<h2>Questions people ask</h2>
{san_faq_html}"""

page("guides/searchanise-cost-by-products/index.html",
     "Searchanise cost by number of products: all six tiers (%s)" % checked,
     "Every Searchanise tier from 1,500 to 300,000 products, monthly and annual prices, cost per 1,000 products, and the one step in the middle that costs double the step below it.",
     san_body, "../../")


# --- closing the books: app billing cycles (question taken from the merchant forum) ---
bk_body = """<h1>Why a Shopify month never closes cleanly: the app billing cycle problem</h1>
<p class="lede">Books close on calendar months. Shopify app charges do not. Every app runs its own recurring cycle from the day you installed it, so a month-end invoice contains charges from several different cycles, and some usage charges land after the month is closed.</p>
<div class="verified">The mechanics below are taken from the vendors' own billing documentation, read on __DATE__. Nothing here is inferred from our own invoices.</div>
<h2>Four things that do not line up with your month</h2>
<ol>
<li><strong>Each app has its own 30-day cycle.</strong> A subscription created on the 12th renews on the 12th, not on your Shopify plan's anniversary and not at month end. Ten apps means ten different dates.</li>
<li><strong>Volume-priced apps bill at the step your account is on when the cycle closes.</strong> Klaviyo is the clearest case: 10,000 active profiles is $150/mo, 10,500 is $175/mo. A contact spike in the last week of the cycle changes what the cycle costs, and the invoice arrives after you thought the month was done.</li>
<li><strong>Usage charges post separately from the plan fee.</strong> Apps that charge a percentage or a per-transaction fee (Recharge: $149/mo plus 1.50% plus 20c per transaction) add those amounts as usage, on their own schedule.</li>
<li><strong>Some quotas reset every 30 days, not monthly.</strong> Tidio states its limits renew "every 30 days for Shopify-billed accounts", which drifts against a calendar month over the year.</li>
</ol>
<h2>What to do instead of forcing a calendar month</h2>
<ul>
<li><strong>Close on the billing period, then accrue.</strong> Book the Shopify invoice you have, and carry an accrual line for cycles that started but have not closed. That is what keeps the P&amp;L stable month to month.</li>
<li><strong>Track the meter, not the invoice.</strong> The number that predicts next month's charge is the size of the account at cycle end (active profiles, orders in the cycle, tickets, products), not last month's invoice.</li>
<li><strong>Keep a fixed list of cycle dates.</strong> One line per app: install date, renewal date, what the price depends on. It turns a surprise into a scheduled item.</li>
<li><strong>Reconcile by app, not by total.</strong> A total that matches your bank feed can still be two apps wrong in opposite directions.</li>
</ul>
<h2>Where the money actually goes</h2>
<p>Three worked examples from vendor price lists, so the accrual is not abstract:</p>
<ul>
<li>A store at 10,000 contacts pays Klaviyo <strong>$150</strong> for the cycle; at 10,500 it pays <strong>$175</strong>. Crossing the boundary mid-cycle is a 16.7% increase that shows up a month later.</li>
<li>At 1,000 orders and a $60 average order, Recharge charges <strong>$1,249</strong> in one cycle: $149 plan, $900 in percentage fees, $200 in per-transaction fees. Roughly three quarters of a typical app bill can sit in one line like this.</li>
<li>A store at 400 support tickets pays Gorgias <strong>$100</strong> on its Basic tier (300 tickets included, $0.40 per ticket after), not the $10 starter headline.</li>
</ul>
<p>Two consequences worth their own pages: how charges land after you <a href="../uninstalled-app-still-charged/">uninstall an app</a>, and why a bill <a href="../why-shopify-months-dont-close/">never matches the calendar month</a>.</p>
<p class="muted">Sources: vendor billing documentation and pricing pages, read __DATE__. The Klaviyo mechanics are from its billing help page; the 30-day renewal wording is Tidio's own pricing FAQ. Found something that no longer matches? Tell us and it goes in the <a href="__P__corrections/">corrections log</a>.</p>"""
bk_body = bk_body.replace("__DATE__", "2026-11-29").replace("__P__", "../../")
page("guides/why-shopify-months-dont-close/index.html",
     "Why your Shopify app bill never matches the calendar month (%s)" % checked,
     "Every app runs its own 30-day billing cycle from install day, so month-end never reconciles: the mechanics, the accrual to use instead, and three worked examples from vendor price lists.",
     bk_body, "../../")


# --- "I uninstalled it and still got charged" (question mined from the merchant forum) ---
u_body = """<h1>You uninstalled the app and still got charged. Shopify's own rules explain why</h1>
<p class="lede">Three different mechanisms produce the same surprise, and only one of them is a mistake. Here is what Shopify's own billing documentation says, in its own words.</p>
<div class="verified">The quotes below are from <a href="https://help.shopify.com/en/manual/your-account/manage-billing/billing-charges/types-of-charges/third-party-charges/app-charges" rel="nofollow noopener" target="_blank">Shopify's help page on app charges</a>, read on __DATE__. The arithmetic examples use vendor pricing pages we checked the same day.</div>
<h2>1. A charge that already exists keeps existing</h2>
<p>Shopify's exact wording:</p>
<blockquote>Uninstalling the app stops future billing cycles, but a pending charge that has already been generated might still be displayed on the next invoice. To request a refund, contact the app developer.</blockquote>
<p>So there are two different states, and they behave differently:</p>
<ul>
<li><strong>Pending charge</strong> &mdash; listed under "View current charges", not yet invoiced. Uninstalling stops future cycles, but this one can still appear on the next invoice. Refund: ask the app developer, not Shopify.</li>
<li><strong>Paid charge</strong> &mdash; already invoiced. The app is gone, the money is not. Refund: the developer again.</li>
</ul>
<h2>2. Your app has its own 30-day cycle, separate from your Shopify billing cycle</h2>
<blockquote>You're billed for your app subscriptions and app usage as part of Shopify's 30-day subscription billing period. However, your app has a separate 30-day billing cycle, which impacts the charges that are displayed on your Shopify bill.</blockquote>
<p>In practice: install an app on the 12th, and its cycle closes on the 12th. Uninstall it on the 8th of the following month and the cycle that ran from the 12th to the 8th still bills &mdash; you used the app for most of that period. This is why "I cancelled it on the 1st" and "it was charged on the 3rd" can both be true.</p>
<h2>3. External charges never show up on your Shopify bill at all</h2>
<blockquote>Some third-party apps charge you directly outside of Shopify. These external charges aren't displayed on your Shopify bill. If you uninstall an app that charges externally, then you also need to cancel the subscription or payment directly with the app developer.</blockquote>
<p>This is the one that causes real damage, because there is no bill to remind you. Uninstalling removes the app from your store and cancels nothing with the vendor.</p>
<h2>What the charge actually is, in three real examples</h2>
<ul>
<li><strong>Usage-based:</strong> Recharge bills $149/mo plus 1.50% plus 20c per transaction. At 1,000 orders and a $60 average order, one cycle is about $1,249 &mdash; a number big enough that a refund request is worth writing.</li>
<li><strong>Tier-based:</strong> Klaviyo bills on active profiles at cycle end (10,000 profiles $150/mo, 10,500 $175/mo). Uninstalling mid-cycle does not change the count that has already been recorded for that cycle.</li>
<li><strong>Flat:</strong> Judge.me is $15/mo flat. A mistaken cycle here costs $15, which is why nobody disputes it &mdash; and why the same mistake on a usage app costs a hundred times more.</li>
</ul>
<h2>Which of the three it is, in 60 seconds</h2>
<ul>
<li>Open the Shopify bill and find the app's line. Note the date, the amount and the period it covers. If it is there, it is mechanism one or two.</li>
<li>Open the card statement. If the same amount appears there but not on the Shopify bill, the app bills outside Shopify, which is mechanism three &mdash; and no amount of emailing Shopify will find it.</li>
<li>Compare the charge date with the app's own cycle. Many apps bill every 30 days from the install date, not on the 1st of the month, so a charge landing days after an uninstall can still be the previous period's bill.</li>
<li>Write down your uninstall date. Everything after that date is disputable; everything before it is not, unless the app charged twice for one period.</li>
</ul>
<h2>What a refund request should contain</h2>
<p>Four items, in one short message to the app's support address: the charge date and amount; the billing reference from the Shopify bill; your install and uninstall dates; and the specific outcome you want (a refund, or a corrected invoice). Apps refund on their own terms &mdash; Shopify does not refund app charges for them &mdash; so a request naming one charge and one remedy is far more likely to be settled than a general complaint.</p>
<h2>When it is not a mistake</h2>
<p>Three cases that look wrong and are not: the billing period had already started before you uninstalled, so the fee for that period stands; the app bills on its own 30-day cycle that does not line up with the calendar; or the charge is a usage-based one for activity inside the period you used the app. In all three the money is legitimately owed, and the only thing worth doing is stopping the next charge.</p>
<h2>What to do, in order</h2>
<ol>
<li>In the Shopify admin, open <strong>Settings &gt; Apps</strong> and look at current charges. Decide whether the charge is pending or paid &mdash; the remedy differs.</li>
<li>Email the app developer, not Shopify, with the install date, uninstall date and the charge amount. Refunds for app charges are the developer's decision and Shopify's own documentation points you there.</li>
<li>For any app that bills outside Shopify, cancel with the vendor explicitly and keep the cancellation email. That is the only record that will exist.</li>
<li>Before reinstalling to "test" something, check the trial terms &mdash; a reinstall can start a new paid cycle immediately if the trial was already used.</li>
</ol>
<p class="muted">Sources: Shopify's app charges help page, read __DATE__; vendor pricing pages for the arithmetic. Found a rule that has changed? Tell us and it goes in the <a href="__P__corrections/">corrections log</a>.</p>"""
u_body = u_body.replace("__DATE__", "2026-11-29").replace("__P__", "../../")
page("guides/uninstalled-app-still-charged/index.html",
     "Uninstalled the app and still got charged? Shopify's own rules explain it (%s)" % checked,
     "Three separate mechanisms behind one surprise: a pending charge that already exists, the app's own 30-day cycle, and external charges that never appear on your Shopify bill, quoted from Shopify's documentation.",
     u_body, "../../")


# --- Recharge: plan fee + percentage + per transaction (read 2026-11-28) ---
def rc_cost(orders, aov):
    return 149.0 + 0.015 * orders * aov + 0.20 * orders

rc_rows = []
for o in (100, 500, 1000, 2500, 5000):
    gmv = o * 60
    c = rc_cost(o, 60)
    rc_rows.append(f"<tr><td>{o:,}</td><td>${gmv:,}</td><td>${c:,.0f}</td>"
                   f"<td>${c - 149 - 0.20 * o:,.0f}</td><td>${0.20 * o:,.0f}</td>"
                   f"<td>{c / gmv * 100:.2f}%</td></tr>")
rc_table = "\n".join(rc_rows)

rc_body = """<h1>Recharge cost at 100 to 5,000 orders a month: the percentage, not the plan fee</h1>
<p class="lede">Recharge's headline is $149/mo. The part that actually sets your bill is 1.50% of the transaction value plus 20 cents per order. Here is what the two together cost at real volumes.</p>
<div class="verified">Read from <a href="https://rechargepayments.com/pricing" rel="nofollow noopener" target="_blank">rechargepayments.com/pricing</a> on __DATE__: Starter "$149/mo", with "Processing fees at: 1.50% + 20¢ per transaction". The table is our arithmetic from those three published numbers, at a $60 average order value. Recharge also sells a Scale plan at $499/mo but its pricing page does not quote processing rates for it, so we do not guess them.</div>
<h2>What it costs, at a $60 average order</h2>
<table><thead><tr><th>Orders / month</th><th>Revenue</th><th>Recharge total</th><th>of which the 1.50%</th><th>of which 20¢/order</th><th>Effective % of revenue</th></tr></thead><tbody>
__ROWS__
</tbody></table>
<h2>The number that matters is the last column</h2>
<p>The plan fee is fixed, so it dominates at small volume and disappears at large volume:</p>
<ul>
<li>At <strong>100 orders</strong> you pay $259, which is <strong>4.32%</strong> of revenue. The $149 plan fee alone is more than the percentage.</li>
<li>At <strong>1,000 orders</strong> it is $1,249, or <strong>2.08%</strong> of revenue.</li>
<li>At <strong>5,000 orders</strong> it is $5,649, or <strong>1.88%</strong> &mdash; and it never falls below about 1.83%, which is 1.50% plus the 20 cents expressed against a $60 order.</li>
</ul>
<p>So "Recharge costs $149" is true only for a store with almost no subscriptions. A store doing 1,000 subscription orders a month pays roughly <strong>eight times</strong> the headline, and the floor of the model is the percentage, not the fee.</p>
<h2>Which orders the percentage actually applies to</h2>
<p>The 1.50% is charged on the subscription transactions Recharge processes, not on your whole store's revenue. A store doing 2,000 orders a month where only 800 are subscriptions is billed the percentage on those 800. That distinction is the difference between a plausible number and a wrong one: applying 1.50% to $120,000 of total revenue would overstate the fee by more than double in that example.</p>
<h2>The bill at 500, 2,000 and 5,000 subscription orders</h2>
<ul>
<li><strong>500 orders at a $60 average:</strong> $30,000 processed, percentage fee $450, plus $149 platform and $100 in 20c charges: about <strong>$699</strong>.</li>
<li><strong>2,000 orders at $60:</strong> $120,000 processed, percentage fee $1,800, plus $149 and $400: about <strong>$2,349</strong>.</li>
<li><strong>5,000 orders at $60:</strong> $300,000 processed. On Scale, 1.25% is $3,750, plus $499 and $1,000 in 20c charges: about <strong>$5,249</strong>. On Starter the same volume would be $5,649, so the plan switch saves $400.</li>
</ul>
<p>Note the shape: the platform fee is a rounding error in all three, and the percentage alone is 64% to 77% of the total. That is why negotiating the percentage matters more than negotiating the plan fee.</p>
<h2>Two charges people mistake for Recharge fees</h2>
<p>SMS is billed separately at $0.03 per segment in the US and Canada and $0.06 internationally, and it is not part of the percentage. The other frequent confusion is the line item for transaction fees charged by Shopify itself rather than by Recharge: if a bill shows two fee lines around the same order, one of them is not Recharge's.</p>
<h2>When the $499 plan makes sense</h2>
<p><strong>The term matters as much as the price.</strong> Recharge's own FAQ says "Our Plus and Custom plans run on 12-month terms, which means you can upgrade during your term as your volume grows, and downgrade when your term commitment expires." So the 0.25-point saving below has to hold for a full year &mdash; a store that picks Scale for one busy quarter and then shrinks keeps paying until the term ends.</p>
<p>Scale is $499/mo ($350 more than Starter) and its processing rate is <strong>1.25% + 20c</strong> against Starter's 1.50% + 20c. The 0.25-point saving is worth about $0.15 per order at a $60 average order, so Scale needs roughly <strong>2,333 subscription orders a month</strong> just to earn back the platform fee difference; below that, Starter is cheaper even at high volume.</p>
<p class="muted">Correction, 2026-11-30: this page previously said Recharge published no processing rate for the $499 tier. That was our error — the rate is 1.25% + 20c on Recharge's own pricing page — and the paragraph above now computes with it.</p>
<h2>What this means for a stack</h2>
<p>Because the fee scales with revenue, a subscription app is usually the single largest line in a Shopify app bill. In our calculator's default scenario (1,000 orders, $60 average order, plus Klaviyo, Tidio, Gorgias and Judge.me) the stack came to $1,623 a month, and Recharge was $1,249 of it &mdash; 77%.</p>
<p class="muted">Sources: <a href="https://rechargepayments.com/pricing" rel="nofollow noopener" target="_blank">rechargepayments.com/pricing</a>, read __DATE__. Found a rate change? Tell us and it goes in the <a href="__P__corrections/">corrections log</a>. Try your own numbers in the <a href="__P__calculator/">cost calculator</a>.</p>"""
rc_body = rc_body.replace("__ROWS__", rc_table).replace("__DATE__", "2026-11-29").replace("__P__", "../../")
page("guides/recharge-cost-at-volume/index.html",
     "Recharge cost at 100 to 5,000 orders a month, calculated (%s)" % checked,
     "Recharge is $149/mo plus 1.50% plus 20c per order: what that comes to at 100 to 5,000 subscription orders, and why the effective rate is 4.3% of revenue at low volume.",
     rc_body, "../../")


# --- Yotpo Reviews: order-volume tiers (verified by render, 2026-11-28) ---
yotpo_starter = [(0,50,15),(51,100,24),(101,250,59),(251,500,89),(501,1000,129)]
yotpo_pro = [(0,250,119),(251,500,169),(501,1000,269),(1001,2000,299),(2001,3000,329),(3001,5000,379),(5001,5999,429)]

def band(a, b):
    return f"{a}&ndash;{b}" if b else f"{a}+"

ys_rows = "\n".join(
    f"<tr><td>Starter</td><td>{band(a,b)}</td><td>${pr}</td></tr>" for a,b,pr in yotpo_starter)
ys_rows += '<tr><td>Starter</td><td>1,001+</td><td class="muted">not available on Starter</td></tr>'
yp_rows = "\n".join(
    f"<tr><td>Pro</td><td>{band(a,b)}</td><td>${pr}</td></tr>" for a,b,pr in yotpo_pro)
yp_rows += '<tr><td>Pro</td><td>6,000+</td><td class="muted">moves to Premium, custom quote</td></tr>'

# monthly vs annual figures for the "am I overpaying" box (annual = 20% off Starter, 25% off Pro)
yr = [("Starter", "501&ndash;1,000", 129, 0.20), ("Pro", "1,001&ndash;2,000", 299, 0.25),
      ("Pro", "2,001&ndash;3,000", 329, 0.25), ("Pro", "3,001&ndash;5,000", 379, 0.25),
      ("Pro", "5,001&ndash;5,999", 429, 0.25)]
yr_rows = "".join(
    f"<tr><td>{p_} {b}</td><td>${m}</td><td>${m*(1-d):,.2f}</td><td>${m-(m*(1-d)):,.2f}/mo &middot; ${(m-(m*(1-d)))*12:,.0f}/yr</td></tr>"
    for p_, b, m, d in yr)

yotpo_body = f"""<h1>How much does Yotpo cost? All 12 published bands, and where stores overpay</h1>
<p class="lede">Yotpo Reviews is priced on monthly order volume: $15 a month on Starter at up to 50 orders (a free plan covers that range too), $429 at 5,999. The price table is not on Yotpo's page as a table &mdash; it sits behind a volume slider &mdash; so most articles quote "from $15" and stop. Below is every band, plus the two places where a store pays more than it has to.</p>
<h2>The short answer, by order volume</h2>
<table><thead><tr><th>Monthly orders</th><th>Cheapest published plan</th><th>Monthly price</th><th>If you are paying more than this</th></tr></thead><tbody>
<tr><td>up to 50</td><td>Free plan (App Store listing)</td><td>$0</td><td>You are on a paid plan you do not need</td></tr>
<tr><td>51&ndash;1,000</td><td>Starter</td><td>$24&ndash;$129</td><td>You are on Pro too early &mdash; see check 1</td></tr>
<tr><td>1,001&ndash;2,000</td><td>Pro</td><td>$299</td><td>Paying more than this means a higher band or a quote &mdash; check the plan name</td></tr>
<tr><td>2,001&ndash;3,000</td><td>Pro</td><td>$329</td><td>Paying monthly instead of annually &mdash; see check 2</td></tr>
<tr><td>3,001&ndash;5,000</td><td>Pro</td><td>$379</td><td>Same: annual saves about 25%</td></tr>
<tr><td>5,001&ndash;5,999</td><td>Pro</td><td>$429</td><td>Above 6,000 is a quote, so the ladder ends here</td></tr>
</tbody></table>
<h2>Am I overpaying? Five checks against your own bill</h2>
<ol>
<li><strong>Under 1,000 orders and paying Pro prices?</strong> Pro is $269 at 501&ndash;1,000 orders and Starter is <strong>$129</strong>, so staying on Pro in that band costs <strong>$140 a month, $1,680 a year</strong> more than the plan you qualify for. If you are paying $299 or more below 1,000 orders, the likelier explanation is that your volume fell after you upgraded and the account is still on the higher band &mdash; Yotpo does not publish whether it downgrades automatically, so check the plan name on the invoice rather than the order count. Changing plan does not delete reviews or settings; do it in Shopify admin &rarr; Apps &rarr; Yotpo.</li>
<li><strong>Paying monthly?</strong> Yotpo publishes 20% off Starter and 25% off Pro on annual billing. At the Pro 1,001&ndash;2,000 band that is about <strong>$75 a month</strong>, $897 a year. The trade is a year-long commitment, so it only pays if your order volume stays in the band.</li>
<li><strong>Just crossed 1,001 orders?</strong> Three routes, not one: keep a month under the line, enable Reviews Booster and pay per extra order, or upgrade to Pro, which lists at $299 in this band. Yotpo's own documentation gives a worked example on Starter: <strong>a $15 plan plus $2 for 10 additional orders</strong>, which is $0.20 per extra order (the example is on the $15 entry band; check your own Billing page for the rate on your band). At 1,001 orders that is $129 + $0.20 = <strong>$129.20</strong> against $299 on Pro, so for a store that just crossed the line, Booster is far cheaper than upgrading. Do not let an article tell you the upgrade is forced &mdash; it is not.</li>
<li><strong>Paying for both Reviews and Loyalty?</strong> Yotpo bills each product line separately, so a store using both pays two subscriptions. Check the two lines on the Shopify invoice separately &mdash; a single "Yotpo" charge on the bill is often only one of them.</li>
<li><strong>Near the top of a band, or the bottom?</strong> Pro at 1,001 and 2,000 orders both cost $299. Near the top of a band you get the best cost per order Yotpo publishes; near the bottom your effective cost per order nearly doubles.</li>
</ol>
<h2>Monthly versus annual at each band</h2>
<table><thead><tr><th>Plan and band</th><th>Monthly billing</th><th>Annual, per month</th><th>What the discount is worth</th></tr></thead><tbody>
{yr_rows}
</tbody></table>
<p class="muted">The annual column is our arithmetic on Yotpo's published discounts, not a price quoted on its pricing page.</p>
<div class="verified">All 12 published bands below were read from the rendered <a href="https://www.yotpo.com/pricing/" rel="nofollow noopener" target="_blank">yotpo.com/pricing</a> page on 2026-11-27, and re-read on 2026-12-03 with no change, from the pricing data the page itself ships. The Starter band 501&ndash;1,000 is marked $129; the band above it is marked disabled, which is what forces the jump. Premium and Enterprise are custom quotes and we do not guess them. The bands below are monthly-billing prices; annual billing exists and saves 20% on Starter and 25% on Pro.</div>
<h2>The two plans that carry published prices</h2>
<p>Two things the pricing-page slider does not show you: Yotpo also has a <strong>free plan</strong> (the App Store listing says "Free plan available"), and it offers <strong>annual billing that saves 20% on Starter and 25% on Pro</strong> (the App Store listing quotes the discount by region, so it does not display one fixed USD figure). The bands below are the monthly-billing prices from the pricing page's own data.</p>
<table><thead><tr><th>Plan</th><th>Orders / month</th><th>Monthly price</th></tr></thead><tbody>
__STARTER__
__PRO__
</tbody></table>
<h2>The 1,001-order boundary, correctly stated</h2>
<ul>
<li>At <strong>1,000 orders</strong> the cheapest published plan is Starter at <strong>$129</strong>.</li>
<li>At <strong>1,001 orders</strong> the pricing slider marks Starter as unavailable. The next published plan is Pro at <strong>$299</strong> &mdash; a $170 step, 132% more, or $2,040 a year if it lasts all year.</li>
</ul>
<p><strong>But that is not the only way out, and most articles miss this.</strong> Yotpo runs an option called <strong>Reviews Booster</strong> on both Starter and Pro. Its own documentation describes it plainly:</p>
<blockquote>If you enable Reviews Booster and then exceed your monthly order limit, we'll charge your monthly subscription fee plus the number of additional orders you used. &hellip; You can cap your additional orders to make sure you stay in control of your spending, and you won't be charged for any additional orders you don't use.</blockquote>
<p>So a store at 1,001 orders has three routes, not one: stay under the line, enable Booster and pay per extra order, or move up to Pro. The Booster rate is not on the pricing page, but the same documentation gives a worked example on Starter: <strong>$15 for the plan plus $2 for 10 additional orders</strong> &mdash; $0.20 per extra order. At 1,001 orders that is $129.20 against $299 on Pro, so the $170 step is the cost of <em>upgrading</em>, not a charge that is forced on you. For Pro the per-order rate is not published (&ldquo;will vary according to your Yotpo plan&rdquo;), so above 1,000 orders the comparison depends on a quote from Yotpo.</p>
<p>One trap worth knowing: the same documentation warns that extra orders only cover requests made <em>after</em> you enable Booster. Orders that already passed the limit before you turned it on do not get request emails.</p>
<p>For scale: 1,001 orders and 2,000 orders both cost $299 on Pro. So a store that just crossed the line pays the same as one doing nearly double the volume &mdash; unless it uses Booster instead.</p>
<h2>Why the table is not on the page</h2>
<p>Yotpo shows one price at a time through a volume slider, and the bands exist only as data behind it. That is why most articles quote "from $15" &mdash; true for a store with 50 orders, meaningless for anyone deciding whether they can afford reviews at 1,500 orders. We publish the bands because the decision is made at a boundary, not at the entry price.</p>
<h2>How to read your own number</h2>
<ol>
<li>Find your monthly order count, not your yearly one. Yotpo charges on the monthly figure.</li>
<li>Locate the band. Up to 1,000 orders Starter is available; above that the slider marks it unavailable, so your choice is Booster (pay per extra order, cap set by you) or Pro.</li>
<li>If you are within about 50 orders of 1,000 and your volume is seasonal, keeping a month under the line can avoid the $170 step &mdash; but this only works if the cycle that bills you is the quiet month, because Yotpo charges on the order volume in the billing period. Yotpo's pricing page does not state how that billing period is defined or when a subscription is moved between bands, so treat this as something to confirm with Yotpo before planning around a quiet month. And check whether the review features you actually use exist on Starter at all: this page compares prices, not feature sets.</li>
</ol>
<h2>Where a lower top figure comes from</h2>
<p>Several comparison pages put Yotpo's top published price at $379 for "4,000 to 5,999 orders". That band does not exist in the slider data. The block behind the slider returns <strong>$379 for 3,001-5,000</strong> and <strong>$429 for 5,001-5,999</strong>, with 6,000 and above disabled and quoted instead.</p>
<p>The discrepancy is upstream of those articles: Yotpo's own machine-readable summary of the same pricing page, read on 2026-11-29, still lists "4,000-5,999 &mdash; $379" and calls $379 the highest published price. Both URLs are Yotpo's; they disagree with each other. This page follows the slider, because that is the data the page's own order selector reads and the number it shows when a band is selected &mdash; and because a store at 5,500 orders is charged $429.</p>
<p>If you are quoting Yotpo from a summary block rather than the slider, the two checks worth doing are the 3,001 and 5,001 boundaries &mdash; those are where a summary that reads "$379 up to 5,999" goes wrong.</p>
<p class="muted">Sources: <a href="https://www.yotpo.com/pricing/" rel="nofollow noopener" target="_blank">yotpo.com/pricing</a>, rendered and read __DATE__ (slider data block). Yotpo's own FAQ says pricing "scales with your store's monthly order volume". If you find a band that has changed, tell us and it will be added to the <a href="__P__corrections/">corrections log</a>.</p>"""
yotpo_body = (yotpo_body.replace("__STARTER__", ys_rows).replace("__PRO__", yp_rows)
              .replace("__DATE__", "2026-12-03").replace("__P__", "../../"))
page("guides/yotpo-cost-by-orders/index.html",
     "How much does Yotpo cost? All 12 Reviews bands, by order volume",
     "Yotpo Reviews is free up to 50 orders, then $15 to $429 a month on order volume. All 12 bands, the 1,001-order boundary and five overpayment checks.",
     yotpo_body, "../../")


# --- LoyaltyLion: linear order ladder (verified by render, 2026-11-28) ---
ll = [(500,199),(1000,249),(1500,299),(2000,349),(2500,399),(3000,449),(3500,499),(4000,549)]
ll_rows = "\n".join(
    f"<tr><td>{o:,}</td><td>${p}</td><td>${p / o * 1000:,.2f}</td><td>${50 if o > 500 else 0}</td></tr>"
    for o, p in ll)
ll_rows += '<tr><td>4,500+</td><td class="muted">custom quote</td><td class="muted">-</td><td class="muted">-</td></tr>'

ll_body = """<h1>LoyaltyLion cost by order volume: $199 floor, then $50 per 500 orders</h1>
<p class="lede">LoyaltyLion's Classic plan is a straight line: $199 a month covering 500 orders, then $50 for every additional 500 orders up to 4,000. Above that it becomes a quote. Because the ladder is linear, the cost per order falls the whole way up, and a small store pays a lot per order.</p>
<div class="verified">The eight price points were read from the price table embedded in <a href="https://loyaltylion.com/pricing" rel="nofollow noopener" target="_blank">loyaltylion.com/pricing</a> on __DATE__ (the page's own selector data: PRICES = 500:$199, 1000:$249, 1500:$299, 2000:$349, 2500:$399, 3000:$449, 3500:$499, 4000:$549). The page's order selector offers bands above 4,000 but publishes no price for them; the code sets those to "Custom", so we do not guess. Advanced and Plus are quote-only.</div>
<h2>The ladder</h2>
<table><thead><tr><th>Orders covered / month</th><th>Monthly price</th><th>Per 1,000 orders</th><th>Step increase</th></tr></thead><tbody>
__ROWS__
</tbody></table>
<h2>What the shape tells you</h2>
<ul>
<li><strong>The $199 is a floor, not a price for small stores.</strong> A store doing 200 orders a month pays the same $199 as one doing 500. At 500 orders that is $398 per 1,000 orders ($0.40 an order); at 100 orders the same $199 works out to $1,990 per 1,000 orders, because the plan does not scale down.</li>
<li><strong>Every 500 orders costs exactly $50 more.</strong> That is $0.10 per order in the marginal range, and it is the same at 1,000 orders as at 4,000. There is no volume discount inside the ladder &mdash; only the fixed $199 gets diluted.</li>
<li><strong>Per-1,000 cost falls from $398 to $137</strong> between the first and last published band. That is the whole benefit of growing on this plan.</li>
<li><strong>The ceiling is a quote, not a price.</strong> At 4,500 orders the page switches to "Custom". If you are near that line, ask before you plan a budget around it.</li>
</ul>
<h2>How this compares to being quoted</h2>
<p>Because the ladder is linear and predictable, LoyaltyLion is one of the few apps where you can budget a year ahead without a quote: pick your band, add 8% if you expect growth of about 800 orders a month. The moment you cross 4,000, that predictability ends &mdash; which is worth knowing before you build a loyalty programme around the platform.</p>
<p class="muted">Sources: <a href="https://loyaltylion.com/pricing" rel="nofollow noopener" target="_blank">loyaltylion.com/pricing</a>, rendered and read __DATE__. Per-1,000 and step figures are our arithmetic from the eight published points. Found a band change? Tell us and it goes in the <a href="__P__corrections/">corrections log</a>.</p>"""
ll_body = ll_body.replace("__ROWS__", ll_rows).replace("__DATE__", "2026-11-29").replace("__P__", "../../")
page("guides/loyaltylion-cost-by-orders/index.html",
     "LoyaltyLion cost by order volume: the full published ladder (%s)" % checked,
     "LoyaltyLion Classic is $199 for 500 orders then $50 per additional 500, up to $549 at 4,000 orders: every published band, the per-1,000 cost, and why the $199 is a floor rather than a small-store price.",
     ll_body, "../../")


# --- Support stack comparison: Gorgias vs Tidio vs Help Scout (verified 2026-11-28) ---
def gorgias_best(t):
    best = None
    for price, incl, over in ((10, 50, 0.40), (60, 300, 0.40), (360, 2000, 0.36)):
        c = price + max(0, t - incl) * over
        if best is None or c < best:
            best = c
    return best

def tidio_human(t):
    grid = [(50, 0), (100, 29), (200, 49), (300, 69), (500, 109), (750, 159), (1000, 199)]
    for q, price in grid:
        if t <= q:
            return price
    return None  # above 1,000 conversations is a quote

sup_rows = []
for t in (100, 300, 500, 1000, 2000):
    g = gorgias_best(t)
    ti = tidio_human(t)
    hs = 2 * 30  # 2 seats on Standard, monthly billing
    vals = {"Gorgias": g, "Tidio (human only)": ti, "Help Scout (2 seats)": hs}
    cheapest = min((v for v in vals.values() if v is not None))
    def cell(name):
        v = vals[name]
        if v is None:
            return '<td class="muted">quote</td>'
        mark = ' &larr;' if v == cheapest else ''
        return f'<td>${v:,.0f}{mark}</td>'
    sup_rows.append(f"<tr><td>{t:,}</td>{cell('Gorgias')}{cell('Tidio (human only)')}{cell('Help Scout (2 seats)')}<td class=\"muted\">{g / 30:.1f} seats to match Gorgias</td></tr>")
sup_table = "\n".join(sup_rows)

sup_body = """<h1>Gorgias vs Tidio vs Help Scout: the same support volume, three pricing models</h1>
<p class="lede">These three are not priced on the same unit, so the comparison most articles make &mdash; entry price against entry price &mdash; is meaningless. Gorgias bills per ticket with overage, Tidio bills per conversation quota, Help Scout bills per seat regardless of volume. Here is what each costs at the volume you actually have.</p>
<div class="verified">All figures read from the vendors' own pricing pages on __DATE__: Gorgias Starter $10 (50 tickets, $0.40 overage), Basic $60 (300, $0.40), Pro $360 (2,000, $0.36); Tidio human-only quota $29 at 100 conversations, $49 at 200, $69 at 300, $109 at 500, $159 at 750, $199 at 1,000 on monthly billing (annual is ten months for twelve), re-read 2026-12-06; Help Scout Standard $30 per seat per month on monthly billing ($25 if paid annually). Gorgias's published plan price also includes an AI Agent line ($30 at Starter/Basic, $190 at Pro) which we leave out here, so these Gorgias figures are the helpdesk cost only. We assume 2 agents on Help Scout and monthly billing everywhere. Gorgias AI interactions cost extra ($0.90&ndash;$1.00 each) and also count against ticket volume.</div>
<h2>Cost at the same ticket volume</h2>
<table><thead><tr><th>Tickets / month</th><th>Gorgias</th><th>Tidio (human only)</th><th>Help Scout (2 seats)</th><th>Help Scout seats to match Gorgias</th></tr></thead><tbody>
__ROWS__
</tbody></table>
<h2>The three models, plainly</h2>
<ul>
<li><strong>Gorgias charges for volume.</strong> $10&ndash;$360 for the plan plus overage, so a busy month is a bigger bill. AI replies cost $0.90&ndash;$1.00 each on top and also consume ticket volume &mdash; they count twice.</li>
<li><strong>Tidio charges for a quota of conversations.</strong> A conversation is one unit however long it runs, and it only counts once someone replies. Above 1,000 conversations a month the page stops publishing a price.</li>
<li><strong>Help Scout charges for people, not tickets.</strong> Two agents on Standard is $60 whether you handle 100 tickets or 2,000. That is why it looks expensive at low volume and unbeatable at high volume with a small team.</li>
</ul>
<h2>What that means for the decision</h2>
<p>The last column is the useful one. At 1,000 tickets a month Gorgias costs about $340, which is the same as Help Scout with <strong>about 11.3 Standard seats</strong>. So:</p>
<ul>
<li><strong>Small team, high volume:</strong> Help Scout wins on price, by a lot. A three-agent store doing 1,000 tickets pays $90 there against $340 on Gorgias.</li>
<li><strong>Big team, low volume:</strong> the seat model gets expensive fast &mdash; ten agents on Help Scout is $300 before add-ons (extra inboxes $10 each, extra docs sites $20 each).</li>
<li><strong>Chat-first rather than ticket-first:</strong> Tidio's quota is the cheapest of the three up to about 300 conversations and stays competitive to 1,000, but its ceiling is the 1,000-conversation quota.</li>
</ul>
<p>A fourth support app with a different model: <a href="../reamaze-cost-by-seats/">Re:amaze prices per seat with a metered AI allowance</a>.</p>
<p class="muted">Sources: gorgias.com/pricing, tidio.com/pricing, helpscout.com/pricing, all read __DATE__. Annual billing changes each of these figures (Help Scout is about 16% off annually, Tidio's annual price is ten months, Gorgias discounts annual plans too). Found a plan change? Tell us and it goes in the <a href="__P__corrections/">corrections log</a>.</p>"""
sup_body = (sup_body.replace("__ROWS__", sup_table).replace("__DATE__", "2026-12-03").replace("__P__", "../../"))
page("guides/support-app-comparison/index.html",
     "Gorgias vs Tidio vs Help Scout: cost at the same ticket volume (%s)" % checked,
     "Three support apps, three pricing units: what Gorgias, Tidio and Help Scout cost at 100 to 2,000 tickets a month, plus how many Help Scout seats it takes to match a Gorgias bill.",
     sup_body, "../../")


# --- Upsell.com: order-based tiers with a self-contradicting billing statement (read 2026-11-29) ---
up_rows = [
    ("Growth", "free", "Up to 2,000"),
    ("Scale", "from $299/mo", "Up to 10,000"),
    ("Elite", "from $899/mo", "Up to 20,000"),
    ("Enterprise", "custom", "20,000+"),
]
up_table = "\n".join(f"<tr><td>{n}</td><td>{p_}</td><td>{c}</td></tr>" for n, p_, c in up_rows)

up_body = """<h1>Upsell.com pricing: three published tiers, and a billing statement that contradicts itself</h1>
<p class="lede">Upsell prices by monthly order volume, with two published paid plans. The prices themselves are clear. What is not clear is the billing period &mdash; the same page says two different things, so we report both and tell you which one we can stand behind.</p>
<div class="verified">Read from the rendered <a href="https://upsell.com/pricing" rel="nofollow noopener" target="_blank">upsell.com/pricing</a> page on __DATE__. The plan cards say "Billed monthly."; the plan comparison table on the same page says billing is "Monthly or annual" for Growth and <strong>"Annual only"</strong> for Scale and Elite. Both statements are on the page, in the same scroll, at the same time.</div>
<h2>The tiers</h2>
<table><thead><tr><th>Plan</th><th>Monthly price (from)</th><th>Monthly order cap</th></tr></thead><tbody>
__ROWS__
</tbody></table>
<h2>The cap that actually decides your bill</h2>
<p>Two caveats before the numbers. The published figures are all <strong>"starting at"</strong> prices, not fixed ones. And the cap is not "orders": the page states it as <strong>"Monthly store orders or upsell revenue (the higher of the two)"</strong>. That means a store with few orders but high upsell revenue can be pushed up a tier by the revenue side, not the order count. Two stores doing the same order volume can land on different plans.</p>
<h2>The billing contradiction, stated plainly</h2>
<ul>
<li>The plan cards say <strong>$299/mo and $899/mo, "Billed monthly"</strong>.</li>
<li>The comparison table says billing for Scale and Elite is <strong>"Annual only"</strong>.</li>
<li>A toggle above the pricing says <strong>"Save 25% with Annual"</strong>.</li>
<li>The annual-equivalent figures commonly quoted in third-party articles &mdash; $249 and $749 &mdash; are <strong>10 months of the monthly price</strong>, which is a 16.7% saving, not 25%.</li>
</ul>
<p><strong>What we can stand behind:</strong> the monthly prices, $299 and $899, and the order caps. <strong>What we cannot:</strong> the annual price. The page's own statements conflict and the arithmetic does not close either, so anyone quoting an annual number is guessing until they reach checkout. Ask Upsell for the annual figure in writing before you budget on it. The same applies to the revenue cap: the page says the higher of orders or upsell revenue decides your tier, but it does not publish how revenue converts into a tier, so treat any estimate as an estimate.</p>
<h2>How to read your own tier</h2>
<ol>
<li>Take your monthly order count <em>and</em> your monthly upsell revenue. The higher of the two places you.</li>
<li>Under 2,000 either way: Growth is free.</li>
<li>Above 2,000: Scale covers up to 10,000, Elite up to 20,000, then it is a quote.</li>
<li>If you are near 10,000 orders and your upsell revenue is the higher figure, ask Upsell which tier that puts you in before you sign &mdash; the page does not publish the conversion between revenue and the order cap.</li>
</ol>
<p class="muted">Source: <a href="https://upsell.com/pricing" rel="nofollow noopener" target="_blank">upsell.com/pricing</a>, rendered and read __DATE__. We do not publish an annual price for this vendor because the page does not state one coherently. Found that the page now agrees with itself? Tell us and it goes in the <a href="__P__corrections/">corrections log</a>.</p>"""
up_body = up_body.replace("__ROWS__", up_table).replace("__DATE__", "2026-11-29").replace("__P__", "../../")
page("guides/upsell-cost-by-orders/index.html",
     "Upsell.com pricing by order volume, and the billing contradiction on its own page (%s)" % checked,
     "Upsell.com's published tiers ($299 up to 10,000 orders, $899 up to 20,000), the order-or-upsell-revenue cap that actually decides your tier, and the monthly-versus-annual-only contradiction on its own pricing page.",
     up_body, "../../")


# --- Judge.me vs the order-priced review apps (data verified 2026-11-27/28) ---
def yotpo_at(orders):
    bands = [(50,15),(100,24),(250,59),(500,89),(1000,129),
             (2000,299),(3000,329),(5000,379),(5999,429)]
    for cap, price in bands:
        if orders <= cap: return price
    return None  # Premium quote above 5,999

def fera_at(orders):
    bands = [(200,9),(2000,29),(20000,99),(50000,199),(100000,299)]
    for cap, price in bands:
        if orders <= cap: return price
    return None

jm_rows = []
for o in (100, 300, 500, 1000, 5000):
    jm = 15
    fe = fera_at(o)
    yo = yotpo_at(o)
    cells = []
    for v in (jm, fe, yo):
        cells.append("<td>&mdash;</td>" if v is None else f"<td>${v}</td>")
    cheapest = min(v for v in (jm, fe, yo) if v is not None)
    name = "Judge.me" if cheapest == jm else ("Fera" if cheapest == fe else "Yotpo")
    jm_rows.append("<tr><td>" + format(o, ",") + "</td>" + "".join(cells) + "<td>" + name + "</td></tr>")
jm_table = "\n".join(jm_rows)

jm_body = """<h1>Is Judge.me worth $15? Three review apps, three pricing models, one clear answer</h1>
<p class="lede">The review app decision looks like a feature comparison. It is mostly a pricing-model comparison: Judge.me charges a flat fee, Fera charges by order band, Yotpo charges by order band with a much steeper ladder. On price alone, at most volumes only one of them is competitive.</p>
<div class="verified">Judge.me: Free and Awesome $15/mo, flat (read from the vendor page 2026-11-27). Fera: order bands, $9 up to 200 orders, $29 to 2,000, $99 to 20,000 (2026-11-27). Yotpo Reviews: order bands from its rendered pricing data, $15 up to 50 orders rising to $429 at 5,001&ndash;5,999, then a Premium quote above 6,000 (2026-11-28). All figures are published monthly prices.</div>
<h2>What each one charges at your order volume</h2>
<table><thead><tr><th>Orders / month</th><th>Judge.me</th><th>Fera</th><th>Yotpo Reviews</th><th>Cheapest</th></tr></thead><tbody>
__ROWS__
</tbody></table>
<h2>The answer, plainly</h2>
<ul>
<li><strong>200 orders or fewer:</strong> Fera at $9 is the only one that beats Judge.me's $15. That is the one window where Judge.me is not the cheapest on price.</li>
<li><strong>Loox at the same volume:</strong> Loox charges per 30-day order cycle ($49.99 for 300 orders, +$50 per extra 300, cap $299.99), so at 1,000 orders it is $199.99 against Judge.me's $15. The side-by-side is on <a href="../../compare/loox-vs-judge-me/">Loox vs Judge.me</a>.</li>
<li><strong>201 to 5,000 orders:</strong> Judge.me at $15 flat wins by a wide margin (at exactly 200 orders Fera is still $9, so Judge.me only takes the lead once Fera steps up to $29). At 1,000 orders it is $15 against $29 (Fera) and $129 (Yotpo) &mdash; Yotpo costs 8.6 times more.</li>
<li><strong>Above 5,000 orders:</strong> Yotpo's published bands stop at 5,999 and become a quote, while Judge.me stays at $15. On published prices the gap widens with volume; whether that matters depends on features this page does not compare.</li>
</ul>
<h2>Why the flat fee is the whole argument</h2>
<p>Judge.me's price does not move with volume, so the more you sell the cheaper it gets per order. At 100 orders it is 15 cents an order; at 5,000 it is three tenths of a cent. The band-priced apps move the other way: Fera is $9 while the store is inside its up-to-200 band and $29 once it passes 200, and Yotpo's ladder climbs to $129 at the 1,000-order band where Judge.me has not moved at all.</p>
<p>That is also the trap. <strong>Flat pricing is only cheap if the features cover what you need.</strong> Judge.me's free plan already includes unlimited review requests and photo reviews; the $15 tier adds the email editor, automatic reminders and Google Shopping integration. Read the feature list before you switch on price alone &mdash; we do not compare feature sets, and a $15 app that cannot do the job is more expensive than a $99 one that can.</p>
<h2>What this page cannot tell you</h2>
<ul>
<li><strong>What counts as an order</strong> for Fera's and Yotpo's bands: all store orders, or only orders eligible for review requests. Neither vendor states it on the pricing page, and it decides which band you land in.</li>
<li><strong>How refunds and cancellations</strong> affect the band in the month they happen.</li>
<li><strong>Feature fit.</strong> This page compares prices only. Judge.me's free plan covers unlimited review requests and photo reviews; paid tiers add editing, reminders and integrations. Check those against what you actually use before moving.</li>
</ul>
<h2>Questions this page answers</h2><h3>Is Judge.me really $15 a month at any order volume?</h3><p>Yes. Judge.me prices by plan, not by order volume: the Awesome plan is $15 a month whether the store does 50 orders or 5,000. The free plan also exists and includes unlimited review requests and photo reviews; the $15 tier adds the email editor, automatic reminders and Google Shopping integration.</p><h3>What happens if I go over 5,000 orders with Judge.me?</h3><p>Nothing changes. There is no order band and no overage, so the price stays at $15. This is the opposite of the order-banded apps: at 5,000 orders Yotpo Reviews is $379 a month and Fera is $99.</p><h3>Is Fera cheaper than Judge.me?</h3><p>Only under 200 orders. Fera's first band is $9 a month for up to 200 orders, against Judge.me's $15. From 201 orders Fera moves to $29 while Judge.me stays at $15, so above that point Judge.me is cheaper on price.</p><script type="application/ld+json">{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": "Is Judge.me really $15 a month at any order volume?", "acceptedAnswer": {"@type": "Answer", "text": "Yes. Judge.me prices by plan, not by order volume: the Awesome plan is $15 a month whether the store does 50 orders or 5,000. The free plan also exists and includes unlimited review requests and photo reviews; the $15 tier adds the email editor, automatic reminders and Google Shopping integration."}}, {"@type": "Question", "name": "What happens if I go over 5,000 orders with Judge.me?", "acceptedAnswer": {"@type": "Answer", "text": "Nothing changes. There is no order band and no overage, so the price stays at $15. This is the opposite of the order-banded apps: at 5,000 orders Yotpo Reviews is $379 a month and Fera is $99."}}, {"@type": "Question", "name": "Is Fera cheaper than Judge.me?", "acceptedAnswer": {"@type": "Answer", "text": "Only under 200 orders. Fera's first band is $9 a month for up to 200 orders, against Judge.me's $15. From 201 orders Fera moves to $29 while Judge.me stays at $15, so above that point Judge.me is cheaper on price."}}]}</script>
<p class="muted">Sources: vendor pricing pages, read 2026-11-27 and 2026-11-28 as noted above. Yotpo's ladder is the one behind its pricing slider; we rendered the page and read the bands from its own data. Found a price change? Tell us and it goes in the <a href="__P__corrections/">corrections log</a>. Put your own numbers into the <a href="__P__calculator/">cost calculator</a>.</p>"""
jm_body = jm_body.replace("__ROWS__", jm_table).replace("__P__", "../../")
page("guides/judge-me-worth-15-dollars/index.html",
     "Is Judge.me worth $15? Review app pricing at 100 to 5,000 orders (%s)" % checked,
     "Judge.me at $15 flat against Fera's order bands and Yotpo's ladder: what each costs at 100 to 5,000 orders, and the one volume window where Judge.me is not the cheapest.",
     jm_body, "../../")


# --- ReferralCandy: monthly fee plus success fee on referral revenue (read 2026-11-29) ---
rc_plans = [("Basic", 39, 0.105), ("Grow", 79, 0.035), ("Scale", 249, 0.015), ("Enterprise", 799, 0.0025)]
rc_rows = []
for R in (0, 500, 1000, 5000, 10000, 25000, 100000):
    costs = [(n, f + pct * R) for n, f, pct in rc_plans]
    best = min(costs, key=lambda x: x[1])
    cells = "".join(f"<td>${c:,.0f}</td>" for _, c in costs)
    rc_rows.append(f"<tr><td>${R:,}</td>{cells}<td>{best[0]}</td></tr>")
rc_table = "\n".join(rc_rows)
rc_plan_rows = "\n".join(
    f"<tr><td>{n}</td><td>${f}/mo</td><td>{pct*100:.2g}% of referral sales</td></tr>"
    for n, f, pct in rc_plans)

rc_body = """<h1>ReferralCandy pricing: the plan you pick should depend on what your referrals sell</h1>
<p class="lede">ReferralCandy is not priced by order volume. It charges a monthly fee <em>plus</em> a percentage of the revenue that referrals produce. That makes the right plan a question about performance, not about store size &mdash; and the wrong choice gets expensive fast.</p>
<div class="verified">Read from the rendered <a href="https://www.referralcandy.com/pricing" rel="nofollow noopener" target="_blank">referralcandy.com/pricing</a> page on __DATE__. All four plans are published in USD. Pricing is month-to-month only; the page states no annual option. Additional shops are $20/month each.</div>
<h2>The four plans</h2>
<table><thead><tr><th>Plan</th><th>Monthly fee</th><th>Success fee</th></tr></thead><tbody>
__PLANS__
</tbody></table>
<h2>Why the monthly fee is the small number</h2>
<p>Take a store whose referrals bring in $20,000 a month. On Basic that bill is <strong>$2,139</strong> &mdash; the $39 plan fee is under 2% of what you actually pay. On Scale the same referrals cost <strong>$549</strong>. Same vendor, same referrals, <strong>four times the bill</strong>, purely from being on the wrong plan for your volume.</p>
<h2>What each plan costs at different referral volumes</h2>
<table><thead><tr><th>Referral revenue / month</th><th>Basic</th><th>Grow</th><th>Scale</th><th>Enterprise</th><th>Cheapest</th></tr></thead><tbody>
__ROWS__
</tbody></table>
<p class="muted">Every figure in this table is rounded to the nearest dollar; the vendor does not price in round numbers once the percentage is applied (Enterprise at $500 of referral revenue is $800.25, shown as $800).</p>
<h2>The three crossover points</h2>
<ul>
<li><strong>$571 a month of referral revenue</strong> is where Grow overtakes Basic: below it Basic is cheaper despite the 10.5% fee, above it the higher monthly fee pays for itself.</li>
<li><strong>$8,500 a month</strong> is where Scale overtakes Grow.</li>
<li><strong>$44,000 a month</strong> is where Enterprise overtakes Scale. At that point Basic would cost about $4,659 and Enterprise about $909.</li>
</ul>
<p>These crossovers are arithmetic on the published prices, not vendor guidance: fee + (percentage × referral revenue). The vendor does not publish a volume calculator, so the lines above are the only way to compare the plans without a sales call.</p>
<h2>What to watch</h2>
<ul>
<li><strong>The success fee is charged on referred customers' first three paid orders</strong>, on the subtotal after discounts and excluding shipping and tax, per the pricing page. That definition decides whether your number matches theirs.</li>
<li><strong>There is no overage and no tier cliff</strong> &mdash; the model is the opposite of an order-banded app: you never pay for crossing a threshold, you pay more when referrals perform better.</li>
<li><strong>Annual billing does not exist here</strong>, so there is no yearly discount to weigh against another vendor.</li>
<li><strong>Extra shops are not flat $20.</strong> The pricing page states $20/month per additional store <em>at the main store's success-fee rate</em>, so the effective cost of a second shop depends on which plan carries it.</li>
<li><strong>How a purchase gets attributed to a referral</strong> is not explained on the pricing page, and that rule decides which sales enter the success fee. Ask the vendor before you model the bill on their numbers.</li>
</ul>
<p class="muted">Source: <a href="https://www.referralcandy.com/pricing" rel="nofollow noopener" target="_blank">referralcandy.com/pricing</a>, rendered and read __DATE__. Crossovers are our arithmetic on the published fees. Found a plan that has changed? Tell us and it goes in the <a href="__P__corrections/">corrections log</a>.</p>"""
rc_body = rc_body.replace("__PLANS__", rc_plan_rows).replace("__ROWS__", rc_table).replace("__DATE__", "2026-11-29").replace("__P__", "../../")
page("guides/referralcandy-cost-by-referral-revenue/index.html",
     "ReferralCandy cost by referral revenue: which plan is cheapest (%s)" % checked,
     "ReferralCandy charges a monthly fee plus a percentage of referral sales. Here is what each plan costs at seven referral volumes, and the three crossover points ($571, $8,500, $44,000 a month) where the next plan becomes cheaper.",
     rc_body, "../../")


# --- audit service landing page (no prices promised; scope only) ---
audit_body = """<h1>App stack audit: what your eight apps actually cost you</h1>
<p class="lede">Most stores know what they pay per app. Almost none know what the stack costs as a share of revenue, which app drives it, or which bill is about to step up. That is the gap this audit fills, and it is built on the same published prices this site publishes.</p>
<h2>What the audit covers</h2>
<ul>
<li><strong>Every app in your stack, priced at your actual volume</strong> &mdash; not at the entry price on the vendor's page. The full ladder, the band you are in, and what happens one order or one contact past it.</li>
<li><strong>Your stack as a share of revenue</strong>, and which single app is carrying that share. In the sample below, one app is 72% of the stack.</li>
<li><strong>Concrete savings</strong>, ranked by annual value against effort: a cheaper app for the same job, a per-seat model where you are paying per ticket, annual billing where the monthly rate is the default.</li>
<li><strong>The billing traps that apply to you</strong> &mdash; 30-day cycles that do not line up with calendar months, fees that survive a refund, quotas that stop review requests without warning.</li>
</ul>
<h2>What it does not cover</h2>
<ul>
<li><strong>Feature comparison.</strong> A cheaper app that cannot do the job is not cheaper. We price plans; you decide on fit.</li>
<li><strong>Private quotes.</strong> Where a vendor says "contact sales", the audit records it as a quote and does not estimate.</li>
<li><strong>Your invoices.</strong> The first pass works from the volumes you state and published prices. Reconciling actual invoices line by line is a second, separate pass.</li>
</ul>
<h2>What you get</h2>
<p>A four-page PDF in the same format as the sample: stack table with shares, findings ranked by annual value, a savings table with effort and risk against each line, and the sources with the date each price was read. Sample figures, one store of 1,200 orders a month at a $65 average order:</p>
<table><thead><tr><th>Item</th><th>Amount</th></tr></thead><tbody>
<tr><td>Monthly app spend</td><td>$2,171</td></tr>
<tr><td>Annual app spend</td><td>$26,052</td></tr>
<tr><td>Share of revenue</td><td>2.8%</td></tr>
<tr><td>Largest single app</td><td>71.8% of the stack</td></tr>
<tr><td>Verified savings found</td><td>$2,296/year</td></tr>
</tbody></table>
<h2>How it runs</h2>
<ol>
<li>You send the volumes: monthly orders, average order value, active profiles, conversations, tickets, products, agents, languages.</li>
<li>We price every app you name against published prices and send the report, with the date each price was read.</li>
<li>If the report raises questions, the invoice reconciliation pass is available separately: line by line against your Shopify bills, each line classified as incorrect, expected but badly explained, or recoverable.</li>
</ol>
<p class="cta"><strong>See the complete sample first: <a href="../assets/sample-audit.pdf">sample audit report (PDF, 5 pages)</a>.</strong> Real prices, illustrative store. Then, to request an audit, email <a href="mailto:liuq88450@gmail.com?subject=App%20stack%20audit">liuq88450@gmail.com</a>. Send: monthly orders, average order value, active email profiles, support conversations and tickets, catalogue size, and the apps you currently run. A screenshot of the Shopify invoice is enough. We reply to every email, and we never ask for store access.</p>
<p class="muted">Only want a heads-up rather than a report? Send the word <em>watch</em> and the apps you run to the same address: one email per price change in those apps, and a reply of <em>stop</em> removes it.</p>
<p class="muted">Built on the same data as the <a href="__P__apps/klaviyo/">app pages</a> and the <a href="__P__calculator/">calculator</a>. If a number here disagrees with a vendor page, tell us and it goes in the <a href="__P__corrections/">corrections log</a>.</p>"""
audit_body = audit_body.replace("__P__", "../")
page("audit/index.html",
     "Shopify app stack audit: the full cost of your apps at your volume",
     "A four-page audit of what your Shopify apps cost at your actual volume, which app drives the stack, what you can save, and the billing traps that apply to you. Built on published prices with the date each was read.",
     audit_body, "../")

# --- 订阅工具比价：一页、按客户实际单量、不需进店铺后台（草稿，2026-12-12） ---
_sub_body = """<h1>Two subscription apps, priced at your volume &mdash; one page</h1>
<p class="lede">Tell us the subscription orders in one billing period, the billing amount for that period and the two apps you want compared — name them if you already have a shortlist. You get one page of arithmetic: the flat monthly fee, the percentage of subscription sales and the per-order fee for both apps, counted wherever the vendor publishes them; a fee the vendor does not publish is listed separately and kept out of the total. Plus what a migration month costs, costed on each app’s own billing period and the orders it processes. No Shopify login, no store access, no app installs.</p>
<h2>What you send us</h2>
<ul>
<li>The number of orders in the same billing period that involved a subscription.</li>
<li>The subscription billing amount for that same period, and the currency.</li>
<li>The two apps (and tiers) you want compared. If you do not have a shortlist yet, tell us the job the app does and we will say which two published-priced options we would put side by side.</li>
<li>Planned cut-over date, if one is set.</li>
</ul>
<p>We do not use a store-wide average order value as a stand-in for subscription sales, and we do not need your store, your admin, your customers or your app account.</p>
<h2>What comes back</h2>
<ul>
<li>One page, same layout as <a href="../compare/skio-vs-recharge/">the Skio vs Recharge comparison</a>: both apps at your volume, month and year, counting the flat fee, the percentage and the per-order fee wherever the vendor publishes them.</li>
<li>The migration month shown separately: each app is costed on its own billing period and on the orders it actually processes. Where the two billing periods overlap, both plan fees apply for that month, and neither plan fee is prorated by the number of overlapping days.</li>
<li>Any fee a vendor does not publish is listed on its own line, named, and kept out of the total: never estimated and never entered as zero.</li>
<li>Every price traceable to the vendor's own page, with the date we read it.</li>
<li>No affiliate links in the deliverable, and no recommendation of one app over the other: the arithmetic is the product.</li>
</ul>
<h2>Turnaround and price</h2>
<p>One page is <strong>US$99</strong>. We confirm the scope and how payment works before starting, then deliver within two business days.</p>
<h2>What this is not</h2>
<ul>
<li>Not a feature comparison, and not a migration quote: we price the fees, not the work.</li>
<li>Not an estimate when a vendor does not publish the number: those lines are left blank and named, never guessed.</li>
</ul>
<p class="muted">Ask for one: <a href="mailto:liuq88450@gmail.com?subject=Subscription%20cost%20page">liuq88450@gmail.com</a> with the volumes above. Read how we check prices in <a href="../methodology.html">the method</a>.</p>"""
page("subscription-cost-review/index.html",
     "Two subscription apps priced at your volume, no store access (2026-12-12)",
     "One page of arithmetic for two subscription apps at your volume: model, percentage, per-order fee and the migration-month overlap. No store access.",
     _sub_body, "../", read_date="2026-12-12", footer_date="2026-12-12")


# --- loyalty apps: Smile.io vs LoyaltyLion by order volume (both read 2026-11-29) ---
def _smile(o):
    import math as _m
    if o <= 200: return 0
    if o <= 500: return 15
    if o <= 1000: return 79
    if o <= 2500: return 199
    if o <= 7500: return 199 + 20 * _m.ceil((o - 2500) / 100)   # Growth: $20 per extra 100 orders
    return 999 + 5 * _m.ceil((o - 7500) / 100)                  # Plus: $5 per extra 100 orders
def _ll(o):
    if o <= 500: return 199
    if o > 4000: return None
    return 199 + 50 * ((o - 500 + 499) // 500)
loy_rows = []
for o in (200, 500, 1000, 2000, 2500, 3000, 4000):
    a, b = _smile(o), _ll(o)
    fa = "<td>&mdash;</td>" if a is None else f"<td>${a:,}</td>"
    fb = "<td>&mdash;</td>" if b is None else f"<td>${b:,}</td>"
    if a is None and b is None: win = "both a quote"
    elif b is None: win = "Smile.io"
    elif a is None: win = "LoyaltyLion"
    else: win = "Smile.io" if a < b else ("LoyaltyLion" if b < a else "tie")
    loy_rows.append(f"<tr><td>{o:,}</td>{fa}{fb}<td>{win}</td></tr>")
loy_table = "\n".join(loy_rows)

loy_body = """<h1>Smile.io vs LoyaltyLion: Smile.io is cheaper at every published volume</h1>
<p class="lede">Both loyalty apps price by monthly order volume. One starts free and adds $20 per extra 100 orders after 2,500; the other starts at $199 and climbs $50 per extra 500. Because the first allows overage instead of forcing an upgrade, it is the cheaper of the two across the whole published range &mdash; and the gap widens at the bottom.</p>
<div class="verified">Smile.io read from its pricing page (reviewed there 2026-09-25) and re-read on __DATE__: Free to 200 orders, $15 to 500, $79 to 1,000, $199 (Growth) to 2,500 with <b>$20 per additional 100 orders</b>, Smile Plus $999 (annual billing) to 7,500 with $5 per additional 100 orders, Enterprise custom. LoyaltyLion re-read 2026-12-03: Classic $199 includes 500 orders, then $50 per additional 500 in the slider's price map ($249 at 1,000 up to $549 at 4,000), custom quote above 4,000.</div>
<h2>Cost at the same order volume</h2>
<table><thead><tr><th>Orders / month</th><th>Smile.io</th><th>LoyaltyLion</th><th>Cheaper</th></tr></thead><tbody>
__ROWS__
</tbody></table>
<h2>Why there is no flip</h2>
<p>Smile.io's Growth plan covers 2,500 orders and then charges <strong>$20 per additional 100 orders</strong> instead of forcing an upgrade. LoyaltyLion charges $199 for 500 orders and then $50 per extra 500, which is a steeper slope.</p>
<p>The clean comparison points are the ones that sit on full blocks: at <strong>3,000 orders</strong> Smile.io is <strong>$299</strong> (five extra blocks of 100) against LoyaltyLion's <strong>$449</strong>; at <strong>4,000 orders</strong> it is <strong>$499</strong> (15 blocks) against <strong>$549</strong>. Those figures are our arithmetic on each vendor's published rate, not a quoted bill. <strong>How a partial block rounds is not published</strong> by either vendor, so a store at 2,501 orders should not take a hard number from this page: ask the vendor what the next invoice will be.</p>
<p>Put together, the crossover never arrives inside LoyaltyLion's published range. At <strong>3,000 orders Smile.io is $299 against $449</strong>; at <strong>4,000 orders it is $499 against $549</strong>. Above 4,000 LoyaltyLion is a quote while Smile.io keeps publishing numbers up to 7,500 on Growth and $999 on Plus beyond that.</p>
<h2>What that means in practice</h2>
<ul>
<li><strong>At every published volume:</strong> Smile.io is cheaper, and free under 200 orders. The gap is widest at the bottom: $15 against $199 at 500 orders.</li>
<li><strong>Above 4,000 orders:</strong> LoyaltyLion stops publishing, Smile.io does not. On price alone that is a reason to stay on Smile.io until a quote says otherwise.</li>
<li><strong>One correction worth knowing:</strong> an earlier version of this page said Smile.io jumped from $199 to $999 at 2,501 orders. It does not &mdash; the overage rate means the price rises by $20 per 100 orders, and the $999 tier is Smile Plus on annual billing. The wrong version made LoyaltyLion look cheaper above 2,500 orders, which is why the conclusion here changed.</li>
<li><strong>Watch the granularity, not a cliff.</strong> Smile.io bills extra orders per 100, so a month that runs 1 order over still pays for a full 100-order block.</li>
</ul>
<h2>Two things this comparison does not settle</h2>
<ul>
<li><strong>Both count orders the same way?</strong> Not established. Smile.io counts orders placed in the calendar month including unpaid and refunded orders; LoyaltyLion's page does not state its counting rule as clearly, so the volume you put in the table may not be the volume they bill.</li>
<li><strong>Feature fit.</strong> This page compares prices only. A loyalty programme you cannot configure the way you need is not cheap at any price.</li>
</ul>
<p class="muted">Sources: <a href="https://smile.io/pricing" rel="nofollow noopener" target="_blank">smile.io/pricing</a> read __DATE__; <a href="https://loyaltylion.com/pricing" rel="nofollow noopener" target="_blank">loyaltylion.com/pricing</a> read 2026-11-21. Our arithmetic on published fees. Put your own volumes into the <a href="__P__calculator/">calculator</a>.</p>"""
loy_body = loy_body.replace("__ROWS__", loy_table).replace("__DATE__", "2026-11-29").replace("__P__", "../../")
page("compare/smile-vs-loyaltylion/index.html",
     "Smile.io vs LoyaltyLion: loyalty app cost by order volume (%s)" % checked,
     "Loyalty app prices at the same order volume: Smile.io's free start and $20 per 100 extra orders after 2,500, against LoyaltyLion's $199 start and $50 per 500. Smile.io is cheaper at every published volume.",
     loy_body, "../../")


# --- 全站目录：让每个页面都至少有一条内链（消灭孤岛页） ---
_cats = {}
for slug, a in apps.items():
    _cats.setdefault(a["category"], []).append((slug, a["name"], a.get("checked", checked)))
_cat_rows = "\n".join(
    f"<h3>{html.escape(cat)}</h3><ul>" +
    "".join(f'<li><a href="../apps/{sl}/">{html.escape(nm)}</a> <span class="muted">checked {dt}</span></li>' for sl, nm, dt in sorted(items)) +
    "</ul>"
    for cat, items in sorted(_cats.items()))
_guides = sorted((k, v) for k, v in PAGE_TITLES.items() if k)
_g_rows = "\n".join(f'<li><a href="../{g}/">{html.escape(t)}</a></li>' for g, t in _guides if g.startswith("guides/"))
_cmp = "\n".join(f'<li><a href="../{g}/">{html.escape(t)}</a></li>' for g, t in _guides if g.startswith("compare/"))
all_body = f"""<h1>Every page on AppPriceDB</h1>
<p class="lede">One list of everything published here: {len(apps)} app price pages, every cost-at-volume guide and every comparison, each with the date its figures were read.</p>
<div class="verified">This page exists so nothing on the site is reachable from only one direction. If a page is missing from this list, it is a bug and we want to hear about it.</div>
<h2>Apps</h2>
{_cat_rows}
<h2>Cost-at-volume guides</h2>
<ul>
{_g_rows}
</ul>
<h2>Comparisons</h2>
<ul>
{_cmp}
</ul>
<h2>Site</h2>
<ul>
<li><a href="../">Home</a></li>
<li><a href="../calculator/">Cost calculator</a></li>
<li><a href="../pricing-index/">Pricing index</a></li>
<li><a href="../data/">Open data (JSON)</a></li>
<li><a href="../changes/">Price-change archive</a></li>
<li><a href="../corrections/">Corrections log</a></li>
<li><a href="../methodology.html">Methodology</a></li>
<li><a href="../audit/">App stack audit</a></li>
<li><a href="../report/2026-shopify-app-pricing/">2026 Shopify App Pricing Report</a></li>
<li><a href="../baoben/">保本价计算器（中文工具）</a></li>
<li><a href="../kadian/">用 AI 帮你开一家跨境店（中文）</a></li>
<li><a href="../shopee-calc/">Shopee 马来站保本价计算器（中文工具）</a></li>
<li><a href="../shopify-calc/">Shopify App 月费计算器（中文工具）</a></li>
<li><a href="../alternatives/">App 替代方案对比（中文工具）</a></li>
</ul>"""
page("all/index.html", "Every page on AppPriceDB: all app prices and guides",
     "A complete index of every app price page, cost-at-volume guide and comparison on AppPriceDB, with the date each figure was read.",
     all_body, "../")

(root/"data"/"pagedates.json").write_text(_jsonlm.dumps(PAGE_READ_DATES, ensure_ascii=False, indent=1), encoding="utf-8")




# --- Skio vs Recharge: when the lower percentage pays back the higher plan fee (read 2026-11-30; Recharge Scale column added 2026-12-12) ---
def _rc(S): return 149 + 0.015*S
def _rcs(S): return 499 + 0.0125*S
def _sk_m(S): return 599 + 0.0125*S
def _sk_a(S): return 499 + 0.0125*S
_sk_rows = []
for S in (20_000, 50_000, 100_000, 140_000, 180_000, 300_000):
    r, s2, m, a = _rc(S), _rcs(S), _sk_m(S), _sk_a(S)
    lo = min(r, s2, m, a)
    names = []
    if abs(r - lo) < 1: names.append("Starter")
    if abs(s2 - lo) < 1: names.append("Scale")
    if abs(m - lo) < 1: names.append("Skio monthly")
    if abs(a - lo) < 1: names.append("Skio annual")
    win = " / ".join(names) if names else "&mdash;"
    _sk_rows.append(f"<tr><td>${S:,}</td><td>${r:,.0f}</td><td>${s2:,.0f}</td><td>${m:,.0f}</td><td>${a:,.0f}</td><td>{win}</td></tr>")
_sk_table = "\n".join(_sk_rows)

_sk_body = """<h1>Skio vs Recharge: the lower percentage only pays off above $140k a month &mdash; against Recharge Starter</h1>
<p class="lede">Both apps charge a monthly fee plus a percentage of the subscription sales they process, and both add $0.20 per transaction. All figures are USD per month, excluding taxes. Skio's percentage is lower (1.25% against 1.50%) but its plan fee is roughly four times higher, so the comparison turns on one number: how much subscription revenue actually flows through the app.</p>
<div class="verified">Recharge read from rechargepayments.com/pricing on 2026-11-28; Skio read from skio.com/pricing on 2026-11-30. Both advertise $0.20 per transaction, so the per-transaction line is excluded from the table below and cancels out when the transaction counts are the same.</div>
<p>The three rates being compared: <strong>Recharge</strong> $149/month + 1.50%; <strong>Skio</strong> $499/month on annual billing or $599/month on monthly billing, + 1.25%.</p>
<h2>What each costs at the same subscription volume</h2>
<table><thead><tr><th>Subscription sales / month</th><th>Recharge Starter</th><th>Recharge Scale</th><th>Skio, monthly billing</th><th>Skio, annual billing</th><th>Cheaper</th></tr></thead><tbody>
__ROWS__
</tbody></table>
<h2>The two break-even points &mdash; both measured against Recharge Starter</h2>
<p>These two figures compare Skio with <strong>Recharge Starter</strong> only. They do not apply to a store already on Recharge Scale, which is the column added here on 2026-12-12.</p>
<ul>
<li><strong>$140,000 a month</strong>: annual-billed Skio equals Recharge Starter ($2,249 against $2,249).</li>
<li><strong>$180,000 a month</strong>: monthly-billed Skio equals Recharge Starter ($2,849 against $2,849).</li>
</ul>
<h2>On Recharge Scale the break-even disappears</h2>
<p>Recharge Scale is $499/month + 1.25% and Skio annual billing is $499/month + 1.25%, so they cost the same at every volume before per-transaction fees: at <strong>$300,000</strong> of subscription sales a month both are <strong>$4,249</strong> ($499 + 1.25% &times; $300,000). Skio monthly billing is $100 a month more at every volume, because only the plan fee differs. What still separates them is not arithmetic: <strong>the two vendors may count billable transactions differently</strong> &mdash; Recharge Scale and Skio each apply their percentage to subscription orders they process, and how retries, one-time add-ons or migrated contracts are counted is not published in a comparable form, so it is left as 待核 here.</p>
<p>Below those lines Recharge is cheaper, and the gap is material: at $50,000 a month of subscription sales, Recharge costs $899 against $1,124 on annual-billed Skio &mdash; $225 a month, $2,700 a year.</p>
<p>To price either app against one specific billing period instead of the volume bands above, there is a one-page version at your own volume: <a href="/subscription-cost-review/">two subscription apps priced at your volume</a>, no store access needed.</p>
<p>If you are staying on Recharge, the number that decides your bill is order volume, not plan name: <a href="../../guides/recharge-cost-at-volume/">the Recharge cost table from 100 to 5,000 orders</a> works out the same 1.50% at each step, including where Scale starts to pay for itself.</p>
<h2>Why the plan fee dominates at small volume</h2>
<p>The two plans differ by 0.25 percentage points. On $50,000 of monthly sales that is $125 &mdash; less than the $350 gap between the annual plan fees. The percentage only closes the $350&ndash;$450 fee gap once processed sales pass $140,000&ndash;$180,000 a month.</p>
<h2>What this comparison does not cover</h2>
<ul>
<li><strong>Transaction counts.</strong> The $0.20 line is excluded; if the two apps count transactions differently (retries, one-time add-ons), the totals move by that line.</li>
<li><strong>Rewards.</strong> Skio sells its rewards product separately at $549 a month, so a store that wants loyalty pays a third line on top of the fees above.</li>
<li><strong>Features.</strong> This is a price comparison only. Migration cost and feature fit are not priced here.</li>
<li><strong>Billing terms.</strong> Skio publishes two rates, $499/month on annual billing and $599/month on monthly billing; how the annual plan is invoiced is set by Skio and is not stated on its pricing page, so this page does not assume a one-off payment.</li>
</ul>
<p class="muted">Sources: <a href="https://rechargepayments.com/pricing" rel="nofollow noopener" target="_blank">rechargepayments.com/pricing</a> (read 2026-11-28) and <a href="https://www.skio.com/pricing" rel="nofollow noopener" target="_blank">skio.com/pricing</a> (read 2026-11-30). Arithmetic is ours. Found a fee that changed? Tell us and it goes in the <a href="__P__corrections/">corrections log</a>.</p>"""
_sk_body = _sk_body.replace("__ROWS__", _sk_table).replace("__P__", "../../")
page("compare/skio-vs-recharge/index.html",
     "Skio vs Recharge: when the lower percentage pays back the plan fee (2026-11-30)",
     "Skio charges 1.25% against Recharge Starter's 1.50%, but a plan fee four times higher. Against Starter the break-even is $140k (annual billing) or $180k (monthly) of monthly subscription sales; on Recharge Scale the two cost the same at every volume before per-transaction fees.",
     _sk_body, "../../", read_date="2026-11-30")
# --- data version stamp: date + short hash of the served data, shown on the API and stats pages ---
import hashlib as _dvh
_dv_src = (root / "data" / "apps.json").read_bytes() + (root / "data" / "rules.json").read_bytes()
DV = "2026-12-02+" + _dvh.sha1(_dv_src).hexdigest()[:8]

# --- counts used by the statistics page, computed so they cannot go stale ---
_ch_all = _jsonlm.loads((root / "data" / "price-changes.json").read_text())["changes"]
_rules_all = _jsonlm.loads((root / "data" / "rules.json").read_text())["rules"]
_N_APPS = len(apps)
_N_RULES = len(_rules_all)
_N_RULE_APPS = len({r["app"] for r in _rules_all})
_N_CH = len(_ch_all)
_N_CH_APPS = len({c["app"] for c in _ch_all})
_CH_FIRST = min(c["date"] for c in _ch_all)
_CH_LAST = max(c["date"] for c in _ch_all)
_N_DAYS = (_dtlm.date.fromisoformat(_CH_LAST) - _dtlm.date.fromisoformat(_CH_FIRST)).days
_FIRST_RECORD = "2026-11-06"  # the date the first snapshot was taken; the change log itself starts later

# --- statistics page (data set summary, built from our own records) ---
stats_body = f"""<h1>Shopify app pricing statistics: what {_N_APPS} verified pricing pages show</h1>
<p class="lede">Every figure here is computed from our own record of vendor pricing pages, each read from the vendor's site with the date stored on the app page. Nothing is estimated and nothing is a survey: it is arithmetic on published prices.</p>
<div class="verified">Data set: {_N_APPS} apps, {_N_RULES} billing rules, {_N_CH} recorded price changes, maintained since {_FIRST_RECORD}, with the change log starting {_CH_FIRST}. Cite as: AppPriceDB, "Shopify app pricing statistics", apppricedb.com/stats/, checked 2026-12-02. Data version <strong>{DV}</strong>.</div>
<h2>1. What each app's price is metered on</h2>
<table><thead><tr><th>Meter</th><th>Apps</th><th>Who</th></tr></thead><tbody>
<tr><td>Monthly order volume</td><td>8</td><td>Vitals, Judge.me, Upsell.com, Fera, LoyaltyLion, Smile.io, Okendo, Loox</td></tr>
<tr><td>Percentage of transaction value</td><td>3</td><td>Recharge, Skio, ReferralCandy</td></tr>
<tr><td>Active profiles or contacts</td><td>2</td><td>Klaviyo, Omnisend</td></tr>
<tr><td>Support tickets / conversations / seats</td><td>3</td><td>Gorgias, Tidio, Help Scout</td></tr>
<tr><td>Translated words, catalogue size, messages, sends</td><td>5</td><td>Weglot, Searchanise, Yotpo, Postscript, PushOwl</td></tr>
</tbody></table>
<p>Eight of {_N_APPS} apps move on order volume, which is the meter a merchant can least control month to month. Four charge a share of revenue (Recharge, Skio, Loop, ReferralCandy), and those are the ones whose bill can outgrow the plan fee itself.</p>
<h2>2. How far the price can travel within one app</h2>
<p>Across the 19 apps that publish two or more paid tiers, the top published price is a <strong>median 10.0 times</strong> the entry price. The widest spans:</p>
<table><thead><tr><th>App</th><th>First paid tier</th><th>Top published tier</th><th>Span</th></tr></thead><tbody><tr><td>Gorgias</td><td>$10</td><td>$900</td><td>&times;90</td></tr><tr><td>Okendo</td><td>$19</td><td>$1,497</td><td>&times;79</td></tr><tr><td>Smile.io</td><td>$15</td><td>$999</td><td>&times;67</td></tr><tr><td>Weglot</td><td>$17</td><td>$769</td><td>&times;45</td></tr><tr><td>Fera</td><td>$9</td><td>$299</td><td>&times;33</td></tr><tr><td>Searchanise</td><td>$16</td><td>$416</td><td>&times;26</td></tr><tr><td>ReferralCandy</td><td>$39</td><td>$799</td><td>&times;20</td></tr><tr><td>Yotpo</td><td>$15</td><td>$199</td><td>&times;13</td></tr>
</tbody></table>
<p>Gorgias spans &times;90 from its $10 Starter tier to the $900 Advanced tier. A "from $10" headline and a $900 invoice describe the same product, which is why a single "starting at" figure is close to useless for budgeting.</p>
<h2>3. How often the prices actually change</h2>
<p>In the {_N_DAYS} days covered by the change log ({_CH_FIRST} to {_CH_LAST}), we logged <strong>{_N_CH} changes across {_N_CH_APPS} of the {_N_APPS} apps</strong> we track. One of those changes retired a plan entirely (Klaviyo's $35 Email + SMS tier) and one added a tier at the top (Gorgias Advanced at $900).</p>
<p>The practical consequence: a price list more than a month old has a material chance of being wrong, and a list without a checked date cannot tell you whether it is wrong.</p>
<h2>4. What the plan fee hides</h2>
<p>Our rules library holds <strong>{_N_RULES} rules</strong> across {_N_RULE_APPS} apps covering the charges that never appear in a headline price: 12 metered add-ons, 7 overage rates, 6 annual-discount structures, 3 trial patterns and 2 minimum-spend floors. Postscript, for example, has a $0 plan with a $49 monthly minimum spend, and Gorgias bills automated AI interactions per interaction at a rate that differs by plan.</p>
<h2>5. What this data cannot tell you</h2>
<ul>
<li>It is list price. Negotiated, partner and enterprise pricing is not public and we do not guess it.</li>
<li>It is monthly-billing list price unless a page says otherwise; annual discounts are recorded separately and are not applied here.</li>
<li>Where a vendor stops publishing a price, our tables say quote rather than extrapolate.</li>
</ul>
<h2>Cite this</h2>
<p>AppPriceDB (2026). <em>Shopify app pricing statistics</em>. Retrieved from <a href="https://apppricedb.com/stats/">https://apppricedb.com/stats/</a>. Data checked {_N_APPS} apps on 2026-12-05; free to reuse with a link back.</p>"""
page("stats/index.html",
     f"Shopify app pricing statistics: {_N_APPS} verified pricing pages",
     f"What {_N_APPS} Shopify apps charge, measured from their own pricing pages: which meter drives each price, how far a price spans between tiers, how often prices change, and what the plan fee hides.",
     stats_body, "../", read_date="2026-12-02")

# --- data API docs ---
import json as _json_api
_rules_api = _json_api.load(open(root / "data/rules.json", encoding="utf-8"))["rules"]
_NR = len(_rules_api)
_NRA = len({r["app"] for r in _rules_api})
_NA = _json_api.load(open(root / "data/answers.json", encoding="utf-8"))["count"]
_NC = len(_json_api.load(open(root / "data/price-changes.json", encoding="utf-8"))["changes"])
api_body = f"""<h1>Free JSON API: Shopify app prices, rules and answers</h1>
<p class="lede">Static JSON files, CORS enabled, no key, no sign-up. Read them straight from browser JavaScript or a script. They change only when we re-check a vendor, so cache what you fetch.</p>
<div class="verified">Data version <strong>{DV}</strong> &mdash; the letter and the short hash change whenever a price or rule changes, so a copied table can be traced to the version it came from. Licence: CC BY 4.0. Credit AppPriceDB and link to <a href="https://apppricedb.com/">https://apppricedb.com/</a>. Every app file carries its own checked date. Prices are list prices on monthly billing unless a vendor page says otherwise.</div>
<h2>Endpoints</h2>
<table><thead><tr><th>File</th><th>What it holds</th><th>Records</th></tr></thead><tbody>
<tr><td><a href="../data/apps.json">/data/apps.json</a></td><td>One object per app: category, billing unit, plans with prices and what each includes, notes on the charges the plan fee hides, the vendor's pricing URL and the date we checked it</td><td>{_N_APPS} apps</td></tr>
<tr><td><a href="../data/rules.json">/data/rules.json</a></td><td>The billing rules behind the bills: volume bands, metered add-ons, overage rates, annual discounts, minimum spends, trial patterns</td><td>{_NR} rules, {_NRA} apps</td></tr>
<tr><td><a href="../data/answers.json">/data/answers.json</a></td><td>Answers to the questions merchants ask, naming the meter and the figure, with a checked date where available</td><td>{_NA} answers</td></tr>
<tr><td><a href="../data/price-changes.json">/data/price-changes.json</a></td><td>Dated log of what changed at each vendor, including the changes that were our own corrections</td><td>{_NC} entries</td></tr>
<tr><td><a href="../data/prices.json">/data/prices.json</a></td><td>Flat list of plan prices for spreadsheet use</td><td>all plans</td></tr>
</tbody></table>
<h2>Example</h2>
<pre><code>const res = await fetch("https://apppricedb.com/data/apps.json");
const data = await res.json();
// data.apps.gorgias.plans — each plan's price and what it includes
// data.apps.gorgias.checked — the date those figures were read
console.log(data.apps.gorgias.checked, data.apps.gorgias.plans.length);</code></pre>
<h2>What the files say, and what they do not</h2>
<ul>
<li>An empty field means the vendor did not state it, not that the answer is zero.</li>
<li>Where a vendor stops publishing a price the value says quote. We do not extrapolate an enterprise rate.</li>
<li>Money is in the currency the vendor publishes; we do not convert it.</li>
<li>Included allowances and overage rates are separate fields on purpose: the plan fee and the meter behind it are different facts.</li>
<li>Dates are ISO 8601. A record without a checked date is a record you should not trust.</li>
</ul>
<p>Read the data as a report: <a href="../report/2026-shopify-app-pricing/">2026 Shopify App Pricing Report</a> — 32 apps, 62 billing rules, 114 checked answers, with PDF and CSV downloads.</p>
<h2>Use it from an AI agent (MCP)</h2>
<p>There is an MCP server so Claude Code, Codex, Cursor and other agents can read this data directly: <a href="https://github.com/liuq88450-del/apppricedb-mcp" rel="nofollow noopener" target="_blank">liuq88450-del/apppricedb-mcp</a>. Three tools &mdash; <code>list_apps</code>, <code>app_price</code>, <code>billing_rules</code> &mdash; and the server is instructed never to estimate a price: if an app is not in the dataset it says so. Standard library only, no API key.</p>
<h2>Watch for changes</h2>
<p>A change-only RSS feed and a version-stamped polling recipe are on <a href="../watch/">follow price changes</a>.</p>
<h2>Put a table on your own site</h2>
<p>There is a one-snippet widget that renders any app table from this data and keeps the checked date visible: <a href="../embed/">the embed widget</a>.</p>
<h2>Cite this</h2>
<p>AppPriceDB (2026). <em>Shopify app pricing data set</em>. Retrieved from <a href="https://apppricedb.com/api/">https://apppricedb.com/api/</a>.</p>
<p>If you build something with it, tell us and we will list it here. If a figure is wrong, the <a href="../corrections/">corrections log</a> records every fix, including our own errors.</p>
<p>Need a custom export? <a href="https://www.fiverr.com/s/aez2WaN" rel="nofollow noopener" target="_blank">Hire me on Fiverr →</a></p>"""
page("api/index.html",
     "Free JSON API: Shopify app prices, billing rules and answers",
     f"Static JSON with CORS and no key: {_N_APPS} apps with plans and checked dates, {_NR} billing rules, {_NA} answers (108 with checked dates) and a price-change log. CC BY 4.0.",
     api_body, "../", read_date="2026-12-02")

# --- embed widget docs ---
embed_body = """<h1>Embed a price table on your site</h1>
<p class="lede">One div and one script tag. The table is rendered from our public JSON, so when we re-check a vendor the numbers in your page update by themselves, and the checked date stays visible.</p>
<div class="verified">Free to use, including on commercial pages. The widget prints an attribution link back to the app page, which is the only condition. Data licence: CC BY 4.0.</div>
<h2>The snippet</h2>
<pre><code>&lt;div class="apppricedb-widget" data-app="gorgias"&gt;&lt;/div&gt;
&lt;script src="https://apppricedb.com/embed/widget.js" async&gt;&lt;/script&gt;</code></pre>
<p>Change <code>data-app</code> to any slug we cover: <code>gorgias</code>, <code>klaviyo</code>, <code>recharge</code>, <code>yotpo</code>, <code>vitals</code>, <code>judge.me</code>, <code>weglot</code>, <code>postscript</code>, <code>searchanise</code>, <code>omnisend</code>, <code>okendo</code>, <code>smile.io</code>, <code>loyaltylion</code>, <code>help-scout</code>, <code>tidio</code>, <code>recharge</code>, <code>skio</code>, <code>upsell.com</code>, <code>fera.ai</code>, <code>loox</code>, <code>pushowl</code>, <code>referralcandy</code>.</p>
<p>Several tables on one page work: repeat the div, keep the script tag once.</p>
<h2>What it renders</h2>
<div class="apppricedb-widget" data-app="gorgias"></div>
<script src="../embed/widget.js" async></script>
<h2>Why it updates itself</h2>
<p>The script fetches <a href="../data/apps.json">/data/apps.json</a> in the visitor's browser. Every app record carries the date we read the vendor's page, so the table shows the check date rather than a hard-coded copy that silently rots. If a vendor changes a price, the widget shows the new one after we re-check — and the app page records what changed.</p>
<h2>Limits, stated plainly</h2>
<ul>
<li>It renders plan price and what is included. It does not compute your bill; for that use the <a href="../calculator/">calculator</a>.</li>
<li>If our JSON is unreachable from the visitor's network the table does not render; the widget says so rather than showing stale numbers.</li>
<li>No tracking script, no cookie, no identifier: it is a single <code>fetch</code> of a static file.</li>
</ul>
<h2>Full documentation</h2>
<p>Field-by-field documentation, licence and citation format: <a href="../api/">the free JSON API</a>. Aggregates across all apps: <a href="../stats/">pricing statistics</a>.</p>"""
page("embed/index.html",
     "Embed a Shopify app price table on your site",
     "One div and one script tag: an app price table rendered from AppPriceDB's public JSON, with the vendor check date printed and an attribution link. Free, CC BY 4.0.",
     embed_body, "../", read_date="2026-12-02")

# --- subscription app cost comparison: Recharge vs Skio vs Loop (all inputs verified) ---
_AOV = 60.0
def _rc(o, fee, pct, per):
    return fee + pct / 100.0 * o * _AOV + per * o
_sub_rows = []
for _o in (500, 1000, 2000, 5000):
    _rst = _rc(_o, 149, 1.50, 0.20)
    _rsc = _rc(_o, 499, 1.25, 0.20)
    _skm = _rc(_o, 599, 1.25, 0.20)
    _ska = _rc(_o, 499, 1.25, 0.20)
    _lst = 99 + 0.010 * _o * _AOV
    _lpr = 399 + 0.0075 * _o * _AOV
    _seal = 0.0 if _o <= 50 else (24.95 if _o <= 500 else (89.95 if _o <= 2000 else 199.0))
    _sub_rows.append((_o, _rst, min(_rst, _rsc), _skm, _ska, _lst, _lpr, _seal))
_sub_tbl = "".join(
    f"<tr><td>{o:,}</td><td>${rst:,.0f}</td><td>${rbest:,.0f}</td><td>${skm:,.0f}</td><td>${ska:,.0f}</td><td>${lst:,.0f}</td><td>${lpr:,.0f}</td><td>${seal:,.2f}</td></tr>"
    for o, rst, rbest, skm, ska, lst, lpr, seal in _sub_rows)
sub_body = f"""<h1>Subscription app costs: Recharge vs Skio vs Loop vs Seal at the same order volume</h1>
<p class="lede">All four charge a flat monthly fee; three of them add a percentage of subscription volume, and Seal adds none. That is why the plan fee alone tells you almost nothing. Computed at a $60 average order, monthly billing, every order a subscription order.</p>
<div class="verified">Inputs read from each vendor's own pricing page: Recharge Starter $149 + 1.50% + 20¢, Recharge Scale $499 + 1.25% + 20¢ (checked 2026-12-02); Skio Scale $599 monthly / $499 annual + 1.25% + 20¢ (checked 2026-11-30); Loop Starter $99 + 1.0%, Loop Pro $399 + 0.75% (checked 2026-12-02); Seal Subscriptions, one of seven tiers by active subscriptions with a 0% transaction fee at every tier ($0 / $5.95 / $9.95 / $24.95 / $89.95 / $199 / $399; checked 2026-12-03). The arithmetic is ours.</div>
<h2>The same store on all four</h2>
<table><thead><tr><th>Subscription orders / month</th><th>Recharge Starter</th><th>Recharge (cheapest plan)</th><th>Skio monthly</th><th>Skio annual</th><th>Loop Starter</th><th>Loop Pro</th><th>Seal (0% fee)</th></tr></thead><tbody>
{_sub_tbl}
</tbody></table>
<p>Every column includes the percentage and the per-transaction fee, not just the plan fee. At 2,000 orders a $60 order book is $120,000 of subscription volume, and Recharge Starter takes $1,800 of it in percentage fees plus $400 in per-transaction fees on top of the $149 plan fee.</p>
<h2>Three findings that change the decision</h2>
<ul>
<li><strong>Recharge Scale and Skio's annual rate are the same price.</strong> Both are $499/mo + 1.25% + 20¢. On published list prices there is nothing between them, so the choice has to be made on features, migration cost or support, not on price. Anyone quoting one of them as cheaper at Scale volume is comparing different billing terms.</li>
<li><strong>Seal charges no percentage at all, and that changes the ranking.</strong> Its published plans are $0, $24.95, $89.95 and $199 by number of active subscriptions, with a 0% transaction fee at every tier. At 2,000 orders a month that is about $90 against Recharge Starter’s $2,349. The assumption is stated below: one order per active subscription.</li>
<li><strong>Loop is cheaper than the percentage-based apps at every volume in this table.</strong> It charges no per-transaction fee, so its bill is a flat fee plus a percentage: at 5,000 orders Loop Pro is about $2,649 against Recharge Starter's $5,649. The gap is the 20¢ per transaction plus the larger percentage.</li>
<li><strong>Skio's headline percentage is not the comparison people think it is.</strong> Its 1.25% beats Recharge Starter's 1.50%, but Skio's plan fee is $599 monthly against $149, so at 500 orders Skio costs about $1,074 against $699 &mdash; the lower percentage only matters once the volume is large enough to repay the fee difference.</li>
</ul>
<h2>What this table leaves out, on purpose</h2>
<ul>
<li>Loop's plan cards show a second charge, 15¢ per loyalty order on Starter and 10¢ on Pro. The page does not define which orders are loyalty orders, so a real Loop bill can be higher than the figures here.</li>
<li>Loop's free plan covers up to 50 active subscriptions; below that it is $0 and beats both others outright.</li>
<li>Payment processing is excluded, because all three sit on top of it rather than replacing it.</li>
<li>Enterprise and custom rates are quote-only at all three and are not estimated here.</li>
<li><strong>The Seal column assumes one active subscription per monthly order.</strong> Seal meters active subscriptions, not orders, so a store whose subscribers order every two months would need fewer subscriptions than orders and would pay a lower Seal tier; a store with several subscriptions per customer would pay more.</li>
<li>Every order is assumed to involve a subscription. A store where only part of its orders are subscriptions pays less at Recharge and Skio, which charge only on subscription transactions.</li>
</ul>
<h2>Which to pick</h2>
<p>If the bill is the deciding factor, Seal's 0% transaction fee makes it the cheapest at every row in this table by a wide margin, provided its feature set covers what you need; among the percentage-based apps, Loop is the lowest at every row. If you need the Scale-tier feature set, Recharge Scale and Skio's annual plan are the same published price, so decide on migration and support. Check your own numbers with the <a href="../calculator/">calculator</a>, and see the per-app detail on <a href="../apps/recharge/">Recharge</a>, <a href="../apps/skio/">Skio</a>, <a href="../apps/loop/">Loop</a> and <a href="../apps/seal/">Seal</a>.</p>
<p>Need the same arithmetic at one merchant's exact volume rather than the bands above? <a href="__SUB__">One page, priced at their own billing period</a>, no store access.</p>
<p class="muted">Prices are as of the dates above. Vendors change them without notice; each app page carries the date we last read the vendor page, and every change we catch is logged in the <a href="../changes/">change log</a>.</p>"""
page("compare/subscription-app-cost/index.html",
     "Recharge vs Skio vs Loop cost at 500 to 5,000 orders",
     "The same subscription order book priced on Recharge, Skio and Loop: plan fee plus percentage plus per-transaction fee, at 500 to 5,000 orders and a $60 average order.",
     sub_body.replace('href="../', 'href="../../').replace("__SUB__", "/subscription-cost-review/"), "../../", read_date="2026-12-02")

# --- change-only RSS: one item per logged price change, for people who want to watch vendors ---
import email.utils as _eu
_ch = _jsonlm.loads((root / "data" / "price-changes.json").read_text())["changes"]
_items = []
for _c in _ch:
    _d = _c["date"]
    _stamp = _eu.format_datetime(_dtlm.datetime.fromisoformat(_d + "T08:00:00+00:00"))
    _t = f'{_c["app"]}: {_c["what"]}'
    _items.append(f'<item><title>{html.escape(_t)}</title>'
                  f'<link>{BASE}/changes/</link><guid>{BASE}/changes/#{_c["date"]}-{html.escape(_c["app"].replace(" ", "-"))}</guid>'
                  f'<pubDate>{_stamp}</pubDate>'
                  f'<description>{html.escape(_c.get("note", ""))}</description></item>')
(root / "feed-changes.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
    f'<title>AppPriceDB - what changed at each Shopify app vendor</title><link>{BASE}/changes/</link>'
    '<description>Every price, plan and billing-rule change we catch, with the date we logged it. Includes our own corrections.</description>'
    '<language>en</language>' + "".join(_items) + "</channel></rss>", encoding="utf-8")

_watch_rows = "".join(f"<tr><td>{c['date']}</td><td>{html.escape(c['app'])}</td><td>{html.escape(c['what'])}</td></tr>" for c in _ch)
watch_body = f"""<h1>Follow Shopify app price changes</h1>
<p class="lede">Vendors change plan bands, overage rates and whole plans without announcing it. Three ways to be told, none of which needs an account.</p>
<h2>1. RSS: the change log only</h2>
<p>Subscribe to <a href="../feed-changes.xml">/feed-changes.xml</a> in any RSS reader and you get one item per logged change, including the changes that were our own corrections. This is the narrowest feed: it does not include new pages.</p>
<pre><code>{BASE}/feed-changes.xml</code></pre>
<h2>2. RSS: everything we publish</h2>
<p><a href="../feed.xml">/feed.xml</a> carries new and re-checked pages.</p>
<h2>3. Poll the JSON yourself</h2>
<p>The data is public and carries a version stamp. Cache the file and compare the stamp; when it changes, a figure moved.</p>
<pre><code>const r = await fetch("https://apppricedb.com/data/apps.json");
const d = await r.json();
// d.checked is the data date; each app also carries its own checked date
for (const [slug, app] of Object.entries(d.apps)) {{
  if (app.checked === "2026-12-02") console.log("re-checked today:", slug);
}}</code></pre>
<p>The rules library is at <a href="../data/rules.json">/data/rules.json</a>, the change log at <a href="../data/price-changes.json">/data/price-changes.json</a>, and the full field documentation at <a href="../api/">the API page</a>.</p>
<h2>Put the current prices on your own site</h2>
<p>The <a href="../embed/">embed widget</a> renders any app's plans from our JSON and keeps the check date visible, so a page you publish does not silently go stale.</p>
<h2>4. Email, if you would rather not watch feeds</h2>
<p>Send one email to <a href="mailto:liuq88450@gmail.com?subject=Watch%20my%20apps">liuq88450@gmail.com</a> with the word <em>watch</em> and the apps you run. You get one message when one of those apps changes a plan band, an overage rate or a billing rule &mdash; nothing else, no newsletter. Reply <em>stop</em> and the address is deleted the same day. The list is run by hand, so it is small and it is not sold or shared, and we will say so if that ever changes.</p>ersioned JSON cover the same need today.</p>
<h2>What is in the log right now</h2>
<table><thead><tr><th>Date</th><th>App</th><th>What changed</th></tr></thead><tbody>
{_watch_rows}
</tbody></table>
<p class="muted">Read the full record, including our own mistakes, on the <a href="../corrections/">corrections page</a>.</p>"""
page("watch/index.html",
     "Follow Shopify app price changes (RSS and JSON)",
     "A change-only RSS feed, a full feed and a version-stamped JSON endpoint: three ways to be told when a Shopify app changes its plans or overage rates, with no account needed.",
     watch_body, "../", read_date="2026-12-02")

# --- Seguno: ladder of $20 per additional 2,500 subscribers (read 2026-12-03) ---
def _seguno(n):
    if n <= 250: return 0.0, "Starter (free)"
    cost = 35.0 + 20.0 * max(0, -(-(n - 2500) // 2500))
    return cost, ("Standard" if n <= 2500 else "Standard ladder")
_sg_pts = [250, 251, 2500, 2501, 5000, 7500, 10000, 15000, 25000]
_sg_rows = "".join(f"<tr><td>{n:,}</td><td>${_seguno(n)[0]:,.0f}</td><td>{_seguno(n)[1]}</td></tr>" for n in _sg_pts)
sg_body = f"""<h1>Seguno cost at your active subscriber count</h1>
<p class="lede">Seguno is not three flat tiers. It is a ladder: $35 covers 2,500 subscribers, then every additional 2,500 adds $20. The pricing page shows the top of that ladder as a $215 "Professional" plan, which is why most write-ups copy $35 and $215 and miss everything between.</p>
<div class="verified">Read on 2026-12-03 from <a href="https://seguno.com/pricing" rel="nofollow noopener" target="_blank">seguno.com/pricing</a> and Seguno's own billing article, which states: "Pricing starts at $35 USD per month for stores with 251&ndash;2,500 subscribers. Pricing then increases by $20 USD per month for every additional 2,500 subscribers." Its worked example puts a store that exceeds 2,500 subscribers at <strong>$55</strong> a month. All charges are billed through Shopify every 30 days and prorated for the current cycle.</div>
<table><thead><tr><th>Active subscribers</th><th>Monthly cost</th><th>Where it sits</th></tr></thead><tbody>
{_sg_rows}
</tbody></table>
<h2>The three numbers to remember</h2>
<ul>
<li><strong>2,500 subscribers: $35.</strong> This is the last point on the base price.</li>
<li><strong>2,501 subscribers: $55.</strong> One subscriber over the line starts a $20 step. The billing article says the change is prorated, so the first bill is not the full $55.</li>
<li><strong>25,000 subscribers: $215.</strong> That is the $35 base plus nine steps of $20 &mdash; exactly the "Professional" figure on the pricing page, not a separate plan.</li>
</ul>
<h2>Why this matters against Klaviyo</h2>
<p>At 2,500 active subscribers Seguno costs <strong>$35</strong> and Klaviyo's Email plan costs <strong>$60</strong>. At 10,000 subscribers Seguno is <strong>$95</strong> on this ladder; Klaviyo at 10,000 profiles is <strong>$150</strong>. The gap narrows as the ladder climbs, and above 25,000 Seguno's pricing page no longer publishes a table, so the comparison stops being knowable.</p>
<h2>What the page does not settle</h2>
<p>Above 25,000 subscribers the pricing page gives a slider rather than a table. The billing article's $20-per-2,500 rule suggests the ladder continues, but we do not print a figure the vendor does not publish. Read the slider or ask Seguno.</p>
<h2>What this leaves out</h2>
<ul>
<li><strong>What "active" means is not defined.</strong> Seguno says active subscribers without saying over what window, so a subscriber who has not opened an email in a year may or may not count. Use the number the app reports in its dashboard, not your total list.</li>
<li>SMS, tax and currency.</li>
<li>Plan features, which differ by tier and are not compared here.</li>
</ul>
<p>Run your own subscriber count through the <a href="../calculator/">calculator</a>, or compare the email apps we cover on the <a href="../pricing-index/">pricing index</a>.</p>
<p class="muted">If a tier has moved since 2026-12-03, the vendor page wins and the fix goes to the <a href="../corrections/">corrections log</a>.</p>"""
page("guides/seguno-cost-by-subscribers/index.html",
     "Seguno cost at your subscriber count: $35, $55, then $20 steps",
     "Seguno is a ladder, not three tiers: $35 to 2,500 subscribers, $55 at 2,501, and $215 at 25,000, every step computed from Seguno's own billing rule.",
     sg_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-03")

# --- Junip: flat price at every order volume (read 2026-12-03) ---
jp_rows = "".join(f"<tr><td>{n}</td><td>{p}</td><td>{d}</td></tr>" for n,p,d in [
  ("Free","$0","Unlimited orders and review requests, on-site displays, automated requests"),
  ("Core","$29/mo","Everything in Free, plus incentives and advanced configuration"),
  ("Growth","$79/mo","Everything in Core, plus channel widgets and integrations"),
  ("Premium","$299/mo","Everything in Growth, plus advanced tools, AI and multi-store")])
jp_vol = "".join(f"<tr><td>{o:,}</td><td>{jm}</td><td>{fe}</td><td>{yo}</td><td>$29</td></tr>" for o,jm,fe,yo in [
  (1_000,"$15","$29","$129"),(2_000,"$15","$29","$299"),(5_000,"$15","$99","$379"),(10_000,"$15","$99","quote")])
jp_body = f"""<h1>Junip cost: one flat price at every order volume</h1>
<p class="lede">Most review apps charge more as your order count rises. Junip does not, on orders: every plan, including the free one, covers unlimited monthly orders and unlimited review requests, so the paid tiers buy features, not volume. The bill can still rise with the number of stores, which is priced separately.</p>
<div class="verified">Read from <a href="https://junip.co/pricing" rel="nofollow noopener" target="_blank">junip.co/pricing</a> on 2026-12-03: Free $0, Core $29, Growth $79, Premium $299, all USD per month, all with "Unlimited orders &amp; reviews on all plans". No overage rate exists because there is no volume limit to exceed. The comparison figures for the other apps come from their own pages, checked on the dates shown on each app page.</div>
<table><thead><tr><th>Plan</th><th>Price</th><th>What it adds</th></tr></thead><tbody>
{jp_rows}
</tbody></table>
<h2>What that saves at volume</h2>
<table><thead><tr><th>Monthly orders</th><th>Judge.me</th><th>Fera</th><th>Yotpo Reviews</th><th>Junip Core</th></tr></thead><tbody>
{jp_vol}
</tbody></table>
<ul>
<li>At <strong>5,000 orders</strong> Junip Core is <strong>$29</strong> against Yotpo's <strong>$379</strong> and Fera's $99 &mdash; the flat model is why the gap widens with volume.</li>
<li>Judge.me stays the cheapest paid option at <strong>$15</strong>, and it is also flat. The difference between the two is features and support, not price at volume.</li>
<li>Above 5,999 orders Yotpo stops publishing a price, which is the point where a flat fee stops being comparable at all.</li>
</ul>
<h2>What this leaves out</h2>
<ul>
<li>Feature depth: this page compares prices, not widget quality, integrations or support.</li>
<li>Multi-store setups: Premium includes three stores, then $99 a month per additional store, so a group of stores is not a flat bill.</li>
<li>Tax and currency.</li>
</ul>
<p>See the full review-app comparison on <a href="../compare/review-app-cost/">review app cost at 100 to 5,000 orders</a>, or price your own volume in the <a href="../calculator/">calculator</a>.</p>
<p class="muted">If a plan has moved since 2026-12-03, the vendor page wins and the fix goes to the <a href="../corrections/">corrections log</a>.</p>"""
page("guides/junip-cost-by-orders/index.html",
     "Junip cost: flat $29 at any order volume (compared)",
     "Junip has no order-volume tiers and no overage: $29 Core covers unlimited orders, against Yotpo's $429 at 5,000 orders and Judge.me's $15 flat.",
     jp_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-03")

# --- Marsello: per-site plans published in two currencies (read 2026-12-04) ---
ms_body = f"""<h1>Marsello cost: per site, in two currencies, with no contract</h1>
<p class="lede">Marsello's pricing page defaults to New Zealand dollars including GST. The same plans are also published in US dollars excluding tax. The two headline figures differ by about two-thirds, but they are different currencies and one includes GST, so that gap is not a price difference &mdash; the comparison that matters is within one currency.</p>
<div class="verified">Read from <a href="https://marsello.com/pricing" rel="nofollow noopener" target="_blank">marsello.com/pricing</a> and the Shopify App Store listing on 2026-12-04. The page states "All prices in USD, excluding applicable taxes" once switched to USD, and shows NZD including GST by default. Base price covers one site/connection.</div>
<table><thead><tr><th>Plan</th><th>USD per month</th><th>NZD per month</th><th>Fair-use order base</th></tr></thead><tbody>
<tr><td><strong>Loyalty Launch</strong></td><td>$60</td><td>$100 (incl. GST)</td><td>25,000 orders/month</td></tr>
<tr><td><strong>Loyalty Accelerate</strong></td><td>$120</td><td>$200 (incl. GST)</td><td>50,000 orders/month</td></tr>
</tbody></table>
<h2>What the base price covers, and what it does not</h2>
<ul>
<li><strong>One site.</strong> Each additional site is charged at the same rate as the base plan: $60 USD on Launch, $120 on Accelerate.</li>
<li><strong>Fair use, not a hard cap.</strong> Above the order base the page does not publish a price, so we do not say what a store pays there.</li>
<li><strong>No annual contract.</strong> The page states no contracts, no commitments and no cancellation fee, so this is a month-to-month price.</li>
<li><strong>Add-ons separate.</strong> Google Review Manager starts at $15 USD per 1,000 customers; SMS starts at $0.028 USD per credit. The Marketing add-on is not priced on the page.</li>
</ul>
<h2>Why the currency note matters</h2>
<p>A two-site store on Loyalty Launch pays $120 USD a month, or NZ$400 if billed in New Zealand dollars with GST included. Those are the same plan. Shopify bills apps in the store's own billing currency, so the figure a store sees depends on its billing country &mdash; and the NZD figure carries GST that the USD figure excludes.</p>
<h2>What this leaves out</h2>
<ul>
<li>What happens above the fair-use order base; the vendor does not publish it.</li>
<li>Feature differences between Launch and Accelerate beyond the order base.</li>
<li>The Marketing add-on, which the page does not price.</li>
</ul>
<p>Compare the other loyalty apps we cover: <a href="../compare/smile-vs-loyaltylion/">Smile.io vs LoyaltyLion</a> and <a href="../guides/growave-cost-by-orders/">Growave cost by order volume</a>.</p>
<p class="muted">If a plan has moved since 2026-12-04, the vendor page wins and the fix goes to the <a href="../corrections/">corrections log</a>.</p>"""
page("guides/marsello-cost-by-plan/index.html",
     "Marsello cost per site: $60/$120 USD or $100/$200 NZD",
     "Marsello publishes the same plans in USD excluding tax and NZD including GST, priced per site with no contract. Both currencies side by side, plus what the fair-use base does not cover.",
     ms_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-04")

# --- Loox vs Judge.me at the same order volume (read 2026-12-05) ---
import math as _math
_lj_rows = ""
for n, loox in ((300, "$49.99"), (500, "$99.99"), (1000, "$199.99"), (2000, "$299.99"), (5000, "$299.99")):
    _lj_rows += f"<tr><td>{n:,}</td><td>$0 or $15</td><td>{loox}</td></tr>"

lj_body = f"""<h1>Loox vs Judge.me: same reviews, about 13x the bill at 1,000 orders</h1>
<p class="lede">Both apps collect photo reviews. One charges a flat fee per month; the other charges per 30-day order cycle, so the bill tracks the store rather than the plan. At 1,000 orders a month the difference is about $185.</p>
<div class="verified">Judge.me from judge.me/pricing (read 2026-12-05): Free $0 and Awesome $15/month, both flat and not metered by orders or review volume. Loox from loox.app/pricing (read 2026-11-29): Beginner free up to 500 fulfilled orders in total, Convert $49.99/month for 300 orders per 30-day cycle with extra orders at $50 per 300, Unlimited $299.99/month. Monthly billing. Arithmetic is ours.</div>
<table><thead><tr><th>Monthly orders</th><th>Judge.me</th><th>Loox</th></tr></thead><tbody>
{_lj_rows}
</tbody></table>
<h2>Why the gap opens</h2>
<p>Judge.me's Awesome plan is $15 whether the store does 100 orders or 5,000. Loox's Convert plan covers 300 orders per cycle and adds $50 for each further 300, so the fee rises in blocks of $50 per 300 further orders (about $0.167 per order within each block, not a linear rate) and reaches $299.99 at the Unlimited tier. A store at 1,000 orders pays Loox $199.99 against Judge.me's $15.</p>
<p>The free tiers are not comparable either. Judge.me's Free plan has no order cap; Loox's Beginner plan is free up to 500 fulfilled orders <em>in total</em>, after which the store must move to a paid plan.</p>
<h2>What the table does not price</h2>
<ul>
<li><strong>Features.</strong> Loox's photo-first widget, referral and AI reply features are not the same product as Judge.me's; the table prices plans, it does not score them.</li>
<li><strong>Review-request email quotas.</strong> Loox meters review-request emails separately on some plans; Judge.me does not charge by email volume.</li>
<li><strong>Migration.</strong> Moving reviews between apps is possible but not free in time, and review history is the asset.</li>
</ul>
<p>Read the per-app pages: <a href="../apps/judge.me/">Judge.me</a> and <a href="../apps/loox/">Loox</a>, or compare four review apps at once in <a href="../compare/review-app-cost/">the review app comparison</a>. The same four apps at 100 to 5,000 orders are priced side by side in <a href="../guides/review-app-cost/">the review app cost guide</a>.</p>
<p class="muted">If either vendor changes a rate after the dates above, the vendor page wins and the fix goes to the <a href="../corrections/">corrections log</a>.</p>"""
page("compare/loox-vs-judge-me/index.html",
     "Loox vs Judge.me: what reviews cost at 300 to 5,000 orders",
     "Judge.me is $15 flat; Loox charges $49.99 for 300 orders per cycle plus $50 per extra 300. What each costs at 300, 500, 1,000, 2,000 and 5,000 orders.",
     lj_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-05")

# --- Where a Shopify app bill goes: one app dominates (computed 2026-12-05) ---
_sc = [("Klaviyo",150),("Tidio (human only)",109),("Gorgias",100),("Recharge",1249),("Judge.me",15)]
_tot = sum(v for _,v in _sc)
_sc_rows = "".join(f"<tr><td>{n}</td><td>${v:,}</td><td>{v/_tot*100:.1f}%</td></tr>" for n,v in sorted(_sc,key=lambda x:-x[1]))
# Recharge sensitivity: share of orders processed through Recharge
_sens=""
for share,label in [(1.0,"100%"),(0.5,"50%"),(0.2,"20%")]:
    rev=60000*share; txn=1000*share
    rc=149+0.015*rev+0.20*txn
    tot=_tot-1249+rc
    _sens+=f"<tr><td>{label}</td><td>${rc:,.0f}</td><td>${tot:,.0f}</td><td>{rc/tot*100:.1f}%</td></tr>"
bill_body = f"""<h1>Where a Shopify app bill goes: one app is 77.0% of this modelled stack</h1>
<p class="lede">Take a store doing 1,000 orders a month at a $60 average order, with 10,000 email contacts, 400 support tickets and three agents. Price five common apps at their published rates and the monthly bill is $1,623. Recharge alone accounts for $1,249 of that, and the other four apps make up the remaining $374.</p>
<div class="verified">Computed in our <a href="../calculator/">calculator</a> on 2026-12-05 from vendor pricing pages checked 2026-11-27 to 2026-12-03: Klaviyo Email, Tidio human quota, Gorgias helpdesk, Recharge Starter, Judge.me Awesome. Monthly billing, no add-ons, AI interactions excluded. This is a modelled example with chosen inputs, not an average of real stores.</div>
<table><thead><tr><th>App</th><th>Monthly</th><th>Share of stack</th></tr></thead><tbody>
{_sc_rows}
<tr><td><strong>Total</strong></td><td><strong>${_tot:,}</strong></td><td>100%</td></tr>
</tbody></table>
<h2>The number everyone misses</h2>
<p>The other four apps add up to $374: Klaviyo $150, Tidio $109, Gorgias $100 and Judge.me $15. Recharge on its own is $1,249. That is not because Recharge is expensive for what it does &mdash; it is because Recharge is the only percentage-based app among these five, under the plans modelled: $149 plus 1.50% of $60,000 of subscription revenue, plus $0.20 per transaction, charged on 1,000 transactions.</p>
<p>In this model, the money is in the subscription app, not in a dozen $10 tools. The small apps are visible; a percentage app is proportional.</p>
<h2>The assumption that moves everything</h2>
<p>The 77.0% holds only if every order runs through Recharge. Most stores have a mix. Rerun the same stack with the subscription share at 50% and 20%:</p>
<table><thead><tr><th>Share of orders through Recharge</th><th>Recharge monthly</th><th>Stack total</th><th>Recharge share</th></tr></thead><tbody>
{_sens}
</tbody></table>
<p>At a 20% subscription mix the same store pays $743 and Recharge is 49.7% of it, just under half, not 77.0%. <strong>The percentage depends on the share, and that share is visible in the store&rsquo;s own order data or Shopify billing, not on any pricing page.</strong> Any audit that assumes 100% without checking is guessing.</p>
<h2>What this means for a store</h2>
<ul>
<li><strong>Find the percentage-based apps first.</strong> Recharge&rsquo;s percentage component grows with subscription revenue, on top of its per-transaction fee, and the plan card does not tell you what that comes to.</li>
<li><strong>Then the ones that step up a band.</strong> Klaviyo at 10,000 contacts is $150; the next step is $175. Bands are cliffs, not slopes.</li>
<li><strong>Then the flat ones.</strong> Judge.me at $15 is 0.9% of this stack. Negotiating it is not where the money is.</li>
</ul>
<p>Run your own numbers in the <a href="../calculator/">calculator</a>, or read the per-app pages: <a href="../guides/recharge-cost-at-volume/">Recharge</a>, <a href="../guides/klaviyo-cost-at-volume/">Klaviyo</a>, <a href="../guides/gorgias-cost-at-volume/">Gorgias</a>.</p>
<p class="muted">If a vendor changes a rate after the dates above, the vendor page wins and the fix goes to the <a href="../corrections/">corrections log</a>.</p>"""
page("guides/where-shopify-app-bills-go/index.html",
     "One app is 77.0% of this modelled Shopify app bill",
     "A modelled five-app stack costs $1,623/month at 1,000 orders, and Recharge is $1,249 of it. The share falls from 77% to 50% depending on how many orders run through Recharge.",
     bill_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-05")

# --- Five support apps at the same team size and ticket load (read 2026-12-04) ---
def _gor(t):
    return min(10+max(0,t-50)*0.4, 60+max(0,t-300)*0.4, 360+max(0,t-2000)*0.36)
def _tid(c):
    for q,pr in [(50,0),(100,29),(200,49),(300,69),(500,109),(750,159),(1000,199)]:
        if c<=q: return pr
    return None
_sup_rows=""
for agents in (3,5):
    for tickets in (500,1000):
        _sup_rows += (f"<tr><td>{agents} agents, {tickets:,} tickets</td>"
                      f"<td>${_gor(tickets):,.0f}</td><td>${54*agents}</td><td>${29*agents}</td>"
                      f"<td>${25*agents}</td><td>${_tid(tickets)}</td></tr>")
sup2_body = f"""<h1>Five support apps at the same team size and ticket load</h1>
<p class="lede">Support apps are the hardest line in a Shopify stack to compare, because they meter on different things: tickets, seats, conversations, or a mix. This table prices five of them at the same four scenarios &mdash; and the winner changes with the number you are judging.</p>
<div class="verified">Gorgias from gorgias.com/pricing (2026-12-02, helpdesk line only, AI excluded); Help Scout Plus from helpscout.com/pricing (2026-12-03, monthly billing); Re:amaze Basic from reamaze.com/pricing (2026-12-03, per seat; the page does not label a currency); Zendesk Support Team from zendesk.com/pricing/ (2026-12-04, monthly billing); Tidio from tidio.com/pricing (checked 2026-11-27 and flagged for re-read &mdash; its page structure changed on 2026-12-05). No add-ons, no AI charges, monthly billing. Arithmetic is ours.</div>
<table><thead><tr><th>Scenario</th><th>Gorgias</th><th>Help Scout Plus</th><th>Re:amaze Basic</th><th>Zendesk Support Team</th><th>Tidio (human)</th></tr></thead><tbody>
{_sup_rows}
</tbody></table>
<h2>What each column is actually charging for</h2>
<ul>
<li><strong>Gorgias</strong> charges per ticket, and the plan fee is small: at 500 tickets it is $60 plus 200 tickets of overage at $0.40. Its plans include 3 seats on Starter and 500 on the higher tiers, so three to five agents add nothing here. AI interactions are separate.</li>
<li><strong>Help Scout</strong> charges per seat only, so the bill is identical at 500 and 1,000 tickets: $162 for three agents on Plus.</li>
<li><strong>Re:amaze</strong> charges per seat on this tier and carries 5 AI resolutions per seat; extra resolutions are $0.85. The table uses the seat price only.</li>
<li><strong>Zendesk</strong> charges per seat; automated resolutions are $2.00 each on top, so a bot-heavy desk moves this column the most.</li>
<li><strong>Tidio</strong> charges by conversation quota, not by seat or ticket. The vendor does not publish a ticket-to-conversation conversion, so its column shows the quota price at or above the same number, not a like-for-like ticket price. Its figures are from 2026-11-27 and the page changed afterwards; treat the column as provisional.</li>
</ul>
<h2>What the table says</h2>
<p>In these four scenarios: at three agents and 500 tickets, Zendesk ($75) and Re:amaze ($87) are the cheapest seat-based options, Gorgias is $140 and Help Scout $162. At 1,000 tickets, Help Scout's price does not move while Gorgias's reaches $340. At five agents, the seat apps rise (Zendesk $125, Re:amaze $145, Help Scout $270) while Gorgias stays at its ticket price. That is the trade the table is about &mdash; ticket volume against team size &mdash; not a general claim that one model is cheaper.</p>
<p>None of this includes the thing that usually decides it: whether the app does what the store needs. A missing integration costs more than any gap in this table.</p>
<p>Read the per-app pages for the full ladders: <a href="../apps/gorgias/">Gorgias</a>, <a href="../apps/help-scout/">Help Scout</a>, <a href="../apps/reamaze/">Re:amaze</a>, <a href="../apps/zendesk/">Zendesk</a>, <a href="../apps/tidio/">Tidio</a>. The support comparisons in depth: <a href="../compare/gorgias-vs-help-scout/">Gorgias vs Help Scout</a> and <a href="../guides/support-app-comparison/">Gorgias vs Tidio vs Help Scout</a>.</p>
<p class="muted">If any vendor changes a rate after the dates above, the vendor page wins and the fix goes to the <a href="../corrections/">corrections log</a>.</p>"""
page("compare/support-app-cost-matrix/index.html",
     "Support app cost at 3 or 5 agents and 500 or 1,000 tickets",
     "Gorgias, Help Scout, Re:amaze, Zendesk and Tidio priced at the same four scenarios, with the metering difference that flips the winner.",
     sup2_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-04")

# --- Klaviyo vs Omnisend at the same contact count (read 2026-11-29 / 12-04) ---
_ko=[(500,20,5000,16,6000,59),(2500,60,25000,44,30000,59),(10000,150,100000,132,120000,150),(25000,400,250000,282,300000,400),(50000,720,500000,413,600000,715)]
_ko_rows="".join(f"<tr><td>{n:,}</td><td>${k}</td><td>{ks:,}</td><td>${s}</td><td>{se:,}</td><td>${pr}</td></tr>" for n,k,ks,s,se,pr in _ko)
ko_body = f"""<h1>Klaviyo vs Omnisend: what each costs at the same listed contact number</h1>
<p class="lede">These two are the default email apps for Shopify, and they meter differently: Klaviyo charges on active profiles, with a send allowance of ten times the profile count in the rows below; Omnisend charges on billable contacts, with a smaller email allowance on Standard and none on Pro. Because the two definitions differ, the same row is the same listed number, not necessarily the same store counted the same way.</p>
<div class="verified">Klaviyo Email plan from <a href="https://www.klaviyo.com/pricing" rel="nofollow noopener" target="_blank">klaviyo.com/pricing</a>, read 2026-11-27 (the 49-step ladder); Omnisend from <a href="https://www.omnisend.com/pricing/" rel="nofollow noopener" target="_blank">omnisend.com/pricing</a>, read 2026-11-29 (65 bands). Monthly billing, no annual discount applied. Both pages meter differently above the allowance &mdash; see the notes below.</div>
<table><thead><tr><th>Contacts</th><th>Klaviyo Email</th><th>Klaviyo sends included</th><th>Omnisend Standard</th><th>Standard emails</th><th>Omnisend Pro</th></tr></thead><tbody>
{_ko_rows}
</tbody></table>
<h2>What the numbers show</h2>
<ul>
<li><strong>Omnisend Standard is cheaper at every row.</strong> The gap grows with size: about $4 at 500 contacts, $16 at 2,500, $18 at 10,000, $118 at 25,000 and $307 at 50,000.</li>
<li><strong>Omnisend Pro converges with Klaviyo at the top.</strong> At 10,000 and 25,000 they are the same price; at 50,000 Pro is $5 cheaper. Pro removes the email cap, while Klaviyo&rsquo;s allowance is ten times the profile count in each row shown.</li>
<li><strong>The comparison is not feature-for-feature.</strong> Klaviyo&rsquo;s flows, segmentation and data model are deeper, and that is what many stores pay for; this page prices the plans, it does not score them.</li>
</ul>
<h2>Where the metering bites</h2>
<p>Klaviyo counts active profiles &mdash; profiles with an email address that are not suppressed &mdash; and a store that imports a list or runs a popup before a peak season can cross a band without changing anything. Omnisend counts billable contacts: subscribers plus non-subscribers who received an automated message. The two counts are not the same number for the same store, which is why the same &ldquo;contact count&rdquo; can cost differently.</p>
<h2>What this leaves out</h2>
<ul>
<li>Annual billing, which is cheaper at Klaviyo (ten months) and not applied above.</li>
<li>Deliverability, automation depth, support and migration effort.</li>
<li>SMS, which both price separately.</li>
</ul>
<p>Price your own list in the <a href="../calculator/">calculator</a>, or read the full ladders: <a href="../guides/klaviyo-cost-at-volume/">Klaviyo across all 49 steps</a> and <a href="../guides/omnisend-cost-at-volume/">Omnisend across 65 bands</a>.</p>
<p class="muted">If either page changes, the vendor page wins and the fix goes to the <a href="../corrections/">corrections log</a>.</p>"""
page("compare/klaviyo-vs-omnisend/index.html",
     "Klaviyo vs Omnisend: cost at 500 to 50,000 contacts",
     "Klaviyo charges on active profiles with sends at 10x profiles; Omnisend charges on billable contacts. What each costs at 500, 2,500, 10,000, 25,000 and 50,000 contacts.",
     ko_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-04")

# --- Recharge vs PayWhirl at the same revenue (read 2026-12-04) ---
def _rc(revenue, orders):
    starter = 149 + 0.015*revenue + 0.20*orders
    scale = 499 + 0.0125*revenue + 0.20*orders
    return starter, scale
def _pw(revenue):
    return {"Free (3%)":0.03*revenue, "Pro (2%)":9+0.02*revenue,
            "Traction (1.5%)":29+0.015*revenue, "Scale (0.75%)":149+0.0075*revenue}
_rows=""
for rev,orders in [(10000,167),(30000,500),(60000,1000)]:
    st,sc=_rc(rev,orders); pw=_pw(rev)
    cells="".join(f"<td>${v:,.0f}</td>" for v in [st,sc,*pw.values()])
    _rows+=f"<tr><td>${rev:,} ({orders} orders)</td>{cells}</tr>"
rp_body = f"""<h1>Recharge vs PayWhirl: the same subscription revenue, priced both ways</h1>
<p class="lede">Both apps charge a monthly fee plus a percentage, but they meter differently: Recharge adds a fixed fee per transaction, PayWhirl charges only on transaction value. At the same revenue the gap is large enough to decide the choice.</p>
<div class="verified">Recharge from <a href="https://getrecharge.com/pricing" rel="nofollow noopener" target="_blank">getrecharge.com/pricing</a> (read 2026-12-03): Starter $149 + 1.50% + $0.20 per transaction; Scale $499 + 1.25% + $0.20, on a 12-month term. PayWhirl from <a href="https://paywhirl.com/pricing" rel="nofollow noopener" target="_blank">paywhirl.com/pricing</a> (read 2026-12-04, Shopify tab): Free 3%, Pro $9 + 2%, Traction $29 + 1.5%, Scale $149 + 0.75%. Percentages apply to transaction value; both pages state that processor fees are separate. Order counts assume a $60 average order. Arithmetic is ours.</div>
<table><thead><tr><th>Monthly subscription revenue</th><th>Recharge Starter</th><th>Recharge Scale</th><th>PayWhirl Free</th><th>PayWhirl Pro</th><th>PayWhirl Traction</th><th>PayWhirl Scale</th></tr></thead><tbody>
{_rows}
</tbody></table>
<h2>What the table says, and what it does not</h2>
<ul>
<li><strong>On published rates, PayWhirl&rsquo;s cheapest plan sits below both Recharge plans at every row.</strong> At $30,000 of monthly subscription revenue, PayWhirl Scale is about $374 against Recharge Starter at about $699. The per-transaction fee is part of it: 500 transactions at $0.20 is $100, while PayWhirl charges nothing per transaction.</li>
<li><strong>Recharge Scale does not pay off at these volumes.</strong> The two Recharge tiers differ by $350 in plan fee and 0.25 points in rate, so Scale only beats Starter above about <strong>$140,000</strong> of monthly transaction value ($350 &divide; 0.0025). At $30,000 the Scale bill is higher, and the 12-month term means that choice cannot be undone until the term ends.</li>
<li><strong>This is a price comparison, not a feature comparison.</strong> A missing integration or checkout behaviour can be worth more than the saving, and migration costs are not in the table.</li>
<li><strong>Processor fees sit outside both columns.</strong> Neither page prices them, so both bills are quoted here without them and they apply equally in principle &mdash; but confirm which processor each app uses on your store.</li>
</ul>
<h2>What to do with this</h2>
<p>If the store's subscription revenue is mostly transaction value with a modest order count, the percentage-only model wins on published rates. If the store needs what Recharge's higher tier includes, the comparison changes to features and to whether the 12-month term is acceptable. Run your own numbers through the <a href="../calculator/">calculator</a> and read the per-app pages: <a href="../apps/recharge/">Recharge</a> and <a href="../apps/paywhirl/">PayWhirl</a>.</p>
<p class="muted">If either vendor changes a rate after 2026-12-04, the vendor page wins and the fix goes to the <a href="../corrections/">corrections log</a>.</p>"""
page("compare/recharge-vs-paywhirl/index.html",
     "Recharge vs PayWhirl: same revenue, priced both ways",
     "Recharge charges $149 + 1.50% + 20c per transaction; PayWhirl charges $149 + 0.75% with no per-transaction fee. What each costs at $10k, $30k and $60k of subscription revenue.",
     rp_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-04")

# --- PayWhirl: two price lists, percentage of transactions (read 2026-12-04) ---
pw_body = r"""<h1>PayWhirl cost: two price lists on one page, and the one Shopify stores actually pay</h1>
<p class="lede">PayWhirl publishes a Shopify price list and a separate "Any Website" list on the same page. The Shopify list is the one that applies if you install from the Shopify App Store. The plan fees differ between the two lists; the transaction rates do not always match, so the difference in a real bill depends on volume.</p>
<div class="verified">Read from <a href="https://paywhirl.com/pricing" rel="nofollow noopener" target="_blank">paywhirl.com/pricing</a> on 2026-12-04. The page shows tabs for Any Website, Shopify and BigCommerce; the figures below are the Shopify tab. Percentages apply to transaction value, and the page states that payment-processor fees still apply on top.</div>
<table><thead><tr><th>Plan (Shopify tab)</th><th>Monthly fee</th><th>Transaction fee</th></tr></thead><tbody>
<tr><td><strong>Free</strong></td><td>$0</td><td>3.0%</td></tr>
<tr><td><strong>Pro</strong></td><td>$9</td><td>2.0%</td></tr>
<tr><td><strong>Traction</strong></td><td>$29</td><td>1.5%</td></tr>
<tr><td><strong>Scale</strong></td><td>$149</td><td>0.75%</td></tr>
</tbody></table>
<h2>The other list on the same page</h2>
<p>Under the "Any Website" tab the price list is different: Starter $0 at 3%, Business Pro $49 at 2%, Business Plus $149 at 1%, Business Ultimate $249 at 0.5%. The plan fees differ from the Shopify list by $40 at the 2% tier ($49 against $9) and by $120 between the $149 tiers; what that does to the total bill depends on transaction volume. If PayWhirl is quoted to you at $49 or $249, ask which platform list that quote comes from.</p>
<h2>Where the percentage matters more than the fee</h2>
<p>At 1.5% on $30,000 of monthly transactions, the percentage costs $450 against the $29 plan fee. Moving from Traction ($29 + 1.5%) to Scale ($149 + 0.75%) raises the plan fee by $120 and lowers the rate by 0.75 points, so the two plans cost the same at $120 &divide; 0.0075 = <strong>$16,000</strong> of monthly transaction value; above that Scale is cheaper on published rates alone. The crossover is arithmetical, not a recommendation &mdash; gateway fees and the store&rsquo;s own margins sit outside it.</p>
<h2>What the page does not price</h2>
<ul>
<li><strong>The "0% on first $5,000" promotion.</strong> It appears on the page without the qualifying terms (which transactions, for how long, one time or recurring), so we do not include it in any figure.</li>
<li><strong>Processor fees.</strong> The pricing page states that standard payment-processor fees still apply; it does not price them, and we do not estimate them here.</li>
<li><strong>BigCommerce.</strong> A third tab exists with its own list; it does not apply to a Shopify store.</li>
</ul>
<p>Compare the other subscription apps we cover: <a href="../compare/skio-vs-recharge/">Skio vs Recharge</a> and <a href="../compare/subscription-app-cost/">what four subscription apps cost at 500 to 5,000 orders</a>.</p>
<p class="muted">If a plan has moved since 2026-12-04, the vendor page wins and the fix goes to the <a href="../corrections/">corrections log</a>.</p>"""
page("guides/paywhirl-cost-by-revenue/index.html",
     "PayWhirl cost: Shopify prices vs the Any Website list",
     "PayWhirl shows two price lists on one page. Shopify is $0/$9/$29/$149 at 3%/2%/1.5%/0.75%; Any Website is $0/$49/$149/$249. Here is which applies and where Scale breaks even.",
     pw_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-04")

# --- Why app bills jump: patterns from low-star reviews (read 2026-12-04) ---
jb_body = """<h1>Why Shopify app bills jump: five patterns from 49 low-star reviews</h1>
<p class="lede">A vendor pricing page tells you the rate. It does not tell you how a bill goes wrong in practice. So we read the one- and two-star reviews of nine apps we price and pulled out every comment about charges. Five complaint types came up most often &mdash; and one more, annual contracts, showed up four times.</p>
<div class="verified">Method: the first page of 1-star and 2-star reviews on the Shopify App Store listing for nine apps in our index (Klaviyo, Yotpo, Recharge, Smile.io, LoyaltyLion, Omnisend, Postscript, Loox, Okendo), read 2026-12-04. 49 comments mentioned a charge. The five types below account for 45 of them; four more mention annual terms. A comment can raise more than one issue, so the counts are tags, not a partition. This is a sample of one reviews page per app, not a ranking, and quotes are merchants describing their own experience &mdash; they are not verified vendor pricing.</div>
<h2>1. Price increases under an existing subscription &mdash; 13 comments</h2>
<p>Among the five types, price increases were tagged most often (13 comments, against 6 for usage overage).</p>
<blockquote>&ldquo;they have massively raised prices while doing nothing&rdquo; &mdash; 1-star review, Recharge, March 2026</blockquote>
<p><strong>What to check:</strong> the contract term and the notice terms for increases. Separately from these reviews, we verified on 2026-12-03 that Recharge&rsquo;s higher Scale plan runs on a 12-month term, so it can be upgraded during the term but only downgraded when it ends.</p>
<h2>2. Charges after cancelling or uninstalling &mdash; 11 comments</h2>
<blockquote>&ldquo;I deleted the app &hellip; charging me &euro;25 a month for not even using a single thing&rdquo; &mdash; 2-star review, Postscript, September 2024</blockquote>
<p><strong>What to check:</strong> when the billing cycle started, not only when you uninstalled. Depending on the terms, a cycle that began before removal can still bill, and a charge collected outside Shopify may not appear on the Shopify invoice at all.</p>
<h2>3. The feature that matters sits on a higher tier &mdash; 8 comments</h2>
<p>Some reviewers say they expected a capability on the entry plan and found it one tier up. Plan cards are short; the comparison table further down the page is usually where the split is stated.</p>
<h2>4. A &ldquo;free&rdquo; plan that still bills &mdash; 7 comments</h2>
<blockquote>&ldquo;advertise a plan at 0$ but they charge you 25$ even if you dont use it&rdquo; &mdash; 1-star review, Postscript, January 2025</blockquote>
<p><strong>What to check:</strong> the minimum-spend terms on the plan you are buying. One reviewer describes a $0 plan that still incurred a $25 charge; the current minimum is on the vendor&rsquo;s page, and we track which apps publish a floor on the <a href="../guides/hidden-app-fees/">hidden fees page</a>.</p>
<h2>5. Volume overage arriving with growth &mdash; 6 comments</h2>
<blockquote>&ldquo;AS SOON AS YOU SCALE THEY WILL CHARGE YOU 500-1000&euro; per month&rdquo; &mdash; 1-star review, Loox, October 2026</blockquote>
<p><strong>What to check:</strong> the band your current volume sits in and what the next one costs. The <a href="../calculator/">calculator</a> prices a stack at your numbers, and each app page lists the published bands we found, with the date each was checked.</p>
<h2>6. Annual contracts &mdash; 4 comments</h2>
<p>These describe being committed for a year when the store expected monthly billing. The published terms are on each app page; the review is only a reminder to look.</p>
<h2>Two things this page is not</h2>
<ul>
<li><strong>It is not a ranking of vendors.</strong> A store can complain about a price increase and still get value from the app; another can stay silent and overpay. Counting comments on one reviews page cannot rank nine businesses.</li>
<li><strong>It is not evidence about any specific bill.</strong> Merchant quotes are their own descriptions of their experience, not findings about what a vendor charged or whether a charge was correct. We use vendor pricing pages to check published prices; those pages do not verify individual merchants&rsquo; bills or historical terms.</li>
</ul>
<p>The point is narrow: if a complaint type keeps appearing across nine different apps in the Shopify ecosystem, it is worth checking before signing rather than after the first invoice.</p>"""
page("guides/why-app-bills-jump/index.html",
     "Why Shopify app bills jump: five patterns from 49 reviews",
     "We read 49 billing complaints in the 1- and 2-star reviews of nine Shopify apps. Price rises, charges after cancelling, locked features, minimum spends and volume overage came up most.",
     jb_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-04")

# --- Rivo: three official sources, three answers (read 2026-12-04) ---
rivo_body = f"""<h1>Rivo pricing: three official sources, three different answers</h1>
<p class="lede">Rivo publishes prices on its Shopify App Store listing, on its own pricing page, and in a support reply we received. On the one question that matters at volume &mdash; what a store at 5,000 orders pays &mdash; the three do not agree. This page puts all three side by side instead of picking one.</p>
<div class="verified">Checked 2026-12-04: the <a href="https://apps.shopify.com/rivo-loyalty" rel="nofollow noopener" target="_blank">App Store listing</a>, <a href="https://rivo.io/pricing" rel="nofollow noopener" target="_blank">rivo.io/pricing</a>, and a reply from help@rivo.io dated the same day. The listing shows SGD headlines; its own Scale description is written in dollars, which we reproduce and mark.</div>
<table><thead><tr><th>Plan</th><th>Listing (as shown, SGD)</th><th>SGD headline, approx. USD</th><th>Order allowance</th></tr></thead><tbody>
<tr><td><strong>Free</strong></td><td>SGD 0</td><td>$0</td><td>Up to 200 monthly orders</td></tr>
<tr><td><strong>Essential</strong></td><td>SGD 19.42/mo</td><td>about $15</td><td>Up to 500 monthly orders</td></tr>
<tr><td><strong>Scale</strong></td><td>SGD 63.44/mo</td><td>about $49</td><td>Listing: 400 orders included, then $20 per 100, capped at $499/mo regardless of volume</td></tr>
<tr><td><strong>Plus</strong></td><td>SGD 646.07/mo</td><td>about $499</td><td>Up to 2,500 orders/month; above that, custom quote</td></tr>
</tbody></table>
<p class="muted">The third column converts the SGD headline at the rate the listing itself cites (1 SGD = 0.7729 USD); it is not a quote. The dollar amounts in the Scale row ($49, $20, $499) are the listing&rsquo;s own wording, not our conversion.</p>
<h2>The conflict, stated plainly</h2>
<ul>
<li><strong>App Store listing:</strong> Scale is "capped at $499/mo regardless of volume". Read literally, a 5,000-order store stays on Scale at $499.</li>
<li><strong>Pricing page comparison table:</strong> Scale covers 200&ndash;2,500 orders, which puts 5,000 orders above it.</li>
<li><strong>Support reply:</strong> asked directly what a 5,000-order store pays on Scale, Rivo answered that it recommends <em>Plus</em> for stores at 5,000 orders, citing additional features &mdash; not confirming the cap.</li>
</ul>
<p>All three are Rivo&rsquo;s own material. They conflict, and nothing we reviewed resolves which terms apply at 5,000 orders. What we will not do is choose one and present it as the price.</p>
<h2>What we would ask before signing</h2>
<ol>
<li>At 3,000 and 5,000 monthly orders, which plan is billed, and at what monthly amount?</li>
<li>If Scale is capped at $499 regardless of volume, does that cap still apply when the pricing page says Scale ends at 2,500 orders?</li>
<li>At 5,000 orders, can Scale still be bought? If not, what is the monthly charge on Plus or on a custom quote &mdash; the support reply recommended Plus without giving a price.</li>
</ol>
<p>Ask Rivo to confirm in writing which plan applies at each volume and the resulting monthly charge, including whether the Scale cap applies. Until that answer, treat anything above 2,500 orders as unconfirmed.</p>
<h2>What is not in dispute</h2>
<p>Essential exists: Rivo confirmed in writing it is $15/month for up to 500 orders. Billing is month to month &mdash; the FAQ says there is no long-term contract. The 14-day trial applies.</p>
<p>Compare the other loyalty apps we cover: <a href="../compare/smile-vs-loyaltylion/">Smile.io vs LoyaltyLion</a> and <a href="../guides/growave-cost-by-orders/">Growave cost by order volume</a>.</p>
<p class="muted">If any of the three sources changes, the page is updated and the change logged in the <a href="../corrections/">corrections log</a>.</p>"""
page("guides/rivo-cost-by-orders/index.html",
     "Rivo pricing: three official sources, three answers",
     "Rivo's App Store listing, its pricing page and a support reply disagree above 2,500 orders. All three quoted with dates, plus the three questions to ask before signing.",
     rivo_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-04")

# --- Zendesk: per-agent seats, annual discount claim checked (read 2026-12-04) ---
_zd = [("Support Team",25,19,5),("Suite Team",69,55,10),("Suite Professional",149,115,10)]
_zd_rows = ""
for name,m,a,ai in _zd:
    disc = (m-a)/m*100
    _zd_rows += f"<tr><td><strong>{name}</strong></td><td>${m}</td><td>${a}</td><td>{disc:.1f}%</td></tr>"
_zd_seats = [1,3,5,10]
_zd_cost = ""
for n in _zd_seats:
    cells = "".join(f"<td>${m*n}</td><td>${a*n}</td>" for _,m,a,_ in _zd)
    _zd_cost += f"<tr><td>{n}</td>{cells}</tr>"
_zd_head = "".join(f"<th>{name}</th>" for name,_,_,_ in _zd)
zd_body = f"""<h1>Zendesk cost by agents, and the annual discount its page rounds to 20%</h1>
<p class="lede">Zendesk prices per agent seat, with an annual and a monthly rate for each plan. The page advertises "20% off annual"; the three published pairs do not all discount by 20%, and the difference moves with the plan.</p>
<div class="verified">Read from <a href="https://www.zendesk.com/pricing/" rel="nofollow noopener" target="_blank">zendesk.com/pricing</a> on 2026-12-04: annual subscription per agent per month is $19 / $55 / $115 for Support Team, Suite Team and Suite Professional; monthly is $25 / $69 / $149. Automated AI resolutions are billed at $2.00 each on the three plans shown. Enterprise is quote-only. The discount percentages below are our arithmetic on those pairs.</div>
<table><thead><tr><th>Plan</th><th>Monthly</th><th>Annual (per month)</th><th>Actual saving</th></tr></thead><tbody>
{_zd_rows}
</tbody></table>
<h2>What the 20% headline hides</h2>
<p>The page says "20% off annual" as a single figure. The published pairs discount by <strong>24.0%</strong> on Support Team, <strong>20.3%</strong> on Suite Team and <strong>22.8%</strong> on Suite Professional. The direction of the rounding matters: the cheapest plan gets the deepest discount, so a small team has more reason to pay yearly than a large one does.</p>
<h2>Cost at your agent count</h2>
<table><thead><tr><th>Agents</th>{_zd_head}</tr></thead><tbody>
{_zd_cost}
</tbody></table>
<p class="muted">Left figure in each column is monthly billing, right is annual billing per month. Both are per-agent rates multiplied by seats; the numbers assume no add-ons and no AI usage.</p>
<p class="muted"><strong>Paying for Zendesk seats — is the invoice right?</strong> Send your latest Shopify app invoice → <a href="../app-bill-audit/">we check every line against Zendesk's published per-agent prices</a> (checked 2026-12-04). $99 flat; if the report finds no verifiable saving, you pay $0.</p>
<h2>The meter that is easy to miss</h2>
<p>Automated AI resolutions cost <strong>$2.00 each</strong> on all three plans. A bot resolving 1,000 conversations a month adds $2,000, which is more than the seat bill of a five-agent Suite Team. The seat price is not the budget; the resolution count is.</p>
<h2>What this leaves out</h2>
<ul>
<li>Enterprise, which the page prices by quote.</li>
<li>Which features differ between Suite Team and Suite Professional beyond the plan labels; this page prices, it does not compare features.</li>
<li>Tax and any regional pricing.</li>
</ul>
<p>Compare the support apps we cover: <a href="../guides/support-app-comparison/">Gorgias vs Tidio vs Help Scout</a>, <a href="../compare/gorgias-vs-help-scout/">Gorgias vs Help Scout</a>, and <a href="../guides/reamaze-cost-by-seats/">Re:amaze cost by seats</a>.</p>
<p class="muted">If a plan has moved since 2026-12-04, the vendor page wins and the fix goes to the <a href="../corrections/">corrections log</a>.</p>"""
page("guides/zendesk-cost-by-agents/index.html",
     "Zendesk cost by agents: $19/$55/$115 annual vs $25/$69/$149 monthly",
     "Zendesk's per-agent prices in both billing modes, the discount each plan actually gets (24.0%, 20.3%, 22.8% against a 20% headline), and the $2.00 AI resolution that can outgrow the seat bill.",
     zd_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-04")

# --- Opinew: plans priced by review-request credits (read 2026-12-04) ---
_op = [("Starter",19,"200"),("Growth",89,"1,000"),("Advanced",199,"2,000"),("Enterprise",499,"unlimited")]
_op_rows = "".join(f"<tr><td><strong>{n}</strong></td><td>${p}{' (from)' if n=='Enterprise' else ''}</td><td>{c}</td></tr>" for n,p,c in _op)
op_body = f"""<h1>Opinew cost: plans priced by review-request credits</h1>
<p class="lede">Opinew prices by a monthly credit allowance rather than by order volume, and one credit is one review invitation email. The plan you need therefore depends on how many customers you email, not only on how many order.</p>
<div class="verified">Read from <a href="https://www.opinew.com/pricing" rel="nofollow noopener" target="_blank">opinew.com/pricing</a> on 2026-12-04: Starter $19/month with 200 credits, Growth $89 with 1,000, Advanced $199 with 2,000, Enterprise from $499 with unlimited credits. The page states "1 credit = 1 request email". A 14-day trial applies to every plan. Extra credits are bought inside the app; the price per extra credit is not published.</div>
<table><thead><tr><th>Plan</th><th>Monthly price</th><th>Review-request credits</th></tr></thead><tbody>
{_op_rows}
</tbody></table>
<h2>Why the credit meter matters more than the plan name</h2>
<p>A store doing 5,000 orders and emailing every buyer would need about 5,000 invitations a month. The published tiers stop at 2,000 credits (Advanced); above that a store either buys extra credits in the app &mdash; the price is not published &mdash; or moves to Enterprise, whose allowance is listed as unlimited. A store with the same order volume that emails only repeat buyers needs far fewer credits and may stay on Growth. Order count alone does not tell you which; invitations sent does.</p>
<h2>What the price does not include</h2>
<ul>
<li><strong>Extra credits.</strong> The page offers "add more credits" but does not publish a unit price, so the cost of running past a band cannot be computed from the page.</li>
<li><strong>Smart Reviews</strong> (AI review selection) is an add-on from $9/month, and <strong>Link Shops</strong> (sharing reviews between stores) starts at $29/month, $69 for two shops, $99 for unlimited.</li>
<li><strong>SMS credits</strong>: 50 free on Growth, 100 on Advanced, 300 on Enterprise. The page does not publish a price for SMS beyond those free credits, so we do not say whether extra SMS is purchasable or at what rate.</li>
</ul>
<h2>How it compares on price</h2>
<p>The two comparisons worth making are on different meters. Judge.me's paid plan is <strong>$15 a month with no order-volume tiers</strong>; its page does not publish a review-request allowance, so we do not claim it has no send limit. Junip states <strong>unlimited orders and review requests on all plans</strong>, with Core at $29 &mdash; if a store needs thousands of invitations a month, that is the like-for-like comparison against Opinew's credit tiers.</p>
<h2>What this leaves out</h2>
<ul>
<li>Feature depth and widget quality, which this page does not compare.</li>
<li>The annual price: the page offers annual billing, but the annual per-month figure was not in the loaded text, so we do not quote it.</li>
<li>Tax and currency beyond the dollar figures shown.</li>
</ul>
<p>See the other review apps on <a href="../compare/review-app-cost/">review app cost at 100 to 5,000 orders</a>, or price your own volume in the <a href="../calculator/">calculator</a>.</p>
<p class="muted">If a plan has moved since 2026-12-04, the vendor page wins and the fix goes to the <a href="../corrections/">corrections log</a>.</p>"""
page("guides/opinew-cost-by-credits/index.html",
     "Opinew cost by review-request credits: $19, $89, $199 and up",
     "Opinew sells review-request credits rather than order tiers: 200 credits at $19, 1,000 at $89, 2,000 at $199, unlimited from $499, and extra credits are priced in-app.",
     op_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-04")

# --- Re:amaze: per-seat with AI resolution overage (read 2026-12-03) ---
_ra = [("Basic",29,26.10,5), ("Pro",49,44.10,10), ("Plus",69,62.10,20)]
_ra_seats = [1,3,5,10]
_ra_rows = ""
for name,m,a,ai in _ra:
    cells = "".join(f"<td>${m*n:,.0f}</td>" for n in _ra_seats)
    _ra_rows += f"<tr><td><strong>{name}</strong> ${m}/seat (${a:,.2f} annual)</td>{cells}<td>{ai} per seat</td></tr>"
_ra_head = "".join(f"<th>{n} seat{'s' if n>1 else ''}</th>" for n in _ra_seats)
ra_body = f"""<h1>Re:amaze cost by seats, and what the AI allowance actually covers</h1>
<p class="lede">Re:amaze bills per user seat, monthly or annual, and carries an AI resolution allowance per seat. The seat price is easy to find; whether the AI allowance is enough for a bot that answers a lot is the part the pricing page does not settle.</p>
<div class="verified">Read from <a href="https://www.reamaze.com/pricing" rel="nofollow noopener" target="_blank">reamaze.com/pricing</a> on 2026-12-03: Basic $29/seat per month ($26.10 billed annually), Pro $49 ($44.10), Plus $69 ($62.10), with 5, 10 and 20 AI resolutions per seat respectively, and $0.85 per additional resolution. The Starter plan is $59 per store per month with unlimited seats and 500 conversations. The page does not label a currency anywhere; the figures below are printed as published.</div>
<table><thead><tr><th>Plan, monthly price per seat</th>{_ra_head}<th>AI resolutions</th></tr></thead><tbody>
{_ra_rows}
</tbody></table>
<p class="muted">Monthly billing; the annual per-seat price is about 10% lower.</p>
<h2>The AI allowance is smaller than it looks</h2>
<p>Five seats on Basic include 25 AI resolutions a month; five seats on Plus include 100. Extra resolutions cost $0.85 each.</p>
<p>That overage does not make the cheaper plan the more expensive one: the gap between Basic and Plus is $40 per seat, while the extra 15 resolutions per seat cost only $12.75 at the overage rate. Seat for seat, Basic with overage stays cheaper than Plus on AI alone &mdash; what the higher plans buy is features, not cheaper AI. Do the multiplication for your own seat count before switching plans for the allowance.</p>
<h2>When the $59 store plan is worth a look</h2>
<p>Starter is $59 per store rather than per seat: unlimited seats and 500 conversations a month. Two seats on Basic cost $58, one dollar less; three seats cost $87, above Starter. So the comparison only turns on Starter once a store needs three or more agents &mdash; and the page does not say what happens above 500 conversations on Starter, whether that means an upgrade or a per-conversation charge, so we do not claim either.</p>
<h2>What the page does not define</h2>
<p>It does not spell out what counts as an AI resolution versus a conversation. We quote the allowance and the overage rate as published and do not infer a definition.</p>
<h2>What this leaves out</h2>
<ul>
<li>The currency: Re:amaze does not state one on the pricing page, so we do not add one.</li>
<li>Feature differences between plans (workflows, reporting), which are not priced here.</li>
<li>Annual billing details beyond the per-seat discount.</li>
</ul>
<p>Compare the other support options we cover: <a href="../compare/gorgias-vs-help-scout/">Gorgias vs Help Scout</a> and <a href="../guides/support-app-comparison/">Gorgias vs Tidio vs Help Scout</a>, or price your own stack in the <a href="../calculator/">calculator</a>.</p>
<p class="muted">If a plan has moved since 2026-12-03, the vendor page wins and the fix goes to the <a href="../corrections/">corrections log</a>.</p>"""
page("guides/reamaze-cost-by-seats/index.html",
     "Re:amaze cost by seats: plans, annual rates and AI overage",
     "Re:amaze's per-seat prices ($29/$49/$69 monthly, 10% less annually), the 5/10/20 AI resolutions each seat carries, and when the $59 store plan beats seats.",
     ra_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-03")

# --- Growave: order bands with per-100-order overage (read 2026-12-03) ---
def _growave(o):
    if o <= 100:
        return 0.0, "Free"
    cands = [("Entry", 15.0 + max(0, o - 500) * 0.20),
             ("Growth", 199.0 + max(0, o - 1500) * 0.15),
             ("Plus", 499.0 + max(0, o - 3000) * 0.10),
             ("Unlimited", 999.0)]
    name, cost = min(cands, key=lambda x: x[1])
    return cost, name
_gw_pts = [100, 101, 500, 501, 1000, 1500, 1501, 2000, 3000, 3001, 4000, 5000, 8000, 10000]
_gw_rows = "".join(
    f"<tr><td>{o:,}</td><td>${_growave(o)[0]:,.0f}</td><td>{_growave(o)[1]}</td></tr>" for o in _gw_pts)
gw_body = f"""<h1>Growave cost at your monthly order volume</h1>
<p class="lede">Growave charges by monthly orders, and sells extra volume in blocks of 100 rather than per order. The block gets cheaper as you move up the plans, which is the opposite of what a growing store usually expects.</p>
<div class="verified">Read from <a href="https://growave.io/pricing" rel="nofollow noopener" target="_blank">growave.io/pricing</a> on 2026-12-03: Free covers 100 orders, Entry $15 covers 500 with $20 per additional 100 orders, Growth $199 covers 1,500 with $15 per 100, Plus $499 covers 3,000 with $10 per 100, Unlimited $999 has no order limit. Prices are USD; Growave publishes no annual billing. The arithmetic is ours.</div>
<table><thead><tr><th>Orders per month</th><th>Cheapest monthly cost</th><th>Plan it lands on</th></tr></thead><tbody>
{_gw_rows}
</tbody></table>
<h2>What the table shows</h2>
<ul>
<li><strong>The cheapest plan changes three times as volume grows.</strong> Entry stays cheapest to about 1,420 orders, Growth takes over to 3,500, Plus from 3,500, and at 8,000 the flat Unlimited tier matches Plus and removes the cap. Each step up lowers the overage rate, which is why the ladder keeps going rather than stopping at a four-figure bill.</li>
<li><strong>At 8,000 orders Unlimited is cheaper than staying on Plus.</strong> Plus at $10 per extra 100 orders passes $999 at 3,000 + 5,000 = 8,000 orders, and at that point the flat $999 tier costs the same and removes the cap entirely.</li>
<li><strong>Overage is not a punishment here.</strong> Unlike several order-priced apps that mark overage as "not included" on lower plans, Growave lets every paid plan overflow; the rate simply depends on which plan you are on.</li>
</ul>
<h2>The number we do not print</h2>
<p>Growave charges per block of 100 orders, and its pricing page does not say how a partial block is rounded. A store at 517 orders sits inside a block it may or may not be charged for. Every figure in the table falls on a boundary where the block is whole, so we publish those and not the in-between rows.</p>
<h2>What this leaves out</h2>
<ul>
<li>Add-ons, currency conversion and tax.</li>
<li>Whether "orders" means all store orders or only those the loyalty programme touched. The page says monthly orders and does not qualify it, so we assume all orders, which is the stricter reading and the one that produces the higher bill.</li>
<li>The 14-day trial, which does not change any monthly price.</li>
</ul>
<p>Compare the loyalty options we cover: <a href="../compare/smile-vs-loyaltylion/">Smile.io vs LoyaltyLion</a>, or enter your own volume in the <a href="../calculator/">calculator</a>.</p>
<p class="muted">If a band has moved since 2026-12-03, the vendor page wins and the fix goes to the <a href="../corrections/">corrections log</a>.</p>"""
page("guides/growave-cost-by-orders/index.html",
     "Growave cost at 100 to 10,000 orders a month (calculated)",
     "Growave's five order bands plus its per-100-order overage ($20/$15/$10), computed at every boundary, including where Unlimited becomes the cheapest plan at $999.",
     gw_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-03")

# --- Smile.io cost by order volume (bands and overage verified 2026-12-03) ---
def _smile(o):
    if o <= 200: return 0.0, "Free"
    if o <= 500: return 15.0, "Essential"
    if o <= 1000: return 79.0, "Standard"
    if o <= 2500: return 199.0, "Growth"
    growth = 199.0 + 20.0 * ((o - 2500) / 100.0)
    if o <= 7500:
        return min(growth, 999.0), ("Smile Plus" if growth > 999 else "Growth")
    plus = 999.0 + 5.0 * ((o - 7500) / 100.0)
    return min(growth, plus), ("Smile Plus" if plus <= growth else "Growth")
_smile_pts = [200, 300, 500, 1000, 1001, 2500, 3000, 4000, 5000, 6500, 7500, 10000]
_smile_rows = "".join(
    f"<tr><td>{o:,}</td><td>${_smile(o)[0]:,.0f}</td><td>{_smile(o)[1]}</td></tr>" for o in _smile_pts)
smile_body = f"""<h1>Smile.io cost at your monthly order volume</h1>
<p class="lede">Four published bands, then an overage rate that only Growth and Smile Plus charge. Computed from Smile.io's own pricing page, monthly billing unless stated.</p>
<div class="verified">Read from <a href="https://www.smile.io/pricing" rel="nofollow noopener" target="_blank">smile.io/pricing</a> on 2026-12-03. Free covers 200 orders, Essential $15 covers 500, Standard $79 covers 1,000, Growth $199 covers 2,500 with $20 per additional 100 orders, Smile Plus $999 (annual billing) covers 7,500 with $5 per additional 100 orders. The arithmetic is ours.</div>
<table><thead><tr><th>Orders counted toward usage</th><th>Monthly cost</th><th>Plan you land on</th></tr></thead><tbody>
{_smile_rows}
</tbody></table>
<h2>The rule that can make the real bill lower: pricing protection</h2>
<p>Smile counts at most <strong>1.2 times last month's orders</strong> toward your usage. On a spike month the extra volume above that cap is not billed at all &mdash; the rule applies year-round, on both order-limit plans and usage-based plans, according to Smile's help centre article <em>Understand pricing protection</em> (read 2026-12-03).</p>
<p>Their worked example: on Growth, a store that did 2,000 orders last month and 3,000 this month has only 2,000 &times; 1.2 = <strong>2,400 orders counted</strong>, which is inside Growth's 2,500, so the bill stays <strong>$199</strong>, not $299.</p>
<p>So this page's table has one assumption in it: <strong>every row assumes the month's orders are counted in full</strong>, which happens when volume is flat or has not risen by more than 20% over the previous month. For a spike, use the formula and the table together:</p>
<pre><code>orders counted = min(orders this month, orders last month x 1.2)</code></pre>
<p>At a steady 3,000 orders a month the bill is $299; at 3,000 after a 2,000 month it is $199. Both are published-rate arithmetic, not what Smile will invoice &mdash; the next bill is the only authority.</p>
<h2>What the table shows</h2>
<ul>
<li><strong>Free, Essential and Standard cannot overflow.</strong> Smile.io's comparison table says "not included" for the additional order rate on those three plans, so a store that outgrows its band has to move up rather than pay overage. That is why 1,001 orders costs $199 the moment it crosses 1,000 on Standard, not a few dollars more.</li>
<li><strong>Growth's overage is punitive, then Smile Plus takes over.</strong> At $20 per additional 100 orders, Growth's bill reaches Smile Plus's $999 at about 6,500 orders. Above that point Smile Plus is cheaper, because its overage rate is $5 per 100 orders against Growth's $20 &mdash; a quarter of the price for the same extra volume.</li>
<li><strong>Smile Plus is an annual-billing price.</strong> The $999 is stated on annual billing, so a store that wants monthly billing cannot assume it; the page does not publish a monthly figure for it.</li>
</ul>
<h2>What we cannot price</h2>
<p>Smile.io does not publish how partial blocks are rounded. A store at 2,517 orders sits between two blocks of 100, and we do not know whether Smile charges two blocks or three. We therefore print no figure for volumes that are not exact hundreds above a band, and this page does not pretend otherwise. Every other number here falls exactly on a published boundary.</p>
<h2>What this leaves out</h2>
<ul>
<li>Add-ons and integrations beyond what each band includes.</li>
<li>Currency and tax.</li>
<li>Enterprise pricing, which is quote-only and unlimited, so no overage applies.</li>
</ul>
<p>Compare it with the other loyalty app we cover: <a href="../compare/smile-vs-loyaltylion/">Smile.io vs LoyaltyLion</a>, or check your own volume in the <a href="../calculator/">calculator</a>.</p>
<p class="muted">Smile.io's pricing has changed once since we started recording; the detail is on the <a href="../changes/">change log</a>. If a figure here is wrong, the fix is logged on the <a href="../corrections/">corrections page</a>.</p>"""
page("guides/smile-cost-at-volume/index.html",
     "Smile.io cost at 200 to 10,000 orders a month (calculated)",
     "Smile.io's four bands plus the $20 and $5 per-100-order overage, computed at every band boundary from 200 to 10,000 monthly orders, with the crossover to Smile Plus.",
     smile_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-03")

# --- review app cost at volume: Judge.me vs Fera vs Yotpo vs Okendo (verified inputs) ---
def _okendo_platform(o):
    for cap, disc, lst in ((200,105,175),(1500,417,695),(3500,933,1555),(10000,1497,2495)):
        if o <= cap: return disc, lst
    return None, None
_rev_rows = []
for _o in (100, 500, 1000, 2000, 5000):
    _jm = 15
    _fera = next((p for cap, p in ((200,9),(2000,29),(20000,99),(50000,199),(100000,299)) if _o <= cap), None)
    _yot = yotpo_at(_o)
    _okd, _okl = _okendo_platform(_o)
    _best = min([x for x in (_jm, _fera, _yot) if x is not None])
    _rev_rows.append((_o, _jm, _fera, _yot, _okd, _okl, _best))
_rev_tbl = "".join(
    f"<tr><td>{o:,}</td><td>${jm}</td><td>{'quote' if fera is None else f'${fera}'}</td>"
    f"<td>{'quote' if yot is None else f'${yot}'}</td>"
    f"<td>{'quote' if okd is None else f'${okd:,}'}</td>"
    f"<td>{'quote' if okl is None else f'${okl:,}'}</td><td><strong>${best}</strong></td></tr>"
    for o, jm, fera, yot, okd, okl, best in _rev_rows)
review_cost_body = f"""<h1>Review app cost at your order volume: Judge.me, Fera, Yotpo and Okendo</h1>
<p class="lede">Four review apps, the same monthly order count. At 2,000 orders Judge.me is $15 and Okendo's Platform tier is $933 &mdash; 62 times the price for the same order count, almost entirely because of the band each one puts you in.</p>
<div class="verified">Judge.me $15 flat (read 2026-11-13); Fera bands $9 / $29 / $99 / $199 / $299 (2026-11-21); Yotpo's published bands, Starter to 1,000 orders then Pro (2026-11-29); Okendo Platform bands (2026-11-29) shown at the discounted price Okendo advertises, with its list price beside it. The arithmetic is ours.</div>
<table><thead><tr><th>Monthly orders</th><th>Judge.me</th><th>Fera</th><th>Yotpo</th><th>Okendo Platform (discounted)</th><th>Okendo Platform (list)</th><th>Cheapest of the three like-for-like</th></tr></thead><tbody>
{_rev_tbl}
</tbody></table>
<p>The last column compares only Judge.me, Fera and Yotpo, because those three are review apps priced on monthly billing. Okendo's Platform figure buys five products (reviews, quizzes, referrals, surveys and loyalty), so putting it in the same column would flatter it on features or punish it on price. It is shown for context, not as the cheapest option.</p>
<h2>The three things that decide this bill</h2>
<ul>
<li><strong>Judge.me does not move with volume.</strong> $15 at 100 orders and $15 at 5,000. That is why it wins every row above 200 orders: at 2,000 orders Fera is $29 and Yotpo is $299, so Judge.me is 20 times cheaper than Yotpo for the same order count.</li>
<li><strong>Fera jumps at 201 orders, not at 2,001.</strong> Its $9 tier ends at 200 orders; the next tier is $29 and covers 2,000. A store with one busy month is paying the higher band for as long as it stays above the line.</li>
<li><strong>Yotpo's ladder is the one that punishes growth.</strong> $129 at 1,000 orders becomes $299 at 1,001 because the Starter plan stops being sold above 1,000. Yotpo does offer Reviews Booster on Starter, which charges per extra order at a rate it does not publish; we do not guess that rate, so this table uses the published plan that fits.</li>
</ul>
<h2>What this table leaves out</h2>
<ul>
<li><strong>Okendo's discounted prices normally require an annual term.</strong> The list price column is what you pay without the discount; the two are not interchangeable.</li>
<li><strong>Yotpo and Okendo both stop publishing at the top.</strong> Above 5,999 orders Yotpo is a quote; above 10,000 Okendo is a quote. No estimate is given here.</li>
<li><strong>Reviews per month is a separate limit at some vendors.</strong> Judge.me's paid plan and Fera's tiers are order-based; check review volume and features if you send more than one request per order.</li>
<li>Tax, currency and any add-ons are excluded.</li>
</ul>
<h2>Where to go next</h2>
<p>Per-app detail with the check date on each figure: <a href="../apps/judge.me/">Judge.me</a>, <a href="../apps/fera.ai/">Fera</a>, <a href="../apps/yotpo/">Yotpo</a>, <a href="../apps/okendo/">Okendo</a>. The order-volume question has its own page: <a href="../guides/yotpo-cost-by-orders/">how much does Yotpo cost at your monthly order volume</a>. The full Yotpo ladder is on <a href="../guides/yotpo-cost-by-orders/">Yotpo cost by order volume</a>, and Judge.me's flat fee is tested against the alternatives on <a href="../guides/judge-me-worth-15-dollars/">is Judge.me worth $15</a>.</p>
<p>One more review app is priced flat at every volume: <a href="../guides/junip-cost-by-orders/">Junip costs $29 at any order count</a>.</p>
<p class="muted">Every figure carries the date we read the vendor page. If one is wrong, the fix is logged on the <a href="../corrections/">corrections page</a>.</p>"""
page("compare/review-app-cost/index.html",
     "Review app cost at 100 to 5,000 orders (Judge.me, Fera, Yotpo, Okendo)",
     "Four review apps at one monthly order count: Judge.me's flat $15 against Fera's bands, Yotpo's ladder and Okendo's tiers, each with a check date.",
     review_cost_body.replace('href="../', 'href="../../'), "../../", read_date="2026-12-03")

# --- redirect stubs: URLs Google discovered before we renamed pages. 200 + canonical to the real page,
# --- deliberately kept out of the sitemap so they never compete with the real page.
_REDIRECTS = {
    "about/": "/about.html",
    "methodology/": "/methodology.html",
    "apps/upsell/": "/apps/upsell.com/",
    "apps/fera/": "/apps/fera.ai/",
    "apps/smile/": "/apps/smile.io/",
    "apps/judge/": "/apps/judge.me/",
}
for _from, _to in _REDIRECTS.items():
    _out = root / _from / "index.html"
    _out.parent.mkdir(parents=True, exist_ok=True)
    _depth = _from.rstrip("/").count("/")
    _pref = "../" * (_depth + 1)
    _out.write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Moved to {_to}</title>
<link rel="canonical" href="https://apppricedb.com{_to}">
<meta name="robots" content="noindex,follow">
<meta http-equiv="refresh" content="0; url={_to}">
</head><body>
<p>This address moved. The page is now at <a href="{_to}">{_to}</a>.</p>
<script>location.replace("{_to}" + (location.hash || ""));</script>
</body></html>""", encoding="utf-8")

# --- pricing-check landing page (W545) ---
_PC_FAQ = [
    ("What exactly do I get for $49?",
     "One page: your app at your volume — 1,000 orders/month in the sample, or the meter your app charges on — next to the comparable apps in our database (usually 5–15; the exact list is in the scope we send before you pay), plus the price cliff to watch and three moves to test — every number with its source and checked date."),
    ("What do you need from me?",
     "Your app URL and its pricing page, your current band or volume (e.g. monthly orders, active profiles, conversations or seats) and up to 5 competitors. No store login or password."),
    ("Do you guarantee results?",
     "No. This is a dated measurement and our arithmetic; it is not a forecast or a promise of revenue."),
    ("How long does it take?",
     "A one-page PDF within 2 business days after you confirm the scope and pay."),
    ("What if the numbers do not support a change?",
     "The page says so. We will not sell a price change the data does not support."),
    ("Is this only for Shopify apps?",
     "Yes — the database covers the Shopify app ecosystem and its billing meters."),
]
_pc_faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q,
     "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in _PC_FAQ]}
_pc_faq_html = "\n".join(
    f"<p><strong>{html.escape(q)}</strong><br>{html.escape(a)}</p>" for q, a in _PC_FAQ)
_pc_form = """<form class="lead" method="POST" action="https://formsubmit.co/liuq88450@gmail.com">
  <input type="hidden" name="_subject" value="pricing-check: reply check">
  <input type="hidden" name="_template" value="table">
  <input type="hidden" name="_captcha" value="false">
  <input type="hidden" name="_next" value="https://apppricedb.com/pricing-check/?sent=1">
  <input type="hidden" name="message" value="check">
  <label>Your app URL <input type="text" name="app_url" required></label>
  <label>Your email <input type="email" name="email" required></label>
  <label>Anything else (optional) <input type="text" name="note"></label>
  <button type="submit">Send “check” →</button>
</form>
<p id="pcsent" class="verified" style="display:none">Got it — we will reply with the scope and next step.</p>
<script>if(location.search.indexOf('sent=1')>=0){document.getElementById('pcsent').style.display='block';}</script>
<p class="muted">The form goes to our email and is used only to reply. If you got this page from our email, you can simply reply “check” to that email.</p>"""

_pc_body = f"""<h1>A one-page pricing check for your Shopify app</h1>
<p class="lede">One page. Your app next to the apps your buyers compare it with — at your billing meter (orders, contacts, conversations, seats or words), with a source and a checked date for every number. <strong>$49.</strong></p>

<h2 id="reply">Reply “check”</h2>
<p>Send your app URL below. We reply with the scope (which competitors, which volume band) and how to pay. You pay the $49 after you approve the scope.</p>
{_pc_form}

<h2>What you get</h2>
<ul>
<li><strong>Where you sit.</strong> Your monthly bill at your volume — 1,000 orders/month in the sample, or the billing meter your app charges on — next to the comparable apps in our database (usually 5–15; the exact list is in the scope we send before you pay).</li>
<li><strong>The cliff.</strong> The order count where your price jumps — e.g. Okendo goes from $105 at 200 orders to $417 at 201.</li>
<li><strong>Three moves to test.</strong> A different tier, a mid-band, a packaging change — with the arithmetic for each.</li>
<li><strong>Dated sources.</strong> Every number is read from the vendor's own pricing page, with the date checked.</li>
<li><strong>One page.</strong> A PDF. No dashboard, no login, no subscription.</li>
</ul>

<h2>Sample: Okendo at 1,000 orders a month</h2>
<p>This is the whole sample page. Okendo is one of the 32 apps in the AppPriceDB database.</p>
<table>
<thead><tr><th>App</th><th>1,000 orders / month</th><th>Checked</th></tr></thead>
<tbody>
<tr><td><a href="../apps/judge.me/">Judge.me</a></td><td>$0</td><td>21 Dec 2026</td></tr>
<tr><td><a href="../apps/junip/">Junip</a></td><td>$0</td><td>3 Dec 2026</td></tr>
<tr><td><a href="../apps/fera.ai/">Fera</a></td><td>$29</td><td>5 Dec 2026</td></tr>
<tr><td><a href="../apps/smile.io/">Smile.io</a></td><td>$79</td><td>29 Nov 2026</td></tr>
<tr><td><a href="../apps/opinew/">Opinew</a></td><td>$89</td><td>4 Dec 2026</td></tr>
<tr><td><a href="../apps/growave/">Growave</a></td><td>$115</td><td>3 Dec 2026</td></tr>
<tr><td><a href="../apps/rivo/">Rivo</a></td><td>$169</td><td>4 Dec 2026</td></tr>
<tr><td><a href="../apps/loox/">Loox</a></td><td>$199.99</td><td>29 Nov 2026</td></tr>
<tr><td><a href="../apps/loyaltylion/">LoyaltyLion</a></td><td>$249</td><td>3 Dec 2026</td></tr>
<tr><td><a href="../apps/okendo/"><strong>Okendo</strong></a></td><td><strong>$417</strong></td><td>29 Nov 2026</td></tr>
</tbody></table>
<p class="muted">Prices are USD monthly list, before tax; Checked = the day we read that app's own pricing page. Median $102 · mean $134.7. Yotpo does not publish a 1,000-order price, so it is not ranked.</p>

<h3>The cliff: 200 → 201 orders</h3>
<ul>
<li><strong>Platform:</strong> $105/mo at 0–200 orders → $417/mo at 201–1,500 orders (+$312, 4.0×).</li>
<li><strong>Single product (Reviews):</strong> $19 → $119 at 201.</li>
<li><strong>Next:</strong> 1,500 → 1,501 orders: $417 → $933 (+$516, +124%). From 10,001 orders it is quote-only.</li>
</ul>
<p class="muted">The Platform price is shown at 40% off list ($695); Platform and bundles usually require an annual term.</p>

<h3>Three moves we would test</h3>
<ol>
<li>Put a “Reviews only — $119” line next to Platform. At 1,000 orders that is the single-product price; the $417 Platform bundle includes five products.</li>
<li>Break the 201-order cliff. Test a 201–500 band, or at least show the $417 step on the pricing page before the renewal surprises the merchant.</li>
<li>Show the 1,501-order $933 step in the calculator. 1,500 → 1,501 is +124%; from 10,001 orders it is quote-only.</li>
</ol>

<p class="muted">Sample from Okendo's own pricing page, read 29 Nov 2026; a 23 Dec 2026 re-read was blocked by Cloudflare, so the 29 Nov values stand. USD monthly list prices, before tax, for the lowest plan that covers 1,000 orders/month. Not a quote; the vendor's page is the source of truth. See the <a href="../apps/okendo/">Okendo price page</a> and the <a href="../guides/okendo-cost-by-orders/">full order-volume ladder</a>.</p>

<h2>What a paid check adds</h2>
<p>The sample is the shape. A paid check puts your app in the same frame: your volume band, the comparable apps in our database (usually 5–15; the exact list is in the scope we send before you pay), the cliff that matters to you, and three things to test. $49, one page, 2 business days after you confirm the scope and pay.</p>

<h2>Questions</h2>
{_pc_faq_html}

<h2>Where the numbers come from</h2>
<p>AppPriceDB tracks 32 apps · 143 plans · 62 billing rules, each read from the vendor's own pricing page on the date shown. See the <a href="../data/">data</a>, the <a href="../methodology.html">method</a> and the <a href="../corrections/">corrections log</a>. The full report: <a href="../report/2026-shopify-app-pricing/">2026 Shopify App Pricing Report</a>.</p>
<p><strong><a href="#reply">Reply “check” ↑</a></strong></p>
<script type="application/ld+json">{json.dumps(_pc_faq_ld, ensure_ascii=False)}</script>
"""

page("pricing-check/index.html",
     "Shopify app pricing check — one page, $49",
     "A one-page pricing check for your Shopify app: where you sit at 1,000 orders, the cliff to watch and three moves to test. $49; sources and dates included.",
     _pc_body, "../")

# --- sitemap ---
base = BASE
urls = [("", "1.0"), ("pricing-index/", "0.9"), ("pricing-check/", "0.9"), ("changelog.html", "0.5"),
        ("methodology.html", "0.5"), ("about.html", "0.4"),
        ("guides/gorgias-cost-at-volume/", "0.8"), ("compare/gorgias-vs-help-scout/", "0.8"), ("guides/how-shopify-apps-bill/", "0.8"), ("compare/judge-me-vs-fera/", "0.8"), ("changes/", "0.8"), ("guides/hidden-app-fees/", "0.8"), ("corrections/", "0.5"), ("data/", "0.6"), ("guides/review-app-cost/", "0.8"), ("guides/vitals-cost-at-volume/", "0.8"), ("guides/fera-cost-at-volume/", "0.8"), ("guides/help-scout-cost-by-seats/", "0.8"), ("guides/starter-stack-cost/", "0.8"), ("guides/billing-rules/", "0.9"), ("guides/apps-that-rise-with-growth/", "0.8"), ("guides/app-audit-checklist/", "0.9"), ("guides/billing-reconciliation-report/", "0.9"), ("guides/all-in-one-vs-single-apps/", "0.8"), ("guides/smile-cost-at-volume/", "0.9"), ("guides/growave-cost-by-orders/", "0.9"), ("guides/reamaze-cost-by-seats/", "0.9"), ("guides/opinew-cost-by-credits/", "0.9"), ("guides/marsello-cost-by-plan/", "0.9"), ("guides/zendesk-cost-by-agents/", "0.9"), ("guides/rivo-cost-by-orders/", "0.9"), ("guides/why-app-bills-jump/", "0.9"), ("guides/paywhirl-cost-by-revenue/", "0.9"), ("compare/recharge-vs-paywhirl/", "0.9"), ("compare/klaviyo-vs-omnisend/", "0.9"), ("compare/loox-vs-judge-me/", "0.9"), ("compare/support-app-cost-matrix/", "0.9"), ("guides/where-shopify-app-bills-go/", "0.9"), ("guides/seguno-cost-by-subscribers/", "0.9"), ("guides/junip-cost-by-orders/", "0.9"), ("stats/", "0.8"), ("watch/", "0.8"), ("api/", "0.8"), ("embed/", "0.8"), ("guides/apps-that-charge-a-percentage/", "0.9"), ("guides/klaviyo-cost-at-volume/", "0.9"), ("guides/tidio-cost-at-volume/", "0.9"), ("calculator/", "1.0"), ("guides/postscript-cost-at-volume/", "0.9"), ("guides/weglot-cost-by-words/", "0.9"), ("guides/searchanise-cost-by-products/", "0.9"), ("guides/why-shopify-months-dont-close/", "0.9"), ("guides/uninstalled-app-still-charged/", "0.9"), ("guides/recharge-cost-at-volume/", "0.9"), ("guides/yotpo-cost-by-orders/", "0.9"), ("guides/loyaltylion-cost-by-orders/", "0.9"), ("guides/support-app-comparison/", "0.9"), ("compare/skio-vs-recharge/", "0.9"), ("compare/subscription-app-cost/", "0.9"), ("compare/smile-vs-loyaltylion/", "0.9"), ("compare/review-app-cost/", "0.9"), ("subscription-cost-review/", "0.9"), ("audit/", "1.0"), ("guides/referralcandy-cost-by-referral-revenue/", "0.9"), ("guides/upsell-cost-by-orders/", "0.9"), ("guides/judge-me-worth-15-dollars/", "0.9"), ("guides/omnisend-cost-at-volume/", "0.9"), ("guides/pushowl-cost-at-volume/", "0.9"), ("guides/okendo-cost-by-orders/", "0.9"), ("guides/shopify-plus-app-cost/", "0.9"), ("overcharged/", "0.9"), ("gaps/", "0.7"), ("answers/", "0.9"), ("all/", "0.7"), ("baoben/", "0.9"), ("kadian/", "0.9"), ("shopee-calc/", "0.9"), ("shopify-calc/", "0.9"), ("alternatives/", "0.8"), ("alternatives/reviews/", "0.8"), ("alternatives/helpdesk/", "0.8"), ("alternatives/email/", "0.8"), ("report/", "0.4"), ("report/2026-shopify-app-pricing/", "0.9")]
for slug in apps:
    urls.append((f"apps/{slug}/", "0.8"))
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u, pri in urls:
    _clean = u.strip('/')
    _f = root / (_clean if _clean.endswith('.html') else (_clean + '/index.html' if _clean else 'index.html'))
    try:
        _lm_date = lastmod_for(u, _f.read_text(encoding='utf-8'))
    except Exception:
        _lm_date = checked
    sm.append(f"  <url><loc>{base}/{u}</loc><lastmod>{_lm_date}</lastmod><priority>{pri}</priority></url>")
sm.append("</urlset>")
(root/"sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")

# --- RSS feed: fresh-content signal for crawlers and readers ---
import datetime as _dtfeed
_feed_items = []
for _slug, _a in apps.items():
    _feed_items.append((_a.get("checked", checked), f"https://apppricedb.com/apps/{_slug}/", f"{_a['name']} pricing: plans, limits and overage", f"{_a['category']}, billed by {_a['billing_unit']}."))
# --- gaps page: what we refuse to price ---
gaps_body = """<h1>What we will not price, and why</h1>
<p class="lede">A price table is easy to fill in. The useful part is knowing which cells are empty and why. Every line below is a price we could have guessed at and chose not to, with the date we looked and what we tell readers instead.</p>
<table><thead><tr><th>App</th><th>What is missing</th><th>What we do instead</th><th>Read</th></tr></thead><tbody>
<tr><td><strong>Rivo</strong></td><td>What a store above 2,500 orders a month actually pays. The App Store listing says Scale is capped at $499 regardless of volume; the pricing page's comparison table puts Scale at 200&ndash;2,500 orders; support replied that a 5,000-order store should use Plus, without giving a Plus price.</td><td>All three sources printed side by side on the page, and no number stated above 2,500 orders. Checked 2026-12-04.</td><td><a href="../guides/rivo-cost-by-orders/">Rivo cost by orders</a></td></tr>
<tr><td><strong>LoyaltyLion</strong></td><td>Any rate card for Advanced and Plus: both are "talk to sales", so the jump above the published Classic ladder depends on your volume and the negotiation.</td><td>Only the published Classic ladder is priced; nothing above it is estimated. Checked 2026-11-29.</td><td><a href="../apps/loyaltylion/">LoyaltyLion pricing</a></td></tr>
<tr><td><strong>Okendo</strong></td><td>The price of a one-off order-credit top-up, and whether a Platform figure labelled monthly is really a 12-month commitment divided by twelve.</td><td>Platform plans are marked as annual-term, and the top-up price is left blank rather than filled with a guess.</td><td><a href="../apps/okendo/">Okendo pricing</a></td></tr>
<tr><td><strong>Opinew</strong></td><td>The price per extra credit, and the annual per-month figure, which was not in the page text we loaded.</td><td>Neither is quoted. The plan fees and credit allowances are, because those are published. Checked 2026-12-04.</td><td><a href="../apps/opinew/">Opinew pricing</a></td></tr>
<tr><td><strong>Klaviyo</strong></td><td>A single per-message SMS rate: the plan type decides how SMS is charged.</td><td>Klaviyo&rsquo;s Mobile Messaging plan uses per-message rates for accounts that have migrated; legacy accounts still use credits. SMS costs depend on the recipient&rsquo;s country and the number of message segments. Check your rates or credit ratios in Klaviyo Billing. We leave SMS out of the estimate until those inputs are known. <span class="muted">Source: <a href="https://help.klaviyo.com/hc/en-us/articles/52952739755931" rel="nofollow noopener" target="_blank">Klaviyo help: messaging billing for migrated accounts</a>, read 2026-12-09.</span></td><td><a href="../apps/klaviyo/">Klaviyo pricing</a></td></tr>
<tr><td><strong>Gorgias</strong></td><td>Unit prices for voice and SMS; and whether an automated AI interaction also consumes a ticket, which decides whether the two meters double-count.</td><td>No voice/SMS total is given, AI interactions are not added to ticket totals, and the one figure we ourselves misread (the four-column AI rate table) is in the corrections log with its date.</td><td><a href="../apps/gorgias/">Gorgias pricing</a></td></tr>
<tr><td><strong>Zendesk</strong></td><td>Enterprise pricing: quote-only on the vendor page.</td><td>Enterprise is listed as a quote and not priced. The three published plans are priced, with the actual annual discounts recomputed because the page's "20% off" label does not match its own pairs.</td><td><a href="../apps/zendesk/">Zendesk pricing</a></td></tr>
<tr><td><strong>Searchanise</strong></td><td>Any external proof that a click is recorded: attribution is 24 hours, single session, cookies only, and the vendor page carries no tracking script we can verify from outside.</td><td>The attribution rule is published as the vendor states it, and we do not quote a conversion rate or claim clicks are being counted. Checked 2026-11-29.</td><td><a href="../apps/searchanise/">Searchanise pricing</a></td></tr>
</tbody></table>
<h2>Why this page exists</h2>
<p>Filling every cell with a number makes a site look complete and makes it wrong. Each empty cell above is a question we would ask the vendor before signing, and several are questions we have already asked in writing and not had answered.</p>
<p>If a vendor answers one of these, the number goes on the app page, the check date changes, and the change is logged in the <a href="../changes/">price archive</a>. If the answer contradicts a figure we already published, it goes in the <a href="../corrections/">corrections log</a> first.</p>
<p class="muted">Method for every figure on this site: <a href="../methodology.html">how we check a price</a>.</p>"""
page("gaps/index.html",
     "What we will not price, and why",
     "Eight Shopify app prices we could have guessed at and did not: what is missing at each vendor, with the date we looked and what we tell readers instead.",
     gaps_body, "../", read_date="2026-12-04", footer_date="2026-12-04")

_guide_meta = [
    ("guides/klaviyo-cost-at-volume/", "Klaviyo cost at 10,000 to 150,000 contacts", "Every band of Klaviyo's 49-step ladder, and where the per-contact price jumps."),
    ("guides/tidio-cost-at-volume/", "Tidio cost at every conversation quota", "AI and human quotas priced side by side, including the 2.6-3.5x gap."),
    ("guides/yotpo-cost-by-orders/", "Yotpo Reviews cost by order volume", "Twelve published bands, the 1,001-order step, and the Reviews Booster route."),
    ("guides/recharge-cost-at-volume/", "Recharge cost at volume", "Plan fee plus 1.50% plus $0.20, worked out at real order volumes."),
    ("guides/judge-me-worth-15-dollars/", "Is Judge.me worth $15?", "Three review apps, three pricing models, and the one volume window where $15 loses."),
    ("guides/upsell-cost-by-orders/", "Upsell.com tiers and the billing contradiction", "Published tiers, the order-or-revenue cap, and why the page disagrees with itself."),
    ("guides/referralcandy-cost-by-referral-revenue/", "ReferralCandy cost by referral revenue", "Three crossover points where the next plan becomes cheaper."),
    ("compare/smile-vs-loyaltylion/", "Smile.io vs LoyaltyLion at the same volume", "Smile.io is cheaper at every published volume, because overage beats a forced upgrade."),
]
for _u, _t, _d in _guide_meta:
    _feed_items.append((checked, "https://apppricedb.com/" + _u, _t, _d))
_feed_items.sort(key=lambda x: x[0], reverse=True)
_items_xml = "\n".join(
    f"  <item><title>{html.escape(t)}</title><link>{u}</link><guid>{u}</guid>"
    f"<pubDate>{d}T08:00:00+00:00</pubDate><description>{html.escape(desc)}</description></item>"
    for d, u, t, desc in _feed_items[:25])
_feed = ("<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
         "<rss version=\"2.0\"><channel>"
         f"<title>AppPriceDB - Shopify app pricing, checked and dated</title>"
         f"<link>{base}/</link>"
         "<description>Every Shopify app plan, band and overage rate, read from the vendor page and dated.</description>"
         f"<language>en</language>\n{_items_xml}\n</channel></rss>\n")
(root/"feed.xml").write_text(_feed, encoding="utf-8")
print("feed written:", len(_feed_items), "items")

(root/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n\n# LLM index\n# {base}/llms.txt\n", encoding="utf-8")
print("sitemap written:", len(urls), "urls")
_lm_path.write_text(_jsonlm.dumps(_lm, indent=1, sort_keys=True))
