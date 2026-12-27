// Ссылка «назад» в шапке памятки и частых вопросов ведёт туда, откуда пришли:
// из тура - обратно в этот тур, из частых вопросов - в частые вопросы, иначе - «Все поездки».
(function () {
  var a = document.querySelector('a.back'), key = 'kt-back';
  if (!a) return;
  var tours = { 'iceland2027summer': 1, 'iceland2027sep': 1 };
  var from = '', saved = '';
  try { var u = new URL(document.referrer); if (u.origin === location.origin) from = u.pathname.replace(/^\/|(index\.html)?\/?$/g, ''); else from = 'other'; } catch (e) {}
  try { saved = sessionStorage.getItem(key) || ''; } catch (e) {}
  if (tours[from]) saved = from;
  else if (from !== 'iceland/faq' && from !== 'iceland/gear' && from !== '') saved = '';
  if (document.referrer && from === '') saved = ''; // пришли с главной
  try { sessionStorage.setItem(key, saved); } catch (e) {}
  if (from === 'iceland/faq' && !/\/faq\/?/.test(location.pathname)) { a.href = '../faq/'; a.textContent = '← Назад'; }
  else if (tours[saved]) { a.href = '../../' + saved + '/'; a.textContent = '← Назад'; }
})();
