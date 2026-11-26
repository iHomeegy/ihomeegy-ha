# iHomeegy for Home Assistant

Control your iHomeegy units from Home Assistant, **locally**: no cloud, no internet needed (only the 6-digit link
code is checked once with the iHomeegy cloud when you add the units).

Home Assistant joins your units with a key of its own, as a **service** of the home: it does not take the place of a
person in your plan (unit firmware 0.18.6 or newer) and it does not show in the app's Members page, only in
**Connected services**. It sees the cards of the app's one list of "Devices for the services" (the same as Google Home,
Alexa and SmartThings). Every message is encrypted end to end (the same Noise protocol the iHomeegy app uses), and the
unit itself checks every command against the cards it was given.

## What you get

| Card in the app | In Home Assistant |
|---|---|
| ON/OFF lines, Energy Meter relay | Switch |
| Dimmers, DC LED dimmer, RGB strip | Light |
| Shutter | Cover (open / close / stop / position) |
| Fan | Fan (speeds) |
| Water / gas valve | Valve |
| Door lock | Lock |
| Gate pulse | Button |
| Thermostat | Climate |
| Siren | Siren |
| Inputs, RF hub sensors | Binary sensor (door, window, motion, smoke, gas, water leak, ...) |
| Temperature / humidity, Energy Meter readings | Sensor |
| Universal IR: TV remotes | Media player (power, volume, mute, channel up / down, channel number, inputs) |
| Universal IR: air conditioner remotes | Climate (off, modes, temperature, fan, swing) |

Universal IR remotes are made in the iHomeegy app; a remote added, changed or deleted there shows up in Home
Assistant within 5 minutes. A TV or an A/C never answers an infrared remote, so Home Assistant shows the last
setting sent (from Home Assistant, the app or a scene). Other remote kinds (fan, receiver, ...) are not shown yet.

Changes made in the iHomeegy app, by automations in the unit or by the wall switch show up in Home Assistant at once
(local push).

## Install (HACS)

1. HACS → ⋮ → **Custom repositories** → add `https://github.com/iHomeegy/ihomeegy-ha`, type **Integration**.
2. Find **iHomeegy** in HACS, **Download**, then restart Home Assistant.

## Add your units

1. In the iHomeegy app (the home's owner): **Me → Connected services → Home Assistant → Show the code**.
2. In Home Assistant: **Settings → Devices & services → Add integration → iHomeegy**, type the 6-digit code.

The code works once, for 10 minutes. Home Assistant must be on the same network as the units (and reach the internet
once, to check the code). To take its access away: **Connected services → Home Assistant → Remove**.

No internet where Home Assistant runs? On the same screen of the app tap **Copy the long code instead** and paste it in
the same field.

Linked Home Assistant before 0.2.0 (an invite from Members)? It keeps working. To move it: link it again with a code as
above (the units already in Home Assistant take the new code and keep their devices, names and areas), then remove the
old "Home Assistant" from the app's Members page.

---

<div dir="rtl">

# iHomeegy لـ Home Assistant (بالعربية)

تحكَّم في وحدات iHomeegy من Home Assistant **محليًّا**: دون سحابة ودون حاجة إلى الإنترنت (يُتحقق من رمز الربط
المكوّن من 6 أرقام مع سحابة iHomeegy مرة واحدة فقط عند إضافة الوحدات).

ينضم Home Assistant إلى وحداتك بمفتاح خاص به كخدمة للمنزل، ويرى الكروت المفعّلة في قائمة «الأجهزة المتاحة للخدمات»
في التطبيق. كل رسالة مشفَّرة من الطرف إلى الطرف (بنفس بروتوكول Noise الذي يستخدمه التطبيق)، والوحدة نفسها تتحقق
من كل أمر وفقًا للكروت الممنوحة له.

## ما الذي يظهر في Home Assistant

| الكارت في التطبيق | في Home Assistant |
|---|---|
| خطوط التشغيل والإيقاف، ومرحِّل عداد الطاقة | مفتاح (Switch) |
| الديمر، وديمر إضاءة LED المستمرة، وشريط RGB | إضاءة (Light) |
| الشيش (الستائر) | ستارة (Cover): فتح، إغلاق، إيقاف، نسبة الفتح |
| المروحة | مروحة (Fan) بسرعاتها |
| محبس المياه أو الغاز | محبس (Valve) |
| قفل الباب | قفل (Lock) |
| نبضة البوابة | زر (Button) |
| الثرموستات | تكييف (Climate) |
| السارينة | سارينة (Siren) |
| المداخل، وحساسات موزِّع RF | حساس ثنائي (Binary sensor): باب، نافذة، حركة، دخان، غاز، تسرب مياه، ... |
| الحرارة والرطوبة، وقراءات عداد الطاقة | حساس (Sensor) |
| الريموت الشامل (Universal IR): ريموتات الشاشات | مشغِّل وسائط (Media player): تشغيل وإيقاف، الصوت، كتم الصوت، القناة التالية والسابقة، رقم القناة، مصادر الدخل |
| الريموت الشامل (Universal IR): ريموتات التكييف | تكييف (Climate): إيقاف، الأوضاع، درجة الحرارة، سرعة المروحة، التأرجح |

تُنشأ ريموتات الريموت الشامل من تطبيق iHomeegy، وأي ريموت يُضاف أو يُعدَّل أو يُحذف هناك يظهر أثره في Home Assistant
خلال 5 دقائق. لا تَرُدّ الشاشة أو التكييف على ريموت الأشعة تحت الحمراء، لذلك يعرض Home Assistant آخر إعداد أُرسل (من
Home Assistant أو من التطبيق أو من مشهد). تبدأ الشاشة الجديدة بحالة «مطفأة» إلى أن تُشغَّل. أنواع الريموتات الأخرى
(المروحة، الريسيفر، ...) لا تظهر حاليًّا.

أي تغيير يحدث من تطبيق iHomeegy أو من الأتمتة داخل الوحدة أو من مفتاح الحائط يظهر في Home Assistant فورًا.

## التثبيت (عبر HACS)

1. افتح HACS، ثم اضغط على النقاط الثلاث ⋮ في الأعلى، ثم **Custom repositories** (المستودعات المخصصة).
2. في خانة Repository الصق الرابط `https://github.com/iHomeegy/ihomeegy-ha`، واختر النوع **Integration**، ثم اضغط **Add**.
3. ابحث في HACS عن **iHomeegy**، وافتحه، واضغط **Download** (تنزيل).
4. أعد تشغيل Home Assistant: **Settings** (الإعدادات) ← **System** (النظام) ← زر إعادة التشغيل في الأعلى ←
   **Restart Home Assistant**.

## إضافة وحداتك

1. في تطبيق iHomeegy (بحساب مالك المنزل): **أنا** ← **الخدمات المرتبطة** ← **Home Assistant** ← **اعرض الرمز**.
2. في Home Assistant: **Settings** (الإعدادات) ← **Devices & services** (الأجهزة والخدمات) ← **Add integration**
   (إضافة تكامل) ← ابحث عن **iHomeegy** واختره، ثم اكتب الرمز المكوّن من 6 أرقام واضغط **Submit** (إرسال).

الرمز يعمل مرة واحدة لمدة 10 دقائق. يجب أن يكون Home Assistant على نفس الشبكة المحلية للوحدات (وأن يصل إلى الإنترنت
مرة واحدة للتحقق من الرمز). ينضم Home Assistant كخدمة للمنزل بمفتاح خاص به: لا يأخذ مكان أحد أفراد المنزل في باقتك
(برنامج الوحدة 0.18.6 أو أحدث)، ولا يظهر في صفحة أفراد المنزل بل في **الخدمات المرتبطة**، ويرى نفس قائمة «الأجهزة
المتاحة للخدمات» التي يراها Google Home وAlexa وSmartThings. لإلغاء وصوله: **الخدمات المرتبطة** ← **Home Assistant** ← **إزالة**.

لا يوجد إنترنت عند Home Assistant؟ من نفس الشاشة في التطبيق اضغط **انسخ الكود الطويل بدلًا منه** والصقه في نفس الخانة.

هل ربطت Home Assistant قبل الإصدار 0.2.0 (بدعوة من أفراد المنزل)؟ سيستمر في العمل. لنقله: اربطه من جديد بالرمز كما بالأعلى
(الوحدات الموجودة بالفعل في Home Assistant تأخذ الرمز الجديد وتحتفظ بأجهزتها وأسمائها وغرفها)، ثم احذف «Home Assistant»
القديم من صفحة أفراد المنزل.

</div>
