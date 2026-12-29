#!/usr/bin/env python3
"""Generator strony Lingomap: z raw.json buduje statyczną stronę w dist/ (PL + EN)."""
import json, os, re, shutil, unicodedata, html
from datetime import date, timedelta

SITE = "https://lingomap.net"
TODAY = date.today().isoformat()
CHECKED = "12.2026"
OUT = "dist"

POSTS_CSV = "https://docs.google.com/spreadsheets/d/e/2PACX-1vQrYdSgj3c32EQAB5zWNey-KiQNqbVs6PcKdx4PJs6W7tXj3F2__MVM9F3FgYsBtHSE-T7h_ZMOR734/pub?gid=1484498705&single=true&output=csv"
POST_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLScvd7rxNu66Ek9ImYGzEJTOPUyqQsb7ZVn7pRpbvRfjtfTB0Q/viewform"
FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSd1GU1pfnUwP9_TG4X5CRQFxcqirA94A5tpXsqgaCgxAIUvMw/viewform"

INV = {
 "auto": {"pl": "Prowadzisz warsztat samochodowy, gdzie obsługujecie po polsku?", "en": "Run an auto repair shop with Polish-speaking service?"},
 "build": {"pl": "Robisz remonty, łazienki, kuchnie, dachy, malowanie albo elektrykę i rozmawiasz z klientami po polsku?", "en": "Do renovations, roofing, painting or electrical work in Polish?"},
 "party": {"pl": "Udzielanie ślubów, DJ, Święty Mikołaj na wizytę w domu, balony i dekoracje, makijaż na wesela, magicy i animatorzy dla dzieci. Robisz takie rzeczy po polsku?", "en": "Wedding officiants, DJs, Santa home visits, balloons and decor, event makeup, magicians and kids entertainers. Do this in Polish?"},
 "cake": {"pl": "Pieczesz w domu ciasta, torty albo pierniki na zamówienie?", "en": "Do you bake cakes or cookies to order at home?"},
 "cat": {"pl": "Robisz catering na wesela, komunie, chrzciny albo pierogi na zamówienie?", "en": "Do you cater weddings, communions or make pierogi to order?"},
 "kid": {"pl": "Prowadzisz zajęcia dla dzieci po polsku: taniec, sport, plastykę, harcerstwo?", "en": "Run kids activities in Polish: dance, sports, art, scouts?"},
 "pre": {"pl": "Prowadzisz przedszkole, żłobek albo opiekę nad dziećmi po polsku?", "en": "Run a Polish-speaking preschool or daycare?"},
 "sew": {"pl": "Szyjesz, skracasz spodnie, przerabiasz sukienki albo suknie ślubne po polsku?", "en": "Do you sew or do alterations in Polish?"},
 "dom": {"pl": "Robisz coś w domu: torty, szycie, makijaż, paznokcie, korepetycje, opiekę nad dziećmi albo przebierasz się za Mikołaja? Dodaj się za darmo, nie musisz mieć firmy ani lokalu.", "en": "Do you offer something from home: cakes, sewing, makeup, nails, tutoring, babysitting or Santa visits? Add yourself for free, no shop needed."},
 "tutor": {"pl": "Uczysz po polsku: korepetycje z matematyki, angielskiego, polskiego, przygotowanie do egzaminów, lekcje muzyki? Dodaj się za darmo.", "en": "Do you tutor in Polish: math, English, Polish, test prep or music lessons? Add yourself for free."},
 "nat": {"pl": "Robisz naturalne kosmetyki, mydła, świece, zioła, miód, przetwory albo zdrowe przekąski? Dodaj się za darmo, nie musisz mieć sklepu.", "en": "Do you make natural cosmetics, soaps, candles, herbs, honey, preserves or healthy snacks? Add yourself for free, no shop needed."},
 "nye": {"pl": "Organizujesz polskiego Sylwestra: bal, zabawę z DJ-em albo kolację sylwestrową? Dodaj swoje wydarzenie za darmo.", "en": "Hosting a Polish New Year's Eve party, ball or dinner? Add your event for free."},
 "psy": {"pl": "Jesteś psychologiem, psychoterapeutą albo terapeutą i prowadzisz terapię po polsku? Dodaj swój gabinet za darmo.", "en": "Are you a psychologist, psychotherapist or counselor offering therapy in Polish? Add your practice for free."},
 "senior": {"pl": "Prowadzisz agencję opieki domowej, dom opieki, assisted living, memory care albo dzienne centrum dla seniorów, gdzie personel mówi po polsku? Albo jesteś opiekunką i pracujesz prywatnie? Zgłoś się, przy opiekunkach prywatnych pokazujemy tylko miasto i telefon.", "en": "Run a home care agency, nursing home, assisted living, memory care or adult day care with Polish-speaking staff? Or are you a private caregiver? Add yourself; for private caregivers we only show the town and phone."},
 "re": {"pl": "Jesteś agentem nieruchomości (realtorem) i obsługujesz klientów po polsku? Pomagasz kupić, sprzedać albo wynająć dom czy mieszkanie? Dodaj się za darmo.", "en": "Are you a real estate agent (realtor) serving clients in Polish? Helping people buy, sell or rent a home? Add yourself for free."},
 "flow": {"pl": "Prowadzisz kwiaciarnię albo robisz bukiety i dekoracje po polsku?", "en": "Run a florist or make arrangements in Polish?"},
}

CAT = {
 "doc": {"pl": "Lekarze", "en": "Doctors", "slug_pl": "lekarze", "slug_en": "doctors", "c": "#e08a96", "schema": "Physician"},
 "den": {"pl": "Dentyści", "en": "Dentists", "slug_pl": "dentysci", "slug_en": "dentists", "c": "#8fb3d9", "schema": "Dentist"},
 "pt":  {"pl": "Fizjoterapia", "en": "Physical therapy", "slug_pl": "fizjoterapia", "slug_en": "physical-therapy", "c": "#9cc8a8", "schema": "Physiotherapy"},
 "sal": {"pl": "Salony", "en": "Salons", "slug_pl": "salony", "slug_en": "salons", "c": "#d4a5d6", "schema": "BeautySalon"},
 "shop":{"pl": "Sklepy i delikatesy", "en": "Stores & delis", "slug_pl": "polskie-sklepy", "slug_en": "polish-stores", "c": "#efb98a", "schema": "GroceryStore"},
 "food":{"pl": "Restauracje i sale", "en": "Restaurants & venues", "slug_pl": "restauracje-piekarnie", "slug_en": "restaurants-bakeries", "c": "#e3a27c", "schema": "Restaurant"},
 "law": {"pl": "Prawnicy", "en": "Lawyers", "slug_pl": "prawnicy", "slug_en": "lawyers", "c": "#9a8fc4", "schema": "Attorney"},
 "tax": {"pl": "Księgowość i podatki", "en": "Accounting & taxes", "slug_pl": "ksiegowosc-podatki", "slug_en": "accounting-taxes", "c": "#7fb8b0", "schema": "AccountingService"},
 "bank":{"pl": "Banki i unie kredytowe", "en": "Banks & credit unions", "slug_pl": "banki", "slug_en": "banks", "c": "#c9a24a", "schema": "BankOrCreditUnion"},
 "travel":{"pl": "Biura podróży i paczki", "en": "Travel & parcels to Poland", "slug_pl": "biura-podrozy-paczki", "slug_en": "travel-parcels", "c": "#86b6d8", "schema": "TravelAgency"},
 "auto":{"pl": "Mechanicy", "en": "Auto repair", "slug_pl": "mechanicy", "slug_en": "auto-repair", "c": "#a7a7a7", "schema": "AutoRepair"},
 "build":{"pl": "Kontraktorzy i remonty", "en": "Contractors & renovations", "slug_pl": "kontraktorzy", "slug_en": "contractors", "c": "#c2a98a", "schema": "HomeAndConstructionBusiness"},
 "svc": {"pl": "Inne usługi", "en": "Other services", "slug_pl": "polskie-uslugi", "slug_en": "polish-services", "c": "#b3a6dd", "schema": "LocalBusiness"},
 "church":{"pl": "Parafie, msze po polsku", "en": "Parishes, Polish Mass", "slug_pl": "parafie", "slug_en": "parishes", "c": "#d8b4a0", "schema": "Church"},
 "fun": {"pl": "Zakłady pogrzebowe", "en": "Funeral homes", "slug_pl": "zaklady-pogrzebowe", "slug_en": "funeral-homes", "c": "#9aa3ad", "schema": "LocalBusiness"},
 "nye": {"pl": "Sylwester", "en": "New Year's Eve", "slug_pl": "sylwester", "slug_en": "new-years-eve", "c": "#d4af37", "schema": "Event"},
 "fest":{"pl": "Festiwale i wydarzenia", "en": "Festivals & events", "slug_pl": "festiwale", "slug_en": "festivals", "c": "#e6a1b8", "schema": "Event"},
 "party":{"pl": "Wesela, imprezy i animatorzy", "en": "Weddings, parties & entertainers", "slug_pl": "imprezy", "slug_en": "parties", "c": "#c9a3e0", "schema": "LocalBusiness"},
 "cake": {"pl": "Piekarnie i domowe wypieki", "en": "Bakeries & home baking", "slug_pl": "piekarnie", "slug_en": "bakeries", "c": "#e9b3a0", "schema": "Bakery"},
 "cat":  {"pl": "Catering", "en": "Catering", "slug_pl": "catering", "slug_en": "catering", "c": "#d9a77a", "schema": "FoodEstablishment"},
 "sew":  {"pl": "Krawcowe i poprawki", "en": "Seamstresses & alterations", "slug_pl": "krawcowe", "slug_en": "alterations", "c": "#b8c4e6", "schema": "LocalBusiness"},
 "flow": {"pl": "Kwiaciarnie", "en": "Florists", "slug_pl": "kwiaciarnie", "slug_en": "florists", "c": "#a8cf8e", "schema": "Florist"},
 "pre":  {"pl": "Przedszkola i żłobki", "en": "Preschools & daycare", "slug_pl": "przedszkola", "slug_en": "preschools", "c": "#f2c46d", "schema": "Preschool"},
 "tutor": {"pl": "Korepetycje", "en": "Tutoring", "slug_pl": "korepetycje", "slug_en": "tutoring", "c": "#8fbfc9", "schema": "EducationalOrganization"},
 "nat": {"pl": "Naturalne produkty", "en": "Natural products", "slug_pl": "naturalne-produkty", "slug_en": "natural-products", "c": "#a9c48b", "schema": "Store"},
 "dom": {"pl": "Usługi z domu", "en": "Home-based services", "slug_pl": "uslugi-z-domu", "slug_en": "home-based-services", "c": "#f0a7a0", "schema": "LocalBusiness"},
 "school": {"pl": "Polskie szkoły", "en": "Polish schools", "slug_pl": "polskie-szkoly", "slug_en": "polish-schools", "c": "#9fc3e8", "schema": "EducationalOrganization"},
 "kid": {"pl": "Zajęcia dla dzieci", "en": "Kids activities", "slug_pl": "zajecia-dla-dzieci", "slug_en": "kids-activities", "c": "#e8cf7f", "schema": "EducationalOrganization"},
 "psy": {"pl": "Psycholodzy i terapeuci", "en": "Psychologists & therapists", "slug_pl": "psycholog-terapeuta", "slug_en": "psychologists-therapists", "c": "#a3c4bc", "schema": "MedicalBusiness"},
 "senior": {"pl": "Opieka nad seniorami", "en": "Senior care", "slug_pl": "opieka-nad-seniorami", "slug_en": "senior-care", "c": "#b7a6c9", "schema": "LocalBusiness"},
 "re": {"pl": "Agenci nieruchomości", "en": "Real estate agents", "slug_pl": "agenci-nieruchomosci", "slug_en": "real-estate-agents", "c": "#c9a77c", "schema": "RealEstateAgent"},
}
# podkategorie (filtry) – pole "sc" w raw.json
SUBCAT = {"senior": [("home", "Opieka domowa", "Home care"), ("al", "Assisted living", "Assisted living"), ("nh", "Dom opieki", "Nursing home"),
                     ("mem", "Opieka nad osobami z demencją", "Memory care"), ("day", "Dzienne centrum dla seniorów", "Adult day care"), ("priv", "Opiekunki prywatne", "Private caregivers")]}
PRIV_NOTE = ("Opiekunki prywatne same podają swoje dane. Lingomap ich nie weryfikuje. Poproś o referencje i dokumenty, zanim zatrudnisz.",
             "Private caregivers provide their own details. Lingomap does not verify them. Ask for references and documents before hiring.")
def is_priv(p): return "priv" in p.get("sc", [])
# języki obsługi (pole "lang" w raw.json): na razie tylko linijka na stronie firmy; później podstawa wersji /ua/, /ru/, /sk/
LANGN = {"pl": ("polsku", "Polish"), "uk": ("ukraińsku", "Ukrainian"), "ru": ("rosyjsku", "Russian"), "sk": ("słowacku", "Slovak"),
         "en": ("angielsku", "English"), "es": ("hiszpańsku", "Spanish"), "tr": ("turecku", "Turkish")}
CAT_NOTE = {"senior": ("Lista ma charakter informacyjny i nie jest rekomendacją. Przed wyborem opieki sprawdź licencję i opinie.",
                       "This list is for information only and is not a recommendation. Before choosing care, check the license and reviews.")}
SEO_INTRO = {
 "doc": ("Szukasz lekarza, który mówi po polsku? Tu znajdziesz internistów, pediatrów i specjalistów w Twojej okolicy, z którymi porozmawiasz w swoim języku. Przy wpisach telefon, adres i dojazd w Mapie Google.",
         "Looking for a Polish-speaking doctor? Find internists, pediatricians and specialists near you who speak Polish. Each listing has a phone number, address and Google Maps directions."),
 "den": ("Dentyści mówiący po polsku w Twojej okolicy. Wizyta, leczenie i rozmowa o kosztach w Twoim języku, bez stresu z tłumaczeniem.",
         "Polish-speaking dentists near you. Visits, treatment and cost questions in Polish, without the stress of translating."),
 "pt": ("Fizjoterapia po polsku w Twojej okolicy: rehabilitacja, ćwiczenia i terapia z fizjoterapeutą, który mówi po polsku.",
        "Physical therapy in Polish near you: rehab and therapy with a Polish-speaking therapist."),
 "sal": ("Polskie salony w Twojej okolicy: fryzjer, kosmetyczka, manicure i pedicure. Umów się po polsku.",
         "Polish salons near you: hair, beauty, nails. Book in Polish."),
 "shop": ("Polskie sklepy i delikatesy w Twojej okolicy: wędliny, pieczywo, słodycze i produkty prosto z Polski.",
          "Polish stores and delis near you: cold cuts, bread, sweets and products from Poland."),
 "food": ("Polskie restauracje i sale w Twojej okolicy: pierogi, domowe obiady, przyjęcia rodzinne i wesela.",
          "Polish restaurants and venues near you: pierogi, home-style meals, family parties and weddings."),
 "law": ("Prawnicy mówiący po polsku w Twojej okolicy. Sprawy w Polsce i USA, nieruchomości, spadki i inne – porozmawiasz o nich w swoim języku.",
         "Polish-speaking lawyers near you. Cases in Poland and the US, real estate, inheritance and more, discussed in Polish."),
 "tax": ("Księgowość i podatki po polsku w Twojej okolicy: rozliczenia podatkowe, ITIN, księgowość dla firm. Wszystko wyjaśnione po polsku.",
         "Accounting and taxes in Polish near you: tax returns, ITIN, bookkeeping for businesses, explained in Polish."),
 "bank": ("Banki i unie kredytowe z obsługą po polsku w Twojej okolicy: konto, oszczędności i kredyty.",
          "Banks and credit unions with Polish-speaking staff near you: accounts, savings and loans."),
 "travel": ("Biura podróży i paczki do Polski: bilety lotnicze, wysyłka paczek i sprawy urzędowe po polsku.",
            "Travel agencies and parcels to Poland: flights, shipping and paperwork in Polish."),
 "auto": ("Mechanicy mówiący po polsku w Twojej okolicy: naprawy, przeglądy i serwis samochodu.",
          "Polish-speaking auto mechanics near you: repairs, inspections and service."),
 "build": ("Polscy kontraktorzy i ekipy remontowe w Twojej okolicy: remonty, wykończenia, łazienki i kuchnie.",
           "Polish contractors near you: renovations, finishing work, bathrooms and kitchens."),
 "svc": ("Inne polskie usługi w Twojej okolicy: tłumaczenia, sprawy urzędowe i wszystko, co da się załatwić po polsku.",
         "Other Polish services near you: translations, paperwork and more, in Polish."),
 "church": ("Polskie parafie i msze po polsku w Twojej okolicy. Sprawdź, gdzie w okolicy odprawiana jest msza w języku polskim.",
            "Polish parishes and Polish-language Mass near you. Find a Polish Mass near you."),
 "fun": ("Zakłady pogrzebowe z obsługą po polsku w Twojej okolicy. Pomoc w trudnym czasie, w Twoim języku.",
         "Funeral homes with Polish-speaking staff near you. Help in a difficult time, in Polish."),
 "nye": ("Polski Sylwester w Twojej okolicy: bale, zabawy z DJ-em i kolacje sylwestrowe. Sprawdź, gdzie powitać Nowy Rok po polsku.",
         "Polish New Year's Eve near you: balls, DJ parties and NYE dinners. Find where to ring in the New Year the Polish way."),
 "fest": ("Polskie festiwale, koncerty i wydarzenia w Twojej okolicy. Sprawdź, co dzieje się w polskiej społeczności w najbliższym czasie.",
          "Polish festivals, concerts and events near you. See what is coming up in the Polish community."),
 "party": ("Wesela, imprezy i animatorzy po polsku w Twojej okolicy: udzielanie ślubów, DJ, dekoracje, makijaż i Mikołaj na wizytę w domu.",
           "Weddings, parties and entertainers in Polish near you: wedding officiants, DJs, decor, makeup and Santa visits."),
 "cake": ("Polskie piekarnie i domowe wypieki w Twojej okolicy: chleb, pączki, ciasta i torty na zamówienie.",
          "Polish bakeries and home baking near you: bread, pączki, cakes and custom cakes."),
 "cat": ("Polski catering w Twojej okolicy: jedzenie na przyjęcia, komunie, chrzciny i imprezy firmowe.",
         "Polish catering near you: food for parties, communions, christenings and events."),
 "sew": ("Krawcowe i poprawki krawieckie po polsku w Twojej okolicy: skracanie, przeróbki i szycie na miarę.",
         "Polish-speaking seamstresses and alterations near you: hemming, alterations and custom sewing."),
 "flow": ("Polskie kwiaciarnie w Twojej okolicy: bukiety, kwiaty na wesela i okazje, zamówienia po polsku.",
          "Polish florists near you: bouquets and flowers for weddings and occasions, ordered in Polish."),
 "pre": ("Przedszkola i żłobki z językiem polskim w Twojej okolicy. Opieka nad dzieckiem po polsku.",
         "Preschools and daycare with Polish near you. Childcare in Polish."),
 "tutor": ("Korepetycje po polsku w Twojej okolicy: matematyka, angielski, polski, przygotowanie do egzaminów i lekcje muzyki.",
           "Tutoring in Polish near you: math, English, Polish, test prep and music lessons."),
 "nat": ("Naturalne produkty od polskich firm w Twojej okolicy: kosmetyki, zioła i zdrowa żywność.",
         "Natural products from Polish businesses near you: cosmetics, herbs and healthy food."),
 "dom": ("Usługi z domu po polsku w Twojej okolicy: torty, szycie, makijaż, paznokcie, korepetycje i Mikołaj na wizytę. Małe usługi prowadzone w domu.",
         "Home-based services in Polish near you: cakes, sewing, makeup, nails, tutoring and Santa visits."),
 "school": ("Polskie szkoły sobotnie i dokształcające w Twojej okolicy: język polski, historia i tradycje dla dzieci i młodzieży.",
            "Polish Saturday schools near you: Polish language, history and traditions for kids and teens."),
 "psy": ("Psycholog i terapeuta po polsku w Twojej okolicy: psychoterapia, terapia dla dorosłych, dzieci, par i rodzin. O trudnych sprawach łatwiej rozmawiać w swoim języku.",
         "Polish-speaking psychologists and therapists near you: psychotherapy for adults, children, couples and families. Hard things are easier to talk about in your own language."),
 "senior": ("Opieka nad seniorami po polsku. Agencje opieki domowej, domy opieki i placówki assisted living, w których personel mówi po polsku. Pomagamy rodzinom znaleźć opiekę dla rodziców i dziadków w ich języku.",
            "Senior care in Polish. Home care agencies, nursing homes and assisted living communities with Polish-speaking staff. Helping families find care for parents and grandparents in their own language."),
 "re": ("Agenci nieruchomości mówiący po polsku w Twojej okolicy. Kupno, sprzedaż i wynajem domu lub mieszkania – porozmawiasz o tym w swoim języku.",
        "Polish-speaking real estate agents near you. Buying, selling or renting a home, discussed in Polish."),
 "kid": ("Zajęcia dla dzieci po polsku w Twojej okolicy: taniec, harcerstwo, sport, warsztaty i zajęcia dla całych rodzin.",
         "Kids activities in Polish near you: dance, scouting, sports, workshops and family activities."),
}

CAT = {k: CAT[k] for k in ["school", "kid", "dom", "fest", "nye"] + [k for k in CAT if k not in ("school", "kid", "dom", "fest", "nye")]}
T = {
 "pl": {"lang": "pl", "home": "/", "place": "miejsce", "town": "miasto", "cat": "kategoria", "biz": "dla-firm",
        "title": "Lingomap: polskojęzyczne usługi w USA",
        "tag": "Polecane polskie usługi, zajęcia dla dzieci i wydarzenia w Twojej okolicy.",
        "nav_map": "Mapa", "nav_towns": "Miasta", "nav_biz": "Dla firm", "other": "English", "other_lang": "en",
        "search": "Szukaj: nazwa, specjalizacja, ulica…", "all": "Wszystko", "all_towns": "Wszystkie miasta",
        "only": "Tylko potwierdzony polski", "ok": "mówi po polsku", "chk": "do potwierdzenia", "gmaps": "Mapa Google",
        "www": "Strona", "call": "Zadzwoń", "share": "Udostępnij", "copy": "Kopiuj link", "copied": "Skopiowano link",
        "none": "Nic nie pasuje do filtrów.", "places": lambda n: f"{n} " + ("miejsce" if n == 1 else "miejsca" if 1 < n % 10 < 5 and not 11 < n % 100 < 15 else "miejsc"),
        "src": f"Dane z publicznych źródeł, stan na {CHECKED}. Przed wizytą warto zadzwonić.",
        "src_chk": "Język polski nie jest jeszcze potwierdzony telefonicznie.",
        "approx": "Pinezka na mapie jest orientacyjna.",
        "report": f'Coś się nie zgadza albo zmieniły się godziny? <a href="{FORM_URL}" target="_blank" rel="noopener">Wyślij poprawkę →</a>',
        "in_town": "w mieście", "see_town": "Wszystkie miejsca w", "see_cat": "Wszystkie", "towns_h": "Miasta",
        "salons_empty": f'Nie widzisz swojej usługi? <a href="{FORM_URL}" target="_blank" rel="noopener">Dodaj ją za darmo →</a>',
        "foot": "Lingomap to niezależny przewodnik po usługach w Twoim języku. Wpisy są bezpłatne. Wyróżnione wpisy będą wyraźnie oznaczone.",
        "kids_note": "Godziny zajęć i zapisy potwierdź bezpośrednio w szkole.",
        "langs": "Języki", "address": "Adres", "phone": "Telefon", "note": "Uwagi", "category": "Kategoria"},
 "en": {"lang": "en", "home": "/en/", "place": "place", "town": "town", "cat": "category", "biz": "for-business",
        "title": "Lingomap: Polish-speaking services in the US",
        "tag": "Recommended Polish services, kids activities and events near you.",
        "nav_map": "Map", "nav_towns": "Towns", "nav_biz": "For businesses", "other": "Polski", "other_lang": "pl",
        "search": "Search: name, specialty, street…", "all": "All", "all_towns": "All towns",
        "only": "Confirmed Polish only", "ok": "speaks Polish", "chk": "to be confirmed", "gmaps": "Google Maps",
        "www": "Website", "call": "Call", "share": "Share", "copy": "Copy link", "copied": "Link copied",
        "none": "Nothing matches the filters.", "places": lambda n: f"{n} place" + ("" if n == 1 else "s"),
        "src": f"Data from public sources as of {CHECKED}. Please call before visiting.",
        "src_chk": "Polish has not been confirmed by phone yet.",
        "approx": "The map pin is approximate.",
        "report": f'Something wrong or hours changed? <a href="{FORM_URL}" target="_blank" rel="noopener">Send an update →</a>',
        "in_town": "in", "see_town": "All places in", "see_cat": "All", "towns_h": "Towns",
        "salons_empty": f'Don’t see your service? <a href="{FORM_URL}" target="_blank" rel="noopener">Add it for free →</a>',
        "foot": "Lingomap is an independent guide to services in your language. Listings are free. Featured listings will be clearly marked.",
        "kids_note": "Please confirm class times and enrollment directly with the school.",
        "langs": "Languages", "address": "Address", "phone": "Phone", "note": "Notes", "category": "Category"},
}

def lead_bold(t):
    """Pogrubia początek posta (do pierwszego ' – ' albo kropki), np. datę i godzinę."""
    for sep in (' – ', ' - ', '. '):
        i=t.find(sep)
        if 0<i<=70: return '<b>'+t[:i]+'</b>'+t[i:]
    return t

def slugify(s):
    s = unicodedata.normalize("NFKD", s.replace("ł", "l").replace("Ł", "L"))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

e = html.escape

# ---------- dane ----------
raw = json.load(open("raw.json"))
places, seen = [], set()
for d in raw:
    if d.get("end") and d["end"] < TODAY: continue  # wydarzenie minęło – znika samo przy następnym wgraniu
    sl = slugify(d["n"])
    if sl in seen: sl = slugify(d["n"] + " " + d["t"])
    seen.add(sl)
    approx = bool(d.get("q")) or any(w in (d.get("o", "") + d["a"]) for w in ("orientacyjna", "do potwierdzenia", "pinezka"))
    places.append({"id": sl, "k": d["k"], "n": d["n"], "s": d["s"], "a": d["a"], "t": d["t"],
                   "p": d.get("p", ""), "w": d.get("w", ""), "ig": d.get("ig", ""), "o": d.get("o", ""), "v": bool(d["v"]),
                   "lat": round(d["y"], 5), "lng": round(d["x"], 5), "approx": approx,
                   "f": d.get("f", "") >= date.today().isoformat(), "fd": d.get("f", ""), "desc": d.get("desc", ""), "hrs": d.get("hrs", ""), "img": d.get("img", []), "d": d.get("d", ""), "end": d.get("end", ""), "tm": d.get("tm", ""), "wk": d.get("wk", []), "added": d.get("added", ""), "eng": bool(d.get("eng")), "st": d.get("st", "NJ"), "sc": d.get("sc", []), "lic": d.get("lic", ""), "zip": d.get("zip", ""), "lang": d.get("lang", [])})
places.sort(key=lambda p: not p["f"])  # wyróżnione na górze list
towns = sorted({p["t"] for p in places})
json.dump(places, open("data.json", "w"), ensure_ascii=False, indent=1)

def url_place(p, L): return f"{T[L]['home']}{T[L]['place']}/{p['id']}/"
def url_town(t, L): return f"{T[L]['home']}{T[L]['town']}/{slugify(t)}/"
def url_cat(k, L): return f"{T[L]['home']}{T[L]['cat']}/{CAT[k]['slug_'+L]}/"
def url_biz(L): return f"{T[L]['home']}{T[L]['biz']}/"
def gmaps(p):
    if is_priv(p): return "https://www.google.com/maps/search/?api=1&query=" + re.sub(r"\s+", "+", p["t"] + ", " + p.get("st", "NJ"))
    return "https://www.google.com/maps/search/?api=1&query=" + re.sub(r"\s+", "+", re.sub(r"\(.*?\)", "", p["a"]).strip() + ", " + p["t"] + ", " + p.get("st", "NJ"))


def where(p):
    """Adres + miasto bez powtórzeń typu „Clark, Clark”."""
    a = p["a"].strip()
    base = re.sub(r"\(.*?\)", "", a).strip().rstrip(",").strip()
    if base.lower() == p["t"].lower(): return a
    return f'{a}, {p["t"]}' + (f', {p["st"]} {p["zip"]}' if p.get("zip") else '')

def slugify_path(s): return s

# ---------- wspólne: Magda 16.12 – wszystkie kategorie z wpisami wracają na stronę główną i do Google; miasta z < 3 wpisami nadal noindex ----------
CNT = {k: sum(1 for p in places if p["k"] == k) for k in CAT}
MIN_INDEX = 3
CAT_MIN = 1
TCNT = {x: sum(1 for p in places if p["t"] == x) for x in towns}

# ---------- nawigacja ----------
NAV = {
 "pl": [("Wydarzenia", "/#wydarzenia"), ("Kategorie", "/#kategorie"), ("Mapa", "/mapa/"), ("Market", "/market/"), ("Miasta", "/miasta/"), ("Dla firm", "/dla-firm/"), ("Kontakt", "/o-nas/#kontakt")],
 "en": [("Events", "/en/#events"), ("Categories", "/en/#categories"), ("Map", "/en/map/"), ("Market", "/en/market/"), ("Towns", "/en/towns/"), ("For businesses", "/en/for-business/"), ("Contact", "/en/about/#contact")],
}
ABOUT = {"pl": "/o-nas/", "en": "/en/about/"}
MAPU = {"pl": "/mapa/", "en": "/en/map/"}
TOWNSU = {"pl": "/miasta/", "en": "/en/towns/"}

FONT_PRE = ('<link rel="preload" href="/assets/cormorant-garamond-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>'
            '<link rel="preload" href="/assets/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>')

def nl_block(L):
    if L == "pl":
        return ('<section class="nlband"><div class="wrap"><div><h2>Co w ten weekend?</h2><p>Raz w tygodniu krótki mail z polskimi wydarzeniami i zajęciami w okolicy.</p></div>'
                '<form class="nlform" data-ok="Dziękujemy! Do zobaczenia w skrzynce 💛"><label class="sr" for="nlf">Twój e-mail</label><input id="nlf" type="email" required name="em" placeholder="Twój e-mail"><button class="pill" type="submit">Zapisz się</button></form></div></section>')
    return ('<section class="nlband"><div class="wrap"><div><h2>What’s on this weekend?</h2><p>One short weekly email with Polish events and classes nearby.</p></div>'
            '<form class="nlform" data-ok="Thank you! See you in your inbox 💛"><label class="sr" for="nlf">Your email</label><input id="nlf" type="email" required name="em" placeholder="Your email"><button class="pill" type="submit">Sign up</button></form></div></section>')

def page(L, title, desc, path, body, alt_path, json_ld=None, noindex=False, nl=True, extra_head="", alt_ok=True):
    t = T[L]; O = "en" if L == "pl" else "pl"
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in (json_ld or []))
    if noindex:
        seo = '<meta name="robots" content="noindex,follow">'
    else:
        pl_u = path if L == "pl" else alt_path; en_u = path if L == "en" else alt_path
        seo = f'<link rel="canonical" href="{SITE}{path}">'
        if alt_ok: seo += (f'<link rel="alternate" hreflang="pl" href="{SITE}{pl_u}"><link rel="alternate" hreflang="en" href="{SITE}{en_u}">'
                           f'<link rel="alternate" hreflang="x-default" href="{SITE}{pl_u}">')
    nav = "".join(f'<a href="{u}">{e(n)}</a>' for n, u in NAV[L])
    drop = nav + f'<a href="{ABOUT[L]}">{"O nas" if L=="pl" else "About"}</a><a href="{alt_path}" hreflang="{O}" lang="{O}">{"English" if L=="pl" else "Polski"}</a>'
    add = "Dodaj firmę" if L == "pl" else "Add business"
    foot_links = (f'<a href="https://www.instagram.com/lingomap.us/" target="_blank" rel="me noopener">Instagram</a><a href="https://www.facebook.com/lingomap.us" target="_blank" rel="me noopener">Facebook</a>'
                  f'<a href="{url_biz(L)}">{t["nav_biz"]}</a><a href="{ABOUT[L]}">{"O nas / Kontakt" if L=="pl" else "About / Contact"}</a><a href="{alt_path}" hreflang="{O}" lang="{O}">{"English" if L=="pl" else "Polski"}</a>')
    return f"""<!DOCTYPE html>
<html lang="{t['lang']}" data-mapa="j">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{seo}
<meta property="og:type" content="website"><meta property="og:site_name" content="Lingomap"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}/assets/og.png"><meta property="og:locale" content="{'pl_PL' if L=='pl' else 'en_US'}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FEFCF9">
<link rel="manifest" href="/manifest.webmanifest"><link rel="icon" href="/assets/logo.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/icon-192.png">
{FONT_PRE}
<link rel="stylesheet" href="/assets/nowa.css">
{ld}{extra_head}
</head>
<body class="nw">
<header class="wrap nhead">
  <a class="brandw" href="{t['home']}">Lingomap</a>
  <nav class="nnav" aria-label="Menu">{nav}</nav>
  <span class="sp"></span>
  <a class="langl" href="{alt_path}" hreflang="{O}" lang="{O}">{O.upper()}</a>
  <a class="pill" href="{FORM_URL}" target="_blank" rel="noopener">{add}</a>
  <details class="menu"><summary aria-label="Menu"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#4A3226" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"></path></svg></summary>
    <div class="drop">{drop}</div></details>
</header>
{body}
{nl_block(L) if nl else ''}
<footer class="wrap nfoot">
  <span class="brandw" style="font-size:26px">Lingomap</span>
  <span class="lk">{foot_links}</span>
  <p>{t['foot']}</p>
  <p class="small">© {date.today().year} Lingomap · <a href="/llms.txt">llms.txt</a> · <a href="/places.json">places.json</a></p>
</footer>
<script src="/assets/app.js" defer></script>
<script src="/assets/nowa.js" defer></script>
</body>
</html>"""

def crumbs(L, items):
    """items: [(nazwa, url|None)] – widoczne okruszki + BreadcrumbList."""
    full = [("Lingomap", T[L]["home"])] + items
    html_ = '<nav class="crumbs" aria-label="Breadcrumb">' + " › ".join((f'<a href="{u}">{e(n)}</a>' if u else f'<span>{e(n)}</span>') for n, u in full) + '</nav>'
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList",
          "itemListElement": [dict({"@type": "ListItem", "position": i + 1, "name": n}, **({"item": SITE + u} if u else {})) for i, (n, u) in enumerate(full)]}
    return html_, ld

def sc_filters(k, L, sub):
    """Filtry podkategorii (np. rodzaj opieki) – przyciski nad listą, filtrowanie po data-sc."""
    if k not in SUBCAT: return ""
    btn = lambda key, lab: f'<button type="button" class="chip scf" data-sc="{key}" aria-pressed="{"true" if not key else "false"}">{e(lab)}</button>'
    bs = btn("", "Wszystko" if L == "pl" else "All") + "".join(btn(key, pl if L == "pl" else en) for key, pl, en in SUBCAT[k])
    js = ("<script>document.querySelectorAll('.scf').forEach(b=>b.onclick=()=>{const v=b.dataset.sc;document.querySelectorAll('.scf').forEach(x=>x.setAttribute('aria-pressed',x===b));"
          "document.querySelectorAll('.tgrid .card').forEach(c=>{c.style.display=!v||(c.dataset.sc||'').split(' ').includes(v)?'':'none'});"
          "document.querySelectorAll('.tgrid .list').forEach(l=>{const h=l.previousElementSibling;const any=[...l.children].some(c=>c.style.display!=='none');l.style.display=any?'':'none';if(h&&h.tagName==='H2')h.style.display=any?'':'none'})})</script>")
    return f'<div class="chips scfilters" role="group" aria-label="{"Rodzaj opieki" if L=="pl" else "Type of care"}">{bs}</div>{js}'

def card(p, L, show_town=True):
    t = T[L]
    tags = f'<span class="tag">{e(CAT[p["k"]][L])}</span><span class="tag {"ok" if p["v"] else "chk"}">{t["ok"] if p["v"] else (("po angielsku" if L=="pl" else "in English") if p["eng"] else t["chk"])}</span>'
    phone = f'<a class="tel" href="tel:{re.sub(r"[^0-9+]", "", p["p"])}">{e(p["p"])}</a>' if p["p"] else ""
    if p["f"]: tags = f'<span class="tag star">★ {"Wyróżnione" if L=="pl" else "Featured"}</span>' + tags
    return f"""<article class="card{' feat-on' if p['f'] else ''}" data-id="{p['id']}"{(' data-sc="'+' '.join(p['sc'])+'"') if p['sc'] else ''}>
  <h3><a href="{url_place(p, L)}">{e(p['n'])}</a></h3>
  <div class="meta"><b>{e(p['s'][0 if L=='pl' else 1])}</b> · {e(where(p) if show_town else p['a'])}</div>
  <div class="tags">{tags}</div>
  <div class="acts"><a href="{gmaps(p)}" target="_blank" rel="noopener">{t['gmaps']} ↗</a>{phone}</div>
</article>"""

def _start(p):
    """Data i godzina początku wydarzenia w formacie ISO (jeśli godzina da się odczytać)."""
    m = re.search(r"(\d{1,2})[:.](\d{2})", p["tm"] or "")
    return p["d"] + (f"T{int(m.group(1)):02d}:{m.group(2)}" if m else "")

def json_ld_place(p, L):
    k = p["k"]
    addr = {"@type": "PostalAddress", "addressLocality": p["t"], "addressRegion": p.get("st", "NJ"), "addressCountry": "US"}
    street = re.sub(r"\(.*?\)", "", p["a"]).strip()
    if street and street.lower() != p["t"].lower() and not is_priv(p): addr["streetAddress"] = street
    if p.get("zip"): addr["postalCode"] = p["zip"]
    img = [SITE + "/zdjecia/" + i for i in p["img"]]
    if p["d"]:  # wydarzenie
        j = {"@context": "https://schema.org", "@type": "Event", "name": p["n"], "url": SITE + url_place(p, L),
             "startDate": _start(p), "endDate": p["end"] if p["end"] and p["end"] != p["d"] else _start(p),
             "eventStatus": "https://schema.org/EventScheduled", "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
             "location": {"@type": "Place", "name": street or p["t"], "address": addr},
             "description": p["s"][0 if L == "pl" else 1], "inLanguage": "en" if p["eng"] else "pl"}
        if img: j["image"] = img
        return j
    typ = CAT[k]["schema"]
    if typ == "Event": typ = "LocalBusiness"
    j = {"@context": "https://schema.org", "@type": typ, "name": p["n"], "url": SITE + url_place(p, L), "address": addr,
         "description": p["s"][0 if L == "pl" else 1]}
    if not p["approx"]: j["geo"] = {"@type": "GeoCoordinates", "latitude": p["lat"], "longitude": p["lng"]}
    if p["p"]: j["telephone"] = "+1 " + p["p"]
    same = [x for x in (p["w"], p.get("ig")) if x]
    if same: j["sameAs"] = same
    if img: j["image"] = img
    if p["v"]: j["knowsLanguage"] = ["pl"] + [x for x in p["lang"] if x != "pl"] if p["lang"] else ["pl", "en"]
    return j

from urllib.parse import quote as _q
SND = {"pl": {"h": "Znasz kogoś, komu się przyda? Wyślij 💌", "hs": "Wyślij znajomej:", "copy": "Kopiuj link", "done": "Skopiowano ✓", "more": "Więcej…"},
       "en": {"h": "Know someone who'd find this useful? Send it 💌", "hs": "Send to a friend:", "copy": "Copy link", "done": "Copied ✓", "more": "More…"}}

def send_html(L, url, text, small=False):
    """Przyciski „Wyślij znajomej”: WhatsApp, SMS, Messenger (tylko telefon), kopiuj link, systemowe udostępnianie."""
    s = SND[L]; full = url if url.startswith("http") else SITE + url
    msg = _q(f"{text} 👉 {full}")
    return (f'<div class="snd{" sm" if small else ""}" data-url="{e(full)}" data-t="{e(text)}"><p class="sndh">{s["hs"] if small else s["h"]}</p><div class="sndb">'
            f'<a class="wa" href="https://wa.me/?text={msg}" target="_blank" rel="noopener">WhatsApp</a>'
            f'<a class="sms" href="sms:?&amp;body={msg}">SMS</a>'
            f'<a class="msg" href="fb-messenger://share/?link={_q(full, safe="")}" hidden>Messenger</a>'
            f'<button type="button" class="js-copy" data-done="{s["done"]}">{s["copy"]}</button>'
            f'<button type="button" class="js-share" hidden>{s["more"]}</button></div></div>')

def share_block(L, url, title, sub=""):
    return send_html(L, url, f"{title} – {sub}" if sub else title)

import time as _t
VER=str(int(_t.time()))
def _bust(s):
    return re.sub(r'(/assets/[\w.-]+\.(?:css|js))(?=["\'])', r'\1?v='+VER, s)
def write(path, content):
    content=_bust(content)
    fp = os.path.join(OUT, path.strip("/"), "index.html") if not path.endswith(".html") else os.path.join(OUT, path.strip("/"))
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w").write(content)

# ---------- budowa ----------
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT + "/assets")
for f in os.listdir("static"): shutil.copy(os.path.join("static", f), os.path.join(OUT, "assets", f))

def mapdata(sub, L):
    return json.dumps([{"id": p["id"], "k": p["k"], "n": p["n"], "s": p["s"][0 if L=='pl' else 1], "a": p["a"], "t": p["t"], "p": p["p"],
                        "v": p["v"], "f": p["f"], "lat": p["lat"], "lng": p["lng"], "u": url_place(p, L), "g": gmaps(p)} for p in sub], ensure_ascii=False).replace("<", "\\u003c")

def ui_json(L):
    t = T[L]
    return json.dumps({"L": L, "cats": {k: {"n": v[L], "c": v["c"]} for k, v in CAT.items()}, "ok": t["ok"], "chk": t["chk"],
                       "gmaps": t["gmaps"], "none": t["none"], "all": t["all"], "allTowns": t["all_towns"],
                       "one": t["places"](1), "few": t["places"](2), "many": t["places"](5)}, ensure_ascii=False)

# ---------- tablica postów ----------
POSTS = [x for x in json.load(open("posts.json")) if x.get("until", "9999") >= TODAY]
POSTS.sort(key=lambda x: x.get("added", ""), reverse=True)
BT = {"pl": {"h": "Tablica", "sub": "Najnowsze posty od polskich usług i firm z okolicy", "add": "Dodaj swój post za darmo →", "all": "Wszystkie posty", "call": "Zadzwoń", "vid": "Obejrzyj filmik ↗", "more": "Więcej ↗", "path": "/tablica/",
            "inv1t": "Tu może być Twój post", "inv1": "Masz promocję, wolne terminy albo nowe zajęcia? Dodaj krótki post ze zdjęciem albo linkiem do filmiku. Za darmo.",
            "inv2t": "Robisz coś w domu?", "inv2": "Torty, szycie, makijaż, paznokcie, korepetycje, przebieranie się za Mikołaja. Pokaż się na Lingomap.",
            "page_d": "Posty, promocje i nowości od polskich usług, firm i zajęć dla dzieci w Twojej okolicy.", "until": "ważne do"},
      "en": {"h": "Board", "sub": "Latest posts from local Polish services and businesses", "add": "Add your post for free →", "all": "All posts", "call": "Call", "vid": "Watch video ↗", "more": "More ↗", "path": "/en/board/",
            "inv1t": "Your post could be here", "inv1": "Have a deal, open slots or new classes? Add a short post with a photo or a video link. Free.",
            "inv2t": "Offer something from home?", "inv2": "Cakes, sewing, makeup, nails, tutoring, Santa visits. Show your neighbors on Lingomap.",
            "page_d": "Posts, deals and news from Polish services, businesses and kids activities near you.", "until": "valid until"}}

def post_card(x, L, cls="pcard"):
    b = BT[L]
    img = x.get("img") or []
    media = f'<img src="/posts/{e(img[0])}" alt="{e(x["n"])}" loading="lazy">' if img else (f'<a class="vidbox" href="{e(x["vid"])}" target="_blank" rel="noopener"><span>▶</span></a>' if x.get("vid") else "")
    txt = x.get("txt_" + L) or x.get("txt_pl", "")
    acts = ""
    if x.get("tel"): acts += f'<a class="btn" href="tel:{re.sub(r"[^0-9+]", "", x["tel"])}">{b["call"]}</a>'
    if x.get("vid"): acts += f'<a class="btn" href="{e(x["vid"])}" target="_blank" rel="noopener">{b["vid"]}</a>'
    if x.get("link"): acts += f'<a class="btn" href="{e(x["link"])}" target="_blank" rel="noopener">{b["more"]}</a>'
    until = f'<span class="until">{b["until"]} {x["until"][8:10]}.{x["until"][5:7]}</span>' if x.get("until") else ""
    return f'<article class="{cls}">{media}<div class="pbody"><h3>{e(x["n"])}</h3><div class="meta">{e(x.get("t",""))} {until}</div><p>{lead_bold(e(txt))}</p><div class="acts">{acts}</div>{send_html(L, BT[L]["path"], x["n"], True)}</div></article>'

def invite_cards(L):
    b = BT[L]
    return (f'<article class="pcard invite"><div class="pbody"><h3>{b["inv1t"]}</h3><p>{b["inv1"]}</p><div class="acts"><a class="pill" href="{POST_FORM_URL}" target="_blank" rel="noopener">{b["add"]}</a></div></div></article>'
            f'<article class="pcard invite"><div class="pbody"><h3>{b["inv2t"]}</h3><p>{b["inv2"]}</p><div class="acts"><a class="pill" href="{FORM_URL}" target="_blank" rel="noopener">{"Dodaj się za darmo →" if L=="pl" else "Add yourself for free →"}</a></div></div></article>')

# ---------- market: produkty od sprzedających z domu (16.12.2026) ----------
MARKET_CSV = "https://docs.google.com/spreadsheets/d/e/2PACX-1vQFAyhdY0FO-HStR-kEjGIfRo1m1aVx1GtYAeBOxXkakBVFn1dKfB8I6NnmU3Sw0uJh2TKbFLUoSL8a/pub?gid=1708696396&single=true&output=csv"       # opublikowana zakładka „Publiczne” arkusza „Lingomap – Market” (CSV)
MARKET_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSeljVYEQg_RUVnCNfE0TMDbtLTVqSZrGizClV3J3dIiL6VAQA/viewform"  # formularz „Dodaj produkt”
MARKET = [x for x in (json.load(open("market.json")) if os.path.exists("market.json") else []) if x.get("until", "9999") >= TODAY]
MARKET.sort(key=lambda x: x.get("added", ""), reverse=True)
MCAT = [("food", "Torty i wypieki", "Cakes & baking"), ("craft", "Rękodzieło", "Handmade"), ("kids", "Dla dzieci", "For kids"),
        ("wear", "Ubrania i dodatki", "Clothing & accessories"), ("beauty", "Kosmetyki", "Beauty"), ("decor", "Dekoracje i dom", "Decor & home"), ("other", "Inne", "Other")]
MT = {"pl": {"h": "Market", "path": "/market/", "sub": "Rzeczy robione przez Polki z okolicy: torty, rękodzieło, dekoracje, ubranka. Kupujesz prosto od osoby, która to zrobiła.",
             "add": "Dodaj swój produkt za darmo →", "all": "Wszystko", "call": "Zadzwoń", "msg": "Napisz ↗", "who": "O sprzedającej →", "new": "Nowe w Markecie", "whole": "Cały Market →",
             "note": "Lingomap tylko łączy kupujących ze sprzedającymi. Płatność i odbiór ustalasz bezpośrednio ze sprzedającą.",
             "inv1t": "Tu może być Twój produkt", "inv1": "Pieczesz, szyjesz, robisz świece, biżuterię albo dekoracje? Dodaj zdjęcie, cenę i kontakt. Za darmo.",
             "inv2t": "Jak to działa?", "inv2": "1. Wypełniasz krótki formularz. 2. Sprawdzamy ogłoszenie. 3. Produkt jest na stronie przez 30 dni, potem możesz dodać go znowu.",
             "food": "Sprzedajesz jedzenie robione w domu? Sprawdź przepisy swojego stanu (cottage food).",
             "page_d": "Market Lingomap: torty, rękodzieło, dekoracje i inne rzeczy robione przez Polki z Twojej okolicy. Kupuj prosto od sprzedającej.",
             "ban": "Polki z okolicy sprzedają swoje wyroby: torty, rękodzieło, dekoracje",
             "hk": "Nowość · Market", "hh": "Robisz coś sama? Sprzedawaj tutaj.", "hsee": "Zobacz Market →",
             "hd": "Torty, rękodzieło, świece, ubranka, dekoracje. Dodaj zdjęcie, cenę i kontakt, a Twój produkt zobaczą Polki z okolicy. Dodanie jest darmowe i zajmuje 2 minuty. Kupujące piszą prosto do Ciebie."},
      "en": {"h": "Market", "path": "/en/market/", "sub": "Things made by local Polish women: cakes, handmade goods, decor, kids clothing. You buy straight from the maker.",
             "add": "Add your product for free →", "all": "All", "call": "Call", "msg": "Message ↗", "who": "About the seller →", "new": "New in the Market", "whole": "See the whole Market →",
             "note": "Lingomap only connects buyers and sellers. Payment and pickup are arranged directly with the seller.",
             "inv1t": "Your product could be here", "inv1": "Do you bake, sew, make candles, jewelry or decor? Add a photo, a price and your contact. Free.",
             "inv2t": "How does it work?", "inv2": "1. Fill in a short form. 2. We review the listing. 3. Your product stays on the site for 30 days, then you can add it again.",
             "food": "Selling home-made food? Check your state's cottage food rules.",
             "page_d": "Lingomap Market: cakes, handmade goods, decor and more made by Polish women near you. Buy straight from the seller.",
             "ban": "Local Polish women sell what they make: cakes, handmade goods, decor",
             "hk": "New · Market", "hh": "Make something yourself? Sell it here.", "hsee": "See the Market →",
             "hd": "Cakes, handmade goods, candles, kids clothing, decor. Add a photo, a price and your contact, and local Polish women will see your product. Listing is free and takes 2 minutes. Buyers message you directly."}}
MICON = "M6 8h12l-1 12H7L6 8zM9 8V6a3 3 0 0 1 6 0v2"
SELLERS = {L: {p["n"].strip().lower(): url_place(p, L) for p in places if not p["d"]} for L in ("pl", "en")}

def market_card(x, L):
    m = MT[L]; kl = {k: (a if L == "pl" else b) for k, a, b in MCAT}
    k = x.get("k") if x.get("k") in kl else "other"
    img = x.get("img") or []
    pic = f'<img src="/market-img/{e(img[0])}" alt="{e(x["n"])}" loading="lazy">' if img else n_svg(MICON, 46)
    price = f'<b class="price">{e(x["price"])}</b>' if x.get("price") else ""
    acts = ""
    if x.get("tel"): acts += f'<a class="btn" href="tel:{re.sub(r"[^0-9+]", "", x["tel"])}">{m["call"]}</a>'
    if x.get("link"): acts += f'<a class="btn" href="{e(x["link"])}" target="_blank" rel="noopener">{m["msg"]}</a>'
    su = SELLERS[L].get(x.get("seller", "").strip().lower())
    if su: acts += f'<a class="btn ghost" href="{su}">{m["who"]}</a>'
    who = " · ".join(v for v in (x.get("seller", ""), x.get("t", "")) if v)
    txt = x.get("txt_" + L) or x.get("txt_pl", "")
    return (f'<article class="mcard" data-k="{k}"><span class="mimg">{pic}{price}</span><div class="mbody"><span class="mk">{e(kl[k])}</span><h3>{e(x["n"])}</h3>'
            f'<p class="ms">{e(who)}</p><p>{e(txt)}</p><div class="acts">{acts}</div></div></article>')

def market_attrs(L, mx=0):
    cats = json.dumps([[k, a if L == "pl" else b, a, b] for k, a, b in MCAT], ensure_ascii=False)
    return (f'data-market data-csv="{MARKET_CSV}" data-l="{L}" data-cats="{e(cats)}" data-sellers="{e(json.dumps(SELLERS[L], ensure_ascii=False))}"'
            + (f' data-max="{mx}"' if mx else ""))

def market_invites(L):
    m = MT[L]
    return (f'<article class="mcard invite"><div class="mbody"><h3>{m["inv1t"]}</h3><p>{m["inv1"]}</p><div class="acts"><a class="pill" href="{MARKET_FORM_URL}" target="_blank" rel="noopener">{m["add"]}</a></div></div></article>'
            f'<article class="mcard invite"><div class="mbody"><h3>{m["inv2t"]}</h3><p>{m["inv2"]}</p><p class="small">{m["food"]}</p></div></article>')

def market_new(L):
    """Pasek „Nowe w Markecie” na Tablicy – ukryty, dopóki nie ma produktów."""
    m = MT[L]; items = "".join(market_card(x, L) for x in MARKET[:3])
    return (f'<section class="mnew" data-mwrap{"" if items else " hidden"}><div class="shead"><h2 class="h2">{m["new"]}</h2><a class="more" href="{m["path"]}">{m["whole"]}</a></div>'
            f'<div class="mgrid" {market_attrs(L, 3)}>{items}</div></section>')

sitemap = []  # (url, lastmod)
def sm(u, lm=None): sitemap.append((u, lm or TODAY))

# ---------- ikony ----------
NI = {"school": "M3 9l9-5 9 5-9 5-9-5zM7 11v5c3 2 7 2 10 0v-5",
      "kid": "M12 7a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5zM8 22l1.5-8M16 22l-1.5-8M6 10h12",
      "dom": "M3 11l9-7 9 7M5 10v10h14V10M10 20v-6h4v6",
      "fest": "M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7L12 3z",
      "doc": "M6 3v5a4 4 0 0 0 8 0V3M10 12v3a5 5 0 0 0 10 0v-2M20 11.5a1.5 1.5 0 1 0 0-.01",
      "sal": "M6 6a3 3 0 1 0 0 .01M6 18a3 3 0 1 0 0 .01M8.5 7.5 20 18M8.5 16.5 20 6",
      "shop": "M5 8h14l-1 12H6L5 8zM9 8V6a3 3 0 0 1 6 0v2",
      "tax": "M5 3h14v18H5zM8 7h8M8 11h8M8 15h5"}
NCATS = ["school", "kid", "dom", "fest", "doc", "sal", "shop", "tax"]  # „kid” i „dom” zostają mimo małej liczby wpisów (decyzja 1A)

def n_svg(d, s=30):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="#C5152F" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{d}"></path></svg>'

def n_img_for_event(p):
    if p["img"]: return "/zdjecia/" + p["img"][0]
    if not p["d"]: return ""
    for x in POSTS:
        if x.get("img") and (x["n"][:18].lower() in p["n"].lower() or p["n"][:18].lower() in x["n"].lower()):
            return "/posts/" + x["img"][0]
    return ""

def n_ev_icon(p):
    n = p["n"].lower()
    if p["k"] == "nye": return "nye"
    if any(w in n for w in ("kolęd", "koncert", "band", "rubik", "muzyk")): return "music"
    if p["k"] in ("kid", "school"): return p["k"]
    return "fest"

MN = {"pl": ['sty','lut','mar','kwi','maj','cze','lip','sie','wrz','paź','lis','gru'], "en": ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']}
DN = {"pl": ['Poniedziałek','Wtorek','Środa','Czwartek','Piątek','Sobota','Niedziela'], "en": ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']}

WKD = ("poniedziałek", "wtorek", "środa", "czwartek", "piątek", "sobota", "niedziela", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")

def post_is_dup(x):
    """Post z tablicy, który jest tym samym wydarzeniem co wpis na mapie – pokazujemy go raz (jako wydarzenie)."""
    n = x["n"][:18].lower()
    return any(p["d"] and (n in p["n"].lower() or p["n"][:18].lower() in x["n"].lower()) for p in places)

def board_notes(L):
    """Posty z tablicy bez daty wydarzenia (ogłoszenia, promocje) – na końcu listy na stronie głównej (Magda, 16.12)."""
    out = []
    for x in POSTS:
        if post_is_dup(x): continue
        txt = x.get("txt_" + L) or x.get("txt_pl", "")
        out.append({"n": x["n"], "t": x.get("t", ""), "x": txt, "u": x.get("link") or BT[L]["path"], "img": ("/posts/" + x["img"][0]) if x.get("img") else "",
                    "until": x.get("until", ""), "ev": txt.lower().startswith(WKD)})
    return out

def ev_rows_html(L, n=10):
    """Wydarzenia + tablica w jednej liście wg dat (Magda, 16.12). HTML dla Google/AI bez JS; JS dokłada posty z arkusza na żywo."""
    ev = sorted([p for p in places if p["d"] and (p["end"] or p["d"]) >= TODAY], key=lambda p: (max(p["d"], TODAY), p["tm"] or ""))[:n]
    out = ""
    for p in ev:
        d0 = max(p["d"], TODAY); y, m, d = map(int, d0.split("-"))
        img = n_img_for_event(p)
        th = f'<img src="{e(img)}" alt="" loading="lazy">' if img else n_svg(NI.get(n_ev_icon(p), NI["fest"]), 28)
        out += (f'<a class="ev" href="{url_place(p, L)}"><span class="dt"><b>{d}</b><small>{MN[L][m-1]}</small></span><span class="th">{th}</span>'
                f'<span class="nm"><b>{e(p["n"])}</b><span>{e(p["t"])}</span></span><span class="wh">{DN[L][date(y, m, d).weekday()]}{" · " + e(p["tm"]) if p["tm"] else ""}</span><span class="arr" aria-hidden="true">→</span></a>')
    for x in board_notes(L):
        th = f'<img src="{e(x["img"])}" alt="" loading="lazy">' if x["img"] else n_svg("M4 5h16v11H8l-4 4V5zM8 9h8M8 12h5", 28)
        until = (f'{"ważne do" if L=="pl" else "valid until"} {x["until"][8:10]}.{x["until"][5:7]}') if x["until"] else ""
        ext = ' target="_blank" rel="noopener"' if x["u"].startswith("http") else ""
        out += (f'<a class="ev note" href="{e(x["u"])}"{ext}><span class="dt"><small class="tb">{BT[L]["h"]}</small></span><span class="th">{th}</span>'
                f'<span class="nm"><b>{e(x["n"])}</b><span>{e(x["t"])}</span><span class="nx">{e(x["x"])}</span></span><span class="wh">{until}</span><span class="arr" aria-hidden="true">→</span></a>')
    return out

HT = {
 "pl": {"kick": "Polskie usługi · zajęcia · wydarzenia", "h1": "Tworzymy tę stronę <i>wspólnie.</i>",
        "lead": "Polecane przez Was polskie usługi, zajęcia dla dzieci i wydarzenia w Twojej okolicy. Dodaj swoje miejsce i polecaj innym.",
        "sq": "Czego szukasz?", "ph": "np. dentysta, tort, szkoła", "sbtn": "Szukaj", "stats": "{n} miejsc · {c} kategorii · nowe co tydzień", "open": "Otwórz mapę",
        "wk": "Wydarzenia i tablica", "tabs": ("Dziś", "Jutro", "Weekend", "Wkrótce"), "allev": "Wszystkie wydarzenia →", "evid": "wydarzenia", "catid": "kategorie",
        "allcat": "Wszystkie kategorie", "fkick": "Polskie firmy", "fh": "Wyróżnione", "allp": "Wszystkie miejsca →",
        "bdesc": "Promocje, wolne terminy i nowości od polskich usług z okolicy.", "addpost": "Dodaj swój post", "allposts": "Wszystkie posty →",
        "nlh": "Co w ten weekend?", "nld": "Raz w tygodniu krótki mail z polskimi wydarzeniami i zajęciami w okolicy.", "em": "Twój e-mail", "sub": "Zapisz się", "ok": "Dziękujemy! Do zobaczenia w skrzynce 💛",
        "sageh": "Robisz coś po polsku?", "sagebtn": "Dodaj firmę lub zajęcia →"},
 "en": {"kick": "Polish services · classes · events", "h1": "We build this site <i>together.</i>",
        "lead": "Polish services, kids activities and events near you, recommended by you. Add your place and recommend others.",
        "sq": "What are you looking for?", "ph": "e.g. dentist, cake, school", "sbtn": "Search", "stats": "{n} places · {c} categories · new every week", "open": "Open the map",
        "wk": "Events & board", "tabs": ("Today", "Tomorrow", "Weekend", "Coming up"), "allev": "All events →", "evid": "events", "catid": "categories",
        "allcat": "All categories", "fkick": "Polish businesses", "fh": "Featured", "allp": "All places →",
        "bdesc": "Deals, open slots and news from local Polish services.", "addpost": "Add your post", "allposts": "All posts →",
        "nlh": "What’s on this weekend?", "nld": "One short weekly email with Polish events and classes nearby.", "em": "Your email", "sub": "Sign up", "ok": "Thank you! See you in your inbox 💛",
        "sageh": "Do something in Polish?", "sagebtn": "Add business or classes →"},
}

def n_home(L):
    h = HT[L]
    ev = [{"n": p["n"], "t": p["t"], "u": url_place(p, L), "d": p["d"], "e": p["end"] or p["d"], "tm": p["tm"],
           "wk": [{"day": w["day"], "tm": w["tm"], "x": w["pl" if L == "pl" else "en"]} for w in p["wk"]], "img": n_img_for_event(p), "ic": n_ev_icon(p)}
          for p in places if p["d"] or p["wk"]]
    feat = [{"n": p["n"], "k": CAT[p["k"]][L], "t": p["t"], "u": url_place(p, L), "s": p["s"][0 if L == "pl" else 1], "a": where(p), "p": p["p"], "v": p["v"]} for p in places if p["f"]]
    mini = [[p["lng"], p["lat"], bool(p["f"])] for p in places]
    vis = [k for k in CAT if CNT[k] >= CAT_MIN]
    cats = "".join(f'<a href="{url_cat(k, L)}"><span class="cc">{n_svg(NI[k])}</span><span>{e(CAT[k][L])}</span></a>' for k in NCATS)
    allc = "".join(f'<a href="{url_cat(k, L)}">{e(CAT[k][L])}<small>{CNT[k]}</small></a>' for k in vis)
    posts = ""
    for x in POSTS[:3]:
        img = x.get("img") or []
        th = f'<img src="/posts/{e(img[0])}" alt="{e(x["n"])}" loading="lazy">' if img else n_svg("M4 5h16v11H8l-4 4V5zM8 9h8M8 12h5", 34)
        until = (f' · {"ważne do" if L=="pl" else "valid until"} {x["until"][8:10]}.{x["until"][5:7]}') if x.get("until") else ""
        acts = (f'<a href="tel:{re.sub(r"[^0-9+]", "", x["tel"])}">{"Zadzwoń" if L=="pl" else "Call"}</a>' if x.get("tel") else "") + (f'<a href="{e(x["link"])}" target="_blank" rel="noopener">{"Więcej" if L=="pl" else "More"} ↗</a>' if x.get("link") else "")
        pa = '<div class="pa">' + acts + '</div>' if acts else ""
        txt = x.get("txt_" + L) or x.get("txt_pl", "")
        posts += f'<article class="post"><span class="pth">{th}</span><div><span class="pm">{e(x.get("t",""))}{until}</span><h3>{e(x["n"])}</h3><p>{e(txt)}</p>{pa}{send_html(L, BT[L]["path"], x["n"], True)}</div></article>'
    left = max(0, 10 - sum(1 for p in places if p.get("f")))
    if L == "pl":
        sage_p = ("Nie musisz mieć dużej firmy. Pierwsze 10 firm dostaje 3 miesiące Wyróżnienia za darmo. " + ("Zostało jeszcze 1 miejsce." if left == 1 else f"Zostały jeszcze {left} miejsca." if left in (2, 3, 4) else f"Zostało jeszcze {left} miejsc.")) if left else "Nie musisz mieć dużej firmy. Wystarczy, że robisz usługę po polsku: torty, szycie, zajęcia, DJ albo Mikołaj."
    else:
        sage_p = ("You don’t need a big business. The first 10 businesses get 3 months of Featured listing for free. " + ("1 spot left." if left == 1 else f"{left} spots left.")) if left else "You don’t need a big business. It’s enough to offer a service in Polish: cakes, sewing, classes, DJing or Santa visits."
    banner = '<a class="xbanner" href="/swieta/"><span>🎄</span><b>Święta po polsku</b><em>Kolędowanie, koncerty, sklepy na Wigilię, msze po polsku</em><i>→</i></a>' if (L == "pl" and TODAY <= "2027-01-10") else ""
    tabs = "".join(f'<button role="tab" type="button" data-k="{k}">{n}</button>' for k, n in zip(("today", "tom", "wknd", "soon"), h["tabs"]))
    body = f"""<main>
<section class="wrap hero2">
  <div>
    <p class="kick">{h['kick']}</p>
    <h1>{h['h1']}</h1>
    <p class="lead">{h['lead']}</p>
    <form class="sbox" action="{MAPU[L]}" method="get" role="search"><label class="sr" for="hq">{h['sq']}</label><input id="hq" name="q" type="search" placeholder="{h['ph']}"><button class="pill" type="submit">{h['sbtn']}</button></form>
    <p class="stats">{h['stats'].format(n=len(places), c=len(vis))}</p>
  </div>
  <a class="archmap" href="{MAPU[L]}" aria-label="{h['open']}"><div id="mini" aria-hidden="true"></div><span class="ov"></span><span class="tag2">{h['open']} <span>→</span></span></a>
</section>
<section class="sand" id="{h['evid']}"><div class="wrap">
  {banner}
  <div class="shead"><h2 class="h2">{h['wk']}</h2>
    <a class="pill" href="{POST_FORM_URL}" target="_blank" rel="noopener">{h['addpost']}</a></div>
  <div id="evlist" data-csv="{POSTS_CSV}" data-board="{BT[L]['path']}">{ev_rows_html(L)}</div>
  <p class="evmore"><a class="more" href="{url_cat('fest', L)}">{h['allev']}</a><a class="more" href="{BT[L]['path']}">{h['allposts']}</a></p>
</div></section>
<section class="wrap catsec" id="{h['catid']}">
  <h2 class="h2">{h['sq']}</h2>
  <div class="cats">{cats}</div>
  <details class="allcats"><summary>{h['allcat']} ({len(vis)}) →</summary><div class="chipsn">{allc}</div></details>
</section>
<section class="wrap mhome"><div class="mhbox">
  <div><p class="kick">{MT[L]['hk']}</p><h2 class="h2">{MT[L]['hh']}</h2><p class="d">{MT[L]['hd']}</p></div>
  <div class="mha"><a class="pill" href="{MARKET_FORM_URL}" target="_blank" rel="noopener">{MT[L]['add']}</a><a class="more" href="{MT[L]['path']}">{MT[L]['hsee']}</a></div>
</div></section>
<section class="wrap featsec">
  <div class="shead" style="margin-bottom:36px"><div><p class="kick" style="margin-bottom:10px">{h['fkick']}</p><h2 class="h2">{h['fh']}</h2></div><a class="more" href="{MAPU[L]}">{h['allp']}</a></div>
  <div class="frow" id="featgrid" aria-label="{h['fh']}"></div>
</section>
<section class="wrap nlsec">
  {n_svg("M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1", 34)}
  <h2 class="h2" style="margin:16px 0 12px">{h['nlh']}</h2>
  <p class="d">{h['nld']}</p>
  <form class="nlform" data-ok="{h['ok']}"><label class="sr" for="nle">{h['em']}</label><input id="nle" type="email" required name="em" placeholder="{h['em']}"><button class="pill" type="submit">{h['sub']}</button></form>
</section>
<section class="sage"><div class="wrap"><div><h2>{h['sageh']}</h2><p>{sage_p}</p></div><a class="pill dark" href="{FORM_URL}" target="_blank" rel="noopener">{h['sagebtn']}</a></div></section>
</main>
<script id="evdata" type="application/json">{json.dumps(ev, ensure_ascii=False).replace("<", "\\u003c")}</script>
<script id="notedata" type="application/json">{json.dumps(board_notes(L), ensure_ascii=False).replace("<", "\\u003c")}</script>
<script id="featdata" type="application/json">{json.dumps(feat, ensure_ascii=False).replace("<", "\\u003c")}</script>
<script id="minidata" type="application/json">{json.dumps(mini)}</script>"""
    return body

def n_map(L):
    t = T[L]
    body = f"""<main>
<section class="wrap mhead"><h1>{'Mapa' if L=='pl' else 'Map'}</h1><p>{(f'{len(places)} polskich usług, zajęć i wydarzeń. Wyróżnione miejsca są na górze listy.' if L=='pl' else f'{len(places)} Polish-speaking services, classes and events. Featured places are at the top of the list.')}</p></section>
<section class="explore">
  <div class="mapbox"><div id="map" role="region" aria-label="{t['nav_map']}"></div><p class="note">{'Część pinezek jest orientacyjna, dokładny dojazd w Mapie Google przy każdym wpisie.' if L=='pl' else 'Some pins are approximate; use the Google Maps link on each listing for directions.'}</p></div>
  <div class="side">
    <input class="search" id="q" type="search" placeholder="{t['search']}" aria-label="{t['search']}">
    <div class="chips" id="chips"></div>
    <div class="row"><select id="town" aria-label="{t['all_towns']}"></select><label class="chk"><input type="checkbox" id="only"> {t['only']}</label><span class="count" id="count"></span></div>
    <div class="list" id="list">{''.join(card(p, L) for p in places)}</div>
    <button class="btn more" id="more" type="button" hidden>{'Pokaż więcej' if L=='pl' else 'Show more'}</button>
  </div>
</section>
</main>
<script id="data" type="application/json">{mapdata(places, L)}</script>
<script id="ui" type="application/json">{ui_json(L)}</script>"""
    return body

def near(p, n=3):
    import math
    if p["d"]: return []
    c = math.cos(math.radians(p["lat"]))
    cand = [q for q in places if q["id"] != p["id"] and not q["d"] and not is_priv(q)]
    cand.sort(key=lambda q: (q["lat"] - p["lat"]) ** 2 + ((q["lng"] - p["lng"]) * c) ** 2)
    return cand[:n]

for L in ("pl", "en"):
    t = T[L]; O = "en" if L == "pl" else "pl"
    # strona główna
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "Lingomap", "url": SITE + t["home"], "inLanguage": L, "description": t["tag"],
           "potentialAction": {"@type": "SearchAction", "target": SITE + MAPU[L] + "?q={search_term_string}", "query-input": "required name=search_term_string"}},
          {"@context": "https://schema.org", "@type": "Organization", "name": "Lingomap", "url": SITE + "/", "logo": SITE + "/assets/icon-512.png",
           "sameAs": ["https://www.instagram.com/lingomap.us/", "https://www.facebook.com/lingomap.us"]}]
    write(t["home"], page(L, t["title"], t["tag"], t["home"], n_home(L), T[O]["home"], json_ld=ld, nl=False))
    sm(t["home"])
    # mapa
    mt = "Mapa polskich usług i zajęć | Lingomap" if L == "pl" else "Map of Polish-speaking services | Lingomap"
    md = "Mapa polskojęzycznych usług, zajęć dla dzieci i wydarzeń w Twojej okolicy. Wyszukaj po nazwie, kategorii albo mieście." if L == "pl" else "Map of Polish-speaking services, kids activities and events near you. Search by name, category or town."
    write(MAPU[L], page(L, mt, md, MAPU[L], n_map(L), MAPU[O]))
    sm(MAPU[L])

    # podstrony miejsc
    for p in places:
        u = url_place(p, L)
        rows = [(t["category"], f'<a href="{url_cat(p["k"], L)}">{e(CAT[p["k"]][L])}</a>'),
                (t["address"], (f'{e(p["a"])}' + ('' if where(p) == p["a"] else ', ') if not is_priv(p) else e(p["a"]) + ', ') + (f'<a href="{url_town(p["t"], L)}">{e(p["t"])}</a>' if where(p) != p["a"] or is_priv(p) else '') + (f', {p["st"]} {p["zip"]}' if p.get("zip") else ''))]
        if p["d"]:
            y, m, d = map(int, p["d"].split("-"))
            wd = f'{DN[L][date(y, m, d).weekday()]}, {d} {MN[L][m-1]} {y}' + (f' – {int(p["end"][8:10])} {MN[L][int(p["end"][5:7])-1]}' if p["end"] and p["end"] != p["d"] else "") + (f' · {e(p["tm"])}' if p["tm"] else "")
            rows.insert(0, (("Kiedy" if L == "pl" else "When"), wd))
        if p["p"]: rows.append((t["phone"], f'<a href="tel:{re.sub(r"[^0-9+]", "", p["p"])}">{e(p["p"])}</a>'))
        if p.get("ig"): rows.append(("Instagram", f'<a href="{e(p["ig"])}" target="_blank" rel="noopener">@{e(p["ig"].rstrip("/").split("/")[-1])}</a>'))
        if p["w"]: rows.append((t["www"], f'<a href="{e(p["w"])}" target="_blank" rel="noopener">{e(re.sub(r"^https?://(www\\.)?", "", p["w"]).rstrip("/"))}</a>'))
        rows.append((t["langs"], f'<span class="tag {"ok" if p["v"] else "chk"}">{t["ok"] if p["v"] else t["chk"]}</span>'))
        if p["lic"]: rows.append(("Licencja" if L == "pl" else "License", e(p["lic"])))
        _other = [x for x in p["lang"] if x != ("pl" if L == "pl" else "en") and x in LANGN and x != "pl"]
        if _other: rows.append(("Obsługa także po" if L == "pl" else "Also served in", ", ".join(LANGN[x][0 if L == "pl" else 1] for x in _other)))
        if p["f"] and p["desc"]: rows.insert(0, (("O nas" if L=="pl" else "About"), e(p["desc"])))
        if p["f"] and p["hrs"]: rows.append((("Godziny / zajęcia" if L=="pl" else "Hours / classes"), e(p["hrs"])))
        if p["wk"]:
            dn = DN[L]
            rows.append((("Zajęcia co tydzień" if L == "pl" else "Weekly classes"), "<br>".join(f'{dn[w["day"]-1]} {e(w["tm"])} · {e(w["pl" if L=="pl" else "en"])}' for w in p["wk"])))
        if p["o"] and L == "pl" and not (p["f"] and p["hrs"]): rows.append((t["note"], e(p["o"])))
        rows.append((("Sprawdzone" if L == "pl" else "Checked"), CHECKED))
        notes = [t["src"]] + ([t["src_chk"]] if not p["v"] else []) + ([t["approx"]] if p["approx"] else []) + ([t["kids_note"]] if p["k"] in ("kid", "school") else []) + ([CAT_NOTE[p["k"]][0 if L=="pl" else 1]] if p["k"] in CAT_NOTE else []) + ([PRIV_NOTE[0 if L=="pl" else 1]] if is_priv(p) else [])
        title = f'{p["n"]}, {p["t"]} | Lingomap'
        if len(title) > 65: title = f'{p["n"]}, {p["t"]}'
        if len(title) > 65: title = p["n"][:64]
        desc = f'{p["s"][0 if L=="pl" else 1]}. {where(p)}. ' + (t["ok"].capitalize() + "." if p["v"] else "")
        claim = ""
        if not p["v"] and not p["d"] and not p["eng"]:
            claim = (f'<p class="claim">{"To Twoja firma? Potwierdź, że obsługujecie po polsku, i dodaj godziny oraz zdjęcia." if L=="pl" else "Is this your business? Confirm you serve clients in Polish and add hours and photos."} '
                     f'<a href="{FORM_URL}" target="_blank" rel="noopener">{"To moja firma – potwierdź →" if L=="pl" else "This is my business – confirm →"}</a></p>')
        nb = near(p)
        nearh = ""
        if nb:
            nearh = (f'<section class="near"><h2>{"W pobliżu po polsku" if L=="pl" else "Nearby, in Polish"}</h2><div class="nlist">' +
                     "".join(f'<a href="{url_place(q, L)}"><b>{e(q["n"])}</b><span>{e(CAT[q["k"]][L])} · {e(q["t"])}</span></a>' for q in nb) + '</div></section>')
        cr, cld = crumbs(L, [(p["t"], url_town(p["t"], L)), (CAT[p["k"]][L], url_cat(p["k"], L)), (p["n"], None)])
        gal = ('<div class="gallery">' + ''.join(f'<a href="/zdjecia/{e(i)}" target="_blank" rel="noopener"><img src="/zdjecia/{e(i)}" alt="{e(p["n"])}" loading="lazy"></a>' for i in p['img']) + '</div>') if p['f'] and p['img'] else ''
        body = f"""<main class="wrap pg" data-pid="{p['id']}">
  {cr}
  <div class="pgrid">
    <section class="pcardx{' feat-on' if p['f'] else ''}">{('<p class="starline">★ '+('Wyróżnione' if L=='pl' else 'Featured')+'</p>') if p['f'] else ''}{gal}<h1>{e(p['n'])}</h1><p class="sub">{e(p['s'][0 if L=='pl' else 1])}</p>
      <dl>{''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in rows)}</dl>
      <div class="acts big">{f'<a class="pill" href="tel:{re.sub(r"[^0-9+]", "", p["p"])}">{t["call"]}</a>' if p['p'] else ''}<a class="pill ghost" href="{gmaps(p)}" target="_blank" rel="noopener">{t['gmaps']} ↗</a></div>
      {claim}
      <div class="rate" data-rid="{p['id']}" data-l="{L}"><span class="rlab">{'Oceń' if L=='pl' else 'Rate'}:</span><span class="rstars">{''.join(f'<button type="button" data-v="{i}" aria-label="{i}">★</button>' for i in range(1,6))}</span><span class="ravg"></span></div>
      {share_block(L, u, p['n'], p['s'][0 if L=='pl' else 1])}
      <p class="small">{' '.join(notes)}</p><p class="small">{t['report']}</p>
    </section>
    <aside class="pside"><div id="map" class="small-map" data-lat="{p['lat']}" data-lng="{p['lng']}" data-c="#A9573A" aria-label="{t['nav_map']}"></div>{nearh}</aside>
  </div>
  <p class="back"><a class="more" href="{url_town(p['t'], L)}">{t['see_town']} {e(p['t'])} →</a></p>
</main>"""
        write(u, page(L, title, desc, u, body, url_place(p, O), json_ld=[json_ld_place(p, L), cld]))
        sm(u, p["added"] or None)

    # miasta
    for x in towns:
        sub = [p for p in places if p["t"] == x]; u = url_town(x, L)
        groups = "".join(f'<h2>{e(CAT[k][L])}</h2><div class="list">{"".join(card(p, L, False) for p in sub if p["k"]==k)}</div>' for k in CAT if any(p["k"]==k for p in sub))
        h1 = (f"Po polsku w {x}" if L == "pl" else f"Polish-speaking services in {x}")
        desc = (f"{t['places'](len(sub))} w {x}: " if L=="pl" else f"{t['places'](len(sub))} in {x}: ") + ", ".join(sorted({CAT[p['k']][L] for p in sub})) + "."
        cr, cld = crumbs(L, [(("Miasta" if L == "pl" else "Towns"), TOWNSU[L]), (x, None)])
        body = f"""<main class="wrap lst">{cr}
  <h1>{e(h1)}</h1><p class="sub">{e(desc)}</p>
  <div class="tgrid"><div>{groups}</div><div class="pmap"><div id="map" class="small-map multi" aria-label="{t['nav_map']}"></div></div></div></main>
<script id="data" type="application/json">{mapdata(sub, L)}</script>
<script id="ui" type="application/json">{ui_json(L)}</script>"""
        thin = len(sub) < MIN_INDEX
        write(u, page(L, f"{h1} | Lingomap", desc, u, body, url_town(x, O), noindex=thin,
                      json_ld=[{"@context": "https://schema.org", "@type": "ItemList", "name": h1, "itemListElement": [{"@type": "ListItem", "position": i+1, "url": SITE + url_place(p, L), "name": p["n"]} for i, p in enumerate(sub)]}, cld]))
        if not thin: sm(u)

    # lista miast
    tl = "".join(f'<a href="{url_town(x, L)}">{e(x)}<small>{TCNT[x]}</small></a>' for x in sorted(towns, key=lambda x: (-TCNT[x], x)))
    cr, cld = crumbs(L, [(("Miasta" if L == "pl" else "Towns"), None)])
    body = f"""<main class="wrap lst">{cr}<h1>{'Miasta' if L=='pl' else 'Towns'}</h1>
<p class="sub">{'Polskie usługi, zajęcia i wydarzenia według miasta. Liczba obok nazwy to liczba wpisów.' if L=='pl' else 'Polish-speaking services, classes and events by town. The number shows how many listings each town has.'}</p>
<div class="chipsn left">{tl}</div></main>"""
    write(TOWNSU[L], page(L, ("Miasta – polskie usługi według miasta | Lingomap" if L == "pl" else "Towns – Polish-speaking services by town | Lingomap"),
                          ("Polskie usługi, zajęcia dla dzieci i wydarzenia według miasta." if L == "pl" else "Polish-speaking services, kids activities and events by town."), TOWNSU[L], body, TOWNSU[O], json_ld=[cld]))
    sm(TOWNSU[L])

    # kategorie
    for k in CAT:
        sub = [p for p in places if p["k"] == k]
        if not sub and k not in INV: continue
        u = url_cat(k, L)
        if k in ("doc", "den", "law"): h1 = (f"{CAT[k]['pl']} mówiący po polsku" if L == "pl" else f"Polish-speaking {CAT[k]['en'].lower()}")
        else: h1 = (f"{CAT[k]['pl']}: po polsku" if L == "pl" else f"{CAT[k]['en']}, in Polish")
        groups = "".join(f'<h2>{e(x)}</h2><div class="list">{"".join(card(p, L, False) for p in sub if p["t"]==x and not p["f"])}</div>' for x in towns if any(p["t"]==x and not p["f"] for p in sub))
        fsub = [p for p in sub if p["f"]]
        if fsub: groups = f'<h2>{"Wyróżnione" if L=="pl" else "Featured"}</h2><div class="list">{"".join(card(p, L) for p in fsub)}</div>' + groups
        if not sub: groups = f'<p class="empty">{"Na razie nie ma tu jeszcze wpisów – bądź pierwszy!" if L == "pl" else "No listings yet – be the first!"}</p>'
        desc = (f"{t['places'](len(sub))}: " + ", ".join(sorted({p['t'] for p in sub})) + ".") if sub else ("Na razie nie ma tu jeszcze wpisów – bądź pierwszy!" if L == "pl" else "No listings yet – be the first!")
        intro_txt = SEO_INTRO.get(k, ("", ""))[0 if L == "pl" else 1]
        meta_desc = (intro_txt + " " + desc).strip() if intro_txt else desc
        seo_title = (f"{CAT[k]['pl']} mówiący po polsku" if k in ("doc", "den", "law") else f"{CAT[k]['pl']} po polsku") if L == "pl" else \
                    (f"Polish-speaking {CAT[k]['en'].lower()}" if k in ("doc", "den", "law") else f"{CAT[k]['en']} in Polish")
        cr, cld = crumbs(L, [(CAT[k][L], None)])
        inv = (f'<p class="invite">{INV[k][L]} <a href="{FORM_URL}" target="_blank" rel="noopener">{"Zgłoś się za darmo →" if L=="pl" else "Add yourself for free →"}</a></p>') if k in INV else ""
        note = ('<p class="catnote">' + e(CAT_NOTE[k][0 if L == 'pl' else 1]) + (('<br>' + e(PRIV_NOTE[0 if L == 'pl' else 1])) if k == 'senior' else '') + '</p>') if k in CAT_NOTE else ''
        body = f"""<main class="wrap lst">{cr}
  <h1>{e(h1)}</h1>{('<p class="intro">'+e(intro_txt)+'</p>') if intro_txt else ''}<p class="sub">{e(desc)}</p>{('<p class="small">'+t['kids_note']+'</p>') if k in ('kid','school') else ''}{note}{sc_filters(k, L, sub)}{inv}
  <div class="tgrid"><div>{groups}</div><div class="pmap">{'<div id="map" class="small-map multi" aria-label="'+t['nav_map']+'"></div>' if sub else ''}</div></div></main>
<script id="data" type="application/json">{mapdata(sub, L)}</script>
<script id="ui" type="application/json">{ui_json(L)}</script>"""
        thin = len(sub) < CAT_MIN
        write(u, page(L, f"{seo_title} | Lingomap", meta_desc, u, body, url_cat(k, O), noindex=thin,
                      json_ld=[{"@context": "https://schema.org", "@type": "ItemList", "name": seo_title, "itemListElement": [{"@type": "ListItem", "position": i+1, "url": SITE + url_place(p, L), "name": p["n"]} for i, p in enumerate(sub)]}, cld]))
        if not thin: sm(u)

    # dla firm (decyzja 7B: bez cen na razie)
    u = url_biz(L)
    left = max(0, 10 - sum(1 for p in places if p.get("f")))
    if L == "pl":
        leftt = ("Zostało jeszcze 1 miejsce." if left == 1 else f"Zostały jeszcze {left} miejsca." if left in (2, 3, 4) else f"Zostało jeszcze {left} miejsc.") if left else ""
        body = f"""<main class="wrap biz2">
  <h1>Twoja firma na mapie, w języku Twoich klientów</h1>
  <p class="lead">Polskojęzyczni klienci szukają usług w swoim języku. Wpis na Lingomap jest za darmo. Nie musisz mieć dużej firmy – wystarczy, że robisz usługę po polsku.</p>
  <div class="bgrid">
    <section class="bbox"><h2>Wpis za darmo</h2><ul><li>Nazwa, adres i telefon (kontakt jednym kliknięciem)</li><li>Pinezka na mapie i własna strona firmy</li><li>Języki, w których obsługujecie</li><li>Widoczność w Google i w czatach AI</li></ul></section>
    {('<section class="bbox hl"><h2>Pierwsze 10 firm – Wyróżnienie gratis</h2><p>Firmy, które zgłoszą się przez formularz (także te, które już są na mapie), dostają <b>3 miesiące Wyróżnienia za darmo</b>: na górze swojej kategorii, wyróżniona karta i pinezka, zdjęcia, godziny i opis.</p><p class="left">'+leftt+'</p></section>') if left else '<section class="bbox hl"><h2>Wyróżnienie</h2><p>Wszystkie 10 darmowych Wyróżnień dla pierwszych firm jest już rozdanych – dziękujemy! Wyróżniona firma jest na górze swojej kategorii, ma wyróżnioną kartę i pinezkę, zdjęcia, godziny i opis. Napisz do nas, jeśli chcesz być wyróżniona.</p></section>'}
  </div>
  <h2 class="h2s">Tak wygląda wyróżniona karta</h2>
  <div class="frow demo"><article class="fcard"><span class="fstar">★ Wyróżnione</span><span class="fk">Twoja kategoria</span><span class="fname"><b>Twoja firma</b></span><p class="fs">Krótko, czym się zajmujesz – np. torty na zamówienie, fizjoterapia, korepetycje.</p><p class="fa">Twoje miasto · <span class="fok">mówi po polsku</span></p><span class="fbtm"><span class="ftel">(000) 000-0000</span><span class="fgo">Zobacz →</span></span></article></div>
  <p class="cta2"><a class="pill" href="{FORM_URL}" target="_blank" rel="noopener">Dodaj firmę lub zajęcia →</a></p>
  <p class="small">Wyróżnione wpisy są zawsze wyraźnie oznaczone.</p>
</main>"""
    else:
        leftt = ("1 spot left." if left == 1 else f"{left} spots left.") if left else ""
        body = f"""<main class="wrap biz2">
  <h1>Your business on the map, in your clients’ language</h1>
  <p class="lead">Polish-speaking customers look for services in their own language. A Lingomap listing is free. You don’t need a big business – it’s enough to offer a service in Polish.</p>
  <div class="bgrid">
    <section class="bbox"><h2>Free listing</h2><ul><li>Name, address and phone (one-tap contact)</li><li>A pin on the map and your own listing page</li><li>The languages you serve clients in</li><li>Visible in Google and AI chats</li></ul></section>
    {('<section class="bbox hl"><h2>First 10 businesses – Featured for free</h2><p>Businesses that sign up through the form (including those already on the map) get <b>3 months of Featured listing for free</b>: top of their category, a highlighted card and pin, photos, hours and a description.</p><p class="left">'+leftt+'</p></section>') if left else '<section class="bbox hl"><h2>Featured listing</h2><p>All 10 free Featured spots for the first businesses are taken – thank you! A featured business sits at the top of its category with a highlighted card and pin, photos, hours and a description. Write to us if you’d like to be featured.</p></section>'}
  </div>
  <h2 class="h2s">What a featured card looks like</h2>
  <div class="frow demo"><article class="fcard"><span class="fstar">★ Featured</span><span class="fk">Your category</span><span class="fname"><b>Your business</b></span><p class="fs">A short line about what you do – e.g. custom cakes, physical therapy, tutoring.</p><p class="fa">Your town · <span class="fok">speaks Polish</span></p><span class="fbtm"><span class="ftel">(000) 000-0000</span><span class="fgo">View →</span></span></article></div>
  <p class="cta2"><a class="pill" href="{FORM_URL}" target="_blank" rel="noopener">Add business or classes →</a></p>
  <p class="small">Featured listings are always clearly marked.</p>
</main>"""
    write(u, page(L, ("Dla firm – dodaj firmę za darmo" if L=="pl" else "For businesses – get listed for free") + " | Lingomap", ("Dodaj swoją firmę na Lingomap za darmo. Pierwsze 10 firm dostaje 3 miesiące Wyróżnienia gratis." if L=="pl" else "List your business on Lingomap for free. The first 10 businesses get 3 months of Featured listing."), u, body, url_biz(O)))
    sm(u)

    # O nas / Kontakt / Prywatność (decyzja 8A, 16.12: podpisane „Magda”)
    u = ABOUT[L]
    if L == "pl":
        body = f"""<main class="wrap about">
<h1>O nas</h1>
<p class="lead">Lingomap prowadzi Magda, mama z okolicy. Chcemy, żeby polskie usługi, zajęcia dla dzieci i wydarzenia były w jednym miejscu i łatwo było je znaleźć – po polsku.</p>
<h2>Jak dodajemy miejsca</h2>
<ul><li>Miejsce trafia na mapę, gdy w publicznym źródle jest informacja o obsłudze po polsku albo gdy zgłosi je sam właściciel.</li>
<li>„Mówi po polsku” pokazujemy tylko wtedy, gdy jest to potwierdzone. Inne wpisy mają oznaczenie „do potwierdzenia”.</li>
<li>Wyróżnione wpisy są zawsze wyraźnie oznaczone.</li>
<li>Opisy firm to ich własne słowa – nie zmieniamy ich.</li></ul>
<h2 id="kontakt">Kontakt</h2>
<p>Masz pytanie, pomysł albo chcesz coś poprawić? Napisz do nas – odpowiadamy po polsku i po angielsku.</p>
<p class="cbtns"><a class="pill" href="mailto:lingomap.us@gmail.com?subject=Lingomap%20%E2%80%93%20wiadomo%C5%9B%C4%87%20ze%20strony">Napisz e-mail</a> <a class="pill ghost" href="https://m.me/lingomap.us" target="_blank" rel="noopener">Messenger</a> <a class="pill ghost" href="https://ig.me/m/lingomap.us" target="_blank" rel="noopener">Instagram</a></p>
<p class="cfh">Albo napisz tutaj:</p>
<form class="cform" data-ok="Dziękujemy! Wiadomość wysłana – odpiszemy najszybciej, jak się da 💛"><label class="sr" for="cfn">Imię</label><input id="cfn" name="n" type="text" autocomplete="name" placeholder="Imię" maxlength="80"><label class="sr" for="cfe">E-mail (żebyśmy mogli odpisać)</label><input id="cfe" name="e" type="email" autocomplete="email" required placeholder="E-mail (żebyśmy mogli odpisać)" maxlength="120"><label class="sr" for="cfm">Twoja wiadomość</label><textarea id="cfm" name="m" required rows="5" placeholder="Twoja wiadomość" maxlength="3000"></textarea><input name="hp" type="text" tabindex="-1" autocomplete="off" class="cfhp" aria-hidden="true"><button class="pill" type="submit">Wyślij wiadomość</button></form>
<p>E-mail: <a href="mailto:lingomap.us@gmail.com">lingomap.us@gmail.com</a><br>Instagram: <a href="https://www.instagram.com/lingomap.us/" target="_blank" rel="noopener">@lingomap.us</a> · Facebook: <a href="https://www.facebook.com/lingomap.us" target="_blank" rel="noopener">Lingomap</a></p>
<p>Coś się nie zgadza albo chcesz dodać swoją firmę? <a href="{FORM_URL}" target="_blank" rel="noopener">Wypełnij krótki formularz →</a></p>
<h2 id="prywatnosc">Prywatność</h2>
<ul><li>Strona nie wymaga logowania i nie wyświetla reklam.</li>
<li>Newsletter: jeśli się zapiszesz, Twój e-mail zapisujemy tylko po to, żeby wysyłać cotygodniowy mail. Wypisać się możesz w każdej chwili – wystarczy odpisać na maila.</li>
<li>Liczymy anonimowo kliknięcia w przyciski przy wpisach (np. „Zadzwoń”, „Mapa Google”), żeby wiedzieć, co jest przydatne. Nie zapisujemy przy tym danych osobowych.</li>
<li>Formularz kontaktowy: imię, e-mail i wiadomość trafiają tylko do nas i służą wyłącznie do odpowiedzi.</li>
<li>Twoja ocena gwiazdkowa jest zapamiętywana tylko w Twojej przeglądarce.</li>
<li>Mapa korzysta z OpenFreeMap i OpenStreetMap.</li></ul>
</main>"""
        ttl, dsc = "O nas, kontakt i prywatność | Lingomap", "Kto prowadzi Lingomap, jak dodajemy miejsca, kontakt i prywatność."
    else:
        body = f"""<main class="wrap about">
<h1>About us</h1>
<p class="lead">Lingomap is run by Magda, a local mom. We want Polish-speaking services, kids activities and events to be in one place and easy to find.</p>
<h2>How we add places</h2>
<ul><li>A place is added when a public source shows it serves clients in Polish, or when the owner submits it.</li>
<li>“Speaks Polish” is shown only when it is confirmed. Other listings are marked “to be confirmed”.</li>
<li>Featured listings are always clearly marked.</li>
<li>Business descriptions are the businesses’ own words – we don’t change them.</li></ul>
<h2 id="contact">Contact</h2>
<p>Have a question, an idea, or something to correct? Write to us – we reply in Polish and English.</p>
<p class="cbtns"><a class="pill" href="mailto:lingomap.us@gmail.com?subject=Lingomap%20%E2%80%93%20message%20from%20the%20site">Send an email</a> <a class="pill ghost" href="https://m.me/lingomap.us" target="_blank" rel="noopener">Messenger</a> <a class="pill ghost" href="https://ig.me/m/lingomap.us" target="_blank" rel="noopener">Instagram</a></p>
<p class="cfh">Or write here:</p>
<form class="cform" data-ok="Thank you! Message sent – we’ll reply as soon as we can 💛"><label class="sr" for="cfn">Name</label><input id="cfn" name="n" type="text" autocomplete="name" placeholder="Name" maxlength="80"><label class="sr" for="cfe">Email (so we can reply)</label><input id="cfe" name="e" type="email" autocomplete="email" required placeholder="Email (so we can reply)" maxlength="120"><label class="sr" for="cfm">Your message</label><textarea id="cfm" name="m" required rows="5" placeholder="Your message" maxlength="3000"></textarea><input name="hp" type="text" tabindex="-1" autocomplete="off" class="cfhp" aria-hidden="true"><button class="pill" type="submit">Send message</button></form>
<p>Email: <a href="mailto:lingomap.us@gmail.com">lingomap.us@gmail.com</a><br>Instagram: <a href="https://www.instagram.com/lingomap.us/" target="_blank" rel="noopener">@lingomap.us</a> · Facebook: <a href="https://www.facebook.com/lingomap.us" target="_blank" rel="noopener">Lingomap</a></p>
<p>Something wrong, or want to add your business? <a href="{FORM_URL}" target="_blank" rel="noopener">Fill in a short form →</a></p>
<h2 id="privacy">Privacy</h2>
<ul><li>No login and no ads.</li>
<li>Newsletter: if you sign up, we keep your email only to send the weekly email. Unsubscribe anytime by replying to it.</li>
<li>We anonymously count clicks on listing buttons (like “Call” or “Google Maps”) to see what is useful. No personal data is stored.</li>
<li>Contact form: your name, email and message go only to us and are used only to reply.</li>
<li>Your star rating is remembered only in your own browser.</li>
<li>The map uses OpenFreeMap and OpenStreetMap.</li></ul>
</main>"""
        ttl, dsc = "About, contact and privacy | Lingomap", "Who runs Lingomap, how places are added, contact and privacy."
    write(u, page(L, ttl, dsc, u, body, ABOUT[O], json_ld=[{"@context": "https://schema.org", "@type": "AboutPage", "name": ttl, "url": SITE + u}]))
    sm(u)

    # tablica
    b = BT[L]
    items = "".join(post_card(x, L) for x in POSTS)
    cr, cld = crumbs(L, [(b["h"], None)])
    body = f"""<main class="wrap lst">{cr}<h1>{b['h']}</h1><p class="sub">{b['sub']}</p><p><a class="pill" href="{POST_FORM_URL}" target="_blank" rel="noopener">{b['add']}</a></p>
<div class="pgridb" data-live="pcard" data-csv="{POSTS_CSV}" data-l="{L}">{items}{invite_cards(L)}</div>
{market_new(L)}</main>"""
    write(b["path"], page(L, f'{b["h"]} | Lingomap', b["page_d"], b["path"], body, BT[O]["path"], json_ld=[cld]))
    sm(b["path"])

    # market
    m = MT[L]
    cr, cld = crumbs(L, [(m["h"], None)])
    chips = f'<button type="button" class="on" data-k="">{m["all"]}</button>' + "".join(f'<button type="button" data-k="{k}" hidden>{e(a if L == "pl" else b)}</button>' for k, a, b in MCAT)
    body = f"""<main class="wrap lst">{cr}<h1>{m['h']}</h1><p class="sub">{m['sub']}</p><p><a class="pill" href="{MARKET_FORM_URL}" target="_blank" rel="noopener">{m['add']}</a></p>
<div class="chips mchips" id="mchips">{chips}</div>
<div class="mgrid" id="mgrid" {market_attrs(L)}>{"".join(market_card(x, L) for x in MARKET)}{market_invites(L)}</div>
<p class="small mnote">{m['note']}</p></main>"""
    write(m["path"], page(L, f'{m["h"]} – {"polskie wyroby z domu" if L == "pl" else "Polish home-made goods"} | Lingomap', m["page_d"], m["path"], body, MT[O]["path"], json_ld=[cld]))
    sm(m["path"])

# 404
write("/404.html", page("pl", "Nie znaleziono | Lingomap", "Nie ma takiej strony.", "/404.html",
      '<main class="wrap lst"><h1>Nie ma takiej strony</h1><p class="sub"><a class="more" href="/">Wróć na stronę główną</a> · <a class="more" href="/en/">Back to the home page</a></p></main>', "/en/", noindex=True))

# ---------- pliki dla AI, Google, telefonu ----------
open(f"{OUT}/places.json", "w").write(json.dumps({"name": "Lingomap", "updated": TODAY, "license": "Business contact data from public sources; please link back to lingomap.net",
     "places": [{"name": p["n"], "category": CAT[p["k"]]["en"], "address": p["a"], "town": p["t"], "state": p.get("st", "NJ"), "phone": p["p"] or None, "website": p["w"] or None,
                 "polish_confirmed": p["v"], "pin_approximate": p["approx"], "date": p["d"] or None, "url_pl": SITE + url_place(p, "pl"), "url_en": SITE + url_place(p, "en")} for p in places]}, ensure_ascii=False, indent=1))

llms = [f"# Lingomap\n\n> Lingomap ({SITE}) is a bilingual (Polish/English) guide to Polish-speaking doctors, dentists, physical therapists, Polish stores, services, Polish Saturday schools, kids activities and Polish community events across the United States, growing city by city and state by state.\n",
        f"Data is collected from public sources and marked as 'speaks Polish' only when a public source confirms it; other entries are marked 'to be confirmed'. Last update: {TODAY}.\n",
        "## Data\n", f"- [All places as JSON]({SITE}/places.json): name, category, address, phone, whether Polish is confirmed\n",
        "\n## Upcoming events\n"] + [f"- [{p['n']}]({SITE}{url_place(p, 'en')}): {p['d']}{(' ' + p['tm']) if p['tm'] else ''}, {p['t']}\n" for p in sorted(places, key=lambda p: p['d']) if p['d'] and (p['end'] or p['d']) >= TODAY] + \
       ["\n## Towns\n"] + [f"- [{x}]({SITE}{url_town(x, 'en')})\n" for x in towns] + ["\n## Categories\n"] + \
       [f"- [{v['en']}]({SITE}{url_cat(k, 'en')})\n" for k, v in CAT.items() if any(p['k']==k for p in places)] + ["\n## Places\n"] + \
       [f"- [{p['n']}]({SITE}{url_place(p, 'en')}): {p['s'][1]}, {p['t']}{' (speaks Polish)' if p['v'] else ' (Polish to be confirmed)'}\n" for p in places if not p['d']]
open(f"{OUT}/llms.txt", "w").write("".join(llms))
# --- strona podglądu wariantów mapy (nie w sitemap) ---
_blk=open("mapy_block.js").read()
_html="""<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Warianty mapy | Lingomap</title><link rel="stylesheet" href="/assets/maplibre-gl.css">
<style>body{margin:0;font:16px/1.5 Inter,system-ui,sans-serif;background:#faf7f2;color:#3a3330}h1{font:600 26px Georgia,serif;margin:18px 16px 4px}p{margin:0 16px 14px;color:#6b625c}
.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px;padding:0 16px 30px}.v{background:#fff;border:1px solid #e3d6c3;border-radius:14px;overflow:hidden}
.v h2{font:600 18px Georgia,serif;margin:0;padding:10px 14px}.m{height:380px}.v a{display:block;padding:8px 14px 12px;color:#9a7440;font-weight:600;text-decoration:none}
.pin{width:14px;height:14px;border-radius:50%;border:2px solid #fff;box-shadow:0 1px 3px rgba(0,0,0,.35)}</style></head><body>
<h1>Warianty mapy</h1><p>Wybierz literę A, B, C albo D. Mapę można przesuwać i przybliżać.</p><div class="g" id="g"></div>
<script src="/assets/maplibre-gl.js"></script><script>
"""+_blk+r"""
const pts=[[-74.1638,40.8584,'#e07b8a'],[-74.1179,40.8601,'#7fa8d9'],[-74.1235,40.8807,'#d9a0d6'],[-74.1335,40.8576,'#f0b47a'],[-74.2449,40.6340,'#e6a1b8'],[-74.1146,40.8726,'#e5cf6e'],[-74.1501,40.8810,'#8fc49b']];
Object.keys(PAL).forEach(k=>{const d=document.createElement('div');d.className='v';d.innerHTML='<h2>'+k.toUpperCase()+' · '+PAL[k].n+'</h2><div class="m" id="m'+k+'"></div><a href="/?mapa='+k+'">Zobacz na całej stronie →</a>';document.getElementById('g').appendChild(d);
 const g=new maplibregl.Map({container:'m'+k,style:'https://tiles.openfreemap.org/styles/liberty',center:[-74.14,40.84],zoom:11.3,attributionControl:{compact:true}});
 let done=false;const run=()=>{if(done)return;done=true;tune(g,k)};
 g.on('styledata',()=>{if(g.isStyleLoaded())run()});g.on('load',run);
 pts.forEach(p=>{const e=document.createElement('div');e.className='pin';e.style.background=p[2];new maplibregl.Marker({element:e}).setLngLat([p[0],p[1]]).addTo(g)})});
</script></body></html>"""
write("/mapy/", _html)

# --- podgląd mapy 3D (nie w sitemap) ---
_pts3=json.dumps([[p["lng"],p["lat"],CAT[p["k"]]["c"],p["n"],CAT[p["k"]]["pl"],p["t"],url_place(p,"pl"),bool(p["f"])] for p in places],ensure_ascii=False).replace("<","\\u003c")
_html3="""<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Mapa – style | Lingomap</title><link rel="stylesheet" href="/assets/maplibre-gl.css">
<style>html,body{margin:0;height:100%;font:15px/1.45 Inter,system-ui,sans-serif;background:#f4f1e8}#m{position:absolute;inset:0}
.bar{position:absolute;top:14px;left:14px;z-index:2;background:rgba(255,255,255,.95);border-radius:16px;padding:14px 16px;box-shadow:0 8px 28px rgba(20,30,60,.16);max-width:360px}
.bar b{display:block;font:600 19px Georgia,serif;color:#1f2a44}.bar small{display:block;color:#5a6272;font-size:12.5px;margin:2px 0 6px}
.bar .row{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.bar button{font:inherit;font-size:13px;font-weight:600;border:0;background:#eef1f6;border-radius:999px;padding:7px 12px;cursor:pointer;color:#1f2a44}
.bar button.on{background:#1f2a44;color:#fff}
.pin{width:28px;height:36px;cursor:pointer;filter:drop-shadow(0 5px 5px rgba(0,0,0,.35));transition:transform .15s}.pin:hover{transform:translateY(-4px) scale(1.12)}
.maplibregl-popup-content{border-radius:12px;padding:12px 14px;font:14px/1.4 Inter,system-ui,sans-serif}.maplibregl-popup-content a{color:#1f2a44;font-weight:700;text-decoration:none}</style></head><body>
<div id="m"></div><div class="bar"><b>Mapa – style do wyboru</b><small>Prawy przycisk myszy albo dwa palce: obracanie i pochylanie.</small>
<div class="row" id="st"></div><div class="row"><button id="b1">Z góry</button><button id="b2">3D</button><button id="b3">Clifton z bliska</button></div></div>
<script src="/assets/maplibre-gl.js"></script><script>
const PTS="""+_pts3+r""";
const S={
 noc:{n:'1 · Granatowa nocna',bg:'#121a2c',land:'#162036',park:'#18283a',water:'#0b1322',road:'#2a3856',major:'#3b4d74',mw:'#8a7346',casing:'#121a2c',lab:'#d3dbea',halo:'#121a2c',bld:'#22304d',bldTop:'#2c3c5e',pin:'#c9a46a',dot:'#121a2c',bar:'#c9a46a'},
 jasna:{n:'2 · Minimalistyczna jasna',bg:'#f7f7f5',land:'#f3f3f0',park:'#e7efe1',water:'#d3e4f1',road:'#ffffff',major:'#ffffff',mw:'#fbe7c0',casing:'#e2e2de',lab:'#4f5664',halo:'#ffffff',bld:'#ebebe8',bldTop:'#f1f1ee',pin:'#1f2a44',dot:'#c9a46a'},
 makieta:{n:'3 · Biała makieta 3D',bg:'#efede8',land:'#ecebe6',park:'#e2e7d9',water:'#cddbe7',road:'#fbfaf8',major:'#ffffff',mw:'#ffffff',casing:'#dedbd3',lab:'#3e4555',halo:'#ffffff',bld:'#ffffff',bldTop:'#ffffff',pin:'#1f2a44',dot:'#c9a46a',light:true},
 boho:{n:'5 · Boho modern',bg:'#f1e9dc',land:'#efe5d6',park:'#d9dcc4',water:'#bfd0cf',road:'#fbf6ee',major:'#f7efe2',mw:'#e8c9a8',casing:'#e3d6c2',lab:'#5b4636',halo:'#fbf6ee',bld:'#e8dccb',bldTop:'#efe5d6',pin:'#c4704f',dot:'#fbf6ee'},
 architekt:{n:'4 · Rysunek architekta',bg:'#f6f0e4',land:'#f6f0e4',park:'#f6f0e4',water:'#e4e9e6',road:'#1f2a44',major:'#1f2a44',mw:'#1f2a44',casing:'#f6f0e4',lab:'#1f2a44',halo:'#f6f0e4',bld:'#f6f0e4',bldTop:'#f6f0e4',pin:'#1f2a44',dot:'#f6f0e4',flat:true}
};
let cur=(location.search.match(/[?&]styl=(\w+)/)||[])[1];if(!S[cur])cur='jasna';
const g=new maplibregl.Map({container:'m',style:'https://tiles.openfreemap.org/styles/liberty',center:[-74.14,40.86],zoom:9.6,pitch:0,bearing:0,maxPitch:75,attributionControl:{compact:true}});
g.addControl(new maplibregl.NavigationControl({visualizePitch:true}),'top-right');
const pinSvg=(c,d)=>'<svg viewBox="0 0 30 38" width="28" height="36"><path d="M15 1C7.3 1 1 7.1 1 14.7 1 25 15 37 15 37s14-12 14-22.3C29 7.1 22.7 1 15 1z" fill="'+c+'" stroke="#fff" stroke-width="1.6"/><circle cx="15" cy="14.5" r="5.4" fill="'+d+'"/></svg>';
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const pins=[];
function apply(k){const C=S[k];cur=k;
 (g.getStyle().layers||[]).forEach(l=>{const id=l.id,sl=l['source-layer'];const P=(a,v)=>{try{g.setPaintProperty(id,a,v)}catch(e){}};const V=v=>{try{g.setLayoutProperty(id,'visibility',v)}catch(e){}};
  if(sl==='poi'||sl==='housenumber'||sl==='aerodrome_label'||sl==='mountain_peak'||/shield/.test(id))return V('none');
  if(l.type==='background')P('background-color',C.bg);
  if(l.type==='fill'){P('fill-pattern',undefined);P('fill-outline-color','rgba(0,0,0,0)');
   if(sl==='water')P('fill-color',C.water);else if(sl==='building')P('fill-color',C.bld);
   else if(sl==='park'||/wood|grass|forest|park|scrub|wetland/.test(id))P('fill-color',C.park);else P('fill-color',C.land)}
  if(l.type==='line'){
   if(sl==='waterway')P('line-color',C.water);
   else if(sl==='transportation'){const cs=/casing/.test(id);P('line-color',cs?C.casing:(/motorway|trunk/.test(id)?C.mw:(/primary|secondary|major/.test(id)?C.major:C.road)));
     if(C.flat)P('line-opacity',/motorway|trunk|primary|secondary|major/.test(id)?0.85:0.35);else P('line-opacity',1)}
   else if(sl==='boundary')P('line-color',C.casing)}
  if(l.type==='fill-extrusion'){V(C.flat?'none':'visible');P('fill-extrusion-color',C.light?['interpolate',['linear'],['get','render_height'],0,'#ffffff',60,'#f7f6f2']:C.bld);P('fill-extrusion-opacity',C.light?1:0.95)}
  if(l.type==='symbol'){P('text-color',C.lab);P('text-halo-color',C.halo);P('text-halo-width',1.4);P('icon-opacity',0)}
 });
 try{g.setLight(C.light?{anchor:'viewport',color:'#ffffff',intensity:0.55,position:[1.4,200,35]}:{anchor:'viewport',color:'#ffffff',intensity:0.3,position:[1.15,210,30]})}catch(e){}
 try{g.setSky(k==='noc'?{'sky-color':'#0b1322','horizon-color':'#1f2a44','fog-color':'#121a2c','sky-horizon-blend':0.5,'horizon-fog-blend':0.5,'fog-ground-blend':0.3}:{'sky-color':'#dfe9f3','horizon-color':C.bg,'fog-color':C.bg,'sky-horizon-blend':0.6,'horizon-fog-blend':0.6,'fog-ground-blend':0.3})}catch(e){}
 pins.forEach(o=>o.el.innerHTML=pinSvg(o.f?(k==='noc'?'#e6c88f':'#c9a46a'):C.pin,o.f&&k!=='noc'?'#ffffff':C.dot));
 document.querySelectorAll('#st button').forEach(b=>b.classList.toggle('on',b.dataset.k===k));
 history.replaceState(null,'','?styl='+k);
}
Object.keys(S).forEach(k=>{const b=document.createElement('button');b.textContent=S[k].n;b.dataset.k=k;b.onclick=()=>{apply(k);if(k==='makieta'&&g.getZoom()<13.5)g.flyTo({center:[-74.1418,40.8602],zoom:15.6,pitch:62,bearing:-28,duration:2200});if(k==='architekt')g.easeTo({pitch:35,duration:900})};document.getElementById('st').appendChild(b)});
g.on('load',()=>{
 PTS.forEach(p=>{const e=document.createElement('div');e.className='pin';pins.push({el:e,f:p[7]});
  new maplibregl.Marker({element:e,anchor:'bottom'}).setLngLat([p[0],p[1]]).setPopup(new maplibregl.Popup({offset:30}).setHTML('<a href="'+p[6]+'">'+esc(p[3])+'</a><br><small>'+esc(p[4])+' · '+esc(p[5])+'</small>')).addTo(g)});
 apply(cur);
 g.flyTo({center:[-74.135,40.865],zoom:11.6,pitch:cur==='architekt'?35:58,bearing:-18,duration:3500,essential:true});
});
document.getElementById('b1').onclick=()=>g.easeTo({pitch:0,bearing:0,zoom:10.8,duration:1200});
document.getElementById('b2').onclick=()=>g.easeTo({center:[-74.135,40.865],pitch:58,bearing:-18,zoom:11.6,duration:1200});
document.getElementById('b3').onclick=()=>g.flyTo({center:[-74.1418,40.8602],zoom:16.2,pitch:65,bearing:-30,duration:2500});
</script></body></html>"""
write("/mapy/3d/", _html3)

# --- ŚWIĘTA PO POLSKU (/swieta/) – tylko PL ---
def n_swieta():
    KW = ("kolęd", "święt", "świąt", "holiday", "christmas", "santa", "kiermasz", "rubik", "candyland", "smile")
    ev = sorted([p for p in places if p["d"] and "2026-12-01" <= p["d"] <= "2027-01-10" and (p["k"] == "nye" or any(w in (p["n"] + " " + p["s"][0]).lower() for w in KW))],
                key=lambda p: (p["d"], p["tm"] or ""))
    rows = ""
    for p in ev:
        y, m, d = map(int, p["d"].split("-"))
        img = n_img_for_event(p)
        th = f'<img src="{e(img)}" alt="" loading="lazy">' if img else n_svg({"nye": "M8 3h8l-1 7a3 3 0 0 1-6 0L8 3zM12 13v7M8 21h8", "music": "M9 18V5l12-2v13M9 18a3 3 0 1 1-6 0 3 3 0 0 1 6 0zM21 16a3 3 0 1 1-6 0 3 3 0 0 1 6 0z"}.get(n_ev_icon(p), NI["fest"]), 28)
        en = " · po angielsku" if p.get("eng") else ""
        rows += (f'<a class="ev" data-e="{p["end"] or p["d"]}" href="{url_place(p, "pl")}"><span class="dt"><b>{d}</b><small>{MN["pl"][m-1]}</small></span><span class="th">{th}</span>'
                 f'<span class="nm"><b>{e(p["n"])}</b><span>{e(p["t"])}{en}</span></span><span class="wh">{DN["pl"][date(y, m, d).weekday()]}{" · " + e(p["tm"]) if p["tm"] else ""}</span><span class="arr" aria-hidden="true">→</span></a>')
    def items(sel):
        out = ""
        for p in sel:
            tel = f'<a class="xtel" href="tel:{re.sub(r"[^0-9+]", "", p["p"])}">{e(p["p"])}</a>' if p["p"] else ""
            out += f'<article class="xit"><a class="xn" href="{url_place(p, "pl")}"><b>{e(p["n"])}</b></a><p class="xs">{e(p["s"][0])}</p><p class="xa">{e(where(p))}</p>{tel}</article>'
        return out
    shops = sorted([p for p in places if p["k"] in ("shop", "cake") or (p["k"] == "food" and "pierog" in (p["n"] + p["s"][0]).lower())], key=lambda p: (p["t"], p["n"]))
    churches = sorted([p for p in places if p["k"] == "church"], key=lambda p: (p["t"], p["n"]))
    return f"""<main class="xmas">
<section class="wrap mhead xhero">
  <p class="kick">Grudzień 2026 · Boże Narodzenie</p>
  <h1>Święta <i>po polsku</i></h1>
  <p class="lead">Kolędowanie, koncerty, polskie sklepy na Wigilię i msze po polsku w Twojej okolicy – wszystko w jednym miejscu.</p>
  <p class="xjump"><a href="#koledy">Kolędy i koncerty</a><a href="#wigilia">Na wigilijny stół</a><a href="#msze">Msze po polsku</a></p>
</section>
<section class="sand" id="koledy"><div class="wrap">
  <h2 class="h2">Kolędowanie, koncerty i Sylwester</h2>
  <div id="xev">{rows}</div>
  <p class="evnone" id="xnone" hidden>Wszystkie świąteczne wydarzenia już się odbyły – do zobaczenia za rok!</p>
</div></section>
<section class="wrap xsec" id="wigilia">
  <h2 class="h2">Na wigilijny stół</h2>
  <p class="bdesc">Polskie delikatesy, piekarnie i pierogi. Przed świętami warto zadzwonić wcześniej i zapytać o zamówienia.</p>
  <div class="xgrid">{items(shops)}</div>
</section>
<section class="sand" id="msze"><div class="wrap xsec0">
  <h2 class="h2">Msze po polsku</h2>
  <p class="bdesc">Polskie parafie na mapie. Godziny Pasterki i mszy świątecznych sprawdź w swojej parafii.</p>
  <div class="xgrid">{items(churches)}</div>
</div></section>
<section class="wrap xsec" style="padding-top:56px;padding-bottom:56px">{send_html("pl", "/swieta/", "Święta po polsku – kolędowanie, koncerty, sklepy na Wigilię i msze po polsku")}</section>
<section class="sage"><div class="wrap"><div><h2>Znasz polskie wydarzenie świąteczne?</h2><p>Kolędowanie, opłatek, jasełka, kiermasz? Daj znać – dodamy je na mapę i na tę stronę.</p></div><a class="pill dark" href="{POST_FORM_URL}" target="_blank" rel="noopener">Dodaj wydarzenie →</a></div></section>
</main>
<script>(function(){{var t=new Date(),s=t.getFullYear()+'-'+('0'+(t.getMonth()+1)).slice(-2)+'-'+('0'+t.getDate()).slice(-2),n=0;document.querySelectorAll('#xev .ev').forEach(function(a){{if(a.dataset.e<s)a.remove();else n++}});if(!n)document.getElementById('xnone').hidden=false}})();</script>"""

write("/swieta/", page("pl", "Święta po polsku – kolędowanie, koncerty, sklepy na Wigilię | Lingomap",
      "Polskie kolędowanie, koncerty świąteczne, Sylwester, polskie delikatesy i piekarnie na Wigilię oraz msze po polsku w Twojej okolicy.",
      "/swieta/", n_swieta(), "/en/", alt_ok=False, nl=False))
sm("/swieta/")

if os.path.isdir("place_img"): shutil.copytree("place_img", os.path.join(OUT, "zdjecia"), dirs_exist_ok=True)
if os.path.isdir("social_img"): shutil.copytree("social_img", os.path.join(OUT, "social"), dirs_exist_ok=True)
if os.path.isdir("posts_img"): shutil.copytree("posts_img", os.path.join(OUT, "posts"), dirs_exist_ok=True)
if os.path.isdir("market_img"): shutil.copytree("market_img", os.path.join(OUT, "market-img"), dirs_exist_ok=True)

open(f"{OUT}/_redirects", "w").write("/nowa/ / 301\n/nowa/mapa/ /mapa/ 301\n"
    "/miejsce/steel-associates-kancelaria-imigracyjna-steelniepeka/ /miejsce/steel-associates-a-professional-law-corporation/ 301\n"
    "/en/place/steel-associates-kancelaria-imigracyjna-steelniepeka/ /en/place/steel-associates-a-professional-law-corporation/ 301\n")
open(f"{OUT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
open(f"{OUT}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
     "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{lm}</lastmod></url>\n" for u, lm in sitemap) + "</urlset>\n")
open(f"{OUT}/manifest.webmanifest", "w").write(json.dumps({"name": "Lingomap", "short_name": "Lingomap", "start_url": "/", "display": "standalone",
     "background_color": "#FEFCF9", "theme_color": "#FEFCF9", "lang": "pl",
     "icons": [{"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png"},
               {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, indent=1))
open(f"{OUT}/sw.js", "w").write("""const C='lingomap-v11';
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(['/','/en/'].map(u=>new Request(u,{cache:'reload'})))))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
 if(r.mode==='navigate'){e.respondWith(fetch(r).then(res=>{const cp=res.clone();caches.open(C).then(c=>c.put(r,cp));return res}).catch(()=>caches.match(r).then(m=>m||caches.match('/'))));return}
 e.respondWith(fetch(r).then(res=>{const cp=res.clone();caches.open(C).then(c=>c.put(r,cp));return res}).catch(()=>caches.match(r,{ignoreSearch:true})))});
""")
open(f"{OUT}/_headers", "w").write("/assets/*\n  Cache-Control: public, max-age=2592000\n/zdjecia/*\n  Cache-Control: public, max-age=604800\n/posts/*\n  Cache-Control: public, max-age=604800\n/social/*\n  Access-Control-Allow-Origin: *\n/sw.js\n  Cache-Control: no-cache\n")
print(len(places), "miejsc,", len(sitemap), "stron w sitemap")
