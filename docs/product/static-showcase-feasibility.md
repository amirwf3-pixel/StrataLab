# ارزیابی امکان‌سنجی showcase ایستای عمومی برای StrataLab

**وضعیت:** ارزیابی فقط‌خواندنی؛ پیشنهاد محصول/معماری، نه مجوز انتشار یا تغییر دروازهٔ انتشار  
**مبنای مخزن:** `origin/main` در `3141e53fc7715db329c73545d9e290f6d2cad562` (19 دسامبر 2026)  
**دامنه:** انتشار عمومیِ رایگانِ محتوای معرفی و مستندات، بدون میزبانی یا اجرای Flask backend  
**نتیجهٔ انتشار فعلی:** این ارزیابی هیچ سایت یا تنظیم GitHub Pages را فعال نمی‌کند و NO-GO جاری را تغییر نمی‌دهد.

## 1. Verdict اجرایی

**GO مشروط برای طراحی یک showcase محتواییِ صرفاً ایستا؛ NO-GO برای ارائهٔ محاسبه، فرم محاسبه یا خروجی مهندسی تعاملی در آن.**

راه کم‌ریسک، انتشار مجموعه‌ای کوچک از صفحات معرفی/مستندات با HTML/CSS/تصاویر ایستا (و در صورت نیاز JavaScript صرفاً برای ناوبری و تعاملات غیرمحاسباتی) است. GitHub Pages از نظر فنی میزبان مناسبی برای چنین محتوایی است و در مخزن عمومی با GitHub Free قابل استفاده است؛ بااین‌حال، تنظیمات مالک مخزن، روش build/publish، سیاست‌ها و مجوز نهایی استفاده در این مخزن بررسی نشده‌اند. بنابراین این نتیجه، بررسی فنی و توصیه است، نه تأیید پلتفرم، حساب یا انتشار.

Showcase نباید فرم‌های فعلی را ظاهراً عملیاتی نگه دارد، محاسبه‌ای را در JavaScript بازنویسی کند، دادهٔ نمونه را به‌عنوان محاسبهٔ کاربر جا بزند یا صفحه‌ای شبیه اپلیکیشن محاسباتی بسازد که کاربر را به تصور وجود backend یا محاسبهٔ واقعی بیندازد. **Flask/Jinja فعلی مرجع پیاده‌سازی و مرجع رفتاری می‌ماند.** هرگونه محاسبهٔ مهندسی دوم در JavaScript برای این دامنه صریحاً NO-GO است.

این توصیهٔ محدود، **NO-GO و D-3 را تغییر نمی‌دهد یا بسته‌شده اعلام نمی‌کند**، تأیید انتشار عمومی نیست، و به‌معنای Production readiness نیست. وضعیت انتشار پیشین، PR #12 و tag/Release `v0.1.0` خارج از دامنهٔ این ارزیابی هستند و نباید تغییر کنند.

## 2. روش و مرزبندی شواهد

- **[واقعیت مخزن]** یعنی در فایل‌های `origin/main` با SHA بالا قابل مشاهده است؛ لزوماً به معنی اجرای مجدد تست، مشاهدهٔ سایت منتشرشده یا تأیید مستقل نیست.
- **[واقعیت بیرونی]** یعنی صفحهٔ مستندات رسمیِ پیوندشده چنین می‌گوید؛ سیاست و محدودیت‌ها ممکن است تغییر کنند و پیش از هر انتشار باید دوباره بررسی شوند.
- **[فرض/پیشنهاد]** یعنی گزینهٔ پیشنهادی یا موضوعی که هنوز در این مخزن یا محیط مقصد اعتبارسنجی نشده است.

این گزارش کد اجرایی، template، workflow، تنظیم استقرار، تنظیم Pages یا رفتار محصول را تغییر نمی‌دهد. مبنا فقط `origin/main` است، نه snapshot شاخهٔ کاری.

## 3. موجودی قابل‌بازاستفاده و وابستگی‌ها

### آنچه اکنون می‌تواند محتوای showcase باشد

- **[واقعیت مخزن]** README شرح محصول، سه شناسهٔ رویه و وضعیت کلی را دارد. این محتوا نقطهٔ شروع مناسبی برای معرفی است، اما خودش یک سطح عمومی است و status، ادعاها، تاریخ‌ها و پیوندها باید درست در همان commit بازبینی شوند.
- **[واقعیت مخزن]** قراردادهای canonical در `src/stratalab/procedures/__init__.py` ثبت‌اند و قرارداد هر رویه مبنا، واحدها، فرض‌ها، محدودیت‌ها، مراجع و وضعیت verification و clause review را تعریف می‌کند. محتوای بازنویسی‌شده باید از رجیستری جاری استخراج/بازبینی شود، نه از کپی دستیِ بی‌تاریخ.
- **[واقعیت مخزن]** مستندات محاسبات، verification، استانداردها و ADRها در `docs/verification/`, `docs/specifications/`, `docs/standards/` و `docs/adr/` موجودند. می‌توانند پس از گزینش و بازبینی ادعاها به صفحات توضیحی تبدیل شوند یا به‌صورت منبع پیوند بخورند.
- **[واقعیت مخزن]** CSS و JavaScript فعلی در `src/stratalab/web/static/` برای رابط Flask/Jinja تهیه شده‌اند؛ فایل `app.js` فقط ردیف sieve را اضافه/حذف می‌کند و در route خاص راهنمایی نشان می‌دهد. این دارایی، calculator مرورگری نیست و بازاستفاده‌اش برای ساخت فرم ایستا توصیه نمی‌شود.
- **[واقعیت مخزن]** fixtureها و benchmarkهای JSON در `tests/fixtures/` دادهٔ آزمون هستند؛ وجودشان به‌تنهایی مجوز استفاده به‌عنوان نمونهٔ عمومی، دادهٔ واقعی آزمایشگاه یا نتیجهٔ محاسبهٔ زنده نیست.
- **[پیشنهاد]** دارایی‌های کم‌خطر: معرفی کوتاه پروژه و معماری، توضیح تفاوت «محاسبه» و «روش آزمون»، فهرست وضعیت‌های verification با تعریف دقیق، نمودار/تصویر برچسب‌خورده از رابط (فقط در صورت بررسی مجوز و عدم القای امکان محاسبه)، و پیوند به کد/اسناد اصلی. اگر خروجی ایستا نمایش داده شود، باید صریحاً «نمونهٔ مستنداتی/ثابت، نه خروجی محاسبهٔ کاربر» باشد و به نسخه و منبعش ارجاع دهد.

### آنچه به backend یا runtime Python وابسته است

- **[واقعیت مخزن]** routeهای Flask در `src/stratalab/web/app.py` صفحه‌ها را با Jinja رندر می‌کنند. `GET /` و `GET /<slug>` صفحات را می‌دهند؛ `POST /<slug>` فرم را با `forms.build` می‌خواند و `engine.run` را فراخوانی می‌کند. `POST /<slug>/result.json` هم خروجی JSON را فقط پس از پردازش سمت سرور فراهم می‌کند.
- **[واقعیت مخزن]** engine رجیستری procedure را صدا می‌زند، `build_output` را اجرا می‌کند و سند JSON قطعی را از `dump_document` می‌سازد. `src/stratalab/serialization.py` وضعیت، ورودی، نتیجه، مبنای محاسبه، مراجع، verification، trace و diagnostics را می‌سازد؛ خروجی در حالت رد یا غیرقابل‌نمایش withheld می‌شود.
- **[واقعیت مخزن]** قالب‌های جاری شامل فرم‌های واقعی POST، خطاهای validation، نتیجه، trace و مسیر دانلود JSON هستند. این اجزا بدون Flask و engine زنده کار نمی‌کنند. ظاهر فرم یا دکمهٔ «Calculate» در سایت ایستا، حتی اگر هیچ چیزی پشت آن نباشد، می‌تواند گمراه‌کننده باشد.
- **[واقعیت مخزن]** `pyproject.toml` Python `>=3.11` و Pint را برای موتور نیاز دارد؛ Flask در extra اختیاری `web` است. وجود `app.js` راه مستقلی برای اجرای موتور فراهم نمی‌کند.
- **[پیشنهاد]** showcase محتوایی از این وابستگی‌ها استفاده نکند: خروجی build باید صرفاً سند/asset عمومی باشد و مرورگر نباید برای رفتار showcase به Flask، API یا سرور محاسباتی دیگری درخواست بفرستد.

## 4. محدودهٔ پیشنهادی showcase

### مجاز در محدودهٔ محتوایی

1. معرفی StrataLab و هدف آن با wording بازبینی‌شده.
2. معرفی سه رویهٔ ثبت‌شده و توضیح محدود اینکه چه چیزی محاسبه می‌شود و چه چیزی اجرا/بررسی نمی‌شود.
3. توضیح قابل‌ردیابی‌بودن، deterministic output، واحدها، diagnostics و trace به‌عنوان ویژگی‌های ثبت‌شده در کد/قرارداد؛ از ادعای کیفیت، صلاحیت یا نتیجهٔ آزمایشگاهی پرهیز شود.
4. خلاصهٔ وضعیت هر رویه با واژگان دقیق رجیستری؛ به‌ویژه `BENCHMARK_VERIFIED` به معنی بررسی انسانی نیست و `clause_review: not_reviewed` باید روشن بماند.
5. معرفی PSD به‌عنوان حدود پایین/بالا در حضور جرم بازیابی‌نشده، نه یک منحنی منفردِ قطعی؛ state نهایی مهندسی برای هر خروجی این نسخه `withheld` است.
6. پیوند به README، `DISCLAIMER.md`، منبع، مشخصات و verification؛ هیچ متن حقوقی تازه‌ای بدون فرایند بازبینی/تصویب مربوطه به‌عنوان notice کافی عرضه نشود.

### خارج از محدوده / ممنوع برای این showcase

- هر فرم ورودی مهندسیِ قابل‌ارسال، دکمهٔ محاسبه، محاسبه در JS/WASM، یا نمایش نتیجه‌ای که حاصل اجرای همان ورودی توسط موتور جاری نباشد.
- «محاسبهٔ نمایشی» یا نتیجهٔ ساختگی/شبیه‌سازی‌شده، یا fixture آزمون که به‌صورت نتیجهٔ شخصی کاربر/آزمایش واقعی عرضه شود.
- نمایش static JSON نمونه به‌عنوان خروجی جاری، معتبر برای طراحی، نهایی یا دارای تأیید انسانی.
- هر ادعای طبقه‌بندی خاک، نتیجهٔ design check، تأیید انطباق با استاندارد، اعتبارسنجی تجربی، review انسانی یا readiness که شواهد مخزن آن را اثبات نمی‌کند.
- اجرای محاسبات از طریق third-party API، hosted notebook، Pyodide، WebWorker یا راه جایگزین دیگر به‌عنوان دور زدن NO-GO فعلی. این موارد خارج از scope هستند.

## 5. ارزیابی جداگانهٔ Pyodide

Pyodide یک **مسیر پژوهشی مستقل و پرریسک‌تر** برای اجرای Python در WebAssembly مرورگر است؛ این مسیر جزو پیشنهاد پایهٔ showcase نیست و هنوز در این ارزیابی اجرا یا اثبات نشده است.

- **[واقعیت بیرونی]** Pyodide اجرای Python در مرورگر/Node را با WebAssembly فراهم می‌کند؛ بسته‌ها باید در Pyodide موجود باشند یا wheel سازگارِ pure Python/WASM داشته باشند. `micropip` نوع wheelهای قابل نصب را محدود می‌کند و نصب از منبع بیرونی به CORS و مدیریت dependency متکی است. Pyodide توصیه می‌کند کد بزرگ‌تر به‌صورت package عرضه شود؛ محاسبات طولانی روی main thread می‌تواند UI را مسدود کند و WebWorker راهی برای جداکردن کار است. منابع: [Pyodide usage](https://pyodide.org/en/stable/usage/index.html), [loading packages](https://pyodide.org/en/stable/usage/loading-packages.html), [custom Python code](https://pyodide.org/en/stable/usage/loading-custom-python-code.html), [WebWorker](https://pyodide.org/en/stable/usage/webworker.html).
- **[واقعیت مخزن]** موتور StrataLab به Pint وابسته است و Python `>=3.11` را اعلام می‌کند. **[بررسی‌نشده]** این ارزیابی سازگاری نسخهٔ Pint و تمام کد StrataLab با نسخهٔ Pyodide منتخب، wheel availability، imports، خطاها، deterministic serialization یا browser/WASM parity را آزمایش نکرده است؛ جست‌وجوی فهرست بسته‌های رسمی به‌تنهایی Pint compatibility را اثبات نمی‌کند.
- **[واقعیت بیرونی با محدودیت زمانی]** مستندات Pyodide در زمان جست‌وجو (19 دسامبر 2026) حدود 6.4 MB برای بارگیری نخست و 4–5 ثانیه برای initialization را به‌عنوان وضعیت ثبت‌شده در roadmap ذکر می‌کنند؛ این benchmark عمومی/قدیمی‌تر، برآورد StrataLab یا تضمین دستگاه/شبکهٔ کاربر نیست. مستندات توزیع full را بیش از 200 MB می‌خوانند و بهینه‌سازی اندازه را توصیه می‌کنند. منبع: [Pyodide roadmap](https://pyodide.org/en/stable/project/roadmap.html), [download/deploy](https://pyodide.org/en/stable/usage/downloading-and-deploying.html).
- **[ریسک/پیشنهاد]** اگر در آینده بررسی مجزایی مجاز شود، باید package نسخه‌بندی‌شده و قفل‌شده، parity آزمون با موتور/CLI روی تمام fixtureها و rejectionها، serialization byte-equivalence، trace و diagnostics parity، بررسی determinism و failure-safe behavior، اندازه/زمان آغاز سرد روی موبایل، مرورگرهای پشتیبانی‌شده، WebWorker و تست‌های browser/WASM را پوشش دهد. در شکست initialization یا dependency نباید fallback به محاسبهٔ JS یا نمایش خروجی ناقص صورت گیرد.
- **نتیجهٔ Pyodide:** از نظر مفهوم ممکن است Python را در مرورگر اجرا کند؛ اما feasibility خاص StrataLab، مزیت هزینه/تجربه، و حفظ تضمین‌های فعلی هنوز اثبات نشده است. تا پایان ارزیابی مستقل، محاسبهٔ Pyodide در showcase **NO-GO** می‌ماند؛ فقط ذکر آن به‌عنوان گزینهٔ بررسی‌نشده مجاز است، نه قابلیت موجود.

## 6. تناسب GitHub Pages و محدودیت‌ها

| موضوع | ارزیابی |
| --- | --- |
| نوع محتوا | **تناسب فنی خوب** برای HTML/CSS/JS ایستا، اسناد و تصاویر. GitHub Pages سرور Python/Flask یا POST handler اجرا نمی‌کند. [مستندات GitHub: What is Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) |
| هزینه/دسترسی plan | GitHub Docs می‌گوید Pages در repository عمومی با GitHub Free موجود است؛ دسترسی plan و مالکیت/تنظیم حساب موردنظر این مخزن بررسی نشده و رایگان‌بودن را باید با شرایط روز مالک تأیید کرد. [Plans](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) |
| شیوهٔ انتشار | مستندات امکان publish از branch/folder یا GitHub Actions را دارند. انتخاب source، workflow و permissions این مخزن عمداً بررسی/تغییر داده نشده است. برای محتوای کاملاً ایستا، پیشنهادِ بعدی باید ساده‌ترین مسیر کم‌اختیار را انتخاب و انتشار را محدود به مسیر/محتوای مصوب کند. [Publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) |
| URL و مسیرها | Project site به‌طور معمول زیر `/<repository>/` قرار می‌گیرد، برخلاف user/organization site در ریشهٔ دامنه. مسیر asset، لینک‌های داخلی، canonical URL و 404 باید با base path آزمایش شوند. [What is Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) |
| حدود سرویس | GitHub Docs حدود 1 GB برای سایت منتشرشده، soft limit برابر 100 GB bandwidth در ماه و 10 build در ساعت را ذکر می‌کند (استثنا برای custom Actions build limit). یک showcase مستنداتی معمولاً کوچک است، اما این گزارش اندازه‌گیری deploy یا ترافیک انجام نداده است. [Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) |
| سیاست استفاده | GitHub Pages برای showcase پروژه/سازمان طراحی شده؛ شرایط می‌گوید برای SaaS تجاری یا تسهیل تراکنش تجاری به‌عنوان free web hosting استفاده نشود. پروژهٔ محتواییِ معرفی‌شده در این گزارش با سرویس نرم‌افزاری hosted یکسان فرض نمی‌شود؛ اگر scope به SaaS/فروش تغییر کرد، باید پیش از استفاده شرایط جاری و تناسب پلتفرم مستقلاً بررسی شود. [Additional product terms](https://docs.github.com/en/github/site-policy/github-additional-product-terms) |
| حریم خصوصی/داده | چون پیشنهاد فاقد فرم و telemetry است، از جمع‌آوری دادهٔ ورودی جلوگیری می‌شود. GitHub می‌گوید هنگام بازدید، IP بازدیدکننده برای امنیت ثبت و نگهداری می‌شود؛ پس «بدون collection محصول» را نباید معادل «بدون ثبت داده در زیرساخت» دانست. سیاست حریم خصوصی/notice لازم، مالک و کفایت حقوقی در این ارزیابی تعیین نشده‌اند. [What is Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) |
| نتیجه | برای showcase محتوایی گزینهٔ فنی مناسب و بالقوه بدون هزینهٔ hosting است؛ برای محاسبهٔ server-side یا client-side در این scope نامناسب است. هیچ Pages configuration یا deployment انجام نشده است. |

## 7. مرزهای صریح NO-GO برای محاسبات مهندسی

1. **هیچ منطق محاسباتی مهندسی جدید یا موازی در JavaScript نوشته نشود.** قرارداد معماری مخزن خود UI را لایهٔ انتقال داده می‌داند، نه محل arithmetic؛ test `tests/web/test_web_layering.py` نیز مرزهای لایه را تثبیت می‌کند.
2. Flask/Jinja و engine جاری مرجع رفتارند. showcase بدون backend فقط محتوای غیرمحاسباتی منتشر می‌کند؛ routeها یا نتایج backend را شبیه‌سازی نمی‌کند.
3. هیچ دادهٔ نمونه/fixture با ورودی کاربر پیوند نمی‌خورد. اگر تصویر یا سند نمونه وجود داشت، provenance، نسخه و برچسب «ثابت/نمونه» باید کنار آن باشد و نباید نتیجهٔ آزمایش واقعی تلقی شود.
4. validation، diagnostics، rejection، withholding، trace، deterministic serialization، uncertainty/bounds و distinction محاسباتی از engineering finality نباید حذف، ساده‌سازی یا با متن بازاریابی تضعیف شوند.
5. برای PSD، هیچ حد پایین/بالا به یک منحنی اندازه‌گیری‌شدهٔ منفرد تبدیل نشود؛ mass-recovery policy پروژه را به معیار استاندارد یا مجوز finality تعبیر نکنید؛ `engineering_finality.state: withheld` برای همهٔ نتایج این نسخه باید حفظ شود.
6. برای رویه‌های دیگر، `BENCHMARK_VERIFIED` را به «human verified» تبدیل نکنید؛ عدم بررسی clauseها و محدودیت procedural هر رویه را روشن نگه دارید.
7. هیچ statementای دربارهٔ safety، design suitability، طبقه‌بندی، conformance، تأیید انسانی، دادهٔ تجربی یا Production readiness از این ارزیابی نتیجه‌گیری نمی‌شود.
8. هر تغییر آینده‌ای که محاسبه یا service را عرضه کند، نیازمند ارزیابی مهندسی، بررسی و gateهای جداگانه است؛ این گزارش مجوز آن نیست.

## 8. طرح حداقلی اجرا (پیشنهاد برای مرحله‌ای جداگانه)

این طرح صرفاً پیشنهاد است و در این درخواست اجرا نمی‌شود.

1. **تعیین سطح انتشار:** محتوای عمومی محدود به معرفی و اسناد غیرتعاملی باشد؛ مالک محتوا/بازبین و فرایند به‌روزرسانی مشخص شوند. D-3 و سایر gateها طبق اختیار خودشان باقی بمانند.
2. **انتخاب منبع حقیقت:** برای هر claim، فایل canonical و commit/نسخه را مشخص کنید؛ محتوای README/registry/docs را خط‌به‌خط با claims register و disclaimer تطبیق دهید. ادعاهای ممنوع یا unresolved را حذف کنید، نه اینکه با copywriting بپوشانید.
3. **ساخت مستقل از اپلیکیشن:** خروجی public static site از متن‌های مصوب و assets انتخاب‌شده ساخته شود. از Flask templates و `app.js` به‌عنوان calculator/site generator استفاده نشود. هیچ dependency اجراییِ محاسباتی در browser bundle قرار نگیرد.
4. **مسیر و build:** base path پروژه، relative links، asset path، 404 و escaping را در build محلی تست کنید. انتشار Pages و credentials/permissions فقط پس از مجوز جداگانه و بررسی تنظیمات انجام شود؛ workflow/deploy تغییر این درخواست نیست.
5. **امنیت و حقوق:** ممیزی secrets و فایل‌هایی که قرار است منتشر شوند؛ بررسی مجوز تصاویر و متن‌ها؛ بازبینی disclaimer، privacy notice و metadata توسط مسئول مناسب؛ ارزیابی GitHub Pages terms جاری.
6. **کنترل کیفیت:** بررسی دسترس‌پذیری، responsive/mobile، لینک‌های شکسته، زبان و تاریخ، بررسی لینک به منبع، و آزمون با base path؛ ثبت نسخهٔ محتوا/commit. اسکرین‌شات‌ها باید status و حالت واقعی را نشان دهند و با رابط جاری اشتباه نشوند.
7. **انتشار محدود:** فقط پس از تصمیم مجاز، publish را از محدودهٔ static مصوب انجام دهید؛ rollback/unpublish، مالک نگهداری و نحوهٔ گزارش محتوای قدیمی را پیشاپیش تعریف کنید. هیچ محاسبه‌ای به showcase اضافه نشود.

## 9. معیارهای پذیرش پیشنهادی

- [ ] فایل‌های منتشرشونده از allowlist بازبینی‌شده باشند؛ scan مخفی‌ماندن secret، fixture حساس یا artifact ناخواسته را بررسی کند.
- [ ] تمام claims قابل‌ردیابی به `origin/main`/نسخهٔ مبنا باشند و وضعیت واقعیت/فرض/پیشنهاد از هم جدا بماند.
- [ ] هیچ فرم مهندسی، submit/calculate، endpoint API، download result یا کد محاسبه‌ای در خروجی static نباشد؛ هیچ درخواست مرورگر به localhost یا backend انجام نشود.
- [ ] هیچ خروجی ساختگی/محاسبه‌شده در runtime نمایش داده نشود؛ هر تصویر یا نمونهٔ ثابت provenance و برچسب غیرقابل‌ابهام داشته باشد.
- [ ] wording رویه‌ها محدودیت procedural، وضعیت `BENCHMARK_VERIFIED`, `clause_review: not_reviewed`, و در PSD withheld finality را درست حفظ کند.
- [ ] لینک‌های داخلی/assetها و مسیر project site `/<repo>/` در build/preview تست شوند؛ برای مسیرهای ناموجود fallback/404 مناسب باشد.
- [ ] accessibility و mobile checks انجام و یافته‌ها ثبت شوند؛ هیچ ادعای دسترس‌پذیری یا conformity فراتر از شواهد بیان نشود.
- [ ] شرایط جاری GitHub Pages و مالکیت/plan تأیید شود؛ هیچ محدودیت legal/privacy به‌عنوان resolved فرض نشود.
- [ ] تصمیم انتشار مجزا و مجاز ثبت شده باشد. گذر از این checklist به‌خودی‌خود NO-GO، D-3 یا سایر gateها را نمی‌بندد و جایگزین مجوز مالک نیست.

## 10. ریسک‌ها و کاهش

| ریسک | پیامد | کاهش پیشنهادی |
| --- | --- | --- |
| ادعای کهنه یا بازنویسی‌شدهٔ نادقیق | برداشت غلط از verification، استاندارد یا قابلیت | تولید/بازبینی از رجیستری و اسناد نسخه‌بندی‌شده؛ لینک منبع و تاریخ بررسی |
| ظاهر calculator بدون اجرای واقعی | اعتماد نادرست یا استفاده از اعداد غیرواقعی | حذف فرم و نتایج تعاملی؛ برچسب آشکار برای هر تصویر ثابت |
| انتشار اشتباهی template یا secret | افشای داده/سطح نامناسب | allowlist خروجی و scan پیش از هر انتشار؛ publish artifact محدود |
| base-path/لینک خراب | صفحات یا منابع غیرقابل‌دسترسی | آزمون زیرمسیر `/<repo>/`, لینک نسبی و 404 |
| صورتحساب/تغییر شرایط | هزینه یا توقف سرویس | هیچ account/setting/deploy در این گزارش؛ plan، quota و terms قبل از مجوز دوباره بررسی شوند |
| مسائل حریم خصوصی/قانونی | اطلاع‌رسانی ناکافی یا استفادهٔ نامناسب | عدم جمع‌آوری دادهٔ محصولی؛ بازبینی notice و ثبت‌های زیرساختی توسط مسئول ذی‌صلاح |
| Pyodide ناسازگار یا سنگین | خطا، تفاوت خروجی، کندی موبایل یا انحراف از مرجع | مستقل نگه‌داشتن؛ عدم عرضه تا parity، compatibility، performance و browser testing کامل و gate جداگانه |
| showcase به‌عنوان launch approval تلقی شود | عبور نادرست از دروازه‌های انتشار | در صفحه و release notes محدودهٔ مستنداتی را روشن کنید؛ نتیجه را صریحاً جدا از Production readiness نگه دارید |

## 11. جمع‌بندی واقعیت‌ها، فرض‌ها و پیشنهادها

**واقعیت‌های تأییدشده از مخزن:** سه procedure در registry ثبت‌اند؛ Flask/Jinja POST را به `forms.build` و `engine.run` متصل می‌کند؛ engine/serializer خروجی canonical و deterministic می‌سازند؛ `app.js` محاسبه نمی‌کند؛ قراردادها محدودیت‌ها، verification و review status را دارند؛ templateهای جاری فرم و خروجی backend را نشان می‌دهند.

**فرض‌ها/موارد بررسی‌نشده:** حساب/plan و Pages setting این مخزن، مالکیت و اختیار انتشار، route/base path نهایی، deploy/build workflow، ظاهر نهایی، license تک‌تک assets، متن حقوقی/privacy، ترافیک، هزینهٔ واقعی، و اجرای StrataLab در Pyodide. این گزارش هیچ‌کدام را اثبات یا فعال نمی‌کند.

**پیشنهاد:** اگر و فقط اگر تصمیم انتشار جداگانه گرفته شد، یک showcase کوچکِ محتوایی و ایستا را با allowlist و review ادعاها منتشر کنید؛ محاسبه را به اجرای Flask/Jinja جاری واگذار کنید و هرگونه تجربهٔ محاسبه در browser را از scope این showcase بیرون نگه دارید.

## پیوندهای بیرونی

- GitHub Pages: [What is GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages), [publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site), [limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits), [additional product terms](https://docs.github.com/en/github/site-policy/github-additional-product-terms).
- Pyodide: [usage](https://pyodide.org/en/stable/usage/index.html), [loading packages](https://pyodide.org/en/stable/usage/loading-packages.html), [custom code](https://pyodide.org/en/stable/usage/loading-custom-python-code.html), [WebWorker](https://pyodide.org/en/stable/usage/webworker.html), [roadmap](https://pyodide.org/en/stable/project/roadmap.html), [deployment](https://pyodide.org/en/stable/usage/downloading-and-deploying.html).
