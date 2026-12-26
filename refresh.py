"""Python 3.10+. Run beside index.html. See README.txt."""
import asyncio,json,re,shutil,sys,datetime as dt,webbrowser
from pathlib import Path
from urllib.parse import urlsplit,urljoin
from playwright.async_api import async_playwright
file=Path(__file__).with_name('index.html')
head,body=file.read_text(encoding='utf8').split('<script id=data type=application/json>')
raw,tail=body.split('</script>',1)
data=json.loads(raw)
def key(url):
    u=urlsplit(url)
    return u.netloc.removeprefix('www.')+u.path.rstrip('/')
items={key(r[2]):r for r in data['rows']}
SOURCE_PATTERNS = {'https://www.gsb.stanford.edu/insights/look-how-ai-working-out-workplace': '$', 'https://aitoolsdirectory.com/trends': '/blog/', 'https://opentools.ai/': '/news/', 'https://www.axios.com/technology/automation-and-ai': '/20[0-9]{2}/', 'https://gaiinsights.substack.com/': '/p/', 'https://aiinstitute.hbs.edu/': '/(article|insights?|research|blog|post|20[0-9]{2})/', 'https://mitsloan.mit.edu/ideas-made-to-matter': '/ideas-made-to-matter/', 'https://www.bcg.com/capabilities/artificial-intelligence/insights': '/publications/', 'https://natesnewsletter.substack.com/': '/p/', 'https://www.gsb.stanford.edu/insights/technology-ai': '/insights/', 'https://www.thedeepview.com/': '/(articles|p|news)/', 'https://www.oneusefulthing.org/': '/p/', 'https://thenewstack.io/': '^/[^/]+/?$', 'https://www.xda-developers.com/tag/artificial-intelligence/': '^/(?!tag/|category/|page/|author/|newsletter/)[^/]+/?$', 'https://www.ft.com/artificial-intelligence': '/content/', 'https://blogs.microsoft.com/': '/blog/|/source/|/ai/|/202[0-9]/', 'https://www.wsj.com/tech/ai': '/tech/ai/', 'https://www.bain.com/insights/': '/insights/', 'https://www.cybersecuritydive.com/': '/news/', 'https://claude.com/resources': '/resources/articles/', 'https://www.digitalnative.tech/': '/p/', 'https://josephsmarr.com/': '^/[^/]+/?$', 'https://www.normaltech.ai/': '/p/', 'https://www.producttalk.org/': '^/(?!articles/|category/|tag/|author/|about/)[^/]+/?$', 'https://www.axios.com/technology': '/20[0-9]{2}/', 'https://openai.com/news/': '/index/', 'https://www.apollo.com/institutional/insights-news/insights/daily-spark': '/daily-spark/', 'https://overdeck.org/blog/': '^/blog/[^/]+/?$', 'https://datasociety.net/': '/(library|research|blog)/', 'https://microsoft.ai/blog/': '/blog/', 'https://mitsloan.mit.edu/ideas-made-to-matter/topics/artificial-intelligence': '/ideas-made-to-matter/(?!topics/)', 'https://www.charterworks.com/': '/[^/]{18,}', 'https://hbr.org/': '/20[0-9]{2}/[0-9]{2}/', 'https://www.microsoft.com/en-us/research/blog/': '/research/blog/', 'https://www.nytimes.com/': '/20[0-9]{2}/', 'https://www.danhock.co/': '/p/|^/[^/]+/?$'}
SOURCE_PATTERNS.update({"https://hai.stanford.edu/news":"^/news/[^/]+/?$|^/ai-index/[^/]+/?$","https://www.nngroup.com/articles/ai-work-study-guide/":"^/articles/[^/]+/?$","https://www.technologyreview.com/topic/artificial-intelligence/":"^/20[0-9]{2}/[0-9]{2}/[0-9]{2}/"})
SOURCE_PATTERNS.update({"https://www.ridgedata.ai/blog":"^/blog/[^/]+/?$","https://hex.tech/blog/":"^/blog/[^/]+/?$","https://www.datawrapper.de/blog":"^/blog/[^/]+/?$","https://www.tableau.com/blog":"^/blog/[^/]+/?$","https://flourish.studio/blog/":"^/blog/[^/]+/?$","https://www.storytellingwithdata.com/blog":"^/blog/[^/]+/?$"})
ARCHIVE_HOSTS = {"gaiinsights.substack.com","natesnewsletter.substack.com","www.oneusefulthing.org","www.digitalnative.tech","www.normaltech.ai","www.danhock.co"}
BROAD_NAMES = {"The New Stack","Official Microsoft Blog","Bain & Company","Cybersecurity Dive","Joseph Smarr","Product Talk","Apollo (The Daily Spark)","Overdeck Family Foundation","Data & Society","Charter","Harvard Business Review","The New York Times"}
AI_TOPIC = re.compile(r'\b(ai|artificial intelligence|machine learning|llms?|agents?|automation|claude|chatgpt|copilot|data visualization|language models?)\b',re.I)
def prompt(t):
    if re.search(r'\b(ai|artificial intelligence|hyperscalers?|data[ -]?cent(?:er|re)s?)\b',t,re.I) and re.search(r'\b(capex|capital spend(?:ing)?|capital expenditures?|invest(?:ments?|ing|ors?)|fund(?:ing|s)?|financ(?:e|ing)|build[ -]?outs?|market concentration|concentration problem|private credit|issuance|infrastructure)\b',t,re.I):
        return ['Investment & Infrastructure','Compare two measures of AI investment and explain which parts of the buildout each one misses.']
    for pat,l,p in [
        ('agent|bot|automat','Agents','Sketch an agent workflow for this case. Which decision needs human approval and what should be logged?'),
        ('bias|risk|privacy|labor|work|job|safety','Ethics','Who might be missing from the data? Show how that omission could change the policy conclusion.'),
        ('data|tool|model|api|code','Pipeline','Identify a source table and its unique key. Write a Python test that catches duplicate records before charting.')]:
        if re.search(pat,t,re.I):return [l,p]
    return ['Design','Choose one claim to visualize. What comparison would make it possible to challenge the claim?']
async def collect(browser,i):
    name,_,_,url=data['sources'][i]
    pattern=SOURCE_PATTERNS[url]
    page=await browser.new_page()
    async def visit(u):
        res=await page.goto(u,timeout=24000,wait_until='domcontentloaded')
        if not res or res.status>=400:raise ValueError('HTTP '+str(res.status if res else 0))
        await page.wait_for_timeout(1400)
    try:
        if urlsplit(url).hostname in ARCHIVE_HOSTS:url=urljoin(url,'/archive')
        await visit(url)
        if i==0:links=[[url,await page.title()]]
        else:links=await page.eval_on_selector_all('main a[href],article a[href],body a[href]',"""aa=>aa.map(a=>[a.href,(a.querySelector('h2,h3,h4')?.innerText||a.innerText||a.title||'').trim()])""")
        candidates={}
        for u,t in links:
            if not u.startswith(('https://','http://')) or urlsplit(u).hostname!=urlsplit(page.url).hostname:continue
            if not re.search(pattern,urlsplit(u).path) or (i and key(u)==key(url)):continue
            if len(t)<10 or key(u) in candidates:continue
            candidates[key(u)]=(u.split('#')[0],t)
        count=errors=0
        for k,(u,t) in list(candidates.items())[:15]:
            if k in items:count+=1;continue
            try:
                if i:await visit(u)
                title,date=await page.evaluate("""()=>[document.querySelector('h1')?.innerText||document.querySelector('meta[property="og:title"]')?.content||document.title, document.querySelector('meta[property="article:published_time"],meta[name="date"]')?.content||document.documentElement.innerHTML.match(/"datePublished"\\s*:\\s*"([^"]+)/)?.[1]||document.querySelector('time')?.dateTime||'']""")
                if not title or re.search('just a moment|access denied|captcha|page not found|verify you',title,re.I):errors+=1;continue
                if name in BROAD_NAMES and not AI_TOPIC.search(title):continue
                m=re.search(r'20\d\d[-/]\d\d[-/]\d\d',date or u)
                d=m[0].replace('/','-') if m else ''
                if d:dt.date.fromisoformat(d)
                elif i>=11:continue
                items[k]=[i,d,u,title.strip()[:240],*prompt(title)]
                count+=1
            except Exception:errors+=1
        return f'{count} matched, {errors} failed' if count or errors else 'No matching links'
    except Exception as e:return str(e) if isinstance(e,ValueError) else 'Could not load'
    finally:await page.close()
async def run():
    async with async_playwright() as pw:
        browser=await pw.chromium.launch()
        sem=asyncio.Semaphore(3)
        async def check(i):
            if data['sources'][i][3] in data.get('inactiveSources', []):return 'Archived'
            async with sem:
                result=await collect(browser,i)
                print(data['sources'][i][0],result,flush=True)
                return result
        data['checks']=await asyncio.gather(*(check(i) for i in range(len(data['sources']))))
        await browser.close()
    data['rows']=sorted(items.values(),key=lambda x:x[1],reverse=True)
    data['stamp']='Last check · '+dt.datetime.now().astimezone().strftime('%b %d, %Y %H:%M %Z')+' · See directory for results. Undated links appear last.'
    temp=file.with_suffix('.tmp')
    temp.write_text(head+'<script id=data type=application/json>'+json.dumps(data).replace('<',r'\u003c')+'</script>'+tail,encoding='utf8')
    temp.replace(file)
if __name__=='__main__':
    while True:
        asyncio.run(run())
        if '--watch' not in sys.argv:break
        import time
        time.sleep(21600)
