/**
 * CuCo Office: server side (Google Apps Script, free).
 *
 * The Google Sheet this script is attached to IS the database:
 * one tab per record type. The owner never needs to open it.
 *
 * Entry points
 *   doGet          – serves the app (Index.html)
 *   api            – called by the app through google.script.run (needs the access code)
 *   doPost         – integration webhook: website forms, Zapier, Make, n8n… add new leads (needs the webhook token)
 *   setup          – run once by whoever installs it (tabs, access code, webhook token, daily bid check)
 *   dailyBidCheck  – runs every morning: checks bid sources, emails a digest of new matching bids
 *
 * Profit (per client / project)
 *   Projects        – one row per project: client, service, team, start and end month (YYYY-MM),
 *                     usual monthly fee and monthly team cost. Empty end = ongoing.
 *   Project months  – only the months that differ from the usual fee/cost (or that were imported
 *                     from the old monthly Excel). Every other month uses the project's usual numbers.
 *   The app adds these up per month, client and service, so totals can't break.
 */

var TABLES = {
  clients:  { sheet: 'Clients',          cols: ['id', 'name', 'contact', 'email', 'phone', 'service', 'status', 'notes', 'created'] },
  leads:    { sheet: 'Sales leads',      cols: ['id', 'name', 'contact', 'email', 'phone', 'source', 'service', 'value', 'stage', 'nextFollowUp', 'notes', 'created', 'cost', 'billing'] },
  tasks:    { sheet: 'To-dos',           cols: ['id', 'title', 'clientId', 'due', 'done', 'created'] },
  invoices: { sheet: 'Invoices',         cols: ['id', 'clientId', 'number', 'amount', 'issued', 'due', 'paidOn', 'notes', 'created'] }, // no longer used by the app (invoicing is in QuickBooks); kept so old data isn't lost
  projects: { sheet: 'Projects',         cols: ['id', 'clientId', 'name', 'service', 'team', 'start', 'end', 'fee', 'cost', 'notes', 'created'] },
  months:   { sheet: 'Project months',   cols: ['id', 'projectId', 'month', 'fee', 'cost', 'created'] },
  checks:   { sheet: 'Month checks',     cols: ['id', 'month', 'checked', 'created'] }, // months the owner confirmed in the monthly check-in
  notes:    { sheet: 'Notes',            cols: ['id', 'parentType', 'parentId', 'text', 'created'] },
  bids:     { sheet: 'Bids',             cols: ['id', 'key', 'source', 'agency', 'title', 'ref', 'url', 'posted', 'due', 'description', 'status', 'created'] },
  network:  { sheet: 'LinkedIn network', cols: ['id', 'firstName', 'lastName', 'url', 'email', 'company', 'position', 'connectedOn', 'status', 'created'] }
};
var LOAD_ON_OPEN = ['clients', 'leads', 'tasks', 'notes', 'bids', 'projects', 'months', 'checks']; // network loads only when opened (it's big)
var BULK_TYPES = ['clients', 'projects', 'months']; // what the profit import may write in one go

var CODE_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; // no 0/O/1/I to avoid mix-ups

/* ------------------------------------------------------------------ */
/* Install                                                             */
/* ------------------------------------------------------------------ */

function setup() {
  var ss = SpreadsheetApp.getActive();
  Object.keys(TABLES).forEach(function (type) {
    var t = TABLES[type];
    var sh = ss.getSheetByName(t.sheet) || ss.insertSheet(t.sheet);
    sh.getRange(1, 1, 1, t.cols.length).setValues([t.cols]).setFontWeight('bold');
    sh.setFrozenRows(1);
    sh.getRange(1, 1, sh.getMaxRows(), t.cols.length).setNumberFormat('@'); // store everything as plain text
  });
  var first = ss.getSheetByName('Sheet1');
  if (first && first.getLastRow() === 0 && ss.getSheets().length > 1) ss.deleteSheet(first);

  var props = PropertiesService.getScriptProperties();
  if (!props.getProperty('ACCESS_CODE')) props.setProperty('ACCESS_CODE', randomCode_(8));
  if (!props.getProperty('WEBHOOK_TOKEN')) props.setProperty('WEBHOOK_TOKEN', randomCode_(24));

  // daily bid check at ~7am
  var has = ScriptApp.getProjectTriggers().some(function (t) { return t.getHandlerFunction() === 'dailyBidCheck'; });
  if (!has) ScriptApp.newTrigger('dailyBidCheck').timeBased().everyDays(1).atHour(7).create();

  showSetupInfo();
}

function onOpen() {
  SpreadsheetApp.getUi().createMenu('CuCo Office')
    .addItem('Set up CuCo Office (run once)', 'setup')
    .addSeparator()
    .addItem('Show access code & webhook token', 'showSetupInfo')
    .addItem('Make a new access code (logs everyone out)', 'newAccessCode')
    .addSeparator()
    .addItem('Check for new bids now', 'checkBidsNow')
    .addItem('Send a test bid email (to test the reader)', 'sendTestBidEmail')
    .addItem('Set email for the daily bid digest…', 'setDigestEmail')
    .addToUi();
}

function showSetupInfo() {
  var p = PropertiesService.getScriptProperties();
  var msg = 'Access code for the app: ' + p.getProperty('ACCESS_CODE') +
            '\n\nWebhook token (for website forms / integrations): ' + p.getProperty('WEBHOOK_TOKEN') +
            '\n\nDaily bid digest goes to: ' + (p.getProperty('DIGEST_EMAIL') || '(not set)');
  Logger.log(msg);
  try { SpreadsheetApp.getUi().alert('CuCo Office', msg, SpreadsheetApp.getUi().ButtonSet.OK); } catch (e) { /* run from editor */ }
}

function newAccessCode() {
  PropertiesService.getScriptProperties().setProperty('ACCESS_CODE', randomCode_(8));
  showSetupInfo();
}

function setDigestEmail() {
  var ui = SpreadsheetApp.getUi();
  var r = ui.prompt('Daily bid digest', 'Email address that should get new matching bids each morning (leave empty to turn off):', ui.ButtonSet.OK_CANCEL);
  if (r.getSelectedButton() !== ui.Button.OK) return;
  var v = r.getResponseText().trim();
  if (v) PropertiesService.getScriptProperties().setProperty('DIGEST_EMAIL', v);
  else PropertiesService.getScriptProperties().deleteProperty('DIGEST_EMAIL');
  showSetupInfo();
}

/* ------------------------------------------------------------------ */
/* Web app                                                             */
/* ------------------------------------------------------------------ */

function doGet() {
  return HtmlService.createHtmlOutputFromFile('Index')
    .setTitle('CuCo Office')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1, viewport-fit=cover');
}

/** Single entry point for the app. */
function api(code, action, payload) {
  checkCode_(code);
  switch (action) {
    case 'load':          return loadAll_();
    case 'save':          return saveRecord_(payload.type, payload.record);
    case 'remove':        return removeRecord_(payload.type, payload.id);
    case 'loadNetwork':   return readTable_('network');
    case 'importNetwork': return importNetwork_(payload.rows || []);
    case 'checkBids':     return checkBids_();
    case 'bulkSave':      return bulkSave_(payload.records || {});
    default: throw new Error('Unknown action');
  }
}

function checkCode_(code) {
  var cache = CacheService.getScriptCache();
  var fails = Number(cache.get('fails') || 0);
  if (fails >= 10) throw new Error('Too many wrong codes. Try again in 10 minutes.');
  var real = PropertiesService.getScriptProperties().getProperty('ACCESS_CODE');
  if (!real || String(code || '').trim().toUpperCase() !== real) {
    cache.put('fails', String(fails + 1), 600);
    throw new Error('Wrong access code');
  }
}

/* ------------------------------------------------------------------ */
/* Integration webhook                                                 */
/* POST https://script.google.com/macros/s/<deployment>/exec?token=…   */
/* Fields (form or JSON): name, company, email, phone, message,        */
/* service, source, value                                              */
/* ------------------------------------------------------------------ */

function doPost(e) {
  var p = {};
  try {
    if (e.postData && e.postData.type === 'application/json') p = JSON.parse(e.postData.contents || '{}');
  } catch (err) { p = {}; }
  Object.keys(e.parameter || {}).forEach(function (k) { if (p[k] === undefined) p[k] = e.parameter[k]; });

  var token = PropertiesService.getScriptProperties().getProperty('WEBHOOK_TOKEN');
  if (!token || String(p.token || '') !== token) return json_({ ok: false, error: 'bad token' });
  if (p.website) return json_({ ok: true }); // honeypot field filled by spam bots

  var lead = {
    id: 'w' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6),
    name: p.company || p.name || p.email || 'Website enquiry',
    contact: p.company ? (p.name || '') : '',
    email: p.email || '',
    phone: p.phone || '',
    source: p.source || 'Website',
    service: p.service || '',
    value: p.value || '',
    stage: 'new',
    nextFollowUp: todayIso_(),
    notes: p.message || '',
    created: new Date().toISOString()
  };
  saveRecord_('leads', lead);
  return json_({ ok: true, id: lead.id });
}

/* ------------------------------------------------------------------ */
/* Bid finder                                                          */
/* ------------------------------------------------------------------ */

/**
 * Sources (see BID_SOURCES.md for why each is handled this way):
 *  - Urban League of Broward County: public RFP page, robots.txt allows it → read once a day.
 *  - Broward County BPRO (Bonfire), Miami-Dade County INFORMS, Miami-Dade Public Schools (DemandStar),
 *    Palm Beach School District (BidNet Direct): login portals and/or robots.txt forbids bots →
 *    we use the alert EMAILS those portals send to registered vendors. They must arrive in the Gmail
 *    of the Google account that runs this script (forward them there, or label them "CuCo Bids").
 *  - Anything else: added by hand in the app ("Add → Government bid").
 */
var ULBC_URL = 'https://www.ulbroward.org/documents?created%5Bmin%5D=&created%5Bmax%5D=&search_api_fulltext=&field_tags=273';
var MAIL_SOURCES = [
  { re: /bonfirehub|bonfire/i, source: 'Broward County (BPRO)', agency: 'Broward County' },
  { re: /miamidade\.gov|informs/i, source: 'Miami-Dade County (INFORMS)', agency: 'Miami-Dade County' },
  { re: /demandstar/i, source: 'DemandStar', agency: '' },
  { re: /dadeschools|m-dcps/i, source: 'Miami-Dade Public Schools', agency: 'Miami-Dade County Public Schools' },
  { re: /bidnet/i, source: 'BidNet Direct', agency: '' },
  { re: /palmbeachschools|palm beach/i, source: 'Palm Beach Schools', agency: 'School District of Palm Beach County' },
  { re: /browardschools/i, source: 'Broward Schools', agency: 'Broward County Public Schools' },
  { re: /sam\.gov/i, source: 'SAM.gov', agency: 'Federal' }
];
var MAIL_QUERY = '(from:bonfirehub.com OR from:bidnetdirect.com OR from:demandstar.com OR from:miamidade.gov OR from:dadeschools.net ' +
                 'OR from:palmbeachschools.org OR from:browardschools.com OR from:sam.gov OR label:cuco-bids OR subject:"CuCo test bid") newer_than:14d -label:cuco-bids-done';

/** Menu: sends a fake bid alert to this account's own inbox, to test the email reader without labels. */
function sendTestBidEmail() {
  var me = Session.getEffectiveUser().getEmail();
  var due = new Date(); due.setDate(due.getDate() + 21);
  MailApp.sendEmail(me, 'CuCo test bid: RFP 2026-123 Social media marketing services - SBE set-aside',
    'This is a test bid alert sent by CuCo Office.\n\n' +
    'Miami-Dade County seeks a firm for social media marketing and a public awareness campaign. ' +
    'Small Business Enterprise (SBE) set-aside.\n\n' +
    'Response date: ' + Utilities.formatDate(due, Session.getScriptTimeZone(), 'MM/dd/yyyy') + '\n' +
    'Details: https://example.com/bid/123');
  SpreadsheetApp.getUi().alert('Test email sent to ' + me + '.\n\nWait about 1 minute, then click CuCo Office → Check for new bids now.');
}

function dailyBidCheck() {
  var res = checkBids_();
  var email = PropertiesService.getScriptProperties().getProperty('DIGEST_EMAIL');
  if (email && res.newMatches.length) {
    var lines = res.newMatches.map(function (b) {
      return '• ' + b.title + '\n  ' + [b.agency || b.source, b.due ? 'Due ' + b.due : ''].filter(String).join(' · ') + (b.url ? '\n  ' + b.url : '');
    });
    MailApp.sendEmail(email, 'CuCo: ' + res.newMatches.length + ' new bid' + (res.newMatches.length === 1 ? '' : 's') + ' that match you',
      'New government opportunities that match CuCo:\n\n' + lines.join('\n\n') + '\n\nOpen CuCo Office → Bids to save or dismiss them.');
  }
  return res;
}

/** Menu version: runs the same check and shows what happened. */
function checkBidsNow() {
  var ui = SpreadsheetApp.getUi();
  var res, emails = 0;
  try {
    emails = GmailApp.search(MAIL_QUERY, 0, 40).length;
    res = dailyBidCheck();
  } catch (e) {
    ui.alert('Bid check failed', String(e && e.message || e), ui.ButtonSet.OK);
    return;
  }
  ui.alert('Bid check finished',
    'Alert emails waiting (labelled cuco-bids or from a bid portal, last 14 days): ' + emails + '\n' +
    'Opportunities read (Urban League + emails): ' + res.checked + '\n' +
    'New bids added: ' + res.added + '\n' +
    'New ones that match CuCo: ' + res.newMatches.length +
    (res.errors.length ? '\n\nProblems:\n' + res.errors.join('\n') : '') +
    '\n\nTip: refresh the app page to see new bids.', ui.ButtonSet.OK);
}

function checkBids_() {
  var found = [], errors = [];
  try { found = found.concat(fetchUlbc_()); } catch (e) { errors.push('Urban League: ' + e.message); }
  try { found = found.concat(fetchBidEmails_()); } catch (e) { errors.push('Email alerts: ' + e.message); }

  var existing = {};
  readTable_('bids').forEach(function (b) { existing[b.key] = true; });
  var added = [], newMatches = [];
  found.forEach(function (b) {
    if (!b.key || existing[b.key]) return;
    existing[b.key] = true;
    b.id = 'b' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
    b.status = 'new';
    b.created = new Date().toISOString();
    saveRecord_('bids', b);
    added.push(b);
    if (matchBid(b).score >= 3) newMatches.push(b);
  });
  return { checked: found.length, added: added.length, newMatches: newMatches, errors: errors };
}

/** Urban League of Broward County: public list of RFPs/RFQs. One request per run. */
function fetchUlbc_() {
  var html = UrlFetchApp.fetch(ULBC_URL, { muteHttpExceptions: true, followRedirects: true }).getContentText();
  var blocks = html.split('<div class="views-row">').slice(1);
  var out = [];
  blocks.forEach(function (blk) {
    var title = text_((blk.match(/<h2[^>]*>([\s\S]*?)<\/h2>/) || [])[1]);
    if (!title) return;
    var all = text_(blk);
    if (/\bCLOSED\b/.test(all)) return; // ULBC marks finished solicitations "CLOSED"
    var posted = toIso_((blk.match(/<span class="date">([^<]+)<\/span>/) || [])[1]);
    var href = (blk.match(/<a[^>]+href="([^"]+)"[^>]*>\s*View Details/i) || [])[1] || '';
    if (href && href.charAt(0) === '/') href = 'https://www.ulbroward.org' + href;
    var dueM = all.match(/(?:due|deadline)[^0-9]{0,30}(\d{1,2}\/\d{1,2}\/\d{4})/i);
    var refM = title.match(/(?:RFP|RFQ|ITB|RFI)\s*#?\s*([A-Z0-9-]+(?:\s[0-9-]+)?)/i);
    out.push({
      key: 'ulbc|' + title.toLowerCase(),
      source: 'Urban League of Broward', agency: 'Urban League of Broward County',
      title: title, ref: refM ? refM[1] : '', url: href || 'https://www.ulbroward.org/procurement',
      posted: posted, due: dueM ? toIso_(dueM[1]) : '', description: all.slice(0, 1500)
    });
  });
  return out;
}

/** Portal alert emails (Bonfire, INFORMS, DemandStar, BidNet, SAM.gov…). One opportunity per email. */
function fetchBidEmails_() {
  var done = GmailApp.getUserLabelByName('cuco-bids-done') || GmailApp.createLabel('cuco-bids-done');
  var out = [];
  GmailApp.search(MAIL_QUERY, 0, 40).forEach(function (thread) {
    thread.getMessages().forEach(function (m) {
      var from = m.getFrom(), subject = m.getSubject() || '';
      var body = m.getPlainBody() || text_(m.getBody());
      var src = MAIL_SOURCES.filter(function (s) { return s.re.test(from) || s.re.test(subject); })[0] || { source: 'Email alert', agency: '' };
      var links = (body.match(/https?:\/\/[^\s<>")\]]+/g) || []).filter(function (u) { return !/unsubscribe|preferences|privacy|facebook|twitter|linkedin/i.test(u); });
      var dueM = body.match(/(?:due|closing|close date|deadline|response date)[^0-9A-Za-z]{0,20}([A-Z][a-z]{2,8}\.? \d{1,2},? \d{4}|\d{1,2}\/\d{1,2}\/\d{2,4}|\d{4}-\d{2}-\d{2})/i);
      var refM = (subject + ' ' + body).match(/\b(?:RFP|RFQ|ITB|IFB|RFI|Solicitation|Bid)\s*(?:No\.?|#|Number)?\s*:?\s*([A-Z0-9][A-Z0-9-]{3,})/i);
      out.push({
        key: 'mail|' + m.getId(),
        source: src.source, agency: src.agency,
        title: subject.replace(/^(fw|fwd|re):\s*/i, '').trim() || 'Bid alert',
        ref: refM ? refM[1] : '', url: links[0] || '',
        posted: Utilities.formatDate(m.getDate(), Session.getScriptTimeZone(), 'yyyy-MM-dd'),
        due: dueM ? toIso_(dueM[1]) : '', description: body.replace(/\s+/g, ' ').slice(0, 1500)
      });
    });
    thread.addLabel(done);
  });
  return out;
}

/**
 * How well a bid fits CuCo. KEEP IN SYNC with matchBid() in Index.html.
 * score ≥ 5 strong, ≥ 3 possible, else not a match.
 */
function matchBid(b) {
  var t = [b.title, b.description, b.agency].join(' ');
  var score = 0, why = [];
  var POS = [
    [/\bmarketing\b/i, 3, 'marketing'], [/advertis/i, 3, 'advertising'], [/\bbrand/i, 3, 'branding'],
    [/social media/i, 3, 'social media'], [/media (buy|placement|plan)/i, 3, 'media buying'],
    [/communicat/i, 2, 'communications'], [/public relations|\bPR services/i, 2, 'PR'],
    [/outreach|community engagement|public awareness|awareness campaign/i, 2, 'outreach'],
    [/web ?site|web design|web development|digital (services|marketing|media)/i, 2, 'web & digital'],
    [/graphic|creative services|design services/i, 2, 'creative & design'],
    [/video|photograph|multimedia|media production/i, 2, 'video & media'],
    [/campaign|promotion/i, 2, 'campaigns'], [/\bSEO\b|search engine/i, 2, 'SEO'],
    [/content|copywrit/i, 1, 'content'], [/translation|bilingual|hispanic|spanish/i, 1, 'bilingual']
  ];
  var NEG = /construct|roof|plumb|hvac|janitor|custodial|paving|vehicle|\bvan\b|laptop|monitors|flooring|metal detector|elevator|generator|uniform|food service|medical|pharm|insurance|claims admin|security guard|landscap|furniture|cubicle|fuel|tires|chemical|asphalt|engineering|electrical|towing|demolition/i;
  var CERT = /\bSBE\b|small business|set[- ]aside|\bMBE\b|\bWBE\b|minority|women[- ]owned|\bHABE\b|\bLDB\b|local developing/i;
  POS.forEach(function (p) { if (p[0].test(t)) { score += p[1]; why.push(p[2]); } });
  if (NEG.test(b.title || '')) { score -= 4; why.push('outside CuCo services'); }
  if (CERT.test(t) && score > 0) { score += 2; why.push('certification fit'); }
  return { score: score, level: score >= 5 ? 'strong' : score >= 3 ? 'possible' : 'no', why: why };
}

/* ------------------------------------------------------------------ */
/* LinkedIn network import                                             */
/* ------------------------------------------------------------------ */

function importNetwork_(rows) {
  var cols = TABLES.network.cols;
  var lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    var sh = sheetFor_('network');
    var seen = {};
    readTable_('network').forEach(function (r) { seen[(r.url || (r.firstName + ' ' + r.lastName + '|' + r.company)).toLowerCase()] = true; });
    var now = new Date().toISOString(), add = [], skipped = 0;
    rows.slice(0, 2000).forEach(function (r) {
      var k = (r.url || (r.firstName + ' ' + r.lastName + '|' + r.company)).toLowerCase();
      if (!r.firstName && !r.lastName) { skipped++; return; }
      if (seen[k]) { skipped++; return; }
      seen[k] = true;
      r.id = 'n' + Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
      r.status = r.status || '';
      r.created = now;
      add.push(cols.map(function (c) { return clean_(r[c]); }));
    });
    if (add.length) sh.getRange(sh.getLastRow() + 1, 1, add.length, cols.length).setNumberFormat('@').setValues(add);
    return { added: add.length, skipped: skipped };
  } finally {
    lock.releaseLock();
  }
}

/* ------------------------------------------------------------------ */
/* Data helpers                                                        */
/* ------------------------------------------------------------------ */

function loadAll_() {
  var out = {};
  LOAD_ON_OPEN.forEach(function (type) { out[type] = readTable_(type); });
  return out;
}

function sheetFor_(type) {
  var t = TABLES[type];
  if (!t) throw new Error('Unknown record type');
  var ss = SpreadsheetApp.getActive();
  var sh = ss.getSheetByName(t.sheet);
  if (!sh) { // tabs added in a later version are created on first use, so no need to run setup again
    sh = ss.insertSheet(t.sheet);
    sh.getRange(1, 1, 1, t.cols.length).setValues([t.cols]).setFontWeight('bold');
    sh.setFrozenRows(1);
    sh.getRange(1, 1, sh.getMaxRows(), t.cols.length).setNumberFormat('@');
  } else if (sh.getLastColumn() < t.cols.length) { // columns added in a later version: add their headers
    var from = sh.getLastColumn() + 1, extra = t.cols.slice(from - 1);
    if (extra.length) {
      sh.getRange(1, from, 1, extra.length).setValues([extra]).setFontWeight('bold');
      sh.getRange(1, from, sh.getMaxRows(), extra.length).setNumberFormat('@');
    }
  }
  return sh;
}

/** Saves many records at once (the profit import). Updates rows whose id exists, appends the rest. */
function bulkSave_(records) {
  var lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    var out = {};
    BULK_TYPES.forEach(function (type) {
      var list = (records[type] || []).slice(0, 5000);
      out[type] = 0;
      if (!list.length) return;
      var cols = TABLES[type].cols, sh = sheetFor_(type), last = sh.getLastRow();
      var at = {};
      if (last > 1) sh.getRange(2, 1, last - 1, 1).getValues().forEach(function (r, i) { if (r[0] !== '') at[String(r[0])] = i + 2; });
      var add = [];
      list.forEach(function (rec) {
        if (!rec || !rec.id) return;
        var row = cols.map(function (c) { return clean_(rec[c]); });
        if (at[rec.id]) sh.getRange(at[rec.id], 1, 1, cols.length).setValues([row]);
        else add.push(row);
        out[type]++;
      });
      if (add.length) sh.getRange(sh.getLastRow() + 1, 1, add.length, cols.length).setNumberFormat('@').setValues(add);
    });
    return out;
  } finally {
    lock.releaseLock();
  }
}

function readTable_(type) {
  var cols = TABLES[type].cols;
  var sh = sheetFor_(type);
  var last = sh.getLastRow();
  if (last < 2) return [];
  var tz = Session.getScriptTimeZone();
  return sh.getRange(2, 1, last - 1, cols.length).getValues()
    .filter(function (r) { return r[0] !== ''; })
    .map(function (r) {
      var o = {};
      cols.forEach(function (c, i) {
        var v = r[i];
        if (v instanceof Date) v = Utilities.formatDate(v, tz, 'yyyy-MM-dd');
        o[c] = v === null || v === undefined ? '' : String(v);
      });
      return o;
    });
}

function clean_(v) {
  var s = String(v === null || v === undefined ? '' : v).slice(0, 5000);
  if (/^[=+@]/.test(s) || (/^-/.test(s) && isNaN(Number(s)))) s = "'" + s; // never let text become a formula
  return s;
}

function findRow_(sh, id) {
  if (!id) return -1;
  var hit = sh.getRange('A:A').createTextFinder(String(id)).matchEntireCell(true).findNext();
  return hit ? hit.getRow() : -1;
}

function saveRecord_(type, rec) {
  var cols = TABLES[type] && TABLES[type].cols;
  if (!cols) throw new Error('Unknown record type');
  if (!rec || !rec.id) throw new Error('Record has no id');
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var sh = sheetFor_(type);
    var row = cols.map(function (c) { return clean_(rec[c]); });
    var at = findRow_(sh, rec.id);
    if (at > 1) sh.getRange(at, 1, 1, cols.length).setValues([row]);
    else sh.appendRow(row);
    return { ok: true };
  } finally {
    lock.releaseLock();
  }
}

function removeRecord_(type, id) {
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var sh = sheetFor_(type);
    var at = findRow_(sh, id);
    if (at > 1) sh.deleteRow(at);
    return { ok: true };
  } finally {
    lock.releaseLock();
  }
}

function text_(html) {
  return String(html || '').replace(/<[^>]+>/g, ' ').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&')
    .replace(/&#0?39;|&apos;/g, "'").replace(/&quot;/g, '"').replace(/&ndash;|&mdash;/g, '–').replace(/\s+/g, ' ').trim();
}

function toIso_(s) {
  var out = toIsoRaw_(s);
  var y = Number(out.slice(0, 4));
  return y >= 2000 && y <= 2100 ? out : ''; // ignore typos like 06/04/52026
}
function toIsoRaw_(s) {
  if (!s) return '';
  s = String(s).trim();
  var m = s.match(/^(\d{4})-(\d{2})-(\d{2})/);
  if (m) return m[0];
  m = s.match(/^(\d{1,2})\/(\d{1,2})\/(\d{2,4})$/);
  if (m) { var y = m[3].length === 2 ? '20' + m[3] : m[3]; return y + '-' + pad2_(m[1]) + '-' + pad2_(m[2]); }
  var d = new Date(s.replace(/\./g, ''));
  return isNaN(d) ? '' : Utilities.formatDate(d, Session.getScriptTimeZone(), 'yyyy-MM-dd');
}
function pad2_(n) { n = String(n); return n.length < 2 ? '0' + n : n; }
function todayIso_() { return Utilities.formatDate(new Date(), Session.getScriptTimeZone(), 'yyyy-MM-dd'); }

function randomCode_(n) {
  var s = '';
  for (var i = 0; i < n; i++) s += CODE_CHARS.charAt(Math.floor(Math.random() * CODE_CHARS.length));
  return s;
}

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
