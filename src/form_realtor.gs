// Lingomap – formularz „Dodaj firmę”: opcja „Agent nieruchomości / Real estate agent” (14.12.2026).
// Zachowuje przejścia wszystkich istniejących opcji; nowa opcja → wyślij formularz.
function dodajAgentaNieruchomosci() {
  var form = FormApp.openById('1WWDfNGPli1gtmNEd0NzIVVlhV4cMXTFG9Qzevh9S_6Q');
  var NEW = 'Agent nieruchomości / Real estate agent';
  var cat = form.getItems().filter(function (it) { return it.getTitle().indexOf('Kategoria') == 0; })[0].asListItem();
  var old = cat.getChoices();
  if (old.some(function (c) { return c.getValue() == NEW; })) { Logger.log('Opcja już jest.'); return; }
  var out = [], added = false;
  old.forEach(function (c) {
    var v = c.getValue();
    if (!added && v.indexOf('Opieka nad seniorami') == 0) { out.push(cat.createChoice(NEW, FormApp.PageNavigationType.SUBMIT)); added = true; }
    var g = c.getGotoPage();
    out.push(g ? cat.createChoice(v, g) : cat.createChoice(v, c.getPageNavigationType() || FormApp.PageNavigationType.SUBMIT));
  });
  if (!added) out.push(cat.createChoice(NEW, FormApp.PageNavigationType.SUBMIT));
  cat.setChoices(out);
  cat.getChoices().forEach(function (c) { Logger.log(c.getValue().slice(0, 40) + ' -> ' + (c.getGotoPage() ? c.getGotoPage().getTitle() : c.getPageNavigationType())); });
}
