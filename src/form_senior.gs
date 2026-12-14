// Lingomap – formularz „Dodaj firmę”: kategoria „Opieka nad seniorami” + osobna sekcja z polami tylko dla tej kategorii (14.12.2026).
// Uruchomić raz: dodajSekcjeSeniorzy(). Bezpieczne do ponownego uruchomienia (nie dubluje sekcji).
function dodajSekcjeSeniorzy() {
  var form = FormApp.openById('1WWDfNGPli1gtmNEd0NzIVVlhV4cMXTFG9Qzevh9S_6Q');
  var SENIOR = 'Opieka nad seniorami / Senior care';
  var TITLE = 'Opieka nad seniorami / Senior care – szczegóły';

  var items = form.getItems();
  for (var i = 0; i < items.length; i++) {
    if (items[i].getType() == FormApp.ItemType.PAGE_BREAK && items[i].getTitle() == TITLE) {
      Logger.log('Sekcja już istnieje – nic nie zmieniam.'); return;
    }
  }

  // 1. Nowa sekcja na końcu formularza
  var page = form.addPageBreakItem().setTitle(TITLE).setHelpText(
    'Wpisujemy tylko firmy (agencje i placówki), nie pojedyncze opiekunki. / We list companies and facilities only, not individual caregivers.');

  form.addCheckboxItem().setTitle('Rodzaj opieki / Type of care')
    .setChoiceValues(['Opieka domowa / Home care', 'Assisted living', 'Dom opieki / Nursing home',
      'Opieka nad osobami z demencją / Memory care', 'Dzienne centrum dla seniorów / Adult day care'])
    .setRequired(true);

  form.addCheckboxItem().setTitle('Języki personelu / Staff languages')
    .setChoiceValues(['Polski / Polish', 'Ukraiński / Ukrainian', 'Rosyjski / Russian', 'Angielski / English'])
    .showOtherOption(true).setRequired(true);

  form.addMultipleChoiceItem().setTitle('Czy polski personel jest zawsze dostępny? / Is Polish-speaking staff always available?')
    .setChoiceValues(['Tak / Yes', 'Na życzenie / On request', 'Zależy od grafiku / Depends on schedule'])
    .setRequired(true);

  form.addTextItem().setTitle('Stan / State').setHelpText('Np. NJ, NY, PA, IL').setRequired(true);

  form.addCheckboxItem().setTitle('Obsługiwane hrabstwa / Counties served')
    .setHelpText('Spoza tej listy (także w innych stanach)? Wpisz w „Inne”. / Not listed (incl. other states)? Use "Other".')
    .setChoiceValues(['Passaic', 'Bergen', 'Essex', 'Hudson', 'Morris'])
    .showOtherOption(true).setRequired(true);

  form.addCheckboxItem().setTitle('Tryb opieki / Care schedule')
    .setChoiceValues(['Na godziny / Hourly', 'Całodobowa / 24-hour', 'Live-in'])
    .setRequired(true);

  form.addCheckboxItem().setTitle('Płatności / Payment')
    .setChoiceValues(['Prywatnie / Private pay', 'Medicaid', 'Medicare', 'Ubezpieczenie long-term care / Long-term care insurance'])
    .setRequired(true);

  form.addTextItem().setTitle('Numer licencji (dla agencji opieki domowej) / License number (home care agencies)')
    .setHelpText('Będzie widoczny przy wpisie na lingomap.net. / Shown on your listing.');

  form.addCheckboxItem().setTitle('Oświadczenie / Statement')
    .setChoiceValues(['Potwierdzam, że podane informacje są prawdziwe. / I confirm the information provided is true.'])
    .setRequired(true);

  // 2. Kategoria: nowa opcja + przejścia (seniorzy → nowa sekcja, reszta → wyślij formularz)
  var cat = null;
  items = form.getItems();
  for (var j = 0; j < items.length; j++) {
    if (items[j].getTitle().indexOf('Kategoria') == 0) { cat = items[j]; break; }
  }
  if (!cat) throw new Error('Nie znaleziono pytania „Kategoria”');
  var list = cat.getType() == FormApp.ItemType.LIST ? cat.asListItem() : cat.asMultipleChoiceItem();
  var vals = list.getChoices().map(function (c) { return c.getValue(); });
  if (vals.indexOf(SENIOR) < 0) vals.push(SENIOR);
  list.setChoices(vals.map(function (v) {
    return v == SENIOR ? list.createChoice(v, page) : list.createChoice(v, FormApp.PageNavigationType.SUBMIT);
  }));
  Logger.log('Gotowe. Opcje kategorii: ' + vals.length);
}
