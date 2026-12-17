// Lingomap – formularz kontaktowy (uruchomione 16.12.2026 wieczorem, projekt Apps Script na lingomap.us). NIE uruchamiać ponownie.
// Formularz: 1nTj08kiY97xQVVUYdpNAQ8iFTiiNgVJE08jBRs4VOX8 · arkusz „Lingomap – kontakt”: 1EPUWlg3WjXmvqb_jpcSELxPpFryoDPWIuiec7MRV-CU
// Pola (entry): imię 758321976, e-mail 335746922, wiadomość 250023461, strona 1989436681. Strona wysyła je z /o-nas/#kontakt (static/app.js, KF).
function utworzKontakt() {
  var form = FormApp.create('Lingomap – kontakt');
  form.setTitle('Lingomap – kontakt / contact').setDescription('Wiadomości z formularza na lingomap.net/o-nas/#kontakt').setConfirmationMessage('Dziękujemy! / Thank you!');
  var a = form.addTextItem().setTitle('Imię / Name');
  var b = form.addTextItem().setTitle('E-mail');
  var c = form.addParagraphTextItem().setTitle('Wiadomość / Message').setRequired(true);
  var d = form.addTextItem().setTitle('Strona / Page');
  var ss = SpreadsheetApp.create('Lingomap – kontakt');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
}
