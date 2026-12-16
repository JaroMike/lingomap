// Lingomap – Market: formularz „Dodaj produkt” + arkusz z zakładką „Publiczne” (16.12.2026).
// Uruchomione 16.12.2026 (projekt Apps Script na lingomap.us). NIE uruchamiać ponownie – utworzy drugi formularz.
// Formularz: 1POGzzQZK2etRyKFyzuVUPa5B8DUfb_JyoMMIIQ5XFGU · arkusz: 1rchgjrMSl5_q8JOUeHSUPlpHLKJDGksAhah0EUXN3h4 (zakładka Publiczne gid 1708696396).
// utworzMarket(): Wynik (ID formularza, arkusza, gid) jest w logu.
// Pytanie ze zdjęciem (File upload) dodaje się ręcznie w edytorze formularza – Apps Script tego nie potrafi.
function utworzMarket() {
  var form = FormApp.create('Lingomap – Market: dodaj produkt');
  form.setTitle('Lingomap Market – dodaj swój produkt / add your product')
    .setDescription('Robisz coś sama i sprzedajesz? Dodaj produkt na lingomap.net/market – za darmo. Ogłoszenie sprawdzamy przed publikacją; jest na stronie 30 dni, potem możesz dodać je znowu.\n\n' +
      'Do you make and sell something yourself? Add your product to lingomap.net/market – free. We review each listing; it stays on the site for 30 days.')
    .setConfirmationMessage('Dziękujemy! Sprawdzimy ogłoszenie i dodamy je na lingomap.net/market. / Thank you! We will review your listing and add it to lingomap.net/market.')
    .setAllowResponseEdits(false);

  form.addTextItem().setTitle('Nazwa produktu / Product name').setHelpText('Np. Tort urodzinowy, Świece sojowe, Szydełkowy kocyk').setRequired(true);
  form.addListItem().setTitle('Kategoria / Category').setChoiceValues([
    'Torty i wypieki / Cakes & baking', 'Rękodzieło / Handmade', 'Dla dzieci / For kids', 'Ubrania i dodatki / Clothing & accessories',
    'Kosmetyki / Beauty', 'Dekoracje i dom / Decor & home', 'Inne / Other']).setRequired(true);
  form.addTextItem().setTitle('Cena / Price').setHelpText('Np. $25 albo „od $40” / e.g. $25 or "from $40"').setRequired(true);
  form.addParagraphTextItem().setTitle('Opis / Description').setHelpText('Krótko: co to jest, rozmiar, z czego zrobione, odbiór czy wysyłka. / Short: what it is, size, materials, pickup or shipping.').setRequired(true);
  form.addTextItem().setTitle('Twoje imię lub nazwa / Your name or brand').setHelpText('Tak pokażemy Cię przy produkcie. / Shown next to the product.').setRequired(true);
  form.addTextItem().setTitle('Miasto / Town').setHelpText('Np. Clifton, NJ').setRequired(true);
  form.addTextItem().setTitle('Telefon / Phone').setHelpText('Opcjonalnie – będzie widoczny na stronie. / Optional – shown on the site.');
  form.addTextItem().setTitle('Link do Instagrama, Facebooka lub strony / Instagram, Facebook or website link').setHelpText('Tu kupujący do Ciebie napiszą. Podaj telefon albo link. / Buyers will message you here. Give a phone or a link.');
  form.addDateItem().setTitle('Ważne do / Valid until').setHelpText('Opcjonalnie. Bez daty ogłoszenie jest na stronie 30 dni. / Optional. Without a date the listing stays 30 days.');
  form.addTextItem().setTitle('E-mail').setHelpText('Tylko do kontaktu z Lingomap – nie publikujemy. / Only for contact with Lingomap – never published.')
    .setValidation(FormApp.createTextValidation().requireTextIsEmail().build()).setRequired(true);
  form.addCheckboxItem().setTitle('Zgoda / Consent').setChoiceValues([
    'Sprzedaję własne produkty i zgadzam się na publikację ogłoszenia na lingomap.net. Sprzedaż odbywa się bezpośrednio między mną a kupującym. / I sell my own products and agree to publish this listing on lingomap.net. Sales happen directly between me and the buyer.'])
    .setRequired(true);

  var ss = SpreadsheetApp.create('Lingomap – Market');
  ss.setSpreadsheetLocale('en_US');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
  SpreadsheetApp.flush();
  ss = SpreadsheetApp.openById(ss.getId());
  var rs = ss.getSheets().filter(function (s) { return s.getFormUrl(); })[0];
  rs.setName('Odpowiedzi');
  rs.insertColumnBefore(1);
  rs.getRange(1, 1).setValue('Pokaż (wpisz tak)');
  rs.setFrozenRows(1);
  ss.getSheets().forEach(function (s) { if (!s.getFormUrl()) ss.deleteSheet(s); });

  // Zakładka publiczna: tylko wiersze z „tak”, tylko pola publiczne (bez e-maila). Kolumny szukane po nagłówku,
  // więc pytanie ze zdjęciem dodane później też zadziała.
  var pub = ss.insertSheet('Publiczne');
  var cols = [['czas', 'Timestamp', 'd'], ['nazwa', 'Nazwa produktu*', ''], ['kategoria', 'Kategoria*', ''], ['cena', 'Cena*', ''], ['opis', 'Opis*', ''],
    ['zdjecie', 'Zdj*', ''], ['sprzedajaca', 'Twoje imi*', ''], ['miasto', 'Miasto*', ''], ['telefon', 'Telefon*', ''], ['link', 'Link do*', ''], ['do', 'Wa?ne do*', 'd']];
  pub.getRange(1, 1, 1, cols.length).setValues([cols.map(function (c) { return c[0]; })]);
  cols.forEach(function (c, i) {
    var col = 'INDEX(Odpowiedzi!$A:$Z,0,MATCH("' + c[1] + '",Odpowiedzi!$1:$1,0))';
    var val = c[2] == 'd' ? 'IF(' + col + '="","",TEXT(' + col + ',"yyyy-mm-dd"))' : col;
    pub.getRange(2, i + 1).setFormula('=IFERROR(ARRAYFORMULA(FILTER(' + val + ',LOWER(TRIM(Odpowiedzi!$A:$A))="tak")),"")');
  });
  Logger.log(JSON.stringify({ formId: form.getId(), formUrl: form.getPublishedUrl(), editUrl: form.getEditUrl(), sheetId: ss.getId(), pubGid: pub.getSheetId() }));
}

// Po dodaniu pytania ze zdjęciem: folder z plikami formularza → „każdy z linkiem – wyświetlanie”, żeby zdjęcia były widać na stronie.
function udostepnijZdjeciaMarket() {
  var it = DriveApp.searchFolders('title contains "Market" and title contains "File responses"');
  var n = 0;
  while (it.hasNext()) { var f = it.next(); f.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW); n++; Logger.log(f.getName() + ' ' + f.getUrl()); }
  Logger.log('Udostępnione foldery: ' + n);
}
