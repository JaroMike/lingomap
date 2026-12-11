function utworzFormularzLingomap() {
  var form = FormApp.create('Lingomap – dodaj firmę, zajęcia lub wydarzenie');
  form.setDescription(
    'Dodaj swoją firmę, zajęcia dla dzieci i rodzin albo wydarzenie do mapy lingomap.net – za darmo.\n' +
    'Add your business, classes or event to lingomap.net – free.\n\n' +
    'Każde zgłoszenie sprawdzamy przed publikacją. Możesz też wysłać aktualizację istniejącego wpisu (np. nowe godziny zajęć).'
  );
  form.setCollectEmail(false);
  form.setLimitOneResponsePerUser(false);
  form.setAllowResponseEdits(false);
  form.setProgressBar(false);
  form.setConfirmationMessage(
    'Dziękujemy! Sprawdzimy zgłoszenie i dodamy je na lingomap.net, zwykle w ciągu kilku dni. 💛\n' +
    'Thank you! We will review it and add it to lingomap.net, usually within a few days.'
  );

  form.addMultipleChoiceItem()
    .setTitle('Rodzaj zgłoszenia / Type of submission')
    .setChoiceValues(['Nowy wpis / New listing', 'Aktualizacja istniejącego wpisu / Update existing listing'])
    .setRequired(true);

  form.addTextItem().setTitle('Nazwa firmy, zajęć lub wydarzenia / Name').setRequired(true);

  form.addListItem()
    .setTitle('Kategoria / Category')
    .setChoiceValues([
      'Zajęcia dla dzieci i rodzin / Kids & family activities',
      'Festiwale i wydarzenia / Festivals & events',
      'Lekarze / Doctors', 'Dentyści / Dentists', 'Fizjoterapia / Physical therapy',
      'Salony (fryzjer, kosmetyka, paznokcie) / Salons',
      'Sklepy i delikatesy / Stores & delis', 'Restauracje i piekarnie / Restaurants & bakeries',
      'Prawnicy / Lawyers', 'Księgowość i podatki / Accounting & taxes',
      'Banki i unie kredytowe / Banks & credit unions', 'Biura podróży i paczki / Travel & parcels',
      'Mechanicy / Auto repair', 'Parafie / Parishes', 'Zakłady pogrzebowe / Funeral homes',
      'Inne usługi / Other services'
    ])
    .setRequired(true);

  form.addParagraphTextItem()
    .setTitle('Krótki opis / Short description')
    .setHelpText('Np. specjalizacja, rodzaj zajęć, wiek dzieci, co oferujecie. / E.g. specialty, type of class, kids\' ages.');

  form.addTextItem().setTitle('Adres (ulica i numer) / Street address').setRequired(true);
  form.addTextItem().setTitle('Miasto / Town').setRequired(true);
  form.addTextItem().setTitle('Telefon do firmy / Business phone')
    .setHelpText('Będzie widoczny na mapie. / Shown on the map.');
  form.addTextItem().setTitle('Strona www, Facebook lub Instagram / Website or social media');
  form.addTextItem().setTitle('Link do zapisów lub rezerwacji / Booking or sign-up link');

  var email = form.addTextItem()
    .setTitle('E-mail do kontaktu z nami / Contact e-mail')
    .setHelpText('Nie publikujemy go. Użyjemy go tylko, żeby potwierdzić wpis i przypominać o aktualizacji godzin. / Not published.')
    .setRequired(true);
  email.setValidation(FormApp.createTextValidation().requireTextIsEmail().build());

  form.addCheckboxItem()
    .setTitle('W jakich językach obsługujecie? / Languages spoken')
    .setChoiceValues(['Polski / Polish', 'Angielski / English', 'Ukraiński / Ukrainian', 'Hiszpański / Spanish'])
    .showOtherOption(true)
    .setRequired(true);

  form.addParagraphTextItem()
    .setTitle('Godziny otwarcia / Opening hours')
    .setHelpText('Np. pon–pt 9–17, sob 9–13. / E.g. Mon–Fri 9–5.');

  form.addParagraphTextItem()
    .setTitle('Harmonogram zajęć / Class schedule')
    .setHelpText('Każde zajęcia w osobnej linii: dzień, godzina, nazwa, wiek, cena. Np. „Sobota 10:00–11:00, balet, 4–6 lat, $20”. / One class per line: day, time, name, ages, price.');

  form.addDateItem()
    .setTitle('Data wydarzenia (tylko festiwale i wydarzenia) / Event date (events only)');
  form.addTextItem()
    .setTitle('Godzina wydarzenia / Event time')
    .setHelpText('Np. 12:00–18:00');

  form.addCheckboxItem()
    .setTitle('Potwierdzenie / Confirmation')
    .setChoiceValues([
      'Jestem właścicielem/właścicielką lub mam zgodę na dodanie tego wpisu, a podane informacje są prawdziwe. / I own or am authorized to list this business, and the info is accurate.',
      'Zgadzam się na publikację danych firmy (bez e-maila kontaktowego) na lingomap.net. / I agree to publish the business details (except the contact e-mail).'
    ])
    .setRequired(true)
    .setValidation(FormApp.createCheckboxValidation().requireSelectExactly(2).setHelpText('Zaznacz oba pola. / Please tick both.').build());

  var sheet = SpreadsheetApp.create('Lingomap – zgłoszenia');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, sheet.getId());

  Logger.log('FORM_URL ' + form.getPublishedUrl());
  Logger.log('EDIT_URL ' + form.getEditUrl());
  Logger.log('SHEET_URL ' + sheet.getUrl());
}
