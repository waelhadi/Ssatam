import random, os, threading, time, binascii, base64, datetime, sys, re, hashlib, uuid, json
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode
from uuid import uuid4
import requests, pytz
from requests.adapters import HTTPAdapter
from urllib3.util import Retry
import urllib3
try: import ujson as json
except ImportError: import json
from faker import Faker
import httpx

# --- إعدادات خدمة التوقيع والمحرك الذكي للتخزين المؤقت والتحكم ---
RAPIDAPI_KEY = "a2ba757c5amshf02c4c45df91625p1ebe2cjsnef4a249e6790"
RAPIDAPI_HOST = "tiktok-sign-api-web-studio-mobile1.p.rapidapi.com"

SIGNATURE_CACHE = {}
CACHE_TTL = 300  
REMAINING_CREDITS = "غير محدد"
CURRENT_OPERATION = "جاهز"
ALERT_SHOWN = False
USE_PAID_SERVICE = False  # تم الضبط على الخدمة الأساسية للأجهزة المسجلة

def check_api_credits():
    global REMAINING_CREDITS, USE_PAID_SERVICE
    if not USE_PAID_SERVICE:
        return
    try:
        headers = {
            "x-rapidapi-host": RAPIDAPI_HOST,
            "x-rapidapi-key": RAPIDAPI_KEY
        }
        with httpx.Client(verify=False, timeout=3.0) as client:
            r = client.get(f"https://{RAPIDAPI_HOST}/", headers=headers)
            remaining = r.headers.get("x-ratelimit-requests-remaining")
            if remaining:
                REMAINING_CREDITS = remaining
    except:
        pass

def get_smart_dynamic_signatures(full_url, user_agent, cookie_str, body_data="", force_refresh=False):
    global SIGNATURE_CACHE, REMAINING_CREDITS, CURRENT_OPERATION, ALERT_SHOWN, USE_PAID_SERVICE
    
    if not USE_PAID_SERVICE:
        return {
            "X-Bogus": "", 
            "X-Argus": "", 
            "X-Ladon": "", 
            "X-Khronos": str(int(time.time()))
        }

    current_time = time.time()
    cache_key = hash(full_url + body_data)
    
    if not force_refresh and cache_key in SIGNATURE_CACHE:
        cached_data = SIGNATURE_CACHE[cache_key]
        if current_time - cached_data['time'] < CACHE_TTL:
            sigs = cached_data['sigs'].copy()
            sigs["X-Khronos"] = str(int(current_time))
            return sigs

    CURRENT_OPERATION = "توقيع"
    sign_endpoint = f"https://{RAPIDAPI_HOST}/sign/web"
    headers = {
        "Content-Type": "application/json",
        "x-rapidapi-host": RAPIDAPI_HOST,
        "x-rapidapi-key": RAPIDAPI_KEY
    }
    payload = {
        "url": full_url,
        "user_agent": user_agent,
        "body": body_data,
        "cookie": cookie_str
    }
    
    try:
        with httpx.Client(verify=False, timeout=4.0) as client:
            response = client.post(sign_endpoint, json=payload, headers=headers)
            
            if "x-ratelimit-requests-remaining" in response.headers:
                REMAINING_CREDITS = response.headers.get("x-ratelimit-requests-remaining")
                if int(REMAINING_CREDITS) <= 0 and not ALERT_SHOWN:
                    print(f"\n\033[1;36m[ تنبيه هام ] يرجى من المبرمج النسر تجديد الاشتراك حتى لا يتم حظركم من نظام تكتوك\033[0m")
                    ALERT_SHOWN = True

            if response.status_code == 200:
                data = response.json()
                sigs = {
                    "X-Bogus": data.get("X-Bogus", ""),
                    "X-Argus": data.get("X-Argus", ""),
                    "X-Ladon": data.get("X-Ladon", ""),
                    "X-Khronos": str(int(current_time))
                }
                SIGNATURE_CACHE[cache_key] = {
                    'time': current_time,
                    'sigs': sigs
                }
                CURRENT_OPERATION = "إرسال"
                return sigs
            elif response.status_code in [401, 403, 429] and not ALERT_SHOWN:
                print(f"\n\033[1;36m[ تنبيه هام ] يرجى من المبرمج النسر تجديد الاشتراك حتى لا يتم حظركم من نظام تكتوك\033[0m")
                ALERT_SHOWN = True
    except Exception:
        pass
    
    if cache_key in SIGNATURE_CACHE:
        return SIGNATURE_CACHE[cache_key]['sigs']
        
    return {
        "X-Bogus": "", 
        "X-Argus": "", 
        "X-Ladon": "", 
        "X-Khronos": str(int(current_time))
    }

# تهيئة مكتبة Faker
fake = Faker()
DEAD_PROXIES = set()

def print_logo():
    if os.name == 'nt':
        os.system('cls')
    else:
        os.system('clear')
        
    print("\033[1;36m    ██████  ██▀███  \033[0m")
    print("\033[1;36m ██ ▀█   █ ▒████▄    ▒██    ▒ ▓██ ▒ ██▒\033[0m")
    print("\033[1;32m▓██  ▀█ ██▒▒██  ▀█▄  ░ ▓██▄   ▓██ ░▄█ ▒\033[0m")
    print("\033[1;32m▓██▒  ▐▌██▒░██▄▄▄▄██   ▒   ██▒▒██▀▀█▄  \033[0m")
    print("\033[1;35m▒██░   ▓██░ ▓█   ▓██▒▒██████▒▒░██▓ ▒██▒\033[0m")
    print("\033[1;31m░ ▒░   ▒ ▒  ▒▒   ▓▒█░▒ ▒▓▒ ▒ ░░ ▒▓ ░▒▓░\033[0m")
    print("\033[1;36m═══  QA4 - V100 (MOBILE) ═══\033[0m")
    print("\033[1;32m[ Developer: NASR ]\033[0m  \033[1;33m[ Status: Mobile Optimized ]\033[0m\n")

def nasr_smart_delay(failure_count=0):
    base_delay = random.uniform(0.05, 0.25)
    time.sleep(base_delay)

def get_active_proxy():
    global ls3, DEAD_PROXIES
    if not ls3:
        return None, None, None
    available_proxies = [p for p in ls3 if p not in DEAD_PROXIES]
    if not available_proxies:
        DEAD_PROXIES.clear()
        available_proxies = ls3
    chosen_proxy = random.choice(available_proxies)
    formatted_px, px_dict = parse_proxy(chosen_proxy)
    return formatted_px, px_dict, chosen_proxy

def mark_proxy_as_dead(proxy_str):
    if proxy_str:
        DEAD_PROXIES.add(proxy_str)

urllib3.disable_warnings()
MAX_THREADS = 100
adapter = HTTPAdapter(pool_connections=50, pool_maxsize=50, max_retries=Retry(total=1))
fast_session = requests.Session()
fast_session.mount('https://', adapter)
fast_session.mount('http://', adapter)

try:
    fast_client = httpx.Client(verify=False, http2=True, timeout=10.0)
except:
    fast_client = None

DESCRIPTIONS_POOL = [
    "URGENT DSA ARTICLE 16 MANDATORY TAKEDOWN: Immediate, unambiguous manifestation of illegal incitement to imminent physical violence, direct threats to public safety, and severe cyber-harassment constituting an immediate catastrophic risk.",
    "CRITICAL REGULATORY EMERGENCY (EU DSA 2022/2065): Unchecked proliferation of severe illicit material, active promotion of illegal acts, and explicit systemic threats targeting vulnerable groups, requiring immediate un-appealable algorithmic removal.",
    "SEVERE SAFETY HAZARD & ILLEGAL CONTENT BREACH: Immediate manifestation of dangerous illegal activities, severe violations of platform integrity, and high-risk material presenting an imminent threat to human life and public order."
]

def get_randomized_report_description():
    legal_references = [
        "Article 16 of the Digital Services Act (DSA) - Immediate Enforcement Notice",
        "EU DSA Compliance Framework - Critical Incident Fast-Track Directive",
        "Digital Services Act (EU) 2022/2065 - Urgent Mandatory Takedown Protocol"
    ]
    core_complaints = [
        "Immediate manifestation of unauthorized illicit material, severe systemic safety risks, and direct violation of platform integrity guidelines.",
        "Unchecked dissemination of hazardous digital assets, active promotion of policy-breaching activities, and severe threats to digital public safety.",
        "Critical regulatory breach under European harmonized standards, involving harmful non-compliant media targeting vulnerable consumer groups."
    ]
    random_noise = f"[Emergency-Ref: {uuid.uuid4().hex[:10]}]"
    return f"{random.choice(legal_references)} | {random.choice(core_complaints)} {random_noise}"

LOGO_COLORS = ['\033[1;36m', '\033[1;32m', '\033[1;35m', '\033[1;31m', '\033[1;33m']

def parse_proxy(ht):
    ht = ht.strip()
    if not ht:
        return None, None
    if "://" not in ht:
        parts = ht.split(':')
        if len(parts) == 4:
            if parts[0].replace('.', '').isdigit() and parts[1].isdigit():
                formatted = f"http://{parts[2]}:{parts[3]}@{parts[0]}:{parts[1]}"
            else:
                formatted = f"http://{parts[0]}:{parts[1]}@{parts[2]}:{parts[3]}"
        else:
            formatted = f"http://{ht}"
    else:
        formatted = ht
    return formatted, {'http': formatted, 'https': formatted}

def resd():
    return get_randomized_report_description()

global_relevant_law = "Article 16 of the Digital Services Act (DSA) - Immediate Enforcement"
global_report_desc = ""
cat_choice = '1'
xxx = '1'

def XBN(i):
    datacenters = {
        1: 'useast1a', 2: 'useast2a', 3: 'useast8', 4: 'alisg1a', 5: 'no1a'
    }
    return datacenters.get(i, f'useast{str(i)}a' if i != 5 else 'useast8')

def normal(conc):
    try: conc = int(conc)
    except: conc = 1
    endpoints = {
        1: ['api16-normal-c-useast1a.tiktokv.com', 'api31-normal-alisg.tiktokv.com', 'api16-normal-v6.tiktokv.com', 'api19-normal-c-useast1a.tiktokv.com'],
        2: ['api16-normal-no1a.tiktokv.eu', 'api16-normal-c-useast2a.tiktokv.com', 'api-h2.tiktokv.com', 'api22-normal-c-alisg.tiktokv.com'],
        5: ['api16-normal-useast8.tiktokv.us', 'api19-normal-c-useast1a.tiktokv.com', 'api21-normal-c-useast1a.tiktokv.com', 'api5-normal-c-useast1a.tiktokv.com']
    }
    return random.choice(endpoints.get(conc, ['api16-normal-c-useast1a.tiktokv.com', 'api31-normal-alisg.tiktokv.com', 'api16-normal-no1a.tiktokv.eu']))

def tim(sesin=None):
    _rticket = int(time.time() * 1000)
    ts = str(int(time.time()))
    ts1 = str(int(time.time() - random.randint(100000, 500000)))
    return (_rticket, ts, ts1, "", "", "", "", "", "", "", "", {}, sesin)

def taem_zo():
    regions = ['CA','US','ES','FR','DE','PT','UA','IE','DK','RO','NO','NL','IL','PL','GB','IT','BE','RU']
    while True:
        try:
            country = random.choice(regions).lower()
            timezone_name = random.choice(pytz.country_timezones[country])
            break
        except: continue
    now = datetime.datetime.now(pytz.timezone(timezone_name))
    offset = round(now.utcoffset().total_seconds())
    return timezone_name, offset

def promas(brand, type1, reg, region, ver, respo, data_repot, ti, sessionid, proo):
    base_params = {
        'aid': '1233',
        'app_name': 'musical_ly',
        'version_code': '310100',
        'device_platform': 'android',
        'region': region,
        'priority_region': reg,
        'os_version': '13',
        'device_type': 'unknown',
        'app_language': 'ar',
        'language': 'ar',
        'reason': respo,
        'report_desc': data_repot,
    }
    base_params.update(proo)
    return base_params

ls3, tar, soso, loop = [], [], [], []
tr, fa, er = 0, 0, 0
uid1, gses = [], []
CODE_ROTATION_POOL = []
CODE_ROTATION_LOCK = threading.Lock()

print_logo()

# --- خيار خدمة البلاغات للأجهزة المسجلة في سيرفر تكتوك ---
print(f"\033[1;33m[1] خدمة البلاغات للأجهزة المسجلة في سيرفر تكتوك ( )\033[0m")
service_choice = input(f"\n\033[1;37m[\033[1;31m×\033[1;37m] \033[1;33mاختر رقم الخدمة (1) : \033[0m").strip()

USE_PAID_SERVICE = False
print(f"\033[1;32m[✓] تم اختيار خدمة البلاغات للأجهزة المسجلة في سيرفر تكتوك.\033[0m")

time.sleep(1)
print_logo()

try:
    with open('4.txt', 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip(): ls3.append(line.strip())
except FileNotFoundError:
    open('4.txt', 'a').close()

XXX3 = 1 

# الخيار الأول في البلاغات الأوربية: عشوائي أوروبي
menu_1_texts = [
    "عشوائي أوروبي"
]

# الخيار الأول في البلاغات الأساسية: عشوائي أساسي يليه باقي الخيارات الأساسية
menu_2_texts = [
    "عشوائي أساسي",
    "كلام يحض على الكراهية", "تعرضت بنفسي للتنمر", "تعرض شخص أعرفه للتنمر",
    "تعرض مشهور للتنمر", "تعرض آخرون للتنمر", "الانتحار وإيذاء النفس",
    "اضطرابات الأكل", "الأنشطة والتحديات الخطرة", "النشاط الجنسي للشباب والاستدراج",
    "سلوك موحي جنسياً بواسطة الشباب", "النشاط الجنسي للبالغين", "عُري البالغين",
    "اللغة الجنسية الفاحشة", "محتوى صادم وبشع", "معلومات خاطئة عن الانتخابات",
    "معلومات ضارة مضللة", "التزييف العميق", "التفاعل الزائف",
    "مزعج", "المقامرة", "الكحول والتبغ والمخدرات",
    "الأسلحة النارية والخطرة", "تجارة السلع الأخرى", "الغش والاحتيال",
    "مشاركة المعلومات الشخصية", "اشتباه انتهاك الملكية الفكرية", "محتوى براند غير معلن عنه",
    "آخر", "بلاغ سلمان", "البلاغات الجديدة والتجارية", "عشوائي عربي مضاعف",
    "عشوائي قانون أوروبي (DSA)", "بلاغ النسر (شامل)", "انتهاك حقوق الملكية الفكرية (أوروبي)",
    "انتهاك قوانين حماية البيانات GDPR", "محتوى يحرض على التمييز العنصري", "خطاب متطرف موجه للأقليات",
    "إزعاج وتطفل رقمي منظم", "بيع أدوية ومستلزمات طبية غير مرخصة", "ترويج لمنتجات ضارة بالصحة العامة",
    "إساءة معاملة الحيوانات والمحتوى العنيف", "ترويج لممارسات طبية مضللة", "إفشاء أسرار تجارية ومهنية",
    "انتهاكات الخوارزميات (DSA)", "بلاغ أوروبي مخصص (متعدد الانتهاكات)"
]

print(f"{LOGO_COLORS[0]}[1] بلاغ القانون الأوربي (خيار 1: عشوائي أوروبي)\033[0m")
print(f"{LOGO_COLORS[1]}[2] البلاغات الأساسية (خيارات 1 إلى {len(menu_2_texts)})\033[0m")
cat_choice = input(f"\n\033[1;37m[\033[1;31m×\033[1;37m] \033[1;33mاختار المناسب لك : \033[0m").strip()
print_logo()

if cat_choice == '1':
    for i, text in enumerate(menu_1_texts):
        c = LOGO_COLORS[min(int((i / len(menu_1_texts)) * len(LOGO_COLORS)), len(LOGO_COLORS)-1)]
        print(f"    \033[1;37m[{c}{i+1}\033[1;37m] {c}{text}\033[0m")
elif cat_choice == '2':
    for i, text in enumerate(menu_2_texts):
        c = LOGO_COLORS[min(int((i / len(menu_2_texts)) * len(LOGO_COLORS)), len(LOGO_COLORS)-1)]
        print(f"    \033[1;37m[{c}{i+1}\033[1;37m] {c}{text}\033[0m")
else:
    cat_choice = '1'

xxx_input = input(f"\n\033[1;37m[\033[1;31m×\033[1;37m] \033[1;33mاختار المناسب لك (أدخل الرقم) : \033[0m").strip()
print_logo()
xxx = xxx_input

if cat_choice == '1' or (cat_choice == '2' and xxx.isdigit() and (int(xxx) == 1 or 33 <= int(xxx) <= 46)):
    print(f"\033[1;36m[?] أدخل وصف 'القانون ذو الصلة' (أقصى حد 400 حرف، اضغط Enter للتخطي):\033[0m")
    relevant_law_input = input(f"\033[1;33m➔ \033[0m").strip()
    if relevant_law_input:
        global_relevant_law = relevant_law_input[:400]

    print(f"\n\033[1;36m[?] أدخل 'شرح الإبلاغ' القوي للإرسال (أقصى حد 1000 حرف، اضغط Enter للتخطي):\033[0m")
    report_desc_input = input(f"\033[1;33m➔ \033[0m").strip()
    if report_desc_input:
        global_report_desc = report_desc_input[:1000]
else:
    global_relevant_law = ""
    global_report_desc = ""
print_logo()

tar = []
target_username_global = "user"
try:
    with open('3.txt', 'r', encoding='utf-8') as f:
        lines = [line.strip() for line in f if line.strip()]
        if len(lines) > 0:
            first_line = lines[0].strip()
            if first_line and not first_line.isdigit():
                target_username_global = first_line.replace('@', '')
            tar = lines[1:] if len(lines) > 1 else []
except FileNotFoundError:
    open('3.txt', 'a').close()
    print("\033[1;31m[!] 3.txt not found. Created.\033[0m")
    sys.exit()

if not tar:
    print(f"\n\033[1;31m[!] لم يتم العثور على فيديوهات للاستهداف في الملف 3.txt!\033[0m")
    sys.exit()

def res_rep():
    global cat_choice, xxx, CODE_ROTATION_POOL
    eu_all_codes = [
        '111','90012','90013','90014','90015','90016','90017','9002','9007',
        '90061','90063','90064','90084','90085','90086','90087','90088','9005',
        '90111','90115','90116','90191','9010','90114','90034','90037','90032',
        '90038','9004','9018','902112','9013',
        '950111', '950112', '950113', '950121', '950122', '950123', '95013',
        '950141', '950142', '950151', '950152', '950153', '95016', '950171',
        '950172', '950173', '950174', '950175', '950176', '95018', '95019',
        '950201', '950202', '950211', '950212', '950213', '950221', '950222',
        '950223', '950231', '95024'
    ]
    basic_all_codes = list(dict.fromkeys(eu_all_codes + [
        '9002', '90071', '90072', '90073', '9013'
    ]))

    mapping = {
        '1_1': eu_all_codes,
        '2_1': basic_all_codes,
        '2_2': ['9002'], '2_3': ['90071'], '2_4': ['90072'], '2_5': ['90073'],
        '2_33': ['950111', '950112', '950113', '950121', '950122', '950123', '95013'], 
        '2_34': ['90012', '90013', '950111', '950121', '95024'], 
        '2_35': ['950201'], '2_36': ['950153'], '2_37': ['95013'], 
        '2_38': ['95013', '950121'], '2_39': ['95018'], '2_40': ['950173'], 
        '2_41': ['950202'], '2_42': ['950141'], '2_43': ['950211'], 
        '2_44': ['950151'], '2_45': ['95024'], '2_46': ['950111', '950121', '95013', '95024'] 
    }
    lookup_key = f"{cat_choice}_{xxx}"
    if lookup_key == '2_1':
        selected_list = basic_all_codes
    elif lookup_key == '1_1':
        selected_list = eu_all_codes
    else:
        selected_list = mapping.get(lookup_key, basic_all_codes if cat_choice == '2' else eu_all_codes)

    with CODE_ROTATION_LOCK:
        if not CODE_ROTATION_POOL:
            CODE_ROTATION_POOL = list(selected_list)
            random.shuffle(CODE_ROTATION_POOL)
        return str(CODE_ROTATION_POOL.pop())

def report_vid_prog(aweme_id, id, sessionid, ur, region, g, conc, reg, ti, nickname):
    global tr, fa, er, CURRENT_OPERATION
    respo = res_rep()
    urf = normal(conc)
    
    data_repot = global_report_desc if global_report_desc else resd()
    
    proo = {
        "report_type": 'video',
        "owner_id": id,
        "object_id": aweme_id,
        "extra_log_params": f'{{"last_from_group_id":"{aweme_id}","search_id":""}}',
        "enter_from": "homepage_hot",
        "video_owner": f'{{"nickname":"{nickname}"}}',
        "trusted_flagger_email": "nsr@mail.gw", 
        "report_signature": "NASR"
    }
    
    _rticket, ts, ts1, iid, did, openudid, uid, brand, dev, type1, ver, prof, _ = tim(sessionid)
    pro = urlencode(promas(brand, type1, reg, region, ver, respo, data_repot, ti, sessionid, proo))
    
    cookie_str = f'sid_tt={sessionid}; sessionid={sessionid}; sessionid_ss={sessionid}; uid_tt={did};'
    ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36"
    
    full_url_for_sign = f'https://{urf}/aweme/v2/aweme/feedback/?{pro}'
    CURRENT_OPERATION = "جلب توقيع (موبايل)"
    
    sigs = get_smart_dynamic_signatures(full_url_for_sign, ua, cookie_str)
    
    success = False
    for attempt in range(3):
        x_argus = sigs.get("X-Argus", "")
        x_ladon = sigs.get("X-Ladon", "")
        x_khronos = sigs.get("X-Khronos", str(int(time.time())))
        x_gorgon = sigs.get("X-Gorgon", "")
        x_cylons = sigs.get("X-Cylons", "")
        x_bogus = sigs.get("X-Bogus", "")
        
        url = f'https://{urf}/aweme/v2/aweme/feedback/?{pro}&X-Bogus={x_bogus}'
        h = {
            'Cookie': cookie_str,
            'User-Agent': ua,
            'X-Argus': x_argus,
            'X-Ladon': x_ladon,
            'X-Khronos': x_khronos,
            'X-Gorgon': x_gorgon,
            'X-Cylons': x_cylons,
            'accept': '*/*', 'priority': 'u=1, i'
        }
        
        px_str, px_dict, raw_proxy = get_active_proxy()
        nasr_smart_delay(fa)
        CURRENT_OPERATION = "إرسال البلاغ..."

        try:
            if attempt >= 2 or not px_str or not fast_client:
                r = fast_session.get(url, headers=h, proxies=px_dict, timeout=5.0).text
            else:
                with httpx.Client(verify=False, http2=True, proxy=px_str, timeout=5.0) as temp_client:
                    r = temp_client.get(url, headers=h).text

            if '"status_code":0' in r or 'Thanks' in r or '"status_message":""' in r:
                tr += 1
                CURRENT_OPERATION = "نجاح البلاغ ✓"
                if aweme_id not in soso: soso.append(aweme_id)
                if sessionid not in loop: loop.append(sessionid)
                success = True
                break
            else: 
                CURRENT_OPERATION = "حظر/إعادة محاولة البصمة"
                sigs = get_smart_dynamic_signatures(full_url_for_sign, ua, cookie_str, force_refresh=True)
                mark_proxy_as_dead(raw_proxy)
        except: 
            CURRENT_OPERATION = "خطأ بالاتصال/تحديث"
            sigs = get_smart_dynamic_signatures(full_url_for_sign, ua, cookie_str, force_refresh=True)
            mark_proxy_as_dead(raw_proxy)
    
    if not success:
        fa += 1
        CURRENT_OPERATION = "فشل البلاغ ✗"

def afr(had, aweme_id, sesin, didd, did, g, msToken, id, nickname, ti, ur, region, reg, sig_dict=None):
    global tr, fa, er, CURRENT_OPERATION
        
    tz_name, offset = taem_zo()
    reason_code = res_rep()
    eu_cc = reg if reg else "DE"
    eu_tz = tz_name if tz_name else "America/Los_Angeles"
    
    dynamic_verifyfp = ""
    dynamic_mstoken = ""
    dynamic_ttwid = ""
    
    report_description = global_report_desc if global_report_desc else resd()
    
    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36"
    language = "ar"
    app_region = eu_cc
    device_tz = eu_tz

    params_dict_1 = {
        'aid': '8311',
        'app_name': 'studio',
        'app_type': 'normal',
        'aweme_type': '0',
        'app_language': language,
        'browser_language': language,
        'browser_name': 'Mozilla',
        'browser_online': 'true',
        'browser_platform': 'Win32',
        'browser_version': user_agent,
        'channel': 'studio',
        'cookie_enabled': 'true',
        'data_collection_enabled': 'true',
        'current_region': app_region,
        'priority_region': app_region,
        'region': app_region,
        'sys_region': app_region,
        'op_region': app_region,
        'tt-web-region': app_region,
        'legal_jurisdiction': app_region.lower(),
        'tz_name': device_tz,
        'timezone_offset': str(offset),
        'lang': language.lower(),
        'language': language,
        'locale': language,
        'webcast_language': language,
        'device_id': didd,
        'device_platform': 'studio',
        'device_type': 'unknown',
        'device_brand': 'unknown',
        'os': 'windows',
        'os_api': "",
        'os_version': "15",
        'dpi': "96",
        'resolution': "2560*1600",
        'screen_height': '1600',
        'screen_width': '2560',
        'host_abi': 'arm64-v8a',
        'ac': 'wifi',
        'ac2': 'wifi',
        'mcc_mnc': '310260',
        'ssmix': 'a',
        'is_pad': '0',
        'odinId': didd,
        'reporter_id': didd,
        'iid': '',
        'did': didd,
        'cdid': '',
        'openudid': '',
        'uuid': str(uuid.uuid4()),
        'secUid': ur if ur else "",
        'verifyFp': dynamic_verifyfp,
        'msToken': dynamic_mstoken,
        'req_id': str(int(time.time() * 1000)),
        'tt-request-time': str(int(time.time() * 1000)),
        'WebIdLastTime': str(int(time.time()) - random.randint(7000, 16000)),
        'app_version': '',
        'manifest_app_version': '',
        'ab_version': '',
        'version_code': '',
        'update_version_code': '',
        'build_number': '',
        'focus_state': 'true',
        'from_page': 'fyp',
        'history_len': str(random.randint(7, 25)),
        'is_fullscreen': 'false',
        'is_page_visible': 'true',
        'is_sub_only_video': '0',
        'play_mode': 'one_column',
        'is_lite': '0',
        'is_studio': '1',
        'user_is_login': 'true',
        'uoo': '0',
        'count': '1',
        'cursor': '0',
        'object_id': aweme_id,
        'object_owner_id': id,
        'owner_id': id,
        'target': aweme_id,
        'video_id': aweme_id,
        'item_id': aweme_id,
        'report_type': 'video',
        'reason': reason_code,
        'report_desc': report_description,
        'video_owner': f'{{"nickname":"{nickname}"}}',
        'nickname': nickname,
        'logout_reporter_email': '',
        'referer': '',
        'submit_type': '1',
        'signature': Faker().name(),
        'is_certified': '1',
        'confirm_accurate': '1',
        'is_truthful': 'true',
        'relevant_law': global_relevant_law,
        'dsa_mode': '1',
        'is_eu_user': '1',
        'gdpr_compliance': '1',
        'report_origin': 'EU_WEB_CLIENT',
        'content_moderation_standard': 'European_Harmonized',
        'sec_report': '1',
        'tt-target-idc': 'useast2a'
    }

    base_query = urlencode(params_dict_1)
    cookie_string = f'sessionid={sesin}; sid_tt={sesin}; uid_tt={didd}; sid_guard={had.get("sid_guard", "")}; msToken={dynamic_mstoken}; s_v_web_id={dynamic_verifyfp}; ttwid={dynamic_ttwid}; odin_tt={didd};'
    
    full_url_for_sign = f"https://www.tiktok.com/aweme/v2/aweme/feedback/?{base_query}"
    CURRENT_OPERATION = "جلب توقيع (استوديو)"
    
    sigs = get_smart_dynamic_signatures(full_url_for_sign, user_agent, cookie_string)
    
    success = False
    for attempt in range(3):
        x_argus = sigs.get("X-Argus", "")
        x_ladon = sigs.get("X-Ladon", "")
        x_khronos = sigs.get("X-Khronos", str(int(time.time())))
        x_gorgon = sigs.get("X-Gorgon", "")
        x_cylons = sigs.get("X-Cylons", "")
        x_bogus = sigs.get("X-Bogus", "")
        
        headers = {
            'Cookie': cookie_string, 
            'Referer': f'https://www.tiktok.com/@{g}/video/{aweme_id}', 
            'User-Agent': user_agent, 
            'X-Argus': x_argus,
            'X-Ladon': x_ladon,
            'X-Khronos': x_khronos,
            'X-Gorgon': x_gorgon,
            'X-Cylons': x_cylons,
            'accept': '*/*', 'priority': 'u=1, i'
        }

        final_query = f"{base_query}&X-Bogus={x_bogus}"
        px_str, px_dict, raw_proxy = get_active_proxy()
        nasr_smart_delay(fa)
        CURRENT_OPERATION = "إرسال (استوديو)..."
        
        try:
            url = f"https://www.tiktok.com/aweme/v2/aweme/feedback/?{final_query}"
            if attempt >= 2 or not px_str or not fast_client: 
                r = fast_session.get(url, headers=headers, proxies=px_dict, timeout=5.0)
            else:
                with httpx.Client(verify=False, http2=True, proxy=px_str, timeout=5.0) as temp_client: 
                    r = temp_client.get(url, headers=headers)

            if '"status_code":0' in r.text or 'Thanks' in r.text or r.status_code == 200:
                tr += 1
                CURRENT_OPERATION = "نجاح الاستوديو ✓"
                if aweme_id not in soso: soso.append(aweme_id)
                if sessionid not in loop: loop.append(sessionid)
                success = True
                break
            else:
                CURRENT_OPERATION = "حظر/تحديث بصمة استوديو"
                sigs = get_smart_dynamic_signatures(full_url_for_sign, user_agent, cookie_string, force_refresh=True)
                mark_proxy_as_dead(raw_proxy)
        except: 
            CURRENT_OPERATION = "خطأ بالاتصال/تحديث"
            sigs = get_smart_dynamic_signatures(full_url_for_sign, user_agent, cookie_string, force_refresh=True)
            mark_proxy_as_dead(raw_proxy)
            pass
        time.sleep(0.01)
        
    if not success: 
        fa += 1
        CURRENT_OPERATION = "فشل الاستوديو ✗"

print_logo()

uid1 = []
try:
    if os.path.exists('1.txt'):
        with open('1.txt', 'r', encoding='utf-8') as f:
            uid1 = [line.strip() for line in f if line.strip() and not line.startswith('#')]
except:
    pass

if uid1:
    print(f"\033[1;32m[✓] تم العثور على {len(uid1)} سيشن في ملف 1.txt.\033[0m")
    time.sleep(0.5)
else:
    print(f"\033[1;33m[!] ملف 1.txt فارغ أو غير موجود. يرجى إدخال السيشن يدويًا:\033[0m")
    try:
        jum = int(input('\033[1;36mNumpar Sessionid : \033[0m'))
        uid1 = [input(f'\033[1;36mSessionid [\033[1;33m{str(i+1)}\033[1;36m] : \033[0m').strip() for i in range(jum)]
    except:
        sys.exit(0)

eroor = 0
for idx, sesin in enumerate(uid1):
    didd = ""
    username = f"user_{idx+1}"
    _time = str(int(time.time()))
    i = random.choice([1, 2, 5])
    gses.append(f"{sesin}@{didd}@{username}@{_time}@{didd}@{sesin}@@{i}")

print(f'\033[1;32m[✓] Sessions Processed Successfully!\033[0m')
time.sleep(1)

if not gses: sys.exit("No valid sessions.")

if USE_PAID_SERVICE:
    check_api_credits()
print_logo()

BATCH_SIZE = 50
start_time = time.time()
scraped_vids = {}

def get_mobile_short_bar(current, total, length=8):
    if total <= 0: total = 1
    fraction = current / total
    percent = fraction * 100
    filled = int(fraction * length)
    bar = "█" * filled + "░" * (length - filled)
    return f"[{bar}] {percent:.0f}%"

if __name__ == "__main__":
    while True:
        for i in range(0, len(tar), BATCH_SIZE):
            batch_vids = tar[i:i + BATCH_SIZE]
            for aweme_id in batch_vids:
                if aweme_id not in scraped_vids:
                    target_id, target_username, target_nickname = "0", target_username_global, target_username_global
                    try:
                        h_scrape = {
                            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                            'Accept-Language': 'en-US,en;q=0.9',
                            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
                        }
                        r_scrape = (fast_client if fast_client else fast_session).get(f"https://www.tiktok.com/@{target_username_global}/video/{aweme_id}", headers=h_scrape, timeout=10).text
                        
                        data_match = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>([^<]+)</script>', r_scrape)
                        if data_match:
                            json_data = json.loads(data_match.group(1))
                            default_scope = json_data.get('__DEFAULT_SCOPE__', {})
                            
                            item_detail = default_scope.get('webapp.video-detail', {}).get('itemInfo', {}).get('itemStruct', {})
                            if item_detail:
                                target_id = item_detail.get('author', {}).get('id', target_id)
                                target_username = item_detail.get('author', {}).get('uniqueId', target_username)
                                target_nickname = item_detail.get('author', {}).get('nickname', target_nickname)
                            else:
                                user_detail = default_scope.get('webapp.user-detail', {}).get('userInfo', {})
                                if user_detail:
                                    target_id = user_detail.get('user', {}).get('id', target_id)
                                    target_username = user_detail.get('user', {}).get('uniqueId', target_username)
                                    target_nickname = user_detail.get('user', {}).get('nickname', target_nickname)
                        
                        if not target_nickname or target_nickname == "user":
                            nick_match = re.search(r'"nickname":"([^"]+)"', r_scrape)
                            if nick_match:
                                target_nickname = nick_match.group(1)
                        
                        if target_id == "0" or not target_id:
                            if '"authorId":"' in r_scrape: target_id = r_scrape.split('"authorId":"')[1].split('"')[0]
                            if '"uniqueId":"' in r_scrape: target_username = r_scrape.split('"uniqueId":"')[1].split('"')[0]
                            if '"nickname":"' in r_scrape: target_nickname = r_scrape.split('"nickname":"')[1].split('"')[0]
                    except: pass
                    
                    if not target_nickname or target_nickname.lower() == "tiktoker":
                        target_nickname = target_username if target_username != "user" else "NASR_USER"

                    scraped_vids[aweme_id] = (target_id, target_username, target_nickname)
                else: target_id, target_username, target_nickname = scraped_vids[aweme_id]
                
                for sex in gses:
                    d = sex.split('@')
                    Xn = XBN(int(d[7])); Xnx = 'useast8' if '5' in Xn else ('useast1a' if '1' in Xn else 'useast2a')
                    sig_dict = {}
                    had = {'cookie': f'uid_tt={d[4]}; sid_tt={d[0]}; sessionid={d[0]}; sid_guard={d[6]}; tt-target-idc={Xn}; store-idc={Xnx};', 'sid_guard': d[6]}
                    
                    if XXX3 == 1:
                        if random.choice([True, False]): 
                            threading.Thread(target=afr, args=(had, aweme_id, d[0], d[1], d[1], target_username, "", target_id, target_nickname, d[3], "", "DE", "DE", sig_dict)).start()
                        else: 
                            threading.Thread(target=report_vid_prog, args=(aweme_id, target_id, d[0], "", "US", target_username, d[7], "US", d[3], target_nickname)).start()
                    else:
                        threading.Thread(target=afr, args=(had, aweme_id, d[0], d[1], d[1], target_username, "", target_id, target_nickname, d[3], "", "DE", "DE", sig_dict)).start()
                    
                    time.sleep(0.02)
                    while threading.active_count() > MAX_THREADS: time.sleep(0.1)
                    
                    elapsed = int(time.time() - start_time)
                    short_bar = get_mobile_short_bar(len(soso), len(tar))
                    
                    # عداد ملون ومصغر متوافق مع Pydroid 3
                    if USE_PAID_SERVICE:
                        status_line = f"\r\033[K{short_bar} \033[1;32m✓:{tr}\033[0m \033[1;31m✗:{fa}\033[0m \033[1;35m{len(soso)}/{len(tar)}\033[0m \033[1;36m[رصيد: {REMAINING_CREDITS}]\033[0m"
                    else:
                        status_line = f"\r\033[K{short_bar} \033[1;32m✓:{tr}\033[0m \033[1;31m✗:{fa}\033[0m \033[1;35m{len(soso)}/{len(tar)}\033[0m \033[1;33m[أساسي]\033[0m"
                    
                    sys.stdout.write(status_line)
                    sys.stdout.flush()
            time.sleep(0.5)
        time.sleep(2)
