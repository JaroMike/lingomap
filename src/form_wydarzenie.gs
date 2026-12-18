// Lingomap – formularz „Dodaj wydarzenie” + arkusz z zakładką „Publiczne” (18.12.2026).
// Uruchamiać TYLKO RAZ (projekt Apps Script na lingomap.us) – drugie uruchomienie utworzy drugi formularz.
// utworzWydarzenia(): wynik (ID formularza, arkusza, gid) jest w logu.
// Pytanie z plakatem (File upload) dodaje się ręcznie w edytorze formularza – Apps Script tego nie potrafi.
function utworzWydarzenia() {
  var form = FormApp.create('Lingomap – dodaj wydarzenie');
  form.setTitle('Lingomap – dodaj wydarzenie / add an event')
    .setDescription('Organizujesz albo znasz polskie wydarzenie: koncert, festyn, kiermasz, bal, kolędowanie, spotkanie dla dzieci? Dodaj je na lingomap.net – za darmo. Każde zgłoszenie sprawdzamy przed publikacją.\n\n' +
      'Do you organize or know of a Polish community event: a concert, festival, fair, ball, kids meetup? Add it to lingomap.net – free. We review every submission before it goes live.')
    .setConfirmationMessage('Dziękujemy! Sprawdzimy zgłoszenie i dodamy wydarzenie na lingomap.net. / Thank you! We will review your submission and add the event to lingomap.net.')
    .setAllowResponseEdits(false);

  form.addTextItem().setTitle('Nazwa wydarzenia / Event name').setHelpText('Np. Kiermasz świąteczny w Polskiej Szkole, Koncert kolęd').setRequired(true);
  form.addDateItem().setTitle('Data / Date').setRequired(true);
  form.addTextItem().setTitle('Godzina / Time').setHelpText('Np. 18:00 albo 10:00–14:00 / e.g. 6:00 PM or 10 AM–2 PM');
  form.addDateItem().setTitle('Data zakończenia / End date').setHelpText('Tylko gdy wydarzenie trwa dłużej niż jeden dzień. / Only if the event lasts more than one day.');
  form.addTextItem().setTitle('Miejsce / Venue').setHelpText('Nazwa miejsca, np. sala parafialna, szkoła, klub. / Name of the place, e.g. parish hall, school, club.').setRequired(true);
  form.addTextItem().setTitle('Adres / Address').setHelpText('Ulica i numer – żebyśmy mogli postawić pinezkę na mapie. / Street and number, so we can put a pin on the map.').setRequired(true);
  form.addTextItem().setTitle('Miasto i stan / Town and state').setHelpText('Np. Clifton, NJ').setRequired(true);
  form.addParagraphTextItem().setTitle('Opis / Description').setHelpText('Krótko: co będzie się działo, dla kogo, kto występuje. / Short: what is happening, who it is for, who performs.').setRequired(true);
  form.addTextItem().setTitle('Bilety, cena / Tickets, price').setHelpText('Np. wstęp wolny, $20, bilety pod numerem… / e.g. free entry, $20, tickets at…');
  form.addMultipleChoiceItem().setTitle('Język wydarzenia / Event language')
    .setChoiceValues(['Po polsku / In Polish', 'Po polsku i angielsku / Polish and English', 'Po angielsku / In English']).setRequired(true);
  form.addTextItem().setTitle('Organizator / Organizer').setHelpText('Np. nazwa szkoły, parafii, klubu, firmy. / e.g. school, parish, club or business name.');
  form.addTextItem().setTitle('Telefon / Phone').setHelpText('Opcjonalnie – będzie widoczny na stronie. / Optional – shown on the site.');
  form.addTextItem().setTitle('Link do wydarzenia lub plakatu / Link to the event or poster').setHelpText('Facebook, Instagram, strona z biletami. / Facebook, Instagram, ticket page.');
  form.addTextItem().setTitle('E-mail').setHelpText('Tylko do kontaktu z Lingomap – nie publikujemy. / Only for contact with Lingomap – never published.')
    .setValidation(FormApp.createTextValidation().requireTextIsEmail().build()).setRequired(true);
  form.addCheckboxItem().setTitle('Zgoda / Consent').setChoiceValues([
    'Podane informacje są prawdziwe i zgadzam się na publikację wydarzenia (z plakatem, jeśli go dodaję) na lingomap.net oraz w mediach społecznościowych Lingomap. / The information is true and I agree to publish this event (with the poster, if I add one) on lingomap.net and on Lingomap social media.'])
    .setRequired(true);

  var ss = SpreadsheetApp.create('Lingomap – wydarzenia');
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
  // więc pytanie z plakatem dodane później też zadziała.
  var pub = ss.insertSheet('Publiczne');
  var cols = [['czas', 'Timestamp', 'd'], ['nazwa', 'Nazwa wydarzenia*', ''], ['data', 'Data / Date*', 'd'], ['godzina', 'Godzina*', ''], ['koniec', 'Data zako*', 'd'],
    ['miejsce', 'Miejsce*', ''], ['adres', 'Adres*', ''], ['miasto', 'Miasto*', ''], ['opis', 'Opis*', ''], ['bilety', 'Bilety*', ''], ['jezyk', 'J?zyk*', ''],
    ['organizator', 'Organizator*', ''], ['telefon', 'Telefon*', ''], ['link', 'Link do*', ''], ['plakat', 'Plakat*', '']];
  pub.getRange(1, 1, 1, cols.length).setValues([cols.map(function (c) { return c[0]; })]);
  cols.forEach(function (c, i) {
    var col = 'INDEX(Odpowiedzi!$A:$Z,0,MATCH("' + c[1] + '",Odpowiedzi!$1:$1,0))';
    var val = c[2] == 'd' ? 'IF(' + col + '="","",TEXT(' + col + ',"yyyy-mm-dd"))' : col;
    pub.getRange(2, i + 1).setFormula('=IFERROR(ARRAYFORMULA(FILTER(' + val + ',LOWER(TRIM(Odpowiedzi!$A:$A))="tak")),"")');
  });
  Logger.log(JSON.stringify({ formId: form.getId(), formUrl: form.getPublishedUrl(), editUrl: form.getEditUrl(), sheetId: ss.getId(), pubGid: pub.getSheetId() }));
}

// Po dodaniu pytania z plakatem: folder z plikami formularza → „każdy z linkiem – wyświetlanie”, żeby plakaty było widać na stronie.
function udostepnijPlakatyWydarzen() {
  var it = DriveApp.searchFolders('title contains "dodaj wydarzenie" and title contains "File responses"');
  var n = 0;
  while (it.hasNext()) { var f = it.next(); f.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW); n++; Logger.log(f.getName() + ' ' + f.getUrl()); }
  Logger.log('Udostępnione foldery: ' + n);
}
